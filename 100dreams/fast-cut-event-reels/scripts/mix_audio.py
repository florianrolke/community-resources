"""Build the sound mix named in a cut file (music bed plus timed sound effects), normalize it to -14 LUFS with a
-1.5 dBTP ceiling (two passes), and mux it onto a rendered silent video. The picture is copied, not re-encoded.
Never overwrites an output.

Usage: python -X utf8 scripts/mix_audio.py <cut.json> <silent.mp4> <out.mp4> [--allow-absolute]

The cut's "audio" section:
  "dir"    the folder with the sound effects (relative to the cut file, or a full path)
  "music"  {"file", "in" (seconds into the track), "gain_db", optional "dir" when the music sits elsewhere}
  "sfx"    [{"file", "t" (when it starts in the reel), optional "in", "d", "gain_db", "fade_in", "fade_out"}]
A fade_out needs "d". ffmpeg comes from FFMPEG or the PATH. Every file must lie inside its folder and be a sound
file; only the keys listed above are taken from the cut, and every one of them is a checked number (or the file
name), so nothing but numbers reaches the ffmpeg filter. ffmpeg reads the inputs as local files with media
demuxers only. Folders follow the same rule as in render_reel.py (--allow-absolute for your own trusted cut).
Usually run through scripts/reel.py render.
"""
import json, os, re, subprocess, sys

import common

FFMPEG = common.find_ffmpeg()


def main():
    args = [a for a in sys.argv[1:] if a != "--allow-absolute"]
    if len(args) != 3:
        sys.exit(__doc__)
    cfg, dirs = common.open_cut(args[0], allow_absolute=len(args) < len(sys.argv) - 1)
    if not isinstance(cfg.get("audio"), dict):
        sys.exit(f"{args[0]}: the cut has no \"audio\" section")
    video, out = args[1], args[2]
    wav = os.path.splitext(out)[0] + "_mix.wav"
    for p in (out, wav):
        if os.path.exists(p):
            sys.exit(f"refusing to overwrite {p}")
    if not os.path.isfile(video):
        sys.exit(f"no such video: {video}")
    a, dur = cfg["audio"], cfg["duration"]
    music = {k: a["music"][k] for k in common.MUSIC_MIX_KEYS if k in a["music"]}  # allow-listed keys only
    sfx = [dict({k: x[k] for k in common.SFX_MIX_KEYS if k in x}, _kind="sfx") for x in a.get("sfx", [])]
    items = [dict(music, t=0.0, d=dur + 0.5, _kind="music")] + sfx
    inputs, chains, labels = [], [], []
    for i, it in enumerate(items):
        path = common.resolve_file(dirs[it["_kind"]], it["file"], common.AUDIO_EXT, it["_kind"])
        inputs += [*common.FFMPEG_FILE_IN, "-i", str(path)]
        t_in = it.get("in", 0.0)
        f = [f"atrim=start={t_in}" + (f":end={t_in + it['d']}" if "d" in it else ""), "asetpts=PTS-STARTPTS",
             "aresample=48000", "aformat=channel_layouts=stereo"]
        if it.get("fade_in"):
            f.append(f"afade=t=in:st=0:d={it['fade_in']}")
        if it.get("fade_out") and "d" in it:
            f.append(f"afade=t=out:st={it['d'] - it['fade_out']}:d={it['fade_out']}")
        f.append(f"volume={it.get('gain_db', 0)}dB")
        ms = round(it["t"] * 1000)
        if ms > 0:
            f.append(f"adelay={ms}:all=1")
        chains.append(f"[{i}:a]" + ",".join(f) + f"[a{i}]")
        labels.append(f"[a{i}]")
    mix = "".join(labels) + f"amix=inputs={len(items)}:normalize=0:duration=longest," \
          f"atrim=end={dur},afade=t=in:st=0:d=0.01,afade=t=out:st={dur - 0.35}:d=0.35,alimiter=limit=0.84:level=false:attack=2:release=60"
    base = [FFMPEG, "-hide_banner", "-nostdin", "-threads", "4"] + inputs
    ln = "loudnorm=I=-14:TP=-1.5:LRA=11"
    p = subprocess.run(base + ["-filter_complex", ";".join(chains) + ";" + mix + f",{ln}:print_format=json[o]",
                               "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)
    if not m:
        sys.exit("loudnorm pass 1 failed:\n" + p.stderr[-2000:])
    st = json.loads(m.group(0))
    print("pass 1:", {k: st[k] for k in ("input_i", "input_tp", "input_lra", "input_thresh")})
    ln2 = (f"{ln}:measured_I={st['input_i']}:measured_TP={st['input_tp']}:measured_LRA={st['input_lra']}"
           f":measured_thresh={st['input_thresh']}:offset={st['target_offset']}:linear=true:print_format=summary")
    subprocess.run(base + ["-filter_complex", ";".join(chains) + ";" + mix + f",{ln2},aresample=48000[o]",
                           "-map", "[o]", "-c:a", "pcm_s24le", "-n", wav], check=True, capture_output=True)
    subprocess.run([FFMPEG, "-v", "error", "-nostdin", *common.FFMPEG_FILE_IN, "-i", video,
                    *common.FFMPEG_FILE_IN, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", str(dur),
                    "-movflags", "+faststart", "-n", out], check=True)
    p = subprocess.run([FFMPEG, "-hide_banner", "-nostdin", *common.FFMPEG_FILE_IN, "-i", out,
                        "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    summary = p.stderr[p.stderr.rfind("Summary:"):] if "Summary:" in p.stderr else ""
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", summary)
    pk = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary)
    print(f"final: integrated {i.group(1) if i else '?'} LUFS, true peak {pk.group(1) if pk else '?'} dBFS "
          "(target -14 LUFS, peak at most -1.5)")
    print("wrote", out)


if __name__ == "__main__":
    main()
