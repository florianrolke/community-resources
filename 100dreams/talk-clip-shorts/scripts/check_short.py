"""Check a finished short: streams, size, duration, loudness (integrated, range, true peak), black frames, a contact
sheet with one frame per second, and full-size frames at chosen times. Never overwrites.

Usage (from the kit folder):
  python -X utf8 scripts/check_short.py <short.mp4> <check_dir> [--at 1.0,12.5,end+1.5]

--at takes times in seconds in the short; "end+1.5" means 1.5 s into the end card and needs --render with the
render_<version>.json from the work folder. Default: the title at 1.0 s, a caption in the middle, and the end card
2.0 s before the end of the file (when every line has landed).
Prints PASS or a list of problems: not 1080 x 1920, no audio, loudness outside -14 +/- 0.5 LUFS, true peak above
-1.5 dBTP, black frames. Then open the sheet and every frame and look at them yourself (SKILL.md, step 9).
"""
import argparse
import json
import os
import re
import subprocess
import sys

import common as C


def main():
    ap = argparse.ArgumentParser(description="Check a finished short.")
    ap.add_argument("video")
    ap.add_argument("check_dir")
    ap.add_argument("--at", help="comma-separated times for full-size frames")
    ap.add_argument("--render", help="render_<version>.json from the work folder (for end+ times)")
    a = ap.parse_args()
    mp4 = C.cli_path(a.video, "video", exts={".mp4", ".mov"}, must_exist=True)
    out_dir = C.safe_realpath(C.guard_local(a.check_dir, "check_dir"), "check_dir")
    os.makedirs(out_dir, exist_ok=True)
    stem = mp4.stem
    pr = json.loads(subprocess.run(
        [C.tool("ffprobe"), "-v", "error"] + C.FFMPEG_FILE_IN +
        ["-show_entries", "stream=codec_type,codec_name,profile,width,height,r_frame_rate,pix_fmt,sample_rate,"
         "channels,bit_rate:format=duration", "-of", "json", str(mp4)],
        capture_output=True, text=True).stdout or "{}")
    dur = float(pr.get("format", {}).get("duration", 0) or 0)
    v = next((s for s in pr.get("streams", []) if s.get("codec_type") == "video"), {})
    au = next((s for s in pr.get("streams", []) if s.get("codec_type") == "audio"), None)
    loud = C.ebur128(mp4)
    b = subprocess.run([C.tool("ffmpeg"), "-nostdin", "-hide_banner"] + C.FFMPEG_FILE_IN +
                       ["-i", str(mp4), "-vf", "blackdetect=d=0.04:pic_th=0.97:pix_th=0.06", "-an", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    blacks = re.findall(r"black_start:\s*([\d.]+)\s+black_end:\s*([\d.]+)", b)
    problems = []
    if (v.get("width"), v.get("height")) != (1080, 1920):
        problems.append(f"frame size {v.get('width')}x{v.get('height')}, expected 1080x1920")
    if not au:
        problems.append("no audio stream")
    if abs(loud["I"] + 14) > 0.5:
        problems.append(f"integrated loudness {loud['I']} LUFS, expected -14 +/- 0.5")
    if loud["TP"] > -1.5:
        problems.append(f"true peak {loud['TP']} dBTP, expected at most -1.5")
    if blacks:
        problems.append(f"black frames at {blacks}")
    res = {"file": mp4.name, "duration": round(dur, 3), "width": v.get("width"), "height": v.get("height"),
           "fps": v.get("r_frame_rate"), "video_codec": v.get("codec_name"),
           "audio": {k: au.get(k) for k in ("codec_name", "sample_rate", "channels")} if au else None,
           "integrated_lufs": loud["I"], "true_peak_dbtp": loud["TP"], "lra": loud["LRA"],
           "black_segments": blacks, "problems": problems}
    jp = out_dir / f"{stem} - check.json"
    if not jp.exists():
        with open(jp, "x", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1)
    print(json.dumps(res, indent=1))
    print("PASS" if not problems else "PROBLEMS:\n  " + "\n  ".join(problems))

    sheet = out_dir / f"{stem} - sheet 1fps.jpg"
    if not sheet.exists():
        here = os.path.dirname(os.path.abspath(__file__))
        subprocess.run([sys.executable, "-X", "utf8", os.path.join(here, "sheet.py"), "video", str(sheet), "9",
                        str(mp4), "0", f"{max(0.0, dur - 0.05):.2f}", "1", "200"], check=True)
    else:
        print("exists, kept:", sheet)
    body_end = None
    if a.render:
        rj = C.cli_path(a.render, "--render", exts={".json"}, must_exist=True)
        body_end = float(json.loads(rj.read_text(encoding="utf-8"))["body_end"])
    times = []
    for ts in (a.at.split(",") if a.at else ["1.0", f"{dur / 2:.2f}", f"{max(0.0, dur - 2.0):.2f}"]):
        ts = ts.strip()
        if ts.startswith("end+"):
            if body_end is None:
                raise SystemExit("an end+ time needs --render <work folder>/render_<version>.json")
            t = body_end + float(ts[4:])
        else:
            t = float(ts)
        times.append(min(max(0.0, t), max(0.0, dur - 0.05)))
    for t in times:
        p = out_dir / f"{stem} - frame {t:05.2f}s.png"
        if not p.exists():
            subprocess.run([C.tool("ffmpeg"), "-nostdin", "-v", "error", "-ss", f"{t:.3f}"] + C.FFMPEG_FILE_IN +
                           ["-i", str(mp4), "-frames:v", "1", "-n", str(p)], check=True)
        print("frame", p)


if __name__ == "__main__":
    main()
