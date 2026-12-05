"""Shared helpers for the photoreal story ad scripts: project paths, keys from the environment or a local .env,
time anchors ("line:5-0.05", "word:11:3", "shot:s04", "ev:QOUT+0.16"), index.html patching, tool lookup and
never-overwrite file names. Standard library only (numpy is imported where it is needed).

A project is a folder with ad.json (script, voices, pauses, shots, events, captions) and usually sound.json.
The HyperFrames page lives in <project>/page/. The template folder is both at once (index.html next to ad.json),
so every script also accepts a folder that holds index.html and ad.json together.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL_ROOT / "template"
HF_VERSION = "0.8.155"


# ---------------------------------------------------------------- paths
class Project:
    def __init__(self, folder):
        self.root = Path(folder).resolve()
        if not (self.root / "ad.json").exists():
            raise SystemExit(f"no ad.json in {self.root} (make a project with scripts/new_ad.py)")
        self.page = self.root / "page" if (self.root / "page" / "index.html").exists() else self.root
        if not (self.page / "index.html").exists():
            raise SystemExit(f"no page: expected {self.root / 'page' / 'index.html'} or {self.root / 'index.html'}")
        self.assets = self.page / "assets"
        self.ad_path = self.root / "ad.json"
        self.sound_path = self.root / "sound.json"
        self.timing_path = self.root / "timing.json"
        self.events_path = self.root / "events.json"
        self.words_path = self.root / "words_whisper.json"
        self.takes = self.root / "takes"
        self.render = self.root / "render"

    def ad(self):
        return load_json(self.ad_path)

    def timing(self):
        if not self.timing_path.exists():
            raise SystemExit("no timing.json yet: run scripts/assemble.py first")
        return load_json(self.timing_path)

    def events(self):
        if not self.events_path.exists():
            raise SystemExit("no events.json yet: run scripts/events.py first")
        return load_json(self.events_path)

    def index_html(self):
        return (self.page / "index.html").read_text(encoding="utf-8")

    def audio_src(self, audio_id):
        m = re.search(r'<audio id="%s" src="([^"]+)"' % re.escape(audio_id), self.index_html())
        return (self.page / m.group(1)) if m else None


def load_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def write_json(p, data, indent=1):
    Path(p).write_text(json.dumps(data, indent=indent, ensure_ascii=False), encoding="utf-8")


def next_free(path):
    """path if it does not exist yet, else path-v2, path-v3 ... (never overwrite)."""
    path = Path(path)
    if not path.exists():
        return path
    k = 2
    while True:
        cand = path.with_name(f"{path.stem}-v{k}{path.suffix}")
        if not cand.exists():
            return cand
        k += 1


def patch_index(page, voice_src=None, sfx_src=None, duration=None):
    """Point the page at new audio files and set the composition length (root and both audio tags)."""
    f = Path(page) / "index.html"
    html = f.read_text(encoding="utf-8")
    if voice_src:
        html = re.sub(r'(<audio id="voice" src=")[^"]+(")', r"\g<1>" + voice_src + r"\g<2>", html)
    if sfx_src:
        html = re.sub(r'(<audio id="sfx" src=")[^"]+(")', r"\g<1>" + sfx_src + r"\g<2>", html)
    if duration is not None:
        d = f"{float(duration):g}"
        html = re.sub(r'(data-composition-id="[^"]+" data-start="0" data-duration=")[^"]+(")', r"\g<1>" + d + r"\g<2>", html)
        html = re.sub(r'(<audio id="(?:voice|sfx)" src="[^"]+" data-start="0" data-duration=")[^"]+(")', r"\g<1>" + d + r"\g<2>", html)
    f.write_text(html, encoding="utf-8")


# ---------------------------------------------------------------- keys
def _env_files():
    seen, out = set(), []
    for d in (Path.cwd(), SKILL_ROOT):
        p = (d / ".env").resolve()
        if p not in seen and p.exists():
            seen.add(p); out.append(p)
    return out


def get_key(name, required=True, extra_dirs=()):
    """A key from the environment, else from a .env in the current folder, a project folder or the skill folder.
    The value is never printed."""
    v = os.environ.get(name, "").strip()
    if v:
        return v
    files = _env_files() + [Path(d) / ".env" for d in extra_dirs if (Path(d) / ".env").exists()]
    for f in files:
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, val = line.partition("=")
            if k.strip() == name and val.strip():
                return val.strip().strip('"').strip("'")
    if required:
        raise SystemExit(f"{name} is not set. Put it in your environment or in a .env file (see .env.example).")
    return None


# ---------------------------------------------------------------- tools
def ffmpeg():
    return os.environ.get("FFMPEG") or shutil.which("ffmpeg") or sys.exit("ffmpeg not found: install it or set FFMPEG")


def ffprobe():
    return os.environ.get("FFPROBE") or shutil.which("ffprobe") or sys.exit("ffprobe not found: install it or set FFPROBE")


def hyperframes_cmd():
    """The pinned HyperFrames CLI. --no-install: it never pulls a package on its own (fetch it once yourself with
    `npx hyperframes@0.8.155 --version`). Override with HYPERFRAMES_CMD."""
    return os.environ.get("HYPERFRAMES_CMD") or f"npx --no-install hyperframes@{HF_VERSION}"


def low_priority():
    """subprocess keyword arguments that start a child at below-normal priority."""
    if os.name == "nt":
        return {"creationflags": 0x00004000}          # BELOW_NORMAL_PRIORITY_CLASS
    return {"preexec_fn": lambda: os.nice(10)}


def run_shell(cmd, cwd, log=None):
    """Run a command line through the system shell (npx needs one on Windows) at low priority."""
    return subprocess.run(cmd, shell=True, cwd=cwd, stdout=log, stderr=subprocess.STDOUT if log else None, **low_priority())


def safe_name(s):
    """argparse type for values that end up in a shell command line (tags, names, quality): letters, digits, dot,
    dash and underscore only, so nothing typed on the command line can change the command."""
    import argparse, re
    if not re.fullmatch(r"[A-Za-z0-9._-]+", s or ""):
        raise argparse.ArgumentTypeError(f"use letters, digits, '.', '-' or '_' only: {s!r}")
    return s


# ---------------------------------------------------------------- text
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen " \
       "seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def num_words(n):
    n = int(n)
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000:
        return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + num_words(n % 100))
    if n < 1_000_000:
        return num_words(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + num_words(n % 1000))
    return str(n)


def normalize(s):
    """Words for a read-back comparison: lower case, numbers and % spelled out, hyphens split, punctuation dropped."""
    s = s.lower().replace("a.i.", "ai").replace("%", " percent").replace("-", " ").replace("’", "'")
    s = re.sub(r"(\d),(\d)", r"\1\2", s)
    s = re.sub(r"\d+", lambda m: " " + num_words(m.group(0)) + " ", s)
    return re.sub(r"[^a-z' ]", " ", s).split()


def syllables(text):
    """Rough English syllable count (vowel groups, silent e, -le), numbers spelled out first."""
    total = 0
    for w in normalize(text):
        w = w.strip("'")
        if not w:
            continue
        groups = re.findall(r"[aeiouy]+", w)
        n = len(groups)
        if w.endswith("e") and not w.endswith(("le", "ee", "ye")) and n > 1:
            n -= 1
        if w.endswith(("ed",)) and not w.endswith(("ted", "ded")) and n > 1:
            n -= 1
        total += max(1, n)
    return total


def words_of(text):
    return text.split()


# ---------------------------------------------------------------- time anchors
_ANCHOR = re.compile(r"^\s*(?P<base>.*?)(?P<off>[+-]\d*\.\d+)?\s*$")


class Anchors:
    """Resolve anchor expressions to seconds.
      12.5                  absolute seconds
      "D"                   the ad's full length
      "line:5" / "end:5"    start / end of spoken line 5
      "word:11:3"           start of word 3 (0-based) of line 11
      "words:2"             list: every word start of line 2      "words:11:8:14" a slice
      "shot:s04"            start of shot s04
      "ev:QOUT" "ev:TW1[3]" "ev:PW[-1]"   an event already resolved (an item of a list event)
      any of these + or - an offset WITH a decimal point: "line:5-0.05", "shot:s11+0.48"
      {"min": [a, b]} / {"max": [a, b]}     the earlier / later of several anchors
      [a, b, ...]           a list of anchors
    """

    def __init__(self, timing, words=None, shots=None, events=None):
        self.T = timing
        self.D = float(timing["duration"])
        self.s = {int(l["n"]): float(l["start"]) for l in timing["lines"]}
        self.e = {int(l["n"]): float(l["end"]) for l in timing["lines"]}
        self.W = {int(k): v for k, v in (words or {}).items()}
        self.SH = shots if shots is not None else {}
        self.EV = events if events is not None else {}

    def __call__(self, x):
        if isinstance(x, (int, float)):
            return float(x)
        if isinstance(x, list):
            out = []
            for it in x:
                v = self(it)
                out.extend(v if isinstance(v, list) else [v])
            return out
        if isinstance(x, dict):
            if "min" in x:
                return min(self(v) for v in x["min"])
            if "max" in x:
                return max(self(v) for v in x["max"])
            raise ValueError(f"unknown anchor object {x}")
        m = _ANCHOR.match(str(x))
        base, off = m.group("base"), float(m.group("off") or 0.0)
        v = self._base(base)
        if isinstance(v, list):
            return [round(a + off, 3) for a in v]
        return round(v + off, 3)

    def _base(self, b):
        if b == "D":
            return self.D
        if b.startswith("line:"):
            return self.s[int(b[5:])]
        if b.startswith("end:"):
            return self.e[int(b[4:])]
        if b.startswith("words:"):
            parts = [int(p) for p in b[6:].split(":")]
            ws = self.W[parts[0]]
            return list(ws[parts[1]:parts[2]] if len(parts) == 3 else ws)
        if b.startswith("word:"):
            n, k = (int(p) for p in b[5:].split(":"))
            return self.W[n][k]
        if b.startswith("shot:"):
            key = b[5:]
            if key not in self.SH:
                raise KeyError(f"unknown shot '{key}' in anchor '{b}'")
            return self.SH[key]
        if b.startswith("ev:"):
            mm = re.match(r"^ev:([A-Za-z0-9_]+)(?:\[(-?\d+)\])?$", b)
            if not mm:
                raise ValueError(f"bad event anchor '{b}'")
            v = self.EV[mm.group(1)]
            return v[int(mm.group(2))] if mm.group(2) is not None else v
        raise ValueError(f"unknown anchor '{b}' (offsets need a decimal point, e.g. -0.05)")
