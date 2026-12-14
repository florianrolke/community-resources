---
name: program-people-finder
description: Find everyone publicly tied to a new program, partner network, accelerator cohort or launch through their own LinkedIn posts (no LinkedIn login), verify each profile, add phones, checked work emails and WhatsApp status, and export a private sheet plus a share version. Use for "who is behind this program", "find the partners / ambassadors / cohort", "get their LinkedIn and contacts".
---

# Program People Finder

## Before you start

- Read `README.md` in this folder once.
- Keys: `APIFY_API_TOKEN` and `EXA_API_KEY` in `.env`, or pass `--env-file` and `--apify-token-env NAME`.
- Never use anyone's LinkedIn login, cookies or browser session. The tool refuses actors and inputs that need one.
- Tell the user the cost estimate (`enrich --dry-run`) before the paid steps when they set a budget.

## Steps

1. **Seed facts.** Read the program's own page. Note the program name, the organizer, the program lead, the launch date
   and any people the page names (they go straight into people.json with the page as proof).
2. **Config.** Copy `config.example.json`. Set `program`, `keywords` (the name, plus "<name> partner"),
   `claim_phrases` (quoted), `organizer_companies`, `mention_profiles` (the lead's LinkedIn URL), `since` (a week
   before launch) and `max_usd`.
3. **Find.** `python -X utf8 people_finder.py find --config <config>`.
4. **Review by hand.** Read `output/<slug>/candidates.csv` (it has the post text) and `people.draft.json`:
   - Keep a person only when their own post, the organizer's page, or a post by the organizer names them in the role.
   - Drop applicants, commentators, recruiters and people who only share the news.
   - Fill in `company`, `city`, `website`, `domain` and a short `proof` (date, post URL, the claim in quotes).
   - A partner company page that posts the claim: find the founder named on the company's site and keep them.
   - Save as `people.json` next to the config.
5. **Verify.** `verify` reads each profile with Exa. Check every "name only" or "not readable" row by hand.
6. **Enrich.** `enrich --dry-run`, then `enrich`. It stops at `max_usd` and on any limit notice.
7. **Export.** `export` for the private sheet, `export --share` for the one to post or send around.
8. **Report.** People found per group, how many have a phone, a confirmed email and WhatsApp, the cost from
   `apify_ledger.jsonl`, and anything you could not confirm.

## Rules

- Only people with public proof of a role. No guessed partners.
- Never present a catch-all email as confirmed; the sheet labels it "not confirmable".
- The full sheet has personal mobile numbers: keep it private. Share the `--share` version.
- Never delete raw results or the ledger; reruns use the cache.
