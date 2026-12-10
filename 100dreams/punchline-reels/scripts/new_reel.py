"""Start a new reel folder from the template: reel.json (the one file you edit), SCRIPT.md (the script and its sources),
prompts/ (one fill-in prompt per still, plus the three fixed style paragraphs) and empty stills/ and voice/ folders.

  python -X utf8 scripts/new_reel.py reels/my-reel

Refuses to touch a folder that already has a reel.json.
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import TEMPLATE, cli, no_links  # noqa: E402


def main(folder):
    d = Path(folder)
    no_links(TEMPLATE, "the kit's template folder")
    if (d / "reel.json").exists():
        raise SystemExit(f"{d} already has a reel.json")
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy2(TEMPLATE / "reel.json", d / "reel.json")
    shutil.copy2(TEMPLATE / "SCRIPT-TEMPLATE.md", d / "SCRIPT.md")
    for sub in ("stills", "prompts", "voice"):
        (d / sub).mkdir(exist_ok=True)
    for p in sorted((TEMPLATE / "prompts").glob("*.txt")):
        if not (d / "prompts" / p.name).exists():
            shutil.copy2(p, d / "prompts" / p.name)
    print(f"new reel in {d}: write SCRIPT.md first, then edit reel.json and the prompts (see SKILL.md)")
    print(f"to see it move right away ($0): make_placeholders.py {d} --stills --voice, then assemble.py, events.py,")
    print("sound.py, build_page.py and render.py (README.md, 'Make your own')")


if __name__ == "__main__":
    args, _ = cli(__doc__)
    main(args[0])
