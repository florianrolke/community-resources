# Punchline Reels

Funny 30-second vertical reels (1080 x 1920) made from still pictures. No camera and no actors. A short skit plays
like a phone video: someone says the sentence everyone has heard ("I'm going to follow my dream."), someone else gives
the honest objection ("And the rent?"), and the answer is a hard fact. Then the picture freezes, a gold wipe opens a
card world that answers the usual objections one by one, and the skit comes back for a payoff where the objector wants
the same thing.

Examples, made with this kit:
[examples/and-the-rent/and-the-rent-example.mp4](examples/and-the-rent/and-the-rent-example.mp4) (34.8 s, a family
dinner, about 10 MB) and
[examples/with-that-accent/with-that-accent-example.mp4](examples/with-that-accent/with-that-accent-example.mp4)
(35.9 s, a woman and her own reflection, about 9 MB).

## Who it is for

People who want a short, funny video about something real (a contest, an offer, an event) and have no camera, no
actors and no editor. You need a computer that can run Node.js and Python. Plan an afternoon for your first reel.
The kit sits in a folder of free resources for people entering 100 Dreams, and the example is about 100 Dreams, but the
method works for any topic with clear facts.

## What you get

| Path | What it is |
|---|---|
| `SKILL.md` | the method: the comedy formula, the fact gate, pictures, voices, timing, cards, sound, checks |
| `scripts/` | the pipeline, plain Python: stills, voices, timing, events, sound, page, render, checks |
| `template/` | the page (`page/`), a starter `reel.json`, fill-in prompts for every picture, `SCRIPT-TEMPLATE.md` |
| `examples/and-the-rent/` | the first example: script with sources, prompts, the 13 pictures, `reel.json`, the voice timing, the video |
| `examples/with-that-accent/` | the second example, built from the template: script with sources, prompts, pictures, `reel.json`, timing, the video |

You edit one file per reel, `reel.json`: the lines, the voices, the pauses, which picture shows when, and the cards.
The pictures go in `stills/`, the voice files in `voice/`. You do not need to touch the code.

## What to install

- Node.js 18 or newer (for HyperFrames, which turns the page into video). Then run once:
  `npx hyperframes@0.8.155 --version` (downloads HyperFrames; its first render also downloads a headless browser)
- Python 3.10 or newer, then `pip install -r requirements.txt`
  (`faster-whisper` is optional: it ranks voice takes and measures word times; its first run downloads a model)
- `ffmpeg` and `ffprobe` on your PATH (or set `FFMPEG` and `FFPROBE` in `.env`)
- For your own reel, keys only if you use these services: a Fish Audio API key for the voices, and a key for any image
  service that speaks the OpenAI images API (its address must be https://, or http://localhost or
  http://127.0.0.1 for a server on your own computer). Copy `.env.example` to `.env` in the kit folder and fill in
  what you use; the scripts read only that `.env`. No key ships with this folder, and `.gitignore` keeps `.env` out of
  git.

On Windows, run the commands below in PowerShell or Git Bash. Always start Python with `python -X utf8`, and keep the
kit in a short folder near the top of a drive: Windows limits paths to 260 characters, and a render
writes several folders deep. Keep it where no folder above it holds a `node_modules` folder (npx would search those
for programs, so `render.py` refuses to start there). Every script prints its options with `--help`.

## Render the example first ($0, about 5 minutes)

The example ships with its pictures and its voice timing, but not with the voice audio (see "Limits"). These commands
build the page with a silent stand-in voice and the synthesized sound effects, and render it:

```text
python -X utf8 scripts/assemble.py examples/and-the-rent --stand-in
python -X utf8 scripts/events.py examples/and-the-rent
python -X utf8 scripts/sound.py examples/and-the-rent
python -X utf8 scripts/build_page.py examples/and-the-rent
python -X utf8 scripts/render.py examples/and-the-rent
python -X utf8 scripts/check.py examples/and-the-rent
```

The MP4 lands in `examples/and-the-rent/render/`. It has the same picture and timing as the example video, without the
voices. `events.py` prints two warnings (a short end card and one small line with little reading time): the example
keeps the timing of the original. Your own reels should pass without them.

To look at the page without rendering: `python -X utf8 scripts/render.py examples/and-the-rent --preview` (it opens
the HyperFrames preview in your browser; Ctrl+C stops it). Start the preview only this way: it runs the same safety
checks as a render.

## Make your own

1. Start a reel: `python -X utf8 scripts/new_reel.py reels/my-reel`
2. Write `reels/my-reel/SCRIPT.md` first: the premise, the lines, and the fact gate (every claim checked against a
   written source, with the source sentence). `SKILL.md` explains the formula.
3. Put your lines into `reels/my-reel/reel.json` and see the timing at $0 with stand-ins:

   ```text
   python -X utf8 scripts/make_placeholders.py reels/my-reel --stills --voice
   python -X utf8 scripts/assemble.py reels/my-reel
   python -X utf8 scripts/events.py reels/my-reel
   python -X utf8 scripts/sound.py reels/my-reel
   python -X utf8 scripts/build_page.py reels/my-reel
   python -X utf8 scripts/render.py reels/my-reel
   ```

4. Pictures. Fill in the prompts in `reels/my-reel/prompts/` (portraits first), then either
   `python -X utf8 scripts/generate_stills.py reels/my-reel --dry-run` and
   `python -X utf8 scripts/generate_stills.py reels/my-reel ref-dreamer ref-skeptic`, check them, then `... all`;
   or make them in any image tool and save each as `reels/my-reel/stills/<id>.png`. Check every picture at full size.
   The template's ids (`k01`, `c01`, `s01` ...) are only a start: use your own ids and prompt file names, and list
   them in `reel.json` "stills" and in the shots and cards that show them. A redo gets a new id or a `-v2` file.
5. Voices. Find candidates with `python -X utf8 scripts/voices.py search "calm narrator"` and hear them on one of your
   lines with `python -X utf8 scripts/voices.py audition reels/my-reel <id> <id> --text "<line>"`; listen to each
   yourself for the accent. Put the ids into `reel.json`, then `python -X utf8 scripts/voice_takes.py reels/my-reel
   --dry-run`, then without `--dry-run` (three takes per line; if it lists missing takes, run it again), then
   `python -X utf8 scripts/pick_takes.py reels/my-reel`. Or record or generate each line anywhere and save it as
   `reels/my-reel/voice/<n>.wav`. Then `assemble.py` again (it prints the length against the 30 to 36 s target) and
   `python -X utf8 scripts/words.py reels/my-reel` (it marks lines to check by ear).
6. Run `events.py`, `sound.py`, `build_page.py`, `render.py` and `check.py` again. Look at every frame in the checks
   folder, then watch the MP4 on a phone with sound.

Work in the same reel folder all the way. Your real files win over the stand-ins, so you can replace pictures and
voices one at a time. Nothing you make is overwritten: a retake of a picture becomes `<id>-v2.png`, a new voice pick
`voice/<n>-v2.wav`, a new render `<name>-v2.mp4`, and the newest picture and voice are used. The files the scripts build
(`timing.json`, `voice-track.wav`, `words.json`, `events.json`, `sfx-track.wav`, `page/`) are rebuilt in place each
time. After any voice change run `assemble.py`, `words.py` and then the rest of the chain; `events.py` warns if the word
times belong to an older voice track.

Or open this folder in Claude Code or Codex and ask:

```text
Read SKILL.md and examples/and-the-rent/SCRIPT.md. Make a new Punchline Reel about <topic>, with <who wants it>
and <who objects>. Here is my source: <link or file>. Show me the script and the fact gate first, before any
picture or voice is made.
```

## Running someone else's reel

Treat a reel folder from someone else like a program, not like a document. Before you run any script on it, read its
`reel.json` and look through the folder. The kit refuses the traps listed below, but it is not a sandbox: it does not
make running unknown files safe in general.

What the scripts check, and refuse with a message:

- **Ids that become file names** (still ids, line numbers, take names, voice ids): letters, digits, `_` and `-` only,
  so `../../x` cannot write outside the reel.
- **Files that `reel.json` names** (`prompt`, `use`, references, a line's `file`, `words`): prompts must be `.txt`,
  pictures `.png`, `.jpg`, `.jpeg` or `.webp`, voice files `.wav`, word times a plain `.json` name, and each must lie
  inside the kit folder or the reel folder. `generate_stills.py` uploads only such files.
- **Links**: a reel folder (or the kit's template folder) that holds a symbolic link or a junction anywhere inside it
  is refused, because a script could write through it to a file elsewhere.
- **The page itself**: a `page/` folder that comes with a reel is never used as it is. Before every render and every
  preview, `render.py` builds the page again: `index.html`, `scene.js`, `studio.js`, `events.js`, `hyperframes.json`,
  `meta.json`, the grain and the audio are written fresh from the kit's `template/page/` and your reel. Edits to the
  page belong in `template/page/`.
- **What reaches the page**: the title is escaped, numbers are forced to numbers, palette colors must be `#hex`,
  `rgb()` or `rgba()` (text colors may also be `var(--name)`), and picture names, card types, visual kinds and ease
  names must match fixed lists or patterns. The page loads only GSAP 3.14.2 (pinned with an integrity hash) and two
  Google fonts from the web.
- **HyperFrames** (render and `--preview`): started without a shell, found on your PATH only, with checked arguments,
  and on Windows without looking in the current folder. It does not start when the page folder holds anything besides
  what `build_page.py` and HyperFrames write, when the reel folder holds npm files (`package.json`, `node_modules`,
  `.npmrc` and the like), or when the page folder or any folder above it holds a `node_modules` folder. Your render
  name may hold letters, digits, spaces and `. _ - ( )` only.
- **Settings**: only the kit folder's own `.env` is read.
- **Keys**: service addresses must be `https://` (or `http://localhost` / `http://127.0.0.1` for a server on your
  computer), redirects are refused, and a picture address returned by the image service must be `https://`.
- **Size**: a reel longer than 180 s is refused, and pauses (0 to 10 s), voice speeds (0.5 to 2) and gains (-30 to
  30 dB) must stay in range.

What the kit does not check: the pictures and sounds themselves (they are opened by Pillow, soundfile and ffmpeg), what
your browser does with the preview, your own Node, npm and PATH setup, and anything outside these scripts.

## Costs

| Step | What the examples used |
|---|---|
| Pictures | "And the Rent?": 13 generations (3 portraits, 10 scenes), no retakes. "With That Accent?": 13 generations (1 portrait, 9 scenes, 3 retakes) plus two pictures reused from the first example. The price depends on your image service, and some charge more for a picture made with reference pictures; `generate_stills.py --dry-run` prints how many of each it will make. Your own tool or your own photos cost nothing here. |
| Voices | 3 takes of every line, then 3 more of each narrator line after the narrator was sped up, on Fish Audio's `s2.1-pro-free` model: $0 on the plan used; check your own plan. Your own recorded voice costs nothing. |
| Timing, sound, page, render, checks | $0, all on your computer |

Rendering the 35 s example took about 2.5 minutes on a Windows laptop with 2 workers (`render.py --workers 1` is
slower and lighter). Each render writes a raw file of about 140 MB (`render/raw.mp4`) and a leveled copy of the same
size under your name; the leveled copy is the one to post.

## Limits

- The examples' voice audio is not included. The voices are Fish Audio library voices, and their audio stays with Fish
  Audio's terms. The example video shows them; the rebuilt example renders with a silent stand-in, and your own reel
  uses your own voice files.
- The picture service is your choice, and so is its quality. The method only works if you check every picture at full
  size and redo the bad ones (hands, faces, stray text).
- Word times from `words.py` are close, not exact. For the final render, check the first word of every line by ear.
- The page needs an internet connection while it renders (it loads its fonts and one animation library from public
  web addresses).
- The sound effects are synthesized in code. There is no music library and no sample pack.
- This kit makes the video. Posting, captions for the post and the facts themselves are your job.
- Made by Florian Rolke. Not affiliated with 100 Dreams, HelpBnk or the 1 Billion Followers Summit. The examples only
  state facts from the public 100 Dreams applicant terms, with the source of each fact in their scripts.
