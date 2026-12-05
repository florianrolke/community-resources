"""Start a new ad project from the template.

  python -X utf8 scripts/new_ad.py ads/my-first-ad

Creates (and refuses to touch an existing folder):
  ads/my-first-ad/ad.json, sound.json, prompts.json     the script, shots, events, sound plan and image prompts to edit
  ads/my-first-ad/SCRIPT.md, HOOKS-CHECKLIST.md          the story shape to fill in, the hook and "Did you know?" checklist
  ads/my-first-ad/page/                                  the HyperFrames page (index.html, scene.js, ...) with the
                                                         placeholder pictures, so it previews before anything is made
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

PROJECT_FILES = {"ad.json": "ad.json", "sound.json": "sound.json", "prompts.json": "prompts.json",
                 "SCRIPT-TEMPLATE.md": "SCRIPT.md", "HOOKS-CHECKLIST.md": "HOOKS-CHECKLIST.md",
                 "timing.json": "timing.json", "events.json": "events.json"}
PAGE_SKIP = set(PROJECT_FILES) | {".hyperframes", "snaps", "render", "takes", "gen", "__pycache__"}


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    dst = Path(sys.argv[1]).resolve()
    if dst.exists():
        raise SystemExit(f"{dst} exists already: pick a new folder name (nothing was changed)")
    src = C.TEMPLATE
    page = dst / "page"
    page.mkdir(parents=True)
    for f in src.iterdir():
        if f.name in PAGE_SKIP:
            continue
        if f.is_dir():
            shutil.copytree(f, page / f.name)
        else:
            shutil.copy2(f, page / f.name)
    for name, new in PROJECT_FILES.items():
        if (src / name).exists():
            shutil.copy2(src / name, dst / new)
    print(f"new project: {dst}")
    print("next: write SCRIPT.md (check it against HOOKS-CHECKLIST.md), then edit ad.json lines and voices, then")
    print(f"  python -X utf8 scripts/assemble.py \"{dst}\" --placeholder   (a timed silent draft)")
    print(f"  python -X utf8 scripts/events.py \"{dst}\"")


if __name__ == "__main__":
    main()
