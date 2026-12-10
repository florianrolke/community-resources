"""Lay the voice lines on one track with hand-set pauses: <reel>/voice-track.wav and <reel>/timing.json.

  python -X utf8 scripts/assemble.py <reel>               one WAV per line, any sample rate: the line's "file" in
                                                          reel.json when it has one, else the newest of voice/<n>.wav,
                                                          voice/<n>-v2.wav ... (a new pick wins), else the stand-in
                                                          stand-in/voice/<n>.wav (make_placeholders.py --voice)
  python -X utf8 scripts/assemble.py <reel> --stand-in    keep timing.json as it is and write a SILENT voice-track.wav
                                                          of the same length (for a demo without the real voices)

Each line is trimmed, long silences inside it are shortened to pauses.maxpause, its loudness is evened out, then it
is placed after the previous one with the pause from reel.json pauses.after (by line number) or pauses.default.
The comedy lives in these pauses: about 0.3 s inside the skit, about 0.75 s before the turn into the cards, 0.3 s
between an objection and its answer, 0.4 s between cards, 0.55 to 0.6 s before the payoff. pauses.tail is the time
after the last line: it must leave the end card on screen for at least 2.5 s (events.py tells you).

Rebuilds voice-track.wav and timing.json in place on every run (run words.py and events.py after it). Prints the total
against the 30 to 36 s target and the words per second of each line.
"""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Reel, check_length, cli, write_json  # noqa: E402
from sfx import lufs  # noqa: E402

SR = 48000


def trim(x, thr_db=-42, pad=0.03):
    win = int(0.01 * SR)
    e = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, "same"))
    idx = np.where(e > 10 ** (thr_db / 20) * max(np.max(e), 1e-9))[0]
    if not len(idx):
        return x
    a, b = max(0, idx[0] - int(pad * SR)), min(len(x), idx[-1] + int(0.08 * SR))
    return x[a:b].copy()


def tighten(y, maxpause):
    win = int(0.02 * SR)
    e = np.sqrt(np.convolve(y ** 2, np.ones(win) / win, "same"))
    quiet = e < 10 ** (-36 / 20) * max(np.max(e), 1e-9)
    runs, i, n = [], 0, len(y)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) / SR >= 0.16 and i > 0.05 * SR and j < n - 0.05 * SR:
                runs.append((i, j))
            i = j
        else:
            i += 1
    out, pos, f = [], 0, int(0.006 * SR)
    for a, b in runs:
        keep = min(b - a, int(maxpause * SR))
        seg = y[pos:a + keep // 2].copy(); seg[-f:] *= np.linspace(1, 0, f); out.append(seg)
        pos = b - (keep - keep // 2)
        y[pos:pos + f] *= np.linspace(0, 1, f)
    out.append(y[pos:])
    return np.concatenate(out)


def main(folder, stand_in=False):
    R = Reel(folder)
    reel = R.data()
    if stand_in:
        T = R.timing()
        n = int(check_length(T.get("duration"), "timing.json") * SR)
        sf.write(str(R.root / "voice-track.wav"), np.zeros((n, 2)), SR, subtype="PCM_16")
        print(f"voice-track.wav: {T['duration']} s of silence, timed from timing.json (a stand-in for the real voice)")
        return
    P = reel.get("pauses", {})
    lead, tail, maxpause, default = P.get("lead", 0.3), P.get("tail", 2.6), P.get("maxpause", 0.24), P.get("default", 0.32)
    after = {str(k): v for k, v in P.get("after", {}).items()}
    voices = reel.get("voices", {})
    t, parts, lines, stand = lead, [], [], []
    for l in reel["lines"]:
        n = str(l["n"])
        f = R.voice_file(l)
        if not f or not f.exists():
            f = R.root / "stand-in" / "voice" / f"{n}.wav"
            stand.append(n)
        if not f.exists():
            raise SystemExit(f"no voice for line {n}: put voice/{n}.wav (voice_takes.py + pick_takes.py, or your own WAV), "
                             "or run make_placeholders.py --voice")
        x, sr = sf.read(str(f), dtype="float64")
        if x.ndim > 1:
            x = x.mean(axis=1)
        if sr != SR:
            from math import gcd
            g = gcd(SR, sr); x = resample_poly(x, SR // g, sr // g)
        y = tighten(trim(x), maxpause)
        fd = int(0.008 * SR); y[:fd] *= np.linspace(0, 1, fd); y[-fd:] *= np.linspace(1, 0, fd)
        rms = np.sqrt(np.mean(y ** 2))
        if rms > 1e-6:
            y *= 10 ** (-20 / 20) / rms
        y *= 10 ** (voices.get(l.get("voice", ""), {}).get("gain_db", 0.0) / 20)
        lines.append({"n": l["n"], "voice": l.get("voice", ""), "text": l.get("say", l["text"]),
                      "start": round(t, 3), "end": round(t + len(y) / SR, 3), "file": f.relative_to(R.root).as_posix()})
        parts.append((int(t * SR), y))
        t += len(y) / SR + after.get(n, default)
    dur = round(lines[-1]["end"] + tail, 2)
    check_length(dur, "the assembled voice track")
    out = np.zeros(int(dur * SR))
    for i, y in parts:
        out[i:i + len(y)] += y[: len(out) - i]
    out = np.tanh(out * 1.6) / 1.6 * 1.9
    pk = np.max(np.abs(out))
    if pk > 0:
        out *= 10 ** (-1.5 / 20) / pk
    if stand:                                    # a steady hum is far louder than speech: bring it to a voice's level
        L = lufs(np.stack([out, out], 1))
        if np.isfinite(L):
            out *= 10 ** ((-15.3 - L) / 20)
    sf.write(str(R.root / "voice-track.wav"), np.stack([out, out], 1), SR, subtype="PCM_16")
    write_json(R.timing_path, {"duration": dur, "lines": lines, "stand_in": stand})
    print(f"voice-track.wav and timing.json: {dur} s" + (f"  (stand-in voice for line {', '.join(stand)})" if stand else ""))
    for l in lines:
        words = len(l["text"].split())
        print(f"  {str(l['n']):>3} {l['start']:6.2f} - {l['end']:6.2f}  {words / max(l['end'] - l['start'], 0.1):3.1f} w/s  "
              f"{l['voice'][:12]:12s} {l['text']}   [{l['file']}]")
    total_words = sum(len(l["text"].split()) for l in lines)
    note = "in the 30 to 36 s target" if 30 <= dur <= 36 else ("OVER the 36 s target: shorten lines (SKILL.md, 'Length')" if dur > 36 else "under 30 s")
    print(f"total {dur} s, {total_words} spoken words: {note}")


if __name__ == "__main__":
    args, opt = cli(__doc__, flags=("--stand-in",))
    main(args[0], bool(opt.get("--stand-in")))
