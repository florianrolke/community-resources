r"""Shared helpers for the Talk Clip Shorts scripts: where ffmpeg, ffprobe and the font are, safe paths from a spec
file, safe output names, and a few ffmpeg and ffprobe calls. Standard library, plus Pillow for the frame size.

A spec file may come from someone else, so every path it names is checked before anything reads it:
  - checked as text first: no network path in any spelling (\\host, //host, \/host, /\host, \\?\UNC\host), no
    address (x://), no ':' other than a drive letter, no Windows device name (CON, NUL, COM1 ...);
  - links are followed one by one without opening anything, and a link to another computer is refused;
  - by default a path must lie under the spec file's own folder; --allow-absolute accepts any local path, for your
    own specs only.
ffmpeg reads media with -protocol_whitelist file and a list of media demuxers only (no playlists, no concat lists),
and is always started without a shell. No script in this kit opens a network connection, except that faster-whisper
downloads its speech model the first time you transcribe (see README).
"""
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path, PureWindowsPath

KIT_ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = KIT_ROOT / "fonts"

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".mts", ".m2ts"}
FONT_NAMES = ["Barlow-SemiBold.ttf"]
FALLBACK_FONTS = ["Barlow-Bold.ttf", "bahnschrift.ttf", "arialbd.ttf", "segoeuib.ttf", "Arial Bold.ttf",
                  "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "FreeSansBold.ttf"]

MEDIA_FORMATS = "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi,mpegts,wav,mp3,aac,flac,ogg,aiff"
FFMPEG_FILE_IN = ["-protocol_whitelist", "file", "-format_whitelist", MEDIA_FORMATS]

DEVICE_RE = re.compile(r"^(CON|PRN|AUX|NUL|COM[0-9\u00b9\u00b2\u00b3]|LPT[0-9\u00b9\u00b2\u00b3]|CONIN\$|CONOUT\$)"
                       r"[ .]*(\..*)?$", re.I)


def fail(msg):
    raise SystemExit("STOP: " + msg)


# ---------------------------------------------------------------- programs and the font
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


_TOOLS = {}


def tool(name):
    """ffmpeg or ffprobe: the environment variable FFMPEG / FFPROBE (a full path), else the PATH."""
    if name in _TOOLS:
        return _TOOLS[name]
    v = os.environ.get(name.upper(), "").strip().strip('"')
    if v:
        if not (os.path.isabs(v) and os.path.isfile(v)):
            fail(f"{name.upper()} is set to {v!r}, which is not the full path of a file")
        p = v
    else:
        p = _on_path(name)
        if not p:
            fail(f"{name} was not found. Install ffmpeg (Windows: winget install Gyan.FFmpeg; macOS: brew install "
                 f"ffmpeg; Linux: your package manager) so that {name} is on your PATH, or set {name.upper()} to "
                 "its full path.")
    _TOOLS[name] = p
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


def find_font(explicit=None):
    """The font for every text: --font (a font file), else TALK_FONT, else Barlow-SemiBold.ttf in the kit's fonts
    folder, else Barlow installed on the system, else a bold system font (the look then differs a little)."""
    v = explicit or os.environ.get("TALK_FONT", "").strip().strip('"')
    if v:
        if not os.path.isfile(v) or Path(v).suffix.lower() not in (".ttf", ".otf"):
            fail(f"font {v!r} is not a .ttf or .otf file")
        return v
    p = _find_in([str(FONT_DIR)], FONT_NAMES, False) or _find_in(_font_dirs(), FONT_NAMES, os.name != "nt")
    if p:
        return p
    p = _find_in(_font_dirs(), FALLBACK_FONTS, os.name != "nt")
    if not p:
        fail(f"no font found. Download Barlow (https://fonts.google.com/specimen/Barlow) and put "
             f"Barlow-SemiBold.ttf into {FONT_DIR}, or pass --font <file.ttf>")
    print(f"note: Barlow-SemiBold.ttf not found, using {os.path.basename(p)}. For the example's look put it into "
          f"{FONT_DIR}.", file=sys.stderr)
    return p


# ---------------------------------------------------------------- safe paths
def is_device_name(part):
    return bool(DEVICE_RE.match(str(part).strip()))


def guard_local(value, what):
    """Text checks on a path before any file system call: a local path only."""
    if not isinstance(value, str) or not value.strip():
        fail(f"{what}: must be a path (text)")
    v = value.strip()
    if len(v) > 400 or any(ord(c) < 32 for c in v):
        fail(f"{what}: too long or holds control characters")
    w = v.replace("/", "\\")
    if w.startswith("\\\\") or "://" in v or PureWindowsPath(v).drive.startswith(("\\", "/")):
        fail(f"{what}: {v!r} is a network path or an address; use a file on this computer")
    if ":" in v and not (re.match(r"^[A-Za-z]:[\\/]", v) and ":" not in v[2:]):
        fail(f"{what}: {v!r} holds ':' (only a drive letter like C:/ may)")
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
    t = str(target).replace("/", "\\")
    if t.upper().startswith(("\\\\?\\UNC\\", "\\??\\UNC\\")):
        return True
    if t.startswith(("\\\\?\\", "\\??\\", "\\\\.\\")):
        return False
    return t.startswith("\\\\") or "://" in t


def safe_realpath(path, what):
    """Follow links one by one without opening anything; refuse a link that points to another computer."""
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


def inside(p, root):
    try:
        Path(os.path.normcase(str(p))).relative_to(os.path.normcase(str(root)))
        return True
    except ValueError:
        return False


def resolve(value, base, what, allow_absolute=False, exts=None, must_exist=False):
    """A path named in a spec, relative to the spec's folder (base). By default it must lie under that folder."""
    v = guard_local(value, what)
    base_real = safe_realpath(base, "the spec's folder")
    cand = safe_realpath(v if os.path.isabs(v) else os.path.join(str(base), v), what)
    if not allow_absolute and not inside(cand, base_real):
        fail(f"{what}: {v!r} lies outside the spec file's folder {base_real}. Keep the files next to the spec, or, "
             "for your own spec, add --allow-absolute")
    if exts and cand.suffix.lower() not in exts:
        fail(f"{what}: {v!r} must end in one of {', '.join(sorted(exts))}")
    if must_exist and not cand.is_file():
        fail(f"{what}: {cand} does not exist")
    return cand


def cli_path(value, what, exts=None, must_exist=False):
    """A path given on the command line (your own choice): local only, no device names."""
    p = safe_realpath(guard_local(value, what), what)
    if exts and p.suffix.lower() not in exts:
        fail(f"{what}: {value!r} must end in one of {', '.join(sorted(exts))}")
    if must_exist and not p.is_file():
        fail(f"{what}: {p} does not exist")
    return p


def safe_label(name, what="name"):
    """A file name part: letters, digits, spaces and . _ - ( ) ' only, and no Windows device name."""
    n = str(name).strip()
    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9 ._()'-]{0,99}$", n) or n.endswith("."):
        fail(f"bad {what} {name!r}: use letters, digits, spaces and . _ - ( ) ', start with a letter or digit, "
             "at most 100 characters")
    if is_device_name(n):
        fail(f"bad {what} {name!r}: a reserved Windows device name (CON, NUL, COM1 ...)")
    return n


def refuse_existing(*paths):
    for p in paths:
        if os.path.exists(p):
            fail(f"refusing to overwrite {p}. Use a new version (or --tag) instead")


def number(v):
    return not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(v) and abs(v) < 1e9


# ---------------------------------------------------------------- media facts
def probe(path):
    """ffprobe facts of a local media file: duration, video size, frame rates, audio."""
    r = subprocess.run([tool("ffprobe"), "-v", "error"] + FFMPEG_FILE_IN +
                       ["-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,"
                        "sample_rate,channels:format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        fail(f"ffprobe could not read {path}: {r.stderr.strip()[:300]}")
    d = json.loads(r.stdout or "{}")
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), None)

    def rate(s):
        try:
            n, k = (int(x) for x in str(s).split("/"))
            return (n, k) if n > 0 and k > 0 else None
        except ValueError:
            return None
    return {"duration": float(d.get("format", {}).get("duration", 0) or 0),
            "video": v is not None, "audio": a is not None,
            "r_frame_rate": rate(v.get("r_frame_rate")) if v else None,
            "avg_frame_rate": rate(v.get("avg_frame_rate")) if v else None}


def frame_size(path, t=0.0):
    """Width and height of a decoded frame (after ffmpeg applies a phone's rotation tag)."""
    from io import BytesIO
    from PIL import Image
    r = subprocess.run([tool("ffmpeg"), "-nostdin", "-v", "error", "-ss", f"{max(0.0, t):.3f}"] + FFMPEG_FILE_IN +
                       ["-i", str(path), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        fail(f"could not decode a frame of {path}: {r.stderr.decode('utf-8', 'replace').strip()[:300]}")
    return Image.open(BytesIO(r.stdout)).size


def ebur128(path):
    """Integrated loudness (LUFS), loudness range (LU) and true peak (dBTP) of a file, as ffmpeg measures them."""
    r = subprocess.run([tool("ffmpeg"), "-nostdin", "-hide_banner"] + FFMPEG_FILE_IN +
                       ["-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    s = r[r.rfind("Summary:"):]
    try:
        return {"I": float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1)),
                "LRA": float(re.search(r"LRA:\s+(-?[\d.]+) LU", s).group(1)),
                "TP": float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", s).group(1).replace("-inf", "-200"))}
    except AttributeError:
        fail(f"could not measure the loudness of {path}")


def ui_font(size):
    """A font for labels on contact sheets: the kit font if present, else Pillow's default."""
    from PIL import ImageFont
    for p in (_find_in([str(FONT_DIR)], FONT_NAMES, False), _find_in(_font_dirs(), ["arial.ttf", "DejaVuSans.ttf"],
                                                                      False)):
        if p:
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                pass
    return ImageFont.load_default()
