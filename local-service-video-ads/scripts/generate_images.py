"""Generate the story shots with the image model of your choice, every person identity-locked to one reference.

    python -X utf8 scripts/generate_images.py <project>/prompts.json --provider openai --dry-run   (shows, sends nothing)
    python -X utf8 scripts/generate_images.py <project>/prompts.json --provider openai --cast-seeds   (cast references)
    python -X utf8 scripts/generate_images.py <project>/prompts.json --provider openai                (every shot)
    python -X utf8 scripts/generate_images.py <project>/prompts.json --provider gemini --only s05 s09
    python -X utf8 scripts/generate_images.py <project>/prompts.json --provider replicate
    python -X utf8 scripts/generate_images.py <project>/prompts.json --provider file                  (your own pictures)

Keys: OPENAI_API_KEY, GEMINI_API_KEY or REPLICATE_API_TOKEN (environment or .env). Any MCP image tool works too:
generate there and save each picture as <project>/gen/<name>.png; prep_assets.py takes it from there.

prompts.json:
  {"style": "<appended to every prompt>",
   "cast": {"lead": {"describe": "a polished Latina owner, early fifties, ...", "seed_prompt": "...",
                     "ref": "gen/lead-seed.png"}},
   "shots": [{"name": "s05", "cast": ["lead"], "prompt": "Scene: ...", "refs": [], "size": "1024x1536"}, ...]}

Identity lock: an item with "cast": ["lead"] gets the IDENTITY text below in front of its prompt and the cast
member's "ref" picture as a reference. Workflow: --cast-seeds generates each cast member's reference portrait from
"seed_prompt"; look at them at full size, pick one, put its path in "ref"; then generate the shots.

Pictures go to <project>/gen/<name>.png with a sidecar <name>.json (prompt, model, provider, references, time). An
existing file is never overwritten: a retake gets -2, -3 ... so every round stays available.

Every generation costs money on the paid providers. Run --dry-run first and agree the number of pictures with the
person paying. Request formats follow the providers' public API documentation; if a provider changes its API, only
its small function needs updating. --model picks another model of the same provider.
"""
import argparse
import base64
import datetime
import json
import mimetypes
import pathlib
import shutil
import sys
import time
import urllib.request
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as C  # noqa: E402

DEFAULT_MODELS = {"openai": "gpt-image-1", "gemini": "gemini-2.5-flash-image", "replicate": "black-forest-labs/flux-1.1-pro",
                  "replicate-refs": "black-forest-labs/flux-kontext-pro"}

IDENTITY = ("The reference image shows {who}. Keep this exact person: the same face, hair, age, build, skin and "
            "features. Change only the pose, expression, framing, wardrobe and location as described below. There is "
            "exactly one of {pron} in the image. {describe}\n\n")

STYLE = ("Style: a photorealistic cinematic film still for a premium advertisement aimed at business owners. Shot on "
         "a full-frame cinema camera with a 50 mm lens, natural motivated light, shallow depth of field, gentle film "
         "grain, true-to-life skin texture with fine pores, no plastic retouched look, realistic hands with five "
         "fingers each, natural body proportions. Muted, elegant color grade with warm highlights. Vertical 9:16 frame. "
         "No text, no captions, no logos, no watermark.")


def post(url, body, headers, dry, label):
    if dry:
        shown = body if isinstance(body, dict) else f"<multipart, {len(body)} bytes>"
        print(json.dumps({"would_send": label, "url": url, "body": shown}, default=str)[:1800])
        return None
    data = json.dumps(body).encode() if isinstance(body, dict) else body
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def b64file(p):
    return base64.b64encode(pathlib.Path(p).read_bytes()).decode()


def openai(item, model, dry, key):
    size = item.get("size", "1024x1536")
    if not item.get("refs"):
        r = post("https://api.openai.com/v1/images/generations",
                 {"model": model, "prompt": item["prompt"], "size": size, "n": 1},
                 {"Authorization": "Bearer " + key, "Content-Type": "application/json"}, dry, item["name"])
    else:  # reference pictures go to the edits endpoint as multipart form data
        boundary = uuid.uuid4().hex
        parts = []
        for k, v in (("model", model), ("prompt", item["prompt"]), ("size", size)):
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        for ref in item["refs"]:
            mime = mimetypes.guess_type(ref)[0] or "image/png"
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="image[]"; filename="{pathlib.Path(ref).name}"\r\n'
                         f'Content-Type: {mime}\r\n\r\n'.encode() + (b"" if dry else pathlib.Path(ref).read_bytes()) + b"\r\n")
        body = b"".join(parts) + f"--{boundary}--\r\n".encode()
        r = post("https://api.openai.com/v1/images/edits", body,
                 {"Authorization": "Bearer " + key, "Content-Type": "multipart/form-data; boundary=" + boundary}, dry, item["name"])
    return None if r is None else base64.b64decode(r["data"][0]["b64_json"])


def gemini(item, model, dry, key):
    parts = [{"text": item["prompt"]}]
    for ref in item.get("refs", []):
        parts.append({"inline_data": {"mime_type": mimetypes.guess_type(ref)[0] or "image/png",
                                      "data": "<base64>" if dry else b64file(ref)}})
    cfg = {"responseModalities": ["TEXT", "IMAGE"]}
    if item.get("aspect_ratio", "9:16"):
        cfg["imageConfig"] = {"aspectRatio": item.get("aspect_ratio", "9:16")}
    r = post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
             {"contents": [{"parts": parts}], "generationConfig": cfg},
             {"x-goog-api-key": key, "Content-Type": "application/json"}, dry, item["name"])
    if r is None:
        return None
    for part in r["candidates"][0]["content"]["parts"]:
        blob = part.get("inlineData") or part.get("inline_data")
        if blob:
            return base64.b64decode(blob["data"])
    raise RuntimeError("no picture in the answer: " + json.dumps(r)[:400])


def replicate(item, model, dry, key):
    inp = {"prompt": item["prompt"], "aspect_ratio": item.get("aspect_ratio", "9:16"), "output_format": "png"}
    if item.get("refs"):  # flux-kontext style models take one input image; data URIs are accepted
        ref = item["refs"][0]
        inp["input_image"] = "<data uri>" if dry else f"data:{mimetypes.guess_type(ref)[0] or 'image/png'};base64,{b64file(ref)}"
    headers = {"Authorization": "Bearer " + key, "Content-Type": "application/json", "Prefer": "wait"}
    r = post(f"https://api.replicate.com/v1/models/{model}/predictions", {"input": inp}, headers, dry, item["name"])
    if r is None:
        return None
    poll = r.get("urls", {}).get("get", "")
    assert poll.startswith("https://api.replicate.com/"), "unexpected status address; the key is only sent to api.replicate.com"
    while r.get("status") not in ("succeeded", "failed", "canceled"):
        time.sleep(3)
        with urllib.request.urlopen(urllib.request.Request(poll, headers=headers), timeout=60) as resp:
            r = json.loads(resp.read())
    assert r["status"] == "succeeded", r.get("error")
    out = r["output"][0] if isinstance(r["output"], list) else r["output"]
    with urllib.request.urlopen(out, timeout=120) as resp:
        return resp.read()


KEYS = {"openai": "OPENAI_API_KEY", "gemini": "GEMINI_API_KEY", "replicate": "REPLICATE_API_TOKEN"}


def save(data, out, name, meta):
    out.mkdir(parents=True, exist_ok=True)
    target, n = out / f"{name}.png", 2
    while target.exists():
        target, n = out / f"{name}-{n}.png", n + 1
    target.write_bytes(data)
    target.with_suffix(".json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return target


def build_items(spec, base, cast_seeds):
    style = spec.get("style", STYLE)
    cast = spec.get("cast", {})
    items = []
    if cast_seeds:
        for who, c in cast.items():
            items.append({"name": f"{who}-seed", "prompt": c["seed_prompt"] + "\n\n" + style, "refs": c.get("seed_refs", []),
                          "size": c.get("size", "1024x1536")})
        return items
    for s in spec["shots"]:
        it = dict(s)
        who_list = s.get("cast", [])
        refs = []
        lead = ""
        for i, who in enumerate(who_list, 1):
            c = cast[who]
            if not c.get("ref"):
                raise SystemExit(f"cast member '{who}' has no 'ref' yet: run --cast-seeds, pick a portrait, set its path")
            refs.append(c["ref"])
            text = IDENTITY.format(who=c.get("label", who), pron=c.get("pronoun", "them"), describe=c.get("describe", ""))
            if len(who_list) > 1:
                text = text.replace("The reference image shows", f"Reference image {i} shows", 1)
            lead += text
        refs += list(s.get("refs", []))
        w, h = (int(v) for v in s.get("size", "1024x1536").split("x"))
        st = style.replace("Vertical 9:16 frame.", "Wide horizontal frame.") if (w > h or s.get("aspect_ratio") == "16:9") else style
        it["prompt"] = lead + s["prompt"] + "\n\n" + st
        it["refs"] = [str((base / r).resolve()) for r in refs]
        items.append(it)
    return items


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompts")
    ap.add_argument("--provider", required=True, choices=["openai", "gemini", "replicate", "file"])
    ap.add_argument("--model")
    ap.add_argument("--out", help="output folder (default: gen/ next to prompts.json)")
    ap.add_argument("--only", nargs="*", help="names to generate (default: all)")
    ap.add_argument("--cast-seeds", action="store_true", help="generate the cast reference portraits only")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    pf = pathlib.Path(a.prompts).resolve()
    spec = json.loads(pf.read_text(encoding="utf-8"))
    out = pathlib.Path(a.out) if a.out else pf.parent / "gen"
    items = build_items(spec, pf.parent, a.cast_seeds)
    key = None
    if a.provider != "file":
        key = "" if a.dry_run else C.get_key(KEYS[a.provider], extra_dirs=[pf.parent])
    count = 0
    for item in items:
        if a.only and item["name"] not in a.only:
            continue
        if a.provider == "file":
            src = pf.parent / item["file"]
            target = out / f"{item['name']}{src.suffix.lower()}"
            if a.dry_run:
                print(json.dumps({"would_copy": str(src), "to": str(target)}))
                continue
            out.mkdir(parents=True, exist_ok=True)
            if target.exists():
                print(json.dumps({"name": item["name"], "kept": str(target)}))
                continue
            shutil.copy2(src, target)
            print(json.dumps({"name": item["name"], "saved": str(target)}))
            continue
        model = a.model or DEFAULT_MODELS["replicate-refs" if a.provider == "replicate" and item.get("refs") else a.provider]
        data = {"openai": openai, "gemini": gemini, "replicate": replicate}[a.provider](item, model, a.dry_run, key)
        count += 1
        if data is not None:
            meta = {"name": item["name"], "provider": a.provider, "model": model, "prompt": item["prompt"],
                    "refs": [pathlib.Path(r).name for r in item.get("refs", [])],
                    "generated_at": datetime.datetime.now().isoformat(timespec="seconds")}
            print(json.dumps({"name": item["name"], "model": model, "saved": str(save(data, out, item["name"], meta))}))
            sys.stdout.flush()
    if a.dry_run and a.provider != "file":
        print(f"{count} pictures would be generated with {a.provider} (nothing was sent)")


if __name__ == "__main__":
    main()
