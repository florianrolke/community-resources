"""Integrated loudness (LUFS, ITU-R BS.1770-4 / EBU R128) with numpy and scipy only.

  integrated(x, sr) -> LUFS of a mono (N,) or multichannel (N, C) float array; -inf for silence.

K-weighting (high shelf + high pass, coefficients for any sample rate), 400 ms blocks with 75 % overlap, an absolute
gate at -70 LUFS and a relative gate 10 LU under the ungated level.
"""
import math

import numpy as np
from scipy.signal import lfilter


def _k_filters(sr):
    f0, gain, q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    k = math.tan(math.pi * f0 / sr)
    vh = 10 ** (gain / 20)
    vb = vh ** 0.4996667741545416
    a0 = 1 + k / q + k * k
    b1 = [(vh + vb * k / q + k * k) / a0, 2 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0]
    a1 = [1.0, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
    f0, q = 38.13547087602444, 0.5003270373238773
    k = math.tan(math.pi * f0 / sr)
    a0 = 1 + k / q + k * k
    b2 = [1.0, -2.0, 1.0]
    a2 = [1.0, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
    return (b1, a1), (b2, a2)


def integrated(x, sr):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    (b1, a1), (b2, a2) = _k_filters(sr)
    y = lfilter(b2, a2, lfilter(b1, a1, x, axis=0), axis=0)
    block, step = int(round(0.4 * sr)), int(round(0.1 * sr))
    if len(y) < block:
        return float("-inf")
    starts = range(0, len(y) - block + 1, step)
    z = np.array([np.mean(y[s:s + block] ** 2, axis=0) for s in starts])     # (blocks, channels)
    zs = z.sum(axis=1)                                                    # channel weights 1.0 (L, R, C)
    with np.errstate(divide="ignore"):
        lk = -0.691 + 10 * np.log10(zs)
    keep = lk > -70.0
    if not np.any(keep):
        return float("-inf")
    rel = -0.691 + 10 * np.log10(zs[keep].mean()) - 10.0
    keep2 = keep & (lk > rel)
    if not np.any(keep2):
        return float("-inf")
    return float(-0.691 + 10 * np.log10(zs[keep2].mean()))
