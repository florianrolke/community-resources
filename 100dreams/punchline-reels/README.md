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
writes several folders deep. Every script prints its options with `--help`.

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

To look at the page without rendering: `cd examples/and-the-rent/page` and `npx --no-install hyperframes@0.8.155 preview`.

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

A reel folder is plain data (`reel.json`, prompts, pictures, voice files), and you may get one from someone else. The
scripts treat it as untrusted and stop, with a message, instead of doing any of this:

- **Writing outside the reel.** Every id that becomes part of a file name (still ids, line numbers, take names) may
  hold only letters, digits, `_` and `-`. An id like `../../x` stops the script.
- **Sending your files away.** A prompt must be a `.txt` file and a picture a `.png`, `.jpg`, `.jpeg` or `.webp` file,
  inside the kit folder or the reel folder, so a `reel.json` cannot make `generate_stills.py` upload your `.env` or any
  other file.
- **Running code in the page.** The title is escaped, every number is forced to a number, every color must be `#hex`,
  `rgb()` or `rgba()`, and every picture name is checked, so `reel.json` cannot put a script or an outside web address
  into the page.
- **Running a program it brought along.** `render.py` starts HyperFrames without a shell, from your PATH only, with
  fixed arguments, and refuses to render while the reel or page folder holds a `package.json`, `node_modules`, `.npmrc`
  or a program file (`.cmd`, `.bat`, `.exe`, `.ps1`, `.sh` ...). Your render name may hold letters, digits, spaces and
  `. _ - ( )` only.
- **Changing your settings.** Only the kit folder's own `.env` is read; a `.env` inside a reel folder is ignored.
- **Leaking your keys.** Service addresses must be https:// (or your own computer), a redirect is refused so a key is
  sent to that one address only, and a picture address returned by the image service must be https://.

The page loads one animation library (GSAP 3.14.2, pinned with an integrity hash) and two web fonts from public
addresses while it renders. Still look at what you were given before you run it.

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
