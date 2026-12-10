"""Find the camera cuts in a talk video by frame difference. Reads only. Never overwrites.

Usage (from the kit folder):
  python -X utf8 scripts/detect_shots.py <video> <out.json> [--ss S --to E] [--thr 28]

Decodes the window small and gray at the source frame rate, scores each frame by its difference to the previous one
(pixels plus brightness histogram), and marks a cut where the score is high and well above its neighbors. Writes
{"fps", "cuts": [t, ...], "shots": [{"s", "e"}], "scores": [...]} with source times, and prints the shot list.
A multi-camera recording of a stage talk changes camera every few seconds; these times are where a reframe or a
jump cut can hide. Check any doubtful cut on a contact sheet (sheet.py) and lower --thr for soft cuts.
"""
import argparse
import json
import subprocess

import numpy as np

import common as C


def main():
    ap = argparse.ArgumentParser(description="Find camera cuts.")
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--ss", type=float, default=0.0)
    ap.add_argument("--to", type=float)
    ap.add_argument("--thr", type=float, default=28.0)
    a = ap.parse_args()
    vid = C.cli_path(a.video, "video", exts=C.VIDEO_EXT, must_exist=True)
    out = C.cli_path(a.out, "out", exts={".json"})
    C.refuse_existing(out)
    info = C.probe(vid)
    num, den = info["r_frame_rate"] or (25, 1)
    fps = num / den
    w, h = 160, 90
    cmd = [C.tool("ffmpeg"), "-nostdin", "-v", "error", "-ss", f"{a.ss:.3f}"] + \
          (["-to", f"{a.to:.3f}"] if a.to else []) + C.FFMPEG_FILE_IN + \
          ["-i", str(vid), "-vf", f"fps={num}/{den},scale={w}:{h}:flags=area,format=gray", "-f", "rawvideo",
           "-pix_fmt", "gray", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    if len(fr) < 2:
        raise SystemExit("too few frames in the window")
    d = np.zeros(len(fr), np.float32)
    d[1:] = np.abs(fr[1:] - fr[:-1]).mean(axis=(1, 2))
    hist = np.stack([np.histogram(f, bins=32, range=(0, 256))[0] for f in fr]).astype(np.float32) / (w * h)
    hd = np.zeros(len(fr), np.float32)
    hd[1:] = np.abs(hist[1:] - hist[:-1]).sum(axis=1) * 100
    score = d + 0.5 * hd
    cuts = []
    for i in range(1, len(score)):
        lo, hi = max(1, i - 12), min(len(score), i + 13)
        loc = np.median(np.concatenate([score[lo:i], score[i + 1:hi]])) if hi - lo > 2 else 0
        if score[i] > a.thr and score[i] > 3.0 * loc + 6 and score[i] == score[max(1, i - 2):i + 3].max():
            if not cuts or i - cuts[-1] > 5:
                cuts.append(i)
    times = [round(a.ss + i / fps, 3) for i in cuts]
    end = round(a.ss + len(fr) / fps, 3)
    bounds = [round(a.ss, 3)] + times + [end]
    shots = [{"s": bounds[k], "e": bounds[k + 1]} for k in range(len(bounds) - 1)]
    with open(out, "x", encoding="utf-8") as fh:
        json.dump({"video": vid.name, "fps": f"{num}/{den}", "ss": a.ss, "end": end, "cuts": times, "shots": shots,
                   "scores": [round(float(x), 2) for x in score]}, fh)
    print(f"{len(times)} cuts, {len(shots)} shots in {end - a.ss:.1f} s -> {out}")
    for s in shots:
        print(f"  {int(s['s'] // 60)}:{s['s'] % 60:05.2f} to {int(s['e'] // 60)}:{s['e'] % 60:05.2f}  "
              f"({s['e'] - s['s']:.2f} s)   source seconds {s['s']:.3f} to {s['e']:.3f}")


if __name__ == "__main__":
    main()
