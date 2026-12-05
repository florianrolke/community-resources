"""How expressive is a voice take? Pitch range and pitch variation in semitones (higher = livelier, less monotonous).

  python -X utf8 scripts/expressiveness.py take-a.wav take-b.wav take-c.wav
  python -X utf8 scripts/expressiveness.py takes/a/04.wav takes/b/04.wav takes/c/04.wav

Measured on voiced frames only (numpy autocorrelation pitch, 40 ms frames, 10 ms hop): median pitch (Hz, lower =
deeper), pitch variation (standard deviation in semitones), pitch range (10th to 90th percentile in semitones),
loudness variation (standard deviation in dB). Keep the take with the largest range that also reads back word for
word (rank_takes.py checks that). Aim for 7 semitones or more on narration lines. Use it to compare voices too: the
same test line voiced by several candidates shows which ones stay flat.
"""
import sys
import wave
from pathlib import Path

import numpy as np


def load(path):
    with wave.open(str(path)) as w:
        sr, ch, n, sw = w.getframerate(), w.getnchannels(), w.getnframes(), w.getsampwidth()
        raw = w.readframes(n)
    if sw != 2:
        import soundfile as sf
        x, sr = sf.read(str(path), always_2d=True)
        x = x.mean(axis=1).astype(np.float32)
    else:
        x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
        if ch > 1:
            x = x.reshape(-1, ch).mean(axis=1)
    if sr >= 32000:
        x, sr = x[::2], sr // 2
    return x, sr


def features(paths):
    f0s, dbs = [], []
    for p in paths:
        x, sr = load(p)
        win, hop = int(0.04 * sr), int(0.01 * sr)
        lo, hi = int(sr / 400), int(sr / 60)
        rms_all = np.array([np.sqrt(np.mean(x[i:i + win] ** 2)) for i in range(0, len(x) - win, hop)])
        if not len(rms_all):
            continue
        gate = np.percentile(rms_all, 60) * 0.5
        for k, i in enumerate(range(0, len(x) - win, hop)):
            if rms_all[k] < gate:
                continue
            fr = x[i:i + win] - x[i:i + win].mean()
            ac = np.correlate(fr, fr, "full")[win - 1:]
            if ac[0] <= 0:
                continue
            ac = ac / ac[0]
            lag = lo + int(np.argmax(ac[lo:hi]))
            if ac[lag] < 0.45:
                continue
            f0s.append(sr / lag)
            dbs.append(20 * np.log10(rms_all[k] + 1e-9))
    f0 = np.array(f0s)
    if len(f0) < 20:
        return None
    f0 = np.convolve(f0, np.ones(5) / 5, mode="valid")
    st = 12 * np.log2(f0 / np.median(f0))
    return {"median_hz": round(float(np.median(f0)), 1), "pitch_var_st": round(float(np.std(st)), 2),
            "pitch_range_st": round(float(np.percentile(st, 90) - np.percentile(st, 10)), 2),
            "loud_var_db": round(float(np.std(dbs)), 2)}


def main():
    files = [a for a in sys.argv[1:] if a != "files"]          # "files" kept for the old command form
    if not files:
        raise SystemExit(__doc__)
    best = None
    for f in files:
        v = features([Path(f)])
        if v is None:
            print(f"{f}  too little voiced audio to measure")
            continue
        print(f"{f}  range {v['pitch_range_st']:5.2f} st  var {v['pitch_var_st']:4.2f} st  pitch {v['median_hz']:6.1f} Hz  "
              f"loudness var {v['loud_var_db']:4.2f} dB")
        if best is None or v["pitch_range_st"] > best[1]:
            best = (f, v["pitch_range_st"])
    if best:
        print(f"liveliest: {best[0]} ({best[1]} st)")


if __name__ == "__main__":
    main()
