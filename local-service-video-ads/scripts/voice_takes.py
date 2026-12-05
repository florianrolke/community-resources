"""Voice every line of the script several times (takes) with Fish Audio. Pick the liveliest later.

  python -X utf8 scripts/voice_takes.py <project> --dry-run           show every request, send nothing
  python -X utf8 scripts/voice_takes.py <project>                     takes a, b, c of every line
  python -X utf8 scripts/voice_takes.py <project> --takes d e --lines 3,4

Reads ad.json: "voices" {"narrator": {"reference_id": "<Fish voice id>", "speed": 1.1}, ...} and "lines"
[{"n": 1, "text": "...", "voice": "narrator"}, ...] (a line may set its own "speed").
Writes <project>/takes/<take>/NN.wav with a receipt NN.json next to it. One request at a time with a short pause,
a line whose receipt says complete is never voiced again, and the run stops after 3 failures (be gentle with the API).

Key: FISH_AUDIO_API_KEY (environment or .env). Model: --model (default s2.1-pro-free, the model the reference ads were
voiced with; check the models and prices on your own Fish Audio account).
"""
import argparse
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
import common as C  # noqa: E402

URL = "https://api.fish.audio/v1/tts"


def fix_header(raw):
    """Fish streams WAV with placeholder sizes; write the real ones so every reader opens the file."""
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--takes", nargs="+", default=["a", "b", "c"])
    ap.add_argument("--lines", help="comma list of line numbers (default: all)")
    ap.add_argument("--model", default="s2.1-pro-free")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--top-p", type=float, default=0.7)
    ap.add_argument("--pause", type=float, default=2.5, help="seconds between requests")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    P = C.Project(a.project)
    ad = P.ad()
    voices = ad["voices"]
    only = {int(x) for x in a.lines.split(",")} if a.lines else None
    key = None if a.dry_run else C.get_key("FISH_AUDIO_API_KEY", extra_dirs=[P.root])
    fails = 0
    for take in a.takes:
        d = P.takes / take
        for line in ad["lines"]:
            n = int(line["n"])
            if only and n not in only:
                continue
            v = voices[line["voice"]]
            speed = float(line.get("speed", v.get("speed", 1.0)))
            rec_p, wav_p = d / f"{n:02d}.json", d / f"{n:02d}.wav"
            if rec_p.exists() and json.loads(rec_p.read_text(encoding="utf-8")).get("status") == "complete":
                continue
            body = {"text": line["text"], "reference_id": v["reference_id"], "format": "wav", "sample_rate": 44100,
                    "normalize": True, "latency": "normal", "prosody": {"speed": speed, "volume": 0},
                    "temperature": float(v.get("temperature", a.temperature)), "top_p": float(v.get("top_p", a.top_p))}
            if a.dry_run:
                print(json.dumps({"take": take, "line": n, "model": a.model, "body": body}))
                continue
            assert not wav_p.exists(), f"{wav_p} exists without a complete receipt"
            d.mkdir(parents=True, exist_ok=True)
            rec = {"status": "submitting", "provider": "Fish Audio", "model": a.model, "voice": line["voice"],
                   "reference_id": v["reference_id"], "text": line["text"], "speed": speed}
            req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST", headers={
                "Authorization": "Bearer " + key, "Content-Type": "application/json", "model": a.model})
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    raw = fix_header(r.read())
            except urllib.error.HTTPError as e:
                rec.update(status="failed", http_status=e.code, body=e.read()[:200].decode("utf-8", "replace"))
                rec_p.write_text(json.dumps(rec, indent=1), encoding="utf-8")
                print(take, n, "FAILED", e.code, rec["body"][:160], flush=True)
                fails += 1
                if fails >= 3:
                    raise SystemExit("3 failures: stopping")
                time.sleep(6)
                continue
            wav_p.write_bytes(raw)
            with wave.open(io.BytesIO(raw)) as w:
                dur = w.getnframes() / w.getframerate()
            rec.update(status="complete", duration_seconds=round(dur, 3))
            rec_p.write_text(json.dumps(rec, indent=1), encoding="utf-8")
            print(f"{take} {n:02d} {dur:5.2f} s  {line['voice']}  {line['text']}", flush=True)
            time.sleep(a.pause)


if __name__ == "__main__":
    main()
