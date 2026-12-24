"""check.py: looks at a finished film and tells you what a viewer would trip over.

  python tools/check.py example              checks the newest film in example/out
  python tools/check.py example my-film.mp4  checks another file against the words of this story

It checks:  the format,  black and frozen pictures,  strong green left over from a green screen,  the loudness,
            and the one that matters most: does something land in the picture on every stressed word?
A stressed word is a word with "stress": 2 or 3 in words.json.

How it finds a landing: it draws the frames around the word once more with the camera shake and the captions switched
off, and looks for something that moves and then comes to rest. So a shake alone does not count.
A film made with another program cannot be drawn without its shake. There the script only sees that the picture moves.

It only reads. OK = fine, LOOK = go there and look yourself. It measures change, it cannot tell whether a picture is good."""
import asyncio, base64, json, re, shutil, subprocess, sys
from pathlib import Path
import numpy as np

W, H = 108, 192                                                      # the film is measured in small: 10 times smaller
GRAY = np.array([.299, .587, .114], np.float32)
SMALL = """async n => { await render(n); const c = document.createElement('canvas'); c.width = 270; c.height = 480;
  const p = c.getContext('2d'); p.imageSmoothingQuality = 'high'; p.drawImage(canvas, 0, 0, 270, 480);
  const d = p.getImageData(0, 0, 270, 480).data; let s = ''; for (let i = 0; i < d.length; i += 8192) s += String.fromCharCode(...d.subarray(i, i + 8192)); return btoa(s); }"""


def run(*a): return subprocess.run(a, capture_output=True)


def spans(numbers, gap=2):
    """[4, 5, 6, 20] becomes '4 to 6, 20'"""
    out = []
    for n in numbers:
        if out and n - out[-1][1] <= gap: out[-1][1] = n
        else: out.append([n, n])
    return ", ".join(f"{a}" if a == b else f"{a} to {b}" for a, b in out)


def green_frames(film):
    """Frames with strong, pure green, measured at half size. That finds edges of about 3 pixels and more."""
    w, h, out, n = 540, 960, [], 0
    pipe = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(film), "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while len(raw := pipe.stdout.read(w * h * 3)) == w * h * 3:
        r, g, b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int16).T
        if ((g > 130) & (g - np.maximum(r, b) > 90)).sum() > 40: out.append(n)
        n += 1
    pipe.wait(); return out


async def draw_calm(story, wanted):
    """Draws frames without shake and captions. Gives {frame: small gray picture}"""
    from playwright.async_api import async_playwright, Error
    import render
    async with async_playwright() as p:
        try: browser = await p.chromium.launch(channel="chrome", args=["--force-color-profile=srgb"])
        except Error: sys.exit("Google Chrome was not found. Install it from https://www.google.com/chrome and try again")
        page, total = await render.open_page(browser, render.serve(story), "&noshake"); out = {}
        for n in sorted(wanted):
            if 0 <= n < total: out[n] = np.frombuffer(base64.b64decode(await page.evaluate(SMALL, n)), np.uint8).reshape(480, 270, 4)[..., :3] @ GRAY
        await browser.close(); return out


def landing(pictures, f):
    """Looks from 2 frames before to 3 frames after frame f. Gives (how suddenly something comes to rest, how much moves)"""
    def moves(n):                                                    # movement from frame n-1 to n: whole picture, halves, quarters. In each, the 3 squares that change most
        if n not in pictures or n - 1 not in pictures: return None
        t = np.abs(pictures[n] - pictures[n - 1]).reshape(16, 30, 9, 30).mean((1, 3)); parts = [slice(None), slice(0, 8), slice(8, 16)], [slice(None), slice(0, 5), slice(5, 9)]
        return np.array([np.sort(t[a, b], axis=None)[-3:].mean() for a in parts[0] for b in parts[1]])
    m = {n: moves(n) for n in range(f - 2, f + 7)}; stop = most = 0.0
    for n in range(f - 2, f + 4):
        if m[n] is None: continue
        most = max(most, m[n][0]); after = [m[i] for i in range(n + 1, n + 4) if m[i] is not None]
        if len(after) == 3: stop = max(stop, float(np.where(m[n] >= 2, (m[n] + 1) / (np.mean(after, axis=0) + 1), 0).max()))
    return stop, most


def main(story, film, own):
    data = json.loads((story / "words.json").read_text(encoding="utf-8")); problems = 0

    def say(ok, text):
        nonlocal problems
        problems += not ok; print(("OK    " if ok else "LOOK  ") + text)

    print(f"Film: {film}")
    info = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(film)).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video"); sound = any(s["codec_type"] == "audio" for s in info["streams"]); length = float(info["format"]["duration"])
    say((v["width"], v["height"], v["r_frame_rate"], v["pix_fmt"]) == (1080, 1920, "30/1", "yuv420p"), f"format: {v['width']} x {v['height']}, {v['r_frame_rate'].split('/')[0]} frames a second, {length:.1f} seconds, {film.stat().st_size / 1e6:.1f} MB")
    if own:
        drawn = (film.parent / "silent.mp4") if (film.parent / "silent.mp4").exists() else film
        newer = [n for n in ("words.json", "story.js") if (story / n).stat().st_mtime > drawn.stat().st_mtime]
        if newer: say(False, f"{' and '.join(newer)} changed after this film was drawn: draw it again, or this check looks at two different things")

    raw = run("ffmpeg", "-v", "error", "-i", str(film), "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-").stdout
    gray = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32) @ GRAY; total = len(gray)

    dark = [i for i in range(total) if gray[i].mean() < 8]
    say(not dark, "no black pictures" if not dark else f"black pictures at frame {spans(dark)}")
    change = np.r_[0, np.abs(np.diff(gray, axis=0)).mean((1, 2))]; still, longest = 0, (0, 0)
    for i in range(1, total):
        still = still + 1 if change[i] < .02 else 0
        longest = max(longest, (still, i))
    say(longest[0] < 15, "the picture never stands still for half a second" if longest[0] < 15 else f"frozen for {longest[0] / 30:.1f} s before frame {longest[1]}: add a slow push of the camera")
    green = green_frames(film)
    say(not green, "no strong green found. Thinner or paler edges on hair and hands: look yourself, at full size" if not green else f"strong green at frame {spans(green)}: is it meant to be there, or left over from a green screen?")

    words = [w for w in data["words"] if w.get("stress", 0) >= 2 and round(w["start"] * 30) < total - 6]
    name = lambda w: f"{(w.get('word') or w.get('what', 'extra hit')).strip('.,!?')} (frame {round(w['start'] * 30)}{', the word of the sentence' if w.get('stress') == 3 else ''})"
    if own:
        others = [w for w in data["words"] + data.get("extra", []) if w.get("hit") and w not in words and round(w["start"] * 30) < total - 6]
        calm = asyncio.run(draw_calm(story, {n for w in words + others for n in range(round(w["start"] * 30) - 3, round(w["start"] * 30) + 7)}))
        empty, passing, bare = [], [], []
        for w in words + others:
            stop, most = landing(calm, round(w["start"] * 30))
            if most < 2: (bare if w.get("hit") else empty).append(name(w))
            elif stop < 1.7 and w in words: passing.append(name(w))
        missed = len(empty) + len(passing) + sum(w in words and name(w) in bare for w in words)
        say(not missed, f"something lands on {len(words) - missed} of {len(words)} stressed words (measured without the shake)")
        if bare: say(False, "only the camera shakes, nothing lands: " + ", ".join(bare))
        if empty: say(False, "nothing happens on: " + ", ".join(empty))
        if passing: say(False, "something moves, but it does not come to rest on: " + ", ".join(passing))
    else:                                                            # the captions change on their own, so their two usual places are left out: the middle line and the lower third
        rows = np.ones(H, bool); rows[90:103] = False; rows[152:166] = False
        move = np.r_[0, np.abs(np.diff(gray[:, rows], axis=0)).mean((1, 2))]; around = np.array([np.median(move[max(0, i - 20):i + 21]) for i in range(total)]); jump = (move + .15) / (around + .15)
        empty = [name(w) for w in words if jump[max(1, round(w["start"] * 30) - 3):round(w["start"] * 30) + 6].max() < 1.5]
        say(not empty, f"the picture moves on {len(words) - len(empty)} of {len(words)} stressed words. A shake counts here too, so look yourself whether something lands" + ("" if not empty else ". Nothing moves on: " + ", ".join(empty)))

    if sound:
        text = run("ffmpeg", "-hide_banner", "-i", str(film), "-map", "0:a", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-").stderr.decode(errors="ignore")
        loud, peak = float(re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", text)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", text)[-1])
        say(-14.5 <= loud <= -13.5, f"loudness {loud:.1f} LUFS (goal: -14, give or take 0.5)"); say(peak <= -1, f"highest peak {peak:.1f} dB (goal: -1 or lower)")
    else: say(False, "the film has no sound yet: run tools/sound.py")
    print("No faults measured. Now watch it yourself." if not problems else f"{problems} thing(s) to look at.")
    return problems


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"): sys.exit(__doc__)
    if not shutil.which("ffprobe"): sys.exit("ffmpeg was not found. Get it from https://ffmpeg.org/download.html")
    story = Path(sys.argv[1]).resolve()
    if len(sys.argv) > 2: film = Path(sys.argv[2]).resolve()
    else:
        films = sorted((story / "out").glob("v*/film*.mp4"), key=lambda p: p.stat().st_mtime)
        if not films: sys.exit("There is no finished film yet. Run render.py and sound.py first")
        film = films[-1]
    sys.exit(1 if main(story, film, film.is_relative_to(story / "out")) else 0)
