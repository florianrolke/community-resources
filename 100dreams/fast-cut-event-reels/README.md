# Fast-Cut Event Reels

An 18-second, beat-cut vertical reel (1080 x 1920) from the phone footage of one event or one trip day. Eight flash
shots and a big title in the first second, then cuts on a steady beat through the place and the people, short titles
that name what you see, light leaks, a swoosh on every cut, and an ending that loops back to the start. Made with
Python, OpenCV and ffmpeg. It costs $0 and needs no video editor.

The method comes from a reel of Dubai Future Week (November 2026): a live challenge on a stage with a 43-minute clock,
the Museum of the Future, the skyline. `examples/dubai-future-week/` explains how it was made, beat by beat. Its
footage is not included, because it shows people who have not agreed to be in a public kit.

Example video, made with this kit from synthetic demo media:
[examples/demo/demo-example.mp4](examples/demo/demo-example.mp4) (18.0 s), and its contact sheet
[examples/demo/demo-example-sheet.jpg](examples/demo/demo-example-sheet.jpg).

## Who it is for

You filmed an event, a conference day, a trip day or a dinner with your phone, and you want a short reel that feels
made by an editor, without learning an editor. You are fine with running a few commands. Plan an afternoon for your
first reel; the second one takes an hour. The kit sits in a folder of free resources for people entering 100 Dreams
(many will film the 1 Billion Followers Summit in Dubai), but it works for any event.

## What you get

| Path | What it is |
|---|---|
| `SKILL.md` | the method: the story sentence, the two grids, title rules, shot choice, privacy, sound, the cut file, checks, common failures |
| `scripts/` | the pipeline, plain Python: `reel.py` (new, check, frames, render, batch), the renderer, the sound mix, the story check, and three makers for the sounds, the light leaks and the demo |
| `template/` | `hook-18s.cut.json` (one event or day), `people-16s.cut.json` (one gathering), `STORY.md`, `shot-list.csv` |
| `examples/demo/` | `demo.cut.json` on the synthetic demo media, the rendered `demo-example.mp4` and its contact sheet |
| `examples/dubai-future-week/` | `EXAMPLE.md` (how the original was made) and `cut05.annotated.cut.json` (its cut, with notes) |
| `fonts/` | where the free Barlow font goes |
| `LICENSE-NOTES.md` | where the font, the sounds and the overlays come from, and the rule for your music |

You edit one file per reel, the cut JSON: which clip plays when, from which second, with which effect, and the titles.
You do not need to touch the code.

## What to install

- **Python 3.10 or newer**, then, in the kit folder: `pip install -r requirements.txt`
  (numpy, scipy, OpenCV and Pillow, at the versions the kit was tested with).
- **ffmpeg** on your PATH. Windows: `winget install Gyan.FFmpeg`; macOS: `brew install ffmpeg`; Linux: your package
  manager. Or set `FFMPEG` to the full path of the program (in your shell, or as a line `FFMPEG=...` in a file named
  `.env` in the kit folder; see `.env.example`).
- **The Barlow font** (free, Open Font License): open https://fonts.google.com/specimen/Barlow, download the family,
  unzip it, and copy `Barlow-SemiBold.ttf` into `fonts/`. The example look is SemiBold. Without Barlow the titles use
  a bold system font (Bahnschrift, Arial Bold or DejaVu Sans Bold) and look a little different.

On Windows, run the commands in PowerShell or Git Bash, always start Python with `python -X utf8`, and keep the kit in
a short folder near the top of a drive. Every script prints its options with `--help`.

## Render the demo first ($0, about 8 minutes)

From the kit folder:

```text
python -X utf8 scripts/make_sounds.py
python -X utf8 scripts/make_leaks.py
python -X utf8 scripts/make_demo.py
python -X utf8 scripts/story_check.py examples/demo/demo.cut.json
python -X utf8 scripts/reel.py check examples/demo/demo.cut.json
python -X utf8 scripts/reel.py render examples/demo/demo.cut.json
```

The first three make the sound effects (`sounds/`), the light leaks (`overlays/`) and the demo media and music
(`examples/demo/media/`, `examples/demo/music/`); `make_demo.py` takes 3 to 5 minutes, longer while the computer is
busy. Both checks should print 0 errors. The render takes 2 to 3 minutes and writes `renders/demo/`: `demo.mp4` (the
reel), `demo - silent.mp4`,
`demo - hook.jpg` (the first 1.2 seconds, frame by frame), `demo - sheet.jpg` (3 frames a second), the mix as WAV and
a log. It should look and sound like `examples/demo/demo-example.mp4`. Render it again and it stops, because nothing
is ever overwritten: use `--name "demo - v2"`.

## Make your own

1. **Write the story sentence** before you open any footage: "On `<day>` at `<place>`, `<what happens>`; it ends on
   `<the shot that loops back>`." One event, one day. SKILL.md section 1 explains why.
2. **Start a reel folder** (HOOK grid, or `--grid people` for a gathering):

   ```text
   python -X utf8 scripts/reel.py new reels/my-event
   ```

   It makes `reels/my-event/` with `my-event.cut.json`, `STORY.md`, `shot-list.csv`, `consent.csv`,
   `do-not-use.csv` and the empty folders `media/` and `music/`.
3. **Copy** the clips and photos of that one day into `reels/my-event/media/`. Copies only: the kit only reads them,
   but keep your originals somewhere safe anyway.
4. **Look at them.** For each clip, a contact sheet of 4 frames a second:
   `ffmpeg -i reels/my-event/media/IMG_0001.MOV -vf "fps=4,scale=180:320,tile=8x4" -frames:v 1 sheet.jpg`.
   Note 20 to 35 moments with movement and 3 to 5 proof moments (a sign, a screen, a clock) in `shot-list.csv`.
5. **Fill in `STORY.md`**: the sentence, the proof moments, and all titles, written before you place them.
6. **Fill in the cut**, `reels/my-event/my-event.cut.json`. Keep every `t` and `d` (the grid and the sound cues follow
   them). For each shot change `file` and `in` (the second in the clip to start from), and the notes `when`, `where`,
   `who` and `shows`. For a photo set `crop` to a 9:16 part of it in pixels. Put your titles into `texts` and set each
   title's `proof` to the number of the shot that shows what it says (shots count from 0). SKILL.md sections 3 to 9
   explain every field.
7. **Music.** Put your licensed track into `reels/my-event/music/`, and set `"file"` and `"in"` under
   `"audio"` / `"music"`. A 120 BPM track fits the beat exactly.
8. **Lists.** Add files that must never appear to `do-not-use.csv`, and files with recognizable people to
   `consent.csv` (format below).
9. **Check**, until both say 0 errors:

   ```text
   python -X utf8 scripts/story_check.py reels/my-event/my-event.cut.json
   python -X utf8 scripts/reel.py check reels/my-event/my-event.cut.json
   ```

   Then look at the exact frame where every shot starts. A phone clip can turn from a view into a selfie in half a
   second, and a title can land on the wrong half second:

   ```text
   python -X utf8 scripts/reel.py frames reels/my-event/my-event.cut.json
   ```

   It writes `renders/my-event/my-event - in-points.jpg`: one frame per shot, with the shot number, the file, the
   in-point and the title each proof shot has to show.
10. **Render:** `python -X utf8 scripts/reel.py render reels/my-event/my-event.cut.json --name "my event - v1"`.
    Open `renders/my event - v1/my event - v1 - hook.jpg` and `... - sheet.jpg`, answer the six questions in
    SKILL.md section 10, fix the cut, and render `v2`. Watch it on your phone with sound before you post it.

Several reels from one trip: give each its own story and its own clips, check them together
(`scripts/reel.py check a.cut.json b.cut.json`) to see repeated clips and titles, then
`scripts/reel.py batch a.cut.json b.cut.json` (two at a time; each render is named after its cut file).

Or open this folder in Claude Code or Codex and ask:

```text
Read SKILL.md and examples/dubai-future-week/EXAMPLE.md. Make a Fast-Cut Event Reel from the clips in
reels/my-event/media/ (one day: <date>, <place>). Write the story sentence and the titles first and show me them,
then fill in the cut, run both checks and grab the proof frames before rendering.
```

### The consent and do-not-use lists

Two CSV files next to the cut file (UTF-8). In the `file` column: one file, a range such as
`IMG_8821.JPG to IMG_8825.JPG`, or several of them separated by commas (then put the cell in quotes):

```text
do-not-use.csv                         consent.csv
file,reason                            file,status,note
IMG_0881.JPG,ID card                   IMG_0842.MOV,needed,"host on stage, close"
IMG_0910.JPG to IMG_0911.JPG,ticket    "IMG_0870.MOV, IMG_0871.MOV",yes,team agreed by message
```

A file on `do-not-use.csv`, or with `no` on `consent.csv`, stops the render. `needed` (or an empty status) prints a
warning until you blur it, use a far shot, or get a yes and write `yes`.

## The rules

- **Consent.** People who can be recognized have to agree before you post. A public event is not consent. Ask, blur,
  use a far shot, or leave the clip out. Children: always blurred or left out.
- **Privacy.** Never show IDs, passports, boarding passes, tickets with codes, passwords, documents, private screens,
  badges or QR codes. Blur them on photos (`"blur"` boxes) and leave out the video clips that show them; the renderer
  has no blur for moving footage.
- **Music license.** Use only music you have the right to use in a post: your own, a library you pay for, or a track
  the platform licenses for you inside its app. To add the music in the app instead, take the `"audio"` section out of
  the cut: the reel renders silent (without the swooshes too).
- **Facts.** A title says what the picture shows. A number appears only when it is on screen or comes from a source
  you can name.
- **Posting is your job.** The kit makes the video. It never posts, uploads or sends anything.

## Running someone else's cut

A cut JSON from someone else can name files and folders. Before you run it, read it. The scripts check it before
anything is read, and stop with a message that names the problem:

- **Folders** (`media_dir`, `overlay_dir`, the sound and music folders) must lie under the cut file's own folder, or be
  the kit's `sounds/`, `overlays/` or `fonts/` folder. A full path somewhere else, or a `..` path that leaves the cut's
  folder, is refused. For your own cuts that keep media elsewhere, add `--allow-absolute` to `check`, `frames`,
  `render` or `batch`; never use it on a cut you did not write.
- **Network paths are always refused**, with or without `--allow-absolute`, in every spelling (`\server\share`,
  `//server/share`, `\/server/share`, `/\server/share`, `\?\UNC\server\share`), and so are addresses (`smb://`,
  `http://`) and any `:` other than a drive letter. This is checked on the text, before any file is touched. Links and
  junctions are followed one by one without opening anything, and a link to another computer is refused.
- **File names** must stay inside their folder: no `..`, no drive letters, no `:`, no leading slash, no Windows device
  name (`CON`, `NUL`, `COM1` ...); after following links the file must still be inside the folder. Media must be a
  video or picture file, sounds a sound file.
- **The schema is strict.** An unknown key anywhere in the cut is an error. Every number must be a real number in a
  sane range, so nothing but a number reaches an ffmpeg filter. Title text is drawn as pixels; nothing from a cut is
  written into HTML or passed to a shell.
- **Sizes are capped:** a reel of at most 30 s, shots of at most 10 s, at most 200 shots, 10 light leaks, 40 titles,
  200 sound cues and 20 blur boxes per photo, crops of at most 20000 pixels that fit their photo, photos of at most
  120 million pixels, cut files of at most 2 MB.
- **ffmpeg** is found from `FFMPEG` or your PATH (absolute PATH entries only, never the current folder), started
  without a shell, and reads media as local files with media demuxers only (`-protocol_whitelist file` and a
  `-format_whitelist`), so a "video" that is really a playlist or a concat list cannot pull in other files or
  addresses.
- **Consent and do-not-use lists** are read with limits (cells of 200 characters, 5000 rows); a list that cannot be
  read is an error.
- **Outputs** go into `renders/<name>/` (or your `--out` folder, which follows the same network and device-name rules),
  with a name of letters, digits, spaces and `. _ - ( )` that is not a Windows device name. Nothing is overwritten.
- No script opens a network connection.

What the kit does not check: the media files themselves (ffmpeg and Pillow decode them), and anything outside these
scripts.

## Costs

| Step | Cost |
|---|---|
| Sounds, light leaks, demo media | $0, made by code on your computer |
| Checks and renders | $0, on your computer. An 18 s reel took 2.5 to 3 minutes on a Windows laptop |
| Music | your choice; your own or a licensed track |

A render writes the silent picture and the reel with sound, both 1080 x 1920 at high quality, plus a 5 MB WAV of the
mix: about 30 MB for the demo, about 75 MB for an 18 s reel of real phone footage.

## Limits

- The renderer is fixed at 1080 x 1920 and 30 frames per second, and the grids at a 0.5 s beat (120 BPM).
- No blur for moving footage; photos only. Choose another moment or leave the clip out.
- Titles are drawn in one font and one style per reel (white capitals, black outline, one accent color).
- iPhone clips with a rotation tag are turned upright by ffmpeg; check the first frame of each clip anyway.
- HEIC photos: convert them to JPEG first (the Photos app or any converter can do it).
- The sound effects are synthesized in code. There is no music in the kit; the demo's music bed is synthesized too.
- The Dubai example ships without its footage and its licensed music. Its cut shows exactly how it was built, and
  the demo renders the same grid.
- Made by Florian Rolke. Not affiliated with 100 Dreams, HelpBnk, the 1 Billion Followers Summit or Dubai Future Week.
