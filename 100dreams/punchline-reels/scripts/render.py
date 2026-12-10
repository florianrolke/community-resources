"""Render the page to MP4 with HyperFrames, then make a copy leveled to about -14 LUFS (the MP4 title set to its file
name) and a 20-frame contact sheet. Everything goes to <reel>/render/ and never replaces an earlier render: a second
render with the same name becomes <name>-v2.mp4.

  python -X utf8 scripts/render.py <reel> [--name "My Reel - v1"] [--workers 2]
  (--name=... and --workers=1 work too; the default name is the reel folder's name)

HyperFrames writes to a short name first (render/raw.mp4, raw-v2.mp4 ...), because on Windows a long name inside a deep
folder passes the 260-character path limit in its temporary folder. The leveled copy then gets the name you asked for.
Keep reel folders shallow on Windows all the same.

Safety, for reel folders that came from someone else: HyperFrames is started without a shell, from the PATH only
(never from the reel or page folder), with fixed arguments; --name may hold letters, digits, spaces and . _ - ( ) only;
and it refuses to render when the reel or page folder holds a package.json, node_modules, .npmrc or a program file
(.cmd, .bat, .exe, .ps1, .sh ...) that build_page.py did not write.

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
from common import KIT_ROOT, Reel, cli, hyperframes_cmd, load_json, next_free, tool, which  # noqa: E402

NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._()-]{0,99}$")
TOKEN_RE = re.compile(r"^[A-Za-z0-9@._/:=+-]+$")
NODE_FILES = {"package.json", "package-lock.json", "npm-shrinkwrap.json", "node_modules", ".npmrc", ".yarnrc",
              ".yarnrc.yml", "pnpm-workspace.yaml"}
PROGRAMS = {".cmd", ".bat", ".exe", ".com", ".ps1", ".psm1", ".sh", ".vbs", ".js.lnk", ".lnk", ".msi", ".scr"}


def lufs(ff, f):
    e = subprocess.run([ff, "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


def refuse_planted(R):
    """Stop when the reel brings files that npx or Windows could run instead of the real HyperFrames."""
    found = [p for p in R.page.rglob("*") if p.name.lower() in NODE_FILES or p.suffix.lower() in PROGRAMS]
    d = R.root
    while True:                                  # the reel folder and its parents inside the kit
        found += [d / n for n in NODE_FILES if (d / n).exists()]
        if d == KIT_ROOT or KIT_ROOT not in d.parents:
            break
        d = d.parent
    if found:
        lines = "\n  ".join(str(p) for p in found)
        raise SystemExit("refusing to render: these files could run in place of HyperFrames, and build_page.py did not "
                         f"write them:\n  {lines}\nRemove them only if you know where they came from, then build the "
                         "page again.")


def hyperframes(R, out_rel, workers):
    """The HyperFrames command as a list: the program from the PATH, fixed arguments, no shell."""
    tokens = shlex.split(hyperframes_cmd(), posix=(sys.platform != "win32"))
    tokens = [t.strip('"').strip("'") for t in tokens]
    exe = which(tokens[0])
    if not exe:
        raise SystemExit(f"{tokens[0]} not found on the PATH (install Node.js, or set HYPERFRAMES_CMD in the kit's .env)")
    for t in tokens[1:] + [out_rel, workers]:
        if not TOKEN_RE.match(t):
            raise SystemExit(f"refusing a command argument with unusual characters: {t!r}")
    return [exe] + tokens[1:] + ["render", "--quality", "delivery", "--workers", workers, "--fps", "30", "--output", out_rel]


def main():
    args, opt = cli(__doc__, valued=("--name", "--workers"))
    R = Reel(args[0])
    name = str(opt.get("--name", R.root.name))
    if not NAME_RE.match(name) or name.endswith((".", " ")):
        raise SystemExit(f"bad render name {name!r}: use letters, digits, spaces and . _ - ( ) only"
                         + ("" if "--name" in opt else " (the reel folder's name is the default; pass --name)"))
    try:
        workers = int(opt.get("--workers", "2"))
        assert 1 <= workers <= 16
    except (ValueError, AssertionError):
        raise SystemExit("--workers must be a whole number from 1 to 16")
    if not (R.page / "index.html").exists():
        raise SystemExit("no page yet: run build_page.py first")
    refuse_planted(R)
    ff, fp = tool("ffmpeg"), tool("ffprobe")
    R.render.mkdir(exist_ok=True)
    raw = next_free(R.render / "raw.mp4")
    out_rel = f"../render/{raw.name}"            # relative to the page folder, which is given only as cwd
    cmd = hyperframes(R, out_rel, str(workers))
    print("rendering:", " ".join(cmd), flush=True)
    p = subprocess.run(cmd, cwd=str(R.page), shell=False)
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
