"""Synthesize light-leak overlay clips into overlays/ (MP4, 540 x 960, 30 fps, 1 s), so no licensed overlay is
needed. numpy, OpenCV and ffmpeg; $0. The same clips come out on every computer.

    python -X utf8 scripts/make_leaks.py [--out <folder>]

A leak is warm or teal light on black. The renderer screen-blends the first 18 frames (0.6 s) of a leak at 85 percent
from the time in the cut's "leaks" list; put a leak 0.1 s before a zoom or flash cut, at most 2 or 3 per reel.

  leak-orange-a.mp4   warm orange, sweeps in from the top left
  leak-orange-b.mp4   amber, rises from the bottom right
  leak-orange-c.mp4   warm orange bloom from the center with a soft flare streak
  leak-teal.mp4       teal and a little warm white, sweeps in from the right

Existing files are kept, never overwritten.
"""
import argparse
import subprocess
from pathlib import Path

import cv2
import numpy as np

import common

W, H, N = 540, 960, 30


def blob(cx, cy, rx, ry, color, yy, xx):
    g = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
    return g[..., None] * np.float32(color)[None, None, :]


def leak(kind):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rng = np.random.default_rng({"a": 1, "b": 2, "c": 3, "teal": 4}[kind])
    grain = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 30)
    grain = 0.75 + 0.5 * (grain - grain.min()) / max(1e-6, grain.max() - grain.min())
    frames = []
    for i in range(N):
        p = i / 17.0  # the renderer uses frames 0 to 17
        amp = min(1.0, (i + 1) / 4.0) * float(np.exp(-max(0.0, p - 0.25) * 3.2))
        if kind == "a":
            img = blob(-60 + 700 * p, 120 + 380 * p, 420, 520, (255, 140, 40), yy, xx)
            img += blob(-20 + 520 * p, 60 + 260 * p, 190, 240, (255, 215, 150), yy, xx) * 0.8
        elif kind == "b":
            img = blob(600 - 520 * p, 1000 - 520 * p, 460, 560, (255, 120, 30), yy, xx)
            img += blob(560 - 420 * p, 960 - 380 * p, 200, 260, (255, 200, 110), yy, xx) * 0.7
        elif kind == "c":
            s = 1.0 + 0.8 * p
            img = blob(W / 2, H * 0.45, 260 * s, 380 * s, (255, 150, 50), yy, xx)
            img += blob(W / 2, H * 0.45, 900 * s, 26, (255, 190, 120), yy, xx) * 0.75  # flare streak
            img += blob(W / 2, H * 0.45, 90 * s, 110 * s, (255, 235, 200), yy, xx) * 0.6
        else:
            img = blob(640 - 720 * p, 300 + 200 * p, 420, 600, (40, 190, 200), yy, xx)
            img += blob(600 - 600 * p, 260 + 160 * p, 160, 220, (210, 245, 235), yy, xx) * 0.6
        img = img * grain[..., None] * amp
        frames.append(np.clip(img, 0, 255).astype(np.uint8))
    return frames


def write(path, frames, ffmpeg):
    cmd = [ffmpeg, "-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30",
           *common.FFMPEG_PIPE_IN, "-i", "-",
           "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", "-n", str(path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(f.tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit(f"ffmpeg failed writing {path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(common.OVERLAYS_DIR), help="folder for the clips (default: overlays/)")
    a = ap.parse_args()
    ffmpeg = common.find_ffmpeg()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for kind, name in (("a", "leak-orange-a.mp4"), ("b", "leak-orange-b.mp4"), ("c", "leak-orange-c.mp4"),
                       ("teal", "leak-teal.mp4")):
        p = out / name
        if p.exists():
            print(f"kept   {p} (already there)")
            continue
        write(p, leak(kind), ffmpeg)
        print(f"wrote  {p}")


if __name__ == "__main__":
    main()
