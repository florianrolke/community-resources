"""Render the page to MP4 with HyperFrames, then make a copy leveled to about -14 LUFS (the MP4 title set to its file
name) and a 20-frame contact sheet. Everything goes to <reel>/render/ and never replaces an earlier render: a second
render with the same name becomes <name>-v2.mp4.

  python -X utf8 scripts/render.py <reel> [--name "My Reel - v1"] [--workers 2]
  python -X utf8 scripts/render.py <reel> --preview [--no-open]     the HyperFrames preview in your browser (Ctrl+C stops it)
  (--name=... and --workers=1 work too; the default name is the reel folder's name)

Before every render and every preview, the page is built again from the kit's template/page/ and your reel
(build_page.py), so a page folder that came with a reel is never used as it was. Edits to the page belong in
template/page/.

HyperFrames writes to a short name first (render/raw.mp4, raw-v2.mp4 ...), because on Windows a long name inside a deep
folder passes the 260-character path limit in its temporary folder. The leveled copy then gets the name you asked for.
Keep reel folders shallow on Windows all the same.

Safety, for reel folders that came from someone else (common.check_page and common.hyperframes_call): HyperFrames is
started without a shell, from the PATH only, with checked arguments, and on Windows without looking in the current
folder; --name may hold letters, digits, spaces and . _ - ( ) only. It refuses to run when the page folder holds
anything build_page.py does not write, when the reel folder holds npm files or a link, or when any folder above the page
holds node_modules/hyperframes or node_modules/.bin/hyperframes*.

Needs Node.js (npx) and ffmpeg. The first HyperFrames run downloads the tool and a headless browser.
Rendering a 35 s reel takes 2 to 3 minutes with 2 workers (browser processes; 2 is gentle on a laptop).
The raw file is about 140 MB; the leveled copy is the same size.
"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_page  # noqa: E402
from common import Reel, cli, hyperframes_call, load_json, next_free, tool  # noqa: E402

NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._()-]{0,99}$")


def lufs(ff, f):
    e = subprocess.run([ff, "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


def main():
    args, opt = cli(__doc__, valued=("--name", "--workers"), flags=("--preview", "--no-open"))
    R = Reel(args[0])
    if opt.get("--preview"):
        build_page.main(args[0])                 # the page is rebuilt from the kit's template every time: never trusted
        cmd, env = hyperframes_call(R, ["preview", "--foreground"] + (["--no-open"] if opt.get("--no-open") else []))
        print("preview:", " ".join(cmd), "(Ctrl+C stops it)", flush=True)
        try:
            raise SystemExit(subprocess.run(cmd, cwd=str(R.page), env=env, shell=False).returncode)
        except KeyboardInterrupt:
            raise SystemExit(0)
    name = str(opt.get("--name", R.root.name))
    if not NAME_RE.match(name) or name.endswith((".", " ")):
        raise SystemExit(f"bad render name {name!r}: use letters, digits, spaces and . _ - ( ) only"
                         + ("" if "--name" in opt else " (the reel folder's name is the default; pass --name)"))
    try:
        workers = int(opt.get("--workers", "2"))
        assert 1 <= workers <= 16
    except (ValueError, AssertionError):
        raise SystemExit("--workers must be a whole number from 1 to 16")
    build_page.main(args[0])                     # the page is rebuilt from the kit's template every time: never trusted
    ff, fp = tool("ffmpeg"), tool("ffprobe")
    R.render.mkdir(exist_ok=True)
    raw = next_free(R.render / "raw.mp4")
    out_rel = f"../render/{raw.name}"            # relative to the page folder, which is given only as cwd
    cmd, env = hyperframes_call(R, ["render", "--quality", "delivery", "--workers", str(workers), "--fps", "30",
                                    "--output", out_rel])
    print("rendering:", " ".join(cmd), flush=True)
    p = subprocess.run(cmd, cwd=str(R.page), env=env, shell=False)
    if p.returncode != 0 or not raw.exists():
        raise SystemExit(f"render failed (exit {p.returncode}); look at the page with: render.py {args[0]} --preview")
    final = next_free(R.render / f"{name}.mp4")
    v, _ = sf.read(str(R.assets / "voice.wav"), always_2d=True)
    if np.max(np.abs(v)) < 1e-4:          # a silent stand-in voice: leveling would only push the effects up
        gain = 0.0
        print("the voice is a silent stand-in: the mix is kept as it is (no leveling to -14 LUFS)")
    else:
        gain = round(-14.0 - lufs(ff, raw), 1)
    subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-i", str(raw), "-c:v", "copy", "-af",
                    f"volume={gain}dB,alimiter=limit=0.86:level=disabled", "-c:a", "aac", "-b:a", "256k", "-ac", "2", "-ar", "48000",
                    "-metadata", f"title={final.stem}", str(final)], check=True)
    d = float(subprocess.run([fp, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(final)],
                             capture_output=True, text=True).stdout)
    sheet = next_free(R.render / f"{final.stem}-sheet.jpg")
    subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-i", str(final), "-vf", f"fps=20/{d:.2f},scale=270:-1,tile=5x4",
                    "-frames:v", "1", "-q:v", "3", str(sheet)], check=True)
    EV = load_json(R.events_path)
    print(f"{final}\n  {d:.2f} s (page {EV['D']} s), {lufs(ff, final):.1f} LUFS after a {gain:+.1f} dB gain, contact sheet {sheet.name}, raw render {raw.name}")


if __name__ == "__main__":
    main()
