"""Synthesize every sound effect for the edit from the plan's cue list.

No sample files, no generation service: each sound is built here from sine tones and filtered noise
(numpy only), placed at its cue time, panned, sent through one short shared room, and written as a
single stereo track that sits under the voice.

  python -X utf8 make_sfx.py <plan.json> <out.wav> [--style swiss|soft|deep|tech]

build_short.py calls this with the "swiss" voice (the one the example shorts used) and three cues: a
"swish-in" whose loudest point lands 0.12 s into the short, a "swish-in" that peaks on the cut to the
end card, and a "thud" as the end card settles. The other sounds are here for your own edits.
Never overwrites: it stops when <out.wav> already exists.
"""
import json
import os
import sys
import wave

import numpy as np

SR = 48000
rng = np.random.default_rng(11)


def tt(dur):
    return np.arange(int(dur * SR)) / SR


def env(dur, attack=0.002, decay=5.0, curve=1.0):
    t = tt(dur)
    a = np.clip(t / max(attack, 1e-5), 0, 1)
    return a * np.exp(-decay * t / dur) ** curve * np.clip((dur - t) / 0.01, 0, 1)


def bell(dur, peak=0.5, sharp=2.0):
    t = tt(dur) / dur
    up = np.clip(t / peak, 0, 1) ** sharp
    down = np.clip((1 - t) / (1 - peak), 0, 1) ** sharp
    return np.minimum(up, down)


def sweep(f0, f1, dur, curve=1.0):
    """Sine whose pitch glides from f0 to f1 (exponential glide)."""
    t = tt(dur) / dur
    f = f0 * (f1 / f0) ** (t ** curve)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def noise(dur):
    return rng.standard_normal(int(dur * SR))


def _fresp(x, gain):
    """Zero-phase filter: shape the spectrum with a Butterworth-style magnitude curve."""
    n = len(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) * gain(np.maximum(f, 1e-6)), n)


def hp(x, f, order=2):
    return _fresp(x, lambda w: 1 / np.sqrt(1 + (f / w) ** (2 * order)))


def lp(x, f, order=2):
    return _fresp(x, lambda w: 1 / np.sqrt(1 + (w / f) ** (2 * order)))


def band(x, lo, hi, order=2):
    return lp(hp(x, lo, order), hi, order)


def fftconvolve(a, b):
    n = len(a) + len(b) - 1
    m = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(a, m) * np.fft.rfft(b, m), m)[:n]


def svf_sweep(x, f0, f1, q=2.2, curve=1.0):
    """Band-pass whose center glides from f0 to f1: the moving-air part of every whoosh."""
    n = len(x)
    p = (np.arange(n) / n) ** curve
    f = 2 * np.sin(np.pi * np.minimum(f0 * (f1 / f0) ** p, SR / 6.5) / SR)
    out = np.empty(n)
    low = bandv = 0.0
    damp = 1.0 / q
    for i in range(n):
        low += f[i] * bandv
        high = x[i] - low - damp * bandv
        bandv += f[i] * high
        out[i] = bandv
    return out


def norm(x, peak=1.0):
    m = np.max(np.abs(x))
    return x * (peak / m) if m > 0 else x


def pad_mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[: len(p)] += p
    return out


def delayed(x, sec):
    return np.concatenate([np.zeros(int(sec * SR)), x])


# ---------------------------------------------------------------- the sounds
def slam(v):
    """A big word hits the page: low body, a knock, and a short burst of paper air."""
    body = sweep(118 * v["pitch"], 40 * v["pitch"], 0.42, 0.5) * env(0.42, 0.003, 6.5)
    knock = band(noise(0.06), 700, 3200) * env(0.06, 0.001, 9)
    air = hp(noise(0.16), 3500) * env(0.16, 0.004, 7) * 0.25
    return norm(pad_mix(body, knock * 0.5, air), 1.0)


def thud(v):
    """A normal line lands: soft, short, mostly felt."""
    body = sweep(150 * v["pitch"], 72 * v["pitch"], 0.16, 0.6) * env(0.16, 0.003, 6)
    tap = band(noise(0.03), 900, 2600) * env(0.03, 0.001, 8) * 0.22
    return norm(pad_mix(body, tap), 1.0)


def swish_in(v):
    """The picture panel moves: air that rises and peaks as the panel arrives."""
    n = svf_sweep(noise(0.5), 320, 3400 * v["bright"], 2.0) * bell(0.5, 0.56, 2.2)
    low = svf_sweep(noise(0.5), 110, 420, 1.4) * bell(0.5, 0.6, 2.0) * 0.5
    return norm(n + low, 1.0)


def swish_out(v):
    n = svf_sweep(noise(0.5), 3000 * v["bright"], 300, 2.0) * bell(0.5, 0.42, 2.2)
    low = svf_sweep(noise(0.5), 380, 100, 1.4) * bell(0.5, 0.45, 2.0) * 0.5
    return norm(n + low, 1.0)


def slide(v):
    """A line slides in from the side: a thin, quick breath."""
    return norm(svf_sweep(noise(0.26), 1400, 5200 * v["bright"], 3.0) * bell(0.26, 0.6, 1.6), 1.0)


def leave(v):
    return norm(svf_sweep(noise(0.3), 2600 * v["bright"], 500, 2.4) * bell(0.3, 0.3, 1.8), 1.0)


def slice_(v):
    """A word is cut in three: a fast bright cut and a short metal ring."""
    cut = svf_sweep(noise(0.11), 7500 * v["bright"], 1500, 3.0) * env(0.11, 0.001, 5)
    t = tt(0.34)
    ring = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((2140, 1.0), (3390, 0.6), (5120, 0.35)))
    ring = ring * env(0.34, 0.001, 8) * 0.3
    return norm(pad_mix(cut, delayed(ring, 0.02)), 1.0)


def zip_(v):
    """The red rule draws itself under a word."""
    tone = sweep(260 * v["pitch"], 1500 * v["pitch"], 0.44, 1.4) * bell(0.44, 0.8, 1.5) * 0.4
    air = svf_sweep(noise(0.44), 900, 5200 * v["bright"], 4.0, 1.4) * bell(0.44, 0.8, 1.5)
    return norm(tone + air, 1.0)


def pop(v):
    """The red dot arrives and becomes the full stop."""
    blip = sweep(420 * v["pitch"], 980 * v["pitch"], 0.075, 0.7) * env(0.075, 0.002, 4.5)
    return norm(pad_mix(blip, band(noise(0.012), 2000, 6000) * 0.25), 1.0)


def stamp(v):
    """A tile is stamped down."""
    body = sweep(210 * v["pitch"], 84 * v["pitch"], 0.13, 0.5) * env(0.13, 0.002, 6)
    slap = band(noise(0.045), 1200, 5200) * env(0.045, 0.001, 8) * 0.55
    return norm(pad_mix(body, slap), 1.0)


def tick(v, step=0):
    """Small tiles counted out one by one: each tick sits a little higher than the last."""
    f = 620 * v["pitch"] * 2 ** (step * 1.5 / 12)
    t = tt(0.07)
    tone = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * env(0.07, 0.001, 8)
    click = hp(noise(0.008), 3000) * 0.5
    return norm(pad_mix(tone, click), 1.0)


def tile_slide(v):
    """Tiles move into a new arrangement."""
    return norm(svf_sweep(noise(0.46), 240, 1300, 1.8) * bell(0.46, 0.55, 1.8), 1.0)


def wobble(v):
    """The stack is unstable: a low creak that rocks and dies away."""
    d = 1.15
    t = tt(d)
    rock = np.sin(2 * np.pi * 3.2 * t)
    f = 132 * v["pitch"] * (1 + 0.09 * rock)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.55 + 0.45 * np.abs(rock)) * np.exp(-3.2 * t)
    creak = band(noise(d), 420, 1500) * np.abs(rock) ** 3 * np.exp(-3.4 * t) * 0.35
    return norm((tone + creak) * np.clip(t / 0.02, 0, 1), 1.0)


def lock(v):
    """Scattered tiles close into one bar: two latch clicks and a settled low note."""
    c1 = band(noise(0.02), 1800, 6500) * env(0.02, 0.001, 6)
    c2 = band(noise(0.03), 900, 4000) * env(0.03, 0.001, 6)
    body = sweep(170 * v["pitch"], 92 * v["pitch"], 0.3, 0.5) * env(0.3, 0.003, 6)
    t = tt(0.5)
    chord = (np.sin(2 * np.pi * 392 * t) + 0.7 * np.sin(2 * np.pi * 587.3 * t)) * env(0.5, 0.004, 6) * 0.2
    return norm(pad_mix(c1 * 0.7, delayed(c2, 0.07), delayed(body, 0.07), delayed(chord, 0.08)), 1.0)


def boom(v):
    """The last statement: a rise of air into a deep, long hit."""
    rise = svf_sweep(noise(0.5), 200, 2600, 2.0, 1.6) * (tt(0.5) / 0.5) ** 2.5 * 0.5
    body = sweep(92 * v["pitch"], 31 * v["pitch"], 1.5, 0.4) * env(1.5, 0.004, 5.5)
    knock = band(noise(0.08), 500, 2600) * env(0.08, 0.001, 8) * 0.5
    tail = lp(noise(1.2), 420) * env(1.2, 0.01, 5) * 0.18
    return norm(pad_mix(rise, delayed(pad_mix(body, knock, tail), 0.5)), 1.0), 0.5   # 0.5 s lead-in


# level of each sound in the track (before the cue's own gain), in dB relative to the loudest
LEVEL = {"slam": 0, "boom": 1.5, "thud": -11, "swish-in": -11, "swish-out": -12, "slide": -19, "leave": -15,
         "slice": -7, "zip": -11, "pop": -11, "stamp": -6, "tick": -13, "tile-slide": -12, "wobble": -6,
         "lock": -4}
MAKE = {"slam": slam, "thud": thud, "swish-in": swish_in, "swish-out": swish_out, "slide": slide,
        "leave": leave, "slice": slice_, "zip": zip_, "pop": pop, "stamp": stamp, "tile-slide": tile_slide,
        "wobble": wobble, "lock": lock}
# one voice per look, so each pipeline version gets its own sound character from the same cue list
VOICES = {"swiss": {"pitch": 1.0, "bright": 1.0, "room": 0.10},
          "soft": {"pitch": 1.18, "bright": 0.7, "room": 0.16},
          "deep": {"pitch": 0.84, "bright": 1.15, "room": 0.13},
          "tech": {"pitch": 1.34, "bright": 1.3, "room": 0.2}}


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    plan_path, out_path = sys.argv[1], sys.argv[2]
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    style = sys.argv[sys.argv.index("--style") + 1] if "--style" in sys.argv else "swiss"
    if style not in VOICES:
        sys.exit(f"--style is one of {', '.join(VOICES)}")
    v = VOICES[style]
    with open(plan_path, encoding="utf8") as fh:
        plan = json.load(fh)
    if not 0 < float(plan["duration"]) <= 600 or len(plan["sfx"]) > 500:
        sys.exit("a plan lasts at most 600 s and holds at most 500 cues")
    for c in plan["sfx"]:
        if c.get("kind") not in MAKE and c.get("kind") not in ("tick", "boom"):
            sys.exit(f"unknown sound {c.get('kind')!r}; known: {', '.join(sorted(set(MAKE) | {'tick', 'boom'}))}")
    n = int(plan["duration"] * SR)
    dry = np.zeros((n + SR * 3, 2))
    cache, used = {}, {}
    for c in plan["sfx"]:
        kind, lead = c["kind"], 0.0
        key = (kind, c.get("step", 0) if kind == "tick" else 0)
        if key not in cache:
            if kind == "tick":
                cache[key] = (tick(v, c.get("step", 0)), 0.0)
            elif kind == "boom":
                cache[key] = boom(v)
            else:
                cache[key] = (MAKE[kind](v), 0.0)
        snd, lead = cache[key]
        g = c.get("gain", 1.0) * 10 ** (LEVEL[kind] / 20)
        pan = float(np.clip(c.get("pan", 0), -1, 1))
        ang = (pan + 1) * np.pi / 4                      # equal-power pan
        i = max(0, int((c["t"] - lead) * SR))
        seg = snd[: len(dry) - i]
        dry[i:i + len(seg), 0] += seg * g * np.cos(ang) * np.sqrt(2)
        dry[i:i + len(seg), 1] += seg * g * np.sin(ang) * np.sqrt(2)
        used[kind] = used.get(kind, 0) + 1

    # one short room for everything, so the sounds belong to the same space
    t = tt(0.32)
    out = dry.copy()
    for ch in (0, 1):
        ir = lp(hp(rng.standard_normal(len(t)), 300), 5200) * np.exp(-17 * t)
        ir /= np.sqrt(np.sum(ir ** 2))
        out[:, ch] += fftconvolve(dry[:, 1 - ch] * 0.4 + dry[:, ch] * 0.6, ir)[: len(dry)] * v["room"] * 3
    out = out[:n]
    out[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))[:, None]

    peak = np.max(np.abs(out))
    out = out / peak * 10 ** (-3 / 20)                   # loudest hit at -3 dBFS; the page sets the track level
    with wave.open(out_path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype("<i2").tobytes())
    print(f"{out_path}: {plan['duration']:.2f} s, {sum(used.values())} sounds, style {style}")
    print("  " + ", ".join(f"{k} x{n}" for k, n in sorted(used.items(), key=lambda kv: -kv[1])))


if __name__ == "__main__":
    main()
