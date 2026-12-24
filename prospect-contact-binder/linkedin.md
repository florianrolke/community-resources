# Find LinkedIn pages

You have a list of names and need their LinkedIn pages. This script looks for them and keeps only the ones it can check.

**Script:** `scripts/enrich_linkedin.py`. **Needs:** one Exa key, one Tavily key, or both. All names below are invented.

---

## The 30-second version

```bash
pip install -r requirements.txt
cp .env.example .env          # add EXA_API_KEY and/or TAVILY_API_KEY

# Try one person first
python -X utf8 -m scripts.enrich_linkedin --name "YOUR NAME" --company "YOUR COMPANY"

# Then the whole list
python -X utf8 -m scripts.enrich_linkedin --input data/speakers.csv --output data/speakers-linkedin.csv
```

Your list needs a `person_name` column. An `organization` column makes the result
much better: many people are called "Jordan Testwell", but only one of them works
at "Example Care".

---

## Get a key

| Engine | Where |
|---|---|
| **Exa** | [exa.ai](https://exa.ai) |
| **Tavily** | [tavily.com](https://tavily.com) |

Both had a free allowance per month when we wrote this. Check the current terms on
their pages. One account per service is enough for a conference list; if you need
more, buy more instead of opening extra accounts.

Copy `.env.example` to `.env` and put the key there:

```
EXA_API_KEY=your-key
TAVILY_API_KEY=your-key
```

If you own more than one key, add them as `EXA_API_KEY_2`, `EXA_API_KEY_3` and so
on. When a key is used up, the script goes on with the next one.

---

## Why two engines

They fail differently, so they run in order:

**1. Exa** searches by meaning. It is better at *"which profile is this exact
person"*, so it goes first.

**2. Tavily** searches by keyword. It is weaker at telling two people with the same
name apart, which is why the check below is not optional. It has its own allowance,
so it keeps working when Exa is used up.

If Exa returns nothing usable, Tavily gets a turn. If you only have one of the
two keys, it just uses that one.

---

## The rule that makes this trustworthy

**The profile has to say the person's name AND their employer, or the result is thrown away.**

Note what that does *not* say: it says nothing about the URL.

### Why reading the URL doesn't work

The obvious check is to read the link: does `linkedin.com/in/alex-sampleton`
contain "alex" and "sampleton"? That is wrong in **both** directions:

```
Searching "Alex Sampleton" at Example Robotics:

  .../in/alex-sampleton-00000   address has alex + sampleton   ACCEPTED  <- wrong person
  .../in/asamp3                 address has neither            REJECTED  <- right person
                                profile reads "VP of Brand at Example Robotics"
```

Both mistakes have the same cause: **the address is a name someone picked,
not a fact about where they work.** Many people use initials, a nickname or a
number. A check of the address misses them, and it hands you a stranger who
happens to have the same name.

### What it checks instead

Exa can return the profile's **text** alongside the search result. That text
says where the person actually works, so that's what gets checked:

| Check | Question it answers |
|---|---|
| Name appears as the profile's owner | Is this that person? |
| Employer appears in the profile | At the company you meant? |

Both, or it is dropped. That is how `Alex Sampleton` at Example Robotics leads to
`asamp3` and not to the other Alex Sampleton.

### The trap with posts

A post URL embeds its **author's** handle:

```
.../posts/jtestwell_big-news-i-joined-example-care-...
          ^^^^^^^^^ Jordan's own name on LinkedIn: their own post
```

That's a gift: it finds people whose handle you'd never guess. But it cuts the
other way, because a company posting *about* someone embeds the **company's**
handle:

```
.../posts/examplecare_before-joining-our-team-jordan-testwell-spent-...
          ^^^^^^^^^^^ the company's name, not Jordan's
```

Take it blindly and you save the company as a person's profile. So the author is
checked first. Exa titles posts as `"<post text> | <Author>"`, and the name is only
used when the author *is* your person.

### Names it won't even search

Scraped rosters are full of `Investor Relations`, `Who We Are`, `Our Team`.
Those are skipped before a search is spent, because they can only ever produce
a false match.

Credentials are taken off before comparing, so `Casey Sampleton, DPA` and `Jordan
Testwell, MSW, LCSW` are matched as people and not as someone whose last name is
"LCSW".

**An empty cell is honest. A wrong cell is a wrong message.** Nobody checks it
again, because the row looks finished.

---

## Commands you'll actually use

```bash
# Spot-check the matcher on one person, no file needed
python -X utf8 -m scripts.enrich_linkedin --name "YOUR NAME" --company "YOUR COMPANY"

# Full list
python -X utf8 -m scripts.enrich_linkedin \
  --input data/speakers.csv --output data/speakers-linkedin.csv

# Test on 10 rows before committing your quota to 500
python -X utf8 -m scripts.enrich_linkedin \
  --input data/speakers.csv --output data/test.csv --limit 10

# Second pass: only retry rows still missing a URL (safe to re-run any time)
python -X utf8 -m scripts.enrich_linkedin \
  --input data/speakers-linkedin.csv --output data/speakers-linkedin.csv --only-missing

# Got interrupted? Same command resumes from the checkpoint.
# Start clean instead:
python -X utf8 -m scripts.enrich_linkedin --input ... --output ... --no-resume
```

| Flag | What it does |
|---|---|
| `--input` / `--output` | CSV in, CSV out. Safe to use the same path for both. |
| `--name` / `--company` | Single lookup, no file needed |
| `--only-missing` | Skip rows that already have a `linkedin_url` |
| `--limit N` | First N rows only. **Use this first.** |
| `--workers N` | Parallel lookups, default 4 |
| `--no-resume` | Ignore the checkpoint, start clean |

---

## It resumes

Progress is checkpointed to `<output>.checkpoint.json` every 10 lookups. Kill it
with Ctrl-C, close the laptop, lose the wifi, then run the same command and it
picks up where it stopped instead of re-spending quota on names it already did.

Delete that file (or pass `--no-resume`) to force a clean run.

---

## What you get back

The same CSV, with these columns filled in on matched rows:

| Column | Value |
|---|---|
| `linkedin_url` | The profile URL, or empty |
| `confidence` | `confirmed` = name and employer both verified in the profile. `probable` = person verified, but you gave no company to check against |
| `evidence` | Which engine matched it, and what was verified |
| `next_action` | `outreach` |

If a row comes back empty, the reason is worth reading. The script prints one
per miss:

| Reason | What happened |
|---|---|
| `employer-not-in-profile` | Found someone with that name, but nothing ties them to that company. Usually a different person with the same name. |
| `profile-title-is-a-different-person` | The profile belongs to someone else entirely. |
| `post-written-by-someone-else` | The only hit was a post *about* them by another account, so the handle isn't theirs. |
| `skipped-not-a-person` | The "name" is a page title or org (`Who We Are`), never searched. |
| `not-a-profile-url` | Results were company pages or articles, no personal profile. |

Rows that didn't match are left exactly as they were. Nothing is deleted, nothing
is overwritten with a guess.

---

## Realistic hit rates

Depends almost entirely on who's on your list.

- **Executives and founders at known companies:** high. They keep their profiles up to date.
- **Clinicians, public-sector staff, academics:** much lower. Many have no public profile, or one under another name.
- **Anyone with a very common name and no company:** low. There is nothing to tell them apart.

If a run comes back mostly empty, check in this order:

1. **Is `organization` populated?** This is usually the fix.
2. **Are your keys live?** The script prints `Engines: Exa N key(s), Tavily N key(s)` on start, and warns at the end if Exa ran dry mid-run.
3. **Are the "names" actually names?** Scraped rosters are full of `Who We Are`, `Investor Relations`, `Our Team`. Those are skipped automatically, but they'll show as misses.

---

## Feeding the binder

`linkedin_url` is what the binder reads. A card with an address gets a **LinkedIn**
button. Fill in `why` and `message` after this step.

```bash
# enrich, then rebuild
python -X utf8 -m scripts.enrich_linkedin --input data/speakers.csv --output data/speakers-linkedin.csv
python -X utf8 -m scripts.build_binder --config data/my-binder.json --output dist/my-binder.html
```

Point the `csv` of the list in your binder config at the new file.

---

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `No EXA_API_KEY or TAVILY_API_KEY found` | Keys aren't in `.env`, or you're running from outside the repo root |
| Everything returns `-` | Usually spent keys. The startup line shows how many were loaded; a 402/429 retires a key silently and rotates on |
| `UnicodeEncodeError` on Windows | You dropped the `-X utf8`. Names have accents; keep the flag |
| Matched the wrong person | Empty the cell and report it. The check is in `scripts/linkedin_match.py` |
| Slow | Raise `--workers`, but free accounts are limited in speed; 4 to 8 works well |
