"""Assemble the chosen voice lines into one voice track with hand-set pauses, and write the timed script.

  python -X utf8 scripts/assemble.py <project>                    reads <project>/voice/NN.wav (pick_takes.py)
  python -X utf8 scripts/assemble.py <project> --voice-dir voice-v2
  python -X utf8 scripts/assemble.py <project> --placeholder      silent stand-in lines timed from syllables, so the
                                                                  page, events and sound can be built before voicing
  python -X utf8 scripts/assemble.py <project> --overwrite        replace the voice file the page plays now

Each line is trimmed, pauses inside it are shortened to "maxpause" (per line: "inside"), it is leveled, and it is
placed after the previous one with the pause from ad.json "pauses" ("after": {"4": 0.50} = the pause after line 4).
The pauses carry the drama: about 0.2 s between plain lines, 0.3 to 0.5 s after the hook and the open question, about
0.65 s held after the hard question (no caption, no cue), a long tail for the end card.

Writes page/assets/voice.wav (voice-v2.wav ... when it exists), timing.json, page/timing.js, and points index.html at
the new voice file with the new length.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

SR = 48000


def trim(x, thr_db=-42, pad=0.03):
    win = int(0.01 * SR)
    e = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, "same"))
    idx = np.where(e > 10 ** (thr_db / 20) * np.max(e))[0]
    a, b = max(0, idx[0] - int(pad * SR)), min(len(x), idx[-1] + int(0.08 * SR))
    return x[a:b].copy()


def tighten(y, maxpause):
    """Cut every silent run longer than maxpause down to maxpause. Returns the audio and the phrase starts (s)."""
    win = int(0.02 * SR)
    e = np.sqrt(np.convolve(y ** 2, np.ones(win) / win, "same"))
    quiet = e < 10 ** (-36 / 20) * np.max(e)
    runs, i, n = [], 0, len(y)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) / SR >= 0.16 and i > 0.05 * SR and j < n - 0.05 * SR:
                runs.append((i, j))
            i = j
        else:
            i += 1
    out, pos, starts, f = [], 0, [0.0], int(0.006 * SR)
    for a, b in runs:
        keep = min(b - a, int(maxpause * SR))
        seg = y[pos:a + keep // 2].copy()
        seg[-f:] *= np.linspace(1, 0, f)
        out.append(seg)
        pos = b - (keep - keep // 2)
        y[pos:pos + f] *= np.linspace(0, 1, f)
        starts.append((sum(len(s) for s in out) + (b - pos)) / SR)
    out.append(y[pos:])
    return np.concatenate(out), starts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--voice-dir", default="voice")
    ap.add_argument("--placeholder", action="store_true")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--name", default="voice.wav")
    a = ap.parse_args()
    P = C.Project(a.project)
    ad = P.ad()
    g = ad.get("pauses", {})
    after = {int(k): float(v) for k, v in g.get("after", {}).items()}
    inside = {int(k): float(v) for k, v in g.get("inside", {}).items()}
    voices = ad.get("voices", {})

    t, parts, lines = float(g.get("lead", 0.30)), [], []
    for line in ad["lines"]:
        n = int(line["n"])
        if a.placeholder:
            speed = float(line.get("speed", voices.get(line.get("voice"), {}).get("speed", 1.0)))
            dur = C.syllables(line["text"]) / (4.8 * speed) + 0.12
            y, ph = np.zeros(int(dur * SR)), [0.0]
            text = line["text"]
        else:
            f = P.root / a.voice_dir / f"{n:02d}.wav"
            if not f.exists():
                raise SystemExit(f"missing {f}: run pick_takes.py (or use --placeholder)")
            x, sr = sf.read(f, dtype="float64")
            if x.ndim > 1:
                x = x.mean(axis=1)
            if sr != SR:
                x = resample_poly(x, SR, sr)
            y, ph = tighten(trim(x), inside.get(n, float(g.get("maxpause", 0.22))))
            fd = int(0.008 * SR)
            y[:fd] *= np.linspace(0, 1, fd)
            y[-fd:] *= np.linspace(1, 0, fd)
            y *= 10 ** (-20 / 20) / np.sqrt(np.mean(y ** 2))
            rec = f.with_suffix(".json")
            text = json.loads(rec.read_text(encoding="utf-8"))["text"] if rec.exists() else line["text"]
            if text != line["text"]:
                print(f"  NOTE line {n}: the voiced text differs from ad.json: '{text}'")
        lines.append({"n": n, "text": text, "start": round(t, 3), "end": round(t + len(y) / SR, 3),
                      "ph": [round(t + p, 3) for p in ph]})
        parts.append((int(t * SR), y))
        t += len(y) / SR + after.get(n, float(g.get("default", 0.22)))
    dur = round(lines[-1]["end"] + float(g.get("tail", 1.60)), 2)
    out = np.zeros(int(dur * SR))
    for i, y in parts:
        out[i:i + len(y)] += y
    if np.max(np.abs(out)) > 0:
        out = np.tanh(out * 1.6) / 1.6 * 1.9                 # gentle saturation, then peak at -1.5 dBFS
        out *= 10 ** (-1.5 / 20) / np.max(np.abs(out))

    P.assets.mkdir(parents=True, exist_ok=True)
    cur = P.audio_src("voice")
    dst = cur if (a.overwrite and cur is not None) else C.next_free(P.assets / a.name)
    sf.write(str(dst), np.stack([out, out], 1), SR, subtype="PCM_16")
    T = {"duration": dur, "lines": lines}
    C.write_json(P.timing_path, T)
    (P.page / "timing.js").write_text("window.TIMING=" + json.dumps(T) + ";", encoding="utf-8")
    C.patch_index(P.page, voice_src="assets/" + dst.name, duration=dur)
    print(f"{dst.name}: {dur:.2f} s{' (placeholder, silent)' if a.placeholder else ''}; timing.json, timing.js, index.html updated")
    for l in lines:
        print(f"  {l['n']:02d} {l['start']:6.2f} - {l['end']:6.2f}  {l['text']}")
    if not 32.0 <= dur <= 40.0:
        print(f"  NOTE: {dur:.1f} s is outside the 32 to 40 s window: shorten lines, raise the voice speed a little "
              f"(1.05 to 1.1), or trim pauses, then voice and assemble again")


if __name__ == "__main__":
    main()
