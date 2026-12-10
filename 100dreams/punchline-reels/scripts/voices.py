"""Find voices for the roles of a reel and audition them (Fish Audio, your own key).

  python -X utf8 scripts/voices.py search "calm narrator" [--tag male] [--language en] [--n 15]
  python -X utf8 scripts/voices.py audition <reel> <voice id> [<voice id> ...] --text "And the rent?" [--speed 1.0] [--dry-run]
  python -X utf8 scripts/voices.py measure <reel>

search    lists library voices whose title matches your words (free, nothing is generated): id, title, tags, how often
          it was used, the start of its description. Open https://fish.audio and search the same words to hear the
          library's own samples.
audition  records one test sentence per candidate (same request as voice_takes.py) into <reel>/auditions/, never
          overwriting an earlier audition, then measures every audition like `measure`.
measure   prints length, median pitch, pitch range and whether Whisper reads the sentence back word for word, for
          every file in <reel>/auditions/.

How to choose: audition three to five candidates per role on the role's hardest line. Listen to every one yourself;
a script cannot hear an accent. Pick voices that sound clearly different from each other (in "And the Rent?" the son
measured 117 to 155 Hz, the dad 77 to 86 Hz). Do not use a voice that clones a real person, a celebrity or a named
character. Then put the ids into reel.json "voices".

Needs FISH_AUDIO_API_KEY (in .env or your environment). FISH_API_BASE and FISH_MODEL as in voice_takes.py.
"""
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OPENER, Reel, check_base, cli, env, next_free, norm, safe_id  # noqa: E402


def search(words, tag=None, language="en", n=15):
    q = {"page_size": n, "page_number": 1, "sort_by": "score", "language": language}
    if words:
        q["title"] = words
    if tag:
        q["tag"] = tag
    base = check_base(env("FISH_API_BASE", "https://api.fish.audio"), "FISH_API_BASE").rstrip("/")
    key = env("FISH_AUDIO_API_KEY", required=True)
    req = urllib.request.Request(base + "/model?" + urllib.parse.urlencode(q),
                                 headers={"Authorization": "bearer".capitalize() + " " + key})
    with OPENER.open(req, timeout=60) as r:          # no redirects: the key goes to this address only
        data = json.loads(r.read())
    for it in data.get("items", []):
        desc = re.sub(r"\s+", " ", str(it.get("description", "")))[:80]
        print(f"{it.get('_id')}  {str(it.get('title', ''))[:34]:34s}  used {it.get('task_count', 0):>8}  "
              f"tags {','.join(it.get('tags', [])[:6])}  | {desc}")
    print(f"{len(data.get('items', []))} shown of {data.get('total', '?')}")


def median_pitch(x, sr=16000, fmin=65, fmax=400):
    n, h = int(0.04 * sr), int(0.01 * sr)
    tmin, tmax = int(sr / fmax), int(sr / fmin)
    f0 = []
    for i in range(0, len(x) - n - tmax, h):
        fr = x[i:i + n + tmax]
        if np.sqrt(np.mean(fr[:n] ** 2)) < 0.01 * np.max(np.abs(x)):
            continue
        d = np.array([np.sum((fr[:n] - fr[t:t + n]) ** 2) for t in range(tmax + 1)])
        cm = np.ones_like(d); cs = np.cumsum(d[1:]); cm[1:] = d[1:] * np.arange(1, tmax + 1) / np.maximum(cs, 1e-12)
        c = np.where(cm[tmin:] < 0.15)[0]
        if len(c):
            f0.append(sr / (c[0] + tmin))
    return float(np.median(f0)) if f0 else 0.0


def measure(R):
    from pick_takes import load16, pitch_range
    files = sorted((R.root / "auditions").glob("*.wav"))
    if not files:
        raise SystemExit(f"no auditions in {R.root / 'auditions'}")
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
    except ImportError:
        model = None
        print("(faster-whisper is not installed: no read-back)")
    print(f"{'file':34s} {'length':>7} {'median':>8} {'range':>7}  read-back")
    for p in files:
        meta = json.loads(p.with_suffix(".json").read_text(encoding="utf-8")) if p.with_suffix(".json").exists() else {}
        x = load16(p)
        heard = ""
        if model:
            segs, _ = model.transcribe(x.astype(np.float32), beam_size=5, language="en", vad_filter=False)
            heard = " ".join(s.text.strip() for s in segs)
        ok = "-" if not model else ("ok" if norm(heard) == norm(meta.get("text", heard)) else f"NO: {heard}")
        print(f"{p.name[:34]:34s} {len(x) / 16000:6.2f}s {median_pitch(x):6.0f}Hz {pitch_range(x):5.1f}st  {ok}")
    print("Now listen to each file yourself: the accent and the character are yours to judge.")


def audition(R, ids, text, speed, dry):
    out = R.root / "auditions"
    ids = [safe_id(v, "voice id") for v in ids]
    url = check_base(env("FISH_API_BASE", "https://api.fish.audio"), "FISH_API_BASE").rstrip("/") + "/v1/tts"
    if dry:
        for vid in ids:
            print(f"would record {vid[:8]}... at speed {speed}: {text}  -> auditions/{next_free(out / f'{vid[:8]}.wav').name}")
        print(f"{len(ids)} audition(s), one request each")
        return
    from voice_takes import tts
    import time
    out.mkdir(exist_ok=True)
    key = env("FISH_AUDIO_API_KEY", required=True)
    model = env("FISH_MODEL", "s2.1-pro-free")
    for vid in ids:
        dst = next_free(out / f"{vid[:8]}.wav")
        try:
            raw = tts(url, key, model, text, {"reference_id": vid, "speed": speed})
        except Exception as e:                       # a rejected key stops in tts(); anything else skips this voice
            print(f"{vid[:8]}: FAILED ({type(e).__name__}); skipped")
            continue
        dst.write_bytes(raw)
        dst.with_suffix(".json").write_text(json.dumps({"voice": vid, "text": text, "speed": speed, "model": model}, indent=1),
                                            encoding="utf-8")
        print(f"{vid[:8]}: auditions/{dst.name}")
        time.sleep(2.5)
    measure(R)


def main():
    pos, opt = cli(__doc__, valued=("--tag", "--language", "--n", "--text", "--speed"), flags=("--dry-run",), npos=(1, 99))
    cmd = pos[0]
    if cmd == "search" and len(pos) <= 2:
        search(pos[1] if len(pos) > 1 else "", opt.get("--tag"), opt.get("--language", "en"), int(opt.get("--n", 15)))
    elif cmd == "audition" and len(pos) >= 3 and opt.get("--text"):
        audition(Reel(pos[1]), pos[2:], opt["--text"], float(opt.get("--speed", 1.0)), bool(opt.get("--dry-run")))
    elif cmd == "measure" and len(pos) == 2:
        measure(Reel(pos[1]))
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
