"""Word start times for every line, from the assembled voice (offline faster-whisper): <reel>/words.json.

  python -X utf8 scripts/words.py <reel>

Each line is transcribed on its own (its stretch of voice-track.wav from timing.json, plus 0.1 s on each side), and
the words Whisper heard are compared with the line's spoken text word by word, after both are normalized ("100" and
"one hundred", "11th" and "eleventh", "$10,000" and "ten thousand dollars" count as the same). A word that matches
takes Whisper's time; a word that does not is placed between its matched neighbors. The first word of every line is set
to the line's real start (Whisper often puts it inside the pause before).

It prints every row next to the words it heard. A line marked CHECK has words that did not match: listen to that line
and fix its row by hand in words.json if a time is off. words.json is rebuilt in place every time you run this, so run
it after every assemble.py and make hand fixes last (or keep them in another file and point reel.json "words" at it;
events.py tells you when a row no longer fits the voice track).
"""
import difflib
import sys
from math import gcd
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Reel, cli, estimate_words, norm, write_json  # noqa: E402


def onset(db, t, e, thr=-28.0):
    """Whisper often starts a word at the end of the pause before it: move the start past any quiet stretch."""
    k, k_end = int(t * 100), int(e * 100)
    while k < k_end - 1 and k < len(db) and db[k] < thr:
        k += 1
    return k / 100 if k / 100 - t >= 0.06 else t


def align(text, heard, start, end, db=None):
    """Word starts for the words of `text` from Whisper's (start, end, word) list; returns (times, unmatched words)."""
    words = text.split()
    tw = []                                  # (normalized token, index of its word in `text`)
    for i, w in enumerate(words):
        for t in norm(w) or [w.lower()]:
            tw.append((t, i))
    ht = []                                  # (normalized token, time)
    for s, e, w in heard:
        if db is not None:
            s = onset(db, s, e)
        toks = norm(w)
        for k, t in enumerate(toks):
            ht.append((t, s + (e - s) * k / max(len(toks), 1)))
    sm = difflib.SequenceMatcher(a=[t for t, _ in tw], b=[t for t, _ in ht], autojunk=False)
    got = {}
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            i = tw[a + k][1]
            if i not in got:
                got[i] = ht[b + k][1]
    est = estimate_words({"text": text, "start": start, "end": end})
    times = []
    for i in range(len(words)):
        times.append(got.get(i))
    unmatched = [words[i] for i in range(len(words)) if times[i] is None]
    times[0] = start
    # fill gaps between matched neighbors, in proportion to the estimate
    for i in range(len(words)):
        if times[i] is None:
            j = next((k for k in range(i + 1, len(words)) if times[k] is not None), None)
            lo, elo = times[i - 1], est[i - 1]
            hi, ehi = (times[j], est[j]) if j is not None else (end, end)
            times[i] = lo + (hi - lo) * (est[i] - elo) / max(ehi - elo, 1e-6)
    for i in range(1, len(times)):           # strictly increasing, inside the line
        times[i] = min(max(times[i], times[i - 1] + 0.04), end - 0.02 * (len(times) - i))
    return [round(t, 3) for t in times], unmatched


def main(folder):
    R = Reel(folder)
    T = R.timing()
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise SystemExit("faster-whisper is not installed: pip install faster-whisper (or write words.json by hand)")
    x, sr = sf.read(str(R.root / "voice-track.wav"), dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    g = gcd(16000, sr)
    x = resample_poly(x, 16000 // g, sr // g).astype(np.float32)
    m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
    h = 160                                  # 10 ms frames, for moving word starts past pauses
    e = np.sqrt(np.convolve(x ** 2, np.ones(h) / h, "same")[::h])
    out, check = {}, []
    for l in T["lines"]:
        n = str(l["n"])
        a = max(0.0, l["start"] - 0.1)
        seg = x[int(a * 16000):int((l["end"] + 0.1) * 16000)]
        segs, _ = m.transcribe(seg, word_timestamps=True, beam_size=5, language="en", vad_filter=False,
                               condition_on_previous_text=False)
        heard = [(a + w.start, a + w.end, w.word.strip()) for s in segs for w in s.words]
        k0, k1 = int(l["start"] * 100), int(l["end"] * 100) + 1
        db = np.full(len(e), -99.0)
        db[k0:k1] = 20 * np.log10(e[k0:k1] / (e[k0:k1].max() + 1e-9) + 1e-9)
        row, unmatched = align(l["text"], heard, l["start"], l["end"], db)
        out[n] = row
        same = norm(" ".join(w for _, _, w in heard)) == norm(l["text"])
        flag = "ok   " if same else "CHECK"
        if not same:
            check.append(n)
        print(f"line {n:>3} {flag} {l['text']}")
        print(f"            heard: {' '.join(w for _, _, w in heard)}")
        print(f"            row:   {' '.join(f'{t:.2f}' for t in row)}" + (f"   (placed between neighbors: {' '.join(unmatched)})" if unmatched else ""))
    out["_timing"] = {str(l["n"]): [l["start"], l["end"]] for l in T["lines"]}   # events.py checks rows against this
    write_json(R.words_built, out)
    print(f"wrote {R.words_built.name}" + (f"; lines to check by ear: {', '.join(check)}" if check else "; every line matched word for word"))
    if R.words_path != R.words_built:
        print(f"  note: reel.json \"words\" points at {R.words_path.name}, so events.py reads that file, not {R.words_built.name}")


if __name__ == "__main__":
    args, _ = cli(__doc__)
    main(args[0])
