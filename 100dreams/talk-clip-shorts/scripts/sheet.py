"""Contact sheets: frames of a video every few seconds on one picture, or existing stills tiled. Never overwrites.

Usage (from the kit folder):
  python -X utf8 scripts/sheet.py video  <out.jpg> <cols> <video> <t0> <t1> <step> [cell_w]
      frames of one video from t0 to t1 every <step> seconds (step 1 = one frame per second), labeled m:ss.ss
  python -X utf8 scripts/sheet.py images <out.jpg> <cols> <img> [<img> ...]
      tile existing stills, labeled with their file names
Use it on the whole talk (step 10 to 30) to see the cameras, on a chosen window (step 1) before you write the spec,
and on every finished short (step 1) before you post it.
"""
import os
import subprocess
import sys
from io import BytesIO

from PIL import Image, ImageDraw

import common as C


def tile(items, out, cols, cw=270):
    ims = []
    for label, im in items:
        im = im.convert("RGB")
        ims.append((label, im.resize((cw, max(1, round(im.height * cw / im.width))))))
    if not ims:
        sys.exit("no frames")
    ch = max(im.height for _, im in ims) + 22
    rows = (len(ims) + cols - 1) // cols
    sh = Image.new("RGB", (cols * cw, rows * ch), (20, 20, 20))
    d = ImageDraw.Draw(sh)
    f = C.ui_font(15)
    for i, (label, im) in enumerate(ims):
        x, y = (i % cols) * cw, (i // cols) * ch
        sh.paste(im, (x, y + 22))
        d.text((x + 4, y + 2), label, fill=(255, 220, 80), font=f)
    sh.save(out, quality=88)
    print("wrote", out, sh.size)


def main():
    if len(sys.argv) < 5 or sys.argv[1] not in ("video", "images"):
        sys.exit(__doc__)
    out = C.cli_path(sys.argv[2], "out", exts={".jpg", ".jpeg", ".png"})
    C.refuse_existing(out)
    cols = int(sys.argv[3])
    if not 1 <= cols <= 20:
        sys.exit("1 to 20 columns")
    if sys.argv[1] == "images":
        paths = [C.cli_path(p, "image", exts={".jpg", ".jpeg", ".png"}, must_exist=True) for p in sys.argv[4:]]
        tile([(os.path.splitext(p.name)[0], Image.open(p)) for p in paths], out, cols)
        return
    if len(sys.argv) < 8:
        sys.exit(__doc__)
    vid = C.cli_path(sys.argv[4], "video", exts=C.VIDEO_EXT, must_exist=True)
    t0, t1, step = float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7])
    cw = int(sys.argv[8]) if len(sys.argv) > 8 else 270
    if step <= 0 or (t1 - t0) / step > 400 or not 60 <= cw <= 1080:
        sys.exit("at most 400 frames per sheet, step above 0, cell width 60 to 1080")
    items, t = [], t0
    while t <= t1 + 1e-6:
        r = subprocess.run([C.tool("ffmpeg"), "-nostdin", "-v", "error", "-ss", f"{t:.3f}"] + C.FFMPEG_FILE_IN +
                           ["-i", str(vid), "-frames:v", "1", "-vf", f"scale={cw}:-2", "-f", "image2pipe",
                            "-c:v", "png", "-"], capture_output=True)
        if r.returncode == 0 and r.stdout:
            items.append((f"{int(t // 60)}:{t % 60:05.2f}", Image.open(BytesIO(r.stdout))))
        t += step
    tile(items, out, cols, cw)


if __name__ == "__main__":
    main()
