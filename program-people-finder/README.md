# Program People Finder

Find everyone publicly tied to a new program, partner network or cohort, then add checked LinkedIn profiles, work
emails, phone numbers and WhatsApp status, in one bordered spreadsheet.

Built the week OpenAI launched OpenWorks (its program that pays local AI partners up to $8,000 a month to help small
businesses). OpenAI had not published its partner list, so we found the partners through their own LinkedIn posts:
25 people (the OpenAI team, 14 partners in 11 cities and the owners from OpenAI's case studies) for about $9.

**Python 3.10+. No LinkedIn login, no cookies. The demo runs for $0 with no keys.**

---

## What it does

1. **Find.** Searches LinkedIn posts through Apify (`harvestapi/linkedin-post-search`, no login) for posts about the
   program, posts by the organizer's staff, posts that tag the program lead, and claim phrases such as "proud to be a
   ... partner". Partners of a new program usually announce it themselves, so this is where most of them show up.
2. **Review.** Writes `candidates.csv` with every post author and `people.draft.json` with the people who claim a role
   in their own post or work for the organizer. People who only say they applied are flagged as applicants. You, or
   Claude Code, read the posts and keep only people with proof.
3. **Verify.** Exa reads each LinkedIn profile and checks the name plus the program or company.
4. **Enrich.** Phones (`scalelist/phone-finder`), work emails (`sandy_yclept/work-email-finder`), a mailbox check on
   every email (`bounceverify/bounceverify-email-verifier`) and a WhatsApp check on every number
   (`vero-api/whatsapp-number-checker`, then `devscrapper/whatsapp-number-validator` when vero's free numbers run out).
   None of them needs a login or a QR code.
5. **Export.** A bordered spreadsheet with one colored section per group, plus a share version with only LinkedIn,
   websites and company contacts.

---

## Try it for $0

```bash
pip install -r requirements.txt
python -X utf8 people_finder.py demo
```

The demo builds both sheets from made-up people in `demo/` and prints where it saved them.

## Run it on a real program

```bash
cp config.example.json my-program.json      # name, keywords, organizer, program lead, start date, spend cap
cp .env.example .env                        # APIFY_API_TOKEN, EXA_API_KEY

python -X utf8 people_finder.py find    --config my-program.json
#   read output/<slug>/candidates.csv, fix people.draft.json, save it as people.json next to the config
python -X utf8 people_finder.py verify  --config my-program.json
python -X utf8 people_finder.py enrich  --config my-program.json --dry-run    # cost estimate, spends nothing
python -X utf8 people_finder.py enrich  --config my-program.json
python -X utf8 people_finder.py export  --config my-program.json            # private sheet
python -X utf8 people_finder.py export  --config my-program.json --share    # the one to post
```

### people.json

One entry per person you keep. `group` decides the section in the sheet; `domain` is used for the work email search.

```json
[
  {"group": "partner", "name": "Jane Doe", "role": "Program partner, founder of Example AI", "company": "Example AI",
   "city": "Chicago, IL", "linkedin": "https://www.linkedin.com/in/...", "website": "https://example.ai",
   "domain": "example.ai", "proof": "2026-11-24 own post: 'we are the official partner for Chicago'"}
]
```

### Config

| Key | What it does |
|---|---|
| `program` | Program name, used to spot claims such as "proud to be a <program> partner" |
| `keywords` | One date-sorted post search each |
| `claim_phrases` | Exact phrases in quotes, searched by relevance |
| `organizer_companies` | Posts about the program by people who work there |
| `mention_profiles` | Posts that tag these people (the program lead is the best one) |
| `since` | Oldest post date to search |
| `max_posts_per_search` | Posts per search, about $0.002 each |
| `max_usd` | Spend cap for the whole job; a run that would pass it does not start |
| `enrich` | Steps to run: `phones`, `emails`, `check_emails`, `whatsapp` |
| `groups` | Section titles in the sheet, keyed by the `group` in people.json |
| `country` | `US` formats numbers as +1; anything else keeps the digits as found |

---

## What it costs (December 2026 prices)

- **Post search:** about $0.002 per post, so 200 posts cost about $0.40.
- **Phones:** about $0.12 per person, the biggest cost.
- **Work emails:** about $0.01 per person. **Mailbox check** and **WhatsApp check:** a fraction of a cent each.
- **The OpenWorks run:** 25 people, about $9 in total, test runs and actors that failed included.

Every run is logged with its cost in `apify_ledger.jsonl` and cached by name, so a rerun never pays twice.

## What we learned on the OpenWorks run

- A date-sorted search for the program name filled up with commentary within days (200 posts in 3 days). The searches
  filtered to the organizer's staff, to posts that tag the program lead and to claim phrases found the partners.
- Most small company domains, and many large ones, accept mail to any address. No checker can confirm a work email
  there, so the sheet says "not confirmable" instead of pretending.
- Free Apify plans limit some actors: vero-api checks 10 numbers in total, and other WhatsApp checkers allow 5 numbers
  per run or one run at a time. The tool falls back to devscrapper.
- An actor can send a limit notice instead of data. The tool stops on it, so "limit reached" is never read as
  "nothing found".
- Many people post that they *applied*. Only a post that says they were selected, or a headline at the organizer,
  counts as proof.

## Use the contacts well

The full sheet holds personal mobile numbers from data brokers. Keep it private and use it for one-to-one messages:
say who you are and how you found them, and stop when someone asks you to. Share the `--share` version, not the full
one. Check the rules for cold calls and texts where you and they live.

## Files

| File | What it is |
|---|---|
| `people_finder.py` | The whole tool: find, candidates, verify, enrich, export, demo |
| `SKILL.md` | How Claude Code or Codex runs it step by step |
| `config.example.json` | Config to copy |
| `.env.example` | The two keys |
| `demo/` | Made-up people and results for the $0 demo |

## Related resources in this repository

- Chamber of Commerce, BNI and local business lists: [hallelujah-local-leads-abundance-system](../hallelujah-local-leads-abundance-system/)
- Conference speakers and sponsors as a prospect binder: [prospect-contact-binder](../prospect-contact-binder/)
- Events and the people at them: [live-event-intelligence-skills](../live-event-intelligence-skills/)

Made by Florian Rolke. Not affiliated with OpenAI, LinkedIn or Apify.
