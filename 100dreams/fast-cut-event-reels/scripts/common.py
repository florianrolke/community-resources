"""Shared helpers for the Fast-Cut Event Reels scripts: where ffmpeg and the font are, safe file names from a cut JSON,
the cut JSON check, the consent and do-not-use lists. Standard library only.

A cut JSON may come from someone else, so every file it names is checked before anything reads it:
  - a folder (media_dir, overlay_dir, audio "dir", music "dir") is a local folder, absolute or relative to the cut
    file's folder; network paths (\\\\server\\share, //server/share) and addresses (http://...) are refused;
  - a file name is relative to its folder, may hold sub folders written with / , and must not hold "..", ":" or a
    leading slash; after following links it must still lie inside its folder; its extension must fit its use;
  - every number is a real, finite number in a sane range, so nothing but a number reaches an ffmpeg filter.
No script here uses a shell, writes HTML or opens a network connection.
"""
import csv
import json
import math
import os
import re
import sys
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = KIT_ROOT / "fonts"
SOUNDS_DIR = KIT_ROOT / "sounds"
OVERLAYS_DIR = KIT_ROOT / "overlays"
TEMPLATE_DIR = KIT_ROOT / "template"
RENDERS_DIR = KIT_ROOT / "renders"

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".mts", ".m2ts", ".3gp"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}
AUDIO_EXT = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".oga", ".opus", ".aif", ".aiff"}
MAX_CUT_BYTES = 2_000_000
FONT_NAMES = ["Barlow-SemiBold.ttf", "Barlow-Bold.ttf", "Barlow-ExtraBold.ttf"]  # SemiBold is the example's look
FALLBACK_FONTS = ["bahnschrift.ttf", "arialbd.ttf", "segoeuib.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf",
                  "LiberationSans-Bold.ttf", "FreeSansBold.ttf"]


def fail(msg):
    raise SystemExit(msg)


# ---------------------------------------------------------------- settings: environment, or the kit's own .env
def setting(name):
    """An environment variable, else a NAME=value line in the kit folder's .env (only that file is read)."""
    v = os.environ.get(name)
    if v:
        return v.strip().strip('"')
    env = KIT_ROOT / ".env"
    if env.is_file():
        for line in env.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line.startswith("#") or "=" not in line:
                continue
            k, _, val = line.partition("=")
            if k.strip() == name and val.strip():
                return val.strip().strip('"')
    return None


def _on_path(exe):
    """Search the PATH for a program, using absolute PATH entries only (never the current folder)."""
    exts = [""]
    if os.name == "nt":
        exts = [e.lower() for e in os.environ.get("PATHEXT", ".EXE").split(";") if e] or [".exe"]
        if not exe.lower().endswith(".exe"):
            exts = [".exe"] + [e for e in exts if e != ".exe"]
    for d in os.environ.get("PATH", "").split(os.pathsep):
        d = d.strip().strip('"')
        if not d or not os.path.isabs(d):
            continue
        for e in exts:
            p = os.path.join(d, exe + e)
            if os.path.isfile(p) and os.access(p, os.X_OK):
                return p
    return None


def find_ffmpeg():
    """ffmpeg from the FFMPEG setting (a full path), else from the PATH."""
    v = setting("FFMPEG")
    if v:
        if not (os.path.isabs(v) and os.path.isfile(v)):
            fail(f"FFMPEG is set to {v!r}, which is not the full path of a file. Set it to the full path of "
                 "ffmpeg (ffmpeg.exe on Windows), or unset it to use the ffmpeg on your PATH.")
        return v
    p = _on_path("ffmpeg")
    if not p:
        fail("ffmpeg was not found. Install it (https://ffmpeg.org/download.html) and put it on your PATH, or set "
             "FFMPEG to its full path (in your shell, or as FFMPEG=... in the kit folder's .env).")
    return p


def _font_dirs():
    dirs = []
    if os.name == "nt":
        la = os.environ.get("LOCALAPPDATA")
        if la:
            dirs.append(os.path.join(la, "Microsoft", "Windows", "Fonts"))
        dirs.append(os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"))
    else:
        home = os.path.expanduser("~")
        dirs += [os.path.join(home, "Library", "Fonts"), "/Library/Fonts", "/System/Library/Fonts/Supplemental",
                 "/System/Library/Fonts", os.path.join(home, ".local", "share", "fonts"),
                 os.path.join(home, ".fonts"), "/usr/local/share/fonts", "/usr/share/fonts"]
    return [d for d in dirs if os.path.isdir(d)]


def _find_in(dirs, names, deep):
    for name in names:
        for d in dirs:
            p = os.path.join(d, name)
            if os.path.isfile(p):
                return p
    if deep:  # Linux keeps fonts in sub folders
        for name in names:
            for d in dirs:
                for root, _dirs, files in os.walk(d):
                    if name in files:
                        return os.path.join(root, name)
    return None


_FONT = {}


def find_font(quiet=False):
    """The title font: REEL_FONT (a full path), else Barlow in the kit's fonts folder, else Barlow installed on the
    system, else a common bold system font (the titles then look a little different from the example)."""
    if "path" in _FONT:
        return _FONT["path"]
    v = setting("REEL_FONT")
    if v:
        if not os.path.isfile(v):
            fail(f"REEL_FONT is set to {v!r}, which is not a font file.")
        p = v
    else:
        p = (_find_in([str(FONT_DIR)], FONT_NAMES, False) or _find_in(_font_dirs(), FONT_NAMES, os.name != "nt")
             or _find_in(_font_dirs(), FALLBACK_FONTS, os.name != "nt"))
        if not p:
            fail("No title font found. Download Barlow from Google Fonts (https://fonts.google.com/specimen/Barlow), "
                 f"and put Barlow-SemiBold.ttf into {FONT_DIR}.")
        if not os.path.basename(p).lower().startswith("barlow") and not quiet:
            print(f"note: Barlow not found, titles use {os.path.basename(p)}. For the example's look put "
                  f"Barlow-SemiBold.ttf into {FONT_DIR}.", file=sys.stderr)
    _FONT["path"] = p
    return p


# ---------------------------------------------------------------- safe folders and file names
def resolve_dir(value, base, what):
    """A folder named in a cut: absolute, or relative to the cut file's folder. Local folders only."""
    if not isinstance(value, str) or not value.strip() or "\x00" in value:
        fail(f"{what}: must be a folder name (text)")
    v = value.strip()
    if v.startswith(("\\\\", "//")) or "://" in v:
        fail(f"{what}: {v!r} is a network path or an address; use a folder on this computer")
    p = Path(v)
    if not p.is_absolute():
        if re.match(r"^[A-Za-z]:", v):  # C:folder (drive-relative) is ambiguous on Windows
            fail(f"{what}: {v!r} is not a full path; write C:/folder/... or a path relative to the cut file")
        p = Path(base) / p
    return Path(os.path.realpath(p))


def check_name(name, what):
    """A file name from a cut: relative, / for sub folders, no '..', no ':' and no control characters."""
    if not isinstance(name, str) or not name.strip():
        fail(f"{what}: the file name must be text")
    n = name.strip().replace("\\", "/")
    if len(n) > 240 or any(ord(c) < 32 for c in n):
        fail(f"{what}: {name!r} is too long or holds control characters")
    if n.startswith("/") or ":" in n:
        fail(f"{what}: {name!r} must be a plain file name inside its folder (no drive, no ':' and no leading slash)")
    parts = n.split("/")
    if any(p in ("", ".", "..") for p in parts):
        fail(f"{what}: {name!r} may not hold '..', '.' or empty parts")
    if any(re.match(r"^(CON|PRN|AUX|NUL|COM\d|LPT\d)(\.|$)", p, re.I) for p in parts):
        fail(f"{what}: {name!r} uses a reserved Windows device name")
    return n


def resolve_file(folder, name, exts, what):
    """The real path of a file named in a cut. It must have one of exts and lie inside folder (links followed)."""
    n = check_name(name, what)
    if Path(n).suffix.lower() not in exts:
        fail(f"{what}: {name!r} has the wrong kind of file name (allowed: {', '.join(sorted(exts))})")
    root = Path(os.path.realpath(folder))
    p = Path(os.path.realpath(root / n))
    try:
        p.relative_to(root)
    except ValueError:
        fail(f"{what}: {name!r} points outside its folder {root}")
    return p


# ---------------------------------------------------------------- the cut JSON
def load_cut(path):
    p = Path(path)
    if p.suffix.lower() != ".json" or not p.is_file():
        fail(f"{path}: not a .json file")
    if p.stat().st_size > MAX_CUT_BYTES:
        fail(f"{path}: larger than {MAX_CUT_BYTES:,} bytes; a cut file is a few kilobytes")
    try:
        cfg = json.loads(p.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        fail(f"{path}: not valid JSON ({e})")
    if not isinstance(cfg, dict):
        fail(f"{path}: must hold one JSON object")
    return cfg


def _num(errs, obj, key, where, lo=None, hi=None, required=False):
    if key not in obj:
        if required:
            errs.append(f"{where}: \"{key}\" is missing")
        return
    v = obj[key]
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        errs.append(f"{where}: \"{key}\" must be a number, not {v!r}")
    elif (lo is not None and v < lo) or (hi is not None and v > hi):
        errs.append(f"{where}: \"{key}\" is {v}, allowed {lo} to {hi}")


def _flag(errs, obj, key, where):
    if key in obj and not isinstance(obj[key], bool):
        errs.append(f"{where}: \"{key}\" must be true or false")


def _text(errs, v, where, maxlen=40):
    if not isinstance(v, str):
        errs.append(f"{where}: must be text")
    elif len(v) > maxlen or any(ord(c) < 32 for c in v):
        errs.append(f"{where}: {v!r} is longer than {maxlen} characters or holds control characters")


def _file(errs, obj, key, where):
    try:
        check_name(obj.get(key), f"{where} \"{key}\"")
    except SystemExit as e:
        errs.append(str(e))


def schema_errors(cfg):
    """Every problem with the shape of a cut, as a list of messages (empty when the cut is fine)."""
    E = []
    if "fps" in cfg and cfg["fps"] != 30:
        E.append(f"fps is {cfg['fps']!r}; the renderer works at 30 fps only")
    _num(E, cfg, "duration", "cut", 1, 120, required=True)
    dur = cfg.get("duration") if isinstance(cfg.get("duration"), (int, float)) else 120
    if not isinstance(cfg.get("media_dir"), str):
        E.append('cut: "media_dir" (the folder with your clips and photos) is missing')
    if "accent" in cfg:
        a = cfg["accent"]
        if not (isinstance(a, list) and len(a) == 3 and all(isinstance(x, int) and not isinstance(x, bool)
                                                            and 0 <= x <= 255 for x in a)):
            E.append('cut: "accent" must be three whole numbers 0 to 255, like [255, 210, 63]')
    shots = cfg.get("shots")
    if not isinstance(shots, list) or not shots or len(shots) > 400:
        E.append('cut: "shots" must be a list of 1 to 400 shots')
        shots = []
    for i, s in enumerate(shots):
        w = f"shot {i}"
        if not isinstance(s, dict):
            E.append(f"{w}: must be an object")
            continue
        _num(E, s, "t", w, 0, dur, required=True)
        _num(E, s, "d", w, 0.01, 60, required=True)
        if "tri" in s:
            bands = s["tri"]
            if not (isinstance(bands, list) and len(bands) == 3 and all(isinstance(b, dict) for b in bands)):
                E.append(f'{w}: "tri" must be a list of three bands ({{"file", "in", "cy"}})')
                continue
            for j, b in enumerate(bands):
                _file(E, b, "file", f"{w} band {j}")
                _num(E, b, "in", f"{w} band {j}", 0, 36000, required=True)
                _num(E, b, "cy", f"{w} band {j}", 0, 1, required=True)
            continue
        _file(E, s, "file", w)
        _flag(E, s, "photo", w)
        if s.get("photo"):
            c = s.get("crop")
            if not (isinstance(c, list) and len(c) == 4 and all(isinstance(x, int) and not isinstance(x, bool)
                                                                and x >= 0 for x in c) and c[2] > 0 and c[3] > 0):
                E.append(f'{w}: a photo needs "crop": [x, y, width, height] in whole pixels of the photo')
            blur = s.get("blur") or []
            if not isinstance(blur, list):
                E.append(f'{w}: "blur" must be a list of boxes')
                blur = []
            for b in blur:
                if not (isinstance(b, list) and len(b) == 4 and all(isinstance(x, (int, float)) and not
                                                                    isinstance(x, bool) and math.isfinite(x) for x in b)
                        and b[2] > b[0] and b[3] > b[1]):
                    E.append(f'{w}: each "blur" box is [x0, y0, x1, y1] in pixels of the photo, x1 > x0, y1 > y0')
            if s.get("kb", "in") not in ("in", "out", "up", "down"):
                E.append(f'{w}: "kb" must be in, out, up or down')
        else:
            _num(E, s, "in", w, 0, 36000, required=True)
        _num(E, s, "speed", w, 0.1, 10)
        _num(E, s, "zoom", w, 0.2, 8)
        _num(E, s, "ax", w, -1, 2)
        _num(E, s, "ay", w, -1, 2)
        _num(E, s, "punch", w, -0.5, 2)
        _num(E, s, "flash", w, 0, 1)
        for k in ("whip", "rgb"):
            _flag(E, s, k, w)
        if s.get("trans", "") not in ("", "zoom", "push_up", "push_left"):
            E.append(f'{w}: "trans" must be zoom, push_up or push_left')
    leaks = cfg.get("leaks", [])
    if not isinstance(leaks, list):
        E.append('cut: "leaks" must be a list')
        leaks = []
    if leaks and not isinstance(cfg.get("overlay_dir"), str):
        E.append('cut: "overlay_dir" (the folder with the light leaks) is missing')
    for i, l in enumerate(leaks):
        if not isinstance(l, dict):
            E.append(f"leak {i}: must be an object")
            continue
        _num(E, l, "t", f"leak {i}", 0, dur, required=True)
        _file(E, l, "file", f"leak {i}")
    a = cfg.get("audio")
    if a is not None:
        if not isinstance(a, dict):
            E.append('cut: "audio" must be an object')
        else:
            if not isinstance(a.get("dir"), str):
                E.append('audio: "dir" (the folder with the sound effects) is missing')
            m = a.get("music")
            if not isinstance(m, dict):
                E.append('audio: "music" ({"file", "in", "gain_db"}) is missing')
            else:
                _file(E, m, "file", "audio music")
                _num(E, m, "in", "audio music", 0, 36000)
                _num(E, m, "gain_db", "audio music", -60, 24)
                if "dir" in m and not isinstance(m["dir"], str):
                    E.append('audio music: "dir" must be a folder name')
            sfx = a.get("sfx", [])
            if not isinstance(sfx, list) or len(sfx) > 300:
                E.append('audio: "sfx" must be a list (at most 300 cues)')
                sfx = []
            for i, x in enumerate(sfx):
                w = f"sound cue {i}"
                if not isinstance(x, dict):
                    E.append(f"{w}: must be an object")
                    continue
                _file(E, x, "file", w)
                _num(E, x, "t", w, 0, dur, required=True)
                _num(E, x, "in", w, 0, 36000)
                _num(E, x, "d", w, 0.01, 120)
                _num(E, x, "gain_db", w, -60, 24)
                _num(E, x, "fade_in", w, 0, 60)
                _num(E, x, "fade_out", w, 0, 60)
    texts = cfg.get("texts", [])
    if not isinstance(texts, list) or len(texts) > 60:
        E.append('cut: "texts" must be a list (at most 60 titles)')
        texts = []
    for i, tx in enumerate(texts):
        w = f"title {i}"
        if not isinstance(tx, dict):
            E.append(f"{w}: must be an object")
            continue
        _num(E, tx, "t", w, 0, dur, required=True)
        _num(E, tx, "d", w, 0.03, 60, required=True)
        lines = tx.get("lines")
        if not (isinstance(lines, list) and 1 <= len(lines) <= 4):
            E.append(f'{w}: "lines" must be a list of 1 to 4 lines of text')
        else:
            for j, ln in enumerate(lines):
                _text(E, ln, f"{w} line {j}")
        if "kicker" in tx:
            _text(E, tx["kicker"], f"{w} kicker")
        _num(E, tx, "size", w, 20, 500)
        _num(E, tx, "ksize", w, 10, 200)
        _num(E, tx, "cy", w, 0, 1920)
        _num(E, tx, "slam", w, 1, 4)
        for k in ("fast", "hold_end", "pill", "nobar"):
            _flag(E, tx, k, w)
    return E


def cut_dirs(cfg, cut_path):
    """The folders a cut names, resolved (relative ones against the cut file's folder)."""
    base = Path(cut_path).resolve().parent
    d = {"media": resolve_dir(cfg["media_dir"], base, "media_dir")}
    if cfg.get("overlay_dir") is not None:
        d["overlay"] = resolve_dir(cfg["overlay_dir"], base, "overlay_dir")
    a = cfg.get("audio")
    if isinstance(a, dict):
        d["sfx"] = resolve_dir(a["dir"], base, "audio dir")
        m = a.get("music") or {}
        d["music"] = resolve_dir(m["dir"], base, "music dir") if m.get("dir") else d["sfx"]
    return d


def cut_files(cfg):
    """[(kind, file name, allowed extensions, where)] for every file a cut names."""
    out = []
    for i, s in enumerate(cfg.get("shots", [])):
        if "tri" in s:
            out += [("media", b["file"], VIDEO_EXT, f"shot {i} band {j}") for j, b in enumerate(s["tri"])]
        else:
            out.append(("media", s["file"], IMAGE_EXT if s.get("photo") else VIDEO_EXT, f"shot {i}"))
    out += [("overlay", l["file"], VIDEO_EXT, f"leak {i}") for i, l in enumerate(cfg.get("leaks", []))]
    a = cfg.get("audio")
    if isinstance(a, dict):
        out.append(("music", a["music"]["file"], AUDIO_EXT, "music"))
        out += [("sfx", x["file"], AUDIO_EXT, f"sound cue {i}") for i, x in enumerate(a.get("sfx", []))]
    return out


def open_cut(cut_path):
    """Load and check a cut for rendering: stops on any problem. Returns (cfg, dirs)."""
    cfg = load_cut(cut_path)
    errs = schema_errors(cfg)
    if errs:
        fail(f"{cut_path}: the cut has errors:\n  " + "\n  ".join(errs))
    cfg.setdefault("leaks", [])
    cfg.setdefault("texts", [])
    dirs = cut_dirs(cfg, cut_path)
    for kind, name, exts, where in cut_files(cfg):
        resolve_file(dirs[kind], name, exts, where)
    return cfg, dirs


# ---------------------------------------------------------------- consent and do-not-use lists (next to the cut)
RANGE_RE = re.compile(r"^\s*(.*?)(\d+)(\.\w+)\s+to\s+(.*?)(\d+)(\.\w+)\s*$", re.I)


def read_list(path):
    """{FILE NAME (upper case): (status, note)} from a consent.csv or do-not-use.csv. A row's "file" (or "files")
    cell holds one name (IMG_8842.MOV), a range (IMG_8821.JPG to IMG_8825.JPG), or several of them separated by
    commas. Missing list: empty."""
    out = {}
    p = Path(path)
    if not p.is_file():
        return out
    with p.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            cell = (row.get("file") or row.get("files") or "").strip()
            status = (row.get("status") or "").strip().lower()
            note = (row.get("note") or row.get("reason") or "").strip()
            for part in (x.strip() for x in cell.split(",")):
                if not part:
                    continue
                m = RANGE_RE.match(part)
                if m and m.group(1).upper() == m.group(4).upper() and m.group(3).upper() == m.group(6).upper():
                    a, b, width = int(m.group(2)), int(m.group(5)), len(m.group(2))
                    if abs(b - a) > 10000:
                        continue
                    for n in range(min(a, b), max(a, b) + 1):
                        out[f"{m.group(1)}{n:0{width}d}{m.group(3)}".upper()] = (status, note)
                elif re.search(r"\.[A-Za-z0-9]{2,5}$", part):
                    out[Path(part.replace("\\", "/")).name.upper()] = (status, note)
                else:  # a note around a name, like "IMG_8842.MOV (close or long holds)"
                    for tok in re.findall(r"[A-Za-z0-9_][A-Za-z0-9_.-]*\.[A-Za-z0-9]{2,5}\b", part):
                        out[tok.upper()] = (status, note)
    return out


def safe_label(name, what="name"):
    """A render or folder name: letters, digits, spaces and . _ - ( ) only."""
    n = str(name).strip()
    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9 ._()-]{0,99}$", n) or n.endswith("."):
        fail(f"bad {what} {name!r}: use letters, digits, spaces and . _ - ( ), start with a letter or digit, "
             "at most 100 characters")
    return n
