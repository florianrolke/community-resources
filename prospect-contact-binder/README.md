# Contact binder

Turn a list of people you want to meet into one beautiful page: a cover with a photo, a card for every person, why this
person is on the list, and what to write first.

![The contact binder: a card for each person with role, company, reason, first message and status](assets/preview-cards.jpg)

It is one HTML file. It opens with a double click, prints well, and works on a phone. Every person and company in the
pictures and in `examples/` is invented.

**See it now, without installing anything:** download this folder and double-click
[`examples/example-binder.html`](examples/example-binder.html).

## What you get

- **A cover** with a photo of the city, the event and the date
- **A card per person**: name, role, company, why this person, the first message
- **Search and filters** by list, confidence, status and contact
- **A status** on every card: not contacted, message sent, replied, meeting set, not now. Plus a line for your note
- **Buttons** to open the message as a draft in your mail program, to copy it, and to open the LinkedIn page
- **An honest mark** on every contact: confirmed, check first, or verify before writing
- **A clean print version**, four people to a page

Nothing is sent from the page. You read every message and press send yourself.

![The cover of the contact binder](assets/preview-cover.jpg)

## First use in ten minutes

You need Python 3.10 or newer. No key and no installation for this part. On a Mac, write `python3` instead of `python`
and `python3 -m pip` instead of `pip`.

```bash
git clone https://github.com/florianrolke/community-resources.git
cd community-resources/prospect-contact-binder
python -X utf8 -m scripts.build_binder --config examples/binder.example.json --output dist/demo.html
```

Double-click `dist/demo.html`. That is the example, built on your own computer.

Now your own people. Open this folder in Claude Code and say:

> Read SKILL.md. I am going to [event] in [city] on [dates]. Here are the people I want to meet: [names, roles,
> companies]. I do [what you do]. Make my contact binder.

Or do it by hand:

1. Copy `examples/speakers-sample.csv` to `data/people.csv` and replace the rows. A spreadsheet program is fine.
2. Copy `examples/binder.example.json` to `data/my-binder.json`. Change the title, the date, the city and the `csv` path.
3. Run the build line again with `--config data/my-binder.json --output dist/my-binder.html`.

All settings and columns are explained in [docs/configuring.md](docs/configuring.md).

## Get the names from a conference website (optional)

This part needs one installation:

```bash
pip install -r requirements.txt
playwright install chromium
python -X utf8 -m scripts.scrape_conference_roster --url https://YOUR-CONFERENCE.com/speakers --event-name "Your Conference 2027" --output data/speakers.csv
```

It reads the speakers or sponsors a conference publishes and writes them to a list. If the page is behind a form or a
login, it tells you instead of writing an empty list.

It can also look for the LinkedIn page of each person. That needs a key from Exa or Tavily:
[linkedin.md](linkedin.md).

## What it costs

| Step | Cost |
|---|---|
| Building the binder | free, no key |
| Reading a conference page | free, runs in your own browser |
| Finding LinkedIn pages | a key from [Exa](https://exa.ai) or [Tavily](https://tavily.com). Both had a free allowance when we wrote this; check their pages |
| Finding email addresses (`--emails`) | paid, through Apify. Off unless you ask for it |

## Limits

- Status and notes are saved in the browser on your computer. Another computer or a colleague does not see them. Press
  **Download list** to save them in a file.
- The binder shows what is in your list. It does not know whether a title is still right. Check people marked "check
  first" and "verify before writing" before you write.
- Conference websites differ a lot. Look through the names before you build: a menu entry can end up in the list.
- The page loads two fonts from Google when you are online. Offline it uses the fonts on your computer.
- For several hundred people, tables are faster than cards. `scripts/build_event_binder.py` makes them from the same
  config.

## Responsible use

The binder holds names of real people. Use public, business information for personal, one-to-one outreach with a real
reason. Do not publish a binder on an open address, do not mail in bulk, delete a person on request, and follow the
conference site's terms and the data protection law that applies (GDPR, CAN-SPAM). Nothing sends automatically: read
every draft.

To share a binder with a client, send the file, or put it behind a key: [docs/private-link.md](docs/private-link.md).

## What is in this folder

| Path | What it is |
|---|---|
| `SKILL.md` | the method for Claude Code: who to pick, how to write the reason and the message |
| `examples/` | the finished example, its three lists and its config. All invented |
| `scripts/build_binder.py` | builds the page |
| `scripts/build_event_binder.py` | the table version for long lists |
| `scripts/scrape_conference_roster.py` | reads speakers and sponsors from a conference website |
| `scripts/enrich_linkedin.py` | finds LinkedIn pages and checks them |
| `scripts/enrich_conference_companies.py` | finds people inside sponsor companies |
| `templates/binder.html` | the look. Change the colors at the top |

`data/`, `dist/` and `.env` are ignored by git, so that your list and your keys do not end up online.

## License

MIT for the code and the texts. The photo of Nashville is
["Nashville, TN skyline"](https://commons.wikimedia.org/wiki/File:Nashville,_TN_skyline.jpg) by Quintin Soloviev,
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), made smaller here. Keep the credit or use your own photo.
