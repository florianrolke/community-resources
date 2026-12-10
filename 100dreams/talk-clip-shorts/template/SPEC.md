# The spec file, field by field

One spec file describes one short. `spec.example.json` next to this file is a filled-in example for your own talk.
JSON has no comments, so every field is explained here. Any object may also carry a `"note"` (text, for you).

All times are **seconds in the source video** (for example 7:11.52 is 431.52), except where it says "in the short".
All paths are **relative to the spec file's folder**. A path outside that folder is refused unless you run the
builder with `--allow-absolute` (only for your own specs). The schema is strict: a key that is not listed here is an
error, so a typo shows up at once instead of being ignored.

Check a spec without rendering anything:

```text
python -X utf8 scripts/build_short.py shorts/my-talk/01.json --captions
```

## Names and files

| Key | Required | What it is |
|---|---|---|
| `id` | yes | A short number or name, for example `"01"`. It starts the file name and names the work folder |
| `name` | yes | The short's name in the file name, for example `"Start small"`. Letters, digits, spaces and `. _ - ( ) '` |
| `version` | yes | `"v1"`, then `"v2"` for the next render. A render never overwrites; a new version makes new files |
| `source` | yes | The talk video, for example `"media/my-talk.mp4"` (mp4, mov, m4v, mkv, webm, avi, mts, m2ts) |
| `source_url` | no | Where the talk is published, for your notes |
| `words` | yes | The word-timed transcript of the window, made by `scripts/transcribe_words.py` (a `.words.json`) |
| `out_dir` | no | Where the finished MP4s go. Default `"out"` |
| `work_dir` | no | Where previews, sound files and the render notes go (in a sub folder named after `id`). Default `"work"` |
| `fps` | no | `[numerator, denominator]` of the source frame rate, for example `[25, 1]` or `[24000, 1001]`. Leave it out: the source's own rate is read. The short keeps the source rate |

The finished files are named `<id> <name> - <end card> <version>.mp4`, one per end card, for example
`01 Start small - deadline v1.mp4` and `01 Start small - summit v1.mp4`.

## The cut

| Key | What it is |
|---|---|
| `segments` | The pieces of the talk, in the order they were spoken: `[{"in": 431.52, "out": 453.32}]`. One segment = no jump cut. Each extra segment is one jump cut (at most 2). Start `in` just before the first word and end `out` in the pause after the last word. Segments may not overlap or go back in time |
| `segments[].lead` | Optional, 0 to 1 s: the picture of this segment runs that much longer than its sound, so the picture cut lands on the speaker's own camera cut a frame or two after the sound cut |
| `voice_fade` | `[source time, seconds]`: the talk audio fades to silence there, so the next sentence is never heard under the end card. Default: the last 0.08 s before the last `out` |
| `drop_words_after` | Optional source time: transcript words that start after it get no caption (a word that is cut off at the end) |

## Captions

| Key | What it is |
|---|---|
| `force_break_before` | Source times of words that must start a new caption line, for example `[198.30]` to keep "99 pound" together on the next line |
| `no_break_before` | Source times of words that may not start a new line |
| `word_fixes` | Corrections of the transcript: `{"near": 186.62, "from": "When", "to": "When", "s": 186.82, "e": 186.98}`. `near` finds the word closest to that start time, `from` must match the transcript (or the build stops), `to` is the corrected text, `s` and `e` corrected start and end. Fix a word only after listening to it |
| `snap_db` | Default -45. Word edges move to where the voice is louder than this, so a caption appears when the word is heard |
| `caption_size` | Default 84 px. Long lines shrink to fit the width |
| `caption_base` | The caption baseline, y in the short (1920 high). Default 1232. Use up to 1450 when the face fills the frame (a desk video), so the captions sit under the chin. Never lower than about 1460: the app's own caption and buttons cover the bottom |

Captions show 1 to 3 words on one line (at most 16 characters), in capitals, with the spoken word in yellow. Lines
break at punctuation and at pauses longer than 0.45 s, and avoid ending on "the", "to", "and" and similar words.
`--captions` prints every line with its time.

## Framing, shot by shot

`shots` is a list. Each shot starts at a source time (`from`) and lasts until the next shot's `from`. The first shot
has `"from": 0`. Put a new shot at every camera cut of the source (find them with `scripts/detect_shots.py`) and
wherever you want a new framing (the start of a sentence, after a jump cut).

| Key | What it is |
|---|---|
| `from` | Source time where this framing starts |
| `h` | Height of the crop in source pixels. The width is `h * 9 / 16`. `1080` on a 1080p source = full height; smaller = closer; larger than the source height = framed smaller, with headroom above the frame |
| `x` | Center of the crop, x in source pixels |
| `y0` | Top of the crop in source pixels. Negative = headroom: that strip above the frame is filled with a dark, blurred extension of the top rows. The crop never goes below the source's bottom edge |
| `track` | Optional: follow a walking speaker. `[[source time, center x], ...]`, the crop center glides between the keys. One key every 0.4 s works well |
| `interp` | `"smooth"` (default, eases between keys) or `"linear"` (for dense follow keys) |
| `cap_base` | Optional caption baseline for this shot only |

Read the numbers off the picture with `scripts/grid_stills.py` (it draws your crop, the face box and the caption
line on a source frame). The rules: the head is never cut; the face stays inside the face box (x 65 to 888, y 330 to
1000 of the short); the title and the captions never sit on the face; on the opening shot the head sits below the
title (frame the opening a little smaller, with headroom, as the example does).

| Key | What it is |
|---|---|
| `pad_gradient` | `[top, picture edge]` brightness of the headroom band, 0 to 1. Default `[0.25, 0.8]`; `[0.12, 0.55]` for a bright window behind the speaker, so the title has a dark band to sit on |
| `sharpen` | Default 0.45 (a light unsharp mask; the crop enlarges the source) |
| `contrast`, `saturation` | Default 1.04 each. Keep them close to 1: this is someone's real face |

## Title, label and credits

| Key | What it is |
|---|---|
| `title.kicker` | The small yellow line above the title: the speaker's name, in capitals |
| `title.lines` | One or two lines, in capitals, in the speaker's own words, for example `["IT HAS TO", "START SMALL"]`. Never a claim the speaker did not make |
| `title.size` | Default 104 px; long lines shrink to fit |
| `title.cy` | Vertical center of the title block in the short. Default 430; the examples use 486 and 502, just under the label |
| `title.d` | Seconds the title stays, default 3.2. It is readable from the first frame and fades out over 5 frames. Shorten it when a close-up follows early |
| `title.halo` | `[width, darkness]`, for example `[12, 150]`: a soft dark glow under the title so it reads over a bright picture |
| `label` | Required. The small line at the top left of the safe box on every picture frame up to the end card. For a clip of someone else's video: `"FAN EDIT · NOT AN OFFICIAL VIDEO"`. For your own talk: `""` (no label) |
| `credits` | Up to two lines at the bottom of the end card. Someone else's video: `["Talk: <event or channel>", "Fan edit by <your name>. Not an official video."]`. Your own: whatever you like, or `[]` |

## End cards

`end_cards` holds named end cards; the short is rendered once per card. `variants` picks which ones (default: all).
`end_d` is the length of the end card in seconds (default 3.6; 0 or an empty `end_cards` = no end card, one file).

```json
"end_cards": {
  "deadline": {
    "kicker": "100 DREAMS",
    "big": ["$10,000 EACH", "FOR 100 CREATORS"],
    "big_size": 104,
    "small": [
      {"text": "FUNDED BY THE NATIONAL MEDIA AUTHORITY", "size": 36, "color": "accent", "tracking": 4, "gap": 46,
       "source": "the sentence in the official terms this comes from"}
    ]
  }
}
```

| Key | What it is |
|---|---|
| `kicker` | The small yellow line on top |
| `big` | 1 to 3 big lines (104 px by default, `big_size` to change; they shrink to fit) |
| `small` | Up to 6 smaller lines under the yellow bar: `text`, `size` (px; a long line shrinks to fit), `color` (`"white"` or `"accent"`), `tracking` (letter spacing), `gap` (space above, px), `source` (the official sentence the fact comes from, for you and for anyone who checks) |

The end card is the last frame, blurred and darkened, with the lines slammed in one after the other, a yellow bar,
and the credits fading in. A swoosh peaks on the cut to it and a soft thud lands as it settles.
`template/END-CARDS.md` has the two approved 100 Dreams cards and where every fact comes from.

## Sound

| Key | What it is |
|---|---|
| `sfx_style` | The voice of the synthesized sounds: `"swiss"` (default, what the examples used), `"soft"`, `"deep"`, `"tech"` |
| `sfx_under_lu` | How far the sounds sit under the voice, default 11 LU |

The mix is leveled to -14 LUFS integrated, true peak at most -1.5 dBTP (two-pass loudnorm in linear mode, an
oversampled limiter when needed, and a check of the encoded AAC file). There is no music: the speaker's voice
carries the short.
