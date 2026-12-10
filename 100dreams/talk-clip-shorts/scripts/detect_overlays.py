"""Find the stretches of a talk video that carry burned-in text or graphic inserts. Reads only. Never overwrites.

Usage (from the kit folder):
  python -X utf8 scripts/detect_overlays.py <video> <out.json> [--step 0.5] [--ss S --to E]

Edited talking-head videos often carry their own captions, "Important: ..." lines, name tags, list cards or
interview inserts. A short made from them must not show any of it (it would sit under your captions and read as a
mess, and it is the original editor's work). Per sample (every `step` seconds, decoded at 480 x 270) it scores:
  text  : bright white or saturated yellow pixels in the lower third (78 to 98 percent of the height)
  card  : the share of near-white, low-saturation pixels in the left 60 percent of the frame (list or graphic cards)
  change: the mean difference to the previous sample (scene changes, for example an inserted interview)
It prints the flagged stretches (padded by 1 s) and the large picture changes. These are leads, not proof: look at
every chosen window frame by frame (sheet.py at 1 frame per second, then the exact frames around each cut).
"""
import argparse
import json
import subprocess

import numpy as np

import common as C


def main():
    ap = argparse.ArgumentParser(description="Find burned-in text and inserts.")
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--step", type=float, default=0.5)
    ap.add_argument("--ss", type=float, default=0.0)
    ap.add_argument("--to", type=float)
    a = ap.parse_args()
    if not 0.04 <= a.step <= 10:
        raise SystemExit("--step is 0.04 to 10 seconds")
    vid = C.cli_path(a.video, "video", exts=C.VIDEO_EXT, must_exist=True)
    out = C.cli_path(a.out, "out", exts={".json"})
    C.refuse_existing(out)
    w, h = 480, 270
    r = subprocess.run([C.tool("ffmpeg"), "-nostdin", "-v", "error", "-ss", f"{a.ss:.3f}"] +
                       (["-to", f"{a.to:.3f}"] if a.to else []) + C.FFMPEG_FILE_IN +
                       ["-i", str(vid), "-vf", f"fps={1 / a.step},scale={w}:{h}:flags=area", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, 3).astype(np.int16)
    rows, prev = [], None
    band = slice(int(h * 0.78), int(h * 0.98))
    for i, f in enumerate(fr):
        R, G, B = f[..., 0], f[..., 1], f[..., 2]
        white = (R[band] > 225) & (G[band] > 225) & (B[band] > 215)
        yellow = (R[band] > 210) & (G[band] > 180) & (B[band] < 90)
        text = int(white.sum() + yellow.sum())
        left = f[:, : int(w * 0.6)]
        mx, mn = left.max(axis=2), left.min(axis=2)
        card = float(((mx > 200) & (mx - mn < 25)).mean())
        change = float(np.abs(f - prev).mean()) if prev is not None else 0.0
        prev = f
        rows.append({"t": round(a.ss + i * a.step, 2), "text": text, "card": round(card, 3),
                     "change": round(change, 1)})
    texts = np.array([x["text"] for x in rows]) if rows else np.zeros(1)
    base = float(np.median(texts))
    flags = [x["t"] for x in rows if x["text"] > max(60, base * 4) or x["card"] > 0.25]
    spans = []
    for t in flags:
        if spans and t - spans[-1][1] <= 1.5:
            spans[-1][1] = t
        else:
            spans.append([t, t])
    spans = [[max(0, x - 1.0), y + 1.0] for x, y in spans]
    with open(out, "x", encoding="utf-8") as fh:
        json.dump({"video": vid.name, "step": a.step, "median_text": base, "spans": spans, "rows": rows}, fh)
    print(f"median text score {base:.0f}; {len(spans)} flagged stretches -> {out}")
    for x, y in spans:
        print(f"  {int(x // 60)}:{x % 60:05.2f} to {int(y // 60)}:{y % 60:05.2f}   source seconds {x:.2f} to {y:.2f}")
    big = [x["t"] for x in rows if x["change"] > 25]
    print("large picture changes at:", ", ".join(f"{int(t // 60)}:{t % 60:04.1f}" for t in big[:80]) or "none")


if __name__ == "__main__":
    main()
