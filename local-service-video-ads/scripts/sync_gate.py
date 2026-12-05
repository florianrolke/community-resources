"""Gate: does a sound start on every cut? (read-only, prints one line per project; exit code 1 below --min)

  python -X utf8 scripts/sync_gate.py <project>                      before rendering: the cuts are the shot starts
                                                                      in events.js, the hits come from the sfx file
                                                                      index.html plays
  python -X utf8 scripts/sync_gate.py <project> --video render/x.mp4  after rendering: the cuts are measured in the
                                                                      video (ffmpeg scene detection)
  python -X utf8 scripts/sync_gate.py <project> --min 0.8             the gate (default 80 percent)

A cut counts as "on sound" when an effect starts between 0.30 s before it (a swish runs during the move) and 0.12 s
after it; "off" means the nearest effect starts 0.12 to 0.60 s away (audibly early or late); "silent" means none
within 0.60 s. Effect starts are found as spectral-flux peaks of the effect track (the voice is not in it).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import stft

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402


def video_cuts(mp4):
    r = subprocess.run([C.ffmpeg(), "-hide_banner", "-threads", "4", "-i", str(mp4), "-an", "-vf",
                        "scale=270:480,select='gt(scene,0.22)',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True, **C.low_priority())
    out = []
    for t in (float(m) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)):
        if not out or t - out[-1] > 0.25:
            out.append(t)
    return [c for c in out if c > 0.2]


def shot_cuts(page):
    t = (page / "events.js").read_text(encoding="utf-8")
    m = re.search(r'"SHOTS"\s*:\s*(\[\[.*?\]\])', t, re.S)
    return [s[1] for s in json.loads(m.group(1))[1:]] if m else None


def hits(wav):
    x, sr = sf.read(str(wav), always_2d=True)
    x = x.mean(axis=1)
    hop = int(0.005 * sr)
    f, t, Z = stft(x, sr, nperseg=1024, noverlap=1024 - hop)
    mag = np.abs(Z)
    S = np.log1p(mag * 50)
    flux = np.maximum(0, np.diff(S, axis=1)).sum(axis=0)
    flux = np.convolve(flux, np.ones(5) / 5, "same")
    rms = np.sqrt((mag ** 2).mean(axis=0))[1:]
    loud = 20 * np.log10(rms / (rms.max() + 1e-12) + 1e-12)
    thr = max(np.percentile(flux, 92), flux.max() * 0.04)
    tt = t[1:]
    pk = [i for i in range(12, len(flux) - 12)
          if flux[i] > thr and flux[i] == flux[i - 12:i + 13].max() and loud[min(i + 6, len(loud) - 1)] > -42]
    return tt[pk]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--video")
    ap.add_argument("--min", type=float, default=0.8)
    a = ap.parse_args()
    P = C.Project(a.project)
    sfx = P.audio_src("sfx")
    if sfx is None or not sfx.exists():
        raise SystemExit("index.html plays no sfx file yet: run sfx_from_events.py")
    cuts = video_cuts(a.video) if a.video else shot_cuts(P.page)
    if not cuts:
        raise SystemExit("no cuts found (no SHOTS in events.js, or no scene changes in the video)")
    H = hits(sfx)
    on = off = sil = 0
    offs, bad = [], []
    for c in cuts:
        d = H - c
        if np.any((d >= -0.30) & (d <= 0.12)):
            on += 1
            continue
        near = d[np.argmin(np.abs(d))] if len(d) else 9.0
        if abs(near) <= 0.60:
            off += 1
            offs.append(near)
            bad.append(f"{c:.2f} s (nearest sound {near:+.2f} s)")
        else:
            sil += 1
            bad.append(f"{c:.2f} s (silent)")
    n = len(cuts)
    mo = f", median offset of the off cuts {np.median(offs):+.2f} s" if offs else ""
    src = Path(a.video).name if a.video else "events.js SHOTS"
    print(f"{P.root.name}: {n} cuts, {on / n:.0%} on sound, {off} off, {sil} silent{mo}  "
          f"(cuts from {src}, sound {sfx.name})")
    for b in bad:
        print("   fix:", b)
    if on / n < a.min:
        raise SystemExit(f"GATE FAILED: under {a.min:.0%} of cuts on sound")
    print(f"GATE PASSED ({a.min:.0%} or more)")


if __name__ == "__main__":
    main()
