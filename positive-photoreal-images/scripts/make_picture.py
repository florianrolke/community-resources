"""Make one picture from a prompt file with your own API key. Optional: you can also paste the prompt into a chat app.

    python scripts/make_picture.py prompts/my-prompt.txt                     shows the plan, sends nothing, costs nothing
    python scripts/make_picture.py prompts/my-prompt.txt --send              makes the picture (this costs money)
    python scripts/make_picture.py prompts/my-prompt.txt --refs refs/lobby.jpg refs/garden.jpg --send
    python scripts/make_picture.py prompts/my-prompt.txt --provider gemini --shape tall --send

Keys are read from the environment only: OPENAI_API_KEY or GEMINI_API_KEY. They are never printed or saved.
Pictures go to pictures/<prompt name>-1.png, -2.png and so on. An existing file is never overwritten.
Reference photos are uploaded to the provider you choose, so only use photos you are allowed to share.

Needs Python 3.9 or newer and nothing else. The request formats follow the public documentation of both providers as
of December 23, 2026. Model names change: --model takes the current one.
"""
import argparse
import base64
import json
import mimetypes
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request
import uuid

MODELS = {"openai": "gpt-image-2.6-sunburst", "gemini": "gemini-nano-banana-3"}
KEYS = {"openai": "OPENAI_API_KEY", "gemini": "GEMINI_API_KEY"}
PRICES = {"openai": "https://developers.openai.com/api/docs/guides/image-generation",
          "gemini": "https://aistudio.google.com/docs/pricing"}
SHAPES = {  # name: (OpenAI size, Gemini aspect ratio)
    "wide": ("2048x1152", "16:9"),
    "tall": ("1152x2048", "9:16"),
    "feed": ("1280x1600", "4:5"),
    "square": ("1536x1536", "1:1"),
}


def call(url, body, headers):
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=600) as answer:
            return json.loads(answer.read())
    except urllib.error.HTTPError as error:
        sys.exit(f"The provider refused the request ({error.code}). Its message:\n{error.read().decode('utf-8', 'replace')[:1500]}")
    except urllib.error.URLError as error:
        sys.exit(f"No connection to the provider: {error.reason}")


def mime(path):
    return mimetypes.guess_type(path.name)[0] or "image/png"


def openai(prompt, refs, shape, model, quality, key):
    fields = {"model": model, "prompt": prompt, "size": SHAPES[shape][0], "quality": quality}
    auth = {"Authorization": "Bearer " + key}
    if not refs:
        answer = call("https://api.openai.com/v1/images/generations", json.dumps(fields).encode(),
                      {**auth, "Content-Type": "application/json"})
    else:  # pictures with reference photos go to the edits address as a form
        mark = uuid.uuid4().hex
        parts = [f'--{mark}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items()]
        for number, ref in enumerate(refs, 1):
            parts.append(f'--{mark}\r\nContent-Disposition: form-data; name="image[]"; filename="reference-{number}{ref.suffix}"\r\n'
                         f"Content-Type: {mime(ref)}\r\n\r\n".encode() + ref.read_bytes() + b"\r\n")
        parts.append(f"--{mark}--\r\n".encode())
        answer = call("https://api.openai.com/v1/images/edits", b"".join(parts),
                      {**auth, "Content-Type": "multipart/form-data; boundary=" + mark})
    return base64.b64decode(answer["data"][0]["b64_json"])


def gemini(prompt, refs, shape, model, quality, key):
    parts = [{"type": "text", "text": prompt}]
    parts += [{"type": "image", "mime_type": mime(r), "data": base64.b64encode(r.read_bytes()).decode()} for r in refs]
    body = {"model": model, "input": parts,
            "response_format": {"type": "image", "mime_type": "image/png", "aspect_ratio": SHAPES[shape][1], "image_size": "2K"}}
    answer = call("https://generativelanguage.googleapis.com/v1beta/interactions", json.dumps(body).encode(),
                  {"x-goog-api-key": key, "Content-Type": "application/json", "Api-Revision": "2026-05-20"})
    found = [block["data"] for step in answer.get("steps", []) if step.get("type") == "model_output"
             for block in step.get("content", []) if block.get("type") == "image" and block.get("data")]
    if not found:
        sys.exit("The provider answered without a picture:\n" + json.dumps(answer)[:1500])
    return base64.b64decode(found[-1])


def save(data, folder, name):
    folder.mkdir(parents=True, exist_ok=True)
    ending = ".jpg" if data[:2] == b"\xff\xd8" else ".webp" if data[8:12] == b"WEBP" else ".png"
    number = 1
    while True:
        target = folder / f"{name}-{number}{ending}"
        try:
            with open(target, "xb") as file:  # "x" fails when the file exists, so nothing is overwritten
                file.write(data)
            return target
        except FileExistsError:
            number += 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt", help="text file that holds only the prompt")
    ap.add_argument("--provider", choices=sorted(MODELS), default="openai")
    ap.add_argument("--model", help="another model of the same provider")
    ap.add_argument("--shape", choices=list(SHAPES), default="wide", help="wide 16:9, tall 9:16, feed 4:5, square 1:1")
    ap.add_argument("--quality", choices=["low", "medium", "high"], default="high", help="OpenAI only")
    ap.add_argument("--refs", nargs="*", default=[], help="reference photos, in the order the prompt names them")
    ap.add_argument("--out", default="pictures", help="folder for the results")
    ap.add_argument("--send", action="store_true", help="really make the picture; this costs money")
    a = ap.parse_args()

    source = pathlib.Path(a.prompt)
    refs = [pathlib.Path(r) for r in a.refs]
    for path in [source, *refs]:
        if not path.is_file():
            sys.exit(f"File not found: {path}")
    prompt = source.read_text(encoding="utf-8-sig").strip()
    if not prompt:
        sys.exit("The prompt file is empty.")
    empty = sorted(set(re.findall(r"\{[A-Z][A-Z0-9 ,_-]*\}", prompt)))
    if empty:
        sys.exit("Fill in these slots first: " + ", ".join(empty))

    model, key = a.model or MODELS[a.provider], os.environ.get(KEYS[a.provider], "").strip()
    size = SHAPES[a.shape][0] if a.provider == "openai" else SHAPES[a.shape][1] + " at 2K"
    print(f"Provider:   {a.provider}, model {model}\nShape:      {a.shape} ({size})\nReferences: {', '.join(map(str, refs)) or 'none'}"
          f"\nPrompt:     {len(prompt.split())} words from {source}\nPrices:     {PRICES[a.provider]}")
    if not a.send:
        print(f"Key:        {'found' if key else KEYS[a.provider] + ' is not set yet'}\n\nNothing was sent. Add --send to make one picture.")
        return
    if not key:
        sys.exit(f"Set {KEYS[a.provider]} in your environment first.")
    print("\nMaking the picture. This can take a few minutes.", flush=True)
    data = {"openai": openai, "gemini": gemini}[a.provider](prompt, refs, a.shape, model, a.quality, key)
    print(f"Saved: {save(data, pathlib.Path(a.out), source.stem)}\nNow check it at full size with the checklist.")


if __name__ == "__main__":
    main()
