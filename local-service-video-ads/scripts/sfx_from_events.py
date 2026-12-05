"""Sound from the picture: build the effect track of a story ad from the same events.json the page draws from.

  python -X utf8 scripts/sfx_from_events.py <project>              writes page/assets/sfx.wav (sfx-v2.wav if it exists)
  python -X utf8 scripts/sfx_from_events.py <project> --overwrite  replaces the file the page plays now
  python -X utf8 scripts/sfx_from_events.py <project> --voice-lufs -16   level against this when the voice is silent

What it does, all synthesized here (numpy, no samples, no paid audio):
1. A sound on EVERY cut (sound.json "cut_rule"), and it is always a swoosh: a whip gets a swish that starts WHIP/2
   early so it peaks mid-whip; every other cut (fade, held beat, change of place, cut inside the same place) gets a
   swish 0.24 s early so its peak lands on the cut, quieter inside one place. Never a tick, bell, chime, shimmer or
   any metallic hit on a cut (learned in review: a soft swoosh reads as a cut, a bright little bing sounds cheap).
   A shot's own "sound" field in ad.json overrides the rule.
2. Every cue in sound.json "cues" (cards, lines, chips, the end card), at its anchor time ("ev:CALL",
   "shot:s05+0.12", ...): hits land when the motion ends, whooshes run while it moves.
3. A room-tone bed per place: consecutive shots with the same "place" share one bed (sound.json "beds").
4. An optional calm music bed (pad and sparse felt piano), muted where the story needs silence.
5. Levels against the voice: beds about 27 to 32 LU under it, music 19, cues 14, the whole track 11 LU under the
   voice, peak at most -1 dBFS. Writes a NEW file and points index.html at it (never overwrites unless asked).
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import loudness  # noqa: E402
import make_sfx as M  # noqa: E402
import sfx_extras as X  # noqa: E402

SR = M.SR
DEFAULT_RULE = {  # every cut is a swoosh (2026-12-03); before that fade was a slide, beat a thud plus tick, same_place a tick
    "whip": ["swish-in", "half", 0.55],
    "fade": ["swish-in", -0.24, 0.30],
    "beat": ["swish-in", -0.24, 0.18],
    "new_place": ["swish-in", -0.24, 0.22],
    "same_place": ["swish-in", -0.24, 0.16],
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--overwrite", action="store_true", help="replace the sfx file the page plays now")
    ap.add_argument("--voice-lufs", type=float, help="voice loudness to level against (default: measured)")
    ap.add_argument("--name", default="sfx.wav", help="base file name in page/assets (default sfx.wav)")
    a = ap.parse_args()

    P = C.Project(a.project)
    EV = P.events()
    SP = C.load_json(P.sound_path) if P.sound_path.exists() else {}
    D = float(EV["D"])
    N = int(D * SR)
    t = np.arange(N) / SR
    SHOTS = {s[0]: s[1] for s in EV["SHOTS"]}
    SD = EV.get("SHOTDATA", {})
    anchors = C.Anchors({"duration": D, "lines": [{"n": int(k), "start": v, "end": EV["e"][k]} for k, v in EV["s"].items()]},
                        EV["w"], SHOTS, EV)
    style = SP.get("style", "soft")
    VOICE = M.VOICES[style]
    rng = np.random.default_rng(int(SP.get("seed", 2117)))

    cues = np.zeros((N + SR * 3, 2))
    used = {}
    cache = {}

    def sound(kind, c):
        if kind in X.EXTRA:
            seed = int(c.get("seed", 1 + len(used)))
            return X.EXTRA[kind][0](seed, c), X.EXTRA[kind][1], 0.0
        step = int(c.get("step", 0))
        key = (kind, step if kind == "tick" else 0)
        if key not in cache:
            if kind == "tick":
                cache[key] = (M.tick(VOICE, step), M.LEVEL["tick"], 0.0)
            elif kind == "boom":
                s, lead = M.boom(VOICE)
                cache[key] = (s, M.LEVEL["boom"], lead)
            elif kind in M.MAKE:
                cache[key] = (M.MAKE[kind](VOICE), M.LEVEL[kind], 0.0)
            else:
                raise SystemExit(f"unknown sound kind '{kind}'. Kit: {sorted(M.MAKE) + ['tick', 'boom']}; extras: {sorted(X.EXTRA)}")
        return cache[key]

    def cue(t0, kind, gain=1.0, pan=0.0, db=None, **c):
        snd, lev, lead = sound(kind, c)
        level = (lev if db is None else db) + 20 * np.log10(max(gain, 1e-4))
        X.put(cues, snd, t0 - lead, pan, level)
        used[kind] = used.get(kind, 0) + 1

    # ---------------------------------------------------------------- 1. a sound on every cut
    rule = dict(DEFAULT_RULE, **SP.get("cut_rule", {}))
    WH = float(EV.get("WHIP", 0.4))
    covered = []
    prev_place = None
    for i, (sid, t0, kind) in enumerate(EV["SHOTS"]):
        place = SD.get(sid, {}).get("place")
        if i == 0:
            prev_place = place
            continue
        own = SD.get(sid, {}).get("sound")
        if own:
            spec = own if isinstance(own, list) else [own, 0.0, 0.25]
        elif kind == "whip":
            spec = rule["whip"]
        elif kind == "fade":
            spec = rule["fade"]
        elif SD.get(sid, {}).get("beat"):
            spec = rule["beat"]
        elif place != prev_place:
            spec = rule["new_place"]
        else:
            spec = rule["same_place"]
        k, lead, gain = spec[0], spec[1], spec[2] if len(spec) > 2 else 0.25
        lead = -WH / 2 if lead == "half" else float(lead)
        cue(t0 + lead, k, gain, float(SD.get(sid, {}).get("pan", 0.0)), step=1)
        covered.append(sid)
        prev_place = place
    assert len(covered) == len(EV["SHOTS"]) - 1, "a cut without a sound"

    # ---------------------------------------------------------------- 2. cues from sound.json
    for c in SP.get("cues", []):
        c = dict(c)
        at = anchors(c.pop("at"))
        kind = c.pop("kind")
        count, every = int(c.pop("count", 1)), float(c.pop("every", 0.4))
        if kind == "step" and count > 1:                       # footsteps: a few, alternating left and right
            for k in range(count):
                cue(at + k * every, "step", c.get("gain", 1.0), c.get("pan", 0.0) - 0.1 + 0.2 * (k % 2), c.get("db"), seed=50 + k)
            continue
        c.pop("note", None)
        gain, pan, db = c.pop("gain", 1.0), c.pop("pan", 0.0), c.pop("db", None)
        cue(at, kind, gain, pan, db, count=count, **c)

    # one shared short room for the cues, so every sound sits in the same space
    t32 = M.tt(0.32)
    room = cues.copy()
    for ch in (0, 1):
        ir = M.lp(M.hp(M.rng.standard_normal(len(t32)), 300), 5200) * np.exp(-15 * t32)
        ir /= np.sqrt(np.sum(ir ** 2))
        room[:, ch] += M.fftconvolve(cues[:, 1 - ch] * 0.4 + cues[:, ch] * 0.6, ir)[: len(cues)] * VOICE["room"] * 3
    cues = room[:N]

    # ---------------------------------------------------------------- voice loudness (everything is leveled against it)
    vpath = P.audio_src("voice")
    LV = a.voice_lufs
    if LV is None and vpath and vpath.exists():
        v, vsr = sf.read(str(vpath), always_2d=True)
        LV = loudness.integrated(v, vsr)
    if LV is None or not np.isfinite(LV):
        LV = -17.0
        print("  voice is silent or missing (a placeholder?): leveling against -17 LUFS; pass --voice-lufs to change")

    def level(x, a0, b0, target):
        l = loudness.integrated(x[int(max(0, a0) * SR):int(min(D, b0) * SR)], SR)
        return x * 10 ** ((target - l) / 20) if np.isfinite(l) else x * 0

    # ---------------------------------------------------------------- 3. beds per place
    beds_cfg = SP.get("beds", {})
    spans = []
    for i, (sid, t0, kind) in enumerate(EV["SHOTS"]):
        t1 = EV["SHOTS"][i + 1][1] if i + 1 < len(EV["SHOTS"]) else D
        place = SD.get(sid, {}).get("place")
        if spans and spans[-1][0] == place:
            spans[-1][2] = t1
        else:
            spans.append([place, t0, t1])
    beds = np.zeros((N, 2))
    for place, a0, b0 in spans:
        cfg = beds_cfg.get(place) if place else None
        if not cfg or cfg.get("type", "none") == "none":
            continue
        x = X.bed(cfg["type"], N, t, rng, a0, b0, cfg)
        beds += level(x, a0, max(b0, a0 + 0.45), LV - float(cfg.get("under_voice_lu", 30)))
        used["bed:" + cfg["type"]] = used.get("bed:" + cfg["type"], 0) + 1

    # ---------------------------------------------------------------- 4. music
    mus = np.zeros((N, 2))
    mc = SP.get("music", {})
    if mc.get("on", False):
        spans_of = lambda key: [(anchors(x0), anchors(x1)) for x0, x1 in mc.get(key, [])]
        mus = X.music(D, float(mc.get("bpm", 70)), anchors(mc["resolve_at"]) if mc.get("resolve_at") else None,
                      spans_of("no_piano"), spans_of("quieter"), anchors(mc["open_up_at"]) if mc.get("open_up_at") else None)
        mus = level(mus, 2.0, D - 1.0, LV - float(mc.get("under_voice_lu", 19)))

    # ---------------------------------------------------------------- 5. mix and level
    cues_l = level(cues, 0, D, LV - float(SP.get("cues_under_voice_lu", 14)))
    mix = cues_l + beds + mus
    mix = level(mix, 0, D, LV - float(SP.get("mix_under_voice_lu", 11)))
    pk = np.max(np.abs(mix))
    if pk > 0.89:
        mix *= 0.89 / pk
    mix[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))[:, None]

    P.assets.mkdir(parents=True, exist_ok=True)
    cur = P.audio_src("sfx")
    if a.overwrite and cur is not None:
        out = cur
    else:
        out = C.next_free(P.assets / a.name)
    sf.write(str(out), np.clip(mix, -1, 1), SR, subtype="PCM_16")
    C.patch_index(P.page, sfx_src="assets/" + out.name, duration=D)
    print(f"{out}: {D:.2f} s, {sum(v for k, v in used.items() if not k.startswith('bed:'))} cues, "
          f"{len(EV['SHOTS']) - 1} cuts with a sound, style {style}")
    print("  " + ", ".join(f"{k} x{v}" for k, v in sorted(used.items(), key=lambda kv: -kv[1])))
    print(f"  voice {LV:.1f} LUFS, effect track {loudness.integrated(mix, SR):.1f} LUFS, "
          f"peak {20 * np.log10(np.max(np.abs(mix)) + 1e-12):.1f} dBFS; index.html now plays assets/{out.name}")


if __name__ == "__main__":
    main()
