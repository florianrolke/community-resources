"""Render the silent picture of a reel from a cut JSON: beat cuts, punch zooms, whip pans, zoom-through and push
transitions, RGB split hits, split screen, light leaks and kinetic titles. Reads the media; never overwrites an output.

Usage: python -X utf8 scripts/render_reel.py <cut.json> <out.mp4> [--allow-absolute]

The picture math is the one of the reels in examples/dubai-future-week, unchanged. ffmpeg comes from FFMPEG or the
PATH, the title font from the kit's fonts folder or the system (scripts/common.py). Every file the cut names is
checked first: it must lie inside its folder (media_dir, overlay_dir) and have a video or picture extension.
Folders must lie under the cut file's folder or be the kit's own, unless --allow-absolute is given (your own
trusted cut). ffmpeg reads the media as local files with media demuxers only. Usually run through
scripts/reel.py render, which also mixes the sound.
"""
import json, math, os, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

import common

FFMPEG = common.find_ffmpeg()
W, H = 1080, 1920
SAFE = (65, 288, 888, 1248)  # text and faces stay inside this box
ACCENT = (255, 210, 63)


FONT = common.find_font()
DIRS = {}  # the cut's folders, resolved by common.open_cut


def media(name, photo=False):
    """The checked path of a clip or photo named in the cut (inside media_dir)."""
    return str(common.resolve_file(DIRS["media"], name, common.IMAGE_EXT if photo else common.VIDEO_EXT, "media"))


def video_frames(path, t_in, n, speed=1.0, w=W, h=H):
    vf = f"setpts=PTS/{speed},fps=30,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
    cmd = [FFMPEG, "-v", "error", "-threads", "4", "-ss", f"{t_in:.3f}", *common.FFMPEG_FILE_IN, "-i", path,
           "-vf", vf,
           "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    if len(arr) < n:  # pad by holding the last frame
        arr = np.concatenate([arr, np.repeat(arr[-1:], n - len(arr), 0)])
    return arr


def blur_regions(im, blurs):
    """Blur boxes with a feathered edge, so no hard rectangle shows."""
    for x0, y0, x1, y1 in blurs or []:
        r = max(24, (y1 - y0) // 5)
        soft = im.filter(ImageFilter.GaussianBlur(r))
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rectangle((x0, y0, x1, y1), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(max(12, r // 2)))
        im = Image.composite(soft, im, mask)
    return im


def photo_frames(path, n, crop, blurs, kb="in"):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    x, y, cw, ch = crop
    pad = 200  # blur on a padded crop only, which keeps large photos fast
    bx0, by0 = max(0, x - pad), max(0, y - pad)
    im = im.crop((bx0, by0, min(im.width, x + cw + pad), min(im.height, y + ch + pad)))
    im = blur_regions(im, [(a - bx0, b - by0, c - bx0, d - by0) for a, b, c, d in blurs or []])
    x, y = x - bx0, y - by0
    im = im.crop((x, y, x + cw, y + ch)).resize((int(W * 1.15), int(H * 1.15)), Image.LANCZOS)
    base = np.asarray(im)
    out = []
    for i in range(n):  # the still always moves: push in, pull out, or tilt
        p = i / max(1, n - 1)
        s, ay = 1.0 + 0.13 * p, 0.5
        if kb == "out":
            s = 1.13 - 0.11 * p
        elif kb == "up":
            s, ay = 1.13, 1.0 - p
        elif kb == "down":
            s, ay = 1.13, p
        out.append(zoom(base, s / 1.15, 0.5, ay, src_scale=1.15))
    return np.stack(out)


def zoom(img, s, ax=0.5, ay=0.5, dx=0.0, src_scale=1.0):
    """Scale img about an anchor and return a WxH frame."""
    ih, iw = img.shape[:2]
    k = s * (W / iw) * src_scale
    m = np.float32([[k, 0, W * ax - iw * ax * k + dx], [0, k, H * ay - ih * ay * k]])
    return cv2.warpAffine(img, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def ease_out(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


WHIP_IN = [0.62, 0.30, 0.12, 0.03]
WHIP_OUT = [0.08, 0.26, 0.58]


ZOUT = [(1.06, 0.04), (1.20, 0.10), (1.45, 0.20), (1.90, 0.32)]  # scale, radial blur
ZIN = [(0.55, 0.32), (0.78, 0.16), (0.92, 0.07), (0.98, 0.02)]
PUSH_N = 6
LAST = {"frame": None}  # last frame of the previous shot, for push transitions


def rblur(img, strength, steps=7):
    """Radial zoom blur about the frame center."""
    acc = img.astype(np.float32)
    for j in range(1, steps):
        k = 1 + strength * j / steps
        m = np.float32([[k, 0, W / 2 * (1 - k)], [0, k, H / 2 * (1 - k)]])
        acc += cv2.warpAffine(img, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return (acc / steps).astype(np.uint8)


def push(prev, new, i, direction):
    """Previous shot slides out while the new one slides in, with motion blur."""
    p = ease_out((i + 1) / PUSH_N)
    out = np.empty_like(new)
    if direction == "up":
        o = int(p * H)
        if o < H:
            out[:H - o] = prev[o:]
        if o > 0:
            out[H - o:] = new[:o]
        k = int((1 - p) * 220) | 1
        return cv2.blur(out, (1, k)) if k > 1 else out
    o = int(p * W)
    if o < W:
        out[:, :W - o] = prev[:, o:]
    if o > 0:
        out[:, W - o:] = new[:, :o]
    k = int((1 - p) * 220) | 1
    return cv2.blur(out, (k, 1)) if k > 1 else out


def rgb_split(f, d):
    out = f.copy()
    out[..., 0] = np.roll(f[..., 0], d, axis=1)
    out[..., 2] = np.roll(f[..., 2], -d, axis=1)
    return out


RGB_D = [22, 12, 5]


def shot_frames(sh, cfg, nxt):
    next_whip = bool(nxt and nxt.get("whip"))
    next_zoom = bool(nxt and nxt.get("trans") == "zoom")
    trans = sh.get("trans", "")
    n = round(sh["d"] * 30)
    if "tri" in sh:
        bh = H // 3
        bands = []
        for b in sh["tri"]:
            fr = video_frames(media(b["file"]), b["in"], n)
            y0 = int(np.clip(b["cy"] * H - bh / 2, 0, H - bh))
            bands.append(fr[:, y0:y0 + bh])
        out = np.zeros((n, H, W, 3), np.uint8)
        for i in range(n):
            for j, band in enumerate(bands):
                p = ease_out((i + 1 - j * 2) / 6)
                if p <= 0:
                    continue
                off = int((1 - p) * W) * (1 if j % 2 else -1)
                s = 1.10 - 0.06 * (i / n)
                fr = cv2.resize(band[i], None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
                yy = (fr.shape[0] - bh) // 2
                xx = (fr.shape[1] - W) // 2
                fr = fr[yy:yy + bh - 8, xx:xx + W]
                dst = out[i, j * bh + 4:j * bh + 4 + bh - 8]
                if off >= 0:
                    dst[:, off:] = fr[:, :W - off]
                else:
                    dst[:, :W + off] = fr[:, -off:]
        if next_zoom:
            for j in range(4):
                sc, rb = ZOUT[3 - j]
                out[n - 1 - j] = rblur(zoom(out[n - 1 - j], sc), rb)
        LAST["frame"] = out[-1].copy()
        return out
    if sh.get("photo"):
        fr = photo_frames(media(sh["file"], photo=True), n, sh["crop"], sh.get("blur"), sh.get("kb", "in"))
    else:
        fr = video_frames(media(sh["file"]), sh["in"], n, sh.get("speed", 1.0))
    out = np.empty_like(fr)
    z0, ax, ay = sh.get("zoom", 1.0), sh.get("ax", 0.5), sh.get("ay", 0.5)
    for i in range(n):
        s = z0 * (1.0 + sh.get("punch", 0.09) * math.exp(-i / 2.5) + 0.035 * i / n)  # punch in, then drift
        dx, k = 0.0, 0
        if sh.get("whip") and i < len(WHIP_IN):
            dx, k = WHIP_IN[i] * W, int(WHIP_IN[i] * 260) | 1
        j = n - 1 - i
        if next_whip and j < len(WHIP_OUT):
            v = WHIP_OUT[len(WHIP_OUT) - 1 - j]
            dx, k = -v * W, int(v * 260) | 1
        rb = 0.0
        if trans == "zoom" and i < 4:
            s, rb = s * ZIN[i][0], ZIN[i][1]
        if next_zoom and j < 4:
            s, rb = s * ZOUT[3 - j][0], ZOUT[3 - j][1]
        f = zoom(fr[i], s, ax, ay, dx)
        if k > 1:
            f = cv2.blur(f, (k, 1))
        if rb:
            f = rblur(f, rb)
        if trans.startswith("push_") and i < PUSH_N and LAST["frame"] is not None:
            f = push(LAST["frame"], f, i, trans[5:])
        if sh.get("rgb") and i < len(RGB_D):
            f = rgb_split(f, RGB_D[i])
        out[i] = f
    LAST["frame"] = out[-1].copy()
    return out


# ---------- titles ----------
def fit_font(text, size, maxw):
    while size > 40:
        f = ImageFont.truetype(FONT, size)
        if f.getlength(text) <= maxw:
            return f
        size -= 4
    return f


def line_sprite(text, size, color=(255, 255, 255), tracking=0):
    maxw = SAFE[2] - SAFE[0]
    f = fit_font(text, size, maxw - tracking * len(text))
    tw = int(f.getlength(text) + tracking * len(text))
    asc, desc = f.getmetrics()
    pad = 40
    im = Image.new("RGBA", (tw + pad * 2, asc + desc + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))

    def draw(d, fill, stroke, ox=0, oy=0):
        x = pad + ox
        if tracking:
            for ch in text:
                d.text((x, pad + oy), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=fill)
                x += f.getlength(ch) + tracking
        else:
            d.text((x, pad + oy), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=fill)

    draw(ImageDraw.Draw(sh), (0, 0, 0, 215), 5, 0, 6)
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    out = Image.alpha_composite(sh, sh)
    d = ImageDraw.Draw(out)
    draw(d, (0, 0, 0, 255), 4)
    draw(d, color + (255,), 0)
    return np.asarray(out).astype(np.float32), asc + desc


def build_text(tx):
    size = tx.get("size", 118)
    items, y = [], 0
    if tx.get("kicker"):
        sp, h = line_sprite(tx["kicker"], tx.get("ksize", 46), ACCENT, tracking=7)
        items.append([sp, y]); y += h + 6
    for ln in tx["lines"]:
        sp, h = line_sprite(ln, size)
        items.append([sp, y]); y += int(h * 0.86)
    cy = tx.get("cy", 1085)
    top = min(cy - y // 2, SAFE[3] - y - 6)
    for it in items:
        it[1] += top
    return items


def blit(frame, sprite, cx, y, alpha):
    sh, sw = sprite.shape[:2]
    x0, y0 = int(cx - sw / 2), int(y - 40)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + sw), min(H, y0 + sh)
    if xb <= xa or yb <= ya:
        return
    sp = sprite[ya - y0:yb - y0, xa - x0:xb - x0]
    a = sp[..., 3:4] / 255.0 * alpha
    reg = frame[ya:yb, xa:xb]
    reg[:] = reg * (1 - a) + sp[..., :3] * a


def draw_texts(frame, t, texts):
    cx = (SAFE[0] + SAFE[2]) / 2
    for tx in texts:
        lt = t - tx["t"]
        if lt < -1e-6 or lt >= tx["d"] - 1e-6:
            continue
        fi, fo = lt * 30, (tx["d"] - lt) * 30
        n_in = 4 if tx.get("fast") else 7
        if tx.get("pill"):  # dark plate behind a small tag, so it reads on top of any ad
            q = 1.0 if tx.get("hold_end") else min(1.0, fo / 5)
            hw = max(sp.shape[1] for sp, _ in tx["items"]) // 2 - 16
            y0 = int(tx["items"][0][1] - 12)
            y1 = int(tx["items"][-1][1] + tx["items"][-1][0].shape[0] - 80 + 12)
            frame[y0:y1, int(cx - hw):int(cx + hw)] *= 1 - 0.75 * q
        for k, (sp, y) in enumerate(tx["items"]):
            p = ease_out((fi - k * (1 if tx.get("fast") else 3) + 1) / n_in)
            if tx.get("fast") and fi < 1:
                p = max(p, 0.85)  # hook is readable on the very first frame
            q = 1.0 if tx.get("hold_end") else min(1.0, fo / 5)
            if tx.get("slam"):  # full opacity on frame 1, slams down from oversize
                p = 1.0
                sc = 1 + (float(tx["slam"]) - 1) * (1 - ease_out((fi + 1 - k) / 6))
                if sc > 1.004:
                    big = cv2.resize(sp, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
                    blit(frame, big, cx, y - (big.shape[0] - sp.shape[0]) / 2, q)
                    continue
            if p <= 0:
                continue
            blit(frame, sp, cx, y + (1 - p) * 70 - (1 - q) * 30, min(1.0, p * 1.4) * q)
        # accent bar wipes in under the block
        sp, y = tx["items"][-1]
        bw = int(150 * ease_out(fi / 9))
        by = int(y + sp.shape[0] - 80 + 34)
        q = 1.0 if tx.get("hold_end") else min(1.0, fo / 5)
        if bw > 2 and by + 8 < SAFE[3] and not tx.get("nobar"):
            x0 = int(cx - bw / 2)
            frame[by:by + 8, x0:x0 + bw] = frame[by:by + 8, x0:x0 + bw] * (1 - q) + np.float32(ACCENT) * q


def main():
    global ACCENT
    args = [a for a in sys.argv[1:] if a != "--allow-absolute"]
    if len(args) != 2:
        sys.exit(__doc__)
    cfg, dirs = common.open_cut(args[0], allow_absolute=len(args) < len(sys.argv) - 1)
    DIRS.update(dirs)
    out = args[1]
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    ACCENT = tuple(cfg.get("accent", ACCENT))
    total = round(cfg["duration"] * 30)
    for tx in cfg["texts"]:
        tx["items"] = build_text(tx)
    leaks = {}
    for lk in cfg["leaks"]:
        fr = video_frames(str(common.resolve_file(DIRS["overlay"], lk["file"], common.VIDEO_EXT, "leak")), 0, 18)
        for i, f in enumerate(fr):
            leaks[round(lk["t"] * 30) + i] = f
    flashes = {}
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.30 * (((xx - W / 2) / (W * 0.80)) ** 2 + ((yy - H / 2) / (H * 0.80)) ** 2)
    vig = np.clip(vig, 0, 1)[..., None]
    lut = np.arange(256, dtype=np.float32) / 255
    lut = np.clip((lut - 0.5) * 1.10 + 0.5 + 0.06 * np.sin(2 * np.pi * (lut - 0.5)) * -0.5, 0, 1) * 255

    enc = subprocess.Popen(
        [FFMPEG, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30",
         *common.FFMPEG_PIPE_IN, "-i", "-",
         "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
         "-c:v", "libx264", "-profile:v", "high", "-crf", "18", "-preset", "medium", "-threads", "4",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-n", out],
        stdin=subprocess.PIPE)
    shots = cfg["shots"]
    fno = 0
    for si, sh in enumerate(shots):
        nxt = shots[si + 1] if si + 1 < len(shots) else None
        frames = shot_frames(sh, cfg, nxt)
        if sh.get("flash"):
            for i in range(5):
                flashes[fno + i] = sh["flash"] * (1 - i / 5) ** 2
        for f in frames:
            f = lut[f]
            gray = f.mean(axis=2, keepdims=True)
            f = gray + (f - gray) * 1.10
            f *= vig
            if fno in leaks:
                lk = leaks[fno].astype(np.float32) * 0.85
                f = 255 - (255 - f) * (255 - lk) / 255
            if fno in flashes:
                f = f + (255 - f) * flashes[fno]
            draw_texts(f, fno / 30, cfg["texts"])
            enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
            fno += 1
        print(f"shot {si + 1}/{len(shots)} done, frame {fno}/{total}", flush=True)
    enc.stdin.close()
    enc.wait()
    print("wrote", out, "frames", fno)


if __name__ == "__main__":
    main()
