# Talk Clip Shorts

Turn one long talk video (a stage talk, a podcast, a video at your desk) into vertical shorts (1080 x 1920). You pick
one moment that works on its own, and the kit reframes it shot by shot, puts a title on the first frame, adds
word-timed captions with the spoken word in yellow, an end card, two soft synthesized swooshes and a thud, and levels
the sound to -14 LUFS. Made with Python and ffmpeg. It costs $0, runs on your computer, and needs no video editor.

The method comes from six shorts Florian Rolke cut from talks by Simon Squibb in December 2026. His verdict on them:
"This was 10 out of 10 editing. There's nothing else that's needed." `examples/simon-squibb/EXAMPLE.md` shows how two
of them were made. Their footage is not included: it belongs to the 1 Billion Followers Summit and to Simon Squibb.

## Who it is for

You gave a talk, recorded a pitch, sat in a podcast, or filmed yourself explaining your idea, and you want short
clips from it that look edited by a professional. **Start with your own talk.** It is yours to post, you can cut it
however you like, and nobody has to agree. The kit sits in a folder of free resources for people entering 100 Dreams,
but it works for any talk.

Clipping someone else's talk is possible (the example does it), but only with care: see "The rules" below.

## What you get

| Path | What it is |
|---|---|
| `SKILL.md` | the method, step by step, with every check (for you, or for Claude Code) |
| `scripts/build_short.py` | the builder: one spec file in, one finished MP4 per end card out |
| `scripts/transcribe_words.py` | a transcript with the time of every word (faster-whisper, local) |
| `scripts/detect_shots.py` | the camera cuts of a recording |
| `scripts/detect_overlays.py` | stretches with burned-in text or inserts (on edited videos) |
| `scripts/grid_stills.py` | source frames with a pixel grid and your proposed crop drawn on them |
| `scripts/sheet.py` | contact sheets (frames every few seconds on one picture) |
| `scripts/check_short.py` | checks a finished short: size, loudness, true peak, black frames, a 1 fps sheet, full-size frames |
| `scripts/verify_captions.py` | the captions against a fresh transcription of the finished short |
| `scripts/make_sfx.py` | the sound effects, synthesized from sine tones and noise (no samples) |
| `template/spec.example.json` | a spec for your own talk; `template/SPEC.md` explains every field |
| `template/MOMENTS.md` | how to choose a moment, and the cut that was rejected for changing the speaker's meaning |
| `template/END-CARDS.md` | the two approved 100 Dreams end cards and the official sentence behind every fact |
| `examples/simon-squibb/` | how two of the shorts were made, and their specs with placeholder paths |
| `fonts/` | where the free Barlow font goes |
| `LICENSE-NOTES.md` | where everything comes from, and what you may do |

You write one spec file per short (JSON): which seconds of the talk, the framing of each shot, the title and the end
cards. You do not need to touch the code.

## What to install

- **Python 3.10 or newer**, then, in the kit folder: `pip install -r requirements.txt`
  (numpy, OpenCV, Pillow and faster-whisper, at the versions the kit was tested with).
- **ffmpeg** (with ffprobe) on your PATH. Windows: `winget install Gyan.FFmpeg`; macOS: `brew install ffmpeg`; Linux:
  your package manager. Or set `FFMPEG` and `FFPROBE` to the full paths of the programs.
- **The Barlow font** (free, Open Font License): open https://fonts.google.com/specimen/Barlow, download the family,
  unzip it, and copy `Barlow-SemiBold.ttf` into `fonts/`. Without it the kit uses a bold system font and says so.
- **A long talk video you are allowed to use**, ideally your own, ideally filmed landscape in 1080p or 4K with clear
  sound. 4K gives sharper close-ups, because the 9:16 crop enlarges the picture.
- The speech models: faster-whisper downloads a model from Hugging Face the first time you transcribe (small.en about
  0.5 GB, large-v3 about 3 GB). That is the kit's only download; everything else runs offline.

On Windows, run the commands in PowerShell or Git Bash, always start Python with `python -X utf8`, and keep the kit
in a short folder near the top of a drive. Every script prints its options with `--help`.

## From a talk to a finished short

Plan about two hours for your first short and 30 to 45 minutes for each one after it. All commands run from the kit
folder. Replace `my-talk` with your file's name.

1. **Record or pick a talk.** One speaker, clear sound, the face well lit. Put a copy into a folder for its shorts:
   `shorts/my-talk/media/my-talk.mp4`. Keep the original somewhere safe; the kit only reads it.
2. **Transcribe the whole talk** (fast, English): 
   `python -X utf8 scripts/transcribe_words.py shorts/my-talk/transcripts shorts/my-talk/media/my-talk.mp4`.
   Read `shorts/my-talk/transcripts/my-talk.txt`: every sentence with its time. For other languages add
   `--model large-v3 --language es` (or your language code).
3. **Look at the picture**: `python -X utf8 scripts/sheet.py video shorts/my-talk/talk-sheet.jpg 8
   shorts/my-talk/media/my-talk.mp4 0 1800 20` (a frame every 20 s of a 30-minute talk).
4. **Choose a moment** with `template/MOMENTS.md`: self-contained, a strong first sentence, a finished last thought,
   18 to 32 seconds of speech, at most 2 jump cuts, and never a cut that changes the meaning. Write down a shortlist
   of 3 to 6 and pick one.
5. **Transcribe the window exactly**, with a 2-second margin and the large model:
   `python -X utf8 scripts/transcribe_words.py shorts/my-talk/transcripts shorts/my-talk/media/my-talk.mp4
   --model large-v3 --ss 429 --to 456 --tag m01`. This writes `my-talk.m01.words.json`.
6. **Find the cuts and the framing.** For a recording with several cameras:
   `python -X utf8 scripts/detect_shots.py shorts/my-talk/media/my-talk.mp4 shorts/my-talk/shots-m01.json --ss 429
   --to 456`. For an edited video with its own captions or graphics, also run `scripts/detect_overlays.py`. Then draw
   your crops on the first frame of every shot and read the numbers off:
   `python -X utf8 scripts/grid_stills.py shorts/my-talk/media/my-talk.mp4 shorts/my-talk/crops-m01.jpg 2
   431.6:960:-420:1500 438.2:1000:-30:1080`.
7. **Write the spec.** Copy `template/spec.example.json` to `shorts/my-talk/01.json` and fill it in:
   the segments, a shot for each framing, the title in the speaker's own words, the label, the credits and the end
   cards. `template/SPEC.md` explains every field. Check it, and read the caption lines it prints:
   `python -X utf8 scripts/build_short.py shorts/my-talk/01.json --captions`
8. **Preview** full-size frames before rendering: the title, a caption in every shot, the end card:
   `python -X utf8 scripts/build_short.py shorts/my-talk/01.json --preview 0.04,2.5,9,16,end+2 --guides`.
   Open `shorts/my-talk/work/01/preview_v1_p1.jpg`. The guides show the face box (cyan), the caption line (red) and
   the right edge of the safe area (magenta). Fix the spec and preview again with `--tag p2`.
9. **Render**: `python -X utf8 scripts/build_short.py shorts/my-talk/01.json`. A 30-second short takes about 5 to
   10 minutes on a laptop. It writes one MP4 per end card into `shorts/my-talk/out/`.
10. **Check** the finished file, then look at everything it writes:

    ```text
    python -X utf8 scripts/check_short.py "shorts/my-talk/out/01 My first talk clip - summit v1.mp4" shorts/my-talk/checks --render shorts/my-talk/work/01/render_v1.json --at 0.04,1.0,9,16,end+2
    python -X utf8 scripts/verify_captions.py "shorts/my-talk/out/01 My first talk clip - summit v1.mp4" shorts/my-talk/work/01/render_v1.json shorts/my-talk/checks
    ```

    The first prints PASS or the problems (size, loudness, true peak, black frames) and writes a contact sheet at one
    frame per second and full-size frames. The second transcribes the finished short and lists every place where a
    caption differs from what is heard. Then watch it on your phone with sound, and post it yourself.

Something wrong? Change the spec, set `"version": "v2"` and render again. Nothing is ever overwritten.

## Use it with Claude Code

Open the kit folder in Claude Code (or Codex) and ask:

```text
Read SKILL.md and examples/simon-squibb/EXAMPLE.md. My talk is shorts/my-talk/media/my-talk.mp4.
Transcribe it, give me a shortlist of 4 moments as in template/MOMENTS.md, and wait for my pick.
Then write the spec, show me the preview frames, render, and run every check in SKILL.md before you
tell me it is done.
```

`SKILL.md` has the full method as steps an agent follows, including every check.

## The rules

- **Rights and consent.** Your own talk is yours. For anyone else's video you need the right to publish clips from
  it: ask the speaker or the owner first where you can. People in the audience who can be recognized in a close shot
  should agree too, or stay out of frame.
- **The fan-edit label.** A clip of someone else's video carries `"label": "FAN EDIT · NOT AN OFFICIAL VIDEO"` on
  every frame and credits the source on the end card ("Talk: <event>", "Fan edit by <your name>. Not an official
  video."). No logos of the event or the speaker's company.
- **Real words in their real meaning.** Segments stay in the order they were spoken. Remove pauses, fillers and
  asides only, and check that the kept words still say what the speaker meant (`template/MOMENTS.md`). The captions say
  exactly what is heard. No generated voice, no added words, no lip sync, no voice cloning.
- **Take it down if asked.** If the speaker or the owner asks you to remove a clip, remove it.
- **The competition's own rules** (100 Dreams applicant terms, https://helpbnk.com/spaces/100-dreams/about):
  one application and one pitch per person, posted in the 100 Dreams Space; a public video on TikTok or Instagram is
  optional (with #100Dreams, pointing people to your pitch) and is not a second pitch; "Bots, fake engagement and paid promotion will lead to disqualification";
  and only engagement inside the Space counts for the shortlist ("engagement on other platforms (e.g. TikTok and
  Instagram) does not count towards this"). Read the terms yourself before you post.
- **End cards say facts with a source.** `template/END-CARDS.md` has the two approved cards and the official sentence
  behind each line. The deadline card is only valid until 23:59 GST (UAE time) on December 11, 2026.
- **Posting is your job.** The kit makes the video. It never posts, uploads or sends anything.

## A spec from someone else

A spec can name files. The builder checks it before it reads anything: the schema is strict (an unknown key is an
error and every number must be a real number in a sane range); paths must lie under the spec's own folder unless you
add `--allow-absolute` (never use it on a spec you did not write); network paths, addresses and Windows device names
are always refused; links to other computers are refused; ffmpeg reads media files only (no playlists, no concat
lists) and is started without a shell. Nothing from a spec is passed to a shell or written into a web page.

## Costs and time

| Step | Cost |
|---|---|
| Transcription | $0, on your computer. small.en: roughly 5 to 15 minutes for a 30-minute talk; large-v3 on a 30-second window: 1 to 3 minutes on a laptop CPU |
| Preview, render, checks | $0. About 5 to 10 minutes per 30-second short (both end-card versions render together) |
| Speech models | a one-time download (0.5 to 3 GB) |

## Limits

- The output is always 1080 x 1920 at the source's frame rate. A source with a variable frame rate (some phone
  videos) should be converted to a constant rate first; the builder warns and prints the command.
- Landscape sources are the main case. A vertical source works too (`"h"` up to the source height), but there is
  little to reframe.
- No blur and no tracking of faces: you set the framing per shot (`"track"` keys follow a walking speaker).
- No music. The voice carries the short; the three synthesized sounds sit about 11 LU under it.
- The examples ship without footage, frames, audio or transcripts.
- Made by Florian Rolke. Not affiliated with 100 Dreams, HelpBnk, the 1 Billion Followers Summit or Simon Squibb.
