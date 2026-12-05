"""The events and shot-list writer: ONE time source for the picture (page/events.js) and the sound (events.json).

  python -X utf8 scripts/events.py <project>
  python -X utf8 scripts/events.py <project> --no-onsets     (skip the onset fit, keep whisper's spacing)

Reads ad.json (shots, events, captions, overlays, checks), timing.json (assemble.py) and, when it exists,
words_whisper.json (words.py). Writes events.json and page/events.js (window.EV), both regenerated on every run.

Word times: each line's first word is the exact line start from timing.json (whisper pulls first words early into the
pause before them). The other words keep whisper's spacing, shifted as one block by the amount (-0.3 to +1.0 s) that
puts the most of them within 0.05 s of a spectral onset of the finished voice, staying inside the line. Lines whisper
did not hear word for word, and every line of a placeholder (silent) voice, get times estimated from word lengths.

Anchors (shots, events, captions, sound cues): see common.Anchors, e.g. "line:5-0.05", "word:11:3+0.10",
"words:11:8:14", "shot:s04-0.18", "ev:QOUT", {"min": ["end:3+0.18", "shot:s04-0.18"]}.
"""
import argparse
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

SIZES = {"V": [1152, 2048], "L": [2048, 1152]}
CAM_A, CAM_B = [0.50, 0.46, 1.02], [0.50, 0.42, 1.10]


def estimate(line):
    """Word starts spread over the line by word length (+ a little for punctuation pauses)."""
    ws = line["text"].split()
    w = [len(re.sub(r"[^\w']", "", x)) + 1.5 + (2.5 if re.search(r'[.,:;?!]"?$', x) else 0) for x in ws]
    tot, acc, out = sum(w), 0.0, []
    for x in w:
        out.append(line["start"] + (line["end"] - line["start"]) * acc / tot)
        acc += x
    return out


def onsets(wav):
    import soundfile as sf
    from scipy.signal import stft
    x, sr = sf.read(str(wav), always_2d=True)
    x = x.mean(axis=1)
    if np.max(np.abs(x)) < 1e-4:
        return None
    f, t, Z = stft(x, sr, nperseg=1024, noverlap=1024 - int(0.005 * sr))
    S = np.log1p(np.abs(Z) * 50)
    fl = np.convolve(np.maximum(0, np.diff(S, axis=1)).sum(axis=0), np.ones(5) / 5, "same")
    thr = np.percentile(fl, 75)
    return t[1:][[k for k in range(6, len(fl) - 6) if fl[k] > thr and fl[k] == fl[k - 6:k + 7].max()]]


def word_times(T, rows, ons):
    """{n: [word starts]} and a per-line note."""
    lines = T["lines"]
    counts = [len(l["text"].split()) for l in lines]
    groups = {}
    if rows and sum(counts) == len(rows):
        i = 0
        for l, c in zip(lines, counts):
            groups[l["n"]] = rows[i:i + c]
            i += c
    elif rows:
        used = set()
        for l, c in zip(lines, counts):
            g = [k for k, r in enumerate(rows) if k not in used and l["start"] - 0.45 <= r["s"] < l["end"] + 0.05]
            if len(g) == c:
                used.update(g)
                groups[l["n"]] = [rows[k] for k in g]
    W, note = {}, {}
    for l, c in zip(lines, counts):
        n, s, e = l["n"], l["start"], l["end"]
        if n not in groups or c < 2:
            W[n] = [round(v, 2) for v in estimate(l)]
            note[n] = "estimated" if n not in groups else "one word"
            continue
        ws = np.array([r["s"] for r in groups[n]])
        block = s - ws[0]
        best = None
        if ons is not None:
            for sh in np.arange(-0.3, 1.0, 0.01):
                cand = ws + sh
                if cand[-1] > e - 0.12 or cand[1] < s + 0.08:
                    continue
                key = (int(sum(np.min(np.abs(ons - v)) < 0.05 for v in cand[1:])), -abs(sh - block))
                if best is None or key > best[0]:
                    best = (key, sh)
        sh = best[1] if best else block
        W[n] = [round(s, 2)] + [round(float(v + sh), 2) for v in ws[1:]]
        # keep the order strict (a squeezed fit can tie two starts)
        for k in range(1, len(W[n])):
            if W[n][k] <= W[n][k - 1]:
                W[n][k] = round(W[n][k - 1] + 0.02, 2)
        note[n] = f"whisper, shift {sh:+.2f}" + (f", {best[0][0]}/{c - 1} on an onset" if best else "")
    return W, note


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--no-onsets", action="store_true")
    a = ap.parse_args()
    P = C.Project(a.project)
    ad, T = P.ad(), P.timing()
    D = float(T["duration"])
    rows = C.load_json(P.words_path) if P.words_path.exists() else None
    vpath = P.audio_src("voice")
    ons = None if (a.no_onsets or not rows or not vpath or not vpath.exists()) else onsets(vpath)
    W, note = word_times(T, rows, ons)
    for n in sorted(W):
        print(f"   line {n:2d}: {note[n]}")

    # ---------------------------------------------------------------- shots
    SH, SHOTS, SHOTDATA = {}, [], {}
    res = C.Anchors(T, W, SH)
    try:
        from PIL import Image
    except ImportError:
        Image = None
    for sh in ad["shots"]:
        t0 = res(sh["at"])
        SH[sh["id"]] = t0
        SHOTS.append([sh["id"], round(t0, 3), sh.get("kind", "cut")])
        src = sh.get("src", sh["id"] + ".jpg")
        size = sh.get("size", "V")
        sz = SIZES.get(size, size) if isinstance(size, str) else size
        f = P.assets / src
        if Image is not None and f.exists():
            with Image.open(f) as im:
                sz = list(im.size)
        cam = sh.get("cam", {})
        SHOTDATA[sh["id"]] = {"src": src, "sz": sz, "a": cam.get("a", CAM_A), "b": cam.get("b", CAM_B),
                              "grade": sh.get("grade", "day"), "place": sh.get("place"),
                              **{k: sh[k] for k in ("beat", "sound", "pan") if k in sh}}
    assert SHOTS[0][1] == 0.0, "the first shot must start at 0"
    for x, y in zip(SHOTS, SHOTS[1:]):
        assert y[1] > x[1], f"shots out of order: {x} then {y}"
    assert SHOTS[-1][1] < D - 0.3, "the last shot starts after the end"

    # ---------------------------------------------------------------- events (in the order written)
    E = {"D": D, "w": {str(k): v for k, v in W.items()}, "s": {str(l["n"]): l["start"] for l in T["lines"]},
         "e": {str(l["n"]): l["end"] for l in T["lines"]}, "SHOTS": SHOTS, "SHOTDATA": SHOTDATA,
         "WHIP": float(ad.get("whip", 0.40)), "FADE": float(ad.get("fade", 0.34)),
         "CUTS": [s[1] for s in SHOTS[1:]]}
    res = C.Anchors(T, W, SH, E)
    for k, v in ad.get("events", {}).items():
        if k.startswith("_"):
            continue
        E[k] = res(v)

    # ---------------------------------------------------------------- captions
    text = {l["n"]: l["text"].split() for l in T["lines"]}
    CAPS = []
    for c in ad.get("captions", []):
        n = int(c["line"])
        a0, b0 = c.get("words", [0, len(text[n])])
        tx = " ".join(text[n][a0:b0])
        times = W[n][a0:b0]
        start = res(c["start"]) if "start" in c else round((W[n][a0] - 0.05) if a0 else (W[n][0] - 0.04), 3)
        end = res(c["end"]) if "end" in c else round(T["lines"][n - 1]["end"] + float(c.get("tail", 0.06)), 3)
        CAPS.append({"tx": tx, "t": times, "a": start, "b": end, "g": c.get("gold", [])})
    E["CAPS"] = CAPS

    # ---------------------------------------------------------------- checks
    bad = 0
    for n, ws in W.items():
        if any(ws[j] >= ws[j + 1] for j in range(len(ws) - 1)):
            print(f"  CHECK: word times of line {n} are not increasing: {ws}"); bad += 1
    for c in CAPS:
        if c["b"] <= c["a"]:
            print(f"  CHECK: caption '{c['tx']}' ends before it starts"); bad += 1
    for x, op, y in ad.get("checks", []):
        vx, vy = res(x), res(y)
        ok = vx < vy if op == "<" else vx > vy
        if not ok:
            print(f"  CHECK FAILED: {x} ({vx}) {op} {y} ({vy})"); bad += 1

    # rounding for a compact file
    for k, v in list(E.items()):
        if isinstance(v, float):
            E[k] = round(v, 3)
        elif isinstance(v, list) and v and isinstance(v[0], float):
            E[k] = [round(x, 3) for x in v]
    C.write_json(P.events_path, E)
    (P.page / "events.js").write_text("window.EV=" + __import__("json").dumps(E) + ";", encoding="utf-8")

    print(f"wrote {P.events_path.name} and {P.page.name}/events.js: {len(E)} keys, {len(SHOTS)} shots, "
          f"{len(CAPS)} captions, D = {D:.2f} s")
    for s in SHOTS:
        print(f"  {s[0]:12s} {s[1]:6.2f} {s[2]:5s} {SHOTDATA[s[0]]['place'] or ''}")
    early = sorted({0.0, *[s[1] for s in SHOTS if s[1] < 3.0],
                    *[v for k, v in E.items() if k not in ("D", "WHIP", "FADE") and isinstance(v, float) and v < 3.0],
                    *[x for k, v in E.items() if k not in ("CUTS",) and isinstance(v, list) and v and isinstance(v[0], (int, float))
                      for x in v if x < 3.0]})
    gaps = [round(b - a, 2) for a, b in zip(early, early[1:] + [3.0])]
    print(f"  first 3 s: {len(early)} visual changes, longest still stretch {max(gaps):.2f} s (aim for 0.7 s or less)")
    if not 32.0 <= D <= 40.0:
        print(f"  NOTE: {D:.1f} s is outside the 32 to 40 s window")
    if bad:
        raise SystemExit(f"{bad} check(s) failed (events were written; fix ad.json and run again)")


if __name__ == "__main__":
    main()
