"""Check the captions of a finished short against a fresh transcription of its own audio. Never overwrites.

Usage (from the kit folder):
  python -X utf8 scripts/verify_captions.py <short.mp4> <render_<version>.json> <check_dir> [--model large-v3]
         [--language en] [--words <an existing .words.json of this short>]

It transcribes the finished file (faster-whisper, local; the transcript is kept in check_dir and reused on the next
run), lines up its words with the caption words from the render's notes (render_<version>.json in the work folder),
and prints every place where they differ, with the time in the short. It also lists any word heard after the cut to
the end card: the next sentence of the talk must not be audible. Exit code 0 when everything matches, 1 when not.

A difference is a lead, not a verdict: listen to that spot. Unclear words (a name, a number, "push" or "pushed") are
decided by listening and by a second model, and fixed with "word_fixes" in the spec, never guessed.
"""
import argparse
import difflib
import json
import re
import subprocess
import sys

import numpy as np

import common as C


def norm(w):
    w = w.lower().replace("’", "'")
    return re.sub(r"[^\w']", "", w)


def transcribe(mp4, out_json, model_name, language):
    from faster_whisper import WhisperModel
    r = subprocess.run([C.tool("ffmpeg"), "-nostdin", "-v", "error"] + C.FFMPEG_FILE_IN +
                       ["-i", str(mp4), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True)
    audio = np.frombuffer(r.stdout, np.float32)
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(audio, language=language, vad_filter=True, beam_size=5, word_timestamps=True)
    words = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in (s.words or [])]
    with open(out_json, "x", encoding="utf-8") as fh:
        json.dump({"file": mp4.name, "model": model_name, "segments": [{"words": words}]}, fh, ensure_ascii=False)
    return words


def main():
    ap = argparse.ArgumentParser(description="Captions against a fresh transcription of the finished short.")
    ap.add_argument("video")
    ap.add_argument("render_json")
    ap.add_argument("check_dir")
    ap.add_argument("--model", default="large-v3")
    ap.add_argument("--language", default="en")
    ap.add_argument("--words", help="use this transcript of the finished short instead of transcribing")
    a = ap.parse_args()
    mp4 = C.cli_path(a.video, "video", exts={".mp4", ".mov"}, must_exist=True)
    rj = C.cli_path(a.render_json, "render_json", exts={".json"}, must_exist=True)
    out_dir = C.safe_realpath(C.guard_local(a.check_dir, "check_dir"), "check_dir")
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = json.loads(rj.read_text(encoding="utf-8"))
    body_end = float(meta["body_end"])
    cap = []  # (word, chunk start time)
    for c in meta["chunks"]:
        for w in c["text"].split():
            cap.append((norm(w), c["t0"]))
    if a.words:
        wp = C.cli_path(a.words, "--words", exts={".json"}, must_exist=True)
    else:
        wp = out_dir / f"{mp4.stem}.final.{C.safe_label(a.model, '--model')}.words.json"
    if wp.exists():
        d = json.loads(wp.read_text(encoding="utf-8"))
        heard = [w for s in d["segments"] for w in s["words"]]
        print("using the transcript", wp)
    else:
        print(f"transcribing {mp4.name} with {a.model} (CPU) ...", flush=True)
        heard = transcribe(mp4, wp, a.model, a.language)
    body = [(norm(w["w"]), w["s"]) for w in heard if w["s"] < body_end - 0.05 and norm(w["w"])]
    after = [w for w in heard if w["s"] >= body_end - 0.05 and norm(w["w"])]
    sm = difflib.SequenceMatcher(a=[x[0] for x in cap], b=[x[0] for x in body], autojunk=False)
    lines = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        t = cap[i1][1] if i1 < len(cap) else (body[j1][1] if j1 < len(body) else body_end)
        lines.append(f"  {t:6.2f} s  captions: {' '.join(x[0] for x in cap[i1:i2]) or '(nothing)'}   "
                     f"heard: {' '.join(x[0] for x in body[j1:j2]) or '(nothing)'}")
    if after:
        lines.append(f"  words heard after the cut to the end card ({body_end:.2f} s): "
                     + " ".join(f"{w['w']} ({w['s']:.2f})" for w in after))
    report = [f"{mp4.name}: {len(cap)} caption words, {len(body)} words heard before {body_end:.2f} s, "
              f"match ratio {sm.ratio():.3f}"] + (lines or ["  every caption word matches what is heard"])
    print("\n".join(report))
    rp = out_dir / f"{mp4.stem} - captions check.txt"
    if rp.exists():
        print("exists, kept:", rp)
    else:
        with open(rp, "x", encoding="utf-8") as fh:
            fh.write("\n".join(report) + "\n")
        print("wrote", rp)
    sys.exit(1 if lines else 0)


if __name__ == "__main__":
    main()
