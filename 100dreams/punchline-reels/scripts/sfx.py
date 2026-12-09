"""Synthesized sound effects and a quiet music bed for Punchline Reels. numpy and scipy only: no sample files, no paid
service. Every sound is a short mono array at 48 kHz; sound.py places them on the times in events.json.

The rule behind the choice: every cut and every transition gets a soft swoosh (swish_in) whose loudest point lands on
the cut. There is no tick, bell, chime, shimmer, clink or bright hit anywhere: those read as cheap. Small sounds that
belong to something on screen (a tag landing, a marker strike) stay low.
"""
import numpy as np
from scipy.signal import butter, sosfilt, lfilter, fftconvolve

SR = 48000
rng = np.random.default_rng(11)


def tt(d):
    return np.arange(int(d * SR)) / SR


def env(d, attack=0.002, decay=5.0):
    t = tt(d)
    return np.clip(t / max(attack, 1e-4), 0, 1) * np.exp(-decay * t / max(d, 1e-3))


def bell(d, peak=0.5, sharp=2.0):
    """A smooth hump that is loudest at peak (0..1 of the length)."""
    x = np.linspace(0, 1, int(d * SR))
    a = np.where(x < peak, (x / peak) ** sharp, ((1 - x) / (1 - peak)) ** (sharp * 0.8))
    return a


def noise(d):
    return rng.standard_normal(int(d * SR))


def _sos(kind, f):
    return butter(2, f, btype=kind, fs=SR, output="sos")


def lp(x, f):
    return sosfilt(_sos("lowpass", min(f, SR / 2 - 100)), x)


def hp(x, f):
    return sosfilt(_sos("highpass", f), x)


def band(x, lo, hi):
    return sosfilt(butter(2, [lo, min(hi, SR / 2 - 100)], btype="bandpass", fs=SR, output="sos"), x)


def sweep(f0, f1, d, curve=1.0):
    t = tt(d)
    f = f0 * (f1 / f0) ** ((t / d) ** curve)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def svf_sweep(x, f0, f1, q=2.0, curve=1.0):
    """A band-pass that glides from f0 to f1 (a state-variable filter, sample by sample)."""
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


def norm(x, peak=1.0):
    m = np.max(np.abs(x))
    return x / m * peak if m > 0 else x


def pad_mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[:len(p)] += p
    return out


def delayed(x, sec):
    return np.concatenate([np.zeros(int(sec * SR)), x])


# ---------------------------------------------------------------- the sounds
def swish_in():
    """Air that rises and peaks 0.28 s in: start it 0.24 s before a cut so its loudest point lands on the cut."""
    n = svf_sweep(noise(0.5), 320, 3400, 2.0) * bell(0.5, 0.56, 2.2)
    low = svf_sweep(noise(0.5), 110, 420, 1.4) * bell(0.5, 0.6, 2.0) * 0.5
    return norm(n + low)


def slide():
    """A line slides in: a thin, quick breath."""
    return norm(svf_sweep(noise(0.26), 1400, 5200, 3.0) * bell(0.26, 0.6, 1.6))


def thud():
    """A line lands: soft, short, mostly felt."""
    body = sweep(150, 72, 0.16, 0.6) * env(0.16, 0.003, 6)
    tap = band(noise(0.03), 900, 2600) * env(0.03, 0.001, 8) * 0.22
    return norm(pad_mix(body, tap))


def slam():
    """A big word hits the card: low body, a soft knock, a breath of paper air."""
    body = sweep(118, 40, 0.42, 0.5) * env(0.42, 0.003, 6.5)
    knock = band(noise(0.06), 700, 3200) * env(0.06, 0.001, 9)
    air = hp(noise(0.16), 3500) * env(0.16, 0.004, 7) * 0.25
    return norm(pad_mix(body, knock * 0.5, air))


def zip_():
    """A gold highlight draws itself under a word."""
    tone = sweep(260, 1500, 0.44, 1.4) * bell(0.44, 0.8, 1.5) * 0.4
    air = svf_sweep(noise(0.44), 900, 5200, 4.0, 1.4) * bell(0.44, 0.8, 1.5)
    return norm(tone + air)


def tile_slide():
    """Tiles move into place."""
    return norm(svf_sweep(noise(0.46), 240, 1300, 1.8) * bell(0.46, 0.55, 1.8))


def boom():
    """The turn into the card world: a rise of air into a deep, long hit. Returns (sound, lead-in seconds)."""
    rise = svf_sweep(noise(0.5), 200, 2600, 2.0, 1.6) * (tt(0.5) / 0.5) ** 2.5 * 0.5
    body = sweep(92, 31, 1.5, 0.4) * env(1.5, 0.004, 5.5)
    knock = band(noise(0.08), 500, 2600) * env(0.08, 0.001, 8) * 0.5
    tail = lp(noise(1.2), 420) * env(1.2, 0.01, 5) * 0.18
    return norm(pad_mix(rise, delayed(pad_mix(body, knock, tail), 0.5))), 0.5


def softpop():
    """A tag or a check mark lands: a low rounded pop, no click, no ring."""
    return norm(lp(sweep(260, 120, 0.09, 0.6) * env(0.09, 0.002, 5), 1500))


def squeak(seed=1):
    """A felt marker stroke on paper (the strike-through), soft."""
    r = np.random.default_rng(seed)
    d = 0.24
    t = tt(d)
    f = 1300 * (1 + 0.05 * np.sin(2 * np.pi * (30 + 14 * r.random()) * t)) * (1 + 0.1 * (t / d - 0.5))
    ph = np.cumsum(f) / SR
    tone = np.sin(2 * np.pi * ph) + 0.3 * np.sin(4 * np.pi * ph)
    rough = 0.65 + 0.35 * norm(lp(r.standard_normal(len(t)), 70))
    fric = band(r.standard_normal(len(t)), 1800, 6000) * 0.5
    return norm((tone * rough * 0.35 + fric) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.6)


def winddown():
    """The phone video freezes: a short low wind-down."""
    d = 0.34
    t = tt(d)
    f = 180 * (30 / 180) ** ((t / d) ** 0.7)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - (t / d) ** 2)
    air = lp(noise(d), 900) * env(d, 0.005, 4) * 0.4
    return norm((x + air) * np.clip(t / 0.01, 0, 1))


def keytap(seed=0):
    """A soft low key tap (an address typing out)."""
    r = np.random.default_rng(seed)
    return norm(lp(band(r.standard_normal(int(0.025 * SR)), 300, 2600) * env(0.025, 0.001, 9), 2400))


# level of each sound (dB) before a cue's own gain
LEVEL = {"swish": -11, "slide": -19, "thud": -11, "slam": 0, "zip": -11, "tile": -12, "boom": 1.5}


# ---------------------------------------------------------------- music bed
def _note(f, d, bright=1.0):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + 0.35 * bright * np.sin(4 * np.pi * f * t) + 0.12 * bright * np.sin(6 * np.pi * f * t)) * env(d, 0.004, 5.5)


def music(duration, quiet=(), bpm=112):
    """A light, quiet bed: kick, offbeat hat, clap, bass and a plucked line over Am F C G. Stereo array.
    Inside the quiet spans (seconds from the bed's start) the drums and bass drop out."""
    n = int(duration * SR)
    beat = 60.0 / bpm
    drums, bass, pluck = np.zeros(n + SR * 2), np.zeros(n + SR * 2), np.zeros(n + SR * 2)

    def put(buf, x, t0, g=1.0):
        i = int(t0 * SR)
        if 0 <= i < n:
            buf[i:i + len(x)] += x[: len(buf) - i] * g
    kick = sweep(120, 44, 0.22, 0.5) * env(0.22, 0.002, 6)
    hat = hp(noise(0.05), 7000) * env(0.05, 0.001, 8)
    clap = band(noise(0.12), 1000, 4500) * env(0.12, 0.002, 7)
    chords = [(110.0, [220.0, 261.63, 329.63]), (87.31, [174.61, 220.0, 261.63]), (130.81, [261.63, 329.63, 392.0]), (98.0, [196.0, 246.94, 293.66])]
    pattern = [0, 1, 2, 1, 0, 2, 1, 2]
    for b in range(int(duration / beat) + 2):
        t0 = b * beat
        root, tri = chords[(b // 4) % 4]
        put(drums, kick, t0, 1.0); put(drums, hat, t0 + beat / 2, 0.22)
        if b % 2 == 1:
            put(drums, clap, t0, 0.3)
        put(bass, _note(root, beat * 0.9, 0.6), t0, 0.55); put(bass, _note(root, beat * 0.4, 0.6), t0 + beat / 2, 0.35)
        for s in range(2):
            put(pluck, _note(tri[pattern[(b * 2 + s) % 8]] * 2, beat * 0.6), t0 + s * beat / 2, 0.28)
    drums, bass, pluck = drums[:n], bass[:n], pluck[:n]
    t = np.arange(n) / SR
    gate = np.ones(n)
    for a, b in quiet:
        gate *= 1 - np.clip((t - a) / 0.4, 0, 1) * np.clip((b - t) / 0.4, 0, 1)
    mono = (drums + lp(bass, 900)) * gate + lp(pluck, 5200) * (0.75 + 0.25 * gate)
    d = int(0.27 * SR)
    left, right = mono.copy(), mono.copy()
    left[d:] += lp(pluck, 3000)[:-d] * 0.2
    right[2 * d:] += lp(pluck, 3000)[:-2 * d] * 0.16
    out = np.stack([left, right], 1) * (np.clip(t / 0.3, 0, 1) * np.clip((duration - t) / 1.4, 0, 1))[:, None]
    return out


# ---------------------------------------------------------------- loudness (ITU-R BS.1770, integrated, gated)
def lufs(x, sr=SR):
    """Integrated loudness of a mono or stereo float array, in LUFS. -inf for silence."""
    x = np.asarray(x, dtype=float)
    if x.ndim == 1:
        x = x[:, None]
    # K-weighting: a high-shelf and a high-pass, coefficients for 48 kHz
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]
    y = lfilter(b2, a2, lfilter(b1, a1, x, axis=0), axis=0)
    blk, hop = int(0.4 * sr), int(0.1 * sr)
    if len(y) < blk:
        return float("-inf")
    ms = np.array([np.mean(y[i:i + blk] ** 2, axis=0).sum() for i in range(0, len(y) - blk + 1, hop)])
    with np.errstate(divide="ignore"):
        lk = -0.691 + 10 * np.log10(ms + 1e-20)
    g = ms[lk > -70]
    if not len(g):
        return float("-inf")
    rel = -0.691 + 10 * np.log10(g.mean()) - 10
    g2 = ms[(lk > -70) & (lk > rel)]
    return float(-0.691 + 10 * np.log10(g2.mean())) if len(g2) else float("-inf")


def room(x, amount=0.30):
    """One short shared room for all cues (stereo in, stereo out)."""
    t = tt(0.32)
    out = x.copy()
    for ch in (0, 1):
        ir = lp(hp(rng.standard_normal(len(t)), 300), 5200) * np.exp(-17 * t)
        ir /= np.sqrt(np.sum(ir ** 2))
        out[:, ch] += fftconvolve(x[:, 1 - ch] * 0.4 + x[:, ch] * 0.6, ir)[: len(x)] * amount
    return out
