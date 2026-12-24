#!/usr/bin/env python3
"""
Build the contact binder: one HTML file with a card for every person.

The file holds everything: the photo, the people and the messages. Open it with
a double click, print it, or send it to one person. Nothing to install.

    python -X utf8 -m scripts.build_binder --config examples/binder.example.json --output dist/binder.html

Each card shows the name, role and company, why this person is on the list, the
first message and a status. The CSV columns are explained in docs/configuring.md.

For very long lists there is scripts/build_event_binder.py. It uses the same
config and makes tables instead of cards.
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import re
from datetime import date
from pathlib import Path

from scripts.common import read_csv, slugify

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "binder.html"
MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}


def esc(value) -> str:
    return html.escape(str(value or ""), quote=True)


def clean(row: dict, name: str) -> str:
    return (row.get(name) or "").strip()


def fill(text: str, values: dict) -> str:
    """Replace {first}, {company} and so on. Unknown words in braces stay as they are."""
    return re.sub(r"\{(\w+)\}", lambda m: str(values.get(m.group(1), m.group(0))), text or "")


def initials(name: str) -> str:
    parts = [p for p in re.split(r"[\s\-]+", re.sub(r",.*$", "", name)) if p]
    return "".join(p[0] for p in ([parts[0], parts[-1]] if len(parts) > 1 else parts)).upper()


def make_person(number: int, section: dict, row: dict, cfg: dict) -> dict:
    name = clean(row, "person_name")
    sender = cfg.get("sender", {})
    values = {
        "first": name.split()[0], "name": name, "title": clean(row, "title"),
        "company": clean(row, "organization"), "event": cfg.get("title", ""),
        "dates": cfg.get("event_dates", ""), "city": cfg.get("city", ""),
        "sender": sender.get("name", ""), "signature": sender.get("signature", ""),
    }
    pitches = cfg.get("pitches", {})
    pitch = pitches.get(section.get("pitch") or "default") or pitches.get("default") or {}
    return {
        "id": f"{section['id']}-{slugify(name)}-{slugify(clean(row, 'organization'))}-{number}",
        "name": name, "initials": initials(name), "title": values["title"], "org": values["company"],
        "role": clean(row, "role_type").capitalize(), "email": clean(row, "email"),
        "linkedin": clean(row, "linkedin_url"), "website": clean(row, "website"),
        "confidence": clean(row, "confidence").lower(),
        "why": fill(clean(row, "why") or section.get("why", ""), values),
        "subject": fill(clean(row, "subject") or pitch.get("subject", ""), values),
        "message": fill(clean(row, "message") or pitch.get("body", ""), values),
        "status": clean(row, "status") or "Not contacted",
    }


def load_lists(cfg: dict) -> list[dict]:
    lists = []
    for section in cfg["sections"]:
        path = Path(section["csv"])
        if not path.exists():
            print(f"  skipped {section['id']}: {path} not found")
            continue
        people, companies = [], []
        for number, row in enumerate(read_csv(path), 1):
            if clean(row, "person_name"):
                people.append(make_person(number, section, row, cfg))
            elif clean(row, "organization"):
                companies.append({"org": clean(row, "organization"), "role": clean(row, "role_type").capitalize(),
                                  "website": clean(row, "website"), "confidence": clean(row, "confidence").lower()})
        if not people and not companies:
            print(f"  skipped {section['id']}: no rows")
            continue
        print(f"  {section['id']}: {len(people)} people, {len(companies)} companies")
        lists.append({"id": section["id"], "label": section["label"], "blurb": section.get("blurb", ""),
                      "people": people, "companies": companies})
    return lists


def photo_style(cfg: dict) -> str:
    source = cfg.get("hero_image", "")
    if not source:
        return ""
    path = Path(source)
    if not path.exists() or path.suffix.lower() not in MIME:
        print(f"  WARNING: cover photo {source} not found (or not a JPG, PNG or WebP). The cover stays plain navy.")
        return ""
    if path.stat().st_size > 1_500_000:
        print("  Note: the cover photo is larger than 1.5 MB. A width of 2000 pixels is enough.")
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"style=\"background-image:url('data:{MIME[path.suffix.lower()]};base64,{data}')\""


def build(cfg: dict) -> str:
    lists = load_lists(cfg)
    if not lists:
        raise SystemExit("No list has any rows. Check the csv paths in your config.")
    people = [p for group in lists for p in group["people"]]
    companies = {p["org"].lower() for p in people if p["org"]} | {c["org"].lower() for g in lists for c in g["companies"]}
    numbers = [(len(people), "people"), (len(companies), "companies"),
               (sum(p["confidence"] == "confirmed" for p in people), "confirmed"),
               (sum(bool(p["email"]) for p in people), "with an email"),
               (sum(bool(p["linkedin"]) for p in people), "with LinkedIn")]
    tiles = "".join(f'<div class="tile"><b>{n}</b><span>{esc(label)}</span></div>' for n, label in numbers if n)
    where = ", ".join(x for x in (cfg.get("event_dates"), cfg.get("venue"), cfg.get("city")) if x)
    today = date.today()
    footer = f"Built {today:%B} {today.day}, {today.year}" + (f" for {cfg['owner']}" if cfg.get("owner") else "")
    data = {"key": slugify(cfg["title"]), "lists": lists}
    parts = {
        "TITLE": esc(cfg["title"]),
        "COVER_TITLE": "<br>".join(esc(line) for line in re.split(r"<br\s*/?>", cfg.get("splash_title") or cfg["title"])),
        "SUBTITLE": esc(cfg.get("subtitle", "Private contact binder")),
        "WHERE": esc(where), "COVER_TEXT": esc(cfg.get("splash_sub") or cfg.get("intro", "")),
        "CREDIT": esc(cfg.get("hero_credit", "")), "TILES": tiles, "FOOTER": esc(footer),
        "HERO_STYLE": photo_style(cfg),
        # "<" is escaped so that text from a website can never close the script tag.
        "DATA": json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", " ").replace("\u2029", " "),
    }
    page = TEMPLATE.read_text(encoding="utf-8")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: parts[m.group(1)], page)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the contact binder as one HTML file")
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", default="dist/binder.html")
    args = parser.parse_args()
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8-sig"))
    page = build(cfg)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8")
    print(f"\nDone: {output} ({output.stat().st_size / 1024:.0f} KB). Open it with a double click.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
