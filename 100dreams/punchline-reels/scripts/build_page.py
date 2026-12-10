"""Put the page together in <reel>/page/: the template page, the stills cropped to 1152 x 2048, the film grain, the
voice and effects tracks, and events.js. Run it after events.py and sound.py, and again after any change.

  python -X utf8 scripts/build_page.py <reel>

The page folder is generated, and never trusted: every build writes index.html, scene.js, studio.js, events.js,
hyperframes.json, meta.json, the grain and the audio again from the kit's template/page/ and your reel, and render.py
runs this build itself before every render and preview. Edits to the page belong in template/page/. Your own files
(stills/, voice/, takes/, render/) are never touched. A still is taken from the file named in reel.json stills "use", else the newest of stills/<id>.png,
<id>-v2.png ... (png, jpg, jpeg or webp), else stand-in/stills/<id>.png (make_placeholders.py).

Safety: the title is HTML-escaped, every picture name and color in events.json is checked again (events.json may have
come with a shared reel), and nothing is written outside page/.
"""
import html
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import EASE_RE, IMG_H, IMG_W, TEMPLATE, Reel, check_length, check_page, cli, css_color, load_json, no_links, safe_id  # noqa: E402


def cover(src, dst):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    s = max(IMG_W / w, IMG_H / h)
    im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    w, h = im.size
    x, y = (w - IMG_W) // 2, (h - IMG_H) // 2
    im.crop((x, y, x + IMG_W, y + IMG_H)).save(dst, quality=92, subsampling=0)


def grain(dst, seed):
    r = np.random.default_rng(seed)
    g = r.normal(128, 38, (420, 420)).clip(0, 255).astype(np.uint8)
    Image.fromarray(g, "L").convert("RGB").save(dst)


def main(folder):
    R = Reel(folder)
    reel = R.data()
    no_links(TEMPLATE, "the kit's template folder")
    EV = load_json(R.events_path)
    EV["D"] = check_length(EV.get("D"), "events.json")
    eases = []

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "ease":
                    eases.append(v)
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(EV)
    bad = [e for e in eases if not (isinstance(e, str) and EASE_RE.match(e))]
    if bad:
        raise SystemExit(f"bad ease name in events.json: {bad[0]!r} (run events.py again)")
    for k, v in (EV.get("colors") or {}).items():
        safe_id(k, "color name")
        css_color(v, f"color {k}", allow_var=False)
    R.assets.mkdir(parents=True, exist_ok=True)
    for f in ("scene.js", "studio.js"):
        shutil.copy2(TEMPLATE / "page" / f, R.page / f)
    (R.page / "hyperframes.json").write_text(json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
                                                         "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "media": {"autoProxy": True}}, indent=1), encoding="utf-8")
    (R.page / "meta.json").write_text(json.dumps({"id": "punchline-reel", "name": "punchline-reel"}), encoding="utf-8")
    page = (TEMPLATE / "page" / "index.html").read_text(encoding="utf-8")
    page = page.replace("{{DURATION}}", f"{EV['D']:.2f}").replace("{{VOICE}}", "voice.wav").replace("{{SFX}}", "sfx.wav")
    page = page.replace("{{TITLE}}", html.escape(str(reel.get("title", "Punchline Reel")), quote=True))
    (R.page / "index.html").write_text(page, encoding="utf-8")
    (R.page / "events.js").write_text("window.EV=" + json.dumps(EV, ensure_ascii=False) + ";", encoding="utf-8")
    for k in range(6):                           # written every time, like everything else in page/
        grain(R.assets / f"grain-{k}.png", 100 + k)
    uses = {s["id"]: s.get("use") for s in reel.get("stills", [])}
    needed = set()
    for w in EV["worlds"]:
        for s in w.get("shots", []):
            needed.add(s["still"])
        for sc in w.get("scenes", []):
            for part in (sc.get("polaroid"), sc.get("visual")):
                if part and part.get("still"):
                    needed.add(part["still"])
            for st in sc.get("steps", []):
                if st.get("still"):
                    needed.add(st["still"])
        for part in (w.get("band"), w.get("polaroid")):
            if part and part.get("still"):
                needed.add(part["still"])
    missing, stand = [], []
    for name in sorted(needed):
        if not str(name).endswith(".jpg"):
            raise SystemExit(f"bad picture name in events.json: {name!r} (run events.py again)")
        sid = safe_id(name[:-4], "still in events.json")
        src = R.still_file(sid, uses.get(sid))
        if not src or not src.exists():
            src = R.root / "stand-in" / "stills" / f"{sid}.png"
            stand.append(sid)
        if not src.exists():
            missing.append(sid)
            continue
        cover(src, R.assets / name)
    if missing:
        raise SystemExit(f"no picture for: {', '.join(missing)} (generate_stills.py, your own files in stills/, or make_placeholders.py --stills)")
    for src, dst in (("voice-track.wav", "voice.wav"), ("sfx-track.wav", "sfx.wav")):
        if not (R.root / src).exists():
            raise SystemExit(f"no {src} yet: run {'assemble.py' if 'voice' in src else 'sound.py'} first")
        shutil.copy2(R.root / src, R.assets / dst)
    if [s for s in stand if s not in missing]:
        print(f"stand-in pictures used for: {', '.join(s for s in stand if s not in missing)}")
    check_page(R)
    print(f"page/ ready: {EV['D']} s, {len(needed)} pictures. Look at it with: python -X utf8 scripts/render.py {folder} --preview")


if __name__ == "__main__":
    args, _ = cli(__doc__)
    main(args[0])
