"""Snapshot every overlay at the start, middle and end of its time on screen, to check that nothing touches a face.

  python -X utf8 scripts/snap_overlays.py <project> --print          list the overlay windows and the times only
  python -X utf8 scripts/snap_overlays.py <project>                  snapshots into <project>/snaps/<tag>/
  python -X utf8 scripts/snap_overlays.py <project> --grid 0.25      add a frame every 0.25 s across each window

Overlays: every caption (events CAPS) plus every entry of ad.json "overlays" ({"name", "in", "out"} anchors). Uses
`hyperframes snapshot --describe false --no-end --at ...` (--describe false: no vision API is called).

Then look at every frame yourself: no card, caption, title or label may touch any part of a face or head, at any
moment it is on screen, and cards keep at least 24 px from the captions. Move or shrink the element (or pick another
shot) and snapshot again until every frame is clean.
"""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--tag", default="overlays", type=C.safe_name)
    ap.add_argument("--grid", type=float, default=0.0)
    ap.add_argument("--print", action="store_true", dest="only_print")
    a = ap.parse_args()
    P = C.Project(a.project)
    ad, EV = P.ad(), P.events()
    SH = {s[0]: s[1] for s in EV["SHOTS"]}
    T = {"duration": EV["D"], "lines": [{"n": int(k), "start": v, "end": EV["e"][k]} for k, v in EV["s"].items()]}
    res = C.Anchors(T, EV["w"], SH, EV)
    wins = [(f"caption '{c['tx']}'", c["a"], c["b"]) for c in EV.get("CAPS", [])]
    for o in ad.get("overlays", []):
        try:
            wins.append((o["name"], res(o["in"]), res(o["out"])))
        except KeyError as e:
            print(f"  skipped overlay {o['name']}: {e} is not in events.json")
    times = set()
    for name, t0, t1 in wins:
        t0, t1 = max(0.0, t0), min(EV["D"] - 0.02, t1)
        pts = [t0 + 0.05, (t0 + t1) / 2, t1 - 0.05]
        if a.grid:
            k = t0
            while k < t1:
                pts.append(k)
                k += a.grid
        pts = sorted({round(p, 2) for p in pts if t0 <= p <= t1})
        times.update(pts)
        print(f"  {t0:6.2f} - {t1:6.2f}  {name}")
    at = ",".join(f"{x:.2f}" for x in sorted(times))
    out = P.root / "snaps" / a.tag
    rel = os.path.relpath(out, P.page)
    cmd = f"{C.hyperframes_cmd()} snapshot --describe false --no-end --at {at} --output \"{rel}\""
    print(f"{len(times)} frames")
    if a.only_print:
        print(cmd)
        return
    out.parent.mkdir(exist_ok=True)
    C.run_shell(cmd, P.page)
    print(f"-> {out}  (look at every frame: faces and heads clear, cards 24 px or more from captions)")


if __name__ == "__main__":
    main()
