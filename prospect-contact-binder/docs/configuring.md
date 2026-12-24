# Settings and columns

A binder needs two things: a list (CSV) and a config (JSON). `examples/` has both.

## The columns of a list

Only `person_name` is required. Leave out what you do not know.

| Column | What it does |
|---|---|
| `person_name` | The name on the card. A row without a name but with an `organization` becomes a row in the company table |
| `title`, `organization` | Role and company |
| `role_type` | A small label, for example `speaker` or `sponsor` |
| `why` | "Why this person". One or two sentences |
| `subject`, `message` | The first message. Without them the text from `pitches` in the config is used |
| `email` | Shows the "Write email" button |
| `linkedin_url`, `website` | Buttons. Only addresses that start with `http` are used |
| `confidence` | `confirmed` (green), `probable` (amber, "check first") or `weak` (red, "verify before writing") |
| `status` | Where you are with this person. Empty means "Not contacted" |

The other columns come from the research scripts. The binder ignores them.

Fill in `why`, `subject` and `message` after the research steps.

## The config

| Setting | Needed | What it does |
|---|---|---|
| `title` | yes | Name of the event or the project |
| `sections` | yes | Your lists, see below |
| `splash_title` | no | Title on the cover. `<br>` starts a new line |
| `subtitle` | no | Small line above the title |
| `splash_sub` | no | Sentence on the cover |
| `event_dates`, `venue`, `city` | no | Line under the title |
| `hero_image` | no | Cover photo, a file on your computer. Without one the cover is navy |
| `hero_credit` | no | Name of the photographer |
| `owner` | no | "Built on ... for ..." at the end |
| `sender` | no | `name` and `signature` for the messages |
| `pitches` | no | Message templates |

### A list in `sections`

| Setting | Needed | What it does |
|---|---|---|
| `id` | yes | A short word, for example `speakers` |
| `label` | yes | Heading above the cards |
| `csv` | yes | Path to the list, seen from this folder |
| `blurb` | no | A sentence beside the heading. Say why this list matters |
| `why` | no | A reason for every person of this list who has none of their own |
| `pitch` | no | Which template from `pitches` to use |

`columns`, `console`, `console_sub`, `legend` and `tag` are only for the table version.

### Message templates

A message written for one person is better. A template helps while you are still collecting.

```json
"pitches": {
  "speaker": {
    "subject": "Your session at {event}",
    "body": "Hi {first},\n\n...\n\n{signature}",
    "linkedin": "Hi {first}, ..."
  }
}
```

You can use `{first}` `{name}` `{title}` `{company}` `{event}` `{dates}` `{city}` `{sender}` `{signature}`. The template
called `default` is used when a list names none. `linkedin` is only for the table version.

## The cover photo

A real photo of the host city makes the binder feel made for this trip. Wikimedia Commons has free photos of most
cities. Ask Claude Code: "Find a photo of [city] on Wikimedia Commons that I may use, about 2000 pixels wide, save it in
`assets/` and tell me the photographer and the license."

- Name the photographer in `hero_credit`. Most free licenses ask for it.
- Evening photos work best behind white text.
- About 2000 pixels wide is enough. The photo becomes part of the file, so a huge photo makes a huge file.

## The table version

```bash
python -X utf8 -m scripts.build_event_binder --config data/my-binder.json --outdir dist/my-tables
```

It makes a folder with a start page and one page per list. A list with `"console": true` gets buttons for a Gmail draft
and for LinkedIn on every row. The others are plain tables that you can search and sort.

## Colors and fonts

Open `templates/binder.html`. The colors are in the first lines of the style section, from `--navy` to `--soft`.

## When something is wrong

| What you see | What to do |
|---|---|
| `skipped ...: not found` | The `csv` path is wrong. Run the command from this folder |
| The cover is plain navy | The photo was not found, or it is not a JPG, PNG or WebP |
| `UnicodeEncodeError` on Windows | Add `-X utf8` after `python` |
| Strange letters in a name | Save the list as "CSV UTF-8" in your spreadsheet program |
| The status is gone | It is saved in the browser where you set it. Private windows forget it |
