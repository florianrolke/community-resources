"""Generate the stills from their prompt files with any OpenAI-compatible images endpoint and your own key.

  python -X utf8 scripts/generate_stills.py <reel> --dry-run            list what would be made, in order (no call, no cost)
  python -X utf8 scripts/generate_stills.py <reel> ref-son ref-dad      make these stills (reference portraits first)
  python -X utf8 scripts/generate_stills.py <reel> all                  make every still that has no file yet
  python -X utf8 scripts/generate_stills.py <reel> d02 --retake         a new take of d02 under a new name (d02-v2.png)

The stills are made in an order that puts every reference picture before the stills that use it. The dry run prints
that order, how many reference pictures each call sends, and the totals (some services charge more for a call with
reference pictures). A retake never replaces the old file: d02-v2.png is used from then on (the newest take wins);
to go back, set "use": "d02.png" on that still in reel.json.

Settings (in .env or your environment):
  IMAGE_API_KEY    your key for the image service (required for a real call)
  IMAGE_API_BASE   default https://api.openai.com/v1 (any service that speaks the same images API)
  IMAGE_MODEL      default gpt-image-1
  IMAGE_SIZE       default 1024x1536 (portrait); every picture is later cropped to 9:16 by build_page.py

Stills come from reel.json "stills": [{"id": "d01", "prompt": "prompts/d01.txt", "refs": ["ref-son", "ref-dad"]}].
A still with refs is sent to the edits endpoint with those pictures attached (this is what keeps the same people in
every scene); a still without refs goes to the generations endpoint. Generate the reference portraits first, check them
at full size, then the scenes.

Manual route (any image tool, no key needed here): paste each prompt file into the tool you like, attach the
reference portraits it names, and save the result as <reel>/stills/<id>.png (or .jpg). Every script after this one
only looks at those files.

Safety, for reel folders that came from someone else: a prompt must be a .txt file and a picture (refs, "use") a .png,
.jpg, .jpeg or .webp file, inside the kit or the reel folder, so a shared reel.json cannot make this script send another
file of yours to the image service. IMAGE_API_BASE must be https:// (or http://localhost / http://127.0.0.1 for a server
on this computer); a redirect is refused, so the key goes to that address only; a returned picture address must be
https://.
"""
import base64
import json
import sys
import time
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OPENER, Reel, check_base, cli, env, next_free  # noqa: E402


def find(R, sid, use=None):
    return R.still_file(sid, use)


def multipart(fields, files):
    b = uuid.uuid4().hex
    out = bytearray()
    for k, v in fields.items():
        out += f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
    for k, p in files:
        ct = "image/png" if p.suffix.lower() == ".png" else ("image/webp" if p.suffix.lower() == ".webp" else "image/jpeg")
        out += f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"; filename=\"{p.name}\"\r\nContent-Type: {ct}\r\n\r\n".encode()
        out += p.read_bytes() + b"\r\n"
    out += f"--{b}--\r\n".encode()
    return bytes(out), f"multipart/form-data; boundary={b}"


def call(base, key, model, size, prompt, refs):
    auth = {"Authorization": "bearer".capitalize() + " " + key}         # the standard HTTP authorization scheme
    if refs:
        body, ct = multipart({"model": model, "prompt": prompt, "size": size, "n": "1"}, [("image[]", r) for r in refs])
        req = urllib.request.Request(base.rstrip("/") + "/images/edits", data=body, method="POST", headers={**auth, "Content-Type": ct})
    else:
        req = urllib.request.Request(base.rstrip("/") + "/images/generations", method="POST",
                                     data=json.dumps({"model": model, "prompt": prompt, "size": size, "n": 1}).encode(),
                                     headers={**auth, "Content-Type": "application/json"})
    with OPENER.open(req, timeout=600) as r:            # no redirects: the key goes to this address only
        data = json.loads(r.read())
    item = data["data"][0]
    if item.get("b64_json"):
        return base64.b64decode(item["b64_json"])
    url = str(item.get("url", ""))
    if not url.startswith("https://"):
        raise SystemExit(f"the image service returned a picture address that is not https://: {url[:80]}")
    with OPENER.open(url, timeout=300) as r:
        return r.read()


def main():
    args, opt = cli(__doc__, flags=("--dry-run", "--retake"), npos=(1, 999))
    dry, retake = bool(opt.get("--dry-run")), bool(opt.get("--retake"))
    if len(args) < 2 and not dry:
        print(__doc__)
        sys.exit(2)
    R = Reel(args[0])
    stills = {s["id"]: s for s in R.data().get("stills", [])}
    want = list(stills) if (len(args) < 2 or args[1] == "all") else args[1:]
    order = []                                   # reference pictures before the stills that use them

    def visit(sid, seen=()):
        if sid in order or sid not in stills or sid in seen:
            return
        for r in stills[sid].get("refs", []):
            if r in want:
                visit(r, seen + (sid,))
        order.append(sid)
    for sid in want:
        if sid not in stills:
            raise SystemExit(f"'{sid}' is not in reel.json stills")
        visit(sid)
    want = order
    base = check_base(env("IMAGE_API_BASE", "https://api.openai.com/v1"), "IMAGE_API_BASE")
    model, size = env("IMAGE_MODEL", "gpt-image-1"), env("IMAGE_SIZE", "1024x1536")
    key = None if dry else env("IMAGE_API_KEY", required=True)
    R.stills.mkdir(exist_ok=True)
    todo, with_refs, planned = 0, 0, set()
    for sid in want:
        s = stills[sid]
        have = find(R, sid, s.get("use"))
        if have and not retake:
            print(f"{sid}: {have.name} exists, skipped (use --retake for a new take)")
            continue
        refs = [find(R, r, stills.get(r, {}).get("use")) for r in s.get("refs", [])]
        missing = [r for r, p in zip(s.get("refs", []), refs) if p is None and not (dry and r in planned)]
        if missing:
            print(f"{sid}: needs the reference picture(s) {', '.join(missing)} first")
            continue
        prompt = R.prompt_file(s).read_text(encoding="utf-8")
        todo += 1
        with_refs += bool(s.get("refs"))
        planned.add(sid)
        if dry:
            print(f"{todo:>2}. {sid}: would call {'edits' if s.get('refs') else 'generations'} with {len(s.get('refs', []))} reference "
                  f"picture(s) ({', '.join(s.get('refs', [])) or 'none'}), {len(prompt)} characters of prompt")
            continue
        dst = next_free(R.stills / f"{sid}.png") if retake else R.stills / f"{sid}.png"
        print(f"{sid}: generating ...", flush=True)
        dst.write_bytes(call(base, key, model, size, prompt, refs))
        print(f"{sid}: saved {dst.name}")
        time.sleep(1)
    print(f"{todo} still(s) {'to make' if dry else 'made'} with {model} at {size}: {with_refs} with reference pictures, "
          f"{todo - with_refs} without. Check every one at full size: hands, faces, text, no stray people.")
    if retake and not dry and todo:
        print("the new takes are used from now on (newest wins); set \"use\" on a still in reel.json to go back")


if __name__ == "__main__":
    main()
