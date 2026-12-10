# Example: two Simon Squibb shorts

In December 2026 Florian Rolke made six vertical shorts from talks by Simon Squibb, the founder of HelpBnk, the company
that runs the 100 Dreams application platform and programme. Three came from his stage talk at the 1 Billion Followers Summit,
three from videos on his own YouTube channel. Florian's verdict on the shorts: "This was 10 out of 10 editing.
There's nothing else that's needed." One of the six was rejected because a jump cut changed what Simon meant
(`template/MOMENTS.md`, "The lesson from the example project").

This page shows how two of them were made: one from a multi-camera stage talk, one from a single-camera desk video.
Their specs are next to this file, with placeholder paths.

## Rights first

- **The footage belongs to the 1 Billion Followers Summit (the stage talk) and to Simon Squibb (the talk and his
  channel videos).** None of it is in this kit: no video, no frames, no audio, no transcript.
- The shorts were **fan edits**. Every picture frame carried the label "FAN EDIT · NOT AN OFFICIAL VIDEO", and every
  end card two credit lines: the source ("Talk: 1 Billion Followers Summit" or "From: Simon Squibb on YouTube") and
  "Fan edit by Florian Rolke. Not an official video."
- **Publishing clips of someone else's video needs care.** Ask the rights holder first where you can; keep the
  fan-edit label and the credit; use the speaker's real words in their real meaning; show no logos or burned-in
  graphics from the source; never clone the voice, add words or sync the lips to anything; and take the short down at
  once if the speaker or the owner asks. Their OK is what makes publishing safe; a label does not replace it.
- The kit does not download videos. To render these two specs you would need your own copy of each video and
  permission to publish clips from it. The specs are here to show the numbers, not to be rendered by everyone.

## Short 02: "You can't succeed on your own" (stage talk)

| | |
|---|---|
| Source | "Money Ruins Your Life \| Simon Squibb", channel 1 Billion Followers Summit, https://www.youtube.com/watch?v=ClTPe8l6fnA (18:59, 1920 x 1080, 25 fps; a finished multi-camera recording without captions) |
| Window | 0:20.76 to 0:48.40 (27.6 s of talk), one piece |
| First sentence | "It's impossible to make something successful on your own." |
| Last sentence | "We are stronger together." |
| Jump cuts | none |
| Spec | `spec-02-stage-talk.json` |
| Result | 31.24 s (27.64 s of talk + a 3.6 s end card), 1080 x 1920, 25 fps, -14.0 LUFS, -1.6 dBTP, loudness range 6.2 LU |

**Why this moment.** It opens on a claim, uses one picture everyone knows (an exam you take alone, an A or a D) and
lands on a short last line. It needs nothing from earlier in the talk. It also has the best footage of the talk: a
22-second medium close-up.

**Framing.**
- Shot 1, 0:20.76 to 0:26.12, the wide shot from the audience. His head sits at the very top of the source frame, so
  the crop starts 150 px above the frame (`"h": 740, "y0": -150`): that strip is filled with a dark, blurred
  extension of the top rows (the hall ceiling is dark there, so it blends in), and the title sits above his head.
- Shot 2, from the camera cut at 0:26.12, the medium close-up for 22 seconds, with a lazy follow: a key every 0.4 s
  (`"track"`) as he moves across the stage, linear between keys. 30 px of headroom (`"y0": -30`) keep his hair clear
  of the fan-edit label; in a preview without it, the label touched his hair.
- The title, SIMON SQUIBB / YOU CAN'T SUCCEED / ON YOUR OWN, shrank to 88 px to fit the width and stays 3.2 s.

## Short 06: "It has to start small" (desk video)

| | |
|---|---|
| Source | "How To Change Your Life", Simon Squibb's YouTube channel, https://www.youtube.com/watch?v=VvaoYLNXoeE (16:10, 1920 x 1080, 23.976 fps; one camera, cut by its editor between a close and a wide framing, with burned-in "Important: ..." lines, list cards, a name tag and an interview insert) |
| Window | 3:06.77 to 3:25.41, then 3:30.21 to 3:38.18 (26.6 s of talk) |
| First sentence | "When I started this whole platform, we now have 17 million followers." |
| Last sentence | "And that's what you need to do. Start small." |
| Jump cuts | one, over 3:25.4 to 3:30.2. It removes "That is not understood enough. When people see what I've got today, this big platform, millions of views," which sits under a burned-in "Important" line and leads into the sentence that is kept right after the jump ("People don't understand where it starts"). Both ends of the jump sit on his own edit cuts |
| Spec | `spec-06-desk-video.json` |
| Result | 30.20 s (26.61 s of talk + a 3.6 s end card), 1080 x 1920, 23.976 fps, -14.0 LUFS, -1.53 dBTP |

**Why this moment.** It answers a question many people have before they start ("where do I begin?") with his own
story: a 99-pound microphone and one interview. The numbers in it (17 million
followers, 500 million views a month) are his spoken words, not added text.

**Framing.**
- His head fills about half the frame height, so every shot gets headroom (a negative `y0`) to keep his hair clear
  of the label, and the captions sit lower (`"caption_base": 1450`) so they stay under his chin.
- The opening is framed small (`"h": 1505, "y0": -425`) with a darker headroom band (`"pad_gradient": [0.12, 0.55]`,
  because of a bright window behind him), so the title sits on dark ground above his head.
- The framing changes on his own edit cuts (close and wide, every 1 to 6 s), plus one extra change at a sentence
  start ("We get 500 million views a month.") and a tighter framing right after the jump, so the jump reads as a cut.
- The clip starts on the frame after a burned-in list card and ends before the next one. Every frame of the window
  was checked for burned-in text (`scripts/detect_overlays.py`, then frame by frame).

**Captions.** Two words got their audible start times (`"word_fixes"`: "When" at 186.82 and "people" at 210.30), and
three forced line breaks keep phrases together, for example "A 99 POUND" on one line and "MICROPHONE" on the next
(`"force_break_before"`). `"drop_words_after"` keeps any word that starts in the last fraction of a second, under the
fade, out of the captions.

## The checks that were made (both shorts)

- A contact sheet of each finished file at one frame per second, looked at frame by frame.
- Full-size frames of the title, of captions in every shot, and of both end cards, read word by word.
- The head is never cut; the face stays inside the face box in every shot; the title, the label and the captions never
  sit on the face.
- No burned-in text, list card, name tag or insert from the source anywhere in the short.
- The captions against the transcript of each source window (faster-whisper large-v3) and against a fresh large-v3
  transcription of each finished file: the same words. The jump in 06 was also checked with three smaller models.
  The next sentence after each clip is faded out and cannot be heard under the end card.
- No black frames, durations as planned, -14.0 LUFS integrated and a true peak at most -1.5 dBTP, measured on the
  finished files with `ffmpeg -i <file> -af ebur128=peak=true -f null -`.
- The end-card facts against the official terms (`template/END-CARDS.md`).

Known limit: both sources were 1080p uploads, and the 9:16 crops enlarge them up to 2.6 times, so the wide shots look
soft. Your own talk, filmed in 4K, crops much more cleanly.

## Builders

Short 02 was rendered with an earlier revision of the builder, short 06 with the revision that `scripts/build_short.py`
is made from. The look is the same in both. `build_short.py` adds: the frame rate read from the source, the label,
credits and end cards set in the spec instead of in the code, paths relative to the spec, and the check of the
encoded AAC file's true peak (one of the six shorts needed a hand-made limiter pass for that; the kit does it on its
own).
