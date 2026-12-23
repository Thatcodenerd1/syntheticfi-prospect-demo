# Prospect Research Agent

A four-stage prospecting pipeline: research, enrich, score, outreach hook.
It takes a list of target companies, works out which ones are worth
reaching out to first, and drafts a personalized opener for each.

## Demo, not client work

Every company in `sample_accounts.csv` is fictional. The names, websites
(`.example.com` domains), signals, and tech stacks are invented sample
data. Nothing here comes from any employer, client, or real company, and no
client data was used. This demo exists to show the skill, not to present
real results.

## How it works

1. Research: gather the signals carried in the sample data for each company
   (what they do, size, recent signals such as hiring or funding).
2. Enrich: fill in missing fields (industry, employee range, location,
   likely buyer persona).
3. Score: a 0 to 100 fit score with transparent weights, and the breakdown
   shown per account in the output.
4. Outreach hook: a two-line personalized opener per account that
   references one specific researched fact about that company, plus a
   subject line option. No generic flattery.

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
  buyer persona, subject line, and outreach hook per account.
- `summary.md`: a short readable summary per account (score, why it
  scored that way, the hook).

No API keys, no network calls, no dependencies beyond Python 3.
