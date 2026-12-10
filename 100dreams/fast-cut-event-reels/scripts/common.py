r"""Shared helpers for the Fast-Cut Event Reels scripts: where ffmpeg and the font are, safe folders and file names
from a cut JSON, the strict cut check, the consent and do-not-use lists. Standard library only (Pillow for the photo
size check).

A cut JSON may come from someone else, so everything it names is checked before anything reads it:
  - folders (media_dir, overlay_dir, audio "dir", music "dir") are checked as text first: no network path in any
    spelling (\\host, //host, \/host, /\host, \\?\UNC\host), no address (x://), no ':' other than a drive
    letter, no Windows device name. Links are followed one by one without opening anything, and a link to another computer is refused.
    By default a folder must lie under the cut file's folder or be the kit's own sounds, overlays or fonts folder;
    reel.py --allow-absolute accepts any local folder, for your own trusted cuts;
  - a file name is relative to its folder, may hold sub folders written with / , and must not hold "..", ":", a
    leading slash or a device name; after following links it must still lie inside its folder; its extension must
    fit its use;
  - the schema is strict: an unknown key anywhere is an error, every number is a real, finite number in a range,
    and the sizes are capped (30 s, 10 s per shot, 10 light leaks, 20 blur boxes, crops of 20000 pixels), so nothing
    but a number reaches an ffmpeg filter and no cut can exhaust memory;
  - ffmpeg reads media with -protocol_whitelist file and a list of media demuxers only (no playlists, no concat).
No script here uses a shell, writes HTML or opens a network connection.
"""
import csv
import json
import math
import os
import re
import sys
from pathlib import Path, PureWindowsPath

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


# ---------------------------------------------------------------- ffmpeg inputs: local files only, media demuxers only
# A "video" that is really a playlist or a concat list could make ffmpeg read other files or addresses. Every ffmpeg
# input of a media file gets these options; our own raw frames come through stdin (fd / pipe).
MEDIA_FORMATS = "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi,mpegts,wav,mp3,aac,flac,ogg,aiff"
FFMPEG_FILE_IN = ["-protocol_whitelist", "file", "-format_whitelist", MEDIA_FORMATS]
FFMPEG_PIPE_IN = ["-protocol_whitelist", "fd,pipe"]

# ---------------------------------------------------------------- limits (errors, not warnings)
MAX_DURATION = 30.0       # seconds; the grids are 16 and 18 s
MAX_SHOT = 10.0           # seconds per shot
MAX_SHOTS = 200
MAX_LEAKS = 10
MAX_BLURS = 20            # boxes per photo
MAX_CROP = 20000          # crop width and height, pixels
MAX_COORD = 100000        # crop x, y and blur coordinates, pixels
MAX_TEXTS = 40
MAX_SFX = 200
MAX_NOTE = 500            # characters in a note or annotation
MAX_PHOTO_PIXELS = 120_000_000
CROP_SLACK = 0.05         # a crop may pass the photo's edge by 5 percent at most (the edge shows black)

DEVICE_RE = re.compile(r"^(CON|PRN|AUX|NUL|COM[0-9\u00b9\u00b2\u00b3]|LPT[0-9\u00b9\u00b2\u00b3]|CONIN\$|CONOUT\$)"
                       r"[ .]*(\..*)?$", re.I)


def is_device_name(part):
    """True for Windows device names (CON, NUL, COM1 ...), with or without an extension or trailing dots/spaces."""
    return bool(DEVICE_RE.match(str(part).strip()))


# ---------------------------------------------------------------- safe folders and file names
def guard_local(value, what):
    """Text checks on a folder or path, before any file system call: a local path only. Refuses network paths in
    every spelling (\\\\host, //host, \\/host, /\\host, \\\\?\\UNC\\...), addresses (x://), any ':' other than a
    leading drive letter, control characters and Windows device names in any part."""
    if not isinstance(value, str) or not value.strip():
        fail(f"{what}: must be a folder name (text)")
    v = value.strip()
    if len(v) > 400 or any(ord(c) < 32 for c in v):
        fail(f"{what}: too long or holds control characters")
    w = v.replace("/", "\\")
    if w.startswith("\\\\") or "://" in v or PureWindowsPath(v).drive.startswith(("\\", "/")):
        fail(f"{what}: {v!r} is a network path or an address; use a folder on this computer")
    if ":" in v and not (re.match(r"^[A-Za-z]:[\\/]", v) and ":" not in v[2:]):
        fail(f"{what}: {v!r} holds ':' (only a drive letter like C:/ may); write a full path or one relative to the cut")
    for part in re.split(r"[\\/]", v):
        if is_device_name(part):
            fail(f"{what}: {v!r} uses a reserved Windows device name ({part})")
    return v


def _is_link(p):
    try:
        return os.path.islink(p) or (hasattr(os.path, "isjunction") and os.path.isjunction(p))
    except (OSError, ValueError):
        return False


def _remote(target):
    """True when a link target points at another computer."""
    t = str(target).replace("/", "\\")
    if t.upper().startswith(("\\\\?\\UNC\\", "\\??\\UNC\\")):
        return True
    if t.startswith(("\\\\?\\", "\\??\\", "\\\\.\\")):
        return False  # a local device path such as \\?\C:\folder
    return t.startswith("\\\\") or "://" in t


def safe_realpath(path, what):
    """Follow links one by one without opening anything, and refuse a link that points to another computer.
    (os.path.realpath would open the final path, which for a network target means a network connection.)"""
    p = os.path.abspath(str(path))
    parts = list(Path(p).parts)
    cur, rest, hops = parts[0], parts[1:], 0
    while rest:
        nxt = os.path.join(cur, rest.pop(0))
        if _is_link(nxt):
            hops += 1
            if hops > 40:
                fail(f"{what}: too many links in {path}")
            try:
                t = os.readlink(nxt)
            except OSError:
                cur = nxt
                continue
            if _remote(t):
                fail(f"{what}: {nxt} is a link to another computer ({t}); refused")
            for prefix in ("\\\\?\\", "\\??\\"):
                if t.startswith(prefix):
                    t = t[len(prefix):]
            target = os.path.abspath(t if os.path.isabs(t) else os.path.join(cur, t))
            tparts = list(Path(target).parts)
            cur, rest = tparts[0], tparts[1:] + rest
        else:
            cur = nxt
    return Path(os.path.normpath(cur))


def _inside(p, root):
    try:
        Path(os.path.normcase(str(p))).relative_to(os.path.normcase(str(root)))
        return True
    except ValueError:
        return False


def kit_folders():
    return [safe_realpath(d, "kit folder") for d in (SOUNDS_DIR, OVERLAYS_DIR, FONT_DIR)]


def resolve_dir(value, base, what, allow_absolute=False):
    """A folder named in a cut, as a checked local path. By default it must lie under the cut file's folder or be the
    kit's own sounds, overlays or fonts folder; allow_absolute (reel.py --allow-absolute) accepts any local folder,
    for your own trusted cuts."""
    v = guard_local(value, what)
    base_real = safe_realpath(base, "the cut's folder")
    cand = safe_realpath(os.path.join(str(base), v) if not os.path.isabs(v) else v, what)
    if not allow_absolute and not (_inside(cand, base_real) or any(_inside(cand, k) for k in kit_folders())):
        fail(f"{what}: {v!r} is outside the cut file's folder and the kit's sounds, overlays and fonts folders. "
             "Keep the media next to the cut, or, for your own cut, add --allow-absolute")
    return cand


def resolve_out(value, what="--out"):
    """An output folder given on the command line: local, no device names."""
    return safe_realpath(guard_local(value, what), what)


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
    if any(is_device_name(p) for p in parts):
        fail(f"{what}: {name!r} uses a reserved Windows device name")
    return n


def resolve_file(folder, name, exts, what):
    """The checked path of a file named in a cut. It must have one of exts and lie inside folder (links followed)."""
    n = check_name(name, what)
    if Path(n).suffix.lower() not in exts:
        fail(f"{what}: {name!r} has the wrong kind of file name (allowed: {', '.join(sorted(exts))})")
    root = safe_realpath(folder, what)
    p = safe_realpath(root / n, what)
    if not _inside(p, root):
        fail(f"{what}: {name!r} points outside its folder {root}")
    return p


# ---------------------------------------------------------------- the cut JSON
KEYS = {
    "cut": {"fps", "duration", "accent", "media_dir", "overlay_dir", "shots", "leaks", "audio", "texts", "story",
            "template", "note"},
    "story": {"type", "anchor", "payoff", "note", "sentence"},
    "shot": {"t", "d", "file", "in", "speed", "zoom", "ax", "ay", "punch", "whip", "trans", "rgb", "flash", "photo",
             "crop", "blur", "kb", "tri", "when", "where", "who", "shows", "contrast", "note"},
    "band": {"file", "in", "cy", "note"},
    "leak": {"t", "file", "note"},
    "audio": {"dir", "music", "sfx", "note"},
    "music": {"dir", "file", "in", "gain_db", "fade_in", "fade_out", "note"},
    "sfx": {"file", "t", "in", "d", "gain_db", "fade_in", "fade_out", "why", "note"},
    "title": {"t", "d", "lines", "kicker", "size", "ksize", "cy", "fast", "slam", "hold_end", "nobar", "pill",
              "proof", "proof_on_screen", "when", "source", "override", "note"},
}
NOTE_KEYS = {"note", "when", "where", "who", "shows", "why", "source", "override", "type", "anchor", "payoff", "sentence"}
MUSIC_MIX_KEYS = ("file", "in", "gain_db", "fade_in", "fade_out")       # what mix_audio.py takes from the cut
SFX_MIX_KEYS = ("file", "t", "in", "d", "gain_db", "fade_in", "fade_out")


def load_cut(path):
    p = Path(path)
    if p.suffix.lower() != ".json" or not p.is_file():
        fail(f"{path}: not a .json file")
    if p.stat().st_size > MAX_CUT_BYTES:
        fail(f"{path}: larger than {MAX_CUT_BYTES:,} bytes; a cut file is a few kilobytes")
    try:
        cfg = json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, RecursionError, OverflowError) as e:  # bad JSON, bad UTF-8, too deep, huge numbers
        fail(f"{path}: not a valid cut file ({e.__class__.__name__}: {str(e)[:120]})")
    if not isinstance(cfg, dict):
        fail(f"{path}: must hold one JSON object")
    return cfg


def _number(v):
    return (not isinstance(v, bool) and isinstance(v, (int, float)) and abs(v) < 1e12 and math.isfinite(v))


def _num(errs, obj, key, where, lo=None, hi=None, required=False):
    if key not in obj:
        if required:
            errs.append(f"{where}: \"{key}\" is missing")
        return
    v = obj[key]
    if not _number(v):
        errs.append(f"{where}: \"{key}\" must be a number, not {str(v)[:60]!r}")
    elif (lo is not None and v < lo) or (hi is not None and v > hi):
        errs.append(f"{where}: \"{key}\" is {v}, allowed {lo} to {hi}")


def _flag(errs, obj, key, where):
    if key in obj and not isinstance(obj[key], bool):
        errs.append(f"{where}: \"{key}\" must be true or false")


def _text(errs, v, where, maxlen=40):
    if not isinstance(v, str):
        errs.append(f"{where}: must be text")
    elif len(v) > maxlen or any(ord(c) < 32 for c in v):
        errs.append(f"{where}: {v[:60]!r} is longer than {maxlen} characters or holds control characters")


def _file(errs, obj, key, where):
    try:
        check_name(obj.get(key), f"{where} \"{key}\"")
    except SystemExit as e:
        errs.append(str(e))


def _keys(errs, obj, kind, where):
    """Strict schema: every key must be known; notes must be short text, flags true or false."""
    for k in obj:
        if k not in KEYS[kind]:
            errs.append(f"{where}: unknown key \"{str(k)[:40]}\" (allowed: {', '.join(sorted(KEYS[kind]))})")
        elif k in NOTE_KEYS and k not in ("override",):
            _text(errs, obj[k], f"{where} \"{k}\"", MAX_NOTE)
    if kind == "title" and "override" in obj:
        _text(errs, obj["override"], f"{where} \"override\"", MAX_NOTE)


def schema_errors(cfg):
    """Every problem with the shape of a cut, as a list of messages (empty when the cut is fine)."""
    E = []
    _keys(E, cfg, "cut", "cut")
    if "fps" in cfg and (not _number(cfg["fps"]) or cfg["fps"] != 30):
        E.append(f"fps is {str(cfg['fps'])[:20]!r}; the renderer works at 30 fps only")
    _num(E, cfg, "duration", "cut", 1, MAX_DURATION, required=True)
    dur = cfg["duration"] if _number(cfg.get("duration")) and cfg["duration"] <= MAX_DURATION else MAX_DURATION
    if not isinstance(cfg.get("media_dir"), str):
        E.append('cut: "media_dir" (the folder with your clips and photos) is missing')
    if "overlay_dir" in cfg and not isinstance(cfg["overlay_dir"], str):
        E.append('cut: "overlay_dir" must be a folder name')
    _flag(E, cfg, "template", "cut")
    if "accent" in cfg:
        a = cfg["accent"]
        if not (isinstance(a, list) and len(a) == 3 and all(isinstance(x, int) and not isinstance(x, bool)
                                                            and 0 <= x <= 255 for x in a)):
            E.append('cut: "accent" must be three whole numbers 0 to 255, like [255, 210, 63]')
    story = cfg.get("story")
    if story is not None:
        if isinstance(story, dict):
            _keys(E, story, "story", "story")
        else:
            E.append('cut: "story" must be an object')
    shots = cfg.get("shots")
    if not isinstance(shots, list) or not shots or len(shots) > MAX_SHOTS:
        E.append(f'cut: "shots" must be a list of 1 to {MAX_SHOTS} shots')
        shots = []
    for i, s in enumerate(shots):
        w = f"shot {i}"
        if not isinstance(s, dict):
            E.append(f"{w}: must be an object")
            continue
        _keys(E, s, "shot", w)
        _num(E, s, "t", w, 0, dur, required=True)
        _num(E, s, "d", w, 0.01, MAX_SHOT, required=True)
        _flag(E, s, "contrast", w)
        if "tri" in s:
            bands = s["tri"]
            if not (isinstance(bands, list) and len(bands) == 3 and all(isinstance(b, dict) for b in bands)):
                E.append(f'{w}: "tri" must be a list of three bands ({{"file", "in", "cy"}})')
                continue
            for j, b in enumerate(bands):
                _keys(E, b, "band", f"{w} band {j}")
                _file(E, b, "file", f"{w} band {j}")
                _num(E, b, "in", f"{w} band {j}", 0, 36000, required=True)
                _num(E, b, "cy", f"{w} band {j}", 0, 1, required=True)
            continue
        _file(E, s, "file", w)
        _flag(E, s, "photo", w)
        if s.get("photo"):
            c = s.get("crop")
            if not (isinstance(c, list) and len(c) == 4 and all(isinstance(x, int) and not isinstance(x, bool)
                                                                for x in c)
                    and 0 <= c[0] <= MAX_COORD and 0 <= c[1] <= MAX_COORD
                    and 0 < c[2] <= MAX_CROP and 0 < c[3] <= MAX_CROP):
                E.append(f'{w}: a photo needs "crop": [x, y, width, height] in whole pixels of the photo '
                         f'(x and y 0 to {MAX_COORD}, width and height 1 to {MAX_CROP})')
            blur = s.get("blur") or []
            if not isinstance(blur, list) or len(blur) > MAX_BLURS:
                E.append(f'{w}: "blur" must be a list of at most {MAX_BLURS} boxes')
                blur = []
            for b in blur:
                if not (isinstance(b, list) and len(b) == 4 and all(_number(x) and 0 <= x <= MAX_COORD for x in b)
                        and b[2] > b[0] and b[3] > b[1]):
                    E.append(f'{w}: each "blur" box is [x0, y0, x1, y1] in pixels of the photo (0 to {MAX_COORD}), '
                             'x1 > x0, y1 > y0')
            if s.get("kb", "in") not in ("in", "out", "up", "down"):
                E.append(f'{w}: "kb" must be in, out, up or down')
        else:
            _num(E, s, "in", w, 0, 36000, required=True)
            for k in ("crop", "blur", "kb"):
                if k in s:
                    E.append(f'{w}: "{k}" is only for photos ("photo": true)')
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
    if not isinstance(leaks, list) or len(leaks) > MAX_LEAKS:
        E.append(f'cut: "leaks" must be a list of at most {MAX_LEAKS}')
        leaks = []
    if leaks and not isinstance(cfg.get("overlay_dir"), str):
        E.append('cut: "overlay_dir" (the folder with the light leaks) is missing')
    for i, l in enumerate(leaks):
        if not isinstance(l, dict):
            E.append(f"leak {i}: must be an object")
            continue
        _keys(E, l, "leak", f"leak {i}")
        _num(E, l, "t", f"leak {i}", 0, dur, required=True)
        _file(E, l, "file", f"leak {i}")
    a = cfg.get("audio")
    if a is not None:
        if not isinstance(a, dict):
            E.append('cut: "audio" must be an object')
        else:
            _keys(E, a, "audio", "audio")
            if not isinstance(a.get("dir"), str):
                E.append('audio: "dir" (the folder with the sound effects) is missing')
            m = a.get("music")
            if not isinstance(m, dict):
                E.append('audio: "music" ({"file", "in", "gain_db"}) is missing')
            else:
                _keys(E, m, "music", "audio music")
                _file(E, m, "file", "audio music")
                _num(E, m, "in", "audio music", 0, 36000)
                _num(E, m, "gain_db", "audio music", -60, 24)
                _num(E, m, "fade_in", "audio music", 0, 60)
                _num(E, m, "fade_out", "audio music", 0, 60)
                if "dir" in m and not isinstance(m["dir"], str):
                    E.append('audio music: "dir" must be a folder name')
            sfx = a.get("sfx", [])
            if not isinstance(sfx, list) or len(sfx) > MAX_SFX:
                E.append(f'audio: "sfx" must be a list of at most {MAX_SFX} cues')
                sfx = []
            for i, x in enumerate(sfx):
                w = f"sound cue {i}"
                if not isinstance(x, dict):
                    E.append(f"{w}: must be an object")
                    continue
                _keys(E, x, "sfx", w)
                _file(E, x, "file", w)
                _num(E, x, "t", w, 0, dur, required=True)
                _num(E, x, "in", w, 0, 36000)
                _num(E, x, "d", w, 0.01, 60)
                _num(E, x, "gain_db", w, -60, 24)
                _num(E, x, "fade_in", w, 0, 60)
                _num(E, x, "fade_out", w, 0, 60)
    texts = cfg.get("texts", [])
    if not isinstance(texts, list) or len(texts) > MAX_TEXTS:
        E.append(f'cut: "texts" must be a list of at most {MAX_TEXTS} titles')
        texts = []
    for i, tx in enumerate(texts):
        w = f"title {i}"
        if not isinstance(tx, dict):
            E.append(f"{w}: must be an object")
            continue
        _keys(E, tx, "title", w)
        _num(E, tx, "t", w, 0, dur, required=True)
        _num(E, tx, "d", w, 0.03, MAX_DURATION, required=True)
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
        for k in ("fast", "hold_end", "pill", "nobar", "proof_on_screen"):
            _flag(E, tx, k, w)
        if "proof" in tx:
            p = tx["proof"]
            ps = p if isinstance(p, list) else [p]
            if len(ps) > 10 or not all(isinstance(x, int) and not isinstance(x, bool) and 0 <= x < MAX_SHOTS
                                       for x in ps):
                E.append(f'{w}: "proof" must be a shot number, or a list of at most 10')
    return E


def cut_dirs(cfg, cut_path, allow_absolute=False):
    """The folders a cut names, checked and resolved (relative ones against the cut file's folder)."""
    base = Path(os.path.abspath(cut_path)).parent
    d = {"media": resolve_dir(cfg["media_dir"], base, "media_dir", allow_absolute)}
    if cfg.get("overlay_dir") is not None:
        d["overlay"] = resolve_dir(cfg["overlay_dir"], base, "overlay_dir", allow_absolute)
    a = cfg.get("audio")
    if isinstance(a, dict):
        d["sfx"] = resolve_dir(a["dir"], base, "audio dir", allow_absolute)
        m = a.get("music") or {}
        d["music"] = resolve_dir(m["dir"], base, "music dir", allow_absolute) if m.get("dir") else d["sfx"]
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


def photo_size(path):
    """(width, height) of a photo as it stands upright, read from its header (the pixels are not loaded)."""
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = MAX_PHOTO_PIXELS
    with Image.open(path) as im:
        w, h = im.size
        if w * h > MAX_PHOTO_PIXELS:
            fail(f"{path}: {w} x {h} pixels is larger than {MAX_PHOTO_PIXELS:,}")
        try:
            orient = im.getexif().get(0x0112, 1)
        except Exception:
            orient = 1
    return (h, w) if orient in (5, 6, 7, 8) else (w, h)


def crop_problem(crop, size):
    """None, or the reason a crop does not fit its photo (it may pass the edge by CROP_SLACK at most)."""
    x, y, w, h = crop
    pw, ph = size
    if x + w > pw * (1 + CROP_SLACK) or y + h > ph * (1 + CROP_SLACK):
        return f"crop [{x}, {y}, {w}, {h}] is larger than the photo ({pw} x {ph} upright)"
    return None


def open_cut(cut_path, allow_absolute=False):
    """Load and check a cut for rendering: stops on any problem. Returns (cfg, dirs)."""
    cfg = load_cut(cut_path)
    errs = schema_errors(cfg)
    if errs:
        fail(f"{cut_path}: the cut has errors:\n  " + "\n  ".join(errs))
    cfg.setdefault("leaks", [])
    cfg.setdefault("texts", [])
    dirs = cut_dirs(cfg, cut_path, allow_absolute)
    for kind, name, exts, where in cut_files(cfg):
        resolve_file(dirs[kind], name, exts, where)
    for i, s in enumerate(cfg["shots"]):
        if s.get("photo"):
            p = resolve_file(dirs["media"], s["file"], IMAGE_EXT, f"shot {i}")
            if p.is_file():
                try:
                    why = crop_problem(s["crop"], photo_size(p))
                except SystemExit:
                    raise
                except Exception as e:
                    fail(f"shot {i}: {s['file']} cannot be opened as a picture ({e.__class__.__name__})")
                if why:
                    fail(f"shot {i}: {why}")
    return cfg, dirs


# ---------------------------------------------------------------- consent and do-not-use lists (next to the cut)
MAX_CELL = 200
MAX_ROWS = 5000
RANGE_RE = re.compile(r"^\s*([^,\d]{0,80}?)(\d{1,9})(\.\w{1,8})\s+to\s+([^,\d]{0,80}?)(\d{1,9})(\.\w{1,8})\s*$", re.I)
TOKEN_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_-]{0,80}(?:\.[A-Za-z0-9_-]{1,40}){0,3}\.[A-Za-z0-9]{2,5}\b")


def read_list(path):
    """{FILE NAME (upper case): (status, note)} from a consent.csv or do-not-use.csv. A row's "file" (or "files")
    cell holds one name (IMG_8842.MOV), a range (IMG_8821.JPG to IMG_8825.JPG), or several of them separated by
    commas. Missing list: empty. Cells longer than 200 characters are skipped, and at most 5000 rows are read."""
    out = {}
    p = Path(path)
    if not p.is_file():
        return out
    csv.field_size_limit(4096)
    with p.open(encoding="utf-8-sig", errors="replace", newline="") as f:
        try:
            for n_row, row in enumerate(csv.DictReader(f)):
                if n_row >= MAX_ROWS:
                    print(f"note: {p.name}: only the first {MAX_ROWS} rows were read", file=sys.stderr)
                    break
                cell = (row.get("file") or row.get("files") or "").strip()
                if len(cell) > MAX_CELL:
                    continue
                status = (row.get("status") or "").strip().lower()[:20]
                note = (row.get("note") or row.get("reason") or "").strip()[:MAX_CELL]
                for part in (x.strip() for x in cell.split(",")):
                    if not part:
                        continue
                    m = RANGE_RE.match(part)
                    if m and m.group(1).upper() == m.group(4).upper() and m.group(3).upper() == m.group(6).upper():
                        a, b, width = int(m.group(2)), int(m.group(5)), len(m.group(2))
                        if abs(b - a) > 10000:
                            continue
                        for k in range(min(a, b), max(a, b) + 1):
                            out[f"{m.group(1)}{k:0{width}d}{m.group(3)}".upper()] = (status, note)
                    elif re.search(r"\.[A-Za-z0-9]{2,5}$", part):
                        out[Path(part.replace("\\", "/")).name.upper()] = (status, note)
                    else:  # a note around a name, like "IMG_8842.MOV (close or long holds)"
                        for tok in TOKEN_RE.findall(part):
                            out[tok.upper()] = (status, note)
        except csv.Error as e:
            fail(f"{p}: not a readable CSV list ({e})")
    return out


def safe_label(name, what="name"):
    """A render or folder name: letters, digits, spaces and . _ - ( ) only, and no Windows device name."""
    n = str(name).strip()
    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9 ._()-]{0,99}$", n) or n.endswith("."):
        fail(f"bad {what} {name!r}: use letters, digits, spaces and . _ - ( ), start with a letter or digit, "
             "at most 100 characters")
    if is_device_name(n):
        fail(f"bad {what} {name!r}: a reserved Windows device name (CON, NUL, COM1 ...)")
    return n
