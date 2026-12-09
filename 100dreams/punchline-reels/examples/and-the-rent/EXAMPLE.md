# Example: how "And the Rent?" was made

The finished video is `and-the-rent-example.mp4` in this folder (34.8 s, 1080 x 1920, compressed to about 10 MB for
this kit). The script and the fact gate are in `SCRIPT.md`. This page shows the steps and the numbers. Commands run
from the kit folder.

## What is in this folder

| File | What it is |
|---|---|
| `reel.json` | the whole reel: lines, voices, pauses, stills, skit, cards, payoff, end card |
| `prompts/` | the 13 prompts as they were sent (the portrait prompts came from a fill-in pattern, which is why they say "He or she wears") |
| `stills/` | the 13 pictures as generated (JPEG, 1152 x 2048) |
| `timing.json` | when each voice line starts and ends in the final voice track (from `assemble.py`) |
| `words.json` | when each spoken word starts, checked by ear |
| `and-the-rent-example.mp4` | the finished reel with the real voices |

The voice audio is not included (see "Voices" below). `assemble.py --stand-in` turns `timing.json` into a silent track
of the same length, so the example renders with the original timing.

## 1. Script and fact gate

Written in `SCRIPT.md`, read aloud with a timer, then checked line by line against the applicant terms. One line
changed at the gate: "And help with a visa in Dubai" became "And help with a Golden Visa", the terms' own words.

## 2. Pictures

Three reference portraits first (`ref-son`, `ref-dad`, `ref-mom`), checked at full size and locked. Then ten scenes,
each sent with the portraits of the people in it as reference images:

```text
python -X utf8 scripts/generate_stills.py examples/and-the-rent --dry-run
python -X utf8 scripts/generate_stills.py examples/and-the-rent ref-son ref-dad ref-mom
python -X utf8 scripts/generate_stills.py examples/and-the-rent all
```

13 generations with an OpenAI GPT Image model at 1152 x 2048, no retakes. Every picture was opened at full size:
five fingers on every visible hand, the same three people throughout, exactly one of each, no readable text or logos
(the tripod phone in n01 shows only its back), clothes as prompted (rust and navy against warm wood and amber).

The skit pictures use the phone-video style paragraph; n01, n02 and n03 use the cinematic one. The phone screen in n02
was asked for black and blank; the profile with 0 followers is drawn on it in code (`"screen": [324, 418, 510, 1174]`
is the blank screen's rectangle in the picture, measured once).

## 3. Voices

Fish Audio, model `s2.1-pro-free`, three takes per line:

| Role | Voice id | Speed | Why |
|---|---|---|---|
| son | `fa4c9eb3dccc4806b382b40d61c6b10a` | 1.0 | the youngest-sounding natural American male voice tried (median pitch 117 to 155 Hz) |
| dad | `5b36b8232b054f958e00a2b707b30e32` | 1.0, mixed 1 dB lower | the oldest-sounding (77 to 86 Hz) |
| narrator | `0327fdb5da9e4fd782899a8058c8ae2b` | 1.1 | a plain American narrator |

```text
python -X utf8 scripts/voice_takes.py examples/and-the-rent
python -X utf8 scripts/pick_takes.py examples/and-the-rent
python -X utf8 scripts/assemble.py examples/and-the-rent
python -X utf8 scripts/words.py examples/and-the-rent
```

Picks that were overridden by ear: line 1 take a (take b was livelier but 3.3 s long, and the turn had to land before
8.5 s); line 2 take c, the flattest that read back ("pick": "flat"; take a was heard as "in the rent"); line 3 take a (b
rose like a question, c said "the Golden Visa"); line 13 take c (a was heard as "Dan").

The first assembly ran 42.3 s with the narrator at speed 1.0. The camera objection and the spoken end-card name were
cut, the narrator was recorded again at 1.1 and the pauses between cards were trimmed by 0.04 s: 34.82 s, the turn at
8.17 s. The pauses are in `reel.json`.

The voices are Fish Audio library voices. Their audio is not shipped here; the example video shows them, and your own
reel uses your own voice files.

## 4. Timing, sound, page, render

```text
python -X utf8 scripts/events.py examples/and-the-rent
python -X utf8 scripts/sound.py examples/and-the-rent
python -X utf8 scripts/build_page.py examples/and-the-rent
python -X utf8 scripts/render.py examples/and-the-rent
python -X utf8 scripts/check.py examples/and-the-rent
```

`events.py` reports three wipes (7.82 s, 29.12 s, 32.35 s) and five cards, with two warnings, because this example
keeps the original's timing: the end card is fully on screen for only 1.37 s, and the small line "CLOSES 23:59 GST
(UAE TIME)" is readable for only 0.57 s before the next card. Later reels in the series hold the end card at least
2.5 s and land small lines with the answer, not after it; the template's `pauses.tail` of 3.8 s does the first.

The effects track has 77 cues, 14 of them swooshes on cuts and transitions. The original mix measured -14.1 LUFS with
the voice and passed the sync gate: 10 of 11 detected cuts had a sound on them (91 percent); the one "off" was the
freeze flash, which carries a soft wind-down instead of a swoosh.

## 5. What the frame check caught

Three fixes before the final render: the two answer tags first covered the dad's fork (they moved down into the
caption zone), the end card was complete only about 0.9 s before the end (the wipe came 0.13 s sooner and the lines
now land within 0.8 s of it), and the first card's text came within 22 px of both frame edges (the rows went down from
122 to 104 px type).
