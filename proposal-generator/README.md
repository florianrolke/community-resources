# Proposal generator

Turn the notes of a sales call into a proposal page your client enjoys reading. It starts with what they told you, in
their own words, and ends with one clear next step.

![A proposal page: a photo of a desk in front of a timber workshop, the headline "A quote on the table the next day"](assets/preview-cover.jpg)

Claude Code writes the text from your notes. A small script checks it against the notes and builds the page. It is one
HTML file: open it with a double click, print it, or send it. Every person, company and number in the example is invented.

**See it now, without installing anything:** download this folder and double-click
[`examples/example-proposal.html`](examples/example-proposal.html). The notes it was made from are in
[`examples/call-notes.md`](examples/call-notes.md).

## What you get

- **What you told me**: real quotes from the call, and what each one means for the project
- **Why now**, with your client's own dates
- **What you get**: every item says what it is good for
- **A plan** with dates, and **what you need from the client**
- **The price** exactly as you said it on the call, with a fair way out
- **One next step**: a button that opens an email with your client's yes

![Quotes from the call, the reason to start now, the steps and the deliverables](assets/preview-body.jpg)

## The check

Before the page is built, the script compares it with your notes:

- Every quote has to be in the notes, word for word.
- Every amount of money has to be in the notes, or be listed as calculated.
- No placeholder such as `[NAME]` may be left.

When something does not fit, nothing is built and you see the reason. The script cannot judge whether a promise is wise
or a sentence is true. Read the page before you send it.

## First use in ten minutes

You need Python 3.10 or newer. Nothing to install, no key. On a Mac, write `python3` instead of `python`.

```bash
git clone https://github.com/florianrolke/community-resources.git
cd community-resources/proposal-generator
python -X utf8 scripts/build_proposal.py examples/proposal.json --notes examples/call-notes.md
```

Double-click `dist/proposal.html`.

Now your own call. Put your notes or the transcript into `clients/NAME/call-notes.md`, open this folder in Claude Code and
say:

> Read SKILL.md. Make a proposal from clients/NAME/call-notes.md.

Claude shows you the text first. When you agree, it builds the page. The folder `clients/` is ignored by git, so your
clients' words stay on your computer.

## The header

Three kinds, set in `header` in the proposal file:

| `type` | What it needs |
|---|---|
| `plain` | nothing |
| `photo` | one photo. It becomes part of the file |
| `video` | a video that moves when your client scrolls, made with [story-telling-header](../story-telling-header/) |

Look at the video header with its example video, free:

```bash
python -X utf8 scripts/build_proposal.py examples/proposal-with-video.json --notes examples/call-notes.md --output dist/video/index.html
python -m http.server 8000 --directory dist/video
```

Open http://localhost:8000. The video needs an address that starts with http, so a double click is not enough. To send
such a page, put the whole folder online.

![Four moments of the video header while scrolling](assets/preview-video.jpg)

## What it costs

| Part | Cost |
|---|---|
| The page, the check, a plain or photo header | free |
| Writing the text | your normal Claude Code use |
| Your own video header | about $2.90 on your OpenRouter account, see the price table in story-telling-header |

## Limits

- Short notes give a thin proposal. A transcript is best. Ask before you record a call.
- The page is not a contract. For larger projects add your own terms.
- There is no signature and no payment on the page. The button opens an email.
- The page loads two fonts from Google when your client is online.

## Responsible use

Quote only what your client really said, and only to them. Do not invent deadlines, results or other clients. A proposal
page holds private information: send the file, or use an address that only your client has and that is behind a password.
If a picture or video is made with AI, say so where it could be taken for a real place or person.

## What is in this folder

| Path | What it is |
|---|---|
| `SKILL.md` | the method for Claude Code: how to read a call and write the proposal |
| `examples/` | invented call notes, the proposal made from them, and the finished page |
| `scripts/build_proposal.py` | the check and the page builder |
| `templates/proposal.html` | the look. Change the colors at the top |

## License

MIT
