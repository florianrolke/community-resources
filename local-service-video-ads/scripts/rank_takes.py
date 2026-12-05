"""Rank the voice takes of every line (read-only on the takes). Writes <project>/takes-ranking.json.

  python -X utf8 scripts/rank_takes.py <project>                       every take folder in <project>/takes
  python -X utf8 scripts/rank_takes.py <project> --takes a b c --lines 3,4,14
  python -X utf8 scripts/rank_takes.py <project> --whisper-model base.en   (smaller, faster download)

For each take: the read-back (faster-whisper hears the take; it must match the line word for word), the pace in
syllables per second (on the take with long pauses shortened), and the pitch range in semitones (10th to 90th
percentile of a YIN pitch track). Pick rule: read-back matches; pace inside 4.0 to 5.9 syllables per second if any
take is; then the most pitch movement (counted up to 9 semitones), minus a small penalty for pace far from 4.8.
Aim for 7 semitones or more on narration lines; a flat take sounds bored even when every word is right.

The first run downloads the whisper model (small.en by default) into your Hugging Face cache.
"""
import argparse
import json
import sys
from math import gcd
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

SR = 48000


def load(p, sr_out=SR):
    x, sr = sf.read(str(p), dtype="float64", always_2d=True)
    x = x.mean(axis=1)
    if sr != sr_out:
        g = gcd(sr_out, sr)
        x = resample_poly(x, sr_out // g, sr // g)
    return x


def trim(x, thr_db=-42, pad=0.03):
    win = int(0.01 * SR)
    e = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, "same"))
    idx = np.where(e > 10 ** (thr_db / 20) * np.max(e))[0]
    a, b = max(0, idx[0] - int(pad * SR)), min(len(x), idx[-1] + int(0.08 * SR))
    return x[a:b].copy()


def tight_len(y, maxpause=0.28):
    win = int(0.02 * SR)
    e = np.sqrt(np.convolve(y ** 2, np.ones(win) / win, "same"))
    quiet = e < 10 ** (-36 / 20) * np.max(e)
    cut, i, n, pauses = 0, 0, len(y), []
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) / SR >= 0.16 and i > 0.05 * SR and j < n - 0.05 * SR:
                pauses.append(round((j - i) / SR, 2))
                cut += max(0, (j - i) - int(maxpause * SR))
            i = j
        else:
            i += 1
    return (n - cut) / SR, pauses


def yin_f0(x, sr=16000, fmin=65, fmax=320, hop=0.01, win=0.04, thr=0.15):
    n, h = int(win * sr), int(hop * sr)
    tmin, tmax = int(sr / fmax), int(sr / fmin)
    out = []
    peak = np.max(np.abs(x)) if len(x) else 0
    for i in range(0, len(x) - n - tmax, h):
        fr = x[i:i + n + tmax]
        if np.sqrt(np.mean(fr[:n] ** 2)) < 0.01 * peak:
            continue
        d = np.array([np.sum((fr[:n] - fr[tau:tau + n]) ** 2) for tau in range(tmax + 1)])
        cm = np.ones_like(d)
        cs = np.cumsum(d[1:])
        cm[1:] = d[1:] * np.arange(1, tmax + 1) / np.maximum(cs, 1e-12)
        cand = np.where(cm[tmin:] < thr)[0]
        if len(cand) == 0:
            continue
        tau = cand[0] + tmin
        while tau + 1 <= tmax and cm[tau + 1] < cm[tau]:
            tau += 1
        out.append(sr / tau)
    return np.array(out)


def pick(res_n):
    pool = {k: v for k, v in res_n.items() if k != "pick"}
    cands = {k: v for k, v in pool.items() if v["ok"] and 4.0 <= v["sps"] <= 5.9} or \
            {k: v for k, v in pool.items() if v["ok"]}
    if not cands:
        return None
    return max(cands, key=lambda k: min(cands[k]["st_range"], 9.0) - 0.15 * abs(cands[k]["sps"] - 4.8))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--takes", nargs="*")
    ap.add_argument("--lines")
    ap.add_argument("--whisper-model", default="small.en")
    ap.add_argument("--no-whisper", action="store_true", help="skip the read-back (every take counts as matching)")
    a = ap.parse_args()
    P = C.Project(a.project)
    ad = P.ad()
    takes = a.takes or (sorted(d.name for d in P.takes.iterdir() if d.is_dir()) if P.takes.exists() else [])
    if not takes:
        raise SystemExit(f"no take folders in {P.takes}: run voice_takes.py first")
    only = {int(x) for x in a.lines.split(",")} if a.lines else None
    model = None
    if not a.no_whisper:
        from faster_whisper import WhisperModel
        model = WhisperModel(a.whisper_model, device="cpu", compute_type="int8", cpu_threads=4)
    out_p = P.root / "takes-ranking.json"
    res = C.load_json(out_p) if out_p.exists() else {}
    for line in ad["lines"]:
        n = int(line["n"])
        if only and n not in only:
            continue
        syl = int(line.get("syllables", C.syllables(line["text"])))
        r = {}
        for k in takes:
            p = P.takes / k / f"{n:02d}.wav"
            if not p.exists():
                continue
            x = load(p)
            L, pauses = tight_len(trim(x))
            x16 = load(p, 16000)
            f0 = yin_f0(x16)
            st = 12 * np.log2(f0 / np.median(f0)) if len(f0) else np.array([0.0])
            rec = p.with_suffix(".json")
            text = json.loads(rec.read_text(encoding="utf-8"))["text"] if rec.exists() else line["text"]
            heard = ""
            if model is not None:
                segs, _ = model.transcribe(x16.astype(np.float32), beam_size=5, language="en", vad_filter=False)
                heard = " ".join(s.text.strip() for s in segs)
            ok = True if model is None else C.normalize(heard) == C.normalize(text)
            r[k] = {"len": round(L, 2), "sps": round(syl / L, 2), "st_std": round(float(np.std(st)), 2),
                    "st_range": round(float(np.percentile(st, 90) - np.percentile(st, 10)), 2), "pauses": pauses,
                    "ok": ok, "heard": heard}
        if not r:
            continue
        r["pick"] = pick(r)
        res[str(n)] = r
        print(f"line {n:02d}  pick={r['pick']}   {line['text']}")
        for k, v in r.items():
            if k == "pick":
                continue
            print(f"   {k:4s} len {v['len']:4.2f}  syl/s {v['sps']:4.2f}  range {v['st_range']:5.2f} st  "
                  f"pauses {v['pauses']}  {'OK' if v['ok'] else 'MISMATCH: ' + v['heard']}")
        if r["pick"] and r[r["pick"]]["st_range"] < 7.0:
            print(f"   note: the pick moves {r[r['pick']]['st_range']} st; voice more takes if the line sounds flat")
        if r["pick"] is None:
            print("   no take reads back word for word: voice more takes (or simplify the line)")
    C.write_json(out_p, res)
    print("->", out_p)


if __name__ == "__main__":
    main()
