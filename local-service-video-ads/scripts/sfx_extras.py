"""Extra synthesized sounds, place beds and a calm music bed for the story ads (numpy only, no samples, no paid audio).

Builds on make_sfx.py (the 15 kit sounds). Every function returns a mono float array at make_sfx.SR.
  EXTRA[name] = (function(seed) -> array, default level in dB)   used by sfx_from_events.py cues
  bed(kind, n, t, rng, start, end) -> (N, 2) array               a place's room tone for one span
  music(D, shape args)                                            a pad with sparse felt piano (A minor, F, C, G)
"""
import numpy as np

import make_sfx as M

SR = M.SR


# ---------------------------------------------------------------- one-shot extras
def shimmer(d=0.9, seed=1):
    """Warm gold air: a slow sparkle of high partials (a gold line draws, a title lands)."""
    r = np.random.default_rng(seed)
    t = M.tt(d)
    x = sum(np.sin(2 * np.pi * f * t + r.random() * 6.28) * a for f, a in ((1760, 1), (2217, .8), (2637, .7), (3520, .45), (4435, .3)))
    x = x * M.bell(d, 0.45, 1.6) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t))
    air = M.hp(r.standard_normal(len(t)), 5000) * M.bell(d, 0.5, 1.8) * 0.4
    return M.norm(x * 0.5 + air, 1.0)


def chime(lo=987.77, hi=1318.5):
    """A refined two-note notification, glassy, short tails (a status chip pops)."""
    parts = []
    for k, (f, d0) in enumerate(((lo, 0.0), (hi, 0.11))):
        t = M.tt(0.9)
        x = sum(np.sin(2 * np.pi * f * m * t) * a * np.exp(-t * dk) for m, a, dk in ((1, 1, 5.0), (2.01, .25, 9), (3.0, .08, 14)))
        parts.append(M.delayed(x * np.clip(t / 0.003, 0, 1) * (0.9 if k else 0.75), d0))
    return M.norm(M.pad_mix(*parts), 1.0)


def paper(seed=0, d=0.3):
    """A page or folder moving: a paper rush and a soft flap at the end."""
    r = np.random.default_rng(seed)
    rush = M.svf_sweep(r.standard_normal(int(d * SR)), 900, 4200, 1.6) * M.bell(d, 0.4, 1.6)
    tap_ = M.delayed(M.band(r.standard_normal(int(0.05 * SR)), 300, 2200) * M.env(0.05, 0.001, 8) * 0.8, d - 0.04)
    return M.norm(M.pad_mix(rush, tap_), 1.0)


def chirp(seed, n=3):
    """A small bird: a few quick falling-rising whistles."""
    r = np.random.default_rng(seed)
    parts, t0 = [], 0.0
    for k in range(n):
        d = 0.05 + 0.05 * r.random()
        t = M.tt(d)
        f0 = 2600 + 1800 * r.random()
        f = f0 * (1 + 0.35 * np.sin(np.pi * t / d) * (1 if k % 2 else -1))
        parts.append(M.delayed(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 1.5, t0))
        t0 += d + 0.03 + 0.05 * r.random()
    return M.norm(M.pad_mix(*parts), 1.0)


def cricket(seed, n=4):
    """One cricket: short trains of 4.6 kHz pulses."""
    r = np.random.default_rng(seed)
    f = 4400 + 500 * r.random()
    parts, t0 = [], 0.0
    for k in range(n):
        for j in range(3):
            d = 0.018
            t = M.tt(d)
            parts.append(M.delayed(np.sin(2 * np.pi * f * t) * np.sin(np.pi * t / d) ** 2, t0 + j * 0.026))
        t0 += 0.32 + 0.1 * r.random()
    return M.norm(M.pad_mix(*parts), 1.0)


def step(seed):
    """A soft shoe on a floor, lawn or gravel: a muffled brush."""
    r = np.random.default_rng(seed)
    d = 0.12
    return M.norm(M.band(r.standard_normal(int(d * SR)), 250, 2600) * M.bell(d, 0.25, 1.8), 1.0)


def clink(seed=0):
    """Two glasses touch, or a cup set on marble: a short bright knock with two partials."""
    t = M.tt(0.35)
    x = sum(np.sin(2 * np.pi * f * t) * a * np.exp(-t * k) for f, a, k in ((2350, 1, 18), (3720, .5, 26), (5100, .2, 34)))
    knock = M.band(M.noise(0.02), 800, 5000) * M.env(0.02, 0.0004, 8)
    return M.norm(M.pad_mix(x * 0.7, knock), 1.0)


def click(seed=0):
    """A soft UI button click (the end-card button press)."""
    t = M.tt(0.05)
    x = M.band(M.noise(0.05), 1500, 6500) * M.env(0.05, 0.0004, 10) + np.sin(2 * np.pi * 1100 * t) * M.env(0.05, 0.0005, 14) * 0.5
    return M.norm(x, 1.0)


def low_swell(d=1.4, f=43.65):
    """A soft low swell (no boom): a sine with a slow rise and fall under a scene that opens up."""
    t = M.tt(d)
    x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    return M.norm(x * np.sin(np.pi * t / d) ** 2, 1.0)


# name: (maker(seed, cue), default level dB). The level is on the same scale as make_sfx.LEVEL.
EXTRA = {
    "shimmer": (lambda seed, c: shimmer(float(c.get("dur", 0.8)), seed), -26),
    "chime": (lambda seed, c: chime(), -25),
    "paper": (lambda seed, c: paper(seed), -24),
    "chirp": (lambda seed, c: chirp(seed, int(c.get("count", 3))), -26),
    "cricket": (lambda seed, c: cricket(seed, int(c.get("count", 4))), -28),
    "step": (lambda seed, c: step(seed), -29),
    "clink": (lambda seed, c: clink(seed), -22),
    "click": (lambda seed, c: click(seed), -14),
    "low-swell": (lambda seed, c: low_swell(float(c.get("dur", 1.4)), float(c.get("freq", 43.65))), -24),
}


# ---------------------------------------------------------------- beds (one place's room tone)
def bed(kind, n, t, rng, a, b, opts=None):
    """Stereo room tone for the span a..b seconds of an n-sample track (gated with short fades).
    kinds: hum (a large working floor or office: soft air, far hum), air (a quiet room), wind (outdoors, slow gusts,
    far birds), fireside (indoors, low fire crackle), evening (evening air, crickets), breeze (a warm terrace, far
    birds), none."""
    opts = opts or {}
    out = np.zeros((n, 2))
    if kind in (None, "none"):
        return out
    fin, fout = float(opts.get("fade_in", 0.12)), float(opts.get("fade_out", 0.12))
    g = np.clip((t - a) / fin, 0, 1) * np.clip((b - t) / fout, 0, 1)
    if kind == "hum":
        air = M.band(rng.standard_normal(n), 120, 900) * 0.8
        hum = (0.4 * np.sin(2 * np.pi * 96 * t) + 0.2 * np.sin(2 * np.pi * 192.5 * t + 0.4)) * 0.05
        ring = (0.3 * np.sin(2 * np.pi * 96 * t) + 0.15 * np.sin(2 * np.pi * 191.5 * t + 0.4)) * 0.04
        m = (air + hum + ring) * g
        out[:, 0], out[:, 1] = m, m
    elif kind == "air":
        m = M.lp(rng.standard_normal(n), 700) * 0.6 * g
        out[:, 0], out[:, 1] = m, m * 0.95
    elif kind in ("wind", "breeze"):
        if kind == "wind":
            w = M.band(rng.standard_normal(n), 180, 1400)
            gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.23 * t + 1.1) * np.sin(2 * np.pi * 0.11 * t + 0.3)
            w = w * gust * 0.7 + M.band(rng.standard_normal(n), 1500, 5000) * 0.07 * gust
        else:
            w = M.band(rng.standard_normal(n), 200, 1600) * (0.42 + 0.12 * np.sin(2 * np.pi * 0.17 * t + 0.6))
        out[:, 0], out[:, 1] = w * g, w * 0.92 * g
        if opts.get("birds", True):
            k, bt = 0, a + 0.07
            while bt < b - 0.4:
                pan = [0.6, -0.5, 0.4, 0.7, -0.3, 0.5][k % 6]
                put(out, chirp(200 + k + int(a * 10), 2 + k % 3) * 10 ** (-10 / 20) * g[min(int(bt * SR), n - 1)], bt, pan)
                bt += 0.7 + 0.6 * rng.random()
                k += 1
    elif kind == "fireside":
        indoor = M.lp(rng.standard_normal(n), 500) * 0.6
        soft = M.band(rng.standard_normal(n), 180, 1400) * 0.15
        fire = np.zeros(n)
        ft = a + 0.45
        while ft < b - 0.1:
            i = int(ft * SR)
            fire[i:i + 60] += M.lp(rng.standard_normal(60), 1800)[: max(0, min(60, n - i))] * (0.5 + 0.5 * rng.random())
            ft += 0.14 + 0.09 * rng.random()
        fire = M.lp(fire, 1200) * 3.0
        out[:, 0], out[:, 1] = (indoor + soft + fire) * g, (indoor + soft * 0.9 + fire * 0.9) * g
    elif kind == "evening":
        ev = M.band(rng.standard_normal(n), 150, 1000) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t))
        out[:, 0], out[:, 1] = ev, ev * 0.94
        k, ct = 0, a + 0.09
        while ct < b - 0.3:
            put(out, cricket(600 + k + int(a * 10), 3 + k % 3) * 10 ** (-14 / 20), ct, [-0.6, 0.6, -0.3, 0.5][k % 4])
            ct += 0.6 + 0.5 * rng.random()
            k += 1
        out *= g[:, None]
    else:
        raise SystemExit(f"unknown bed type '{kind}' (hum, air, wind, fireside, evening, breeze, none)")
    return out


def put(buf, snd, t0, pan=0.0, db=0.0):
    """Add a mono sound into a stereo buffer at t0 seconds, equal-power pan, level in dB."""
    g = 10 ** (db / 20)
    ang = (float(np.clip(pan, -1, 1)) + 1) * np.pi / 4
    i = max(0, int(t0 * SR))
    if i >= len(buf):
        return
    seg = snd[: len(buf) - i]
    buf[i:i + len(seg), 0] += seg * g * np.cos(ang) * np.sqrt(2)
    buf[i:i + len(seg), 1] += seg * g * np.sin(ang) * np.sqrt(2)


# ---------------------------------------------------------------- music: calm pad + sparse felt piano
CHORDS = [(55.0, [220.0, 261.63, 329.63]), (43.65, [174.61, 220.0, 261.63]), (65.41, [196.0, 261.63, 329.63]),
          (49.0, [196.0, 246.94, 293.66])]          # A minor, F, C, G


def piano(f, dur=2.4):
    tt_ = M.tt(dur)
    x = sum(np.sin(2 * np.pi * f * m * tt_ + m) * a * np.exp(-tt_ * k) for m, a, k in ((1, 1, 1.6), (2, .35, 2.6), (3, .12, 3.8), (4.02, .05, 5)))
    hammer = M.lp(M.noise(0.015), 2500) * M.env(0.015, 0.0005, 6) * 0.15
    y = M.lp(x * np.clip(tt_ / 0.004, 0, 1), 3200)
    y[: len(hammer)] += hammer
    return y


def pad(freqs, dur):
    tt_ = M.tt(dur)
    x = sum(np.sin(2 * np.pi * f * tt_ + i) + 0.18 * np.sin(4 * np.pi * f * tt_ + 2 * i) for i, f in enumerate(freqs))
    x = x * (1 + 0.04 * np.sin(2 * np.pi * 0.3 * tt_))
    e = np.clip(tt_ / 1.2, 0, 1) * np.clip((dur - tt_) / 1.0, 0, 1)
    return M.lp(x * e, 1500)


def music(D, bpm=70.0, resolve=None, no_piano=(), quieter=(), open_up=None):
    """A calm cinematic bed: pad and bass on A minor / F / C / G, a felt piano on the beats, resolving on C at
    `resolve` seconds. No piano inside the no_piano spans; 30 % quieter inside the quieter spans; 45 % quieter
    before `open_up` (the bed opens when the story leaves home)."""
    N = int(D * SR)
    beat = 60.0 / bpm
    out = np.zeros((N + SR * 4, 2))
    bar = beat * 4
    res = resolve if resolve is not None else D + 99
    for b in range(int(D / bar) + 2):
        t0 = 0.2 + b * bar
        if t0 >= D:
            break
        root, tri = CHORDS[b % 4]
        if t0 > res - 0.5:
            root, tri = CHORDS[2]
        put(out, pad(tri, bar + 1.4), t0, 0.0, -8)
        bl = bar + 0.6
        put(out, M.lp(np.sin(2 * np.pi * root * M.tt(bl)) * np.clip(M.tt(bl) / 0.8, 0, 1) * np.clip((bl - M.tt(bl)) / 0.8, 0, 1), 300), t0, 0.0, -10)
        for k, n_ in enumerate((0, 2, 1, 2)):
            tn = t0 + k * beat
            if tn < D and not any(x0 <= tn < x1 for x0, x1 in no_piano):
                put(out, piano(tri[n_] * 2, 2.2), tn, -0.35 + 0.7 * (k % 2), -17 - 2 * (k % 2))
    if resolve is not None and resolve < D:
        put(out, pad([261.63, 329.63, 392.0, 523.25], D - res + 0.5), res - 0.2, 0.0, -7)
        put(out, piano(523.25, 3.0), res, 0.2, -14)
        put(out, piano(392.0, 3.0), res + 0.02, -0.2, -17)
    out = out[:N]
    t = np.arange(N) / SR
    shape = np.ones(N)
    if open_up is not None:
        shape = 0.55 + 0.45 * np.clip((t - open_up + 0.3) / 0.8, 0, 1)
    for a, b in quieter:
        shape *= 1 - 0.30 * np.clip((t - a) / 0.12, 0, 1) * np.clip((b - t) / 0.12, 0, 1)
    shape *= np.clip(t / 1.0, 0, 1) * np.clip((D - t) / 0.8, 0, 1)
    return out * shape[:, None]
