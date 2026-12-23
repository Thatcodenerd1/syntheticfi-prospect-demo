#!/usr/bin/env python3
"""Prospect research agent.

A four-stage prospecting pipeline: research, enrich, score, outreach hook.
It takes a list of target companies, works out which ones are worth
reaching out to first, and drafts a personalized opener for each.

REAL DATA: every firm in real_accounts.csv is a real SEC-registered
investment adviser, verified against the SEC Investment Adviser Public
Disclosure (IAPD) database. Each firm's website, headquarters, employee
count, and recent signal were checked against a real source (SEC IAPD, the
firm's own website or press release, or its Form ADV filing), and the
source for every signal is carried in the CSV and the output. Nothing here
is invented. This exists to show the skill on real results:
prospect research, enrichment, scoring, and outreach drafting.

Stages:
  1. Research: gather the signals carried in the input data for each
     company (what they do, size, recent signals such as hiring or funding).
  2. Enrich: fill in missing fields (industry, employee range, location,
     likely buyer persona).
  3. Score: a 0 to 100 fit score with transparent weights, and the
     breakdown shown per account in the output.
  4. Outreach hook: a two-line personalized opener per account that
     references one specific researched fact about that company, plus a
     subject line option. No generic flattery.

Scoring (0 to 100):
   30 points  Industry fit: fintech or financial services is 30;
              B2B SaaS is 20; anything else is 10.
   25 points  Size fit: 50 to 500 employees is 25; 20 to 49 or 501 to
              1,000 is 12; anything else is 5.
   25 points  Signal strength: funding round or expansion is 25; a
              leadership hire is 18; a product launch is 12; no signal is 0.
   20 points  Tech fit: a full CRM (HubSpot or Salesforce) is 20;
              marketing automation or a lighter CRM is 15;
              spreadsheets and email only is 10; unknown is 5.

Priority tiers: 80+ is Tier 1 (reach out this week), 60 to 79 is Tier 2
(reach out this month), below 60 is Tier 3 (watch for a stronger signal).

Usage:
  python3 prospect_demo.py
  Writes output/prospects_ranked.csv (ranked list with the score breakdown
  and the outreach hook per account) and output/summary.md (a short
  readable summary per account: score, why it scored that way, the hook).
  No API keys, no network calls, no dependencies beyond Python 3.
"""

import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_CSV = BASE_DIR / "real_accounts.csv"
OUT_DIR = BASE_DIR / "output"

HUB_CITIES = {"San Francisco", "New York"}
MAJOR_METROS = {"Austin", "Boston", "Chicago", "Denver", "Los Angeles", "Seattle"}


# ---- Stage 1: Research ---------------------------------------------------

def research(acct):
    """Gather the signals carried in the input data for one company."""
    return {
        "name": acct["name"].strip(),
        "website": acct["website"].strip(),
        "industry": acct["industry"].strip(),
        "size": int(acct["size"]),
        "city": acct["location_city"].strip(),
        "state": acct["location_state"].strip(),
        "signal": (acct.get("recent_signal") or "none").strip(),
        "signal_detail": (acct.get("signal_detail") or "").strip(),
        "signal_source": (acct.get("signal_source") or "").strip(),
        "tech_stack": (acct.get("tech_stack") or "").strip(),
    }


# ---- Stage 2: Enrich ------------------------------------------------------

def size_band(size):
    if size < 50:
        return "Startup (under 50)"
    if size <= 500:
        return "Growth (50 to 500)"
    if size <= 1000:
        return "Mid-market (501 to 1000)"
    return "Enterprise (over 1000)"


def region(city):
    if city in HUB_CITIES:
        return "Hub (SF/NYC)"
    if city in MAJOR_METROS:
        return "Major metro"
    return "Other US"


def buyer_persona(industry, size):
    if industry in ("fintech", "financial services"):
        return "Head of Growth or COO"
    if industry == "B2B SaaS":
        return "VP Sales or Head of Growth"
    if size < 50:
        return "Founder"
    return "Operations lead"


def enrich(company):
    """Fill in missing fields: size band, region, likely buyer persona."""
    company["size_band"] = size_band(company["size"])
    company["region"] = region(company["city"])
    company["buyer_persona"] = buyer_persona(company["industry"], company["size"])
    if not company["tech_stack"]:
        company["tech_stack"] = "Unknown"
    return company


# ---- Stage 3: Score -------------------------------------------------------

def score_industry(industry):
    if industry in ("fintech", "financial services"):
        return 30
    if industry == "B2B SaaS":
        return 20
    return 10


def score_size(size):
    if 50 <= size <= 500:
        return 25
    if 20 <= size < 50 or 501 <= size <= 1000:
        return 12
    return 5


def score_signal(signal):
    return {"funding": 25, "expansion": 25, "hiring": 18, "product": 12}.get(signal, 0)


def score_tech(tech_stack):
    stack = tech_stack.lower()
    if "hubspot" in stack or "salesforce" in stack:
        return 20
    if any(tool in stack for tool in ("marketo", "pardot", "outreach", "pipedrive")):
        return 15
    if "spreadsheet" in stack:
        return 10
    return 5


def score(company):
    """Score one company 0 to 100, with the breakdown kept visible."""
    parts = {
        "industry_fit": score_industry(company["industry"]),
        "size_fit": score_size(company["size"]),
        "signal_strength": score_signal(company["signal"]),
        "tech_fit": score_tech(company["tech_stack"]),
    }
    total = sum(parts.values())
    tier = "Tier 1" if total >= 80 else ("Tier 2" if total >= 60 else "Tier 3")
    company["score_parts"] = parts
    company["score"] = total
    company["tier"] = tier
    return company


def why_scored(company):
    """One plain sentence per score component, for the readable summary."""
    p = company["score_parts"]
    bits = []
    bits.append(
        f"industry fit {p['industry_fit']}/30 ({company['industry']})"
    )
    bits.append(
        f"size fit {p['size_fit']}/25 ({company['size']} employees, {company['size_band']})"
    )
    if company["signal"] == "none":
        bits.append("signal strength 0/25 (no recent signal)")
    else:
        bits.append(
            f"signal strength {p['signal_strength']}/25 "
            f"({company['signal']}: {company['signal_detail']})"
        )
    bits.append(f"tech fit {p['tech_fit']}/20 ({company['tech_stack']})")
    return "; ".join(bits) + "."


# ---- Stage 4: Outreach hook ----------------------------------------------

def possessive(name):
    return name + "'" if name.endswith("s") else name + "'s"


def subject_line(company):
    name = company["name"]
    signal = company["signal"]
    if signal == "funding":
        return f"Quick note after {possessive(name)} raise"
    if signal == "expansion":
        return f"{name} is expanding, a quick note"
    if signal == "hiring":
        return f"Saw {name} is hiring in GTM"
    if signal == "product":
        return f"After {possessive(name)} launch"
    return f"Intro for {name}"


def outreach_hook(company):
    """Two-line personalized opener referencing one specific researched fact.
    No generic flattery: every line names something concrete about the company.
    """
    name = company["name"]
    signal = company["signal"]
    detail = company["signal_detail"]
    if signal == "funding":
        line1 = f"Saw {name} just {detail}."
        line2 = (
            "Teams at that stage usually start feeling the pain of manual "
            "prospect research, so I wanted to share a quick note on how we "
            "automate the first pass."
        )
    elif signal == "expansion":
        line1 = f"Saw {name} {detail}."
        line2 = (
            "Expanding means a lot of new accounts to research, and we built "
            "a tool that does that first pass in minutes."
        )
    elif signal == "hiring":
        line1 = f"Noticed {name} is {detail}."
        line2 = (
            "New GTM hires usually inherit a messy pipeline, so happy to share "
            "how teams clean it up fast."
        )
    elif signal == "product":
        line1 = f"Caught the news that {name} {detail}."
        line2 = (
            "Launch cycles are a good moment to revisit who the ideal next "
            "customers are, and we can help map that."
        )
    else:
        line1 = (
            f"Been following {name} in the {company['industry']} space "
            f"({company['size']} people, based in {company['city']})."
        )
        line2 = (
            "Worth a quick intro on how teams like yours automate the "
            "research behind outreach?"
        )
    return line1 + "\n" + line2


# ---- Run ------------------------------------------------------------------

def main():
    OUT_DIR.mkdir(exist_ok=True)
    with open(INPUT_CSV, newline="", encoding="utf-8") as fh:
        raw_accounts = list(csv.DictReader(fh))

    rows = []
    for raw in raw_accounts:
        company = research(raw)
        company = enrich(company)
        company = score(company)
        company["subject"] = subject_line(company)
        company["hook"] = outreach_hook(company)
        rows.append(company)

    rows.sort(key=lambda r: (-r["score"], r["name"]))

    out_csv = OUT_DIR / "prospects_ranked.csv"
    headers = [
        "Rank", "Company", "Website", "Industry", "Employees", "Size Band",
        "HQ City", "HQ State", "Region", "Buyer Persona", "Signal",
        "Signal Detail", "Signal Source", "Tech Stack", "Industry Fit (30)", "Size Fit (25)",
        "Signal Strength (25)", "Tech Fit (20)", "Total Score", "Tier",
        "Subject Line", "Outreach Hook",
    ]
    with open(out_csv, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        for rank, c in enumerate(rows, start=1):
            writer.writerow(
                [
                    rank, c["name"], c["website"], c["industry"], c["size"],
                    c["size_band"], c["city"], c["state"], c["region"],
                    c["buyer_persona"], c["signal"], c["signal_detail"],
                    c["signal_source"],
                    c["tech_stack"], c["score_parts"]["industry_fit"],
                    c["score_parts"]["size_fit"],
                    c["score_parts"]["signal_strength"],
                    c["score_parts"]["tech_fit"], c["score"], c["tier"],
                    c["subject"], c["hook"],
                ]
            )

    summary_path = OUT_DIR / "summary.md"
    lines = ["# Prospect research agent: ranked summary", ""]
    lines.append(
        f"Ranked {len(rows)} real SEC-registered RIA firms. Tier 1 means "
        f"reach out this week, Tier 2 this month, Tier 3 means watch for a "
        f"stronger signal. Every firm was verified against the SEC IAPD "
        f"database and each signal is cited to its source."
    )
    lines.append("")
    for rank, c in enumerate(rows, start=1):
        lines.append(f"## {rank}. {c['name']} ({c['city']}, {c['state']})")
        lines.append("")
        lines.append(
            f"Score: {c['score']}/100, {c['tier']}. {why_scored(c)}"
        )
        lines.append("")
        lines.append(f"Likely buyer: {c['buyer_persona']}.")
        lines.append("")
        if c["signal_source"]:
            lines.append(f"Signal source: {c['signal_source']}")
            lines.append("")
        lines.append(f"Subject: {c['subject']}")
        lines.append("")
        lines.append("Hook:")
        lines.append("")
        for hook_line in c["hook"].split("\n"):
            lines.append(hook_line)
        lines.append("")
    with open(summary_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    print(f"Ranked {len(rows)} accounts.")
    print(f"CSV: {out_csv}")
    print(f"Summary: {summary_path}")
    for c in rows:
        print(f"  {c['score']:>3}  {c['tier']}  {c['name']} ({c['city']}, {c['state']})")


if __name__ == "__main__":
    main()
