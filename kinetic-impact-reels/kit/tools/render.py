"""render.py: turns a story folder into pictures or a film.

  python tools/render.py example preview            look at the story in your browser (play, pause, step)
  python tools/render.py example sheet              one overview picture: every 12th frame with its number
  python tools/render.py example sheet 30-60:2      the same for frames 30 to 60, every 2nd frame
  python tools/render.py example still 12,88,300    single frames in full size
  python tools/render.py example film               the whole film, still without sound

How it works: the page draws one frame, Chrome hands the picture to this script, the script hands it to ffmpeg.
Nothing is recorded from the screen, so a slow computer makes the same film as a fast one. It only takes longer.

Results go to <story>/out/v1. The next film goes to v2, then v3: an older film is never overwritten.
Options:  --pages 2   how many Chrome pages draw at the same time (1 needs the least memory)
          --out v3    choose the version folder yourself"""
import argparse, asyncio, base64, http.server, io, re, shutil, subprocess, sys, threading, time, urllib.parse
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FPS = 30
GRAB = """async n => { await render(n); const b = await new Promise(r => canvas.toBlob(r, 'image/jpeg', .95));
  return await new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result.split(',')[1]); f.readAsDataURL(b); }); }"""


def versions(story):
    """All version folders of a story, oldest first."""
    return sorted((p for p in (story / "out").glob("v*") if re.fullmatch(r"v\d+", p.name)), key=lambda p: int(p.name[1:]))


def serve(story):
    """A tiny web server on this computer only. /page is the stage, /story is your folder."""
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
        def translate_path(self, path):
            path = path.split("?")[0].split("#")[0]
            root, rest = (story, path[7:]) if path.startswith("/story/") else (KIT / "page", path[6:]) if path.startswith("/page/") else (KIT / "page", "none")
            target = (root / urllib.parse.unquote(rest)).resolve()
            return str(target if target.is_relative_to(root.resolve()) else root / "none")
        def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()
        def handle_one_request(self):
            try: super().handle_one_request()
            except (ConnectionError, TimeoutError): self.close_connection = True
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}/page/index.html"


def numbers(text, total):
    """'3,10-20:5' becomes [3, 10, 15, 20]"""
    out = []
    for part in text.split(","):
        span, _, step = part.partition(":")
        a, _, b = span.partition("-")
        out += range(int(a), int(b or a) + 1, int(step or 1))
    return [n for n in out if 0 <= n < total]


async def open_page(browser, url, extra=""):
    page = await browser.new_page(viewport={"width": 1100, "height": 1980})
    page.on("pageerror", lambda e: print("The page reports an error:", e, file=sys.stderr))
    await page.goto(url + "?film" + extra)
    return page, await page.evaluate("() => window.ready")


async def picture(page, n):
    return base64.b64decode(await page.evaluate(GRAB, n))


async def film(browser, url, out, count):
    page, total = await open_page(browser, url)
    pages = [page] + [(await open_page(browser, url))[0] for _ in range(count - 1)]
    target, start = out / "silent.mp4", time.time()
    ffmpeg = subprocess.Popen(["ffmpeg", "-v", "error", "-n", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-",
        "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(target)], stdin=subprocess.PIPE)
    done, following, written, news = {}, iter(range(total)), 0, asyncio.Condition()

    async def draw(page):                                            # every page takes the next free frame
        for n in following:
            async with news: await news.wait_for(lambda: n - written < 40)
            data = await picture(page, n)
            async with news: done[n] = data; news.notify_all()

    async def write():                                               # ffmpeg gets the frames in the right order
        nonlocal written
        while written < total:
            async with news: await news.wait_for(lambda: written in done); data = done.pop(written)
            await asyncio.to_thread(ffmpeg.stdin.write, data)
            async with news: written += 1; news.notify_all()
            if written % 30 == 0 or written == total: print(f"\r{written} of {total} frames, {time.time() - start:.0f} s", end="", flush=True)

    await asyncio.gather(write(), *[draw(p) for p in pages])
    ffmpeg.stdin.close()
    if ffmpeg.wait(): sys.exit("\nffmpeg stopped with an error (see above)")
    print(f"\nFilm without sound: {target}")


def sheet(pictures, labels, target, width=216, columns=10):
    from PIL import Image, ImageDraw, ImageFont
    height, bar = width * 16 // 9, 26
    rows = (len(pictures) + columns - 1) // columns
    board = Image.new("RGB", (min(columns, len(pictures)) * (width + 4), rows * (height + bar + 4)), "#1d1a16")
    pen, font = ImageDraw.Draw(board), ImageFont.load_default(16)
    for i, (data, label) in enumerate(zip(pictures, labels)):
        x, y = i % columns * (width + 4), i // columns * (height + bar + 4)
        pen.text((x + 4, y + 4), label, font=font, fill="#ffd84d")
        board.paste(Image.open(io.BytesIO(data)).convert("RGB").resize((width, height), Image.LANCZOS), (x, y + bar))
    board.save(target, quality=86)
    print(f"Overview: {target}")


async def main(a):
    from playwright.async_api import async_playwright, Error
    story = Path(a.story).resolve()
    if not (story / "story.js").exists(): sys.exit(f"There is no story.js in {story}")
    url = serve(story)
    if a.what == "preview":
        print(f"Open this address in your browser:  {url}\nSpace = play and pause, arrow keys = one frame. Press Ctrl+C here to stop.")
        while True: await asyncio.sleep(1)
    old = versions(story)
    newest = old[-1] if old else story / "out" / "v1"
    out = story / "out" / a.out if a.out else newest
    if a.what == "film" and (out / "silent.mp4").exists():           # this version has its film: start the next one
        if a.out: sys.exit(f"{out} already holds a film. Leave out --out, or choose a new name")
        out = story / "out" / f"v{int(newest.name[1:]) + 1}"
    out.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        try: browser = await p.chromium.launch(channel="chrome", args=["--force-color-profile=srgb"])
        except Error: sys.exit("Google Chrome was not found. Install it from https://www.google.com/chrome and try again")
        if a.what == "film": await film(browser, url, out, max(1, a.pages))
        else:
            page, total = await open_page(browser, url)
            wanted = numbers(a.frames, total) if a.frames else list(range(0, total, 12))
            shots = [await picture(page, n) for n in wanted]
            if a.what == "still":
                for n, data in zip(wanted, shots): (out / f"frame-{n:04d}.jpg").write_bytes(data); print(out / f"frame-{n:04d}.jpg")
            else:
                name = "sheet.jpg" if not a.frames else f"sheet-{re.sub(r'[^0-9]+', '-', a.frames)}.jpg"
                sheet(shots, [f"{n}   {n / FPS:.2f} s" for n in wanted], out / name)
        await browser.close()


if __name__ == "__main__":
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("story"); q.add_argument("what", choices=["preview", "sheet", "still", "film"]); q.add_argument("frames", nargs="?", default="")
    q.add_argument("--pages", type=int, default=2); q.add_argument("--out", default="")
    args = q.parse_args()
    if args.what == "film" and not shutil.which("ffmpeg"): sys.exit("ffmpeg was not found. Get it from https://ffmpeg.org/download.html")
    if args.what == "still" and not args.frames: sys.exit("Which frames? For example: still 12,88,300")
    try: asyncio.run(main(args))
    except KeyboardInterrupt: pass
