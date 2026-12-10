"""Fast-Cut Event Reels: one cut JSON in, one finished 1080 x 1920 reel out. Python, OpenCV and ffmpeg, $0.

    python -X utf8 scripts/reel.py new    <folder> [--grid hook|people]
    python -X utf8 scripts/reel.py check  <cut.json> [<cut.json> ...] [--allow-absolute]
    python -X utf8 scripts/reel.py frames <cut.json> [--name "My event - v1"] [--out <folder>]
    python -X utf8 scripts/reel.py render <cut.json> [--name "My event - v1"] [--out <folder>]
    python -X utf8 scripts/reel.py batch  <cut.json> <cut.json> ... [--jobs 2] [--out <folder>]

new     start a reel folder from a template: the cut JSON, STORY.md, shot-list.csv, empty consent.csv and
        do-not-use.csv, and the folders media/ (your clips and photos) and music/ (your licensed track).
check   the cut's shape and numbers, every media, overlay and sound file exists inside its folder, in-points lie
        inside their clips, shots cover the duration without gaps, no file from do-not-use.csv (hard stop),
        consent-needed files are listed (warning). With several cuts it also lists clips and titles that appear in
        more than one reel (a batch should not repeat them).
frames  one frame at the in-point of every shot, on one sheet, with the shot number, the file and the title the
        shot has to prove. A phone clip can turn from a view into a selfie in half a second: look before rendering.
render  check, then render_reel.py (silent picture), mix_audio.py (music and sounds, -14 LUFS), then a hook strip
        (the first 1.2 s) and a contact sheet (3 frames a second).
batch   check the batch, then render several cuts, two at a time by default (at most three), at low priority.

Outputs go to renders/<name>/ inside the kit folder, or <out>/<name>/ with --out. Nothing is ever overwritten: an
existing output stops that job, so pick a new --name. Media is only read.

Folders in a cut must lie under the cut file's folder or be the kit's own sounds, overlays or fonts folder.
--allow-absolute (check, frames, render, batch) accepts any local folder: use it only for your own trusted cuts.

Next to a cut file you may keep two lists (CSV, UTF-8), one row per file, or a range like IMG_8821.JPG to IMG_8825.JPG:
  do-not-use.csv   columns file,reason          a listed file in the cut is an error (IDs, tickets, screens ...)
  consent.csv      columns file,status,note     status needed (a warning until you blur it, frame it far or get a
                                                yes), yes (fine), no (an error, like do-not-use)
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import common
from common import KIT_ROOT, RENDERS_DIR, TEMPLATE_DIR

SCRIPTS = Path(__file__).resolve().parent
MAX_JOBS = 3
DEFAULT_JOBS = 2
BELOW_NORMAL = 0x00004000  # Windows BELOW_NORMAL_PRIORITY_CLASS
GRIDS = {"hook": "hook-18s.cut.json", "people": "people-16s.cut.json"}


def cut_stem(path):
    name = Path(path).name
    for suffix in (".cut.json", ".json"):
        if name.lower().endswith(suffix):
            return name[: -len(suffix)]
    return Path(path).stem


def clip_length(ffmpeg, path, cache={}):
    """Seconds of a clip, read from ffmpeg's header line (None when it cannot tell)."""
    if path not in cache:
        p = subprocess.run([ffmpeg, "-hide_banner", "-nostdin", *common.FFMPEG_FILE_IN, "-i", str(path)],
                           capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", p.stderr)
        cache[path] = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else None
    return cache[path]


# ---------------------------------------------------------------- check
def check(cut_path, probe=True, allow_absolute=False):
    """(errors, warnings) for one cut JSON."""
    try:
        cfg = common.load_cut(cut_path)
    except SystemExit as e:
        return [str(e)], []
    errors = common.schema_errors(cfg)
    warnings = []
    if errors:
        return errors, warnings
    cfg.setdefault("leaks", [])
    cfg.setdefault("texts", [])
    template = bool(cfg.get("template"))
    try:
        dirs = common.cut_dirs(cfg, cut_path, allow_absolute)
    except SystemExit as e:
        return [str(e)], warnings
    ffmpeg = None
    if probe:
        try:
            ffmpeg = common.find_ffmpeg()
        except SystemExit as e:
            warnings.append(f"in-points not checked: {e}")
    seen = set()
    resolved = {}
    placeholders = {}
    for kind, name, exts, where in common.cut_files(cfg):
        try:
            p = common.resolve_file(dirs[kind], name, exts, where)
        except SystemExit as e:
            errors.append(str(e))
            continue
        resolved[(kind, name)] = p
        if (kind, name) in seen:
            continue
        seen.add((kind, name))
        if not p.is_file():
            if template:
                placeholders.setdefault(kind, []).append(name)
            else:
                errors.append(f"missing {kind} file: {p}")
    for kind, names in placeholders.items():
        warnings.append(f"template: {len(names)} {kind} files are placeholders, not there yet "
                        f"(in {dirs[kind]}): {', '.join(names)}")
    # in-points inside their clips (a shot past the end of its clip comes out short)
    if ffmpeg:
        for i, s in enumerate(cfg["shots"]):
            parts = s["tri"] if "tri" in s else ([] if s.get("photo") else [s])
            for b in parts:
                p = resolved.get(("media", b["file"]))
                if not p or not p.is_file():
                    continue
                need = b["in"] + s["d"] * s.get("speed", 1.0) if b is s else b["in"] + s["d"]
                have = clip_length(ffmpeg, p)
                if have is not None and need > have + 0.02:
                    errors.append(f"shot {i}: {b['file']} is {have:.2f} s long, the shot needs it up to {need:.2f} s "
                                  "(move \"in\" earlier or shorten the shot)")
    # photo crops: inside the photo (after its rotation tag) and 9:16, or the picture stretches
    for i, s in enumerate(cfg["shots"]):
        if not s.get("photo"):
            continue
        x, y, w, h = s["crop"]
        if abs(w / h - 9 / 16) > 0.02 * 9 / 16:
            warnings.append(f"shot {i}: crop {w} x {h} is not 9:16, so the photo stretches (height = width x 16 / 9)")
        p = resolved.get(("media", s["file"]))
        if p and p.is_file():
            try:
                pw, ph = common.photo_size(p)
            except (Exception, SystemExit) as e:  # a broken, unknown or oversized picture
                why = str(e)[:100] or e.__class__.__name__
                errors.append(f"shot {i}: {s['file']} cannot be used as a picture ({why})")
                continue
            why = common.crop_problem(s["crop"], (pw, ph))
            if why:
                errors.append(f"shot {i}: {why}")
            elif x + w > pw or y + h > ph:
                warnings.append(f"shot {i}: crop [{x}, {y}, {w}, {h}] goes past the edge of {s['file']} "
                                f"({pw} x {ph} upright); the edge shows black")
    # lists next to the cut
    folder = Path(cut_path).resolve().parent
    banned, consent = {}, {}
    try:
        banned = common.read_list(folder / "do-not-use.csv")
        consent = common.read_list(folder / "consent.csv")
    except SystemExit as e:  # a list that cannot be read is an error, not a pass
        errors.append(str(e))
    used = {Path(n.replace("\\", "/")).name.upper(): n for k, n, _, _ in common.cut_files(cfg) if k == "media"}
    for up, name in sorted(used.items()):
        if up in banned:
            errors.append(f"do-not-use file in the cut: {name} ({banned[up][1] or 'listed in do-not-use.csv'})")
        st = consent.get(up)
        if st and st[0] == "no":
            errors.append(f"consent refused for {name} (consent.csv): take it out")
        elif st and st[0] != "yes":
            warnings.append(f"consent needed for {name}: blur the faces, use a far shot, or get a yes and mark it "
                            "\"yes\" in consent.csv")
        if "screenshot" in name.lower() or "screen shot" in name.lower():
            warnings.append(f"{name} looks like a screenshot; screenshots often show private data")
    # timing
    t = 0.0
    for i, s in enumerate(cfg["shots"]):
        if abs(s["t"] - t) > 0.02:
            errors.append(f"shot {i} starts at {s['t']:.3f}, expected {t:.3f} (gap or overlap)")
        t = s["t"] + s["d"]
    if abs(t - cfg["duration"]) > 0.02:
        errors.append(f"shots end at {t:.3f}, duration is {cfg['duration']}")
    for i, s in enumerate(cfg["shots"]):
        if abs(s["d"] * 30 - round(s["d"] * 30)) > 0.01:
            warnings.append(f"shot {i} lasts {s['d']} s, not a whole number of frames at 30 fps")
    if not 7 <= cfg["duration"] <= 20:
        warnings.append(f"duration {cfg['duration']} s is outside 7 to 20 s")
    if len(cfg["leaks"]) > 3:
        warnings.append(f"{len(cfg['leaks'])} light leaks; keep overlay accents to 2 or 3 per reel, on the biggest cuts")
    for i, tx in enumerate(cfg["texts"]):
        if tx["t"] + tx["d"] > cfg["duration"] + 0.02:
            warnings.append(f"title {i} runs past the end of the reel")
    if not cfg.get("audio"):
        warnings.append("no \"audio\" section: the reel renders silent")
    return errors, warnings


def report(cut_path, probe=True, allow_absolute=False):
    errors, warnings = check(cut_path, probe, allow_absolute)
    print(f"{Path(cut_path).name}: {len(errors)} errors, {len(warnings)} warnings")
    for line in errors:
        print("  ERROR  ", line)
    for line in warnings:
        print("  warning", line)
    return not errors


def batch_repeats(cuts, allow_absolute=False):
    """Clips and titles that appear in more than one cut of a batch."""
    clips, titles = {}, {}
    for c in cuts:
        try:
            cfg = common.load_cut(c)
            media = common.resolve_dir(cfg.get("media_dir"), Path(os.path.abspath(c)).parent, "media_dir",
                                       allow_absolute)
        except SystemExit:
            continue
        name = Path(c).name
        for s in cfg.get("shots", []):
            for b in (s["tri"] if "tri" in s else [s]):
                if isinstance(b, dict) and isinstance(b.get("file"), str):
                    key = os.path.normcase(os.path.normpath(media / b["file"].replace("\\", "/")))
                    clips.setdefault(key, set()).add(name)
        for tx in cfg.get("texts", []):
            if isinstance(tx, dict) and isinstance(tx.get("lines"), list):
                titles.setdefault(" / ".join(str(x) for x in tx["lines"]).upper(), set()).add(name)
    out = [f"clip {os.path.basename(k)} is in {len(v)} reels ({', '.join(sorted(v))})"
           for k, v in sorted(clips.items()) if len(v) > 1]
    out += [f"title \"{k}\" is in {len(v)} reels ({', '.join(sorted(v))})" for k, v in sorted(titles.items()) if len(v) > 1]
    return out


# ---------------------------------------------------------------- frames at the in-points
def frames(cut_path, name=None, out_root=None, allow_absolute=False):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    cut_path = Path(cut_path).resolve()
    name = common.safe_label(name or cut_stem(cut_path), "name")
    cfg, dirs = common.open_cut(cut_path, allow_absolute)
    ffmpeg = common.find_ffmpeg()
    out_dir = common.resolve_out(out_root) / name if out_root else RENDERS_DIR / name
    sheet = out_dir / f"{name} - in-points.jpg"
    if sheet.exists():
        common.fail(f"output exists: {sheet} (pick a new --name)")
    tw, th, cols = 216, 384, 10
    font = ImageFont.truetype(common.find_font(quiet=True), 22)
    proofs = {}
    for tx in cfg["texts"]:
        for p in (tx.get("proof") if isinstance(tx.get("proof"), list) else [tx.get("proof")]):
            if isinstance(p, int):
                proofs.setdefault(p, []).append(" / ".join(tx["lines"]))
    tiles = []
    for i, s in enumerate(cfg["shots"]):
        b = s["tri"][0] if "tri" in s else s
        if s.get("photo"):
            path = common.resolve_file(dirs["media"], s["file"], common.IMAGE_EXT, f"shot {i}")
            if path.is_file():
                im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
                x, y, w, h = s["crop"]
                im = im.crop((x, y, x + w, y + h)).resize((tw, th))
            else:
                im = Image.new("RGB", (tw, th), (60, 0, 0))
            where = f"{s['file']} (photo)"
        else:
            path = common.resolve_file(dirs["media"], b["file"], common.VIDEO_EXT, f"shot {i}")
            raw = b""
            if path.is_file():
                raw = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-ss", f"{b['in']:.3f}",
                                      *common.FFMPEG_FILE_IN, "-i", str(path),
                                      "-vf", f"scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th}",
                                      "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                     capture_output=True).stdout
            if len(raw) == tw * th * 3:
                im = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(th, tw, 3))
            else:
                im = Image.new("RGB", (tw, th), (60, 0, 0))
            where = f"{b['file']} @ {b['in']:g}" + (" (split)" if "tri" in s else "")
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, tw, 52), fill=(0, 0, 0))
        d.text((6, 2), f"#{i}  {s['t']:.2f} s", font=font, fill=(255, 210, 63))
        d.text((6, 26), where[:22], font=font, fill=(255, 255, 255))
        if i in proofs:
            d.rectangle((0, th - 30, tw, th), fill=(0, 0, 0))
            d.text((6, th - 28), ("proof: " + proofs[i][0])[:24], font=font, fill=(120, 230, 255))
        tiles.append(im)
    rows = (len(tiles) + cols - 1) // cols
    out = Image.new("RGB", (tw * cols, th * rows), (20, 20, 20))
    for k, im in enumerate(tiles):
        out.paste(im, ((k % cols) * tw, (k // cols) * th))
    out_dir.mkdir(parents=True, exist_ok=True)
    out.save(sheet, quality=88)
    print(f"wrote {sheet} ({len(tiles)} shots; dark red = file missing or in-point past the end)")


# ---------------------------------------------------------------- render
def run(cmd, log):
    with open(log, "a", encoding="utf-8") as f:
        f.write("\n> " + " ".join(str(c) for c in cmd) + "\n")
        f.flush()
        flags = BELOW_NORMAL if os.name == "nt" else 0
        return subprocess.run([str(c) for c in cmd], cwd=SCRIPTS, stdout=f, stderr=subprocess.STDOUT,
                              creationflags=flags).returncode


def render(cut_path, name=None, out_root=None, allow_absolute=False):
    cut_path = Path(cut_path).resolve()
    try:
        name = common.safe_label(name or cut_stem(cut_path), "render name")
        cfg = common.load_cut(cut_path)
        ffmpeg = common.find_ffmpeg()
        out_base = common.resolve_out(out_root) if out_root else RENDERS_DIR
    except SystemExit as e:
        return f"{Path(cut_path).name}: stopped, {e}"
    if cfg.get("template"):
        return (f"{name}: stopped, {cut_path.name} is a template or a reference; start your own with "
                "scripts/reel.py new <folder>")
    if not report(cut_path, True, allow_absolute):
        return f"{name}: stopped, the cut has errors"
    out_dir = out_base / name
    silent, final = out_dir / f"{name} - silent.mp4", out_dir / f"{name}.mp4"
    hook, sheet = out_dir / f"{name} - hook.jpg", out_dir / f"{name} - sheet.jpg"
    for p in (silent, final, hook, sheet, out_dir / f"{name}_mix.wav"):
        if p.exists():
            return f"{name}: stopped, output exists: {p} (pick a new --name)"
    out_dir.mkdir(parents=True, exist_ok=True)
    log = out_dir / f"{name} - log.txt"
    py = [sys.executable, "-X", "utf8"]
    flag = ["--allow-absolute"] if allow_absolute else []
    if run(py + [SCRIPTS / "render_reel.py", cut_path, silent] + flag, log) or not silent.is_file():
        return f"{name}: picture render failed, see {log}"
    if cfg.get("audio"):
        if run(py + [SCRIPTS / "mix_audio.py", cut_path, silent, final] + flag, log) or not final.is_file():
            return f"{name}: audio mix failed, see {log}"
    else:
        final = silent
    run([ffmpeg, "-v", "error", "-nostdin", "-n", *common.FFMPEG_FILE_IN, "-i", final, "-vf",
         "select='lt(n,36)*not(mod(n,3))',scale=270:480,tile=12x1", "-frames:v", "1", hook], log)
    run([ffmpeg, "-v", "error", "-nostdin", "-n", *common.FFMPEG_FILE_IN, "-i", final, "-vf",
         "fps=3,scale=216:384,tile=12x5",
         "-frames:v", "1", sheet], log)
    loud = ""
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("final:"):
            loud = " " + line[len("final: "):]
    return f"{name}: done, {final} ({final.stat().st_size:,} bytes).{loud}"


# ---------------------------------------------------------------- new
def new(folder, grid):
    folder = Path(common.guard_local(str(folder), "folder"))
    common.safe_label(folder.name, "folder name")
    if folder.exists() and any(folder.iterdir()):
        common.fail(f"{folder} already holds files; pick a new folder (nothing is overwritten)")
    src = TEMPLATE_DIR / GRIDS[grid]
    cfg = json.loads(src.read_text(encoding="utf-8"))
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "media").mkdir()
    (folder / "music").mkdir()
    here = folder.resolve()

    def rel(p):
        try:
            return Path(os.path.relpath(p, here)).as_posix()
        except ValueError:  # another drive on Windows
            return Path(p).as_posix()
    cfg.pop("template", None)
    cfg["media_dir"] = "media"
    cfg["overlay_dir"] = rel(common.OVERLAYS_DIR)
    cfg["audio"]["dir"] = rel(common.SOUNDS_DIR)
    cfg["audio"]["music"]["dir"] = "music"
    cfg["story"]["note"] = ("Fill in: put your clips and photos into media/ and your licensed music into music/, "
                            "then change file and in on every shot, the titles and the story. Keep every t and d.")
    cut = folder / f"{folder.name}.cut.json"
    cut.write_text(json.dumps(cfg, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for n in ("STORY.md", "shot-list.csv"):
        shutil.copyfile(TEMPLATE_DIR / n, folder / n)
    (folder / "consent.csv").write_text("file,status,note\n", encoding="utf-8")
    (folder / "do-not-use.csv").write_text("file,reason\n", encoding="utf-8")
    print(f"started {folder} from the {grid.upper()} grid:\n  {cut}\n  STORY.md, shot-list.csv, consent.csv, "
          "do-not-use.csv, media/, music/\nNext: write STORY.md, fill in the cut, then\n"
          f"  python -X utf8 scripts/story_check.py \"{cut}\"\n  python -X utf8 scripts/reel.py check \"{cut}\"")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["new", "check", "frames", "render", "batch"])
    ap.add_argument("paths", nargs="+", help="cut JSON files (new: the folder to start)")
    ap.add_argument("--name", help="output name for render (default: the cut file name)")
    ap.add_argument("--out", help="folder for the outputs (default: renders/ in the kit folder)")
    ap.add_argument("--jobs", type=int, default=DEFAULT_JOBS, help=f"batch: renders at a time (1 to {MAX_JOBS})")
    ap.add_argument("--grid", choices=sorted(GRIDS), default="hook", help="new: hook (18 s) or people (16 s)")
    ap.add_argument("--allow-absolute", action="store_true",
                    help="accept folders outside the cut's folder (only for your own trusted cuts)")
    a = ap.parse_args()
    if a.command == "new":
        if len(a.paths) != 1:
            ap.error("new takes one folder")
        new(a.paths[0], a.grid)
        return 0
    if a.command == "frames":
        if len(a.paths) != 1:
            ap.error("frames takes one cut")
        frames(a.paths[0], a.name, a.out, a.allow_absolute)
        return 0
    if a.command == "check":
        ok = all([report(c, True, a.allow_absolute) for c in a.paths])
        if len(a.paths) > 1:
            rep = batch_repeats(a.paths, a.allow_absolute)
            print(f"batch: {len(rep)} repeats" + (" (in a batch, a clip or a title belongs to one reel)" if rep else ""))
            for line in rep:
                print("  warning", line)
        return 0 if ok else 1
    if os.name != "nt":
        try:
            os.nice(10)  # renders run at low priority; the child processes inherit it
        except OSError:
            pass
    if a.command == "render":
        if len(a.paths) != 1:
            ap.error("render takes one cut; use batch for several")
        line = render(a.paths[0], a.name, a.out, a.allow_absolute)
        print(line)
        return 0 if ": done," in line else 1
    if a.name:
        ap.error("batch names each render after its cut file; --name is for render")
    for line in batch_repeats(a.paths, a.allow_absolute):
        print("  warning", line)
    results = []
    with ThreadPoolExecutor(max_workers=max(1, min(a.jobs, MAX_JOBS))) as pool:
        for line in pool.map(lambda c: render(c, None, a.out, a.allow_absolute), a.paths):
            print(line)
            results.append(": done," in line)
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
