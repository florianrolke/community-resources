"""Render the page to MP4 with HyperFrames, then make a copy leveled to about -14 LUFS (the MP4 title set to its file
name) and a 20-frame contact sheet. Everything goes to <reel>/render/ and never replaces an earlier render: a second
render with the same name becomes <name>-v2.mp4.

  python -X utf8 scripts/render.py <reel> [--name "My Reel - v1"] [--workers 2]
  (--name=... and --workers=1 work too; the default name is the reel folder's name)

HyperFrames writes to a short name first (render/raw.mp4, raw-v2.mp4 ...), because on Windows a long name inside a deep
folder passes the 260-character path limit in its temporary folder. The leveled copy then gets the name you asked for.
Keep reel folders shallow on Windows all the same.

Needs Node.js (npx) and ffmpeg. The first HyperFrames run downloads the tool and a headless browser.
Rendering a 35 s reel takes 2 to 3 minutes with 2 workers (browser processes; 2 is gentle on a laptop).
The raw file is about 140 MB; the leveled copy is the same size.
"""
import re
import shlex
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Reel, cli, hyperframes_cmd, load_json, next_free, tool  # noqa: E402


def lufs(ff, f):
    e = subprocess.run([ff, "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


def main():
    args, opt = cli(__doc__, valued=("--name", "--workers"))
    R = Reel(args[0])
    name = str(opt.get("--name", R.root.name))
    workers = str(opt.get("--workers", "2"))
    if not (R.page / "index.html").exists():
        raise SystemExit("no page yet: run build_page.py first")
    ff, fp = tool("ffmpeg"), tool("ffprobe")
    R.render.mkdir(exist_ok=True)
    raw = next_free(R.render / "raw.mp4")
    cmd = shlex.split(hyperframes_cmd(), posix=(sys.platform != "win32")) + ["render", "--quality", "delivery", "--workers", workers,
                                                                         "--fps", "30", "--output", str(raw)]
    print("rendering:", " ".join(cmd), flush=True)
    p = subprocess.run(cmd, cwd=R.page, shell=(sys.platform == "win32"))
    if p.returncode != 0 or not raw.exists():
        raise SystemExit(f"render failed (exit {p.returncode}); try: cd {R.page} && {hyperframes_cmd()} check")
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
