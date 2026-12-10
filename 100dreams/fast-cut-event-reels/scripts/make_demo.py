"""Make the demo media at $0: 12 short synthetic clips and 6 still images of an imaginary expo (abstract scenes, no
people), each with movement, color and a readable label, plus a synthesized music bed on a 120 BPM grid (one beat =
0.5 s). numpy, OpenCV, Pillow, scipy and ffmpeg. The same files come out on every computer.

    python -X utf8 scripts/make_demo.py [--out examples/demo]

Writes <out>/media/ (clips: 1080 x 1920, 30 fps, 6 s; stills: 2160 x 3840 JPEG) and <out>/music/demo-music.wav
(20 s: a one-second lead-in, the groove from 1.0 s, a soft low final chord at 16.5 s). The demo cut,
examples/demo/demo.cut.json, uses all of them. Existing files are kept, never overwritten. Takes 3 to 5 minutes.
"""
import argparse
import math
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

import common

W, H, FPS, SECONDS = 1080, 1920, 30, 6.0
N = int(FPS * SECONDS)
FONT = None


# ---------------------------------------------------------------- drawing helpers
def font(size):
    return ImageFont.truetype(FONT, size)


def sprite(text, size, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0), pill=None, pad=None):
    """Text as an RGBA array. pill = RGBA color of a rounded plate behind it."""
    f = font(size)
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    pad = int(size * 0.45) if pad is None else pad
    im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if pill:
        d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=pill)
    d.text((pad - l, pad - t), text, font=f, fill=fill + (255,), stroke_width=stroke, stroke_fill=stroke_fill)
    return np.asarray(im)


def label(text, scale=1.0):
    return sprite(text, int(58 * scale), pill=(10, 10, 16, 175), pad=int(30 * scale))


def over(dst, spr, cx, cy, alpha=1.0):
    """Alpha-composite an RGBA sprite centered at (cx, cy) onto an RGB uint8 frame, in place."""
    h, w = spr.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if xb <= xa or yb <= ya:
        return dst
    s = spr[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32)
    a = s[..., 3:4] / 255.0 * alpha
    reg = dst[ya:yb, xa:xb].astype(np.float32)
    dst[ya:yb, xa:xb] = (reg * (1 - a) + s[..., :3] * a).astype(np.uint8)
    return dst


def add(dst, light):
    """Additive light (float32 RGB, 0..255) onto an RGB uint8 frame."""
    return np.clip(dst.astype(np.float32) + light, 0, 255).astype(np.uint8)


def vgrad(top, bottom, w=W, h=H):
    k = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    g = np.float32(top) * (1 - k) + np.float32(bottom) * k
    return np.repeat(g, w, axis=1).astype(np.uint8)


def glow(spr, radius, color, strength=1.0):
    """A blurred colored halo of a sprite's alpha, as float32 RGB light the size of the sprite plus a margin."""
    m = radius * 3
    a = np.zeros((spr.shape[0] + 2 * m, spr.shape[1] + 2 * m), np.float32)
    a[m:-m, m:-m] = spr[..., 3] / 255.0
    a = cv2.GaussianBlur(a, (0, 0), radius)
    return a[..., None] * np.float32(color)[None, None, :] * strength


def add_at(dst, light, cx, cy):
    h, w = light.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if xb > xa and yb > ya:
        dst[ya:yb, xa:xb] = np.clip(dst[ya:yb, xa:xb].astype(np.float32) + light[ya - y0:yb - y0, xa - x0:xb - x0],
                                    0, 255).astype(np.uint8)
    return dst


def soft_light(w, h, cx, cy, rx, ry, color, small=4):
    """A soft elliptical light, computed at low resolution and scaled up (fast)."""
    sw, sh = w // small, h // small
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    g = np.exp(-(((xx - cx / small) / (rx / small)) ** 2 + ((yy - cy / small) / (ry / small)) ** 2))
    g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)
    return g[..., None] * np.float32(color)[None, None, :]


def cone(w, h, apex, angle, spread, length, color, small=4):
    """A spotlight cone (soft), as float32 light."""
    sw, sh = w // small, h // small
    m = np.zeros((sh, sw), np.float32)
    ax, ay = apex[0] / small, apex[1] / small
    a0, a1 = angle - spread, angle + spread
    L = length / small
    pts = np.array([[ax, ay], [ax + L * math.sin(a0), ay + L * math.cos(a0)],
                    [ax + L * math.sin(a1), ay + L * math.cos(a1)]], np.int32)
    cv2.fillConvexPoly(m, pts, 1.0, lineType=cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 6)
    yy = np.linspace(0, 1, sh, dtype=np.float32)[:, None]
    m *= np.clip(1.15 - yy, 0, 1)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    return m[..., None] * np.float32(color)[None, None, :]


def rng(seed):
    return np.random.default_rng(seed)


# ---------------------------------------------------------------- the 12 clips (frame i of N)
def clip_stage_clock():
    bg = vgrad((196, 30, 98), (60, 10, 40))
    cv2.ellipse(bg, (W // 2, 1640), (620, 170), 0, 0, 360, (120, 25, 75), -1, cv2.LINE_AA)
    cv2.rectangle(bg, (80, 440), (1000, 900), (255, 120, 190), 6, cv2.LINE_AA)
    cv2.rectangle(bg, (86, 446), (994, 894), (18, 8, 26), -1)
    lab = label("MAIN STAGE CLOCK")
    digits = {}
    floor = soft_light(W, H, W / 2, 1640, 640, 200, (255, 90, 170))
    def frame(i):
        t = i / FPS
        f = bg.copy()
        left = 43 * 60 - int(t)
        s = f"{left // 60:02d}:{left % 60:02d}"
        if s not in digits:
            digits[s] = sprite(s, 300, fill=(255, 244, 236))
        over(f, digits[s], W / 2, 670)
        if int(t * 2) % 2 == 0:
            cv2.circle(f, (150, 500), 16, (255, 50, 60), -1, cv2.LINE_AA)
        light = floor * (0.55 + 0.15 * math.sin(t * 3))
        light += cone(W, H, (120, 0), 0.35 + 0.25 * math.sin(t * 1.3), 0.12, 2200, (255, 220, 240)) * 0.22
        light += cone(W, H, (960, 0), -0.35 - 0.25 * math.sin(t * 1.1 + 1), 0.12, 2200, (255, 220, 240)) * 0.22
        f = add(f, light)
        return over(f, lab, W / 2, 360)
    return frame


def clip_stage():
    bg = vgrad((14, 12, 40), (40, 20, 60))
    cv2.rectangle(bg, (0, 1450), (W, H), (30, 22, 50), -1)
    cv2.rectangle(bg, (380, 1180), (700, 1460), (70, 60, 110), -1)
    cv2.rectangle(bg, (380, 1180), (700, 1200), (160, 140, 220), -1)
    cv2.rectangle(bg, (140, 470), (940, 860), (25, 25, 60), -1)
    cv2.rectangle(bg, (140, 470), (940, 860), (120, 120, 220), 4, cv2.LINE_AA)
    lab = label("THE STAGE")
    title = sprite("WELCOME", 150, fill=(200, 210, 255))
    over(bg, title, W / 2, 665)
    def frame(i):
        t = i / FPS
        light = cone(W, H, (200, 0), 0.25 * math.sin(t * 1.7), 0.10, 2300, (60, 220, 255)) * 0.55
        light += cone(W, H, (540, 0), 0.30 * math.sin(t * 1.2 + 2), 0.09, 2300, (255, 80, 200)) * 0.55
        light += cone(W, H, (880, 0), 0.25 * math.sin(t * 1.5 + 4), 0.10, 2300, (255, 180, 60)) * 0.55
        light += soft_light(W, H, 540 + 260 * math.sin(t * 1.2), 1500, 300, 90, (255, 200, 255)) * 0.5
        return over(add(bg, light), lab, W / 2, 360)
    return frame


def clip_tables():
    big = np.zeros((2400, 1500, 3), np.uint8)
    big[:] = (34, 38, 52)
    for x in range(0, 1500, 120):
        cv2.line(big, (x, 0), (x, 2400), (44, 50, 66), 2)
    for y in range(0, 2400, 120):
        cv2.line(big, (0, y), (1500, y), (44, 50, 66), 2)
    centers = [(450 + 300 * c, 690 + 330 * r) for r in range(4) for c in range(3)]
    for k, (x, y) in enumerate(centers):
        cv2.circle(big, (x, y), 112, (60, 82, 130), -1, cv2.LINE_AA)
        cv2.circle(big, (x, y), 112, (120, 160, 230), 4, cv2.LINE_AA)
        for a in range(4):
            ang = a * math.pi / 2 + k * 0.4
            px, py = int(x + 70 * math.cos(ang)), int(y + 70 * math.sin(ang))
            box = cv2.boxPoints(((px, py), (54, 36), math.degrees(ang)))
            cv2.fillConvexPoly(big, box.astype(np.int32), (120, 230, 255), cv2.LINE_AA)
        num = sprite(str(k + 1), 64, fill=(255, 255, 255))
        over(big, num, x, y)
    lab = label("12 TABLES")
    def frame(i):
        t = i / FPS
        ang = 4 * math.sin(t * 0.5)
        m = cv2.getRotationMatrix2D((750, 1200), ang, 1.0 + 0.02 * t)
        m[0, 2] -= 210 - 25 * t
        m[1, 2] -= 160
        f = cv2.warpAffine(big, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return over(f, lab, W / 2, 360)
    return frame


def clip_brief():
    bg = vgrad((10, 16, 40), (24, 30, 70))
    cv2.rectangle(bg, (70, 430), (1010, 900), (244, 240, 232), -1)
    cv2.rectangle(bg, (70, 430), (1010, 520), (230, 60, 130), -1)
    head = sprite("THE BRIEF", 72, fill=(255, 255, 255))
    over(bg, head, W / 2, 475)
    lab = label("BIG SCREEN")
    lines = ["BUILD A ROBOT", "IN 43 MINUTES"]
    full = [sprite(l, 112, fill=(30, 30, 46)) for l in lines]
    def frame(i):
        t = i / FPS
        f = bg.copy()
        shown = int(min(1.0, t / 1.8) * sum(len(l) for l in lines))
        y = 630
        for l, spr in zip(lines, full):
            k = min(len(l), shown)
            shown -= k
            if k:
                part = sprite(l[:k], 112, fill=(30, 30, 46))
                over(f, part, 110 + part.shape[1] / 2, y)
            y += 150
        if int(t * 2.5) % 2 == 0:
            cv2.rectangle(f, (110, 845), (150, 862), (230, 60, 130), -1)
        light = soft_light(W, H, 540, 820, 700, 500, (255, 255, 255)) * 0.06
        return over(add(f, light), lab, W / 2, 360)
    return frame


def clip_tunnel():
    lab = label("WHITE TUNNEL")
    def frame(i):
        t = i / FPS
        f = np.full((H, W, 3), (38, 30, 70), np.uint8)
        for k in range(14, -1, -1):
            s = ((k + (t * 1.2) % 1.0) / 14.0) ** 2.2
            hw, hh = int(40 + 700 * s), int(70 + 1300 * s)
            c = int(120 + 135 * min(1.0, s * 1.6))
            col = (c, c - 10, min(255, c + 30)) if k % 2 == 0 else (60, 50, 110)
            cv2.rectangle(f, (W // 2 - hw, 980 - hh), (W // 2 + hw, 980 + hh), col, -1, cv2.LINE_AA)
        return over(f, lab, W / 2, 360)
    return frame


def clip_arch():
    bg = vgrad((255, 150, 70), (70, 40, 110))
    cv2.ellipse(bg, (W // 2, 1250), (560, 420), 0, 180, 360, (40, 28, 60), -1, cv2.LINE_AA)
    for k in range(9):
        cv2.ellipse(bg, (W // 2, 1250), (560 - k * 55, 420 - k * 42), 0, 180, 360, (255, 200, 120), 2, cv2.LINE_AA)
    cv2.rectangle(bg, (0, 1250), (W, H), (52, 40, 64), -1)
    for k in range(-8, 9):
        cv2.line(bg, (W // 2 + k * 30, 1250), (W // 2 + k * 260, H), (80, 66, 96), 3, cv2.LINE_AA)
    cv2.ellipse(bg, (W // 2, 1280), (330, 520), 0, 180, 360, (255, 122, 26), 70, cv2.LINE_AA)
    lab = label("ORANGE ARCH")
    def frame(i):
        t = i / FPS
        s = 1.0 + 0.012 * t
        m = cv2.getRotationMatrix2D((W / 2, 1100), 0, s)
        f = cv2.warpAffine(bg, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        light = soft_light(W, H, -200 + 260 * t, 900, 160, 900, (255, 220, 160)) * 0.35
        return over(add(f, light), lab, W / 2, 360)
    return frame


def clip_color_wall():
    palette = np.float32([(255, 89, 94), (255, 202, 58), (138, 201, 38), (25, 130, 196), (106, 76, 147),
                          (255, 146, 76), (54, 214, 231), (240, 98, 146)])
    cols, rows, size = 9, 16, 120
    r = rng(5)
    base = r.integers(0, len(palette), (rows, cols))
    q = sprite("WHAT COLOR", 96, fill=(255, 255, 255))
    q2 = sprite("IS NEXT?", 96, fill=(255, 255, 255))
    lab = label("COLOR WALL")
    def frame(i):
        t = i / FPS
        idx = (base + ((np.arange(cols)[None, :] + np.arange(rows)[:, None]) * 0.35 + t * 2.0).astype(int)) % len(palette)
        tiles = palette[idx]
        f = cv2.resize(tiles, (cols * size, rows * size), interpolation=cv2.INTER_NEAREST)[:H, :W]
        f = f.astype(np.uint8)
        for x in range(0, W, size):
            f[:, x:x + 6] = 20
        for y in range(0, H, size):
            f[y:y + 6, :] = 20
        cv2.rectangle(f, (150, 470), (930, 780), (20, 20, 28), -1)
        over(f, q, W / 2, 565)
        over(f, q2, W / 2, 690)
        return over(f, lab, W / 2, 360)
    return frame


def clip_confetti():
    bg = vgrad((60, 20, 80), (16, 10, 30))
    r = rng(8)
    n = 260
    x0, y0 = r.uniform(0, W, n), r.uniform(-H, H, n)
    vy, vx, rot = r.uniform(180, 420, n), r.uniform(-60, 60, n), r.uniform(-4, 4, n)
    cols = np.array([(255, 210, 63), (255, 105, 180), (80, 220, 255), (255, 255, 255)])[r.integers(0, 4, n)]
    sz = r.uniform(18, 40, n)
    lab = label("CONFETTI")
    def frame(i):
        t = i / FPS
        f = bg.copy()
        for k in range(n):
            y = (y0[k] + vy[k] * t) % (2 * H) - H * 0.5
            x = (x0[k] + vx[k] * t + 30 * math.sin(t * 3 + k)) % W
            if -50 < y < H + 50:
                box = cv2.boxPoints(((x, y), (sz[k], sz[k] * 0.5), math.degrees(rot[k] * t + k)))
                cv2.fillConvexPoly(f, box.astype(np.int32), tuple(int(c) for c in cols[k]), cv2.LINE_AA)
        return over(f, lab, W / 2, 360)
    return frame


def towers(seed, count, wmin, wmax, hmin, hmax, color, windows, width):
    r = rng(seed)
    layer = np.zeros((H, width, 4), np.uint8)
    x = 0
    while x < width:
        w, h = int(r.uniform(wmin, wmax)), int(r.uniform(hmin, hmax))
        cv2.rectangle(layer, (x, H - h), (x + w, H), color + (255,), -1)
        if r.random() < 0.3:
            cv2.rectangle(layer, (x + w // 2 - 6, H - h - 120), (x + w // 2 + 6, H - h), color + (255,), -1)
        if windows:
            for wy in range(H - h + 30, H - 40, 46):
                for wx in range(x + 16, x + w - 20, 34):
                    if r.random() < 0.45:
                        cv2.rectangle(layer, (wx, wy), (wx + 14, wy + 20), (255, 214, 120, 255), -1)
        x += w + int(r.uniform(6, 40))
    return layer


def clip_skyline():
    sky = vgrad((40, 50, 120), (250, 140, 90))
    far = towers(11, 0, 90, 180, 500, 900, (70, 60, 110), False, 3 * W)
    near = towers(12, 0, 140, 260, 700, 1300, (25, 20, 40), True, 3 * W)
    lab = label("SKYLINE")
    def frame(i):
        t = i / FPS
        f = sky.copy()
        for layer, speed in ((far, 60), (near, 200)):
            off = int(t * speed) % (2 * W)
            part = layer[:, off:off + W]
            a = part[..., 3:4].astype(np.float32) / 255
            f = (f * (1 - a) + part[..., :3] * a).astype(np.uint8)
        return over(f, lab, W / 2, 360)
    return frame


def clip_street():
    lab = label("NIGHT DRIVE")
    sky = vgrad((10, 10, 30), (40, 30, 70))
    hz = 900
    def frame(i):
        t = i / FPS
        f = sky.copy()
        cv2.rectangle(f, (0, hz), (W, H), (24, 22, 30), -1)
        road = np.array([[W // 2 - 30, hz], [W // 2 + 30, hz], [W + 500, H], [-500, H]], np.int32)
        cv2.fillConvexPoly(f, road, (46, 44, 54), cv2.LINE_AA)
        for k in range(12):
            z = ((k / 12.0) + t * 0.9) % 1.0
            p0, p1 = z ** 2.4, min(1.0, (z + 0.035) ** 2.4)
            y0, y1 = hz + (H - hz) * p0, hz + (H - hz) * p1
            w0, w1 = 4 + 40 * p0, 4 + 40 * p1
            pts = np.array([[W / 2 - w0, y0], [W / 2 + w0, y0], [W / 2 + w1, y1], [W / 2 - w1, y1]], np.int32)
            cv2.fillConvexPoly(f, pts, (240, 220, 150), cv2.LINE_AA)
        small = 8
        yy, xx = np.mgrid[0:H // small, 0:W // small].astype(np.float32)
        g = np.zeros_like(xx)
        for k in range(5):
            z = ((k / 5.0) + t * 0.5) % 1.0
            p = z ** 2.0
            for side in (-1, 1):
                x, y, rad = W / 2 + side * (60 + 900 * p), hz - 40 - 700 * p, 30 + 140 * p
                g += np.exp(-(((xx - x / small) / (rad / small)) ** 2 + ((yy - y / small) / (rad / small)) ** 2))
        g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
        light = g[..., None] * np.float32((255, 190, 110))[None, None, :] * 0.9
        return over(add(f, light), lab, W / 2, 360)
    return frame


def clip_neon():
    r = rng(14)
    wall = (r.random((H // 8, W // 8)) * 26 + 20).astype(np.uint8)
    wall = cv2.resize(wall, (W, H), interpolation=cv2.INTER_NEAREST)
    bg = np.stack([wall + 6, wall, wall + 12], -1)
    for y in range(0, H, 64):
        bg[y:y + 4] = 14
    s1, s2 = sprite("OPEN", 230, fill=(255, 120, 200)), sprite("LATE", 230, fill=(120, 240, 255))
    g1, g2 = glow(s1, 22, (255, 60, 170), 1.6), glow(s2, 22, (40, 200, 255), 1.6)
    lab = label("NEON SIGN")
    flick = set(r.choice(N, 14, replace=False).tolist())
    def frame(i):
        f = bg.copy()
        on = 0.35 if i in flick else 1.0
        add_at(f, g1 * on, W / 2, 620)
        add_at(f, g2, W / 2, 840)
        over(f, s1, W / 2, 620, on)
        over(f, s2, W / 2, 840)
        return over(f, lab, W / 2, 360)
    return frame


def clip_waves():
    lab = label("LIGHT WAVES")
    xs = np.arange(W, dtype=np.float32)
    cols = [(80, 220, 255), (255, 105, 180), (255, 210, 63), (140, 255, 170), (160, 120, 255), (255, 150, 80)]
    def frame(i):
        t = i / FPS
        f = np.full((H, W, 3), (8, 14, 40), np.uint8)
        for k, c in enumerate(cols):
            y = 640 + k * 150 + 70 * np.sin(xs / 160 + t * (1.6 + 0.3 * k) + k)
            pts = np.stack([xs, y], 1).astype(np.int32)
            cv2.polylines(f, [pts], False, c, 18, cv2.LINE_AA)
        f = cv2.add(f, cv2.GaussianBlur(f, (0, 0), 12))
        return over(f, lab, W / 2, 360)
    return frame


CLIPS = {
    "stage-clock.mp4": clip_stage_clock, "stage.mp4": clip_stage, "tables.mp4": clip_tables,
    "brief.mp4": clip_brief, "tunnel.mp4": clip_tunnel, "arch.mp4": clip_arch, "color-wall.mp4": clip_color_wall,
    "confetti.mp4": clip_confetti, "skyline.mp4": clip_skyline, "street.mp4": clip_street, "neon.mp4": clip_neon,
    "waves.mp4": clip_waves,
}


# ---------------------------------------------------------------- the 6 stills (2160 x 3840)
SW, SH = 2160, 3840


def still_base(top, bottom):
    return vgrad(top, bottom, SW, SH)


def still_robot():
    f = still_base((110, 170, 230), (230, 220, 210))
    dy = -800  # the robot stands in the upper half, above the title
    cv2.rectangle(f, (0, 2600 + dy), (SW, SH), (190, 180, 170), -1)
    for k in range(-10, 11):
        cv2.line(f, (SW // 2 + k * 60, 2600 + dy), (SW // 2 + k * 420, SH), (170, 160, 150), 5, cv2.LINE_AA)
    cv2.ellipse(f, (1080, 2960 + dy), (620, 90), 0, 0, 360, (140, 130, 125), -1, cv2.LINE_AA)
    for lx in (620, 820, 1340, 1540):
        cv2.rectangle(f, (lx, 2360 + dy), (lx + 90, 2920 + dy), (90, 96, 110), -1)
        cv2.circle(f, (lx + 45, 2640 + dy), 70, (120, 126, 140), -1, cv2.LINE_AA)
    cv2.rectangle(f, (1470, 1900 + dy), (1620, 2100 + dy), (90, 96, 110), -1)  # neck
    cv2.rectangle(f, (520, 1980 + dy), (1640, 2440 + dy), (205, 212, 222), -1)
    cv2.rectangle(f, (520, 1980 + dy), (1640, 2440 + dy), (90, 96, 110), 14)
    cv2.line(f, (540, 2020 + dy), (380, 1820 + dy), (90, 96, 110), 30, cv2.LINE_AA)  # tail
    cv2.rectangle(f, (1500, 1620 + dy), (1960, 2020 + dy), (205, 212, 222), -1)
    cv2.rectangle(f, (1500, 1620 + dy), (1960, 2020 + dy), (90, 96, 110), 14)
    cv2.rectangle(f, (1580, 1720 + dy), (1900, 1820 + dy), (40, 220, 255), -1)
    over(f, label("ROBOT DOG", 2.0), SW / 2, 560)
    return f


def still_poster():
    f = still_base((60, 50, 70), (30, 26, 40))
    for y in range(0, SH, 140):
        f[y:y + 8] = (44, 38, 54)
    cv2.rectangle(f, (300, 1100), (1860, 3300), (250, 236, 210), -1)
    over(f, sprite("DEMO DAY", 300, fill=(230, 60, 130)), SW / 2, 1500)
    over(f, sprite("EXPO", 420, fill=(30, 30, 46)), SW / 2, 1900)
    over(f, sprite("TWELVE TABLES. ONE CLOCK.", 100, fill=(60, 60, 80)), SW / 2, 2280)
    r = rng(21)
    qr = (r.random((21, 21)) < 0.5).astype(np.uint8) * 255  # a made-up code; the demo blurs it like a real one
    for (a, b) in ((0, 0), (0, 14), (14, 0)):
        qr[a:a + 7, b:b + 7] = 0
        qr[a + 1:a + 6, b + 1:b + 6] = 255
        qr[a + 2:a + 5, b + 2:b + 5] = 0
    qr = cv2.resize(255 - qr, (520, 520), interpolation=cv2.INTER_NEAREST)
    f[2620:3140, 1200:1720] = np.stack([qr] * 3, -1)
    over(f, label("POSTER", 2.0), SW / 2, 760)
    return f


def still_sunset():
    f = still_base((60, 40, 120), (255, 150, 80))
    cv2.circle(f, (1080, 2200), 360, (255, 220, 140), -1, cv2.LINE_AA)
    f = add(f, soft_light(SW, SH, 1080, 2200, 900, 900, (255, 160, 90), 8) * 0.5)
    sea = vgrad((60, 50, 110), (20, 20, 50), SW, SH - 2350)
    f[2350:] = sea
    r = rng(23)
    for k in range(70):
        y = int(2380 + (k / 70) ** 1.6 * 1400)
        w = int(120 + 500 * (k / 70) * r.random())
        cv2.line(f, (1080 - w, y), (1080 + w, y), (255, 190, 120), 6 + k // 10, cv2.LINE_AA)
    over(f, label("SUNSET", 2.0), SW / 2, 760)
    return f


def still_tower():
    f = still_base((20, 30, 90), (90, 120, 200))
    pts = np.array([[900, 3840], [1000, 900], [1080, 500], [1160, 900], [1260, 3840]], np.int32)
    cv2.fillConvexPoly(f, pts, (20, 24, 40), cv2.LINE_AA)
    cv2.line(f, (1080, 500), (1080, 120), (20, 24, 40), 22, cv2.LINE_AA)
    r = rng(24)
    for y in range(1000, 3800, 60):
        half = int(80 + (y - 900) / 2900 * 170)
        for x in range(1080 - half + 20, 1080 + half - 20, 40):
            if r.random() < 0.5:
                cv2.rectangle(f, (x, y), (x + 18, y + 26), (255, 214, 140), -1)
    f = add(f, soft_light(SW, SH, 1080, 300, 60, 60, (255, 80, 80), 8))
    over(f, label("TOWER", 2.0), SW / 2, 760)
    return f


def still_trophy():
    f = still_base((30, 20, 40), (10, 8, 16))
    f = add(f, cone(SW, SH, (1080, 0), 0.0, 0.22, 4200, (255, 230, 190), 8) * 0.5)
    cv2.rectangle(f, (760, 3000), (1400, 3500), (50, 40, 60), -1)
    cv2.rectangle(f, (860, 2700), (1300, 3000), (200, 150, 40), -1)
    cv2.rectangle(f, (1010, 2150), (1150, 2700), (220, 170, 50), -1)
    cv2.ellipse(f, (1080, 1650), (420, 520), 0, 0, 180, (235, 185, 60), -1, cv2.LINE_AA)
    cv2.rectangle(f, (660, 1250), (1500, 1650), (235, 185, 60), -1)
    cv2.ellipse(f, (660, 1500), (170, 220), 0, 90, 270, (210, 160, 40), 40, cv2.LINE_AA)
    cv2.ellipse(f, (1500, 1500), (170, 220), 0, -90, 90, (210, 160, 40), 40, cv2.LINE_AA)
    cv2.line(f, (820, 1350), (880, 1900), (255, 240, 180), 26, cv2.LINE_AA)
    over(f, label("TROPHY", 2.0), SW / 2, 760)
    return f


def still_lanterns():
    f = still_base((14, 10, 30), (40, 20, 50))
    r = rng(26)
    light = np.zeros((SH, SW, 3), np.float32)
    for k in range(5):
        y0 = 1300 + k * 460
        cv2.line(f, (0, y0 - 200), (SW, y0 + 80), (60, 50, 70), 6, cv2.LINE_AA)
        for j in range(5):
            x = int(220 + j * 430 + r.uniform(-60, 60))
            y = int(y0 - 200 + 280 * x / SW + 120)
            col = [(255, 170, 60), (255, 110, 90), (255, 210, 110)][(k + j) % 3]
            cv2.line(f, (x, y - 120), (x, y - 60), (60, 50, 70), 4, cv2.LINE_AA)
            cv2.ellipse(f, (x, y), (95, 120), 0, 0, 360, col, -1, cv2.LINE_AA)
            light += soft_light(SW, SH, x, y, 260, 300, col, 16) * 0.5
    f = add(f, light)
    over(f, label("LANTERNS", 2.0), SW / 2, 760)
    return f


STILLS = {"robot.jpg": still_robot, "poster.jpg": still_poster, "sunset.jpg": still_sunset, "tower.jpg": still_tower,
          "trophy.jpg": still_trophy, "lanterns.jpg": still_lanterns}


# ---------------------------------------------------------------- music: 120 BPM, A minor, 20 s
SR = 48000


def _lp(x, f):
    return sosfilt(butter(2, f, btype="lowpass", fs=SR, output="sos"), x)


def _hp(x, f):
    return sosfilt(butter(2, f, btype="highpass", fs=SR, output="sos"), x)


def _env(d, attack=0.004, k=5.0):
    t = np.arange(int(d * SR)) / SR
    return np.clip(t / attack, 0, 1) * np.exp(-k * t / d)


def _tone(f, d, harm=(1.0, 0.4, 0.15)):
    t = np.arange(int(d * SR)) / SR
    return sum(a * np.sin(2 * np.pi * f * (h + 1) * t) for h, a in enumerate(harm))


def music(total=20.0):
    n = int(total * SR)
    L, R = np.zeros(n + SR), np.zeros(n + SR)
    r = rng(30)

    def put(x, t0, gl=1.0, gr=None):
        i = int(round(t0 * SR))
        if 0 <= i < n:
            m = min(len(x), len(L) - i)
            L[i:i + m] += x[:m] * gl
            R[i:i + m] += x[:m] * (gl if gr is None else gr)
    kick = np.sin(2 * np.pi * np.cumsum(120 * (45 / 120) ** (np.arange(int(0.25 * SR)) / (0.25 * SR)) ** 0.5) / SR) \
        * _env(0.25, 0.002, 6)
    hat = _hp(r.standard_normal(int(0.045 * SR)), 6500) * _env(0.045, 0.001, 7)
    clap = _lp(_hp(r.standard_normal(int(0.14 * SR)), 900), 4200) * _env(0.14, 0.002, 7)
    chords = [(110.0, [220.0, 261.63, 329.63]), (87.31, [174.61, 220.0, 261.63]),
              (130.81, [196.0, 261.63, 329.63]), (98.0, [196.0, 246.94, 293.66])]
    beat, start, end = 0.5, 1.0, 16.5
    # lead-in pad (0 to 1 s) and pads under every bar
    for bar in range(int(total / 2) + 1):
        root, tri = chords[bar % 4]
        t0 = bar * 2.0
        if t0 >= end:
            break
        pad = sum(_tone(f, 2.0, (1.0, 0.2)) for f in tri) * np.clip(np.arange(int(2.0 * SR)) / (0.15 * SR), 0, 1)
        put(_lp(pad, 1600) * 0.10, t0, 0.9, 1.1)
    b = 0
    while start + b * beat < end - 1e-6:
        t0 = start + b * beat
        root, tri = chords[int(t0 // 2.0) % 4]
        put(kick, t0, 1.0)
        put(hat, t0 + beat / 2, 0.16, 0.12)
        if b % 2 == 1:
            put(clap, t0, 0.22, 0.26)
        put(_lp(_tone(root, beat * 0.45, (1.0, 0.5, 0.25)), 700) * _env(beat * 0.45, 0.003, 3.0), t0, 0.45)
        put(_lp(_tone(root, beat * 0.4, (1.0, 0.5, 0.25)), 700) * _env(beat * 0.4, 0.003, 3.0), t0 + beat / 2, 0.32)
        for s in range(2):
            f = tri[(b * 2 + s) % 3] * 2
            put(_lp(_tone(f, beat * 0.45), 3800) * _env(beat * 0.45, 0.003, 6.0), t0 + s * beat / 2,
                0.14 if s else 0.10, 0.10 if s else 0.14)
        b += 1
    # final: a soft low A minor chord on the last cut, ringing out
    ring = 3.5
    fin = sum(_tone(f, ring, (1.0, 0.3)) for f in (55.0, 110.0, 164.81, 220.0, 261.63)) * _env(ring, 0.004, 2.5)
    put(_lp(fin, 1400) * 0.22, end, 1.0)
    put(kick * 1.2, end, 1.0)
    out = np.stack([L[:n], R[:n]], 1)
    t = np.arange(n) / SR
    out *= np.clip(t / 0.05, 0, 1)[:, None] * np.clip((total - t) / 1.0, 0, 1)[:, None]
    out = np.tanh(2.0 * out / max(1e-9, np.max(np.abs(out))))  # dense like a mastered track, so the mix
    out *= 10 ** (-1 / 20) / max(1e-9, np.max(np.abs(out)))   # levels to -14 LUFS well under the peak ceiling
    return out


# ---------------------------------------------------------------- main
def write_clip(path, make, ffmpeg):
    frame = make()
    cmd = [ffmpeg, "-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           *common.FFMPEG_PIPE_IN, "-i", "-",
           "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", "-n", str(path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(np.ascontiguousarray(frame(i)).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit(f"ffmpeg failed writing {path}")


def main():
    global FONT
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(common.KIT_ROOT / "examples" / "demo"), help="demo folder")
    a = ap.parse_args()
    ffmpeg = common.find_ffmpeg()
    FONT = common.find_font()
    media, music_dir = Path(a.out) / "media", Path(a.out) / "music"
    media.mkdir(parents=True, exist_ok=True)
    music_dir.mkdir(parents=True, exist_ok=True)
    for name, make in CLIPS.items():
        p = media / name
        if p.exists():
            print(f"kept   {p} (already there)")
            continue
        write_clip(p, make, ffmpeg)
        print(f"wrote  {p}", flush=True)
    for name, make in STILLS.items():
        p = media / name
        if p.exists():
            print(f"kept   {p} (already there)")
            continue
        Image.fromarray(make()).save(p, quality=90)
        print(f"wrote  {p}", flush=True)
    p = music_dir / "demo-music.wav"
    if p.exists():
        print(f"kept   {p} (already there)")
    else:
        x = music()
        wavfile.write(p, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
        print(f"wrote  {p} ({len(x) / SR:.1f} s)")


if __name__ == "__main__":
    main()
