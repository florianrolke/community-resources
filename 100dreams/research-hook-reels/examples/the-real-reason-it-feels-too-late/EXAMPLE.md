# Example: "The Real Reason It Feels Too Late"

The study-led shape, from a study to a kitchen table. The finished video is
`the-real-reason-it-feels-too-late-preview.mp4` in this folder (41.9 s, compressed to 720 x 1280 and about 3 MB for this
kit). The script, every source and the shot list are in `SCRIPT.md`.

## What is in this folder

| File | What it is |
|---|---|
| `SCRIPT.md` | the 12 lines, what is on screen, the source of every claim, the questions and their status, the closing-line test, the shot list |
| `the-real-reason-it-feels-too-late-preview.mp4` | the finished reel, compressed |
| `the-real-reason-it-feels-too-late-contact-sheet.jpg` | 20 frames from start to end |
| `reel-v2.json` | the same reel mapped onto `../../../punchline-reels/`, ready to render with stand-ins at $0 (see below) |

The pictures and the voice files are not included.

## What it shows

1. **A finding nobody expects, said in two plain lines.** "The fastest-growing startups, the top one in a thousand.
   Their founders started at forty-five, on average." The number is big on screen, with a two-line source under it.
2. **Then the real questions,** word for word, with where they were asked and the count on the day it was checked. The
   study comes first, so the questions land as the thing the study already answered.
3. **The fear under them, named once.** "It's not really about age. It's the fear the window already closed."
4. **A scene, not a summary.** Her son's innocent question, her laugh, the laptop closing, and what it felt like that
   night. Four short lines, one picture idea each.
5. **An honest answer with a small step,** taken from the author's own published answer, promising nothing.
6. **A closing line that only this reel could have.** "The window didn't close. Only the laptop did." It answers line
   5 with line 8.

## Why it works

- The opening number argues with the viewer's assumption before the viewer has said it.
- Real questions make the viewer feel seen; the counts and dates make them believable.
- The scene carries the feeling the numbers cannot. The son is not wrong and not mean, which is why it hurts.
- The answer is kind and specific: "A birthday isn't proof. Your attempts are."
- Nothing in it sells. It ends on the line and a small signature.

## How it was made

Built on 2026-12-08 with an internal pipeline that draws cream cards over full-frame photos (the look you see in the
video). The steps match `SKILL.md`:

1. **Research** (`SKILL.md` section 2): the founder-age study, read on the journal's own page; the sentence copied with
   its source. A second figure seen online was left out because the abstract does not state it.
2. **Questions** (section 3): three candidates; one was dropped because its recorded wording was a summary, not the
   asker's words.
3. **Script and closing-line test** (section 5), read aloud with a timer, before anything was made.
4. **Pictures** (section 4): two reference portraits (mother, son), then 14 scenes, each sent with the portraits of the
   people in it. Every person checked at full size; no retakes needed.
5. **Voice** (section 6): one narrator voice from the Fish Audio library on the free model, 3 takes per line, the
   liveliest take that read back word for word (lines 1 and 2 needed a second round of three).
6. **Sound and render**: a swoosh on every cut, room beds and a quiet pad, leveled to -14.0 LUFS, 41.9 s.

## Build it with the punchline kit

`reel-v2.json` maps this script onto `../punchline-reels/` as described in `SKILL.md`, section 7: line 1 in the phone
video, the study card, two question cards and the fear (struck "TOO OLD?") in the card world, the scene and the step in
the second phone video, the closing line on the end card. With the kit's stand-in pictures and voice it renders in
about 3 minutes at $0, so you can see the timing before you make anything.

```text
cd punchline-reels
python -X utf8 scripts/new_reel.py reels/too-late
(replace reels/too-late/reel.json with a copy of this folder's reel-v2.json)
python -X utf8 scripts/make_placeholders.py reels/too-late --stills --voice
python -X utf8 scripts/assemble.py reels/too-late
python -X utf8 scripts/events.py reels/too-late
python -X utf8 scripts/sound.py reels/too-late
python -X utf8 scripts/build_page.py reels/too-late
python -X utf8 scripts/render.py reels/too-late
```

With stand-in voices the reel runs 44.5 s; with the real voice at speed 1.05 it ran 41.9 s. For your own version, write
one prompt per still id from the shot list in `SCRIPT.md` (the prompt structure is in the punchline kit's `SKILL.md`,
section 3), add a voice id, and follow the punchline kit's README, "Make your own". The result has that kit's look (a
phone video and paper cards), not the look of the preview video.
