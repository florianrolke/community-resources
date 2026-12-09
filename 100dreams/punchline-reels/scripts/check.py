"""Checks on a finished render: what the file is, a frame every 2 s to look at, and whether a sound starts on each cut.

  python -X utf8 scripts/check.py <reel> [path/to/video.mp4] [--every 2]

Writes <reel>/render/checks-<video name>/: f01.jpg ... (one frame every --every seconds) and two tiled sheets, then
prints the ffprobe summary, the loudness and the sync gate. Look at every frame yourself: no face cut by the frame or a
panel edge, nothing covering a face, every word spelled right, no text touching the edges, no empty frames.

Sync gate: the cuts are found in the video (ffmpeg scene detection); a cut counts as "on sound" when an effect in
sfx-track.wav starts between 0.30 s before it and 0.12 s after it. At least 80 percent should be on sound. Cuts that
change only part of the frame (a whip pan, a card) are often not detected; they have their swoosh by design.
"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import stft

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Reel, cli, load_json, tool  # noqa: E402


def cuts(ff, mp4):
    r = subprocess.run([ff, "-hide_banner", "-i", str(mp4), "-an", "-vf", "scale=270:480,select='gt(scene,0.22)',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True)
    out = []
    for t in (float(m) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)):
        if t > 0.2 and (not out or t - out[-1] > 0.25):
            out.append(t)
    return out


def hits(wav):
    x, sr = sf.read(str(wav), always_2d=True)
    x = x.mean(axis=1)
    hop = int(0.005 * sr)
    f, t, Z = stft(x, sr, nperseg=1024, noverlap=1024 - hop)
    mag = np.abs(Z)
    flux = np.maximum(0, np.diff(np.log1p(mag * 50), axis=1)).sum(axis=0)
    flux = np.convolve(flux, np.ones(5) / 5, "same")
    rms = np.sqrt((mag ** 2).mean(axis=0))[1:]
    loud = 20 * np.log10(rms / (rms.max() + 1e-12) + 1e-12)
    thr = max(np.percentile(flux, 92), flux.max() * 0.04)
    tt = t[1:]
    return tt[[i for i in range(12, len(flux) - 12) if flux[i] > thr and flux[i] == flux[i - 12:i + 13].max() and loud[min(i + 6, len(loud) - 1)] > -42]]


def main():
    args, opt = cli(__doc__, valued=("--every",), npos=(1, 2))
    R = Reel(args[0])
    every = float(opt.get("--every", 2.0))
    if len(args) > 1:
        mp4 = Path(args[1])
    else:
        vids = [v for v in R.render.glob("*.mp4") if not re.fullmatch(r"raw(-v\d+)?|.*-raw(-v\d+)?", v.stem)]
        if not vids:
            raise SystemExit("no render yet: run render.py first")
        mp4 = max(vids, key=lambda v: v.stat().st_mtime)
    ff, fp = tool("ffmpeg"), tool("ffprobe")
    out = R.render / f"checks-{mp4.stem}"
    out.mkdir(exist_ok=True)
    info = subprocess.run([fp, "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration:format_tags=title",
                           "-of", "compact", str(mp4)], capture_output=True, text=True).stdout
    print(info.strip())
    e = subprocess.run([ff, "-hide_banner", "-nostats", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
    print(f"loudness: {m[-1] if m else '?'} LUFS integrated (target about -14)")
    if not any(out.glob("f*.jpg")):
        subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-i", str(mp4), "-vf", f"fps=1/{every},scale=540:-1", str(out / "f%02d.jpg")], check=True)
        frames = sorted(out.glob("f*.jpg"))
        for k, start in enumerate(range(1, len(frames) + 1, 12)):      # 12 frames per sheet, in order
            subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-framerate", "1", "-start_number", str(start), "-i", str(out / "f%02d.jpg"),
                            "-vf", "scale=270:-1,tile=6x2:padding=4", "-frames:v", "1", str(out / f"sheet-{k + 1}.jpg")], check=False)
    print(f"frames every {every} s and sheets: {out}")
    sfx = R.root / "sfx-track.wav"
    if sfx.exists():
        C, H = cuts(ff, mp4), hits(sfx)
        on = 0
        for c in C:
            d = H - c
            ok = bool(np.any((d >= -0.30) & (d <= 0.12)))
            on += ok
            near = d[np.argmin(np.abs(d))] if len(d) else 9
            print(f"  cut {c:6.2f} s  nearest sound {near:+.2f} s  {'on' if ok else 'OFF'}")
        pct = 100 * on / max(len(C), 1)
        print(f"sync gate: {on} of {len(C)} detected cuts on sound = {pct:.0f} % ({'pass' if pct >= 80 else 'below 80 %'})")
    EV = load_json(R.events_path)
    print(f"end card fully on screen for {EV.get('end_hold')} s (at least 2.5)")


if __name__ == "__main__":
    main()
