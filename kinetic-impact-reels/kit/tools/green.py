"""green.py: makes green see-through, in a video of a person or on the display of a monitor in a picture.

  python tools/green.py cut guest.mp4 my-film/clips/guest             a person filmed in front of green: numbered frames without the green
  python tools/green.py cut guest.mp4 my-film/clips/guest 1.5 4       the same, only from second 1.5 to second 4
  python tools/green.py screen office.png my-film/pictures/office.png    a monitor with a green display: the display becomes a hole

"cut" needs a flat, evenly lit green background. It measures the green in your clip, so it does not have to be a pure #00FF00.
Green light on hair and hands is taken out as well. Clothes and things that are really green become see-through: avoid them.
"screen" prints the four corners of the hole. The story draws your own screen behind it with K.monitor(...), see README.
Only the display is changed. A plant in the picture stays green.

Nothing is overwritten: the folder or the picture you name must be new."""
import subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter


def greenness(rgb): return rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])      # how much stronger green is than red and blue


def key_color(rgb, least):
    """The green of the background, measured in the picture itself."""
    strong = greenness(rgb) > 70
    if strong.mean() < least: sys.exit("No strong green found in this picture. This tool needs a flat green area")
    return np.median(rgb[strong], axis=0)


def remove(rgb, key):
    """Gives the picture with a see-through background. Half covered pixels (hair, fast hands) become half see-through."""
    alpha = 1 - np.clip((greenness(rgb) / greenness(key) - .10) / .60, 0, 1)
    a = alpha[..., None]; clean = np.clip((rgb - (1 - a) * key) / np.maximum(a, .05), 0, 255)          # take the background color out of the edges
    clean[..., 1] = np.minimum(clean[..., 1], np.maximum(clean[..., 0], clean[..., 2]))                # and the green light on the person
    return clean, alpha


def save(rgb, alpha, path, **how): Image.fromarray(np.dstack([rgb, alpha * 255]).round().astype(np.uint8), "RGBA").save(path, **how)


def cut(source, folder, start="0", stop=""):
    if folder.exists() and any(folder.iterdir()): sys.exit(f"{folder} is not empty. Choose a new folder")
    size = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(source)], capture_output=True, text=True).stdout.strip().split(",")
    if len(size) < 2: sys.exit(f"ffmpeg cannot read {source}")
    w, h = int(size[0]), int(size[1]); folder.mkdir(parents=True, exist_ok=True); key, n = None, 0
    part = ["-ss", start] + (["-t", str(float(stop) - float(start))] if stop else [])
    pipe = subprocess.Popen(["ffmpeg", "-v", "error", "-noautorotate", *part, "-i", str(source), "-vf", "fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while len(raw := pipe.stdout.read(w * h * 3)) == w * h * 3:
        rgb = np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float32)
        if key is None: key = key_color(rgb, .05)
        save(*remove(rgb, key), folder / f"{n:04d}.png", compress_level=3); n += 1
        if n % 30 == 0: print(f"\r{n} frames", end="", flush=True)
    pipe.wait()
    if not n: sys.exit("There are no frames in this part of the video")
    print(f"\r{n} frames in {folder}\nThe green was {'#%02x%02x%02x' % tuple(int(c) for c in key)}. For your story:  clips: {{ {folder.name}: {{ path: 'clips/{folder.name}/####.png', count: {n}, from: 0 }} }}")


def screen(source, target):
    if target.suffix.lower() not in (".png", ".webp"): sys.exit("The new picture has to end in .png or .webp. A .jpg cannot have a hole")
    if target.exists(): sys.exit(f"{target} already exists. Choose a new name")
    rgb = np.asarray(Image.open(source).convert("RGB")).astype(np.float32); key = key_color(rgb, .005)
    core = Image.fromarray(((greenness(rgb) > .6 * greenness(key)) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9))       # the inside of the display, without single green pixels elsewhere
    y, x = np.nonzero(np.asarray(core))
    if not len(x): sys.exit("The green area is too small")
    near = np.asarray(core.filter(ImageFilter.MaxFilter(25))) > 0                                      # only here the green is taken out
    clean, alpha = remove(rgb, key); target.parent.mkdir(parents=True, exist_ok=True)
    save(np.where(near[..., None], clean, rgb), np.where(near, alpha, 1), target)
    ends = [np.argmin(x + y), np.argmax(x - y), np.argmax(x + y), np.argmin(x - y)]; grow = [(-4, -4), (4, -4), (4, 4), (-4, 4)]
    print(f"Picture with a hole: {target}\nCorners, from the upper left clockwise:  {[[int(x[i]) + a, int(y[i]) + b] for i, (a, b) in zip(ends, grow)]}\nIf a hand or a head covers a corner, correct its numbers by hand.")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ("cut", "screen"): sys.exit(__doc__)
    if not Path(a[1]).exists(): sys.exit(f"{a[1]} was not found")
    if a[0] == "cut": cut(Path(a[1]), Path(a[2]), *a[3:5])
    else: screen(Path(a[1]), Path(a[2]))
