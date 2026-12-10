---
name: punchline-reels
description: Make a funny 30 to 36 second vertical (1080 x 1920) reel from still pictures, with no camera and no actors. A three-line skit shot like a phone video (a sentence everyone has heard, an honest objection, an answer with a hard fact), a freeze and a gold wipe into a paper-and-gold card world that answers the usual objections one by one (each objection struck through as its answer lands), and a payoff where the objector wants the same thing, then an end card. Every claim passes a fact gate against a written source. Built as a HyperFrames page drawn from one reel.json, with identity-locked stills from any image tool, three voice takes per line (Fish Audio or your own WAV files), hand-set pauses, and synthesized sound placed from the picture's own event times. Use for "make a funny reel about this contest / offer / event", "a reel like And the Rent?", "answer the usual objections in a short video", or to rebuild, re-time or re-voice a reel made with this method.
---

# Punchline Reels

A Punchline Reel is about 30 to 36 seconds long and has four parts, joined by gold diagonal wipes:

1. **The skit** (about 7 to 8 seconds). Stills move like a hand-held phone video: a REC dot, a clock, a running
   timecode, film grain, word-by-word captions. Three short lines, one picture idea each. It ends on a freeze (PAUSE).
2. **The card world** (about 20 seconds). Cream paper, ink type, gold highlights. A statement card turns the joke into
   the topic; objection cards strike each objection through as its answer lands; step cards and a "what you get" list
   carry the details. Whip pans between cards.
3. **The payoff** (about 3 seconds). Back in the phone video: the objector asks for the same thing, quietly.
4. **The end card**: the name, the key number, the date and place, where to find it. On screen for at least 2.5 s.

Everything is code. `reel.json` holds the lines, voices, pauses, pictures, skit, cards, payoff and end card. The voice
sets the clock: `assemble.py` lays the voice lines on one track with your pauses and writes `timing.json`; `words.py`
measures when each word starts; `events.py` turns every time anchor in `reel.json` into seconds and writes
`events.json`. The page (picture) and `sound.py` (sound) both read that one file, so picture and sound cannot drift
apart. Change one line of the voice, rerun the chain, and every cut, card and sound follows it.

The worked example is `examples/and-the-rent/` ("And the Rent?", 34.8 s). Read its `SCRIPT.md` next to this file.

## 1. The comedy formula

| # | Who | What it does | "And the Rent?" |
|---|---|---|---|
| 1 | Dreamer | A sentence everyone has heard, said in earnest | "Mom, Dad. I'm going to follow my dream." |
| 2 | Objector | The honest objection, short and flat. Not mean, just true | "And the rent?" |
| 3 | Dreamer | The answer, calm, with one hard fact. The objector freezes | "Ten thousand dollars. And help with a Golden Visa." |
| 4 | Narrator | The turn into the cards (before 8.5 s) | "Every dream meets the same objections. This one has answers." |
| 5 to 9 | Narrator | Objection, answer. Objection, answer. Then the name and the fact that makes people stop | "No money?" / "A hundred winners get ten thousand dollars each." ... |
| 10 | Objector | The payoff: the objector wants the same thing | "Is there an age limit?" |
| 11 | Dreamer | The short answer, with a fact, warm | "Eighteen and up, Dad." |

Rules that make it work:

- **The objection is honest.** Line 2 is what a reasonable person would say. The joke is that the answer is a real
  fact, not that the objector is a fool. Never mock the objector.
- **Grown-up humor, no physical comedy.** No falls, spills or slapstick. The joke is in the words, the pauses and the
  faces: the deadpan cut, the fork that stops mid-air, the quiet question at the end.
- **Three skit lines, one picture each.** Each skit line is 3 to 9 words and has one picture idea (a wide shot may get a
  push-in on the speaker).
- **Objection cards are two or three words.** "No money?" "No followers?" "No way in?" The answer is one short line
  with a number or a rule.
- **The payoff turns the objector.** The person who objected wants in. That is the warm laugh at the end.
- **Answers come from the source.** If a fact is not in the source, the line changes or goes. See the fact gate.

More premises in the same shape:

- **"With that accent?"** A woman tells her bathroom mirror she will post her pitch today; her reflection, arms crossed,
  says "With that accent?"; she answers with the rule that accent does not score. Payoff: the reflection asks, "Can I
  be in it?"
- **"Who's going to watch?"** A grandmother tells her grandson she is starting a cooking channel; he asks how many
  followers she has; she answers with the rule that follower count does not count. Payoff: he asks if she needs a
  cameraman.
- **"In this economy?"** A barista tells a coworker she is applying for a small-business grant; the coworker asks "In
  this economy?"; she answers with the grant amount and the deadline from the official page. Payoff: the coworker
  asks for the link.

Write the script in `SCRIPT.md` (from `template/SCRIPT-TEMPLATE.md`) and read it aloud with a timer before anything
else.

### Length: the word budget

30 to 36 seconds holds about 80 to 90 spoken words in 11 to 14 lines, with the narrator at speed 1.1 to 1.16. The two
examples: 85 words in 34.8 s and 80 words in 35.9 s. **Three objection pairs are the maximum**: a reel with four ran
40 s and had to be cut. Budget per line:

| Line | Words |
|---|---|
| each skit line (1 to 3) and each payoff line | 3 to 6 (never more than 9) |
| the turn (4) | about 10 (the series line "Every dream meets the same objections. This one has answers." is 10) |
| an objection | 2 or 3 |
| its answer | 3 to 8 |
| the name and the stop-fact (the "what you get" or "what scores" line) | up to 18 |

`assemble.py` prints the total and the words per second of every line; over 36 s, shorten the longest lines to the
shortest true wording first, then pick shorter takes that still read back, then tighten the pauses.

## 2. The fact gate (before any voice is made)

Every claim, spoken or on screen, is checked word by word against a written source: the official terms, the official
page, a dated press release. Not a summary, not a social post, not memory.

1. Get the source as text and keep the date you read it.
2. For each claim, find the sentence that supports it and write it down next to the claim, with the address.
3. Verdict: supported, changed (use the source's own words: "help with a Golden Visa", not "a visa in Dubai"), or cut.
4. Write the conditions where they apply: "subject to government approval", "paid in two transfers", "closes 23:59 GST".
5. List what you decided not to say (who pays, names of organizers, promises the source does not make).
6. Avoid "anyone", "everyone", "all" and "never" when the source lists conditions. "Open to anyone 18 or older" was
   not true (the terms also ask for a media business or creator plan); it became "18 or older, no upper age limit",
   which is.

The gate is in the example's `SCRIPT.md`. A line that fails the gate is rewritten before voicing, never after.

## 3. Pictures

### People and the identity lock

1. **Reference portraits first**, one per person (`ref-*.txt`): waist up, plain warm wall, soft daylight, exactly one
   person, face in the upper third. Describe the person in one fixed phrase (age, hair, skin, build, one or two
   everyday details, "ordinary and believable, not a model") and the clothes with named colors.
2. Check each portrait at full size and lock it. Then every scene with that person sends the portrait as a reference
   image and repeats the same phrase: "Reference image 1 shows the son. Keep this exact person: the same face, hair,
   age, skin and build (...), wearing the same clothes (...)."
3. Add: "Each person appears exactly once in the image; nobody else is in the image." Image models like to duplicate
   people. Check for it.
4. Another order that works: when the wide shot with everyone is the key picture, make it first (text only), then make
   each reference portrait from it (the wide shot as the reference image), then every scene with the portraits and the
   wide shot. One picture then locks the room and every face.
5. A person and their reflection (or any two of the same person): say in the prompt which one is the reflection and
   that it is framed by the mirror, and for the person's own shots: "No mirror frame and no mirror edge anywhere in the
   image: this is not a reflection." Without that line, image models put the person inside a mirror frame.

### Prompt structure

Every scene prompt is three paragraphs:

1. The identity lock (above), for the people in this shot only.
2. **Scene**: the room in the same words for every shot of that place, then the framing (wide, medium, two-shot), what
   each person does, the expression, and where the faces sit ("in the upper half of the frame, fully inside it"). The
   lower third stays calm: captions and tags go there.
3. **Style**: one fixed paragraph per world, copied word for word. `template/prompts/STYLE-PHONE-VIDEO.txt` for the
   skit (candid phone video, not cinematic), `STYLE-CARD-PHOTO.txt` for pictures of people inside cards (cinematic,
   warm), `STYLE-PLACE.txt` for places and things with nobody in them (a skyline, a desk, a phone; it names no skin,
   hands or bodies, because a style that does invites a stranger into the picture), `STYLE-PORTRAIT.txt` for the
   references.

### Colors

Name the clothing colors and make them belong to the room: tone on tone (warm rust and navy in a warm wood dining
room) or one clear contrast. Name the room's colors too ("the colors are warm wood, amber, cream, rust and navy").

### Checks and retakes

Open every picture at full size before it goes in:

- hands: five fingers, natural;
- faces: natural, the same person as the reference;
- exactly one of each person, and nobody at all in a "no people" picture (look at the edges, windows and the
  background too: a stranger in a skyline picture is the most common miss);
- no stray text, letters, logos or watermarks;
- clothes as prompted.

A bad picture is redone under a new name (`generate_stills.py <reel> d02 --retake` writes `d02-v2.png`), and the
newest take is used from then on. The old take stays; to go back to it, set `"use": "d02.png"` on that still. If a
stranger stands only at one edge, framing the shot past them (`cam`) is a fix that costs nothing.

### Provider

`generate_stills.py` speaks the OpenAI images API (`/images/generations`, and `/images/edits` with reference images),
which many services offer. Set `IMAGE_API_KEY`, and `IMAGE_API_BASE` and `IMAGE_MODEL` for your service. Or paste the
prompt files into any image tool, attach the portraits it names, and save the result as `stills/<id>.png`. The scripts
after that only look at the files. Any size works; `build_page.py` crops to 9:16 (1152 x 2048), keeping the center.

## 4. Voices

- **One voice per character.** A young voice for the dreamer, an older or drier one for the objector, a clear narrator.
  The same person in two roles (a woman and her reflection) keeps one voice, with the second role slower and flatter.
- **Finding voices.** `voices.py search "warm female" --tag female` lists Fish Audio library voices (free, nothing is
  generated); hear their samples on fish.audio. `voices.py audition <reel> <id> <id> <id> --text "<the role's hardest
  line>"` records that one line per candidate into `auditions/` and prints length, median pitch, pitch range and
  read-back. Listen to every audition yourself: no script can hear an accent, and the accent is what gives a voice
  away. Pick voices that sound clearly apart (the son measured 117 to 155 Hz, the dad 77 to 86 Hz). Never use a voice
  that clones a real person, a celebrity or a named character.
- **Write numbers as words** in `"say"` ("ten thousand dollars", "One Hundred Dreams"); the screen keeps `"text"`.
- **Three takes per line, then rank and pick.** `voice_takes.py` records takes a, b, c. `pick_takes.py` keeps the take
  that reads back word for word (offline Whisper) and, among those, the livelier one; for a deadpan line set
  `"pick": "flat"` and it keeps the flattest. Listen to the top two of every skit line yourself; override with
  `pick_takes.py <reel> 3=c`. To try again (new speed, new wording), record new takes under new letters
  (`voice_takes.py <reel> --lines 5,6 --takes d,e,f`) and pick among them (`pick_takes.py <reel> --lines 5,6 --takes
  d,e,f`): the new pick is saved as `voice/5-v2.wav` and `assemble.py` uses the newest file of each line. (`"file"` on
  a line forces one particular file; leave it out normally.)
- **Missing takes.** `voice_takes.py` tries a failed take three times, goes on, and ends with the list of takes it is
  missing (exit code 1); run it again to fill the gaps. `pick_takes.py` refuses to pick while any take is missing and
  lists them, so a half-finished set never ends up in `voice/`.
- **Hand-set pauses** (`reel.json` "pauses"). The comedy lives here. Numbers that worked: 0.30 s at the start,
  0.30 to 0.32 s between skit lines, 0.75 s before the turn into the cards, 0.30 s between an objection and its answer,
  0.36 to 0.40 s between cards, 0.55 s before the payoff, 0.32 s inside the payoff. `maxpause` 0.24 s shortens long
  gaps inside a line. `tail` is the time after the last line; it must leave the end card fully on screen for at least
  2.5 s (`events.py` prints the hold).
- **Narrator speed.** The example's narrator runs at 1.1 to land the turn before 8.5 s and the reel under 35 s.
- **Your own voice.** Record each line as `voice/<n>.wav`. Any sample rate works.

## 5. The timeline: `reel.json` and time anchors

Every time in `reel.json` is an anchor, so it moves with the voice:

| Anchor | Means |
|---|---|
| `12.5` | a plain time in seconds |
| `"line:5"`, `"end:3+0.40"` | the start of line 5; 0.40 s after line 3 ends |
| `"word:3:7-0.06"` | word 7 of line 3 (counted from 0, in the spoken "say" text), 0.06 s early |
| `"words:4:0:3-0.03"` | the starts of words 0, 1, 2 of line 4 (for a row of card words, one per word) |
| `"ev:wipe1+0.55"` | a named event: `wipe1`, `wipe2`, `wipe3` (the gold wipes), `freeze`, `scene` |
| `"+0.12"` | relative to the thing it belongs to (a shot's start, a card's start, the end card's start) |
| `{"max": [a, b]}` | the later of two anchors |

Offsets need a decimal point: write `+1.0`, not `+1`.

Cuts land 0.06 s before the word they belong to (0.12 to 0.14 s before a new speaker). The first card's rows land on
the narrator's words, so the paper is empty for the moment between the wipe and the first word (about half a second);
to fill it, start the first row at `"ev:wipe1+0.20"` instead. Card words land 0.03 s
before they are spoken. Gold highlights sweep 0.10 to 0.12 s after their word. Text nobody speaks (small lines, pills,
the condition under a list item) has to be read, and the cards are short: land it with the answer's first word, not
after the last one. `events.py` warns when such text has less than 1 s on screen.

### `reel.json` sections

- `title`, `colors` (`ink`, `paper`, `gold`, `gold2`, `goldl`, `cream`, `muted`), `voices` (`reference_id`, `speed`,
  optional `gain_db`), `lines` (`n`, `voice`, `text`, optional `say`, optional `"pick": "flat"`, optional `file`: the
  voice file for this line when it is not `voice/<n>.wav`), `pauses`, `stills` (`id`, `prompt`, optional `refs`,
  optional `use`), optional `words` (which word-time file to use, default `words.json`), `sound`
  (`voice_lufs_if_silent`, used when the voice is a silent stand-in).
- **Reruns.** Work in one reel folder from start to finish. What you make is never overwritten: a new picture take
  becomes `d02-v2.png`, a new voice pick `voice/5-v2.wav`, a new render `<name>-v2.mp4`, and the newest picture and
  voice file are used. What the scripts build is rebuilt in place on every run: `timing.json`, `voice-track.wav`,
  `words.json`, `events.json`, `sfx-track.wav`, `page/`. `events.py` checks every row of the word times against the
  current `timing.json` and falls back to an estimate, with a warning, for any row from an older voice track; so after
  any voice change run `assemble.py`, then `words.py`, then the rest. Hand fixes to word times go into `words.json`
  after the last `words.py` run, or into a file of your own named in `"words"`.
- `skit` and `payoff` (the phone video): `clock` (the text top right), `timecode_start` (seconds, payoff only),
  `shots` (`still`, `at`, `cam` = [x, y, zoom] with x and y from 0 to 1 in the picture and zoom 1 = fill the frame,
  optional `move` with `at`, `dur`, `ease`, `to`), `captions` (per line: `top` in pixels, `rows` of words, a `*` in
  front of a word makes it gold, optional `until`), `tags` (answer chips with a check mark: `at`, `text`, `note`,
  `top`), `freeze` (skit only), `wipe` (when the gold wipe to the next world starts).
- `cards`: `whip` (whip pan length, 0.44 s), `wipe`, `scenes`. Each scene has `type` and `at` (the first scene starts
  at the first wipe):
  - `statement`: `rows` of big words (`words`, `at`, `top`, `size`, optional `gold` = [[word index, time]], `rise`,
    `color`), optional `small` lines, optional `polaroid` (a still from the skit dropping in), optional `visual`.
    A statement card works at any position, for example again at the end as a closing card.
  - `small` lines: `text`, `top`, `size`, `at`, and optionally `"pill": true` (a gold pill), `"addr": true` (a dark
    pill, good for a web address), `color` and `ls` (letter spacing).
  - `objection`: a `question` (`text`, `size`, `at`, `strike`: when the line goes through it, optional `top`), then
    `rows`, `small`, `visual` as above.
  - `steps`: an `intro` (rows, or a struck question), then numbered `steps`, each with `at`, a `title` row, an
    optional `sub` line and an optional `still` in a panel (`rect` = [left, top, width, height], `cam`, `to`).
  - `list`: a `title` row, a `header`, `items` (`title`, `sub` = the condition in small type, `top`, `at`), an
    optional `visual` and `pill`.
  - `visual` kinds: `photo` (a still in an ink-bordered panel that rises in), `grid` (a 10 x 10 grid of tiles that
    light up: "100 winners"), `phone` (a photo of a phone with a blank screen; a simple profile with your `handle` and
    `stats` is drawn on the screen, `screen` = its rectangle in picture pixels).
- `end`: `band` (a still across the bottom), `title` (`words`, `size`, `at`), `plate_at`, `underline_at`, `lines`
  (small lines; `"pill": true` makes a gold pill), `polaroid`.

Card layout numbers that fit: big rows at `top` 246 to 606 in sizes 90 to 170 (Anton, upper case; keep a row under
about 18 characters at 104 px, 12 at 150 px), small lines at 38 to 58 px, pictures from `top` 780 down, list items 118 px
apart from 494. Keep every word at least 40 px from the frame edges and nothing in the lower right 200 x 500 px (the
app's buttons sit there).

## 6. The page and the look

`build_page.py` writes `<reel>/page/` from `template/page/`: `index.html` (styles), `scene.js` (the engine, drawn from
time alone, so every frame is exact and seekable), `studio.js`, `events.js`, the cropped stills, six film-grain tiles,
the voice and the effects track. The page is rebuilt on every build, render and preview (`render.py` runs
`build_page.py` itself first), so edits belong in `template/page/` (they then apply to every reel), never in a reel's
`page/`.

The home-video look, in code: a calm hand-held drift on every shot, a push-in or pull-out per shot, motion blur on
fast camera moves, grain that changes every frame, a vignette, REC with a blinking dot, the clock, the running
timecode, a short roll-in at the start, and on the freeze a white flash, a slight desaturation and PAUSE.

Captions: skit and payoff lines only (the cards carry the narrator's words). Word by word, white on a dark rounded
box, gold words marked with `*`, placed in the lower third so they never cover a face. Line 3 shows answer tags (cream
chips with a check mark) instead of a caption.

## 7. Sound

`sound.py` builds `sfx-track.wav` from `events.json`, all synthesized (`sfx.py`), no sample files:

- a soft swoosh on every cut and transition, with its loudest point on the cut (it starts 0.24 s before), a double
  swoosh on each gold wipe, a swoosh riding each whip pan;
- low thuds and a slam as card rows land, a zip under every gold highlight, a felt-marker squeak on every strike, soft
  pops on tags and check marks, a short wind-down on the freeze, a low boom on the first card;
- room tone and a faint phone-mic hiss in the phone video, a quiet music bed in the card world that drops out for the
  payoff.

No ticks, chimes or bells. The voice stays in front: effects sit about 11 LU under it. `render.py` levels the final
mix to about -14 LUFS (skipped when the voice is a silent stand-in). With stand-in voices from `make_placeholders.py`
the effects are set as if a real voice were there, so a stand-in render previews the real balance. `check.py` runs the sync gate: at least 80 percent
of the cuts it detects must have a sound starting between 0.30 s before and 0.12 s after.

## 8. Render and checks

```text
python -X utf8 scripts/render.py <reel> --preview          (look at the page in your browser first; Ctrl+C stops it)
python -X utf8 scripts/render.py <reel> [--name "My Reel - v1"] [--workers 2]
python -X utf8 scripts/check.py <reel> [video.mp4] [--every 2]
```

`render.py` renders to a short name (`render/raw.mp4`, then `raw-v2.mp4` ...; a long name in a deep Windows folder
breaks HyperFrames' temporary folder), then writes the leveled `<name>.mp4` (H.264, 1080 x 1920, 30 fps, AAC) and a
20-frame contact sheet. Nothing is overwritten: a second render becomes `-v2`. Every script prints its options with
`--help`. `check.py` prints the ffprobe summary, the
loudness and the sync gate, and writes a frame every 2 s plus two sheets into `render/checks-<name>/`.

Look at every frame: no face cut by the frame or a panel edge, nothing covering a face, every word spelled right,
nothing touching the edges, no empty frames, the end card readable for at least 2.5 s. Then watch it on a phone with
sound. If something is off, change `reel.json` (or a picture, or a pause) and run the chain again from the first
script whose input changed:

| You changed | Run again, in the same reel folder |
|---|---|
| a voice file or a pick, a pause, a line | `assemble.py`, `words.py`, `events.py`, `sound.py`, `build_page.py`, `render.py` |
| an anchor, a card, a shot | `events.py`, `sound.py`, `build_page.py`, `render.py` |
| only a picture | `build_page.py`, `render.py` |

## 9. Optional: real footage and screenshots (nothing ships for this)

These add proof but carry rules. The kit does not include any of it.

- **Real footage** of an event or a person: only with the rights holder's permission, shown inside a 16:9 card (not
  full screen), with a clear label such as "fan edit, not an official ad".
- **Real screenshots**: only of pages you may show (your own account, your own application), cropped to what matters.
  Never make up a screen of someone else's product.
- **Never** a generated likeness of a real person, and no third-party logos.

## 10. Safety with shared reels

Treat a reel folder from someone else like a program: read its `reel.json` and look through it before running
anything. The scripts refuse the known traps (ids that would write outside the reel, files outside the kit or of the
wrong type, links and junctions, markup or outside addresses in the page, planted npm or program files near the page,
plain-http service addresses and redirects, reels over 180 s, a `node_modules` folder above the page), and it rebuilds
the page from `template/page/` before every render and preview, but the kit is not a sandbox. Look at a page only with
`render.py <reel> --preview`, which runs the same checks as a render. README.md, "Running someone else's reel", lists
exactly what is checked.

## 11. Files

| File | Job |
|---|---|
| `scripts/new_reel.py` | start a reel folder from the template |
| `scripts/make_placeholders.py` | stand-in pictures and voices in `stand-in/`, so a reel renders at $0 before anything is made |
| `scripts/generate_stills.py` | pictures from the prompt files through an OpenAI-compatible images API, reference pictures first |
| `scripts/voices.py` | search the Fish Audio library and audition candidates on one line |
| `scripts/voice_takes.py` | three Fish Audio takes per line, with retries and a list of missing takes |
| `scripts/pick_takes.py` | rank the takes and copy the pick to `voice/` (refuses while takes are missing) |
| `scripts/assemble.py` | one voice track with the pauses, `timing.json` (`--stand-in`: a silent track of the same length) |
| `scripts/words.py` | word start times (`words.json`), each line compared word by word with what was heard |
| `scripts/events.py` | every time the page and the sound use (`events.json`) |
| `scripts/sound.py`, `scripts/sfx.py` | the effects track |
| `scripts/build_page.py` | the HyperFrames page |
| `scripts/render.py`, `scripts/check.py` | the preview, the MP4, the contact sheet and the checks |
| `scripts/common.py` | shared helpers: the reel folder, keys, tools, never-overwrite names, time anchors |
