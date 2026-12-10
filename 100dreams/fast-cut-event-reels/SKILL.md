---
name: fast-cut-event-reels
description: Make an 18-second (HOOK) or 16-second (PEOPLE) beat-cut vertical reel (1080 x 1920, 30 fps) from the phone clips and photos of one event or one trip day, with Python, OpenCV and ffmpeg, at $0 and with no video editor. Eight flash shots and a slammed title in the first second, cuts on a 0.5 s beat, short titles that name what the picture shows, light leaks, a swoosh on every cut, a loop ending, -14 LUFS. Everything sits in one cut JSON; checks run before the render (files, consent and do-not-use lists, story rules, proof shots, loop). Use when someone has footage from one event, one trip day or one gathering and wants a short reel like the Dubai Future Week example; to fill the HOOK or PEOPLE template; to check a cut before rendering; to render a batch without repeated clips or titles; or to fix a reel whose hook, titles or ending do not work.
---

# Fast-Cut Event Reels

A Fast-Cut Event Reel is 16 to 18 seconds of real phone footage from **one place on one day**. It opens with eight
flash shots under a slammed title, holds on the moment that proves the event happened (a stage clock, a sign, a
screen), cuts on a 0.5 s beat through the place and the people, and ends on the shot it opened with, so it loops.

Everything is code. One cut JSON holds every shot (file, in-point, length, effect), every title, the light leaks and
the sound cues. `scripts/render_reel.py` draws the picture frame by frame, `scripts/mix_audio.py` mixes the music and
the sounds to -14 LUFS, and `scripts/reel.py` runs both with checks before and a contact sheet after.

The worked example is the Dubai Future Week reel (cut 05, November 2026), in `examples/dubai-future-week/`. Read its
`EXAMPLE.md` next to this file. The footage is not included; the cut, the reasons and the title list are.

## 1. The story in one sentence (before any footage)

Write it first:

> On `<day>` at `<place>`, `<what happens>`; it ends on `<the shot that loops back>`.

Dubai: "On 18 November 2026 at Dubai Future Week, teams race a 43 minute clock on a live stage; it ends on the same
clock at 42:33." If the sentence needs the word "and" more than once, the story is too big for 18 seconds.

The span of the story picks the format:

| The story covers | Format | Length, shots, titles | Template |
|---|---|---|---|
| One event or one day, about a place or a happening | HOOK | 18.0 s, 30 shots, 9 titles | `template/hook-18s.cut.json` |
| One gathering, about the people | PEOPLE | 16.0 s, 25 shots, 7 titles | `template/people-16s.cut.json` |
| A whole year or season | not this kit | 24 to 30 s, one period per title, in calendar order | none |

A grid made for one day does not carry seven years. Fill these grids from one day only.

## 2. Gather from one day

1. Copy the clips and photos of that day into the reel's `media/` folder. Never work on your originals.
2. Look before cutting. A contact sheet per clip (4 frames a second):
   `ffmpeg -i media/IMG_0001.MOV -vf "fps=4,scale=180:320,tile=8x4" -frames:v 1 sheet-IMG_0001.jpg`
3. Mark 20 to 35 moments that have movement, plus 3 to 5 **proof moments**: a sign, a screen, a clock, a name, an
   object that a title can point at.
4. Pick one **anchor clip** (a long walk or a stage shot) to reuse at different in-points, and the clip that opens the
   body at 1.0 s. That clip also closes the reel.
5. Drop blurry or shaking clips, screens with private data, IDs, tickets, children, private moments, screenshots, and
   clips where nothing happens.
6. Fill in `shot-list.csv` (one row per moment: file, in-point, what it shows, who is in it, consent).

## 3. The HOOK grid (18 s, 30 shots, 9 titles)

30 fps and one beat = 0.5 s = 15 frames. Every cut after the first second sits on a beat. Keep every `t` and `d`;
change `file` and `in`.

| Shot | t (s) | d (s) | Effect | Job | Dubai cut 05 |
|---|---|---|---|---|---|
| 0 to 7 | 0.0 to 0.9 | 4, 4, 4, 3, 4, 4, 4, 3 frames | RGB split, punch 0.2 | the hook: 8 flashes from the same day under the slammed title | museum walk, crowd, stage, tables, skyline |
| 8 | 1.0 | 1.0 | zoom-through, white flash | the first proof shot | the stage clock at 43:01 |
| 9 | 2.0 | 1.0 | whip | the second proof shot | the brief on the screen, "in 2071" |
| 10 | 3.0 | 0.5 | flash | hit | the crowd and a camera |
| 11 to 15 | 3.5 to 5.5 | 0.5 each | RGB split | five hits that show the happening | teams, the brief, the stage, the dome, the tables |
| 16 | 6.0 | 1.0 | split screen, 3 bands | the peak of the first half | audience, tables, stage |
| 17 | 7.0 | 1.5 | whip, speed 2.2 | a walk into the place | the white tunnel |
| 18 | 8.5 | 1.5 | zoom-through, flash, speed 1.5 | the place hold, with its name | the Museum of the Future |
| 19 | 10.0 | 0.5 | push up | a detail with a question or a sign | the wall that asks "what's the color of the future?" |
| 20 to 22 | 10.5 to 11.5 | 0.5 each | RGB split | hits | the color wall, the crowd |
| 23 | 12.0 | 1.0 | photo, flash | the joke or the surprise | the maker next to a humanoid robot |
| 24 | 13.0 | 1.0 | whip, speed 2.0 | the view | the skyline from the car |
| 25 | 14.0 | 0.5 | push left | view | skyline |
| 26, 27 | 14.5, 15.0 | 0.5 each | RGB split | view | towers, street |
| 28 | 15.5 | 1.0 | plain | a breath before the end | stage and audience |
| 29 | 16.5 | 1.5 | zoom-through, flash | the loop: the shot from 1.0 s again, under the end card | the clock, now 42:33 |

Titles start at **0, 1.0, 2.0, 3.5, 8.5, 10.0, 12.0, 13.0 and 16.5 s**. The pattern inside the body: a 1.0 to 1.5 s
hold that carries a title, then two to four 0.5 s hits, then a transition (zoom, whip or push) into the next hold.
Light leaks sit 0.1 s before the biggest zoom and flash cuts (0.9, 8.4, 16.4 s in the template).

## 4. The PEOPLE grid (16 s, 25 shots, 7 titles)

The same hook, then more photos and a slower middle, for a gathering where the people are the story.

| Shot | t (s) | d (s) | Effect |
|---|---|---|---|
| 0 to 7 | 0.0 to 0.867 | 4, 4, 3, 4, 4, 3, 4, 4 frames | RGB split, punch 0.2, from the same evening |
| 8 | 1.0 | 1.0 | zoom-through, flash: the group |
| 9 | 2.0 | 1.0 | photo, whip |
| 10 | 3.0 | 0.5 | photo, RGB split |
| 11 | 3.5 | 0.5 | RGB split |
| 12, 13 | 4.0, 4.5 | 0.5 each | photos, RGB split |
| 14 | 5.0 | 1.0 | split screen |
| 15 | 6.0 | 1.5 | whip |
| 16 | 7.5 | 0.5 | RGB split |
| 17 | 8.0 | 1.5 | zoom-through, flash |
| 18 to 20 | 9.5 to 10.5 | 0.5 each | RGB split |
| 21 | 11.0 | 1.5 | whip, speed 1.5 |
| 22 | 12.5 | 1.0 | photo, flash |
| 23 | 13.5 | 0.5 | photo, push left |
| 24 | 14.0 | 2.0 | zoom-through, flash: the loop, under the end card |

Titles start at **0, 1.0, 3.0, 6.0, 8.0, 11.0 and 14.0 s**. The Dubai PEOPLE reel read: THE / PEOPLE, IN REAL LIFE,
ONE LONG / TABLE, COFFEE / FIRST, ROBOT DOGS / OUTSIDE, THIS VIEW, DUBAI. Accent orange (255, 150, 60) instead of the
HOOK's yellow (255, 210, 63).

## 5. Titles

Write the titles first, then place them. Every title passes all of this:

- **It names a thing on screen during the title**, a place, or a number you can source. Not a feeling.
  "43 MINUTES / ON THE CLOCK" sits over the real stage clock. "GRATEFUL", "TOGETHER", "JOURNEY" show nothing.
- The picture proves the title **in the same beat**, from its first frame. Mark it: `"proof": <shot index>` on the
  title. The checker stops when the proof shot is not on screen while the title is.
- At most **2 lines and 6 words**, short words, line breaks at natural phrase breaks.
- A **kicker** (the small colored line above) is a label: month and year, place, event, "THE BRIEF". Four words at
  most, never a sentence.
- At most 2 titles start with "I". The footage already says it is your day.
- Numbers only when they are on screen (`"proof_on_screen": true`) or come from a source you can name
  (`"source": "..."`).
- Humor is fine when the picture sets it up: "ROBOTS / INCLUDED" over a photo with a robot.
- No dashes. Write titles in capitals: the renderer draws them exactly as written.

Sizes: body titles 118 px (the renderer shrinks a line that does not fit, down to a size that still reads), kicker
46 px (60 px on the opener). Opening title `"slam": 1.5`, 330 px for one word, 260 to 300 px for two lines, with
`"fast": true` and `"hold_end": true`. End card 170 px with `"hold_end": true`. `"cy": 1125` moves a block lower when
something important sits higher in the picture. The text stays in the safe box x 65 to 888, y 288 to 1248: the right
edge and the bottom stay clear for the app's buttons and caption.

## 6. Shot choice

- **Others first.** Rooms, crowds, signs, a stage, a view carry the reel. You (the maker) are the main subject at most
  15 percent of the runtime, and **never in two shots in a row**. Mark every shot `"who"`: `others`, `me` (you alone),
  `both`, `none` (place only).
- **Hook in the first second**, from the same day: eight flashes of 3 or 4 frames and a big title on frame 1.
- **One anchor clip, many in-points.** The Dubai reel used the museum walk five times at different in-points.
- **Loop ending.** The last shot is the clip from 1.0 s (or another clip from the first 2 s), later in the clip, so
  the last frame leads into the first.
- **Overlay accents: 2 or 3 light leaks** per reel, on the biggest cuts. The Dubai original had 4; the templates
  have 3.
- **Video beats stills.** A photo always moves (`"kb"`: in, out, up, down) and gets one beat, or two for the joke.
- No muted talking heads: lips that move under music with no voice look like a mistake.
- **Look at the exact in-point.** A phone clip can turn from a view into a selfie in half a second. Before
  rendering, look at the frame at the `in` of every shot, above all the proof shots and the `"who": "none"` shots:
  `python -X utf8 scripts/reel.py frames <cut.json>` puts them on one sheet with the shot number, the file and the
  title each proof shot has to show. Measured on the drafts that came after the example: a title opening on a sleeve,
  "LLAMAS INCLUDED" with no llama in frame, a "view" that was a selfie. One look at the in-points fixed all three.

## 7. Privacy and consent

- Blur the faces of people who did not agree to be in it, children always, private screens, badges, QR codes and
  name tags. Never show IDs, boarding passes, tickets with codes, passwords or documents.
- `do-not-use.csv` next to the cut lists files that must never appear (an error stops the render).
  `consent.csv` lists files with recognizable people: `needed` (a warning until you blur, frame it far, or get a
  yes), `yes`, `no` (an error). Format in the README.
- Photos: `"blur": [[x0, y0, x1, y1]]` boxes in pixels of the original photo, with a feathered edge. The demo blurs
  the code on its poster this way.
- Video: the renderer has no blur for moving footage. Frame past the face (`"zoom"`, `"ax"`, `"ay"`), use a far shot
  or a moment when the person turns away, or leave the clip out.
- Public events are not consent. A stage host, a team at a table, a stranger in a lobby: ask, blur or cut.

## 8. Sound

- **Music bed:** one licensed track (yours, a library you pay for, or one the platform licenses for you). A 120 BPM
  track fits the 0.5 s grid exactly. Pick `"in"` so a strong downbeat lands at 1.0 s and the track's ending or a big
  hit lands on the last cut. The Dubai original started its track at 152.01 s, so the reel ends at 170.01 s of the
  track; longer reels in the same style started earlier and ended on the same bar.
- **A soft swoosh on every cut**, starting 0.20 s before the cut so its loudest point lands on it
  (`swoosh-1/2/3.wav`, rotated). Bigger transitions (zoom, whip, push, split screen, flash) at -3 dB, the 0.5 s hits at
  -8 dB.
- **A flick on each of the 7 hook flash cuts**, starting 0.06 s before each (`flick.wav`, -11 dB).
- **A riser into the first hold:** `riser-hit.wav` at t 0 with `"in": 1.0`, so its soft low hit lands at 1.0 s.
  The same riser started 2.0 s before the last cut lands its hit on the loop shot.
- **A soft low hit under the slam** at t 0 (`low-hit.wav`).
- **A swell into the split screen:** `swell.wav` starting 1.3 s before it, -12 dB, faded in and out.
- **Never** a metallic tick, a bell, a chime or a bright hit. Every sound here is air or low and soft.
- Loudness: the mix is leveled to **-14 LUFS integrated, -1.5 dBTP** (two passes). `reel.py render` prints both
  numbers; check any file with `ffmpeg -i reel.mp4 -af ebur128=peak=true -f null -`. The gains above are set for a
  mastered, dense track. With a sparse, quiet track the effects stand out more and the true peak can land a little
  above -1.5 dBTP: lower the swooshes by 2 dB or pick a denser track.

All sounds come from `scripts/make_sounds.py` (synthesized, no samples). The templates already hold this plan for
their grids; when you keep every `t` and `d`, the sound stays right.

## 9. The cut JSON

```json
{
 "fps": 30, "duration": 18.0, "accent": [255, 210, 63],
 "media_dir": "media", "overlay_dir": "../../overlays",
 "story": {"type": "HOOK", "anchor": "...", "payoff": "..."},
 "shots": [ ... ], "leaks": [ ... ], "audio": { ... }, "texts": [ ... ]
}
```

Folders are relative to the cut file and lie under it, or are the kit's `sounds/`, `overlays/` or `fonts/`
(`--allow-absolute` lets your own cuts use full paths). File names are relative to their folder and
may hold sub folders written with `/`.

**Shots** (one after the other, no gaps; `t` + `d` of the last one = `duration`):

| Key | Meaning |
|---|---|
| `t`, `d` | start and length in seconds (whole frames at 30 fps) |
| `file`, `in` | clip in `media_dir` and the second to start from |
| `speed` | 1.5 or 2.2 speeds a walk up |
| `zoom`, `ax`, `ay` | scale (1 = fill the frame) and anchor (0 to 1) for a detail: `"zoom": 2.2, "ay": 0.147` reads a screen |
| `punch` | the zoom kick at the cut (default 0.09; 0.2 in the hook) |
| `rgb` | RGB split on the first 3 frames |
| `flash` | white flash 0 to 1, decaying over 5 frames |
| `whip` | whip pan in (the shot before whips out) |
| `trans` | `zoom` (zoom-through), `push_up`, `push_left` |
| `photo`, `crop`, `blur`, `kb` | a still: `crop` [x, y, width, height] in photo pixels (9:16, for example [378, 0, 2268, 4032] from a 3024 x 4032 phone photo), `blur` boxes, `kb` in, out, up or down |
| `tri` | split screen: three bands `{"file", "in", "cy"}`, `cy` = which height of the clip (0 to 1) fills the band |

**Leaks:** `{"t": 0.9, "file": "leak-orange-a.mp4"}` from `overlay_dir` (the kit's `overlays/`).

**Audio:** `"dir"` (the sound effects folder, the kit's `sounds/`), `"music"`: `{"dir": "music", "file", "in",
"gain_db", optional "fade_in", "fade_out"}`, `"sfx"`: `[{"file", "t", optional "in", "d", "gain_db", "fade_in",
"fade_out"}]` (a fade_out needs "d"). A sound cue may carry a `"why"` note.

**Texts:** `t`, `d`, `lines` (1 or 2), optional `kicker`, `size`, `ksize`, `cy`, `fast`, `slam`, `hold_end`, `nobar`,
`pill`.

**Annotations** (the renderer ignores them; the checker reads them): `story` at the top; `when` (YYYY-MM-DD),
`where`, `who`, `shows` on every shot; `proof`, optional `when`, `source`, `proof_on_screen` on titles; `contrast`:
true on at most 2 shots that come from another day on purpose. Any object may carry a short `"note"`.

**The schema is strict:** a key that is not listed here is an error, so a typo shows up at the check instead of
being ignored. Limits: at most 30 s, shots of at most 10 s, 200 shots, 10 light leaks, 40 titles, 200 sound cues,
20 blur boxes per photo, and a crop that fits its photo.

## 10. Checks (all $0, run them before every render)

```text
python -X utf8 scripts/story_check.py <cut.json>      # titles, proof shots, hook from one day, people, loop
python -X utf8 scripts/reel.py check <cut.json>       # files, in-points, gaps, consent and do-not-use lists
```

Zero errors before rendering. Then `python -X utf8 scripts/reel.py frames <cut.json>` and look at every frame. After the render, open the
hook strip (the first 1.2 s) and the contact sheet in the render folder and answer in writing:

1. Do all 8 hook flashes come from the same day?
2. Does each title sit over the thing it names, from its first frame?
3. Is any title three lines, or shrunk small?
4. Are you alone on screen in two shots in a row?
5. Does the last shot lead back into the first?
6. Would a stranger know where this is and what happened, with the sound off?

All six pass: watch it on a phone with sound, then post it yourself. One fails: change the cut and render again
under a new name. Two versions without fresh eyes is the limit; then show someone.

## 11. Common failures (seen in real drafts made with these grids)

1. **Many years in a one-day grid.** Seven years in 18 seconds turns into a list of milestones nobody can feel. One
   reel, one place, one time.
2. **A title over the wrong picture.** "MUSEUM OF THE FUTURE" over a building, a selfie and a dome; the museum shows
   up after the title is gone. Fix the proof shot, check it with a frame grab.
3. **One clip proving two moments.** The same street clip under "I MOVED TO PERU" and under a tour a year later.
4. **Feelings instead of things.** GRATEFUL, TOGETHER, LOOKING FORWARD. Name the clock, the sign, the place.
5. **The maker everywhere.** Selfies, webcams, muted talking heads. Others first, 15 percent at most.
6. **The loop broke.** The reel ends on a shot the opening never showed.
7. **Three-line titles and sentence kickers** ("I RECORDED MY COURSES"). Two lines, six words, a label.
8. **Faces without consent** (guests on webcams, hosts on stage). Flag, blur or cut before posting.
9. **Repeated furniture across a batch.** Five reels that share an ending, a beat and a clip read as one reel five
   times.

The engine, the grid, the grading, the font and the sound were not the problem in any of these. The story choices were.

## 12. Batches without repeats

- One story sentence per reel, each from its own day or its own part of the day.
- **A clip belongs to one reel.** So does a title beat and an ending.
- Before rendering, check the whole batch: `python -X utf8 scripts/reel.py check a.cut.json b.cut.json c.cut.json`
  lists every clip and every title that appears in more than one reel.
- Render: `python -X utf8 scripts/reel.py batch a.cut.json b.cut.json c.cut.json` (two at a time, low priority; each
  render is named after its cut file and never overwrites).

## 13. Worked example

`examples/dubai-future-week/EXAMPLE.md` walks through cut 05: the story sentence, why each beat works, the title list
with the proof shot under each title, the sound plan, and what the maker liked about it.
`examples/dubai-future-week/cut05.annotated.cut.json` is the cut itself, with its annotations; its shots, titles and
timing are the original's.

`examples/demo/` is the same HOOK grid filled with synthetic media, so you can render it today:
`demo.cut.json`, the rendered `demo-example.mp4` and its contact sheet.

## 14. Files

| File | Job |
|---|---|
| `scripts/reel.py` | `new` (start a reel folder), `check`, `frames` (the in-point sheet), `render`, `batch` |
| `scripts/render_reel.py` | the silent picture from a cut |
| `scripts/mix_audio.py` | the music and sounds, leveled to -14 LUFS, muxed onto the picture |
| `scripts/story_check.py` | the story preflight |
| `scripts/make_sounds.py`, `scripts/make_leaks.py` | the sound effects and the light leaks, synthesized |
| `scripts/make_demo.py` | the demo media and music |
| `scripts/common.py` | ffmpeg and font lookup, safe file names, the cut check, the consent lists |
| `template/` | the two grids, `STORY.md`, `shot-list.csv` |
