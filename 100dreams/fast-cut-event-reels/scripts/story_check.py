"""Story preflight for a cut JSON. Run it before the first render; it costs nothing and reads only.

    python -X utf8 scripts/story_check.py <cut.json> [<cut.json> ...]

scripts/reel.py check covers files, gaps and the consent lists. This script checks the story rules in SKILL.md, the
reasons the example reel works and the reasons later drafts in the same style needed many versions:

  titles     at most 2 lines and 6 words, the kicker is a label (date, place, event) and not a sentence, each line
             fits at its size without the renderer shrinking it, no dashes, no vague feeling words, at most 2 titles
             that start with "I", every title starts on a cut
  hook       the flash shots before 1.0 s come from one day (from the shots' "when"/"where", else the file names)
  proof      every title names the shot that shows what it says ("proof": shot index) and that shot is on screen
             while the title is
  dates      a title's "when" matches the "when" of the shots under it
  people     you alone on screen ("who": "me") at most 15 percent of the runtime, and never twice in a row
  loop       HOOK and PEOPLE reels end on a clip from their first 2 seconds, so the reel loops

Annotations: "story" at the top ({"type": "HOOK|PEOPLE|RECAP|THEN_NOW", "anchor", "payoff"}); on each shot "when"
(YYYY-MM-DD), "where", "who" (others, me, both, none) and "shows"; on titles "proof", optional "when", "source"
(where a number comes from) or "proof_on_screen": true. The renderer ignores them, so an annotated cut renders the
same. Exit code 1 when there are errors.
"""
import json
import re
import sys
from pathlib import Path

import common

FPS = 30
SAFE_W = 888 - 65
VAGUE = ["GRATEFUL", "TOGETHER", "LOOKING FORWARD", "JOURNEY", "GROWTH", "BLESSED", "TRANSFORMATION",
         "KEPT GOING", "NEVER GAVE UP", "NEVER GIVE UP", "DREAM", "PASSION", "BEHAVIORS", "MINDSET",
         "LEVEL UP", "SEVEN YEARS OF", "AMAZING", "INCREDIBLE", "UNFORGETTABLE", "VIBES"]
FORMATS = {"HOOK": (18.0, 30, 9), "PEOPLE": (16.0, 25, 7), "RECAP": (None, None, None), "THEN_NOW": (None, None, None)}
WHO = {"others", "me", "both", "none"}


def shot_files(s):
    return [Path(str(b.get("file", "")).replace("\\", "/")).name for b in s["tri"]] if "tri" in s \
        else [Path(str(s.get("file", "")).replace("\\", "/")).name]


def file_year(name):
    m = re.search(r"(?<!\d)(20[0-9]\d)(?!\d)", name)
    return m.group(1) if m else None


def img_number(name):
    m = re.match(r"(?:IMG|DSC|PXL|VID|MVI|GOPR|DJI)_?(\d+)", name, re.I)
    return int(m.group(1)) if m else None


def overlapping(cfg, t0, t1):
    return [i for i, s in enumerate(cfg["shots"]) if s["t"] < t1 - 1e-6 and s["t"] + s["d"] > t0 + 1e-6]


def check(path):
    try:
        cfg = common.load_cut(path)
    except SystemExit as e:
        return [str(e)], []
    E = common.schema_errors(cfg)
    W = []
    if E:
        return E, W
    shots, texts, dur = cfg["shots"], cfg.get("texts", []), cfg["duration"]
    cfg.setdefault("texts", [])
    story = cfg.get("story") or {}
    kind = str(story.get("type", "")).upper() if isinstance(story, dict) else ""
    if not story:
        W.append('no "story" block: add {"type": "HOOK|PEOPLE|RECAP|THEN_NOW", "anchor": "...", "payoff": "..."}')
        n_shots = len(shots)
        kind = "HOOK" if (abs(dur - 18) < 0.05 and n_shots == 30) else "PEOPLE" if (abs(dur - 16) < 0.05 and n_shots == 25) else ""
        if kind:
            W.append(f"type inferred as {kind} from the {dur} s / {n_shots} shot grid")
    elif kind not in FORMATS:
        E.append(f'story type "{kind}" is not HOOK, PEOPLE, RECAP or THEN_NOW')
    want = FORMATS.get(kind, (None, None, None))
    if want[0] and abs(dur - want[0]) > 0.05:
        W.append(f"{kind} reels run {want[0]} s; this one runs {dur} s")
    if kind == "RECAP" and dur < 20:
        W.append("a RECAP needs about 24 to 30 s so each period gets 2 to 4 shots; short recaps turn into a slideshow")

    # ---------- titles ----------
    try:
        font_path = common.find_font(quiet=True)
    except SystemExit:
        font_path = None
        W.append("no title font found, so the line widths were not checked (see README, What to install)")
    fonts = {}
    cut_times = {round(s["t"] * FPS) for s in shots}
    i_titles = no_proof = 0
    for k, tx in enumerate(texts):
        label = f'title {k} "{" / ".join(tx["lines"])}"'
        words = sum(len(l.split()) for l in tx["lines"])
        if len(tx["lines"]) > 2:
            E.append(f"{label}: {len(tx['lines'])} lines; the limit is 2")
        if words > 6:
            E.append(f"{label}: {words} words; the limit is 6")
        kick = tx.get("kicker", "")
        if kick:
            if len(kick.split()) > 4:
                W.append(f'{label}: kicker "{kick}" has more than 4 words')
            if re.match(r"I\b", kick):
                E.append(f'{label}: kicker "{kick}" is a sentence; a kicker is a label (month and year, place, event)')
        full = " ".join([kick] + tx["lines"])
        if re.search("[–—]", full):
            E.append(f"{label}: contains an en or em dash")
        for v in VAGUE:
            if re.search(r"\b" + re.escape(v) + r"\b", full.upper()):
                W.append(f'{label}: "{v}" is a feeling, not something the picture shows; name the thing instead')
        if re.match(r"I\b", tx["lines"][0]):
            i_titles += 1
        if round(tx["t"] * FPS) not in cut_times:
            W.append(f"{label}: starts at {tx['t']:.2f} s, not on a cut")
        if font_path:  # the renderer shrinks a wide line to fit; the example reel goes down to about 94 px
            size = tx.get("size", 118)
            try:
                from PIL import ImageFont
                f = fonts.setdefault(size, ImageFont.truetype(font_path, size))
                for ln in tx["lines"]:
                    fit = int(size * SAFE_W / max(1.0, f.getlength(ln)))
                    if fit < min(size, 86):
                        W.append(f'{label}: line "{ln}" shrinks to about {fit} px to fit; shorten it or split it differently')
            except ImportError:
                pass
        # proof: the shot that shows what the title says is on screen while it is
        under = overlapping(cfg, tx["t"], tx["t"] + tx["d"])
        if "proof" not in tx:
            if story:
                E.append(f"{label}: no \"proof\" (index of the shot that shows what the title says)")
            else:
                no_proof += 1
        else:
            proofs = tx["proof"] if isinstance(tx["proof"], list) else [tx["proof"]]
            for p in proofs:
                if p not in under:
                    E.append(f"{label}: proof shot {p} is not on screen during the title "
                             f"({tx['t']:.2f} to {tx['t'] + tx['d']:.2f} s, shots {under})")
        if tx.get("when"):
            for i in under:
                sw = shots[i].get("when")
                if sw and not (str(sw).startswith(str(tx["when"])) or str(tx["when"]).startswith(str(sw))):
                    E.append(f"{label}: says {tx['when']} but shot {i} ({shot_files(shots[i])[0]}) is from {sw}")
        if re.search(r"\d", " ".join(tx["lines"])) and not tx.get("source") and not tx.get("proof_on_screen"):
            W.append(f"{label}: a number in a title needs \"source\" (where it comes from) or \"proof_on_screen\": true")
    if no_proof:
        W.append(f'{no_proof} titles have no "proof" (index of the shot that shows what the title says)')
    if i_titles > 2:
        W.append(f'{i_titles} titles start with "I"; the picture already says it is you, keep it to 2 at most')
    if texts and not texts[-1].get("hold_end"):
        W.append("the last title has no hold_end, so the end card fades before the loop")

    # ---------- hook ----------
    hook = [s for s in shots if s["t"] < 1.0 - 1e-6]
    if len(hook) < 6:
        W.append(f"hook has {len(hook)} flash shots before 1.0 s; the proven hook has 8")
    hw = {str(s.get("when"))[:7] for s in hook if s.get("when")}
    hp = {s.get("where") for s in hook if s.get("where")}
    names = [n for s in hook for n in shot_files(s)]
    years = {file_year(n) for n in names} - {None}
    nums = [img_number(n) for n in names if img_number(n)]
    if kind in ("HOOK", "PEOPLE"):
        if len(hw) > 1 or len(hp) > 1:
            E.append(f"hook mixes trips: when {sorted(hw)}, where {sorted(hp)}; HOOK and PEOPLE hooks come from one day")
        elif not hw and (len(years) > 1 or (nums and max(nums) - min(nums) > 400) or (years and nums)):
            E.append(f"hook file names point to more than one trip (years {sorted(years)}, numbers {min(nums or [0])} "
                     f"to {max(nums or [0])}); annotate when/where or pick the flash shots from one day")
    # ---------- one place ----------
    if kind in ("HOOK", "PEOPLE"):
        places = {s.get("where") for s in shots if s.get("where") and not s.get("contrast")}
        if len(places) > 1:
            W.append(f"{kind} reel shows {len(places)} places {sorted(places)}; it works when it stays in one")
        n_contrast = sum(1 for s in shots if s.get("contrast"))
        if n_contrast > 2:
            E.append(f"{n_contrast} contrast shots; 2 at most, or switch to THEN_NOW")

    # ---------- people ----------
    if any("who" in s for s in shots):
        for i, s in enumerate(shots):
            if "who" in s and s["who"] not in WHO:
                E.append(f'shot {i}: "who" is {s["who"]!r}; use others, me, both or none')
        alone = sum(s["d"] for s in shots if s.get("who") == "me")
        if alone / dur > 0.15:
            E.append(f"you alone on screen {alone:.1f} s = {alone / dur:.0%}; the limit is 15 percent")
        for a, b in zip(shots, shots[1:]):
            if a.get("who") == "me" and b.get("who") == "me":
                E.append(f"two you-alone shots in a row at {a['t']:.2f} and {b['t']:.2f} s; put others between them")
        talk = [round(s["t"], 2) for s in shots if "talk" in str(s.get("shows", "")).lower()]
        if talk:
            W.append(f"talking-head shots at {talk} s: lips move with no voice under music; use them only if the moment is visual")
        missing = sum(1 for s in shots if "who" not in s)
        if missing:
            (E if story else W).append(f'{missing} shots have no "who"')
    elif story:
        E.append('shots carry no "who"/"when"/"where"; annotate every shot (SKILL.md, the cut JSON)')
    else:
        W.append('shots carry no "who"/"when"/"where"; the people and date checks were skipped')

    # ---------- reuse and loop ----------
    by_text = {}
    for k, tx in enumerate(texts):
        for i in overlapping(cfg, tx["t"], tx["t"] + tx["d"]):
            for n in shot_files(shots[i]):
                by_text.setdefault(n, set()).add((k, tx.get("kicker", ""), tx.get("when", "")))
    for n, ks in by_text.items():  # a range kicker ("2025 TO 2026") on the opener or end card spans everything
        whens = {w for _, _, w in ks if w}
        kicks = {re.sub(r"\D", "", kk) for _, kk, _ in ks if re.search(r"\d", kk) and " TO " not in kk.upper()}
        if len(whens) > 1 or len(kicks) > 1:
            E.append(f"{n} sits under titles with different dates {sorted(whens | kicks)}; one clip cannot prove two moments")
    if kind in ("HOOK", "PEOPLE") and shots:
        first = {n for s in shots if s["t"] < 2.0 for n in shot_files(s)}
        if not set(shot_files(shots[-1])) & first:
            W.append("the last shot is not a clip from the first 2 s, so the reel does not loop")
    return E, W


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    bad = 0
    for p in sys.argv[1:]:
        E, W = check(p)
        print(f"\n{Path(p).name}: {len(E)} errors, {len(W)} warnings")
        for line in E:
            print("  ERROR  ", line)
        for line in W:
            print("  warning", line)
        bad += bool(E)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
