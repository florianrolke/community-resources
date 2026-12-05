"""Word times of the finished voice track (faster-whisper, word timestamps). Writes <project>/words_whisper.json.

  python -X utf8 scripts/words.py <project>
  python -X utf8 scripts/words.py <project> --model base.en

Reads the voice file the page plays (the <audio id="voice"> in index.html). events.py turns these raw rows into the
word times the picture and the sound share: it pins each line's first word to the exact line start and fits the rest
to the onsets of the voice. Check the printout: a line whose words were not all heard falls back to estimated times.
"""
import argparse
import json
import sys
from math import gcd
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--model", default="small.en")
    a = ap.parse_args()
    P = C.Project(a.project)
    wav = P.audio_src("voice")
    if not wav or not wav.exists():
        raise SystemExit("no voice file: run assemble.py first")
    x, sr = sf.read(str(wav), dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    if np.max(np.abs(x)) < 1e-4:
        raise SystemExit(f"{wav.name} is silent (a placeholder): voice the lines first; events.py estimates word times meanwhile")
    g = gcd(16000, sr)
    x = resample_poly(x, 16000 // g, sr // g).astype(np.float32)
    from faster_whisper import WhisperModel
    m = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=4)
    segs, _ = m.transcribe(x, word_timestamps=True, beam_size=5, language="en", vad_filter=False,
                           condition_on_previous_text=False)
    out = []
    for s in segs:
        for w in s.words:
            out.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 3)})
    P.words_path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    n_text = sum(len(l["text"].split()) for l in P.timing()["lines"])
    print(f"{len(out)} words heard ({n_text} in the script) -> {P.words_path.name}")
    for o in out:
        print(f'{o["s"]:7.3f} {o["e"]:7.3f}  {o["w"]}')


if __name__ == "__main__":
    main()
