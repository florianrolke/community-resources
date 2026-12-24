# Live Event Intelligence Skills

Reusable Codex skills and deterministic scripts for finding local or niche live events, mapping conference relationships, and producing outreach-ready event prospect reports.

How it works: start with a client/niche/location, generate layered deep-research queries, identify conferences and association events, extract visible speakers/exhibitors/sponsors/attendees, find LinkedIn profiles/pages, and export clean CSV/Markdown deliverables.

## Responsible use

The event search reads public listings. Speaker, sponsor and attendee names are people: use them for a short, personal
note with a real reason, never for bulk mail, do not publish the lists, delete on request and follow the data protection
law that applies to you. Do not automate a logged-in LinkedIn account or take attendee lists from gated apps. The Luma
address the script reads is not a documented API: keep the calls slow and check Luma's terms.

## Install

```bash
git clone https://github.com/florianrolke/community-resources.git
cd community-resources/live-event-intelligence-skills
python -m pip install requests python-dotenv
# only for the conference roster scraper:
python -m pip install playwright
python -m playwright install chromium
```

## First use in ten minutes: which events are near me?

1. Copy `samples/person-profile.example.json` to `data/me.json`. Change the city, `lat` and `lng`, the radius, the dates
   and the keywords.
2. Run this. It is free and needs no key:

```bash
python -X utf8 -m scripts.discover_luma_events --profile data/me.json --output data/events.csv --communities data/communities.csv
```

3. Open both files. `events.csv` lists the events. `communities.csv` shows who organizes them, most active first.

The search covers public events on Luma, not every event in the city. Big tech cities have hundreds, small towns very few.

## Quick Start for a conference

```powershell
python -m scripts.generate_event_queries --niche "manufactured housing" --city "Las Vegas" --year 2026 --event-name "MHI 2026 Congress & Expo" --companies "Example Homes" "Example Lender" --people "Jordan Testwell|Futurist" "Casey Sampleton|Example Homes"
python -m scripts.find_linkedin_profiles --input tests/fixtures/mhi_contacts.csv --output reports/mhi-linkedin-matches.csv
python -m scripts.normalize_events --input tests/fixtures/mhi_events_raw.csv --output reports/mhi-events-normalized.csv
python -m scripts.generate_event_report --events reports/mhi-events-normalized.csv --contacts reports/mhi-linkedin-matches.csv --output reports/mhi-event-report.md
```

## Event picks for one person (new, December 2026)

"Which events should I go to?" Give the skill a person profile (city, radius, dates, interests, niche) and it finds
local meetups for the next weeks plus next year's conferences in that niche:

```bash
# Every public in-person Luma event around the city, free and with no key, plus the communities behind them.
python -X utf8 -m scripts.discover_luma_events --profile samples/person-profile.example.json \
  --output data/luma-events.csv --communities data/luma-communities.csv

# Google search through Apify (free-plan actor): local formats per month and next year's niche conferences.
python -X utf8 -m scripts.run_apify_google_serp --profile samples/person-profile.example.json \
  --workers 4 --output data/person-serp.csv
```

Luma is where tech-hub meetups live, and web search barely indexes it: in the San Francisco Bay Area, Google, Exa
and Tavily found 41 Luma events while the Luma map box found 310. Details and lessons are in
`skills/discovering-live-events/SKILL.md`.

## The conference pipeline

Finding an event is half the job. These three turn a named event into a client-ready deliverable:

```bash
# 1. Read the conference's own site. Free.
python -X utf8 -m scripts.scrape_conference_roster     --url https://example.com/2026/speakers     --event-name "Example Conference 2026" --output data/speakers.csv

# 2. Match LinkedIn profiles for people you already have names for. Free.
python -X utf8 -m scripts.enrich_conference_companies     --input data/speakers.csv --output data/speakers-li.csv --linkedin-only

# 3. Build the client-facing binder. Free.
python -X utf8 -m scripts.build_event_binder     --config samples/binder.example.json --outdir dist/example
```

In our own run on one large health conference site in 2026:
100 speakers with title and company, 186 sponsor companies read off the logo
wall, 22 LinkedIn profiles verified on both first and last name. 311 records,
about two minutes, $0.00.

Sponsor and exhibitor lists are usually a **logo wall**: images, not text,
which is why the roster scraper drives a real browser instead of fetching HTML.

## Core Outputs

- Google Sheets-ready event CSVs
- Contact and LinkedIn match CSVs
- Association/event-calendar CSVs
- Concise Markdown reports with evidence and next actions

## Source Policy

Prefer official pages, Google SERP, professional association pages, 10times, and tightly scoped Eventbrite. Avoid broad AllEvents scans by default. Require explicit approval for authenticated LinkedIn automation, LinkedIn participant scraping, full Instagram follower scrapes, or paid runs above the configured cap.
## 2026 Outcome-First Layer

This repo now includes an outcome-first ranking layer for turning messy deep-research outputs into action maps. Treat Perplexity/Genspark reports as lead lists, not evidence. Verify important claims, rank opportunities, and produce action-ready outputs.

New references:
- `references/outcome-first-opportunity-mapping.md`
- `references/niche-playbooks.md`

New deterministic script:

```powershell
python -m scripts.rank_opportunities --input reports/events-normalized.csv --output reports/events-ranked.csv
```

The ranker supports manufactured housing, AI/VapiCon-style startup conferences, CPA/CPE, exit planning, HVAC/plumbing, and local business networking patterns by scoring ICP fit, access quality, timeliness, commercial intent, relationship leverage, and source confidence.
