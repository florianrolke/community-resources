"""Rank the takes of every line and copy the pick to <reel>/voice/<n>.wav.

  python -X utf8 scripts/pick_takes.py <reel>                     rank (needs faster-whisper) and pick
  python -X utf8 scripts/pick_takes.py <reel> --take b            use take b for every line (no ranking)
  python -X utf8 scripts/pick_takes.py <reel> 3=c 12=a            set single lines by hand (with or without ranking)
  python -X utf8 scripts/pick_takes.py <reel> --lines 5,6 --takes d,e,f    pick again for some lines, from new takes
  python -X utf8 scripts/pick_takes.py <reel> --partial           go ahead although some takes are missing

Rule: the take must read back word for word (offline Whisper); among those, the one with the most pitch movement wins
(a livelier read), up to 9 semitones. For a deadpan line you want the flattest take instead: mark the line in reel.json
with "pick": "flat". It prints how many takes it ranked for each line, and writes the ranking to takes/ranking.json
(ranking-v2.json on the next run, and so on).

Before it copies anything it checks the takes: every line it picks for must have every take (all take folders, or the
ones named with --takes). If any is missing it lists them and stops (run voice_takes.py again, or add --partial).

A line that already has a voice file is kept, unless you name it (--lines, or n=x). Then the new pick is written as
voice/<n>-v2.wav (then -v3 ...) and assemble.py uses the newest one, so nothing has to be moved or edited by hand.
"""
import os
import shutil
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Reel, cli, next_free, norm, safe_id, write_json  # noqa: E402


def load16(p):
    x, sr = sf.read(str(p), dtype="float64", always_2d=True)
    x = x.mean(axis=1)
    from math import gcd
    g = gcd(16000, sr)
    return resample_poly(x, 16000 // g, sr // g)


def pitch_range(x, sr=16000, fmin=65, fmax=320):
    """p10 to p90 range of a simple YIN pitch track, in semitones."""
    n, h = int(0.04 * sr), int(0.01 * sr)
    tmin, tmax = int(sr / fmax), int(sr / fmin)
    f0 = []
    for i in range(0, len(x) - n - tmax, h):
        fr = x[i:i + n + tmax]
        if np.sqrt(np.mean(fr[:n] ** 2)) < 0.01 * np.max(np.abs(x)):
            continue
        d = np.array([np.sum((fr[:n] - fr[tau:tau + n]) ** 2) for tau in range(tmax + 1)])
        cm = np.ones_like(d); cs = np.cumsum(d[1:]); cm[1:] = d[1:] * np.arange(1, tmax + 1) / np.maximum(cs, 1e-12)
        c = np.where(cm[tmin:] < 0.15)[0]
        if len(c):
            f0.append(sr / (c[0] + tmin))
    if len(f0) < 3:
        return 0.0
    st = 12 * np.log2(np.array(f0) / np.median(f0))
    return float(np.percentile(st, 90) - np.percentile(st, 10))


def main():
    pos, opt = cli(__doc__, valued=("--take", "--takes", "--lines"), flags=("--partial",), npos=(1, 999))
    args = [a for a in pos if "=" not in a]
    if len(args) != 1:
        print(__doc__)
        sys.exit(2)
    R = Reel(args[0])
    reel = R.data()
    manual = {safe_id(k, "line n"): safe_id(v, "take") for k, v in (a.split("=", 1) for a in pos if "=" in a)}
    one = safe_id(opt["--take"], "take") if "--take" in opt else None
    takes = sorted(p.name for p in R.takes.iterdir() if p.is_dir()) if R.takes.exists() else []
    takes = [safe_id(t, "take folder") for t in takes]
    if "--takes" in opt:
        asked = [safe_id(t, "take") for t in opt["--takes"].split(",") if t]
        unknown = [t for t in asked if t not in takes]
        if unknown:
            raise SystemExit(f"no take folder {', '.join(unknown)} in {R.takes}")
        takes = asked
    named = set(opt["--lines"].split(",")) if "--lines" in opt else set()
    named |= set(manual)

    # which lines get a pick now, and are their takes complete?
    todo = []
    for l in reel["lines"]:
        n = str(l["n"])
        if named and n not in named:
            continue
        if R.voice_file(l) and R.voice_file(l).exists() and n not in named:
            print(f"line {n}: {R.voice_file(l).relative_to(R.root).as_posix()} exists, kept")
            continue
        todo.append(l)
    need = {str(l["n"]): ([manual[str(l["n"])]] if str(l["n"]) in manual else [one] if one else takes) for l in todo}
    missing = {n: [t for t in ts if not (R.takes / t / f"{n}.wav").exists()] for n, ts in need.items()}
    missing = {n: m for n, m in missing.items() if m}
    if missing and not opt.get("--partial"):
        print("takes missing, nothing copied:")
        for n, m in missing.items():
            print(f"  line {n}: no take {', '.join(m)}")
        raise SystemExit("run voice_takes.py again for these (it fills the gaps), or pick with --partial")
    if not todo:
        print("nothing to pick")
        return

    model = None
    if any(str(l["n"]) not in manual for l in todo) and not one:
        try:
            os.environ.setdefault("HF_HUB_OFFLINE", "0")
            from faster_whisper import WhisperModel
            model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
        except ImportError:
            raise SystemExit("faster-whisper is not installed: pip install faster-whisper, or pick by hand (--take b, or 3=c)")
    ranking = {}
    R.voice.mkdir(exist_ok=True)
    for l in todo:
        n = str(l["n"])
        pick = manual.get(n) or one
        if not pick:
            res = {}
            for tk in takes:
                p = R.takes / tk / f"{n}.wav"
                if not p.exists():
                    continue
                x = load16(p)
                segs, _ = model.transcribe(x.astype(np.float32), beam_size=5, language="en", vad_filter=False)
                heard = " ".join(s.text.strip() for s in segs)
                res[tk] = {"ok": norm(heard) == norm(l.get("say", l["text"])), "range": round(pitch_range(x), 2), "heard": heard}
            if not res:
                raise SystemExit(f"line {n}: no takes in {R.takes}")
            ok = {k: v for k, v in res.items() if v["ok"]} or res
            flat = l.get("pick") == "flat"
            pick = (min if flat else max)(ok, key=lambda k: ok[k]["range"] if flat else min(ok[k]["range"], 9.0))
            ranking[n] = {"pick": pick, "takes": res}
            bad = [k for k, v in res.items() if not v["ok"]]
            print(f"line {n}: pick {pick} of {len(res)} take(s) ranked" + (f"   (did not read back: {', '.join(bad)})" if bad else ""))
        src = R.takes / pick / f"{n}.wav"
        if not src.exists():
            raise SystemExit(f"line {n}: no take {pick} ({src})")
        dst = next_free(R.voice / f"{n}.wav")
        shutil.copy2(src, dst)
        print(f"line {n}: take {pick} -> voice/{dst.name}" + ("  (newest version: assemble.py uses it)" if dst.name != f"{n}.wav" else ""))
        if l.get("file"):
            print(f"  note: line {n} has \"file\": \"{l['file']}\" in reel.json, which wins over voice/; remove it to use this pick")
    if ranking:
        write_json(next_free(R.takes / "ranking.json"), ranking)


if __name__ == "__main__":
    main()
