"""Build the effects track from events.json: a soft swoosh on every cut and transition (its peak on the cut), low thuds
and slams as card words land, a zip under every gold highlight, a felt-marker stroke for every strike-through, low pops
for tags and check marks, a short wind-down on the freeze, a quiet music bed in the card world, room tone in the phone
video. Everything synthesized (scripts/sfx.py). Leveled so the voice stays in front: the effects sit about 11 LU under it.

  python -X utf8 scripts/sound.py <reel>            writes <reel>/sfx-track.wav (a rebuild replaces it)

The voice reference is <reel>/voice-track.wav (assemble.py). If that track is silent or holds stand-in lines (the hum
from make_placeholders.py), the level is set against reel.json "sound": {"voice_lufs_if_silent": -15.3} instead, so
the stand-in render previews the balance a real voice will have.
"""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sfx as X  # noqa: E402
from common import Reel, check_length, cli, load_json  # noqa: E402

SR = X.SR
LEAD = 0.24          # a swish_in is loudest 0.28 s in; start it 0.24 s before the cut


def main(folder):
    R = Reel(folder)
    EV = load_json(R.events_path)
    D = check_length(EV.get("D"), "events.json")
    N = int(D * SR)
    cues = np.zeros((N + SR * 3, 2))
    rng = np.random.default_rng(2026)
    cache = {}
    used = {}
    cuts = []

    def snd(kind):
        if kind not in cache:
            cache[kind] = {"swish": X.swish_in, "slide": X.slide, "thud": X.thud, "slam": X.slam, "zip": X.zip_,
                           "tile": X.tile_slide, "softpop": X.softpop, "winddown": X.winddown}[kind]()
        return cache[kind]

    def put(t0, s, db, pan=0.0, name="fx"):
        g = 10 ** (db / 20)
        ang = (float(np.clip(pan, -1, 1)) + 1) * np.pi / 4
        i = max(0, int(t0 * SR))
        seg = s[: len(cues) - i]
        cues[i:i + len(seg), 0] += seg * g * np.cos(ang) * np.sqrt(2)
        cues[i:i + len(seg), 1] += seg * g * np.sin(ang) * np.sqrt(2)
        used[name] = used.get(name, 0) + 1

    def cue(t, kind, gain=1.0, pan=0.0):
        put(t, snd(kind), X.LEVEL.get(kind, -16) + 20 * np.log10(max(gain, 1e-4)), pan, kind)

    def cut(t, gain=0.55, pan=0.0):                     # a hard cut: the swoosh peaks on it
        cue(t - LEAD, "swish", gain, pan); cuts.append(t)

    def whip(t, gain=0.85, pan=0.2):                    # a whip pan starting at t: the swoosh rides the move
        cue(t - 0.02, "swish", gain, pan); cuts.append(t)

    def wipe(t):
        cue(t - 0.05, "swish", 1.0, -0.4); cue(t + 0.10, "swish", 0.6, 0.4); cuts.append(t)

    def pop(t, db=-16, pan=0.0):
        put(t, snd("softpop"), db, pan, "softpop")

    def rows(rs, base_pan=0.0):
        for j, r in enumerate(rs):
            last = r["at"][-1]
            cue(last + 0.08, "slam" if j == 1 else "thud", 0.6 if j == 1 else 0.7, base_pan + (0.2 if j % 2 else -0.2))
            for g in r.get("gold", []):
                cue(g[1] - 0.05, "zip", 0.45, 0.25)

    worlds = EV["worlds"]
    boom_t = None
    for w in worlds:
        if w["kind"] == "phone":
            prev = None
            for k, s in enumerate(w["shots"]):
                if k and s["t"] > w["t0"] + 0.05:
                    cut(s["t"], 0.45 if s["still"] == prev else 0.55, [-0.2, 0.2][k % 2])
                prev = s["still"]
            for g in w.get("tags", []):
                pop(g["t"] + 0.02, -16, -0.3)
            if w.get("freeze") is not None:
                put(w["freeze"] - 0.01, snd("winddown"), -15, 0.0, "winddown")
        elif w["kind"] == "cards":
            for i, sc in enumerate(w["scenes"]):
                if i:
                    whip(sc["x"])
                first = (sc.get("rows") or [None])[0] or sc.get("title") or (sc.get("intro") or {}).get("rows", [None])[0]
                if i == 0 and first:
                    boom_t = first["at"][0] + 0.13
                q = sc.get("question") or (sc.get("intro") or {}).get("question")
                if q:
                    cue(q["at"] + 0.10, "thud", 0.7)
                    put(q["strike"], X.squeak(60 + i), -17, -0.1, "strike")
                rows(sc.get("rows", []))
                for s in sc.get("small", []):
                    cue(s["at"], "slide", 0.35, 0.2)
                if "polaroid" in sc:
                    cue(sc["polaroid"]["at"], "slide", 0.55, 0.3); cue(sc["polaroid"]["at"] + 0.34, "thud", 0.6, 0.2)
                v = sc.get("visual")
                if v:
                    if v["kind"] == "grid":
                        cue(v["on"], "slide", 0.4, 0.2); cue(v["light"], "tile", 0.55, 0.1); cue(v["pulse"], "thud", 0.6)
                    else:
                        cue(v["at"], "slide", 0.55, 0.3); cue(v["at"] + 0.42, "thud", 0.55, 0.2)
                        if v.get("ring_at") is not None:
                            pop(v["ring_at"] + 0.02, -18, 0.1)
                if sc["type"] == "list":
                    if sc.get("title"):
                        rows([dict(sc["title"])], 0.0)
                    if sc.get("header"):
                        cue(sc["header"]["at"], "slide", 0.35, -0.2)
                    for k, it in enumerate(sc["items"]):
                        cue(it["at"] + 0.02, "slide", 0.3, -0.3 + 0.15 * k); pop(it["at"] + 0.10, -18, -0.3 + 0.15 * k)
                    if sc.get("pill"):
                        cue(sc["pill"]["at"] + 0.05, "thud", 0.55, 0.1)
                if sc["type"] == "steps":
                    rows((sc.get("intro") or {}).get("rows", []))
                    for k, st in enumerate(sc["steps"]):
                        cue(st["at"] - 0.10, "swish", 0.6, [0.3, -0.3][k % 2]); cuts.append(st["at"])
                        rows([st["title"]])
                        if st.get("sub"):
                            cue(st["sub"]["at"], "slide", 0.3, 0.2)
                    for k in range(len(sc["steps"])):
                        pop((sc.get("dots_at") or sc["steps"][0]["at"] - 0.6) + 0.08 * k + 0.05, -19, -0.45 + 0.3 * k)
        else:
            cue(w["plate_at"] + 0.30, "slam", 0.8)
            cue(w["underline_at"] - 0.05, "zip", 0.5)
            for k, s in enumerate(w.get("lines", [])):
                cue(s["at"] + (0.05 if k == 0 else 0), "thud" if k == 0 else "slide", 0.6 if k == 0 else max(0.2, 0.32 - 0.04 * k))
            if "polaroid" in w:
                cue(w["polaroid"]["at"], "slide", 0.45, -0.6); cue(w["polaroid"]["at"] + 0.34, "thud", 0.55, -0.6)
    for t in EV["wipes"]:
        wipe(t)
    if boom_t is not None:
        b, lead = X.boom()
        put(boom_t - lead, b, X.LEVEL["boom"] - 20 * np.log10(1 / 0.8), 0.0, "boom")

    cues = X.room(cues)[:N]

    # beds: room air and a faint phone-microphone hiss while the phone video is on screen; music in the card world
    t = np.arange(N) / SR
    wipes = EV["wipes"]
    gate = np.zeros(N)
    for i, w in enumerate(worlds):
        if w["kind"] != "phone":
            continue
        a = 0.0 if i == 0 else wipes[i - 1]
        b = wipes[i] + 0.42 if i < len(wipes) else D
        on = ((t >= a) & (t < b)).astype(float)
        if w.get("freeze") is not None:
            on *= 1 - 0.85 * np.clip((t - w["freeze"]) / 0.3, 0, 1)
        gate = np.maximum(gate, on)
    k = int(0.05 * SR)
    gate = np.convolve(gate, np.ones(k) / k, "same")
    air = X.band(rng.standard_normal(N), 120, 700) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.3 * t))
    hiss = X.band(rng.standard_normal(N), 4000, 11000)
    st2 = lambda m: np.stack([m, m], 1)

    m0 = boom_t if boom_t is not None else wipes[0]
    quiet = []
    duck = np.ones(N)
    if len(wipes) >= 3:                                 # the payoff: drums and bass out, music low
        quiet = [(wipes[1] - m0 + 0.2, wipes[2] - m0 + 0.1)]
        duck = 1 - 0.75 * np.clip((t - wipes[1]) / 0.4, 0, 1) * np.clip((wipes[2] + 0.2 - t) / 0.4, 0, 1)
    mus = X.music(D - m0, quiet)
    music = np.zeros((N, 2))
    i0 = int(m0 * SR)
    music[i0:i0 + len(mus)] = mus[: N - i0]
    music *= duck[:, None]

    vpath = R.root / "voice-track.wav"
    LV = float("-inf")
    stand_in = R.timing_path.exists() and bool(load_json(R.timing_path).get("stand_in"))
    if vpath.exists() and not stand_in:
        v, vsr = sf.read(str(vpath), always_2d=True)
        LV = X.lufs(v, vsr) if vsr == SR else float("-inf")
    if not np.isfinite(LV):
        LV = float(EV.get("sound", {}).get("voice_lufs_if_silent", -15.3))
        why = "uses stand-in voice lines" if stand_in else "is silent or missing"
        print(f"  the voice track {why}: effects leveled against {LV} LUFS, as for a real voice")

    def to(x, a, b, target):
        seg = x[int(a * SR):int(b * SR)]
        L = X.lufs(seg)
        return x * 10 ** ((target - L) / 20) if np.isfinite(L) else x

    p1 = (0.0, worlds[0].get("freeze") or wipes[0])
    mix = (to(st2(air * gate), *p1, LV - 30.0) + to(st2(hiss * gate), *p1, LV - 36.0)
           + to(music, m0 + 0.5, (wipes[1] if len(wipes) > 1 else D - 1.5), LV - 23.0) + to(cues, 0, D, LV - 11.8))
    mix = to(mix, 0, D, LV - 11.0)
    pk = np.max(np.abs(mix))
    if pk > 0.89:
        mix *= 0.89 / pk
    mix[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))[:, None]
    mix[-int(0.08 * SR):] *= np.linspace(1, 0, int(0.08 * SR))[:, None]
    out = R.root / "sfx-track.wav"
    sf.write(str(out), np.clip(mix, -1, 1), SR, subtype="PCM_16")
    print(f"{out.name}: {D} s, {sum(used.values())} cues, {len(cuts)} cuts and transitions with a swoosh")
    print("  " + ", ".join(f"{a} x{b}" for a, b in sorted(used.items(), key=lambda kv: -kv[1])))
    print(f"  voice {LV:.1f} LUFS, effects {X.lufs(mix):.1f} LUFS, peak {20 * np.log10(np.max(np.abs(mix)) + 1e-9):.1f} dBFS")


if __name__ == "__main__":
    args, _ = cli(__doc__)
    main(args[0])
