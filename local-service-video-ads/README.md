# Local service video ads

Vertical 1080 x 1920 video ads of 30 to 40 seconds for local service businesses (restoration, plumbing, roofing, HVAC,
pest control, cleaning), built from photorealistic still pictures that move in code. A homeowner tells how they almost
ignored an early sign, a gold "Did you know?" title teaches one fact, they call the company, the team finds it, fixes
it and documents every step, and the end card shows the logo, the phone number and a Call Now button.

This is the toolkit behind seven ads made for a water and fire damage restoration company. The owner's words on the
next call: "The videos are absolutely insane."

## Why moving stills instead of an AI video model

- **You approve every frame.** Each scene is a still you looked at before it went in. A generated video clip can warp
  hands, faces or the logo halfway through a move.
- **Text, logo and phone number are exact.** Code draws them, so the number is always right and the logo is always the
  real one.
- **The same person in every shot.** Locking one face across 30 stills is reliable. Across many video clips it is not.
- **Cheap fixes.** A bad shot costs one picture to redo, not a whole clip.
- **Exact timing.** Cuts, cards and sounds land on the spoken words because all of them come from one timing file.
- **Repeatable.** Change one line, one picture or the end card, render again, get the same video with that one change.

## Try it in two minutes (free, no keys)

```text
npx hyperframes@0.8.155 --version        (fetches HyperFrames once)
cd template
npx --no-install hyperframes@0.8.155 preview
```

The template is a complete demo of "Just a Little Spot" (a light ceiling stain) with a placeholder company, stand-in
pictures, a silent stand-in voice timed from the script and the synthesized effect track: the logo bug, a week counter,
the "Did you know?" title, attic labels, a countdown ring, a phone call card, a job documentation card, the closing
pair, the call to action and the Call Now end card. It passes `npx --no-install hyperframes@0.8.155 check` as shipped.

## Make your own

1. `python -X utf8 scripts/new_ad.py ads/my-ad`, then write `ads/my-ad/SCRIPT.md`: the homeowner story shape, the hook
   in your customers' own words, one "Did you know?" fact you can stand behind (`template/HOOKS-CHECKLIST.md`).
2. Brand it once: your colors, `logo.png`, name, phone and end-card facts (every spot is marked BRAND in
   `page/index.html`).
3. Put the lines and your Fish Audio voice into `ads/my-ad/ad.json`; preview the timing with
   `scripts/assemble.py ads/my-ad --placeholder` and `scripts/events.py ads/my-ad`.
4. Voice 3 takes per line and keep the liveliest that reads back word for word: `voice_takes.py`, `rank_takes.py`,
   `pick_takes.py`, then `assemble.py` and `words.py`.
5. Pictures with one locked cast and your logo on the technician: `generate_images.py prompts.json --provider openai
   --cast-seeds`, pick the portraits, then the shots (or any image tool, saved as `gen/<shot id>.png`), then
   `prep_assets.py`.
6. Sound: `sfx_from_events.py`. Checks: `sync_gate.py`, `snap_overlays.py` (nothing on a face), `hyperframes check`.
7. Render: `render.py ads/my-ad --tag v1` (raw MP4, a copy leveled to -14 LUFS, a contact sheet). Watch it on a phone
   with sound.

Or open this folder in Claude Code or Codex and ask:

```text
Read SKILL.md and examples/EXAMPLE.md. Make a new ad for my plumbing company called "The Baseboard":
a homeowner thinks a yellowed baseboard just needs paint. Same story shape, one "Did you know?" line,
my end card. Show me the script first, before any voice or picture is made.
```

`SKILL.md` has the full method: the story shape, 14 hard rules learned from real reviews, every command, the anchor
syntax, the template's events, prompt patterns for a locked cast and the logo, the sound rules and the checks.

## What you need

- Node.js (for `npx hyperframes@0.8.155`; its first run also downloads a headless browser)
- Python 3 with `numpy`, `scipy`, `soundfile`, `Pillow` (`pip install -r requirements.txt`); `faster-whisper` for the
  read-back and word times (its first run downloads the whisper model)
- `ffmpeg` and `ffprobe` on your PATH (or set FFMPEG and FFPROBE)
- A Fish Audio API key (`FISH_AUDIO_API_KEY`)
- One image model key of your choice (`OPENAI_API_KEY`, `GEMINI_API_KEY` or `REPLICATE_API_TOKEN`), or any image tool
  you already use, or your own pictures

Copy `.env.example` to `.env` and fill in your keys. No key ships with this folder, and `.gitignore` keeps `.env` out of
git.

## Folder map

| Path | What it is |
|---|---|
| `SKILL.md` | the method, step by step, with the hard rules |
| `scripts/` | the pipeline (voice, timing, events, images, sound, checks, render) |
| `template/` | the demo page (`index.html`, `scene.js`, `studio.js`, `timing.js`, `events.js`), its data (`ad.json`, `sound.json`, `prompts.json`), `SCRIPT-TEMPLATE.md`, `HOOKS-CHECKLIST.md` |
| `examples/EXAMPLE.md` | how "Just a Little Spot" is made with this toolkit, from script to ad copy |

## Costs

| Step | What the original ads show |
|---|---|
| Voice (Fish Audio) | $0 with the `s2.1-pro-free` model; check your own plan |
| Pictures | about 45 to 55 generations per ad, retakes included; price depends on your provider (`--dry-run` prints the count first) |
| Sound, timing, checks, render | $0 (all local) |

Provider prices change; check their pages before you generate.
