"""Stand-in pictures so the page works before any image is generated (free, no API).

  python -X utf8 scripts/make_placeholders.py <project>

For every shot in ad.json whose picture is missing from page/assets: a dark solid-color JPEG of the shot's size
("V" 1152 x 2048, "L" 2048 x 1152, or [w, h]) labeled with the shot id and its note. Also the film grain texture
(grain.png) and a stand-in logo (logo.png: a house and a drop on a navy tile) when they are missing.
Never overwrites: existing files are kept. Replace the stand-ins with your real pictures (prep_assets.py).
"""
import argparse
import sys
import textwrap
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

SIZES = {"V": (1152, 2048), "L": (2048, 1152)}
PALETTE = {"night": (28, 36, 52), "day": (58, 52, 44), "eve": (54, 40, 34), "end": (34, 30, 26)}


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:          # Pillow older than 10.1
        return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    a = ap.parse_args()
    P = C.Project(a.project)
    P.assets.mkdir(parents=True, exist_ok=True)
    made = 0
    for i, sh in enumerate(P.ad()["shots"]):
        dst = P.assets / sh.get("src", sh["id"] + ".jpg")
        if dst.exists():
            continue
        size = sh.get("size", "V")
        w, h = SIZES.get(size, size) if isinstance(size, str) else size
        base = np.array(PALETTE.get(sh.get("grade", "day"), (50, 48, 44)), dtype=float)
        base = np.clip(base + (i % 3 - 1) * 6, 0, 255)
        # a soft vertical gradient, so a camera move is visible on the stand-in
        g = np.linspace(1.15, 0.8, h)[:, None, None]
        img = Image.fromarray(np.clip(np.ones((h, w, 3)) * base * g, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        # label inside the part of the picture the camera shows at the start of the shot (cam "a" = x, y, zoom),
    # below the brand bug
        cx, cy, z = sh.get("cam", {}).get("a", [0.5, 0.46, 1.02])
        sc = max(1080 / w, 1920 / h) * z
        vw, vh = 1080 / sc, 1920 / sc
        x0 = min(max(0, cx * w - vw / 2), w - vw)
        y0 = min(max(0, cy * h - vh / 2), h - vh)
        d.text((x0 + vw * 0.08, y0 + vh * 0.20), sh["id"], fill=(235, 225, 205), font=font(int(vw * 0.12)))
        y = y0 + vh * 0.20 + vw * 0.16
        for row in textwrap.wrap(sh.get("note", ""), 34):
            d.text((x0 + vw * 0.08, y), row, fill=(205, 195, 175), font=font(int(vw * 0.035)))
            y += vw * 0.05
        d.text((x0 + vw * 0.08, y0 + vh * 0.88), "PLACEHOLDER", fill=(150, 140, 125), font=font(int(vw * 0.04)))
        img.save(dst, quality=85)
        made += 1
        print(f"{dst.name} ({w} x {h})")
    grain = P.assets / "grain.png"
    if not grain.exists():
        r = np.random.default_rng(7)
        n = np.clip(128 + r.normal(0, 38, (480, 270)), 0, 255).astype(np.uint8)
        Image.fromarray(n, "L").save(grain, optimize=True)
        print("grain.png")
        made += 1
    logo = P.assets / "logo.png"
    if not logo.exists():
        n = 256
        img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((0, 0, n - 1, n - 1), radius=52, fill=(20, 36, 75, 255))
        gold = (205, 168, 78, 255)
        d.line([(60, 128), (128, 66), (196, 128)], fill=gold, width=14, joint="curve")   # the roof
        d.line([(80, 116), (80, 192), (176, 192), (176, 116)], fill=gold, width=12, joint="curve")
        d.ellipse((112, 140, 144, 172), fill=gold)                                        # a drop
        d.polygon([(128, 118), (114, 150), (142, 150)], fill=gold)
        img.save(logo, optimize=True)
        print("logo.png (stand-in: replace with YOUR logo, square, about 256 px)")
        made += 1
    print(f"{made} placeholder file(s) written" if made else "nothing missing")


if __name__ == "__main__":
    main()
