"""words.py: makes a first words.json for your own voice.

  python tools/words.py my-story --whisper voice.json     word times that Whisper measured in your recording
  python tools/words.py my-story --text "One jar. One photo."     no recording yet: guessed times, so you can start to draw

Whisper is a free speech recognizer that runs on your own computer: https://github.com/openai/whisper
With Whisper installed, this command writes voice.json:
  whisper voice.wav --model small --word_timestamps True --output_format json

The script groups the words into captions (at most 3 words or 17 characters) and marks the last word of every caption as stressed. That is only a
first guess. You decide which words are stressed: change "stress" in words.json by hand, or ask Claude Code.
Nothing shakes yet. Add "hit" to a word once something really lands on it.
A words.json that is already there is never overwritten; the new one is then called words-2.json. The kit reads only words.json."""
import argparse, json, re, sys
from pathlib import Path

q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
q.add_argument("story"); g = q.add_mutually_exclusive_group(required=True); g.add_argument("--whisper"); g.add_argument("--text")
a = q.parse_args(); story = Path(a.story); story.mkdir(parents=True, exist_ok=True)

if a.whisper:
    data = json.loads(Path(a.whisper).read_text(encoding="utf-8"))
    raw = [(w["word"].strip(), w["start"], w["end"]) for s in data["segments"] for w in s.get("words", [])]
    if not raw: sys.exit("This file has no word times. Run whisper again with:  --word_timestamps True")
else:                                                                # about 2.7 words a second, longer words take longer, a full stop is a pause
    raw, t = [], 0.1
    for word in a.text.split():
        length = .14 + .035 * len(re.sub(r"\W", "", word)); raw.append((word, round(t, 2), round(t + length, 2)))
        t += length + .04 + (.38 if word[-1] in ".!?" else .16 if word[-1] in ",;" else 0)

words, count, line = [], 0, ""
for i, (word, start, end) in enumerate(raw):
    before = raw[i - 1] if i else None
    new = not before or before[0][-1] in ".,!?;" or count >= 3 or len(line) + len(word) > 16 or start - before[2] > .35
    if new and words: words[-1].update(stress=2)
    count, line = (1, word) if new else (count + 1, f"{line} {word}")
    words.append({"word": word, "start": round(float(start), 2), "end": round(float(end), 2), **({"new": True} if new else {})})
words[-1].update(stress=2)

target, n = story / "words.json", 2
while target.exists(): target = story / f"words-{n}.json"; n += 1
lines = ",\n".join("    " + json.dumps(w, ensure_ascii=False) for w in words)
target.write_text(f'{{\n  "seconds": {round(words[-1]["end"] + 1, 2)},\n  "words": [\n{lines}\n  ],\n  "extra": []\n}}\n', encoding="utf-8")
print(f"{len(words)} words written to {target}. Now choose the stressed words in it.")
if target.name != "words.json": print(f"Careful: there was already a words.json, and the kit reads only that one.\nTo use the new words, rename words.json to words-old.json and {target.name} to words.json.")
