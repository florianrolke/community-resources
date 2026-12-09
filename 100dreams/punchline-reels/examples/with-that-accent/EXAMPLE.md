# Example: how "With That Accent?" was made

The second reel made with this kit, built from the template by editing `reel.json`, the prompts, the pictures and the
voice files only. The finished video is `with-that-accent-example.mp4` (35.9 s, compressed to about 9 MB for this kit).
The script and the fact gate are in `SCRIPT.md`.

The objector is her own reflection: the loudest objections are in your own head. One invented woman, one bathroom
mirror, early morning.

## What is in this folder

| File | What it is |
|---|---|
| `reel.json` | the whole reel, as rendered |
| `prompts/` | the 10 prompts that made the pictures used |
| `stills/` | the 10 pictures (JPEG, 1152 x 2048); the blank phone and the Dubai skyline are shared with `../and-the-rent/` through `"use"` |
| `timing.json`, `words-v2.json` | the voice timing and the word times (`reel.json` points at `words-v2.json`) |
| `with-that-accent-example.mp4` | the finished reel with the real voices |

Render it at $0 the same way as the first example (silent stand-in voice, synthesized effects):

```text
python -X utf8 scripts/assemble.py examples/with-that-accent --stand-in
python -X utf8 scripts/events.py examples/with-that-accent
python -X utf8 scripts/sound.py examples/with-that-accent
python -X utf8 scripts/build_page.py examples/with-that-accent
python -X utf8 scripts/render.py examples/with-that-accent
```

## Pictures: the her / reflection rule

"Her" shots look out of the mirror: the camera hangs where the mirror is, warm and direct, no mirror frame in the
picture. "Reflection" shots are framed by the mirror's brass edge, arms crossed, deadpan. Only the first shot, over
her shoulder, shows both. The first takes of three "her" shots came back inside a mirror frame, so they read as the
reflection; the retakes (`m02b`, `m04b`, `m07b`) say so in the prompt: "No mirror frame and no mirror edge anywhere in
the image: this is not a reflection." 13 generations in all (1 portrait, 9 scenes, 3 retakes).

## Voices

One voice for her and the reflection (Fish Audio `933563129e564b19a115bedd57b7406a`): her at speed 1.0, the reflection
at 0.92, 1 dB lower, picked flattest. Line 4 reuses the narrator take from "And the Rent?", the series line. The first
assembly ran 38.4 s, so the narrator lines 5 to 12 were recorded again at 1.16 (takes d, e, f), line 11 lost one word
("What does score" became "What scores"), and pauses and the end card were tightened: 35.9 s. The re-picked lines point
at their new files with `"file": "voice/<n>-v2.wav"` in `reel.json` (the voice files are not shipped).

Word times: Whisper missed or merged words in seven lines (it puts a word's start at the end of the pause before it,
and hears "ten thousand dollars" as "$10,000"). Those rows were set from the pauses in the waveform and saved as
`words-v2.json`.

## Cards and checks

Six cards: the series statement card, three objection cards (MY ACCENT?, NOT FAMOUS?, NO FANCY CAMERA?), the
"WHAT SCORES" list with the three criteria from the terms, and 100 DREAMS · ONE PITCH · FREE · UNTIL DECEMBER 11. In
the first render the small line under each answer landed after its last word and was gone before it could be read;
it now lands with the answer's first word (and `events.py` warns about this). End card fully on screen 2.53 s.
Delivered mix -14.0 LUFS; every detected cut has its swoosh.
