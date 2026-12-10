# Where everything comes from

| Part | Source | What you may do |
|---|---|---|
| The scripts in `scripts/` | this kit's own code, from the builder that made the example shorts; `make_sfx.py` is Florian Rolke's own sound-effects synthesizer, numpy only | Use them, change them, make shorts with them |
| Title, caption and end-card font, Barlow | Google Fonts, https://fonts.google.com/specimen/Barlow, SIL Open Font License 1.1 | Download it yourself into `fonts/`. The kit does not ship the font file. The license allows use in videos and redistribution under its terms |
| Sound effects | synthesized while rendering by `scripts/make_sfx.py` (numpy), from sine tones and filtered noise; no samples, no recordings | They are made on your computer from code in this kit |
| Speech models | faster-whisper (https://github.com/SYSTRAN/faster-whisper, MIT License) downloads Whisper models (OpenAI, MIT License) from Hugging Face the first time you transcribe | Under their own licenses |
| End-card facts | the official 100 Dreams applicant terms (https://helpbnk.com/spaces/100-dreams/about) and the official page (https://www.1billionsummit.com/100dreams), quoted in `template/END-CARDS.md` | Quote them as facts; check them again on the day you post |
| The Simon Squibb example | the two specs and the notes only | The footage, the frames, the audio and the transcripts are not included. They belong to the 1 Billion Followers Summit and to Simon Squibb |
| ffmpeg, Python, numpy, OpenCV, Pillow, faster-whisper | installed by you | Under their own licenses |

## Your own media

- **Your own talk:** yours. People in the audience who can be recognized in a close shot should agree, or stay out of
  frame.
- **Someone else's talk:** the footage belongs to its owner and the words to the speaker. You need their permission to
  publish clips; a fan-edit label and a credit do not replace it. Keep the label, credit the source, keep their words
  in their meaning, show no logos, and take a clip down when asked (README, "The rules").
- **No music** is used or shipped. If you add music in the app, use only music the app licenses for you or that you
  have the right to use.

Made by Florian Rolke. Not affiliated with 100 Dreams, HelpBnk, the 1 Billion Followers Summit or Simon Squibb.
