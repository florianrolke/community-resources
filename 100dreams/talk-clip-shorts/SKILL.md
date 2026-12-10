---
name: talk-clip-shorts
description: Turn one long landscape talk video (a stage talk, a podcast, a desk video) into vertical 1080 x 1920 shorts with Python and ffmpeg, at $0 and with no video editor. Pick one self-contained moment (strong first sentence, finished last thought, 18 to 32 s of speech, at most 2 jump cuts that never change the meaning), reframe it shot by shot to 9:16 with headroom, put a title on the first frame, add word-timed captions with the spoken word in yellow, a persistent fan-edit label when the video is someone else's, end cards with sourced facts, synthesized swooshes on the title and the end-card cut, and level it to -14 LUFS with a true peak at most -1.5 dBTP. One spec JSON per short; checks before and after the render (preview frames with guides, a 1 fps contact sheet, full-size frames, captions against a fresh transcription, loudness, no burned-in source text, head never cut). Use when someone wants shorts or reels from their own talk or pitch video, wants clips of a talk like the Simon Squibb example, needs a 100 Dreams or 1 Billion Followers Summit end card, or has a talk short whose framing, captions or sound need fixing.
---

# Talk Clip Shorts

A talk short is one moment of a longer talk that works on its own. The kit reframes a landscape recording to 9:16
shot by shot, titles it, captions every word, ends on a card, and levels the sound. Everything a short needs is in
one spec file; `scripts/build_short.py` renders it. The method and the look come from six Simon Squibb shorts made in
December 2026 (`examples/simon-squibb/EXAMPLE.md`); their maker rated them "10 out of 10 editing".

Work in this order. Do not skip a check because the render "looks fine": every rule below exists because a draft
broke it.

## 0. Rights first

- **The user's own talk:** go ahead.
- **Someone else's video:** the user needs the right to publish clips of it. Say so before any work. The short then
  carries `"label": "FAN EDIT · NOT AN OFFICIAL VIDEO"`, credits the source on the end card, shows no logos, uses the
  speaker's real words in their real meaning, never clones the voice or syncs lips, and comes down if the speaker or
  the owner asks. Never download a video for the user; work only with a file they provide.
- Never post, upload or send anything. The kit makes files; the user posts.

## 1. Set up the talk folder

1. Copy the source into `shorts/<talk>/media/` (the kit only reads it).
2. Read its facts: `ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,avg_frame_rate:format=duration -of compact <file>`.
   Note the size (crops are in source pixels), the frame rate, and whether `r_frame_rate` and `avg_frame_rate`
   differ (a variable frame rate: convert to a constant rate first, the builder prints the command).

## 2. Read the whole talk

1. Transcribe it fast: `python -X utf8 scripts/transcribe_words.py shorts/<talk>/transcripts shorts/<talk>/media/<file>`
   (small.en, English; `--model large-v3 --language <code>` for other languages).
2. Read the `.txt` with its times, all of it.
3. Contact sheet of the whole talk, one frame every 10 to 30 s:
   `python -X utf8 scripts/sheet.py video shorts/<talk>/talk-sheet.jpg 8 <file> 0 <duration> 20`. Open it: where are
   the good close-ups, where is the speaker a speck?

## 3. Choose the moment (template/MOMENTS.md)

The rules, all of them:

1. Self-contained: needs nothing from before it.
2. A strong first sentence: a claim, a picture or a question in the first two seconds.
3. A finished last thought, ending in the pause after it.
4. 18 to 32 seconds of speech.
5. At most 2 jump cuts, each hidden on a camera cut or a framing change.
6. **Never cut so that the meaning changes.** Write every removed sentence next to the kept ones. Removable: a pause,
   a filler, an aside, a repeat. Not removable: a fact, a person, a doubt, a "but". The rejected example: a jump that
   removed "a lot of people helped me along the way" turned a story of being helped into a story of making it alone.
7. Segments in spoken order; no word added, moved or generated.

Write a shortlist of 3 to 6 candidates in the MOMENTS.md table (window, first and last sentence, speech length, theme,
footage, jumps and what they remove, verdict). Show it to the user and wait for their pick when you work for someone.

## 4. Exact words of the window

1. Transcribe the chosen window with a 2 s margin and the large model:
   `python -X utf8 scripts/transcribe_words.py shorts/<talk>/transcripts <file> --model large-v3 --ss <in-2> --to <out+2> --tag m01`.
2. From the word times: `in` about 0.1 to 0.2 s before the first word; `out` in the pause after the last word;
   `voice_fade` ending before the next word starts (default: the last 0.08 s before `out`).
3. Listen to the first and last word and every word next to a jump. A word the transcript hears unclearly (a name, a
   number, "push" or "pushed") is decided by listening and, if needed, a second model pass; then fix it with
   `word_fixes`. Never guess.

## 5. Cuts, inserts and burned-in text

1. Camera cuts in the window (multi-camera recordings):
   `python -X utf8 scripts/detect_shots.py <file> shorts/<talk>/shots-m01.json --ss <in> --to <out>`.
2. On an edited video (its own captions, "Important" lines, name tags, list cards, inserts):
   `python -X utf8 scripts/detect_overlays.py <file> shorts/<talk>/overlays.json`. Then a 1 fps sheet of the window
   (`scripts/sheet.py video ... <in> <out> 1`) and look at every cell. A window that shows burned-in text either moves,
   or gets a jump cut on the speaker's own edit cut with nothing from the covered stretch kept.
3. Jump cuts go where the picture changes anyway: a camera cut, or (single camera) a new framing that you add. After a
   jump on a single camera, frame tighter so it reads as a cut.

## 6. Framing, shot by shot

1. One shot per camera shot, plus a new framing at a sentence start where the picture holds long (every 1 to 6 s on a
   desk video). The first shot has `"from": 0`.
2. Draw the candidate crops on the first frame of every shot and on the frame where the head is highest:
   `python -X utf8 scripts/grid_stills.py <file> shorts/<talk>/crops.jpg 2 <t>:<x>:<y0>:<h> ... [--cap 1450]`.
3. The rules:
   - **The head is never cut.** Leave headroom: a negative `y0` adds a dark, blurred band above the source frame.
   - **The face stays inside the face box** (x 65 to 888, y 330 to 1000 of the short) in every shot. The right side
     stays clear for the app's buttons.
   - **Nothing sits on the face**: not the title, not the label (top left, y about 300), not the captions.
   - **The opening shot is framed smaller** (`h` larger than the source height, negative `y0`), so the title sits
     on dark ground above the head.
   - Captions at baseline 1232; at up to 1450 when the face fills the frame (under the chin). Never lower.
   - A walking speaker: `track` keys every 0.4 s with `"interp": "linear"`.
   - A bright window behind the speaker: `"pad_gradient": [0.12, 0.55]` darkens the headroom band.

## 7. Write the spec (template/SPEC.md)

Copy `template/spec.example.json` to `shorts/<talk>/<id>.json`. Fill in the segments, shots, title, label, credits and
end cards.

- **Title:** 1 or 2 lines in capitals, in the speaker's own words ("IT HAS TO / START SMALL"), never a claim they did
  not make. Kicker: the speaker's name.
- **Label:** `""` for the user's own talk; `"FAN EDIT · NOT AN OFFICIAL VIDEO"` for anyone else's.
- **Credits:** the source and the editor, for example "Talk: 1 Billion Followers Summit" and "Fan edit by <name>. Not
  an official video."
- **End cards:** facts only, each with its official source sentence in `"source"` (template/END-CARDS.md). Check the
  date: the 100 Dreams deadline card is valid only until 23:59 GST on December 11, 2026. Compare every line with the
  official terms (https://helpbnk.com/spaces/100-dreams/about) on the day of posting.

Then: `python -X utf8 scripts/build_short.py shorts/<talk>/<id>.json --captions`. Zero errors. Read every caption line:
1 to 3 words, no line ending on "the", "to", "a" when a better break exists, numbers and names kept together
(`force_break_before`, `no_break_before`).

## 8. Preview before rendering

`python -X utf8 scripts/build_short.py shorts/<talk>/<id>.json --preview 0.04,<title end - 0.3>,<0.5 s into each shot>,end+0.5,end+3 --guides`

Open the sheet (`work/<id>/preview_<version>_p1.jpg`) and answer in writing:

1. Is the title readable on the first frame, above the head, inside the safe width?
2. Is the head whole and the face inside the cyan box in every shot?
3. Do the label and the captions stay off the face? Is the caption line (red) under the chin?
4. Is there any burned-in text, logo or insert from the source in frame?
5. Do the end cards read cleanly, with every line inside the safe area?

Fix the spec and preview again with a new `--tag` until all five pass.

## 9. Render and check

Render: `python -X utf8 scripts/build_short.py shorts/<talk>/<id>.json`. It writes one MP4 per end card into
`out/` and `render_<version>.json` into `work/<id>/`. It never overwrites; a change means a new `"version"`.

Then every check below, on every file you hand over:

1. **Technical:** `python -X utf8 scripts/check_short.py <short.mp4> shorts/<talk>/checks --render work/<id>/render_<version>.json --at 0.04,1.0,<a caption in each shot>,end+2`
   must print PASS: 1080 x 1920, audio present, -14 LUFS +/- 0.5 integrated, true peak at most -1.5 dBTP, no black
   frames. Report the measured numbers.
2. **Contact sheet at 1 frame per second** (`... - sheet 1fps.jpg`): open it and look at every cell. Head whole,
   face in the box, no burned-in text, the title gone before a close-up that it would cover, the end card at the end.
3. **Full-size frames** of the title (first frame and 1.0 s), of a caption in every shot, and of each end card after
   every line has landed (end+2 or later), for every variant: read every word on them.
4. **Captions against the finished audio:** `python -X utf8 scripts/verify_captions.py <short.mp4> work/<id>/render_<version>.json shorts/<talk>/checks`
   (large-v3). Every difference is listened to and resolved: a real caption error is fixed in the spec; a mishearing
   by the model is noted. No word may be heard after the cut to the end card.
5. **Meaning:** read the captions alone, start to end. Would the speaker say this is what they meant?
6. **Facts:** every end-card line against its source sentence and the official page on the day.
7. **Listen once with sound, start to end:** the swoosh peaks on the title and on the end-card cut, the thud as the
   end card settles, no click at a jump cut, no clipped first or last word.

Hand over: the file paths, duration, loudness and true peak, what was checked, and anything still open.

## 10. Common failures (seen in real drafts)

1. **A jump that changes the meaning.** "A lot of people helped me along the way" removed under burned-in text; the
   short said the opposite of the speaker's story. Rejected.
2. **A clipped word at a jump.** The end of "distract you" was cut and a check transcription heard "distract us". Move
   the jump to the pause; listen to every joint.
3. **The label on the hair.** In close-ups the top-left label touched the speaker's hair. 30 px of headroom fixed it.
4. **Captions on the chin.** In a desk video the face fills half the frame; baseline 1232 sits on the chin. 1450.
5. **A title over the head.** The opening shot framed like the rest puts the title on the forehead. Frame it smaller.
6. **Burned-in text from the source** (a channel's own "Important" lines and list cards) under your captions. Scan,
   then cut around it on the speaker's own edit cuts.
7. **True peak above -1.5 dBTP after AAC encoding.** The builder now checks the encoded file and adds a limiter.
8. **The next sentence under the end card.** `voice_fade` must end before the next word.
9. **A deadline end card after the deadline.** Check the date before posting.

## 11. Files

| File | Job |
|---|---|
| `scripts/build_short.py` | `--captions` (check and plan), `--preview` (frames with `--guides`), the render |
| `scripts/transcribe_words.py` | word-timed transcripts, whole talk or window |
| `scripts/detect_shots.py`, `scripts/detect_overlays.py` | camera cuts; burned-in text and inserts |
| `scripts/grid_stills.py`, `scripts/sheet.py` | crops on a grid; contact sheets |
| `scripts/check_short.py`, `scripts/verify_captions.py` | the technical check; captions against the finished audio |
| `scripts/make_sfx.py` | the synthesized sounds ("swiss" voice) |
| `scripts/common.py` | ffmpeg, ffprobe and font lookup, safe paths, loudness measurement |
| `template/` | `spec.example.json`, `SPEC.md`, `MOMENTS.md`, `END-CARDS.md` |
| `examples/simon-squibb/` | `EXAMPLE.md` and the two specs |
