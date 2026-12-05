"""Render the page to MP4, level the sound to -14 LUFS, and make a 20-frame contact sheet. Never overwrites.

  python -X utf8 scripts/render.py <project> --tag v1
  python -X utf8 scripts/render.py <project> --tag v1.1 --title "My Ad - v1.1" --workers 2 --wait-load

Writes <project>/render/<name>-<tag>.mp4 (the raw render), <name>-<tag>-level.mp4 (audio gained to -14 LUFS with a
limiter, video stream copied, a title tag set) and <name>-<tag>-sheet.jpg (20 frames, 5 x 4). A step whose output
already exists is skipped, so a rerun finishes what is missing and never replaces a file.

Render settings: npx --no-install hyperframes@0.8.155 render --quality delivery --fps 30 --workers 2, at below-normal
priority so the computer stays usable. --wait-load waits until the CPU is under 60 % and 12 GB of RAM are free
(needs psutil; on Windows PowerShell is used when psutil is missing).
"""
import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402


def load():
    try:
        import psutil
        return psutil.cpu_percent(interval=1.0), psutil.virtual_memory().available / 2 ** 30
    except ImportError:
        if os.name != "nt":
            return 0.0, 99.0
        ps = ("$c=(Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average;"
              "$m=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB; Write-Output \"$c $m\"")
        o = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.split()
        return float(o[0]), float(o[1])


def lufs(f):
    e = subprocess.run([C.ffmpeg(), "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--tag", default="v1", type=C.safe_name)
    ap.add_argument("--name", type=C.safe_name, help="file name stem (default: the project folder name)")
    ap.add_argument("--title", help="title tag of the leveled MP4")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--quality", default="delivery", type=C.safe_name)
    ap.add_argument("--target", type=float, default=-14.0, help="loudness of the leveled file (LUFS)")
    ap.add_argument("--wait-load", action="store_true")
    a = ap.parse_args()
    P = C.Project(a.project)
    name = a.name or P.root.name
    P.render.mkdir(exist_ok=True)
    raw = P.render / f"{name}-{a.tag}.mp4"
    lev = P.render / f"{name}-{a.tag}-level.mp4"
    sheet = P.render / f"{name}-{a.tag}-sheet.jpg"

    if not raw.exists():
        while a.wait_load:
            cpu, ram = load()
            if cpu < 60 and ram >= 12:
                break
            print(f"waiting: cpu {cpu:.0f} %, free {ram:.1f} GB", flush=True)
            time.sleep(20)
        rel = os.path.relpath(raw, P.page)
        cmd = (f"{C.hyperframes_cmd()} render --quality {a.quality} --workers {a.workers} --fps {a.fps} "
               f"--output \"{rel}\"")
        print("rendering:", cmd, flush=True)
        with open(P.render / f"{name}-{a.tag}-render.log", "a", encoding="utf-8") as log:
            C.run_shell(cmd, P.page, log)
        if not raw.exists():
            raise SystemExit(f"no output; see {P.render / (name + '-' + a.tag + '-render.log')}")

    if not lev.exists():
        gain = round(a.target - lufs(raw), 1)
        title = a.title or f"{name} {a.tag}"
        subprocess.run([C.ffmpeg(), "-hide_banner", "-loglevel", "error", "-i", str(raw), "-c:v", "copy",
                        "-af", f"volume={gain}dB,alimiter=limit=0.86:level=disabled", "-c:a", "aac", "-b:a", "256k",
                        "-ac", "2", "-ar", "48000", "-metadata", f"title={title}", str(lev)], check=True)
        print(f"leveled: gain {gain:+.1f} dB")

    if not sheet.exists():
        d = float(subprocess.run([C.ffprobe(), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  str(lev)], capture_output=True, text=True).stdout)
        subprocess.run([C.ffmpeg(), "-hide_banner", "-loglevel", "error", "-i", str(lev), "-vf",
                        f"fps=20/{d:.2f},scale=270:-1,tile=5x4", "-frames:v", "1", "-q:v", "3", str(sheet)], check=True)
    print(f"{lev.name}: {lufs(lev):.1f} LUFS; contact sheet {sheet.name}")


if __name__ == "__main__":
    main()
