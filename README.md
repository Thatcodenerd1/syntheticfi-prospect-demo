# Prospect Research Agent

A four-stage prospecting pipeline: research, enrich, score, outreach hook.
It takes a list of target companies, works out which ones are worth
reaching out to first, and drafts a personalized opener for each.

## Real data, not sample data

Every firm in `real_accounts.csv` is a real SEC-registered investment
adviser, verified against the SEC Investment Adviser Public Disclosure
(IAPD) database. Each firm's website, headquarters, employee count, and
recent signal were checked against a real source (SEC IAPD, the firm's own
website or press release, or its Form ADV filing), and the source for every
signal is carried in the CSV and in the output. Nothing here is invented.

Why RIAs: SyntheticFi sells securities-backed lending to independent
financial advisers, so the account list is ten real RIAs that fit that
customer profile, from fast-growing mid-size firms to the largest national
ones.

## The ten firms and where each fact was verified

Employee counts and AUM figures below are the firms' own Form ADV answers
(Item 5), read via public Form ADV aggregators that reproduce the filings;
the filing date is given so each figure can be checked.

| Firm | SEC no. (CRD) | Website | HQ | Employees (Form ADV filed) | Signal (source) |
|---|---|---|---|---|---|
| Creative Planning | 801-18564 (105348) | creativeplanning.com | Overland Park, KS | 1,650 (Nov 20, 2026) | Acquired Potentia Wealth, Dec 2026 (firm press release) |
| Mariner Wealth Advisors | 801-66632 (140195, Mariner, LLC) | mariner.com | Overland Park, KS | 1,889 (Dec 7, 2026) | Implementing Charles River Wealth Management Solution with State Street, Feb 2026 (BusinessWire) |
| Carson Group | 801-72037 (155344, CWM, LLC) | carsongroup.com | Omaha, NE | 1,416 (Sep 30, 2026) | Added Total Wealth Planning ($1.45B AUM), Nov 2025 (firm press release) |
| Savant Wealth Management | 801-43144 (107271) | savantwealth.com | Rockford, IL | 659 (Dec 7, 2026) | Partnered with Heritage Financial ($3.9B AUM), Feb 2026 (BusinessWire) |
| Mercer Advisors | 801-69271 (147363, Mercer Global Advisors Inc.) | merceradvisors.com | Denver, CO | 1,429 (Dec 6, 2026) | Acquired Cathexis Group, Nov 2026 (BusinessWire) |
| Facet Wealth | 801-108767 (285961) | facet.com | West Palm Beach, FL | 262 (Oct 2, 2026) | Moved HQ from Baltimore to West Palm Beach, Jan 2026 (Unbiased 2026 review) |
| Ritholtz Wealth Management | 801-78479 (168652) | ritholtzwealth.com | New York, NY | 83 (Aug 10, 2026) | Filed to launch first ETF, Goaltender ETF (GTND), Feb 2026 (WealthManagement.com) |
| 49 Financial | 801-123687 (319484) | 49financial.com | Austin, TX | 167 (Oct 20, 2026) | Hired Scott Neils as EVP, Growth, Jul 2025 (AltsWire) |
| HB Wealth | 801-122595 (316731) | hbwealth.com | Atlanta, GA | 325 (Dec 18, 2026) | Acquired Wealth Care LLC (~$700M AUM), Oct 2026 (WealthManagement.com) |
| Cerity Partners | 801-70719 (151559) | ceritypartners.com | New York, NY | 1,529 (Oct 28, 2026) | Merged with three firms, adding ~$2.1B AUM, Oct 2026 (firm press release) |

Notes on names: where a brand is a DBA of a different legal registrant,
the table names the operating registrant. Mariner Wealth Advisors operates
through Mariner, LLC (CRD 140195; "Mariner Wealth Advisors" is one of its
registered other names), and Carson Group operates through CWM, LLC
(CRD 155344; "Carson Group" is one of its registered other names). Both
were confirmed in the IAPD records. Tech-stack evidence (Salesforce,
HubSpot, Pardot, Marketing Cloud) comes from the firms' public job
postings and vendor case studies, not from internal data.

## How it works

1. Research: gather the signals carried in the input data for each firm
   (what they do, size, recent signals such as hiring or expansion).
2. Enrich: fill in missing fields (industry, employee range, location,
   likely buyer persona).
3. Score: a 0 to 100 fit score with transparent weights, and the breakdown
   shown per account in the output.
4. Outreach hook: a two-line personalized opener per account that
   references one specific researched fact about that firm, plus a subject
   line option. No generic flattery.

## Scoring

- 30 points, industry fit: fintech or financial services is 30;
  B2B SaaS is 20; anything else is 10.
- 25 points, size fit: 50 to 500 employees is 25; 20 to 49 or 501 to
  1,000 is 12; anything else is 5.
- 25 points, signal strength: funding round or expansion is 25; a
  leadership hire is 18; a product launch is 12; no signal is 0.
- 20 points, tech fit: a full CRM (HubSpot or Salesforce) is 20;
  marketing automation or a lighter CRM is 15; spreadsheets and email
  only is 10; unknown is 5.

Tiers: 80+ is Tier 1 (reach out this week), 60 to 79 is Tier 2 (reach out
this month), below 60 is Tier 3 (watch for a stronger signal).

## Skills it shows

Prospect research, data enrichment, ICP scoring and prioritization, and
personalized outreach drafting. The same shape of system, account list in,
ranked list with a reason to reach out, is what a growth team runs every
week to decide where outbound effort goes.

## How to run

```
python3 prospect_demo.py
```

It prints a ranked summary and writes two files under `output/`:

- `prospects_ranked.csv`: the full ranked list with the score breakdown,
  buyer persona, subject line, outreach hook, and the source of each
  signal per account.
- `summary.md`: a short readable summary per account (score, why it
  scored that way, the signal source, the hook).

No API keys, no network calls, no dependencies beyond Python 3.
