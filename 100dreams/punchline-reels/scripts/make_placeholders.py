"""Stand-ins, so a reel renders before you have pictures or voices ($0, all local).

  python -X utf8 scripts/make_placeholders.py <reel> --stills      a plain colored picture with its name, for every still
                                                                   reel.json uses
  python -X utf8 scripts/make_placeholders.py <reel> --voice       one WAV per line, a soft hum as long as the line would
                                                                   take to say (about 0.33 s a word at speed 1.0)

Stand-ins go to <reel>/stand-in/stills/ and <reel>/stand-in/voice/, never into your own stills/ and voice/ folders.
build_page.py and assemble.py use a stand-in only where your real file is missing, so you can replace them one by one.
Never overwrites: a stand-in that exists is kept.
"""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import IMG_H, IMG_W, Reel, cli  # noqa: E402

COLORS = [(176, 112, 74), (92, 110, 140), (128, 142, 98), (160, 128, 82), (120, 96, 128), (98, 132, 132), (150, 104, 104)]


def used_stills(reel):
    ids = []

    def add(x):
        if x and x not in ids:
            ids.append(x)
    for w in ("skit", "payoff"):
        for s in reel.get(w, {}).get("shots", []):
            add(s["still"])
    for sc in reel.get("cards", {}).get("scenes", []):
        add((sc.get("polaroid") or {}).get("still"))
        add((sc.get("visual") or {}).get("still"))
        for st in sc.get("steps", []):
            add(st.get("still"))
    add((reel.get("end", {}).get("band") or {}).get("still"))
    add((reel.get("end", {}).get("polaroid") or {}).get("still"))
    return ids


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:            # Pillow older than 10.1
        return ImageFont.load_default()


def stills(R):
    reel = R.data()
    out = R.root / "stand-in" / "stills"
    out.mkdir(parents=True, exist_ok=True)
    made = 0
    for k, sid in enumerate(used_stills(reel)):
        if any(out.glob(f"{sid}.*")):
            continue
        c = COLORS[k % len(COLORS)]
        im = Image.new("RGB", (IMG_W, IMG_H), c)
        d = ImageDraw.Draw(im)
        for y in range(0, IMG_H, 8):                 # a soft gradient, so a camera move is visible
            shade = int(30 * y / IMG_H)
            d.line([(0, y), (IMG_W, y)], fill=(max(c[0] - shade, 0), max(c[1] - shade, 0), max(c[2] - shade, 0)), width=8)
        d.ellipse([IMG_W * 0.33, IMG_H * 0.22, IMG_W * 0.67, IMG_H * 0.41], outline=(255, 255, 255), width=10)   # where a face would sit
        d.text((IMG_W / 2, IMG_H * 0.55), sid, fill=(255, 255, 255), font=font(120), anchor="mm")
        d.text((IMG_W / 2, IMG_H * 0.62), "stand-in picture", fill=(235, 235, 235), font=font(54), anchor="mm")
        im.save(out / f"{sid}.png")
        made += 1
        print(f"stand-in/stills/{sid}.png")
    print(f"{made} stand-in picture(s) written" if made else "every still already has a stand-in")


def voice(R):
    reel = R.data()
    out = R.root / "stand-in" / "voice"
    out.mkdir(parents=True, exist_ok=True)
    sr = 48000
    made = 0
    for l in reel["lines"]:
        p = out / f"{l['n']}.wav"
        if p.exists():
            continue
        speed = reel.get("voices", {}).get(l.get("voice", ""), {}).get("speed", 1.0)
        d = min(30.0, max(0.6, 0.33 * len(l.get("say", l["text"]).split()) / speed))     # a line never needs more
        t = np.arange(int(d * sr)) / sr
        f0 = 140 if l.get("voice") != "narrator" else 110
        x = (np.sin(2 * np.pi * f0 * t) + 0.3 * np.sin(4 * np.pi * f0 * t)) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 2.6 * t)))
        x *= np.clip(t / 0.05, 0, 1) * np.clip((d - t) / 0.05, 0, 1) * 0.2
        sf.write(str(p), x, sr, subtype="PCM_16")
        made += 1
        print(f"stand-in/voice/{l['n']}.wav ({d:.2f} s)")
    print(f"{made} stand-in voice file(s) written" if made else "every line already has a stand-in")


if __name__ == "__main__":
    args, opt = cli(__doc__, flags=("--stills", "--voice"))
    if not opt:
        print(__doc__)
        sys.exit(2)
    R = Reel(args[0])
    if opt.get("--stills"):
        stills(R)
    if opt.get("--voice"):
        voice(R)
