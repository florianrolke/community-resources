"""Copy the chosen generated pictures into the page as high-quality JPEGs (the names the shots in ad.json use).

  python -X utf8 scripts/prep_assets.py <project>                  for every shot: the newest gen/<id>*.png
  python -X utf8 scripts/prep_assets.py <project> --pick s05=s05-3 s12=s12-2   a specific retake
  python -X utf8 scripts/prep_assets.py <project> --dry-run

Never overwrites: a shot whose page/assets file already exists is kept and reported. To swap in a retake, give the
shot a new "src" in ad.json (for example "s05-r2.jpg"), run this again, then events.py.
Look at every picture at full size before it goes in: hands, faces, text, and the same person in every shot.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--gen", default="gen")
    ap.add_argument("--pick", nargs="*", default=[])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    P = C.Project(a.project)
    gen = P.root / a.gen
    picks = dict(x.split("=") for x in a.pick)
    P.assets.mkdir(parents=True, exist_ok=True)
    for sh in P.ad()["shots"]:
        sid, src = sh["id"], sh.get("src", sh["id"] + ".jpg")
        dst = P.assets / src
        if sid in picks:
            found = [gen / f"{picks[sid]}.png"]
        else:
            found = sorted(gen.glob(f"{sid}.png")) + sorted(gen.glob(f"{sid}-[0-9]*.png"),
                                                            key=lambda p: int(p.stem.rsplit("-", 1)[1]))
        found = [f for f in found if f.exists()]
        if not found:
            print(f"{sid:10s} no picture in {a.gen}/ (keeps {src})" if dst.exists() else f"{sid:10s} MISSING: no picture, no asset")
            continue
        if dst.exists():
            print(f"{sid:10s} {src} exists, kept (new src name in ad.json to use {found[-1].name})")
            continue
        if a.dry_run:
            print(f"{sid:10s} {found[-1].name} -> assets/{src}")
            continue
        Image.open(found[-1]).convert("RGB").save(dst, quality=92, subsampling=1)
        print(f"{sid:10s} {found[-1].name} -> assets/{src}")


if __name__ == "__main__":
    main()
