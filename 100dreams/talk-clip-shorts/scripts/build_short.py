"""Build one vertical talk short (1080 x 1920) from a long landscape talk video. One spec JSON in, finished MP4s out.

Picture: per-shot 9:16 crops of the source (Lanczos, light unsharp, contrast and saturation about 1.04), with an
optional dark, blurred headroom band above the source frame; an opening title (kicker + 1 or 2 lines + accent bar),
readable from frame 1; word-timed captions (1 to 3 words, the spoken word in accent yellow, a small pop on entry); a
small persistent label (for example "FAN EDIT · NOT AN OFFICIAL VIDEO") on every picture frame up to the end card; and
end cards (the blurred, darkened last frame with slammed text and two credit lines), one output file per end card.
Sound: the talk audio (48 kHz stereo), synthesized sound effects from make_sfx.py (a swoosh that peaks at 0.12 s
under the title, a swoosh that peaks on the cut to the end card, a soft thud as the end card settles) about 11 LU
under the voice, two-pass loudnorm to -14 LUFS integrated, an oversampled peak limiter when needed, and a check of
the AAC file itself so its true peak stays at or below -1.5 dBTP.

Everything comes from the spec file (see template/SPEC.md). Paths in the spec are relative to the spec's folder.
Nothing is ever overwritten: the run stops before it starts if an output or work file already exists.

Usage (from the kit folder):
  python -X utf8 scripts/build_short.py <spec.json> --captions
      check the spec, print the timeline, the shots and the caption lines; writes nothing
  python -X utf8 scripts/build_short.py <spec.json> --preview 0.5,6,14,end+0.5 [--tag p1] [--guides]
      full-size frames at those output times ("end+0.5" = 0.5 s into the end card) on one sheet in the work folder
  python -X utf8 scripts/build_short.py <spec.json>
      render every end-card variant in the spec ([--variant NAME] renders one)
Options: --font <file.ttf> (default: fonts/Barlow-SemiBold.ttf), --allow-absolute (your own spec may name files
outside its folder; never use it on a spec you did not write).
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import common as C

HERE = os.path.dirname(os.path.abspath(__file__))
SFX_SCRIPT = os.path.join(HERE, "make_sfx.py")

W, H, SR = 1080, 1920, 48000
FPS_NUM, FPS_DEN = 25, 1
FPS, FPS_STR = 25.0, "25"
SRC_W, SRC_H = 1920, 1080              # set from the source in main()
ACCENT = (255, 210, 63)
WHITE = (255, 255, 255)
SAFE_X0, SAFE_X1 = 65, 888             # text and face stay left of x 888 (the app's buttons sit on the right)
CX = (SAFE_X0 + SAFE_X1) / 2           # 476.5: text center
SAFE_W = SAFE_X1 - SAFE_X0             # 823
FACE_BOX = (65, 330, 888, 1000)        # where the face stays (shown by --guides)
PAD = 60                               # transparent margin around every text sprite
CREDIT_BASELINES = [1172, 1214]        # the two end-card credit lines, near the bottom of the safe box
PAD_GRADIENT = (0.25, 0.8)             # brightness of the headroom band, top edge to picture edge
FONT_PATH = None
MAX_SPEC_BYTES = 2_000_000
MAX_WORDS_BYTES = 50_000_000


def die(msg):
    C.fail(msg)


def ease_out(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def samples(frames):
    """Audio samples in a number of video frames (exact for 25 and 23.976 fps, rounded for 29.97)."""
    return int(round(frames * SR * FPS_DEN / FPS_NUM))


# ------------------------------------------------------------------ the spec: strict schema
KEYS = {
    "spec": {"id", "name", "version", "note", "source", "source_url", "words", "out_dir", "work_dir", "fps",
             "segments", "voice_fade", "drop_words_after", "force_break_before", "no_break_before", "word_fixes",
             "snap_db", "shots", "title", "caption_size", "caption_base", "label", "credits", "end_d", "end_cards",
             "variants", "sharpen", "contrast", "saturation", "pad_gradient", "sfx_style", "sfx_under_lu"},
    "segment": {"in", "out", "lead", "note"},
    "word_fix": {"near", "from", "to", "s", "e", "note"},
    "shot": {"from", "h", "x", "y0", "track", "interp", "cap_base", "note"},
    "title": {"kicker", "lines", "size", "cy", "d", "halo", "note"},
    "end_card": {"kicker", "big", "big_size", "small", "note"},
    "small": {"text", "size", "color", "tracking", "gap", "source", "note"},
}
NOTE_KEYS = {"note", "source_url", "source"}
SFX_STYLES = {"swiss", "soft", "deep", "tech"}


def schema_errors(s):
    E = []

    def keys(obj, kind, where):
        if not isinstance(obj, dict):
            E.append(f"{where}: must be an object {{...}}")
            return False
        for k in obj:
            if k not in KEYS[kind]:
                E.append(f"{where}: unknown key \"{str(k)[:40]}\" (allowed: {', '.join(sorted(KEYS[kind]))})")
            elif k in NOTE_KEYS and k != "source" or (k == "source" and kind == "small"):
                text(obj[k], f"{where} \"{k}\"", 2000)
        return True

    def num(obj, key, where, lo, hi, required=False):
        if key not in obj:
            if required:
                E.append(f"{where}: \"{key}\" is missing")
            return
        v = obj[key]
        if not C.number(v):
            E.append(f"{where}: \"{key}\" must be a number, not {str(v)[:40]!r}")
        elif v < lo or v > hi:
            E.append(f"{where}: \"{key}\" is {v}, allowed {lo} to {hi}")

    def text(v, where, maxlen, empty=True):
        if not isinstance(v, str):
            E.append(f"{where}: must be text")
        elif len(v) > maxlen or any(ord(c) < 32 for c in v) or (not empty and not v.strip()):
            E.append(f"{where}: {v[:60]!r} is empty, longer than {maxlen} characters or holds control characters")

    def numlist(v, where, n=None, maxn=500):
        if not isinstance(v, list) or (n is not None and len(v) != n) or len(v) > maxn \
                or not all(C.number(x) for x in v):
            E.append(f"{where}: must be a list of {n if n else 'up to ' + str(maxn)} numbers")
            return False
        return True

    def textlist(v, where, lo, hi, maxlen):
        if not isinstance(v, list) or not (lo <= len(v) <= hi):
            E.append(f"{where}: must be a list of {lo} to {hi} texts")
            return
        for i, x in enumerate(v):
            text(x, f"{where}[{i}]", maxlen, empty=False)

    if not keys(s, "spec", "spec"):
        return E
    for k in ("id", "name", "version", "source", "words", "segments", "shots", "title", "label"):
        if k not in s:
            E.append(f"spec: \"{k}\" is missing")
    for k in ("id", "name", "version"):
        if k in s:
            text(s[k], f"spec \"{k}\"", 100, empty=False)
    for k in ("source", "words", "out_dir", "work_dir"):
        if k in s:
            text(s[k], f"spec \"{k}\"", 400, empty=False)
    if "fps" in s and numlist(s["fps"], "spec \"fps\"", 2):
        a, b = s["fps"]
        if not (a == int(a) and b == int(b) and a > 0 and b > 0 and 10 <= a / b <= 120):
            E.append("spec \"fps\": [numerator, denominator] of whole numbers, for example [25, 1] or [24000, 1001]")
    segs = s.get("segments")
    if isinstance(segs, list) and 1 <= len(segs) <= 20:
        prev_out = -1.0
        for i, g in enumerate(segs):
            w = f"segments[{i}]"
            if keys(g, "segment", w):
                num(g, "in", w, 0, 1e6, True)
                num(g, "out", w, 0, 1e6, True)
                num(g, "lead", w, 0, 1.0)
                if C.number(g.get("in")) and C.number(g.get("out")):
                    if g["out"] - g["in"] < 0.2:
                        E.append(f"{w}: \"out\" must be at least 0.2 s after \"in\"")
                    if g["in"] < prev_out:
                        E.append(f"{w}: starts before the previous segment ends. Segments stay in the order they were "
                                 "spoken; a short never moves a sentence")
                    prev_out = g["out"]
        total = sum(g.get("out", 0) - g.get("in", 0) for g in segs if isinstance(g, dict)
                    and C.number(g.get("in")) and C.number(g.get("out")))
        if total > 90:
            E.append(f"segments: {total:.1f} s of talk; a short holds at most 90 s (aim for 18 to 32 s)")
    elif "segments" in s:
        E.append("spec \"segments\": must be a list of 1 to 20 objects {\"in\": s, \"out\": s}")
    if "voice_fade" in s and numlist(s["voice_fade"], "spec \"voice_fade\"", 2):
        if not (0.01 <= s["voice_fade"][1] <= 3):
            E.append("spec \"voice_fade\": [source time, seconds], the fade lasts 0.01 to 3 s")
    num(s, "drop_words_after", "spec", 0, 1e6)
    for k in ("force_break_before", "no_break_before"):
        if k in s:
            numlist(s[k], f"spec \"{k}\"")
    if "word_fixes" in s:
        if not isinstance(s["word_fixes"], list) or len(s["word_fixes"]) > 500:
            E.append("spec \"word_fixes\": must be a list (up to 500)")
        else:
            for i, f in enumerate(s["word_fixes"]):
                w = f"word_fixes[{i}]"
                if keys(f, "word_fix", w):
                    num(f, "near", w, 0, 1e6, True)
                    num(f, "s", w, 0, 1e6)
                    num(f, "e", w, 0, 1e6)
                    if "from" not in f:
                        E.append(f"{w}: \"from\" is missing (the word as the transcript has it)")
                    else:
                        text(f["from"], f"{w} \"from\"", 40, empty=False)
                    if "to" in f:
                        text(f["to"], f"{w} \"to\"", 40, empty=False)
    num(s, "snap_db", "spec", -90, -10)
    shots = s.get("shots")
    if isinstance(shots, list) and 1 <= len(shots) <= 200:
        for i, sh in enumerate(shots):
            w = f"shots[{i}]"
            if keys(sh, "shot", w):
                num(sh, "from", w, 0, 1e6, True)
                num(sh, "h", w, 100, 20000, True)
                num(sh, "x", w, -1e5, 1e5, True)
                num(sh, "y0", w, -20000, 20000)
                num(sh, "cap_base", w, 300, 1600)
                if "interp" in sh and sh["interp"] not in ("linear", "smooth"):
                    E.append(f"{w}: \"interp\" is \"linear\" or \"smooth\"")
                if "track" in sh:
                    tr = sh["track"]
                    if not isinstance(tr, list) or not (1 <= len(tr) <= 3000) or not all(
                            isinstance(p, list) and len(p) == 2 and all(C.number(x) for x in p) for p in tr):
                        E.append(f"{w}: \"track\" must be a list of [source time, center x] pairs")
                    elif any(b[0] <= a[0] for a, b in zip(tr, tr[1:])):
                        E.append(f"{w}: \"track\" times must rise")
        if isinstance(shots[0], dict) and C.number(shots[0].get("from")) and isinstance(segs, list) and segs \
                and isinstance(segs[0], dict) and C.number(segs[0].get("in")) and shots[0]["from"] > segs[0]["in"]:
            E.append("shots[0]: \"from\" must be at or before the first segment's \"in\" (use 0)")
    elif "shots" in s:
        E.append("spec \"shots\": must be a list of 1 to 200 objects")
    t = s.get("title")
    if t is not None and keys(t, "title", "title"):
        text(t.get("kicker", ""), "title \"kicker\"", 60)
        textlist(t.get("lines"), "title \"lines\"", 1, 2, 40)
        num(t, "size", "title", 30, 200)
        num(t, "cy", "title", 200, 1500)
        num(t, "d", "title", 0.5, 10)
        if "halo" in t and numlist(t["halo"], "title \"halo\"", 2) and not (
                0 <= t["halo"][0] <= 40 and 0 <= t["halo"][1] <= 255):
            E.append("title \"halo\": [width 0 to 40, darkness 0 to 255]")
    num(s, "caption_size", "spec", 40, 140)
    num(s, "caption_base", "spec", 300, 1600)
    if "label" in s:
        text(s["label"], "spec \"label\"", 60)
    if "credits" in s:
        textlist(s["credits"], "spec \"credits\"", 0, 2, 80)
    num(s, "end_d", "spec", 0, 10)
    cards = s.get("end_cards", {})
    if not isinstance(cards, dict) or len(cards) > 6:
        E.append("spec \"end_cards\": must be an object of up to 6 named end cards")
        cards = {}
    for name, ec in cards.items():
        w = f"end_cards.{name}"
        if not re.match(r"^[A-Za-z0-9][A-Za-z0-9 _-]{0,29}$", str(name)):
            E.append(f"{w}: an end-card name uses letters, digits, spaces, _ and -, at most 30 characters")
        if keys(ec, "end_card", w):
            text(ec.get("kicker", ""), f"{w} \"kicker\"", 60)
            textlist(ec.get("big"), f"{w} \"big\"", 1, 3, 30)
            num(ec, "big_size", w, 40, 240)
            sm = ec.get("small", [])
            if not isinstance(sm, list) or len(sm) > 6:
                E.append(f"{w} \"small\": a list of up to 6 lines")
                sm = []
            for j, ln in enumerate(sm):
                ww = f"{w}.small[{j}]"
                if keys(ln, "small", ww):
                    text(ln.get("text"), f"{ww} \"text\"", 80, empty=False)
                    num(ln, "size", ww, 16, 120, True)
                    num(ln, "tracking", ww, 0, 20)
                    num(ln, "gap", ww, 0, 200)
                    if ln.get("color", "white") not in ("white", "accent"):
                        E.append(f"{ww}: \"color\" is \"white\" or \"accent\"")
    if "variants" in s:
        v = s["variants"]
        if not isinstance(v, list) or not v or not all(isinstance(x, str) and x in cards for x in v):
            E.append("spec \"variants\": a list of end-card names from \"end_cards\"")
    num(s, "sharpen", "spec", 0, 2)
    num(s, "contrast", "spec", 0.8, 1.3)
    num(s, "saturation", "spec", 0.5, 1.5)
    if "pad_gradient" in s and numlist(s["pad_gradient"], "spec \"pad_gradient\"", 2) and not all(
            0 <= x <= 1 for x in s["pad_gradient"]):
        E.append("spec \"pad_gradient\": two brightness values 0 to 1 (top edge, picture edge)")
    if "sfx_style" in s and s["sfx_style"] not in SFX_STYLES:
        E.append(f"spec \"sfx_style\": one of {', '.join(sorted(SFX_STYLES))}")
    num(s, "sfx_under_lu", "spec", 3, 30)
    return E


def load_spec(path, allow_absolute):
    p = C.cli_path(path, "spec", exts={".json"}, must_exist=True)
    if p.stat().st_size > MAX_SPEC_BYTES:
        die(f"{p}: larger than {MAX_SPEC_BYTES:,} bytes; a spec is a few kilobytes")
    try:
        spec = json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, RecursionError, OverflowError) as e:
        die(f"{p}: not valid JSON ({e.__class__.__name__}: {str(e)[:160]})")
    errs = schema_errors(spec)
    if errs:
        die(f"{p} has {len(errs)} problem(s):\n  " + "\n  ".join(errs[:60]))
    base = p.parent
    spec["_path"] = str(p)
    spec["_source"] = str(C.resolve(spec["source"], base, "source", allow_absolute, C.VIDEO_EXT, True))
    spec["_words"] = str(C.resolve(spec["words"], base, "words", allow_absolute, {".json"}, True))
    spec["_out"] = str(C.resolve(spec.get("out_dir", "out"), base, "out_dir", allow_absolute))
    work = C.resolve(spec.get("work_dir", "work"), base, "work_dir", allow_absolute)
    spec["_work"] = str(work / C.safe_label(spec["id"], "id"))
    for k in ("id", "name", "version"):
        C.safe_label(spec[k], k)
    return spec


def set_rate_and_size(spec):
    global FPS_NUM, FPS_DEN, FPS, FPS_STR, SRC_W, SRC_H, PAD_GRADIENT
    info = C.probe(spec["_source"])
    if not info["video"] or not info["audio"]:
        die(f"{spec['_source']}: needs a video and an audio stream")
    if "fps" in spec:
        num, den = int(spec["fps"][0]), int(spec["fps"][1])
    elif info["r_frame_rate"]:
        num, den = info["r_frame_rate"]
    else:
        die("could not read the source frame rate; set \"fps\" in the spec, for example [25, 1]")
    r, a = info["r_frame_rate"], info["avg_frame_rate"]
    if r and abs(num / den - r[0] / r[1]) > 0.001 * (r[0] / r[1]):
        die(f"\"fps\" in the spec is {num}/{den}, but the source runs at {r[0]}/{r[1]}. Leave \"fps\" out (the "
            "source rate is used) or set it to the source rate")
    if r and a and abs(r[0] / r[1] - a[0] / a[1]) > 0.01 * (r[0] / r[1]):
        print(f"WARNING: the source looks like it has a variable frame rate ({r[0]}/{r[1]} vs {a[0]}/{a[1]} on "
              "average); the picture can drift from the sound. Convert it to a constant rate first, for example\n"
              "  ffmpeg -i talk.mov -vf fps=30 -c:v libx264 -crf 16 -c:a aac -b:a 256k talk-30fps.mp4", flush=True)
    FPS_NUM, FPS_DEN = num, den
    FPS, FPS_STR = num / den, f"{num}/{den}"
    SRC_W, SRC_H = C.frame_size(spec["_source"], spec["segments"][0]["in"])
    PAD_GRADIENT = tuple(spec.get("pad_gradient", (0.25, 0.8)))
    for i, sh in enumerate(spec["shots"]):
        if sh["h"] * 9 / 16 > SRC_W + 0.5:
            die(f"shots[{i}]: h {sh['h']} makes a crop {sh['h'] * 9 / 16:.0f} px wide, wider than the source "
                f"({SRC_W} px). The largest h for this source is {int(SRC_W * 16 / 9)}")
    if spec["segments"][-1]["out"] > info["duration"] + 0.05:
        die(f"the last segment ends at {spec['segments'][-1]['out']:.2f} s, after the end of the source "
            f"({info['duration']:.2f} s)")


# ------------------------------------------------------------------ text sprites
_fonts = {}


def font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT_PATH, size)
    return _fonts[size]


def text_width(parts, size, tracking=0):
    f = font(size)
    s = "".join(p for p, _ in parts)
    return f.getlength(s) + tracking * max(0, len(s) - 1)


def fit_size(parts, size, maxw, tracking=0, floor=30):
    while size > floor and text_width(parts, size, tracking) > maxw:
        size -= 2
    return size


def sprite(parts, size, tracking=0, stroke=4, shadow=True, halo=None):
    """parts: [(text, rgb)]. Returns (RGBA float32 array, ascent). The glyph origin is at (PAD, PAD).
    halo=(width, alpha): a wide, soft dark glow under the text so it reads over bright picture parts."""
    f = font(size)
    asc, desc = f.getmetrics()
    tw = int(math.ceil(text_width(parts, size, tracking)))
    im = Image.new("RGBA", (tw + PAD * 2, asc + desc + PAD * 2), (0, 0, 0, 0))

    def draw(d, fill_of, sw, ox=0, oy=0):
        x = PAD + ox
        for txt, col in parts:
            fill = fill_of(col)
            if tracking:
                for ch in txt:
                    d.text((x, PAD + oy), ch, font=f, fill=fill, stroke_width=sw, stroke_fill=fill)
                    x += f.getlength(ch) + tracking
            else:
                d.text((x, PAD + oy), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=fill)
                x += f.getlength(txt)

    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        draw(ImageDraw.Draw(sh), lambda c: (0, 0, 0, 200), stroke + 1, 0, 6)
        im = sh.filter(ImageFilter.GaussianBlur(9))
    if halo:
        hl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        draw(ImageDraw.Draw(hl), lambda c: (0, 0, 0, halo[1]), stroke + halo[0], 0, 2)
        im = Image.alpha_composite(hl.filter(ImageFilter.GaussianBlur(halo[0] * 1.4)), im)
    d = ImageDraw.Draw(im)
    if stroke:
        draw(d, lambda c: (0, 0, 0, 255), stroke)
    draw(d, lambda c: tuple(c) + (255,), 0)
    return np.asarray(im).astype(np.float32), asc


def blit(frame, sp, cx, top, alpha=1.0, scale=1.0):
    """Paste a sprite so its glyph box (without PAD) is centered on cx with its top at `top`."""
    if alpha <= 0.003:
        return
    if abs(scale - 1.0) > 0.003:
        h0, w0 = sp.shape[:2]
        sp = cv2.resize(sp, (max(1, int(round(w0 * scale))), max(1, int(round(h0 * scale)))),
                        interpolation=cv2.INTER_LINEAR)
        y0 = int(round(top - PAD + h0 / 2 - sp.shape[0] / 2))
    else:
        y0 = int(round(top - PAD))
    sh, sw = sp.shape[:2]
    x0 = int(round(cx - sw / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + sw), min(H, y0 + sh)
    if xb <= xa or yb <= ya:
        return
    s = sp[ya - y0:yb - y0, xa - x0:xb - x0]
    a = s[..., 3:4] / 255.0 * alpha
    reg = frame[ya:yb, xa:xb]
    reg[:] = reg * (1 - a) + s[..., :3] * a


# ------------------------------------------------------------------ timeline and words
def timeline(spec):
    """Frame-aligned audio segments A and video segments V (the picture may switch `lead` s after the sound)."""
    segs = spec["segments"]
    A, o = [], 0
    for s in segs:
        fi, fo = round(s["in"] * FPS), round(s["out"] * FPS)
        A.append({"fi": fi, "fo": fo, "o0": o})
        o += fo - fi
    V = []
    for k, a in enumerate(A):
        lp = round(segs[k - 1].get("lead", 0) * FPS) if k > 0 else 0
        ln = round(segs[k].get("lead", 0) * FPS) if k < len(A) - 1 else 0
        V.append({"fi": a["fi"] + lp, "fo": a["fo"] + ln, "o0": a["o0"] + lp})
    return A, V, o


def src_to_out(A, t):
    for a in A:
        if a["fi"] / FPS - 1e-6 <= t <= a["fo"] / FPS + 1e-6:
            return a["o0"] / FPS + (t - a["fi"] / FPS)
    return None


def audio_env(spec, t0, t1, step=0.01):
    t0 = max(0.0, t0)
    r = subprocess.run([C.tool("ffmpeg"), "-nostdin", "-v", "error", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}"] +
                       C.FFMPEG_FILE_IN + ["-i", spec["_source"], "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32)
    n = int(step * SR)
    k = len(x) // n
    e = 20 * np.log10(np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-9)
    return e, t0, step


def read_words(spec):
    p = spec["_words"]
    if os.path.getsize(p) > MAX_WORDS_BYTES:
        die(f"{p}: larger than {MAX_WORDS_BYTES:,} bytes")
    try:
        d = json.load(open(p, encoding="utf-8"))
        words = [{"w": str(w["w"]), "s": float(w["s"]), "e": float(w["e"])}
                 for s in d["segments"] for w in s["words"]]
    except (ValueError, KeyError, TypeError) as e:
        die(f"{p}: not a words file from transcribe_words.py ({e.__class__.__name__}: {str(e)[:120]})")
    if not words:
        die(f"{p}: holds no words")
    return words


def load_words(spec, A):
    words = read_words(spec)
    for fx in spec.get("word_fixes", []):  # {"near": t, "from": word, "to": new text, "s"/"e": corrected times}
        w = min(words, key=lambda w: abs(w["s"] - fx["near"]))
        if re.sub(r"[^\w']", "", w["w"]).lower() != re.sub(r"[^\w']", "", fx["from"]).lower():
            die(f"word fix near {fx['near']}: the transcript has {w['w']!r} there, the fix expects {fx['from']!r}")
        w["w"] = fx.get("to", w["w"])
        w["s"], w["e"] = fx.get("s", w["s"]), fx.get("e", w["e"])
    # snap word edges to where the voice is audible (quiet pauses in the source)
    e, et0, st = audio_env(spec, A[0]["fi"] / FPS - 1, A[-1]["fo"] / FPS + 1)
    thr = spec.get("snap_db", -45)
    for w in words:
        i0, i1 = int((w["s"] - et0) / st), int((w["e"] - et0) / st)
        if 0 <= i0 < i1 < len(e):
            act = np.nonzero(e[i0:i1 + 1] > thr)[0]
            if len(act):
                w["s"] = round(et0 + (i0 + act[0]) * st, 3)
                w["e"] = round(max(w["s"] + 0.08, et0 + (i0 + act[-1] + 1) * st), 3)
    out = []
    cut = spec.get("drop_words_after", 1e9)  # words that start after this source time are not spoken in the clip
    for w in words:
        if w["s"] > cut:
            continue
        mid = (w["s"] + w["e"]) / 2
        o = src_to_out(A, mid)
        if o is None:
            continue
        os_, oe = src_to_out(A, w["s"]), src_to_out(A, w["e"])
        os_ = os_ if os_ is not None else o - (mid - w["s"])
        oe = oe if oe is not None else o + (w["e"] - mid)
        out.append({"w": w["w"], "src": w["s"], "s": os_, "e": oe})
    if not out:
        die("no transcript word falls inside the segments; check \"words\" and the segment times")
    return out


def clean(w):
    t = w.upper().replace("’", "'")
    return re.sub(r"[^\w'?!$%/\-]", "", t)


WEAK_END = {"a", "an", "the", "to", "of", "in", "on", "at", "for", "with", "and", "or", "but", "so", "who", "that",
            "where", "when", "if", "because", "my", "your", "his", "her", "their", "our", "is", "are", "was", "were",
            "will", "can", "not", "don't", "very", "just", "from", "into", "by"}
PRONOUN_END = {"i", "he", "she", "we", "they", "you", "it's", "i'm", "i've", "you're", "we're", "he's"}


def chunk_words(spec, words):
    """Split words into caption lines of 1 to 3 words (one line, at most 16 characters) by dynamic programming:
    break at punctuation and pauses, avoid lone words, avoid ending a line on 'the', 'to', 'and' ..."""
    fb = spec.get("force_break_before", [])
    nb = spec.get("no_break_before", [])
    near = lambda lst, w: any(abs(w["src"] - t) < 0.15 for t in lst)
    n = len(words)
    hard_after = [False] * n   # a line must end after word i
    no_after = [False] * n     # a line may not end after word i
    for i, w in enumerate(words):
        if w["w"].rstrip()[-1:] in ".,?!;:" or (i + 1 < n and words[i + 1]["s"] - w["e"] > 0.45):
            hard_after[i] = True
        if i + 1 < n and near(fb, words[i + 1]):
            hard_after[i] = True
        if i + 1 < n and near(nb, words[i + 1]):
            no_after[i] = True
    hard_after[-1] = True
    INF = 1e9
    best = [0.0] + [INF] * n
    prev = [0] * (n + 1)
    for j in range(1, n + 1):
        for k in (1, 2, 3):
            i = j - k
            if i < 0:
                break
            seg = words[i:j]
            if any(hard_after[x] for x in range(i, j - 1)) or no_after[j - 1] and j < n:
                continue
            txt = " ".join(clean(x["w"]) for x in seg)
            if len(txt) > 16 and k > 1:
                continue
            cost = {1: 3.0, 2: 0.0, 3: 0.4}[k]
            if k == 1 and len(clean(seg[0]["w"])) >= 7:
                cost = 1.2
            last = re.sub(r"[^\w']", "", seg[-1]["w"]).lower()
            if not hard_after[j - 1]:
                if last in WEAK_END:
                    cost += 2.5
                elif last in PRONOUN_END:
                    cost += 1.0
            if best[i] + cost < best[j]:
                best[j], prev[j] = best[i] + cost, i
    if best[n] >= INF:  # a no-break rule left no way to split; drop those rules
        return chunk_words(dict(spec, no_break_before=[]), words)
    merged, j = [], n
    while j > 0:
        merged.append(words[prev[j]:j])
        j = prev[j]
    merged.reverse()
    out = []
    for k, c in enumerate(merged):
        t0 = c[0]["s"]
        t1 = c[-1]["e"] + 0.25
        if k + 1 < len(merged):
            t1 = min(t1, merged[k + 1][0]["s"])
        out.append({"words": c, "t0": t0, "t1": t1, "text": " ".join(clean(x["w"]) for x in c)})
    return out


def caption_sprites(chunks, size=84):
    for c in chunks:
        toks = [clean(x["w"]) for x in c["words"]]
        sz = fit_size([(" ".join(toks), WHITE)], size, SAFE_W - 20)
        c["size"] = sz
        c["sprites"] = []
        for j in range(len(toks)):
            parts = []
            for k, t in enumerate(toks):
                parts.append((t, ACCENT if k == j else WHITE))
                if k < len(toks) - 1:
                    parts.append((" ", WHITE))
            c["sprites"].append(sprite(parts, sz, stroke=5)[0])
        c["asc"] = font(sz).getmetrics()[0]


# ------------------------------------------------------------------ picture
def shot_at(spec, t):
    best = None
    for sh in spec["shots"]:
        if sh["from"] <= t + 1e-6 and (best is None or sh["from"] >= best["from"]):
            best = sh
    if best is None:
        die(f"no shot covers source time {t:.3f}")
    return best


def crop_box(sh, t):
    h = float(sh["h"])
    w = h * 9 / 16
    cx = float(sh["x"])
    if sh.get("track"):
        keys = sh["track"]
        if t <= keys[0][0]:
            cx = keys[0][1]
        elif t >= keys[-1][0]:
            cx = keys[-1][1]
        else:
            ease = (lambda u: u) if sh.get("interp") == "linear" else smooth  # linear for dense follow keys
            for (ta, xa), (tb, xb) in zip(keys, keys[1:]):
                if ta <= t <= tb:
                    cx = xa + (xb - xa) * ease((t - ta) / (tb - ta))
                    break
    x0 = min(max(cx - w / 2, 0), SRC_W - w)
    y0 = min(float(sh.get("y0", 0)), SRC_H - h)   # the crop never passes the bottom of the source
    return x0, y0, w, h


def render_crop(src, x0, y0, w, h):
    s = H / h
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if y0 < 0:  # headroom above the source frame: a dark, blurred extension of the top rows
        P = int(round(-y0 * s))
        band = src[0:24, int(max(0, x0)):int(max(0, x0) + w)]
        fill = cv2.resize(band, (W, P + 90), interpolation=cv2.INTER_AREA).astype(np.float32)
        fill = cv2.GaussianBlur(fill, (0, 0), 30)
        fill *= np.linspace(PAD_GRADIENT[0], PAD_GRADIENT[1], P + 90)[:, None, None]
        out[:P] = fill[:P]
        a = np.linspace(1, 0, 90)[:, None, None] ** 1.5
        out[P:P + 90] = fill[P:P + 90] * a + out[P:P + 90] * (1 - a)
    return out


def finish(f, spec):
    b = cv2.GaussianBlur(f, (0, 0), 1.2)
    f = f + (f - b) * spec.get("sharpen", 0.45)
    f = (f - 128.0) * spec.get("contrast", 1.04) + 128.0
    g = f.mean(axis=2, keepdims=True)
    f = g + (f - g) * spec.get("saturation", 1.04)
    return np.clip(f, 0, 255)


# ------------------------------------------------------------------ title, captions, label, end card
def build_block(lines, kicker, size, ksize=46, cy=430, line_gap=0.86, big_size=None, halo=None):
    """Kicker + lines stacked. Returns items [(sprite, top)], the bar y and the line size."""
    items = []
    y = 0
    if kicker:
        kp = [(kicker, ACCENT)]
        ks = fit_size(kp, ksize, SAFE_W, tracking=7)
        sp, asc = sprite(kp, ks, tracking=7, stroke=3, halo=halo)
        f = font(ks)
        items.append([sp, y])
        y += f.getmetrics()[0] + f.getmetrics()[1] + 6
    size = big_size or size
    s = min(fit_size([(ln, WHITE)], size, SAFE_W - 10) for ln in lines)
    f = font(s)
    lh = f.getmetrics()[0] + f.getmetrics()[1]
    for ln in lines:
        sp, asc = sprite([(ln, WHITE)], s, stroke=4, halo=halo)
        items.append([sp, y])
        y += int(lh * line_gap)
    bar_rel = items[-1][1] + f.getmetrics()[0] + 22  # just under the baseline of the last line
    total = bar_rel + 8
    vis_top = 0.3 * (ksize if kicker else s)       # the cap top sits about 0.3 em below the glyph origin
    top = cy - (total + vis_top) / 2               # center the visible block (cap top to bar bottom) on cy
    for it in items:
        it[1] += top
    return items, top + bar_rel, s


def draw_title(frame, t, T):
    if t >= T["d"]:
        return
    fi = t * FPS
    q = min(1.0, (T["d"] - t) * FPS / 5)  # 5-frame fade out
    for k, (sp, top) in enumerate(T["items"]):
        p = 0.85 + 0.15 * ease_out((fi + 1 - k * 0.8) / 5)   # readable on frame 1, then settles a few pixels
        blit(frame, sp, CX, top + (1 - p) * 40, q)
    bw = int(150 * ease_out((fi + 2) / 8))
    by = int(T["bar"])
    if bw > 2:
        x0 = int(CX - bw / 2)
        frame[by:by + 8, x0:x0 + bw] = frame[by:by + 8, x0:x0 + bw] * (1 - q) + np.float32(ACCENT) * q


def draw_caption(frame, t, chunks, base_y):
    for c in chunks:
        if c["t0"] - 1e-6 <= t < c["t1"] - 1e-6:
            j = 0
            for k, w in enumerate(c["words"]):
                if t >= w["s"] - 0.02:
                    j = k
            fi = (t - c["t0"]) * FPS
            sc = 0.94 + 0.06 * ease_out((fi + 1) / 3)
            blit(frame, c["sprites"][j], CX, base_y - c["asc"], 1.0, sc)
            return c
    return None


def build_endcard(E, credit_lines):
    items, bar, s = build_block(E["big"], E.get("kicker", ""), 104, cy=0, big_size=E.get("big_size"))
    slam = [{"sp": sp, "top": top, "k": k * 1.5, "amp": 1.35} for k, (sp, top) in enumerate(items)]
    y = bar + 8
    k = len(items) * 1.5 + 2
    for ln in E.get("small", []):
        txt, size = ln["text"], ln["size"]
        col = ACCENT if ln.get("color", "white") == "accent" else WHITE
        trk, gap = ln.get("tracking", 0), ln.get("gap", 30)
        sz = fit_size([(txt, col)], size, SAFE_W - 10, tracking=trk, floor=20)  # shrink rather than leave the box
        sp, asc = sprite([(txt, col)], sz, tracking=trk, stroke=3 if sz >= 40 else 2)
        f = font(sz)
        top = y + gap - 0.3 * sz            # `gap` is measured to the cap top of this line
        slam.append({"sp": sp, "top": top, "k": k, "amp": 1.18, "size": sz, "text": txt})
        y = top + f.getmetrics()[0] + 4     # baseline plus a little air
        k += 1.5
    first_vis = slam[0]["top"] + 0.3 * 46
    last_vis = y
    shift = 640 - (first_vis + last_vis) / 2  # center the stack a little above the middle of the safe box
    for it in slam:
        it["top"] += shift
    credits = [sprite([(c, WHITE)], fit_size([(c, WHITE)], 30, SAFE_W - 10), stroke=0, shadow=True)
               for c in credit_lines]
    return {"slam": slam, "bar": bar + shift, "credits": credits, "extent": (first_vis + shift, last_vis + shift)}


def build_label(text):
    if not text:
        return None
    sp, asc = sprite([(text, WHITE)], 26, tracking=3, stroke=0, shadow=True, halo=(5, 110))
    return {"sp": sp, "asc": asc}


def draw_label(frame, L, x0=SAFE_X0, cap_top=300):
    """The small persistent label, left-aligned at the top edge of the safe box, 70 percent white."""
    if L is None:
        return
    sp = L["sp"]
    blit(frame, sp, x0 + sp.shape[1] / 2 - PAD, cap_top - 0.3 * 26, 0.7)


def draw_endcard(frame, lt, EC):
    fi = lt * FPS
    for it in EC["slam"]:
        f = fi - it["k"]
        if f < 0:
            continue
        sc = 1 + (it["amp"] - 1) * (1 - ease_out((f + 1) / 6))
        blit(frame, it["sp"], CX, it["top"], 1.0, sc)
    bw = int(150 * ease_out((fi - 3) / 8))
    by = int(EC["bar"])
    if bw > 2:
        x0 = int(CX - bw / 2)
        frame[by:by + 8, x0:x0 + bw] = np.float32(ACCENT)
    a = 0.7 * ease_out((fi - 8) / 8)
    for (sp, asc), base in zip(EC["credits"], CREDIT_BASELINES):
        blit(frame, sp, CX, base - asc, a)


def endcard_base(last, k, n):
    b = cv2.GaussianBlur(last, (0, 0), 22) * 0.35
    sc = 1.0 + 0.03 * k / max(1, n - 1)
    M = np.float32([[sc, 0, W / 2 * (1 - sc)], [0, sc, H / 2 * (1 - sc)]])
    return cv2.warpAffine(b, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def draw_guides(frame, cap_base):
    """Preview guides: the face box (cyan), the caption baseline (red), the right edge of the safe box (magenta)."""
    im = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.rectangle(list(FACE_BOX), outline=(0, 230, 255), width=3)
    d.line([(0, cap_base), (W, cap_base)], fill=(255, 80, 80), width=2)
    d.line([(SAFE_X1, 0), (SAFE_X1, H)], fill=(255, 80, 255), width=2)
    return np.asarray(im).astype(np.float32)


# ------------------------------------------------------------------ decode
def decode(spec, f0, n):
    cmd = [C.tool("ffmpeg"), "-nostdin", "-v", "error", "-threads", "8", "-ss", f"{max(0.0, (f0 - 0.25) / FPS):.5f}"] \
        + C.FFMPEG_FILE_IN + ["-i", spec["_source"], "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 8)
    size = SRC_W * SRC_H * 3
    got = 0
    last = None
    while got < n:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        last = np.frombuffer(buf, np.uint8).reshape(SRC_H, SRC_W, 3)
        got += 1
        yield last
    if last is None:
        p.stdout.close()
        p.wait()
        die(f"could not decode frames at {f0 / FPS:.2f} s of the source")
    while got < n:  # hold the last frame (only at the very end of a source)
        print("WARNING: decode short, holding the last frame", flush=True)
        got += 1
        yield last
    p.stdout.close()
    p.wait()


def body_frame(spec, src_rgb, f_src):
    t = f_src / FPS
    sh = shot_at(spec, t)
    x0, y0, w, h = crop_box(sh, t)
    return finish(render_crop(src_rgb, x0, y0, w, h), spec), sh


# ------------------------------------------------------------------ audio
def ffmpeg(args, **kw):
    return subprocess.run([C.tool("ffmpeg"), "-nostdin"] + args, **kw)


def ff_wav(path, data):
    C.refuse_existing(path)
    p = subprocess.Popen([C.tool("ffmpeg"), "-nostdin", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2",
                          "-i", "-", "-c:a", "pcm_f32le", "-n", path], stdin=subprocess.PIPE)
    p.stdin.write(np.ascontiguousarray(data, np.float32).tobytes())
    p.stdin.close()
    p.wait()


def read_wav(path):
    r = ffmpeg(["-v", "error"] + C.FFMPEG_FILE_IN + ["-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
               capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


LN = "loudnorm=I=-14:TP=-1.5:LRA=20"  # LRA 20: loudnorm only stays linear when the measured LRA is under the target


def loudness(path, extra_af=""):
    af = (extra_af + "," if extra_af else "") + LN + ":print_format=json"
    r = ffmpeg(["-hide_banner"] + C.FFMPEG_FILE_IN + ["-i", path, "-af", af, "-f", "null", "-"],
               capture_output=True, text=True, encoding="utf-8", errors="replace")
    js = r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1]
    try:
        return json.loads(js)
    except ValueError:
        die(f"could not measure the loudness of {path}")


def limiter(db):
    return (f"aresample=192000,alimiter=limit={10 ** (db / 20):.5f}:attack=1:release=80:level=false,"
            f"aresample={SR}")


def work_paths(work, ver):
    return {k: os.path.join(work, f"{k}_{ver}.{ext}") for k, ext in
            (("voice", "wav"), ("sfx_cues", "json"), ("sfx", "wav"), ("sfx_trim", "wav"), ("mix", "wav"),
             ("audio_final", "wav"), ("aac_check", "m4a"), ("render", "json"))}


def build_audio(spec, A, n_body, n_end, P):
    fi0 = max(0, A[0]["fi"] - 12)
    last = A[-1]["fo"]
    total = samples(n_body + n_end)
    r = ffmpeg(["-v", "error", "-ss", f"{fi0 / FPS:.5f}", "-t", f"{(last - fi0 + n_end + 30) / FPS:.4f}"] +
               C.FFMPEG_FILE_IN + ["-i", spec["_source"], "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
               capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2)
    idx = lambda f: samples(f - fi0)
    pieces = []
    xf = int(0.004 * SR)                     # 4 ms crossfade at each jump cut
    for k, a in enumerate(A):
        seg = x[idx(a["fi"]):idx(a["fo"])].copy()
        if k > 0:
            seg[:xf] *= np.linspace(0, 1, len(seg[:xf]))[:, None]
        if k < len(A) - 1:
            seg[-xf:] *= np.linspace(1, 0, len(seg[-xf:]))[:, None]
        pieces.append(seg)
    tail = x[idx(last):idx(last) + samples(n_end)].copy()
    voice = np.concatenate(pieces + [tail])
    if len(voice) < total:
        voice = np.concatenate([voice, np.zeros((total - len(voice), 2), np.float32)])
    voice = voice[:total]
    fin = int(0.010 * SR)
    voice[:fin] *= np.linspace(0, 1, fin)[:, None]
    # the talk audio fades to silence at the end of the clip, so the next sentence is never heard
    vf = spec.get("voice_fade") or [spec["segments"][-1]["out"] - 0.08, 0.08]
    o = src_to_out(A, vf[0])
    if o is None:  # inside the tail
        o = n_body / FPS + (vf[0] - last / FPS)
    i0, n = max(0, int(o * SR)), int(vf[1] * SR)
    g = np.ones(total, np.float32)
    g[i0:i0 + n] = np.linspace(1, 0, len(g[i0:i0 + n]))
    g[i0 + n:] = 0
    voice *= g[:, None]
    ff_wav(P["voice"], voice)

    # sound effects, placed from the picture events (make_sfx.py, synthesized)
    OFF = 0.3
    t_end = n_body / FPS
    cues = [{"t": OFF - 0.16, "kind": "swish-in", "gain": 1.0}]          # swoosh peak at 0.12 s, under the title
    if n_end:
        cues += [{"t": OFF + t_end - 0.28, "kind": "swish-in", "gain": 1.0},  # swoosh peak on the end-card cut
                 {"t": OFF + t_end + 0.20, "kind": "thud", "gain": 1.0}]      # the end card settles
    with open(P["sfx_cues"], "x", encoding="utf-8") as fh:
        json.dump({"duration": OFF + total / SR, "sfx": cues}, fh, indent=1)
    subprocess.run([sys.executable, "-X", "utf8", SFX_SCRIPT, P["sfx_cues"], P["sfx"], "--style",
                    spec.get("sfx_style", "swiss")], check=True)
    sfx = read_wav(P["sfx"])[int(OFF * SR):][:total]
    if len(sfx) < total:
        sfx = np.concatenate([sfx, np.zeros((total - len(sfx), 2), np.float32)])
    ff_wav(P["sfx_trim"], sfx)
    vi = float(loudness(P["voice"])["input_i"])
    si = float(loudness(P["sfx_trim"])["input_i"])
    g_db = (vi - spec.get("sfx_under_lu", 11.0)) - si
    mix = voice + sfx * 10 ** (g_db / 20)
    fo = int(0.35 * SR)
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    ff_wav(P["mix"], mix)
    print(f"voice {vi:.1f} LUFS, sound effects {si:.1f} LUFS -> effects gain {g_db:+.1f} dB", flush=True)

    # two-pass loudnorm in linear mode; an oversampled peak limiter first when the gain would push the peak too high
    m = loudness(P["mix"])
    pre, lim_db = "", None
    for _ in range(6):
        need = -14 - float(m["input_i"])
        excess = float(m["input_tp"]) + need - (-1.6)
        if excess <= 0:
            break
        lim_db = (-2.1 - need) if lim_db is None else lim_db - excess - 0.1
        pre = limiter(lim_db)
        m = loudness(P["mix"], pre)
        print(f"pre-limit at {lim_db:.2f} dBFS: I {m['input_i']} TP {m['input_tp']}", flush=True)
    af = (pre + "," if pre else "") + (
        f"{LN}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
        f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true:print_format=json")
    C.refuse_existing(P["audio_final"])
    r = ffmpeg(["-hide_banner"] + C.FFMPEG_FILE_IN + ["-i", P["mix"], "-af", af, "-ar", str(SR), "-c:a", "pcm_f32le",
                                                      "-n", P["audio_final"]],
               capture_output=True, text=True, encoding="utf-8", errors="replace")
    js = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    print("loudnorm pass 2:", js.get("normalization_type"), "out I", js.get("output_i"), "TP", js.get("output_tp"),
          flush=True)
    if js.get("normalization_type") != "linear":
        print("WARNING: loudnorm fell back to dynamic mode; listen to the result", flush=True)
    return aac_peak_check(P)


def aac_peak_check(P):
    """AAC encoding can lift the true peak a little. Encode the mix the way the final file is encoded, measure it,
    and if the peak passes -1.5 dBTP, add an oversampled limiter (first at -1.9 dBFS) to a new WAV and check again."""
    cur, lim_db = P["audio_final"], -1.9
    for k in range(4):
        test = P["aac_check"] if k == 0 else P["aac_check"].replace(".m4a", f"_{k}.m4a")
        C.refuse_existing(test)
        ffmpeg(["-v", "error"] + C.FFMPEG_FILE_IN + ["-i", cur, "-c:a", "aac", "-b:a", "256k", "-ar", str(SR),
                                                     "-n", test], check=True)
        m = C.ebur128(test)
        print(f"AAC check: I {m['I']:.2f} LUFS, true peak {m['TP']:.2f} dBTP", flush=True)
        if m["TP"] <= -1.5:
            return cur, m
        new = P["audio_final"].replace(".wav", f"_peaklimited{'' if k == 0 else k}.wav")
        C.refuse_existing(new)
        ffmpeg(["-v", "error"] + C.FFMPEG_FILE_IN + ["-i", P["audio_final"], "-af", limiter(lim_db), "-ar", str(SR),
                                                     "-c:a", "pcm_f32le", "-n", new], check=True)
        print(f"peak limiter at {lim_db:.2f} dBFS -> {os.path.basename(new)}", flush=True)
        cur = new
        lim_db -= (m["TP"] + 1.6) + 0.1
    die("the true peak stays above -1.5 dBTP after four limiter passes; lower \"sfx_under_lu\" or check the source")


# ------------------------------------------------------------------ main
def out_name(spec, variant):
    v = f"{variant} {spec['version']}" if variant else spec["version"]
    return os.path.join(spec["_out"], f"{spec['id']} {spec['name']} - {v}.mp4")


def prepare(spec):
    A, V, n_body = timeline(spec)
    words = load_words(spec, A)
    chunks = chunk_words(spec, words)
    T = spec["title"]
    items, bar, s = build_block(T["lines"], T.get("kicker", ""), T.get("size", 104), cy=T.get("cy", 430),
                                halo=tuple(T["halo"]) if T.get("halo") else None)
    return A, V, n_body, words, chunks, {"items": items, "bar": bar, "d": T.get("d", 3.2), "size": s}


def print_plan(spec, A, V, n_body, n_end, chunks, title):
    speech = sum(s["out"] - s["in"] for s in spec["segments"])
    print(f"source {SRC_W}x{SRC_H} at {FPS_STR} fps")
    print(f"body {n_body / FPS:.2f} s + end card {n_end / FPS:.2f} s = {(n_body + n_end) / FPS:.2f} s; "
          f"title size {title['size']} px")
    for k, (a, v) in enumerate(zip(A, V)):
        print(f"  segment {k}: audio {a['fi'] / FPS:.2f}-{a['fo'] / FPS:.2f}  picture {v['fi'] / FPS:.2f}-"
              f"{v['fo'] / FPS:.2f}  at {a['o0'] / FPS:.2f} s in the short")
    for sh in spec["shots"]:
        o = src_to_out(A, max(sh["from"], A[0]["fi"] / FPS))
        if o is not None:
            print(f"  shot from source {sh['from']:.2f} s (at {o:.2f} s in the short): h {sh['h']}, x {sh['x']}, "
                  f"y0 {sh.get('y0', 0)}{', follow' if sh.get('track') else ''}")
    jumps = len(spec["segments"]) - 1
    if jumps > 2:
        print(f"WARNING: {jumps} jump cuts; the method allows at most 2 (template/MOMENTS.md)")
    if not 18 <= speech <= 32:
        print(f"note: {speech:.1f} s of speech; the method aims for 18 to 32 s")
    for sh in spec["shots"]:
        if sh.get("cap_base", spec.get("caption_base", 1232)) > 1460:
            print("WARNING: a caption baseline below y 1460 runs into the app's own caption and buttons")
            break
    print("captions:")
    for c in chunks:
        print(f"  {c['t0']:6.2f}-{c['t1']:6.2f}  {c['text']}")


def main():
    global FONT_PATH
    ap = argparse.ArgumentParser(description="Build one vertical talk short from a spec file.")
    ap.add_argument("spec")
    ap.add_argument("--captions", action="store_true", help="check the spec and print the plan; write nothing")
    ap.add_argument("--preview", help="comma-separated output times, e.g. 0.5,6,14,end+0.5")
    ap.add_argument("--tag", default="p1", help="name part of the preview sheet")
    ap.add_argument("--guides", action="store_true", help="draw the face box, caption line and safe edge")
    ap.add_argument("--variant", help="render or preview only this end card")
    ap.add_argument("--font", help="font file (default: fonts/Barlow-SemiBold.ttf)")
    ap.add_argument("--allow-absolute", action="store_true",
                    help="your own spec may name files outside its folder")
    a = ap.parse_args()

    spec = load_spec(a.spec, a.allow_absolute)
    FONT_PATH = C.find_font(a.font)
    set_rate_and_size(spec)
    cards = spec.get("end_cards", {}) if spec.get("end_d", 3.6) > 0 else {}
    variants = (spec.get("variants", list(cards)) if cards else []) or [None]
    if a.variant:
        if a.variant not in cards:
            die(f"--variant {a.variant!r} is not in \"end_cards\" ({', '.join(cards) or 'none'})")
        variants = [a.variant]
    n_end = round(spec.get("end_d", 3.6) * FPS) if cards else 0
    A, V, n_body, words, chunks, title = prepare(spec)
    print_plan(spec, A, V, n_body, n_end, chunks, title)
    if a.captions:
        return
    work = spec["_work"]
    os.makedirs(work, exist_ok=True)
    caption_sprites(chunks, spec.get("caption_size", 84))
    base_y = spec.get("caption_base", 1232)
    credits = spec.get("credits", [])
    ECs = {v: build_endcard(cards[v], credits) for v in variants if v}
    LBL = build_label(spec["label"])
    for v, EC in ECs.items():
        for it in EC["slam"]:
            if "size" in it:
                print(f"  end card {v}: {it['text']!r} at {it['size']} px")
        print(f"  end card {v}: text from y {EC['extent'][0]:.0f} to {EC['extent'][1]:.0f}")

    def cap_base(sh):
        return sh.get("cap_base", base_y)

    if a.preview:
        outp = os.path.join(work, f"preview_{spec['version']}_{C.safe_label(a.tag, 'tag')}.jpg")
        C.refuse_existing(outp)
        cells = []
        last_src = V[-1]["fo"] - 1
        for ts in a.preview.split(","):
            ts = ts.strip()
            if ts.startswith("end"):
                if not ECs:
                    die("this spec has no end card")
                lt = float(ts[4:] or 0)
                src = next(decode(spec, last_src, 1))
                f, sh = body_frame(spec, src, last_src)
                for v, EC in ECs.items():
                    fr = endcard_base(f, int(lt * FPS), n_end)
                    draw_endcard(fr, lt, EC)
                    cells.append((f"end+{lt:.2f} {v}", fr))
                continue
            t = float(ts)
            fo = int(round(t * FPS))
            vs = next((v for v in V if v["o0"] <= fo < v["o0"] + v["fo"] - v["fi"]), None)
            if vs is None:
                die(f"--preview {t}: outside the body (0 to {n_body / FPS:.2f} s)")
            fs = vs["fi"] + fo - vs["o0"]
            src = next(decode(spec, fs, 1))
            f, sh = body_frame(spec, src, fs)
            draw_label(f, LBL)
            draw_title(f, fo / FPS, title)
            draw_caption(f, fo / FPS, chunks, cap_base(sh))
            if a.guides:
                f = draw_guides(f, cap_base(sh))
            cells.append((f"{t:.2f}s (source {fs / FPS:.2f})", f))
        cw = 540
        sheet = Image.new("RGB", (cw * min(4, len(cells)), 984 * ((len(cells) + 3) // 4)), (25, 25, 25))
        lf = C.ui_font(16)
        for i, (lab, fr) in enumerate(cells):
            im = Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).resize((cw, 960), Image.LANCZOS)
            sheet.paste(im, ((i % 4) * cw, (i // 4) * 984 + 24))
            ImageDraw.Draw(sheet).text(((i % 4) * cw + 6, (i // 4) * 984 + 4), lab, fill=(255, 220, 80), font=lf)
        sheet.save(outp, quality=90)
        print("wrote", outp)
        return

    # full render: check every output and work file first, so a run never stops half way on an existing file
    ver = spec["version"]
    P = work_paths(work, ver)
    finals = {v: out_name(spec, v) for v in variants}
    vids = {v: os.path.join(work, f"video_{v or 'plain'}_{ver}.mp4") for v in variants}
    C.refuse_existing(*P.values(), *finals.values(), *vids.values(),
                      P["audio_final"].replace(".wav", "_peaklimited.wav"))
    os.makedirs(spec["_out"], exist_ok=True)
    audio, aac = build_audio(spec, A, n_body, n_end, P)

    encs = {}
    for v in variants:
        encs[v] = subprocess.Popen(
            [C.tool("ffmpeg"), "-nostdin", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
             "-r", FPS_STR, "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264",
             "-profile:v", "high", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
             "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-threads", "6", "-n",
             vids[v]], stdin=subprocess.PIPE)
    fo = 0
    last = None
    for vs in V:
        n = vs["fo"] - vs["fi"]
        if vs["o0"] != fo:
            die(f"picture timeline gap at frame {fo} vs {vs['o0']}")
        for i, src in enumerate(decode(spec, vs["fi"], n)):
            f, sh = body_frame(spec, src, vs["fi"] + i)
            last = f.copy()
            draw_label(f, LBL)
            draw_title(f, fo / FPS, title)
            draw_caption(f, fo / FPS, chunks, cap_base(sh))
            b = np.clip(f, 0, 255).astype(np.uint8).tobytes()
            for v in variants:
                encs[v].stdin.write(b)
            fo += 1
        print(f"segment done, frame {fo}/{n_body}", flush=True)
    for k in range(n_end):
        base = endcard_base(last, k, n_end)
        for v in variants:
            fr = base.copy()
            draw_endcard(fr, k / FPS, ECs[v])
            encs[v].stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    for v in variants:
        encs[v].stdin.close()
        encs[v].wait()
    for v in variants:
        ffmpeg(["-v", "error"] + C.FFMPEG_FILE_IN + ["-i", vids[v]] + C.FFMPEG_FILE_IN +
               ["-i", audio, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                "-ar", str(SR), "-movflags", "+faststart", "-n", finals[v]], check=True)
        print("wrote", finals[v], flush=True)
    meta = {"spec": os.path.basename(spec["_path"]), "fps": FPS_STR, "frames": n_body + n_end,
            "duration": round((n_body + n_end) / FPS, 3), "body_end": round(n_body / FPS, 3),
            "title_d": title["d"], "loudness_aac_check": aac,
            "chunks": [{"t0": round(c["t0"], 3), "t1": round(c["t1"], 3), "text": c["text"]} for c in chunks],
            "finals": {str(v): os.path.basename(p) for v, p in finals.items()}}
    with open(P["render"], "x", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1)
    print("wrote", P["render"])


if __name__ == "__main__":
    main()
