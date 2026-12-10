"""Shared helpers for the Punchline Reels scripts: the reel folder, the command line, keys from the environment or a
local .env, tool lookup, file versions, the spoken-word normalizer and time anchors. Standard library only.

A reel is a folder with reel.json (lines, voices, pauses, stills, skit, cards, payoff, end card). The scripts add:
  stills/        your pictures, one per still id (any size; build_page.py crops them to 1152 x 2048)
  takes/         voice takes (voice_takes.py)          voice/   one WAV per line (picked takes or your own files)
  timing.json    line starts and ends (assemble.py)    words.json  word start times per line (words.py)
  events.json    every time the page and the sound use (events.py)
  page/          the HyperFrames page (build_page.py)   render/  the MP4s and checks (render.py, check.py)

Reruns: your inputs (reel.json, prompts, stills, takes, voice files) are never overwritten; a new picture or voice pick
gets a -v2 name and the newest one is used. The built files (timing.json, voice-track.wav, words.json, events.json,
sfx-track.wav, page/) are rebuilt in place on every run. Renders always get a new name.

Time anchors used in reel.json (offsets need a decimal point):
  12.5             a plain time in seconds
  "line:3"         the start of line 3          "end:3+0.40"   0.40 s after line 3 ends
  "word:3:7-0.06"  word 7 of line 3 (0-based), 0.06 s early
  "words:4:0:3"    the starts of words 0, 1, 2 of line 4 (a list; "words:4" = every word of line 4)
  "ev:wipe1+0.55"  a named event: wipe1, wipe2, wipe3 (the gold wipes), freeze, scene (this card's start)
  "+0.12"          relative to the thing it belongs to (a shot's start, a card's start)
"""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = KIT_ROOT / "template"
HF_VERSION = "0.8.155"
IMG_W, IMG_H = 1152, 2048


def load_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def write_json(p, data, indent=1):
    Path(p).write_text(json.dumps(data, indent=indent, ensure_ascii=False), encoding="utf-8")


def next_free(path):
    """path if it does not exist yet, else path-v2, path-v3 ... (never overwrite your own files)."""
    path = Path(path)
    if not path.exists():
        return path
    k = 2
    while True:
        cand = path.with_name(f"{path.stem}-v{k}{path.suffix}")
        if not cand.exists():
            return cand
        k += 1


def newest(path):
    """The newest version of a file: path-v3 over path-v2 over path. None when none exists."""
    path = Path(path)
    best, k = (path if path.exists() else None), 2
    while True:
        cand = path.with_name(f"{path.stem}-v{k}{path.suffix}")
        if cand.exists():
            best = cand
        elif k > 20:
            return best
        k += 1


# ---------------------------------------------------------------- safety: reel folders may come from someone else
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")
HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
RGB_RE = re.compile(r"^rgba?\(\s*\d{1,3}(?:\.\d+)?%?\s*(?:,\s*\d{1,3}(?:\.\d+)?%?\s*){2}(?:,\s*(?:0|1|0?\.\d+)\s*)?\)$")
VAR_RE = re.compile(r"^var\(--[a-z][a-z0-9-]{0,30}\)$")
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp")


def safe_id(value, what="id"):
    """An id that becomes part of a file name: a letter or digit first, then letters, digits, _ or -, at most 64."""
    v = str(value)
    if not ID_RE.match(v):
        raise SystemExit(f"bad id for {what}: {v!r} (use letters, digits, _ and -, starting with a letter or digit, "
                         "at most 64 characters)")
    return v


def css_color(value, what="color", allow_var=True):
    v = str(value).strip()
    if HEX_RE.match(v) or RGB_RE.match(v) or (allow_var and VAR_RE.match(v)):
        return v
    raise SystemExit(f"bad {what}: {v!r} (use #hex, rgb(...) or rgba(...) with plain numbers"
                     + (", or var(--name)" if allow_var else "") + ")")


def inside(path, roots, exts, what):
    """A file named in reel.json that the scripts will read: it must have one of `exts` and lie inside one of `roots`
    (the kit folder or the reel folder), so a shared reel cannot point at your keys or other private files."""
    p = Path(os.path.realpath(path))
    if p.suffix.lower() not in exts:
        raise SystemExit(f"bad {what}: {path} (allowed: {', '.join(exts)})")
    for r in roots:
        try:
            p.relative_to(os.path.realpath(r))
            return p
        except ValueError:
            continue
    raise SystemExit(f"bad {what}: {path} is outside the kit folder")


def check_reel(d):
    """Stop on anything in reel.json that could write outside the reel, run in the page or reach the network."""
    if not isinstance(d, dict):
        raise SystemExit("reel.json must hold one JSON object")
    if len(str(d.get("title", ""))) > 200:
        raise SystemExit("bad title: longer than 200 characters")
    for k, v in (d.get("colors") or {}).items():
        if not re.match(r"^[a-z][a-z0-9-]{0,30}$", str(k)):
            raise SystemExit(f"bad color name: {k!r}")
        css_color(v, f"color {k}", allow_var=False)
    for l in d.get("lines", []):
        safe_id(l.get("n"), "line n")
    if d.get("words") is not None and not re.match(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}\.json$", str(d["words"])):
        raise SystemExit(f"bad words file name: {d['words']!r}")
    for s in d.get("stills", []):
        safe_id(s.get("id"), "still id")
        for r in s.get("refs", []):
            safe_id(r, "still reference")

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "still":
                    safe_id(v, "still")
                elif k == "color" and v is not None:
                    css_color(v)
                elif k in ("top", "size", "left", "w", "h", "x", "n", "ls", "rise", "dur", "whip", "timecode_start") \
                        and (isinstance(v, bool) or not isinstance(v, (int, float))):
                    raise SystemExit(f"bad value for {k}: {v!r} (must be a number)")
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk({k: v for k, v in d.items() if k not in ("lines", "stills", "voices", "pauses", "colors")})
    return d


class Reel:
    def __init__(self, folder):
        self.root = Path(folder).resolve()
        self.path = self.root / "reel.json"
        if not self.path.exists():
            raise SystemExit(f"no reel.json in {self.root} (start one with scripts/new_reel.py)")
        self.stills = self.root / "stills"
        self.prompts = self.root / "prompts"
        self.takes = self.root / "takes"
        self.voice = self.root / "voice"
        self.page = self.root / "page"
        self.assets = self.page / "assets"
        self.render = self.root / "render"
        self.timing_path = self.root / "timing.json"
        self.words_built = self.root / "words.json"
        # words.py rebuilds words.json; "words": "my-fixed-words.json" in reel.json makes events.py read another file
        self.words_path = self.root / (self.data().get("words") or "words.json")
        self.events_path = self.root / "events.json"
        self.roots = (KIT_ROOT, self.root)

    def data(self):
        return check_reel(load_json(self.path))

    def lines(self):
        return {str(l["n"]): l for l in self.data()["lines"]}

    def timing(self):
        if not self.timing_path.exists():
            raise SystemExit("no timing.json yet: run scripts/assemble.py first")
        return load_json(self.timing_path)

    def still_file(self, sid, use=None):
        """The picture for a still id: "use" in reel.json when set, else the newest of stills/<id>.png, <id>-v2.png ...
        (any of png, jpg, jpeg, webp). None when there is none."""
        safe_id(sid, "still id")
        if use:
            p = inside(self.stills / use, self.roots, IMAGE_EXT, f"\"use\" of still {sid}")
            return p if p.exists() else None
        found = [newest(self.stills / f"{sid}.{e}") for e in ("png", "jpg", "jpeg", "webp")]
        found = [p for p in found if p]
        if not found:
            return None
        best = max(found, key=lambda p: (p.stem.rsplit("-v", 1)[-1].isdigit() and int(p.stem.rsplit("-v", 1)[-1]) or 1))
        return inside(best, self.roots, IMAGE_EXT, f"picture of still {sid}")     # also catches a link to elsewhere

    def voice_file(self, line):
        """The voice file of a line: its "file" in reel.json, else the newest of voice/<n>.wav, voice/<n>-v2.wav ..."""
        if line.get("file"):
            return inside(self.root / line["file"], self.roots, (".wav",), f"\"file\" of line {line['n']}")
        p = newest(self.voice / f"{safe_id(line['n'], 'line n')}.wav")
        return inside(p, self.roots, (".wav",), f"voice file of line {line['n']}") if p else None

    def prompt_file(self, still):
        return inside(self.root / still["prompt"], self.roots, (".txt",), f"\"prompt\" of still {still['id']}")


# ---------------------------------------------------------------- the command line
def parse_args(argv, valued=()):
    """Split the command line into positional arguments and options. Options in `valued` take the next word as their
    value ("--name my-reel" or "--name=my-reel"); other options are on/off flags."""
    pos, opt, i = [], {}, 0
    while i < len(argv):
        a = argv[i]
        if a.startswith("--"):
            k, eq, v = a.partition("=")
            if eq:
                opt[k] = v
            elif k in valued and i + 1 < len(argv):
                opt[k] = argv[i + 1]
                i += 1
            else:
                opt[k] = True
        else:
            pos.append(a)
        i += 1
    return pos, opt


def cli(doc, valued=(), flags=(), npos=(1, 1)):
    """Read sys.argv for a script: -h / --help prints its docstring; unknown options and a wrong number of positional
    arguments print it too (exit 2). Returns (positional arguments, options)."""
    argv = sys.argv[1:]
    if "-h" in argv or "--help" in argv:
        print(doc)
        sys.exit(0)
    pos, opt = parse_args(argv, valued)
    bad = [k for k in opt if k not in valued and k not in flags]
    if bad:
        print(f"unknown option {', '.join(bad)}\n\n{doc}")
        sys.exit(2)
    for k in valued:
        if opt.get(k) is True:
            print(f"{k} needs a value\n\n{doc}")
            sys.exit(2)
    if not (npos[0] <= len(pos) <= npos[1]):
        print(doc)
        sys.exit(2)
    return pos, opt


# ---------------------------------------------------------------- keys and tools
def load_env():
    """Read KEY=VALUE lines from the kit folder's own .env (never printed). Only that one: a .env in a downloaded reel
    folder or in the folder you run from is ignored, so it cannot change keys, tools or service addresses."""
    for p in (KIT_ROOT / ".env",):
        if p.exists():
            for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, _, v = line.partition("=")
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def env(name, default=None, required=False):
    load_env()
    v = os.environ.get(name, default)
    if required and not v:
        raise SystemExit(f"{name} is not set (put it in .env or your environment)")
    return v


def which(name):
    """Find a program on the PATH only: absolute PATH folders, never the current folder (Windows would look there
    first) and never a folder inside the kit or a reel."""
    exts = [""]
    if sys.platform == "win32":                  # Windows runs only files with a PATHEXT extension
        pathext = [e.lower() for e in os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD").split(";") if e]
        exts = [""] if Path(name).suffix.lower() in pathext else pathext
    if os.path.isabs(name):
        cands = [Path(name + e) for e in exts]
    else:
        if os.sep in name or "/" in name:
            raise SystemExit(f"give {name} as a bare program name or a full path")
        cands = []
        for d in os.environ.get("PATH", "").split(os.pathsep):
            d = d.strip('"')
            if not d or not os.path.isabs(d):
                continue
            cands += [Path(d) / (name + e) for e in exts]
    kit = os.path.realpath(KIT_ROOT)
    for c in cands:
        if c.is_file() and (sys.platform == "win32" or os.access(c, os.X_OK)):
            real = os.path.realpath(c)
            if real == kit or real.startswith(kit + os.sep):
                continue
            return real
    return None


def tool(name):
    """ffmpeg / ffprobe from FFMPEG / FFPROBE (full paths, in the kit's .env or your environment) or the PATH."""
    p = env(name.upper())
    p = which(p) if p else which(name)
    if not p:
        raise SystemExit(f"{name} not found: install it or set {name.upper()} to its full path")
    return p


def check_base(url, what):
    """Service addresses must be https://, or http:// on this computer (localhost, 127.0.0.1) for a local server."""
    u = urllib.parse.urlparse(url)
    if u.scheme == "https" and u.hostname:
        return url
    if u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1", "::1"):
        return url
    raise SystemExit(f"{what} must start with https:// (or http://localhost / http://127.0.0.1 for a local server): {url}")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, f"redirect to {newurl} refused (the key is never sent on)",
                                     headers, fp)


OPENER = urllib.request.build_opener(_NoRedirect)       # every request that carries a key goes through this


def hyperframes_cmd():
    return env("HYPERFRAMES_CMD", f"npx --no-install hyperframes@{HF_VERSION}")


# ---------------------------------------------------------------- spoken words
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}


def number_words(n):
    """1234 -> 'one thousand two hundred thirty four' (what a voice says, without 'and')."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000:
        return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + number_words(n % 100))
    for size, name in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= size:
            return number_words(n // size) + " " + name + ("" if n % size == 0 else " " + number_words(n % size))
    return str(n)


def ordinal_words(n):
    w = number_words(n).split()
    last = w[-1]
    w[-1] = ORD.get(last, last[:-1] + "ieth" if last.endswith("y") else last + "th")
    return " ".join(w)


def norm(text):
    """Words as spoken, for comparing a script with what Whisper heard: lower case, no punctuation, numbers as words
    ("$10,000" -> "ten thousand dollars", "11th" -> "eleventh", "100" -> "one hundred", "a hundred" -> "one hundred")."""
    s = text.lower().replace("’", "'").replace("-", " ")
    s = re.sub(r"\$\s?(\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:\s*(million|billion|thousand))?",
               lambda m: f" {m.group(1)} {m.group(2) or ''} dollars ", s)
    s = re.sub(r"(\d+)(st|nd|rd|th)\b", lambda m: ordinal_words(int(m.group(1))), s)
    s = re.sub(r"\d{1,3}(?:,\d{3})+|\d+", lambda m: number_words(int(m.group(0).replace(",", ""))), s)
    s = s.replace("%", " percent").replace("&", " and ")
    s = re.sub(r"\ba hundred\b", "one hundred", s)
    s = re.sub(r"\ba thousand\b", "one thousand", s)
    return re.sub(r"[^a-z' ]", " ", s).split()


# ---------------------------------------------------------------- anchors
def estimate_words(line):
    """Word starts spread over the line by word length (punctuation adds a little), when words.json has no row."""
    ws = line["text"].split()
    w = [len(re.sub(r"[^\w']", "", x)) + 1.5 + (2.5 if re.search(r'[.,:?!]"?$', x) else 0) for x in ws]
    tot, acc, out = sum(w), 0.0, []
    for x in w:
        out.append(round(line["start"] + (line["end"] - line["start"]) * acc / tot, 3))
        acc += x
    return out


def row_problem(row, line, made_for=None):
    """Why a words row does not belong to this line of the current voice track (None when it fits). `made_for` is the
    [start, end] that words.py saw for this line (saved in words.json as "_timing"); hand-made files have none."""
    if not row:
        return "no row"
    if len(row) != len(line["text"].split()):
        return f"{len(row)} times for {len(line['text'].split())} words"
    if made_for and (abs(made_for[0] - line["start"]) > 0.005 or abs(made_for[1] - line["end"]) > 0.005):
        return "the word times were measured on an older voice track (the line has moved since)"
    if not (line["start"] - 0.05 <= row[0] <= line["start"] + 0.3) or row[-1] > line["end"] + 0.05             or any(b <= a for a, b in zip(row, row[1:])):
        return "the times do not fit the line in timing.json (word times from an older voice track?)"
    return None


class Anchors:
    def __init__(self, timing, words=None):
        self.L = {str(l["n"]): l for l in timing["lines"]}
        self.W, self.problems = {}, {}
        made = (words or {}).get("_timing", {})
        for n, l in self.L.items():
            w = (words or {}).get(n)
            p = row_problem(w, l, made.get(n)) if words is not None else None
            if words is not None and p:
                self.problems[n] = p
            self.W[n] = w if w and not p else estimate_words(l)
        self.ev = {}

    def _base(self, s, rel):
        if s.startswith("line:"):
            return self.L[s[5:]]["start"]
        if s.startswith("end:"):
            return self.L[s[4:]]["end"]
        if s.startswith("word:"):
            n, k = s[5:].split(":")
            return self.W[n][int(k)]
        if s.startswith("ev:"):
            if s[3:] not in self.ev:
                raise SystemExit(f"unknown event '{s[3:]}' (known: {', '.join(self.ev)})")
            return self.ev[s[3:]]
        if s == "":
            if rel is None:
                raise SystemExit("a relative time ('+0.1') was used where there is nothing to be relative to")
            return rel
        raise SystemExit(f"cannot read the time anchor '{s}'")

    def t(self, a, rel=None):
        """One anchor to seconds."""
        if a is None:
            return None
        if isinstance(a, (int, float)):
            return round(float(a), 3)
        if isinstance(a, dict) and "max" in a:
            return max(self.t(x, rel) for x in a["max"])
        s = str(a).strip()
        m = re.match(r"^(.*?)([+-]\d+\.\d+)?$", s)
        base, off = m.group(1), float(m.group(2) or 0)
        return round(self._base(base, rel) + off, 3)

    def many(self, a, rel=None):
        """A list of anchors, or 'words:N[:i:j][+off]' for a slice of word starts."""
        if isinstance(a, list):
            return [self.t(x, rel) for x in a]
        s = str(a)
        m = re.match(r"^words:(\w+)(?::(\d+):(\d+))?([+-]\d+\.\d+)?$", s)
        if m:
            ws = self.W[m.group(1)]
            if m.group(2) is not None:
                ws = ws[int(m.group(2)):int(m.group(3))]
            off = float(m.group(4) or 0)
            return [round(x + off, 3) for x in ws]
        return [self.t(a, rel)]
