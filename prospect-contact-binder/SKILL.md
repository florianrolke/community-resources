---
name: contact-binder
description: Turn a list of people into a contact binder, one HTML page with a cover photo and a card per person (role, company, why this person, first message, status), with search, filters and a clean print version. Use when someone says "make a contact binder", "who should I meet at this event", "prepare me for the conference", "turn this list into something I can send to my client", or gives a conference website or a list of names.
---

# Contact binder

The binder answers three questions for every person: who is it, why this person, what do I write first. A list without
the second answer is a phone book. Spend your time there.

## Rules

1. **Never invent a person, a title, an address or a fact.** An empty field is fine. A wrong one leads to a message to a
   stranger.
2. **Nothing gets sent.** You write drafts. The user reads them and sends them.
3. **Mark how sure you are.** `confirmed`: read on an official page, and you can name the page. `probable`: one source, or
   sources that disagree. `weak`: a search result that nobody checked.
4. **Paid steps need a yes.** `--emails` uses paid Apify runs. Say what it may cost and wait.
5. **Real people's data stays private.** Keep lists in `data/` and results in `dist/`; git ignores both. Never publish a
   binder on an open address.

## Steps

### 1. Ask what is missing

- Which event, where, when?
- What does the user offer, in one sentence, and what proof do they have?
- What would be a good result: a meeting, a client, a partner?

### 2. Get the names

A list from the user is best. From a conference website:

```bash
python -X utf8 -m scripts.scrape_conference_roster --url URL --event-name "NAME" --output data/speakers.csv
```

Read the result. Take out rows that are not people or companies. If the page is behind a form, tell the user which page
it is, so that they can fill in the form.

### 3. Add LinkedIn pages if there is a key

```bash
python -X utf8 -m scripts.enrich_linkedin --input data/speakers.csv --output data/speakers.csv --limit 10
```

Look at the ten results before you run the rest. Do this step before step 4.

### 4. Choose and write

Fewer people with a good reason beat a long list. For each person fill in these columns:

| Column | How |
|---|---|
| `why` | One or two short sentences. The fact about this person first, then why it matters for the user's offer. "Speaks about missed appointments. A reminder video is a small test with a number behind it." |
| `subject` | Three to seven words about their topic, not about the offer |
| `message` | 40 to 80 words, see below |
| `confidence` | `confirmed`, `probable` or `weak` |
| `status` | Leave empty for "Not contacted" |

**The message**

1. Greeting with the first name.
2. One thing that is true only for this person: their session, their new location, their role at the event.
3. What the user does, in one sentence, tied to that thing.
4. One small question that is easy to answer.
5. The user's name and company.

No compliments without content, no "I hope this finds you well", no list of services, no pressure. If the first sentence
would fit fifty other people, write it again. Use the user's own words where you have them.

### 5. Write the config and build

Start from `examples/binder.example.json`. Every setting is in `docs/configuring.md`. Put the file into `data/`.

```bash
python -X utf8 -m scripts.build_binder --config data/my-binder.json --output dist/my-binder.html
```

Use a photo of the host city that the user may use, about 2000 pixels wide, and name the photographer in `hero_credit`.
`docs/configuring.md` says where to find one.

### 6. Check before you hand it over

- Open the page. Read five cards out loud, also one from the end of the list.
- Every `why` is a fact you can point to.
- No message has a placeholder such as `[what you do]` or `{first}` left in it.
- Every person marked `weak` is really worth checking. Otherwise take the row out.
- Look at the print preview.

Then tell the user how many people are in it, how many are confirmed, and which ones to check first. Mention that status
and notes stay in their own browser, and that "Download list" saves them.
