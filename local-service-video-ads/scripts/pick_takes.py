"""Copy the chosen take of every line into <project>/voice/NN.wav (with its receipt and where it came from).

  python -X utf8 scripts/pick_takes.py <project>                   the ranker's picks (takes-ranking.json)
  python -X utf8 scripts/pick_takes.py <project> --pick 4=b 9=d    override some lines (you listened and disagree)
  python -X utf8 scripts/pick_takes.py <project> --out voice-v2    a new voice folder (an existing one is kept)

Never overwrites: a line that already has a file in the voice folder is skipped. To change a pick, write a new folder
with --out and assemble from it (assemble.py --voice-dir voice-v2).
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--pick", nargs="*", default=[], help="line=take, e.g. 4=b")
    ap.add_argument("--out", default="voice")
    a = ap.parse_args()
    P = C.Project(a.project)
    ad = P.ad()
    rank_p = P.root / "takes-ranking.json"
    ranking = C.load_json(rank_p) if rank_p.exists() else {}
    chosen = {int(k): v.get("pick") for k, v in ranking.items()}
    for item in a.pick:
        n, k = item.split("=")
        chosen[int(n)] = k
    out = P.root / a.out
    out.mkdir(exist_ok=True)
    missing = []
    for line in ad["lines"]:
        n = int(line["n"])
        k = chosen.get(n)
        if not k:
            missing.append(n)
            continue
        src = P.takes / k / f"{n:02d}.wav"
        dst = out / f"{n:02d}.wav"
        if dst.exists():
            print(f"{n:02d} exists in {a.out}, kept")
            continue
        rec = json.loads(src.with_suffix(".json").read_text(encoding="utf-8"))
        assert rec["status"] == "complete", f"{src} has no complete receipt"
        if rec["text"] != line["text"]:
            print(f"  NOTE line {n}: take {k} says '{rec['text']}', ad.json says '{line['text']}'")
        shutil.copy2(src, dst)
        info = ranking.get(str(n), {}).get(k, {})
        rec["picked_from"] = f"takes/{k}/{n:02d}.wav"
        rec["pitch_range_st"] = info.get("st_range")
        dst.with_suffix(".json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
        print(f"{n:02d} <- take {k}" + (f" ({info['st_range']} st)" if info else "") + f": {rec['text']}")
    if missing:
        print(f"no pick for lines {missing}: rank the takes, voice more takes, or pass --pick n=take")


if __name__ == "__main__":
    main()
