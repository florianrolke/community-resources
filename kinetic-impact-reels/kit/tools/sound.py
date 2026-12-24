"""sound.py: makes the sound of a film from words.json and puts picture and sound together.

  python tools/sound.py example                  newest version of the film in example/out
  python tools/sound.py example --voice my.wav   the same with your own voice
  python tools/sound.py example --music my.mp3   with a music track, 18 dB below the voice and 3 dB lower still while somebody speaks
  python tools/sound.py example --hits 0         silent hits: only the picture shakes, as in our three reels. A "swish" stays
  python tools/sound.py example --chord off      without the quiet chord underneath

Every sound is computed here, so nothing has to be bought and nothing can be claimed on YouTube or Instagram.
A music track is the one thing you bring yourself. Use one you have a license for.
A sound starts on the frame of its hit:  tap = tick,  hit = knock,  heavy = thud.  In words.json you can choose
another one with "sound": "tick", "knock", "thud", "click", "swish" or "none".

If there is a file called voice.wav (or .mp3, .m4a, .flac) in the story folder, it is used by itself.
Loudness: -14 LUFS. LUFS is the unit for how loud people hear a film; -14 is what YouTube plays at."""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path
import numpy as np

RATE = 48000
noise = np.random.default_rng(7)                                     # the same "random" noise every time


def seconds(length): return np.arange(int(length * RATE)) / RATE


def band(x, low, high):
    """Keeps only the tones between low and high (in Hz)."""
    f = np.fft.rfft(x); hz = np.fft.rfftfreq(len(x), 1 / RATE)
    return np.fft.irfft(f / (1 + (low / np.maximum(hz, 1)) ** 4) / (1 + (hz / high) ** 4), len(x))


def falling(t, start, end, speed):
    """A tone that drops from start to end Hz, like a drum skin."""
    return np.sin(2 * np.pi * np.cumsum(end + (start - end) * np.exp(-t * speed)) / RATE)


def thud():                                                          # something heavy lands
    t = seconds(.55)
    return falling(t, 150, 46, 30) * np.exp(-t * 9) + .5 * falling(t, 320, 120, 45) * np.exp(-t * 26) + .55 * band(noise.normal(size=len(t)), 200, 2600) * np.exp(-t * 60)


def knock():                                                         # a card, a fruit, a stressed word
    t = seconds(.28)
    return .8 * falling(t, 260, 96, 45) * np.exp(-t * 18) + .35 * np.sin(2 * np.pi * 540 * t) * np.exp(-t * 48) + .45 * band(noise.normal(size=len(t)), 500, 4200) * np.exp(-t * 95)


def tick():                                                          # small things
    t = seconds(.09)
    return .34 * np.sin(2 * np.pi * 1450 * t) * np.exp(-t * 95) + .30 * band(noise.normal(size=len(t)), 1800, 7000) * np.exp(-t * 170) + .22 * falling(t, 420, 210, 60) * np.exp(-t * 60)


def click():                                                         # a camera, a button: down and up again
    x = np.zeros(int(.24 * RATE)); a, b = tick() * 1.7, tick() * 1.2
    x[:len(a)] += a; x[int(.075 * RATE):int(.075 * RATE) + len(b)] += b
    k = knock() * .55; x[:min(len(k), len(x))] += k[:len(x)]
    return x


def swish():                                                         # soft air. One or two in a film, at the turning points
    t = seconds(.62); rise = np.clip(t / .27, 0, 1) ** 2 * np.clip((.62 - t) / .35, 0, 1) ** 1.6; raw = noise.normal(size=len(t))
    low, mid, high = band(raw, 180, 700), band(raw, 500, 1500), band(raw, 1200, 3000); m = np.exp(-((t - .27) / .12) ** 2)
    return .55 * rise * (low * (1 - m) + mid * .8 + high * .55 * m)


MAKE = {"thud": thud, "knock": knock, "tick": tick, "click": click, "swish": swish}
BY_HIT = {"tap": "tick", "hit": "knock", "heavy": "thud"}


def effects(data, length, hits):
    track = np.zeros(int(length * RATE) + RATE); count = {}
    for w in data["words"] + data.get("extra", []):
        name = w.get("sound") or BY_HIT.get(w.get("hit"))
        if not name or name == "none": continue
        if name not in MAKE: sys.exit(f'"{w.get("word") or w.get("what")}" asks for the sound "{name}". There are: {", ".join(MAKE)}, none')
        x, at = MAKE[name](), int(round(w["start"] * 30) / 30 * RATE)
        track[at:at + len(x)] += x[:len(track) - at] * (1 if name == "swish" else hits); count[name] = count.get(name, 0) + 1
    if not hits: count = {name: n for name, n in count.items() if name == "swish"}
    print("Sounds:", ", ".join(f"{n} {name}" for name, n in count.items()) or "none, the hits are silent")
    return track[:int(length * RATE)]


def chord(length):
    """A quiet warm chord that changes about every 3.4 seconds. It keeps a film without a voice from sounding empty."""
    out = np.zeros(int(length * RATE) + RATE * 3); notes = [[130.8, 196.0, 329.6, 493.9], [110.0, 164.8, 261.6, 392.0], [87.3, 174.6, 261.6, 329.6], [98.0, 196.0, 293.7, 440.0]]; step = length / 4
    for i, tones in enumerate(notes):
        t = seconds(step + 1.6); shape = np.sin(np.pi / 2 * np.clip(t / 1.6, 0, 1)) * np.sin(np.pi / 2 * np.clip((step + 1.6 - t) / 1.6, 0, 1)); x = np.zeros(len(t))
        for n, hz in enumerate(tones):                               # three voices per tone, each a little out of tune: warm, without pulsing
            for v in range(3): turn, phase = (v - 1) * (.13 + .05 * n), 2.4 * v + 1.7 * n; x += (np.sin(2 * np.pi * (hz + turn) * t + phase) + .18 * np.sin(4 * np.pi * (hz + turn) * t + 2 * phase)) * (.9 - .16 * n)
        at = int(i * step * RATE); out[at:at + len(t)] += x * shape
    out = out[:int(length * RATE)]; fade = int(.9 * RATE); out[-fade:] *= np.linspace(1, 0, fade); return out / np.abs(out).max()


def read_sound(path, *before):
    raw = subprocess.run(["ffmpeg", "-v", "error", *before, "-i", str(path), "-af", "highpass=f=70", "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True)
    if raw.returncode: sys.exit(f"ffmpeg cannot read {path}")
    return np.frombuffer(raw.stdout, "<f4").astype(float)


def both_ears(x): return np.repeat(x.astype("<f4"), 2).tobytes()      # the same sound left and right


def loudness(x):
    text = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "-", "-af", "ebur128=framelog=quiet", "-f", "null", "-"], input=both_ears(x), capture_output=True).stderr.decode(errors="ignore")
    return float(re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", text)[-1])


def level(x, lufs, name):
    now = loudness(x)
    if not np.isfinite(now) or now < -65: sys.exit(f"{name} is silent")
    return x * 10 ** ((lufs - now) / 20)


def speaking(voice):
    """1 while somebody speaks, 0 in the pauses, with soft steps of about a quarter of a second."""
    w = int(.02 * RATE); x = np.sqrt(np.convolve(voice ** 2, np.ones(w) / w, mode="same")); on = (x > np.percentile(x, 95) * .06).astype(float); s = int(.25 * RATE)
    return np.clip(np.convolve(on, np.ones(s) / s, mode="same"), 0, 1)


def soft_limit(x, top):
    """Turns down only the short peaks above "top": looks 3 ms ahead and lets go slowly."""
    want = np.minimum(1, top / np.maximum(np.abs(x), 1e-9)); w = int(.003 * RATE)
    held = np.min(np.lib.stride_tricks.sliding_window_view(np.pad(want, w, mode="edge"), 2 * w + 1), axis=1)
    gain, g, back = np.empty(len(x)), 1.0, np.exp(-1 / (.08 * RATE))
    for i, h in enumerate(held): g = h if h < g else 1 - (1 - g) * back if 1 - (1 - g) * back < h else h; gain[i] = g
    smooth = np.convolve(np.pad(gain, w // 2, mode="edge"), np.ones(2 * (w // 2) + 1) / (2 * (w // 2) + 1), mode="valid")
    return x * np.minimum(smooth[:len(x)], 1)


def main(a):
    story = Path(a.story).resolve(); data = json.loads((story / "words.json").read_text(encoding="utf-8")); length = data["seconds"]
    if a.out: folder = story / "out" / a.out
    else:
        films = sorted((story / "out").glob("v*/silent.mp4"), key=lambda p: int(re.sub(r"\D", "", p.parent.name) or 0))
        if not films: sys.exit("There is no film yet. First run:  python tools/render.py " + a.story + " film")
        folder = films[-1].parent
    target = folder / "film.mp4"; n = 2
    while target.exists(): target = folder / f"film-{n}.mp4"; n += 1
    fx = effects(data, length, a.hits)
    voice_file = Path(a.voice) if a.voice else next((story / f"voice{e}" for e in (".wav", ".mp3", ".m4a", ".flac") if (story / f"voice{e}").exists()), None)
    if voice_file:                                                   # the voice leads: the hits sit well below it
        voice = read_sound(voice_file)
        if len(voice) > len(fx) + RATE // 10: print(f"Careful: the voice is {len(voice) / RATE:.1f} seconds long, the film only {length:.1f}. The end is cut off. Change \"seconds\" in words.json")
        voice = voice[:len(fx)]; voice = level(np.pad(voice, (0, len(fx) - len(voice))), -16, voice_file.name)
        mix = voice + fx * .16 + (chord(length) * .02 if a.chord == "on" else 0); print(f"Voice: {voice_file.name}")
    else:
        quiet = a.chord == "on" or a.chord == "auto" and not a.music
        mix = fx * .5 + (chord(length) * .10 if quiet else 0); print("No voice file in the story folder" + (": a quiet chord fills the space" if quiet else ""))
    if a.music:                                                      # a track that is too short starts again. The last second fades out
        music = read_sound(a.music, "-stream_loop", "-1", "-ss", str(a.music_from), "-t", str(length + 1))[:len(fx)]
        if len(music) < len(fx): sys.exit(f"{Path(a.music).name}: not enough music after second {a.music_from}")
        music = level(music, -34 if voice_file else -20, Path(a.music).name); music[-RATE:] *= np.linspace(1, 0, RATE)
        mix = mix + (music * 10 ** (-3 * speaking(voice) / 20) if voice_file else music); print(f"Music: {Path(a.music).name}" + (", 18 dB below the voice, 21 dB while somebody speaks" if voice_file else ""))
    if not np.abs(mix).max(): sys.exit("There is nothing to hear: no voice, no music, no hits")
    for _ in range(6):                                               # bring it to -14 LUFS, catch the peaks, measure again
        mix = soft_limit(mix * 10 ** (np.clip(-14 - loudness(mix), -30, 30) / 20), .80)
    print(f"Loudness: {loudness(mix):.1f} LUFS")
    done = subprocess.run(["ffmpeg", "-v", "error", "-n", "-i", str(folder / "silent.mp4"), "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "-", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(target)], input=both_ears(mix))
    if done.returncode: sys.exit("ffmpeg stopped with an error (see above)")
    print(f"Finished film: {target}")


if __name__ == "__main__":
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("story"); q.add_argument("--voice", default=""); q.add_argument("--music", default="", help="a music track you have a license for"); q.add_argument("--music-from", type=float, default=0, help="start the track at this second"); q.add_argument("--out", default="")
    q.add_argument("--hits", type=float, default=1, help="louder or softer hits: 1.5 or 0.6. 0 = silent hits"); q.add_argument("--chord", choices=["auto", "on", "off"], default="auto")
    if not shutil.which("ffmpeg"): sys.exit("ffmpeg was not found. Get it from https://ffmpeg.org/download.html")
    main(q.parse_args())
