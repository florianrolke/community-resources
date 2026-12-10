"""Frames of the source with a pixel grid and your proposed 9:16 crop drawn on them, so you can read the crop numbers
for a shot straight off the picture. Never overwrites.

Usage (from the kit folder):
  python -X utf8 scripts/grid_stills.py <video> <out.jpg> <cols> <t>[:x:y0:h] [<t>[:x:y0:h] ...] [--cap 1232]

  t       source time in seconds (pick the first frame of each camera shot, and the frame where the head is highest)
  x y0 h  optional crop, the same numbers as a shot in the spec: x = center of the crop, y0 = its top (negative =
          headroom above the frame), h = its height, all in source pixels; the width is h * 9 / 16
For a crop it draws, in source pixels: the crop (yellow), the face box of the finished short (cyan, x 65 to 888,
y 330 to 1000 of 1080 x 1920), and the caption line (red, at --cap, the spec's caption baseline). The grid has a line
every 100 source pixels. Each cell is 960 pixels wide, with a dark margin above and below the frame for headroom.
"""
import argparse
import subprocess
from io import BytesIO

from PIL import Image, ImageDraw

import common as C

CELL_W, MIN_MARGIN = 960, 150


def grab(vid, t):
    r = subprocess.run([C.tool("ffmpeg"), "-nostdin", "-v", "error", "-ss", f"{t:.3f}"] + C.FFMPEG_FILE_IN +
                       ["-i", str(vid), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise SystemExit(f"could not decode a frame at {t} s")
    return Image.open(BytesIO(r.stdout)).convert("RGB")


def main():
    ap = argparse.ArgumentParser(description="Frames with a grid and proposed crops.")
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("cols", type=int)
    ap.add_argument("frames", nargs="+", help="t or t:x:y0:h")
    ap.add_argument("--cap", type=float, default=1232, help="caption baseline in the short (default 1232)")
    a = ap.parse_args()
    vid = C.cli_path(a.video, "video", exts=C.VIDEO_EXT, must_exist=True)
    out = C.cli_path(a.out, "out", exts={".jpg", ".jpeg", ".png"})
    C.refuse_existing(out)
    if not 1 <= a.cols <= 6 or len(a.frames) > 60:
        raise SystemExit("1 to 6 columns, at most 60 frames")
    small, font = C.ui_font(13), C.ui_font(18)
    items = []
    for item in a.frames:
        p = item.split(":")
        try:
            items.append((float(p[0]), [float(x) for x in p[1:4]] if len(p) >= 4 else None))
        except ValueError:
            raise SystemExit(f"{item!r}: write t or t:x:y0:h with numbers")
    cells = []
    for t, crop in items:
        src = grab(vid, t)
        sw, sh = src.size
        k = CELL_W / sw                                   # source px -> cell px
        ch = int(round(sh * k))
        # a dark margin above the frame, tall enough for the largest headroom asked for (negative y0)
        MARGIN = max([MIN_MARGIN] + [int(-c[1] * k) + 20 for _, c in items if c and c[1] < 0])
        cell = Image.new("RGB", (CELL_W, ch + 2 * MARGIN), (12, 12, 12))
        cell.paste(src.resize((CELL_W, ch), Image.LANCZOS), (0, MARGIN))
        d = ImageDraw.Draw(cell, "RGBA")
        Y = lambda y: MARGIN + y * k
        for x in range(0, sw + 1, 100):
            d.line([(x * k, Y(0)), (x * k, Y(sh))], fill=(255, 255, 255, 150 if x % 500 == 0 else 60), width=1)
            if x % 200 == 0:
                d.text((x * k + 2, Y(0) + 2), str(x), fill=(255, 255, 0, 255), font=small)
        for y in range(0, sh + 1, 100):
            d.line([(0, Y(y)), (CELL_W, Y(y))], fill=(255, 255, 255, 150 if y % 500 == 0 else 60), width=1)
            d.text((2, Y(y) + 2), str(y), fill=(255, 255, 0, 255), font=small)
        label = f"{int(t // 60)}:{t % 60:05.2f}  ({t:.2f} s)"
        if crop:
            x, y0, h = crop
            w = h * 9 / 16
            x0 = min(max(x - w / 2, 0), sw - w)          # the same clamping as build_short.py
            y0 = min(y0, sh - h)
            s = h / 1920                                  # short px -> source px
            d.rectangle([x0 * k, Y(y0), (x0 + w) * k, Y(y0 + h)], outline=(255, 210, 63, 255), width=3)
            d.rectangle([(x0 + 65 * s) * k, Y(y0 + 330 * s), (x0 + 888 * s) * k, Y(y0 + 1000 * s)],
                        outline=(0, 230, 255, 255), width=2)
            d.line([((x0 + 65 * s) * k, Y(y0 + a.cap * s)), ((x0 + 888 * s) * k, Y(y0 + a.cap * s))],
                   fill=(255, 80, 80, 255), width=2)
            label += f"   crop x {x:g}, y0 {y0:g}, h {h:g}"
        d.rectangle([0, cell.height - 24, CELL_W, cell.height], fill=(0, 0, 0, 200))
        d.text((6, cell.height - 22), label, fill=(255, 220, 80, 255), font=font)
        cells.append(cell)
    rows = (len(cells) + a.cols - 1) // a.cols
    cw, chh = CELL_W + 6, max(c.height for c in cells) + 6
    sheet = Image.new("RGB", (a.cols * cw - 6, rows * chh - 6), (30, 30, 30))
    for i, c in enumerate(cells):
        sheet.paste(c, ((i % a.cols) * cw, (i // a.cols) * chh))
    sheet.save(out, quality=90)
    print("wrote", out, sheet.size)


if __name__ == "__main__":
    main()
