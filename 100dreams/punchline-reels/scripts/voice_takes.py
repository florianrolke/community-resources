"""Record three takes of every line with Fish Audio (your own key), into <reel>/takes/a, b, c.

  python -X utf8 scripts/voice_takes.py <reel> [--takes a,b,c] [--lines 1,2,5] [--dry-run]
  (--takes=a,b,c and --lines=1,2,5 work too)

Needs FISH_AUDIO_API_KEY (in .env or your environment). Uses each voice's reference_id and speed from reel.json
"voices", and each line's "say" text when there is one (numbers spelled out so they are read right), else "text".
Model: FISH_MODEL (default s2.1-pro-free). FISH_API_BASE changes the service address (default https://api.fish.audio).

One request at a time. A take that fails (a dropped connection, a timeout, a busy server) is tried again up to 3 times
with a growing wait, then skipped; the run goes on with the next take. A rejected key or plan (401, 402, 403) stops the
run at once, and so do 5 skipped takes in a row (the service is down). At the end it prints how many takes it has and
lists every missing one; the exit code is 1 when any is missing. Run the same command again to fill the gaps: a take
that already has its receipt (<n>.json) is never requested again or overwritten.

No Fish Audio? Record or generate each line anywhere (any TTS tool, or your own voice) and save one WAV per line as
<reel>/voice/<n>.wav. Then skip this script and pick_takes.py and run assemble.py.
"""
import http.client
import io
import json
import struct
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OPENER, Reel, check_base, cli, env, safe_id  # noqa: E402

NET_ERRORS = (urllib.error.URLError, http.client.HTTPException, OSError)   # incl. timeouts, resets, IncompleteRead


def fix_wav(raw):
    """Fish streams WAV with placeholder sizes; write the real sizes into the header."""
    if raw[:4] != b"RIFF":
        return raw
    i = raw.find(b"data")
    if i < 0:
        return raw
    data = raw[i + 8:]
    hdr = bytearray(raw[:i + 8])
    struct.pack_into("<I", hdr, 4, len(hdr) - 8 + len(data))
    struct.pack_into("<I", hdr, i + 4, len(data))
    return bytes(hdr) + data


def tts(url, key, model, text, voice, tries=3):
    """One take; returns the WAV bytes. Raises SystemExit on a rejected key or plan, the last error after `tries`."""
    body = {"text": text, "reference_id": voice["reference_id"], "format": "wav", "sample_rate": 44100, "normalize": True,
            "latency": "normal", "prosody": {"speed": voice.get("speed", 1.0), "volume": 0}, "temperature": 0.7, "top_p": 0.7}
    auth = "bearer".capitalize() + " "          # the standard HTTP authorization scheme
    last = None
    for k in range(tries):
        req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                     headers={"Authorization": auth + key, "Content-Type": "application/json", "model": model})
        try:
            with OPENER.open(req, timeout=120) as r:          # no redirects: the key goes to this address only
                raw = fix_wav(r.read())
            with wave.open(io.BytesIO(raw)) as w:
                if w.getnframes() == 0:
                    raise http.client.HTTPException("empty audio")
            return raw
        except urllib.error.HTTPError as e:
            if 300 <= e.code < 400:
                raise SystemExit(f"Fish Audio answered with a redirect ({e.code}); refused, so the key is not sent anywhere else")
            if e.code in (401, 402, 403):
                raise SystemExit(f"Fish Audio refused the request ({e.code}): check FISH_AUDIO_API_KEY, the voice id and your plan")
            last = e
        except (NET_ERRORS + (wave.Error, EOFError)) as e:
            last = e
        if k + 1 < tries:
            wait = 5 * (k + 1)
            print(f"    attempt {k + 1} failed ({type(last).__name__}: {str(last)[:90]}); trying again in {wait} s", flush=True)
            time.sleep(wait)
        else:
            print(f"    attempt {k + 1} failed ({type(last).__name__}: {str(last)[:90]})", flush=True)
    raise last


def main():
    args, opt = cli(__doc__, valued=("--takes", "--lines"), flags=("--dry-run",))
    R = Reel(args[0])
    reel = R.data()
    takes = [safe_id(t, "take") for t in str(opt.get("--takes", "a,b,c")).split(",") if t]
    only = set(str(opt["--lines"]).split(",")) if "--lines" in opt else None
    dry = bool(opt.get("--dry-run"))
    model = env("FISH_MODEL", "s2.1-pro-free")
    url = check_base(env("FISH_API_BASE", "https://api.fish.audio"), "FISH_API_BASE").rstrip("/") + "/v1/tts"
    key = None if dry else env("FISH_AUDIO_API_KEY", required=True)
    lines = [l for l in reel["lines"] if not only or str(l["n"]) in only]
    if only and len(lines) != len(only):
        raise SystemExit(f"no such line in reel.json: {', '.join(sorted(only - {str(l['n']) for l in lines}))}")
    wanted, have, missing, in_a_row = 0, 0, [], 0
    for tk in takes:
        d = R.takes / tk
        if not dry:
            d.mkdir(parents=True, exist_ok=True)
        for l in lines:
            n = str(l["n"])
            v = reel["voices"][l["voice"]]
            text = l.get("say", l["text"])
            rec_p, wav_p = d / f"{n}.json", d / f"{n}.wav"
            wanted += 1
            if rec_p.exists():
                have += 1
                continue
            if dry:
                print(f"would record take {tk} line {n} ({l['voice']}, {v['reference_id'][:8]}..., speed {v.get('speed', 1.0)}): {text}")
                continue
            try:
                raw = tts(url, key, model, text, v)
            except Exception as e:                  # anything but a rejected key (that one stops the run)
                missing.append(f"{tk}/{n}")
                in_a_row += 1
                print(f"take {tk} line {n}: SKIPPED after 3 attempts ({type(e).__name__})", flush=True)
                if in_a_row >= 5:
                    print("5 takes in a row failed: stopping (is the service down?)")
                    break
                continue
            in_a_row = 0
            wav_p.write_bytes(raw)
            with wave.open(io.BytesIO(raw)) as w:
                dur = w.getnframes() / w.getframerate()
            rec_p.write_text(json.dumps({"status": "complete", "provider": "Fish Audio", "model": model, "voice": l["voice"],
                                         "reference_id": v["reference_id"], "speed": v.get("speed", 1.0), "text": text,
                                         "duration_seconds": round(dur, 3)}, indent=1), encoding="utf-8")
            have += 1
            print(f"take {tk} line {n}: {dur:5.2f} s  {text}", flush=True)
            time.sleep(2.5)
        else:
            continue
        break
    if dry:
        print(f"{wanted - have} take(s) to record, {have} already there")
        return
    gaps = [f"{tk}/{l['n']}" for tk in takes for l in lines if not (R.takes / tk / f"{l['n']}.json").exists()]
    print(f"{have} of {wanted} takes recorded" + (f"; missing: {', '.join(gaps)} (run the same command again)" if gaps else ""))
    sys.exit(1 if gaps else 0)


if __name__ == "__main__":
    main()
