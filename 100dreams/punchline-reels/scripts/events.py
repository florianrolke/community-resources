"""Turn reel.json plus the voice timing into every time the page and the sound use: <reel>/events.json (build_page.py
copies it into the page as events.js). One time source for picture and sound, so they cannot drift apart.

  python -X utf8 scripts/events.py <reel>

Reads timing.json (from assemble.py) and words.json (word starts per line, from words.py; or the file named by
"words" in reel.json). Every row is checked against the current timing.json: words.py saves the line times it
measured on ("_timing"), so a row from an older voice track is found exactly; a row with the wrong number of times, or
times that do not fit its line, is caught too. Such a row is not used: that line's word starts are spread over the line
by word length instead, and a warning says to run words.py again. Without any words file every line is
spread that way, which is close but not exact: for a finished reel, run words.py and check its rows.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Reel, Anchors, check_length, cli, load_json, safe_id, write_json  # noqa: E402

WD = 0.42   # length of a gold wipe in the page (scene.js)


def words_of(x):
    return x.split() if isinstance(x, str) else list(x)


def row(A, r, rel):
    words = words_of(r["words"])
    at = A.many(r["at"], rel)
    out = {"words": words, "at": at, "top": r["top"], "size": r["size"]}
    for k in ("font", "color", "rise"):
        if k in r:
            out[k] = r[k]
    out["gold"] = [[g[0], A.t(g[1], rel)] for g in r.get("gold", [])]
    return out


def small(A, s, rel):
    out = {k: s[k] for k in ("text", "top", "size", "pill", "addr", "color", "ls") if k in s}
    out["at"] = A.t(s["at"], rel)
    return out


def still(name):
    return f"{safe_id(name, 'still')}.jpg"


def phone_world(A, cfg, t0, wipe_out, freeze=None):
    shots = []
    for s in cfg["shots"]:
        t = A.t(s["at"], t0)
        sh = {"still": still(s["still"]), "t": t, "cam": s["cam"]}
        if "move" in s:
            m = s["move"]
            sh["move"] = {"t": A.t(m.get("at", "+0.03"), t), "dur": m["dur"], "ease": m.get("ease", "sine.inOut"), "to": m["to"]}
        shots.append(sh)
    caps = []
    lines = [str(c["line"]) for c in cfg.get("captions", [])]
    for i, c in enumerate(cfg.get("captions", [])):
        n = str(c["line"])
        ts = A.W[n]
        rows = [[{"text": w.lstrip("*"), "gold": w.startswith("*")} for w in r] for r in c["rows"]]
        if sum(len(r) for r in rows) != len(ts):
            raise SystemExit(f"caption for line {n}: {sum(len(r) for r in rows)} words in rows, {len(ts)} words spoken")
        until = c.get("until")
        if until is not None:
            b = A.t(until)
        elif str(int(n) + 1) in A.L:
            b = A.L[str(int(n) + 1)]["start"] - 0.14
        else:
            b = round(wipe_out + 0.3, 3)
        caps.append({"a": round(ts[0] - 0.03, 3), "b": b, "t": ts, "top": c.get("top", 1300), "rows": rows})
    tags = [{"t": A.t(g["at"], t0), "text": g["text"], "note": g.get("note", ""), "top": g.get("top", 1292)} for g in cfg.get("tags", [])]
    return {"kind": "phone", "t0": t0, "roll_in": cfg.get("roll_in", t0 == 0), "clock": cfg.get("clock", ""),
            "timecode_start": cfg.get("timecode_start", 0), "freeze": freeze, "shots": shots, "captions": caps, "tags": tags}


def visual(A, v, x):
    out = dict(v)
    for k in ("at", "on", "light", "pulse", "ring_at"):
        if k in v:
            out[k] = A.t(v[k], x)
    if "still" in v:
        out["still"] = still(v["still"])
    return out


def scene(A, sc, x):
    out = {"type": sc.get("type", "statement"), "x": x}
    if "question" in sc:
        q = sc["question"]
        out["question"] = {"text": q["text"], "size": q.get("size", 170), "at": A.t(q["at"], x), "strike": A.t(q["strike"], x)}
        if "top" in q:
            out["question"]["top"] = q["top"]
    out["rows"] = [row(A, r, x) for r in sc.get("rows", [])]
    out["small"] = [small(A, s, x) for s in sc.get("small", [])]
    if "polaroid" in sc:
        p = dict(sc["polaroid"]); p["at"] = A.t(p["at"], x); p["still"] = still(p["still"])
        out["polaroid"] = p
    if "visual" in sc:
        out["visual"] = visual(A, sc["visual"], x)
    if out["type"] == "list":
        if "title" in sc:
            out["title"] = row(A, sc["title"], x)
        if "header" in sc:
            out["header"] = {"text": sc["header"]["text"], "at": A.t(sc["header"]["at"], x), "top": sc["header"].get("top", 432)}
        out["items"] = [{"title": it["title"], "sub": it.get("sub", ""), "top": it["top"], "at": A.t(it["at"], x)} for it in sc["items"]]
        if "pill" in sc:
            out["pill"] = {"text": sc["pill"]["text"], "top": sc["pill"]["top"], "at": A.t(sc["pill"]["at"], x)}
    if out["type"] == "steps":
        if "intro" in sc:
            it = sc["intro"]
            out["intro"] = {"rows": [row(A, r, x) for r in it.get("rows", [])]}
            if "question" in it:
                q = it["question"]
                out["intro"]["question"] = {"text": q["text"], "size": q.get("size", 170), "at": A.t(q["at"], x), "strike": A.t(q["strike"], x)}
        out["steps"] = []
        for s in sc["steps"]:
            st = {"at": A.t(s["at"], x), "title": row(A, s["title"], x)}
            if "sub" in s:
                st["sub"] = small(A, s["sub"], x)
            for k in ("rect", "cam", "to"):
                if k in s:
                    st[k] = s[k]
            if "still" in s:
                st["still"] = still(s["still"])
            out["steps"].append(st)
        if "dots_at" in sc:
            out["dots_at"] = A.t(sc["dots_at"], x)
        out["footer"] = [row(A, r, x) if "words" in r else small(A, r, x) for r in sc.get("footer", [])]
    return out


def main(folder):
    R = Reel(folder)
    reel = R.data()
    T = R.timing()
    check_length(T.get("duration"), "timing.json")
    words = load_json(R.words_path) if R.words_path.exists() else None
    A = Anchors(T, words)
    if words is None:
        print(f"  no {R.words_path.name}: word starts are estimated (run words.py for the real ones)")
    for n, why in A.problems.items():
        print(f"  WARNING: {R.words_path.name} line {n}: {why}; estimated instead. Run words.py again after assemble.py")
    D = round(T["duration"], 2)

    sk = reel["skit"]
    A.ev["freeze"] = A.t(sk.get("freeze")) if sk.get("freeze") is not None else None
    A.ev["wipe1"] = A.t(sk["wipe"])
    worlds = [phone_world(A, sk, 0.0, A.ev["wipe1"], A.ev["freeze"])]
    wipes = [A.ev["wipe1"]]

    cards = reel["cards"]
    A.ev["wipe2"] = A.t(cards["wipe"])
    scenes = []
    for i, sc in enumerate(cards["scenes"]):
        x = A.ev["wipe1"] if i == 0 else A.t(sc["at"])
        A.ev["scene"] = x
        scenes.append(scene(A, sc, x))
    worlds.append({"kind": "cards", "whip": cards.get("whip", 0.44), "end": A.ev["wipe2"], "scenes": scenes})
    wipes.append(A.ev["wipe2"])
    for i, sc in enumerate(scenes):            # text nobody speaks needs time to be read before the card leaves
        leave = scenes[i + 1]["x"] + 0.2 if i + 1 < len(scenes) else A.ev["wipe2"] + 0.2
        parts = [(s["text"], s["at"]) for s in sc["small"]] + [(sc[k]["text"], sc[k]["at"]) for k in ("pill", "header") if k in sc]
        parts += [(it["sub"], it["at"]) for it in sc.get("items", []) if it.get("sub")]
        for text, t in parts:
            if leave - t < 1.0:
                print(f"  WARNING: card {i + 1}: '{text}' (not spoken) is readable for only {leave - t:.2f} s; "
                      "land it earlier or give the card more time")

    last = A.ev["wipe2"]
    if "payoff" in reel:
        po = reel["payoff"]
        A.ev["wipe3"] = A.t(po["wipe"])
        worlds.append(phone_world(A, po, A.ev["wipe2"], A.ev["wipe3"]))
        wipes.append(A.ev["wipe3"])
        last = A.ev["wipe3"]

    en = reel["end"]
    w = last
    end = {"kind": "end", "at": w, "title": {"words": words_of(en["title"]["words"]), "size": en["title"].get("size", 168),
                                             "at": A.many(en["title"]["at"], w)},
           "plate_at": A.t(en.get("plate_at", "+0.12"), w), "underline_at": A.t(en.get("underline_at", "+0.42"), w),
           "lines": [small(A, s, w) for s in en.get("lines", [])]}
    if "band" in en:
        end["band"] = {"still": still(en["band"]["still"]), "cam": en["band"]["cam"], "to": en["band"].get("to", en["band"]["cam"])}
    if "polaroid" in en:
        p = dict(en["polaroid"]); p["at"] = A.t(p["at"], w); p["still"] = still(p["still"])
        end["polaroid"] = p
    worlds.append(end)

    full = max([end["plate_at"] + 0.4, end["underline_at"] + 0.46] + [s["at"] + 0.34 for s in end["lines"]] +
               ([end["polaroid"]["at"] + 0.36] if "polaroid" in end else []))
    hold = round(D - full, 2)
    EV = {"title": reel.get("title", ""), "D": D, "colors": reel.get("colors", {}), "wipes": wipes, "worlds": worlds,
          "end_hold": hold, "lines": {n: {"start": l["start"], "end": l["end"], "words": A.W[n]} for n, l in A.L.items()},
          "sound": reel.get("sound", {})}
    write_json(R.events_path, EV)
    print(f"events.json: {D} s, wipes at {', '.join(str(x) for x in wipes)}, "
          f"{len(scenes)} cards, end card fully on screen for {hold} s")
    if hold < 2.5:
        print(f"  WARNING: the end card is fully on screen for only {hold} s; give the voice a longer tail "
              f"(pauses.tail in reel.json, then assemble.py again) so it holds at least 2.5 s")


if __name__ == "__main__":
    args, _ = cli(__doc__)
    main(args[0])
