"""Synthesize the sound effects the templates use into sounds/ (WAV, 48 kHz, stereo). numpy and scipy only: no
sample files, no paid service, $0. The same sounds come out on every computer (fixed random seeds).

    python -X utf8 scripts/make_sounds.py [--out <folder>]

The rule behind the set: every cut gets a soft swoosh whose loudest point lands on the cut. There is no tick, bell,
chime, clink or bright hit anywhere; the only hits are low and soft.

  swoosh-1.wav, swoosh-2.wav, swoosh-3.wav   0.40 s of air, loudest at 0.20 s: start one 0.20 s before a cut
  flick.wav                                  0.16 s, a short soft air flick, loudest at 0.08 s: for the 3 and 4 frame
                                             flash cuts of the hook, started 0.06 s before each
  riser-hit.wav                              2.0 s rise into a soft low hit at 2.0 s, then a 1.0 s tail. Start it at
                                             t 0 with "in": 1.0 and the hit lands on the first hold at 1.0 s; start it
                                             2.0 s before the last cut and the hit lands on the last cut
  swell.wav                                  6.5 s: air that rises to a soft low bloom at 1.3 s, then a long pad tail.
                                             Start it 1.3 s before the split screen
  low-hit.wav                                1.2 s soft low boom for the opening title slam (frame 1)

Existing files are kept, never overwritten.
"""
import argparse
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

import common

SR = 48000


def tt(d):
    return np.arange(int(round(d * SR))) / SR


def noise(d, seed):
    return np.random.default_rng(seed).standard_normal(int(round(d * SR)))


def lp(x, f):
    return sosfilt(butter(2, min(f, SR / 2 - 100), btype="lowpass", fs=SR, output="sos"), x)


def hp(x, f):
    return sosfilt(butter(2, f, btype="highpass", fs=SR, output="sos"), x)


def bell(n, peak=0.5, sharp=2.0):
    """A smooth hump over n samples that is loudest at peak (0..1 of the length)."""
    x = np.linspace(0, 1, n)
    return np.where(x < peak, (x / peak) ** sharp, ((1 - x) / (1 - peak)) ** (sharp * 0.8))


def svf_sweep(x, f0, f1, q=2.0, curve=1.0):
    """A band-pass that glides from f0 to f1 (state-variable filter, sample by sample)."""
    n = len(x)
    f = f0 * (f1 / f0) ** ((np.arange(n) / max(n - 1, 1)) ** curve)
    g = 2 * np.sin(np.pi * np.clip(f, 20, SR / 6) / SR)
    damp = 1.0 / q
    low = bp = 0.0
    out = np.empty(n)
    for i in range(n):
        hi = x[i] - low - damp * bp
        bp += g[i] * hi
        low += g[i] * bp
        out[i] = bp
    return out


def sweep(f0, f1, d, curve=1.0):
    t = tt(d)
    f = f0 * (f1 / f0) ** ((t / d) ** curve)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def decay(d, attack=0.004, k=5.0):
    t = tt(d)
    return np.clip(t / attack, 0, 1) * np.exp(-k * t / d)


def pan(x, start=-0.4, end=0.4):
    """Mono to stereo, moving from start to end (-1 left, +1 right), equal power."""
    p = np.linspace(start, end, len(x))
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1)


def norm(x, peak_db=-1.0):
    m = np.max(np.abs(x))
    return x / m * 10 ** (peak_db / 20) if m > 0 else x


def soft(x, drive=1.5):
    """Gentle saturation: rounds the noise peaks, so a swoosh sits in a dense mix without spiking it."""
    return np.tanh(drive * x / max(1e-9, np.max(np.abs(x))))


def fades(x, fin=0.005, fout=0.02):
    n = len(x)
    g = np.ones(n)
    a, b = max(1, int(fin * SR)), max(1, int(fout * SR))
    g[:a] = np.linspace(0, 1, a)
    g[-b:] = np.minimum(g[-b:], np.linspace(1, 0, b))
    return x * (g[:, None] if x.ndim == 2 else g)


# ---------------------------------------------------------------- the sounds
def swoosh(seed, lo, hi, direction):
    """Air that rises and falls, loudest at 0.20 s of 0.40 s; mostly mid and low, never sharp."""
    d = 0.40
    n = int(d * SR)
    air = svf_sweep(noise(d, seed), lo, hi, 1.8) * bell(n, 0.5, 2.2)
    body = svf_sweep(noise(d, seed + 100), lo * 0.35, lo * 1.3, 1.3) * bell(n, 0.52, 2.0) * 0.55
    x = lp(air + body, 5200)
    return fades(norm(pan(soft(x), -0.45 * direction, 0.45 * direction)))


def flick(seed=7):
    d = 0.16
    n = int(d * SR)
    x = svf_sweep(noise(d, seed), 700, 2600, 1.6) * bell(n, 0.5, 2.0)
    x += svf_sweep(noise(d, seed + 1), 220, 600, 1.2) * bell(n, 0.5, 2.0) * 0.5
    return fades(norm(pan(soft(lp(x, 4200)), -0.2, 0.2)), 0.003, 0.01)


def low_boom(d=1.2, seed=3, f0=105, f1=36):
    body = sweep(f0, f1, d, 0.45) * decay(d, 0.003, 6.0)
    knock = lp(noise(0.07, seed), 900) * decay(0.07, 0.001, 7.0) * 0.35
    x = body.copy()
    x[: len(knock)] += knock
    tail = lp(noise(d, seed + 5), 380) * decay(d, 0.01, 7.0) * 0.18
    return x + tail


def riser_hit():
    rise_d, tail_d = 2.0, 1.0
    n = int(rise_d * SR)
    ramp = (np.arange(n) / n) ** 2.4
    air = svf_sweep(noise(rise_d, 21), 180, 2600, 2.2, 1.5) * ramp
    tone = (sweep(70, 210, rise_d, 1.6) * 0.5 + sweep(105, 315, rise_d, 1.6) * 0.25) * ramp
    rise = lp(air + tone, 4500) * 0.55
    hit = low_boom(tail_d + 0.2, seed=22, f0=96, f1=34)
    out = np.zeros(n + len(hit))
    out[:n] += rise
    out[n:] += hit[: len(out) - n]
    out = out[: int((rise_d + tail_d) * SR)]
    return fades(norm(pan(out, -0.3, 0.3)), 0.01, 0.15)


def swell():
    d, peak = 6.5, 1.3
    n, k = int(d * SR), int(peak * SR)
    t = tt(d)
    rise = svf_sweep(noise(peak, 31), 160, 1800, 1.8, 1.4) * (np.arange(k) / k) ** 2.0
    x = np.zeros(n)
    x[:k] += lp(rise, 3500) * 0.6
    bloom = low_boom(d - peak, seed=32, f0=80, f1=30) * 0.7
    x[k:] += bloom[: n - k]
    pad = np.zeros(n)
    for f, det in ((110.0, 0.0), (164.81, 0.6), (220.0, -0.4), (261.63, 0.3)):  # A minor, soft
        for s in (-1, 1):
            pad += np.sin(2 * np.pi * (f + s * det - 0.15) * t) / (1 + f / 220)
    env = np.clip((t - peak + 0.25) / 0.4, 0, 1) * np.exp(-np.clip(t - peak, 0, None) / 2.2)
    x += lp(pad, 1200) * env * 0.12
    st = np.stack([x, np.roll(x, int(0.011 * SR))], 1)
    return fades(norm(st), 0.02, 0.4)


SOUNDS = {
    "swoosh-1.wav": lambda: swoosh(1, 300, 3200, 1),
    "swoosh-2.wav": lambda: swoosh(2, 260, 2800, -1),
    "swoosh-3.wav": lambda: swoosh(3, 340, 3600, 1),
    "flick.wav": flick,
    "riser-hit.wav": riser_hit,
    "swell.wav": swell,
    "low-hit.wav": lambda: fades(norm(pan(low_boom(), -0.05, 0.05)), 0.002, 0.2),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(common.SOUNDS_DIR), help="folder for the WAV files (default: sounds/)")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, make in SOUNDS.items():
        p = out / name
        if p.exists():
            print(f"kept   {p} (already there)")
            continue
        x = make()
        wavfile.write(p, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
        print(f"wrote  {p} ({len(x) / SR:.2f} s)")


if __name__ == "__main__":
    main()
