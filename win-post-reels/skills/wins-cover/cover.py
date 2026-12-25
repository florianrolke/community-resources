"""cover.py: draws a square cover (1536 x 1536) with the people behind the wins in circles. Free, on your own computer.

  python cover.py example/members.json my-cover.png

Needs Python 3.9 or newer and Pillow (python -m pip install pillow). Nothing is sent anywhere.
members.json holds the words on the cover and one entry per person. See example/members.json.

  { "name": "Nora", "picture": "pictures/nora.jpg" }                                    the middle of the picture
  { "name": "Nora", "picture": "pictures/nora.jpg", "x": 0.48, "y": 0.20, "side": 0.56 }
      x, y = where the middle of the face is, as a part of the width and of the height (0 to 1)
      side = how much of the picture is shown, as a part of its width. Smaller = closer

The pictures are only cropped to a circle, never changed. An existing cover is never overwritten."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SIZE, S = 1536, 2                                                    # drawn at double size, then made smaller: clean edges
ORANGE, BLUE, NAVY, INK = (255, 140, 20), (20, 125, 255), (10, 18, 45), (12, 12, 14)
FONTS = {                                                            # the first file that exists is used. "font" and "font_italic" in members.json win
    "black": ["seguibl.ttf", "ariblk.ttf", "Arial Black.ttf", "HelveticaNeue.ttc", "Arial Bold.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
    "bold": ["seguisb.ttf", "arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
    "italic": ["georgiai.ttf", "Georgia Italic.ttf", "timesi.ttf", "Times New Roman Italic.ttf", "DejaVuSerif-Italic.ttf", "LiberationSerif-Italic.ttf"],
}
PLACES = ["C:/Windows/Fonts", "/System/Library/Fonts/Supplemental", "/System/Library/Fonts", "/Library/Fonts", "/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype/liberation", "/usr/share/fonts/dejavu", "/usr/share/fonts/TTF"]


def font(kind, size, own=None):
    tries = ([own] if own else []) + [f"{place}/{name}" for name in FONTS[kind] for place in PLACES]
    for path in tries:
        if Path(path).is_file(): return ImageFont.truetype(path, round(size * S))
    if own: sys.exit(f"This font file does not exist: {own}")
    return ImageFont.load_default(round(size * S))


def fit(pen, text, kind, size, width, own=None):
    """The largest font up to `size` in which the text is at most `width` wide"""
    while size > 12 and pen.textlength(text, font=font(kind, size, own)) > width * S: size -= 2
    return font(kind, size, own)


def mix(a, b, k): k = min(1, max(0, k)); return tuple(round(p + (q - p) * k) for p, q in zip(a, b))


def spot(image, x, y, radius, color, strength):
    """a soft light"""
    small = Image.new("L", (192, 192), 0); r = radius / 8
    ImageDraw.Draw(small).ellipse([x / 8 - r, y / 8 - r, x / 8 + r, y / 8 + r], fill=round(255 * strength))
    image.paste(Image.new("RGB", image.size, color), (0, 0), small.filter(ImageFilter.GaussianBlur(radius / 18)).resize(image.size, Image.BICUBIC))


def disc(d): m = Image.new("L", (d, d), 0); ImageDraw.Draw(m).ellipse([0, 0, d - 1, d - 1], fill=255); return m


def shadow(image, box, radius, blur, color, strength, down=10):
    layer = Image.new("L", image.size, 0)
    ImageDraw.Draw(layer).rounded_rectangle([box[0] * S, (box[1] + down) * S, box[2] * S, (box[3] + down) * S], radius=radius * S, fill=round(255 * strength))
    small = layer.resize((SIZE // 2, SIZE // 2)).filter(ImageFilter.GaussianBlur(blur / 2)); image.paste(Image.new("RGB", image.size, color), (0, 0), small.resize(image.size))


def curly(x, key=""):
    """a real apostrophe in every text, file names stay as they are"""
    if isinstance(x, dict): return {k: curly(v, k) for k, v in x.items()}
    if isinstance(x, list): return [curly(v, key) for v in x]
    return x.replace("'", "\u2019") if isinstance(x, str) and key not in ("picture", "font", "font_italic") else x


def rows_for(n):
    """how many people stand in each row: 21 = 7, 7, 7 and 13 = 4, 5, 4"""
    count = 1 if n <= 5 else 2 if n <= 12 else 3 if n <= 21 else 4
    base, rest = divmod(n, count); rows = [base] * count
    for i in sorted(range(count), key=lambda i: abs(i - (count - 1) / 2))[:rest]: rows[i] += 1
    return rows


def main(plan, target):
    data = curly(json.loads(plan.read_text(encoding="utf-8"))); people = data["members"]; own, own_i = data.get("font"), data.get("font_italic")
    if target.exists(): sys.exit(f"{target} exists already. Choose a new name")
    if not 1 <= len(people) <= 28: sys.exit("The cover has room for 1 to 28 people")
    for p in people:
        p["file"] = plan.parent / p["picture"]
        if not p["file"].is_file(): sys.exit(f"Picture not found: {p['file']}")

    # the ground: off-white, orange light on the left, blue light on the right, a very faint grid of dots
    im = Image.new("RGB", (SIZE * S, SIZE * S), (246, 245, 252)); pen = ImageDraw.Draw(im)
    spot(im, -40, 900, 330, (255, 160, 60), .85); spot(im, 1600, 860, 430, (70, 165, 255), .9); spot(im, 1500, 1400, 300, (120, 190, 255), .5)
    for y in range(24, SIZE, 24):
        for x in range(24, SIZE, 24): pen.ellipse([x * S - 2, y * S - 2, x * S + 2, y * S + 2], fill=mix(im.getpixel((x * S, y * S)), (120, 130, 170), .16))

    # the title: one word in italic, one in bold, two tiles beside it
    first, second = data["title"]; f1, f2 = font("italic", 104, own_i), fit(pen, second, "black", 124, 640, own); wide = max(pen.textlength(first, font=f1), pen.textlength(second, font=f2)) / S
    left = (SIZE - wide - 372) / 2
    for i in (0, 1):
        x = left + i * 180; shadow(im, (x, 74, x + 164, 238), 36, 24, (60, 80, 160), .45); pen.rounded_rectangle([x * S, 74 * S, (x + 164) * S, 238 * S], radius=36 * S, fill=INK)
    P = lambda *q: [v * S for v in q]; x = left
    pen.arc(P(x + 24, 108, x + 74, 154), 90, 270, fill="white", width=7 * S); pen.arc(P(x + 90, 108, x + 140, 154), 270, 90, fill="white", width=7 * S); pen.line(P(x + 49, 111, x + 115, 111), fill="white", width=7 * S)   # a cup
    pen.rounded_rectangle(P(x + 46, 98, x + 118, 176), radius=30 * S, fill=INK, outline="white", width=7 * S); pen.rectangle(P(x + 46, 98, x + 118, 126), fill=INK); pen.line(P(x + 49.5, 98, x + 49.5, 130), fill="white", width=7 * S); pen.line(P(x + 114.5, 98, x + 114.5, 130), fill="white", width=7 * S); pen.line(P(x + 46, 101, x + 118, 101), fill="white", width=7 * S)
    pen.rectangle(P(x + 78, 174, x + 86, 200), fill="white"); pen.rounded_rectangle(P(x + 54, 198, x + 110, 212), radius=5 * S, fill="white")
    x += 180; pen.rounded_rectangle(P(x + 47, 98, x + 117, 214), radius=16 * S, outline="white", width=7 * S); pen.polygon(P(x + 71, 134, x + 71, 178, x + 102, 156), fill="white")                       # a phone that plays
    tx = left + 372; pen.text((tx * S, 120 * S), first, font=f1, fill=INK, anchor="ls"); pen.text((tx * S, 236 * S), second, font=f2, fill=INK, anchor="ls")
    for color, x, y, d in ((ORANGE, left - 62, 104, 1), (ORANGE, left - 86, 150, 2), (BLUE, tx + wide + 62, 104, -1), (BLUE, tx + wide + 86, 150, -2)):
        dx, dy = (16 * (1 if d > 0 else -1), 24) if abs(d) == 1 else (26 * (1 if d > 0 else -1), 12); pen.line(P(x - dx, y - dy, x + dx, y + dy), fill=color, width=15 * S)
        for sx, sy in ((x - dx, y - dy), (x + dx, y + dy)): pen.ellipse(P(sx - 7.5, sy - 7.5, sx + 7.5, sy + 7.5), fill=color)

    # the people: as large as the space allows
    rows, top, bottom = rows_for(len(people)), 286, 926
    d = min(300, (SIZE - 170) / max(rows) - 38, (bottom - top) / len(rows) - 48); gx = min(70, (SIZE - 170 - max(rows) * d) / max(1, max(rows) - 1)); gy = min(60, (bottom - top - len(rows) * d) / len(rows))
    y0 = top + (bottom - top - len(rows) * d - (len(rows) - 1) * gy) / 2 - 6; places, i = [], 0
    for r, n in enumerate(rows):
        x0 = (SIZE - n * d - (n - 1) * gx) / 2
        for c in range(n): places.append((people[i], x0 + c * (d + gx), y0 + r * (d + gy))); i += 1
    light = Image.new("L", (SIZE, SIZE), 0); lp = ImageDraw.Draw(light)
    for _, x, y in places: lp.ellipse([x - 10, y - 4, x + d + 10, y + d + 16], fill=140)
    band = Image.new("RGB", (SIZE, 1)); [band.putpixel((x, 0), mix(ORANGE, BLUE, (x - 280) / 976)) for x in range(SIZE)]
    im.paste(band.resize(im.size), (0, 0), light.filter(ImageFilter.GaussianBlur(16)).resize(im.size))
    D, R = round(d * S), round((d + 26) * S); ring = Image.new("RGB", (256, 256))
    for a in range(256):
        for b in range(256):
            k = min(1, max(0, (a + 256 - b) / 512 * 1.7 - .35)); ring.putpixel((a, b), mix(ORANGE, (255, 196, 150), k * 2) if k < .5 else mix((150, 200, 255), BLUE, k * 2 - 1))
    ring = ring.resize((R, R), Image.BICUBIC); label = font("bold", max(16, min(30, d * .155)), own)
    for p, x, y in places:
        photo = Image.open(p["file"]).convert("RGB"); side = min(p.get("side", 1) * photo.width, photo.width, photo.height)
        l = min(max(p.get("x", .5) * photo.width - side / 2, 0), photo.width - side); t = min(max(p.get("y", .5) * photo.height - side / 2, 0), photo.height - side)
        face = photo.crop((round(l), round(t), round(l + side), round(t + side))).resize((D, D), Image.LANCZOS); X, Y = round(x * S), round(y * S)
        im.paste(ring, (X - 13 * S, Y - 13 * S), disc(R)); pen.ellipse([X - 7 * S, Y - 7 * S, X + D + 7 * S, Y + D + 7 * S], fill="white"); im.paste(face, (X, Y), disc(D))
    for p, x, y in places:
        if data.get("play", True):
            q = max(13, d * .125); cx, cy = x + d * .915, y + d * .11
            pen.ellipse(P(cx - q - 4, cy - q - 4, cx + q + 4, cy + q + 4), fill="white"); pen.ellipse(P(cx - q, cy - q, cx + q, cy + q), fill=ORANGE); pen.polygon(P(cx - q * .3, cy - q * .5, cx - q * .3, cy + q * .5, cx + q * .55, cy), fill="white")
        h = label.size / S * 1.5; w = pen.textlength(p["name"], font=label) / S + h * .8; cx, yy = x + d / 2, y + d - h * .42
        pen.rounded_rectangle(P(cx - w / 2, yy, cx + w / 2, yy + h), radius=h / 2 * S, fill=NAVY); pen.text((cx * S, (yy + h * .48) * S), p["name"], font=label, fill="white", anchor="mm")

    # the bar, the card with the headline and the row at the bottom
    shadow(im, (62, 1034, 1474, 1336), 52, 44, (40, 90, 200), .42, 16); pen.rounded_rectangle(P(62, 1034, 1474, 1336), radius=52 * S, fill="white")
    shadow(im, (240, 952, 1296, 1044), 46, 20, (10, 20, 50), .35, 6); pen.rounded_rectangle(P(240, 952, 1296, 1044), radius=46 * S, fill=NAVY)
    a, b = data["bar"]; f = fit(pen, a + " " + b, "black", 54, 960, own); w = pen.textlength(a + " ", font=f); x = (SIZE * S - w - pen.textlength(b, font=f)) / 2
    pen.text((x, 998 * S), a, font=f, fill="white", anchor="lm"); pen.text((x + w, 998 * S), b, font=f, fill=(255, 160, 30), anchor="lm")
    f = fit(pen, data["headline"], "black", 136, 1290, own); pen.text((768 * S, 1204 * S), data["headline"], font=f, fill=INK, anchor="ms")
    last = data["headline"].split()[-1]; end = 768 + pen.textlength(data["headline"], font=f) / S / 2; start = end - pen.textlength(last, font=f) / S
    pen.line([(v * S, (1226 - 12 * (1 - ((v - start) / (end - start) * 2 - 1) ** 2)) * S) for v in range(round(start), round(end) + 1, 4)], fill=ORANGE, width=9 * S, joint="curve")
    f = fit(pen, data["line"], "bold", 56, 1240, own); pen.text((768 * S, 1284 * S), data["line"], font=f, fill=INK, anchor="mm")
    steps = data.get("steps", [])
    for i, s in enumerate(steps):
        w = 1412 / len(steps); f = fit(pen, s, "black", 44, w - 60, own); pen.text(((62 + w * (i + .5)) * S, 1430 * S), s, font=f, fill=NAVY, anchor="mm")
        if i: pen.line(P(62 + w * i, 1390, 62 + w * i, 1470), fill=NAVY, width=3 * S)
    im.resize((SIZE, SIZE), Image.LANCZOS).save(target); print(f"Saved: {target}  ({len(people)} people in rows of {', '.join(map(str, rows))})")


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
