"""Transcribe a talk (or a finished short) locally with faster-whisper and keep the time of every word. $0.

Usage (from the kit folder):
  python -X utf8 scripts/transcribe_words.py <out_dir> [--model small.en] [--language en] [--device cpu]
         [--ss S --to E] [--tag NAME] <video or audio> [...]

Writes <name>[.tag].words.json ({"segments": [{"start", "end", "text", "words": [{"w", "s", "e"}]}]}) and a
<name>[.tag].txt with one line per sentence and its [mm:ss.s] time, for reading. Times are times in the source file
(the --ss offset is added back). Never overwrites an existing transcript.

Models: small.en (about 0.5 GB, fast, English only) to find moments in a whole talk; large-v3 (about 3 GB, slower,
every language) for the exact word times of the window you cut. A model is downloaded from Hugging Face the first time
you use it; after that everything runs offline. --device cuda needs an NVIDIA graphics card with CUDA 12 libraries;
the default, cpu, works everywhere.
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

import common as C

AUDIO_EXT = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"}


def load_audio(path, ss, to):
    cmd = [C.tool("ffmpeg"), "-nostdin", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + \
          (["-to", str(to)] if to is not None else []) + C.FFMPEG_FILE_IN + \
          ["-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]
    r = subprocess.run(cmd, capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32) if r.returncode == 0 and r.stdout else None


def main():
    ap = argparse.ArgumentParser(description="Transcribe with word times (faster-whisper, local).")
    ap.add_argument("out_dir")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--model", default="small.en", help="small.en (default), large-v3, medium, ...")
    ap.add_argument("--language", default="en", help="language code of the talk, e.g. en, es, ar, fr")
    ap.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    ap.add_argument("--ss", type=float, help="start of the window, seconds")
    ap.add_argument("--to", type=float, help="end of the window, seconds")
    ap.add_argument("--tag", default="", help="name part, e.g. the moment's number")
    a = ap.parse_args()
    if a.model.endswith(".en") and a.language != "en":
        sys.exit(f"{a.model} understands English only; use --model large-v3 for --language {a.language}")
    if a.tag:
        C.safe_label(a.tag, "--tag")
    out_dir = C.safe_realpath(C.guard_local(a.out_dir, "out_dir"), "out_dir")
    files = [C.cli_path(f, "file", exts=C.VIDEO_EXT | AUDIO_EXT, must_exist=True) for f in a.files]
    os.makedirs(out_dir, exist_ok=True)
    from faster_whisper import WhisperModel   # imported here so --help works without it
    model = WhisperModel(a.model, device=a.device, compute_type="float16" if a.device == "cuda" else "int8",
                         cpu_threads=max(1, (os.cpu_count() or 4) - 1))
    print("model:", a.model, "device:", a.device, flush=True)
    off = a.ss or 0.0
    for f in files:
        stem = f.stem + (("." + a.tag) if a.tag else "")
        jp, tp = out_dir / (stem + ".words.json"), out_dir / (stem + ".txt")
        if jp.exists() or tp.exists():
            print("exists, skipped:", jp.name, flush=True)
            continue
        audio = load_audio(f, a.ss, a.to)
        if audio is None or len(audio) < 1600:
            print("no audio, skipped:", f.name, flush=True)
            continue
        segs_it, info = model.transcribe(audio, language=a.language, vad_filter=True, beam_size=5,
                                         word_timestamps=True)
        segs = [{"start": round(s.start + off, 3), "end": round(s.end + off, 3), "text": s.text.strip(),
                 "words": [{"w": w.word.strip(), "s": round(w.start + off, 3), "e": round(w.end + off, 3)}
                           for w in (s.words or [])]} for s in segs_it]
        with open(jp, "x", encoding="utf-8") as fh:
            json.dump({"file": f.name, "model": a.model, "language": a.language, "duration": info.duration,
                       "offset": off, "segments": segs}, fh, ensure_ascii=False)
        with open(tp, "x", encoding="utf-8") as fh:
            fh.write("\n".join(f"[{int(s['start'] // 60):02d}:{s['start'] % 60:04.1f}] {s['text']}" for s in segs) +
                     "\n")
        print(f"wrote {jp.name}: {info.duration / 60:.1f} min, {len(segs)} segments", flush=True)


if __name__ == "__main__":
    main()
