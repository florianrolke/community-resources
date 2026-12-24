#!/usr/bin/env python3
"""
Turn a proposal (JSON) into a proposal page, and check it against your call notes.

    python -X utf8 scripts/build_proposal.py examples/proposal.json --notes examples/call-notes.md

What the check looks for:
  - every quote of the client is really in your notes, word for word
  - every amount of money was said on the call, or is listed under "calculated"
  - no placeholder such as [NAME] is left in the text

A problem stops the build. --draft builds anyway, so that you can look at the page.
Nothing to install, no key, nothing is sent.
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
MONEY = re.compile(r"[$€£]\s?\d[\d,.]*\d|[$€£]\s?\d")
NEEDED = ("title", "prepared_for", "you_said", "deliverables", "investment", "next_step", "signature")


# ---------------------------------------------------------------- the check

def flat(text: str) -> str:
    """Same text, whatever quotation marks, dashes, line breaks or list signs were used."""
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    text = re.sub(r"[\u2013\u2014]", "-", text)
    return re.sub(r"\s+", " ", re.sub(r"(?m)^\s*(>|[-*]\s)", " ", text)).strip().lower()


def amount(text: str) -> str:
    return re.sub(r"[\s,]", "", text).rstrip(".")


def all_text(value) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [t for v in value.values() for t in all_text(v)]
    if isinstance(value, list):
        return [t for v in value for t in all_text(v)]
    return []


def check(p: dict, notes: str | None) -> list[str]:
    problems = [f"Missing: {key}" for key in NEEDED if not p.get(key)]
    visible = {k: v for k, v in p.items() if k not in ("calculated", "header")}
    header = dict(p.get("header") or {})
    for technical in ("photo", "folder", "type"):
        header.pop(technical, None)
    texts = all_text(visible) + all_text(header)
    for text in texts:
        for found in re.findall(r"\[[^\]\n]{2,60}\]|\{\{?\w+\}?\}|\bTBD\b|\bXXX+\b|[$€£]X", text):
            problems.append(f"Placeholder left in the text: {found}")
    if notes is None:
        return problems
    known = flat(notes)
    for item in p.get("you_said", []):
        if flat(item.get("quote", "")).strip('"') not in known:
            problems.append(f"Not in your notes word for word: \"{item.get('quote', '')}\"")
    said = {amount(m) for m in MONEY.findall(notes)} | {amount(m) for m in p.get("calculated", {})}
    for found in sorted({amount(m) for text in texts for m in MONEY.findall(text)}):
        if found not in said:
            problems.append(f"This amount is not in your notes: {found}. If you calculated it, add it to \"calculated\".")
    return problems


# ---------------------------------------------------------------- the page

def esc(value) -> str:
    return html.escape(str(value or ""), quote=True)


def paragraphs(value, cls: str = "") -> str:
    items = value if isinstance(value, list) else [value]
    mark = f' class="{cls}"' if cls else ""
    return "".join(f"<p{mark}>{esc(x)}</p>" for x in items if x)


def section(title: str, body: str) -> str:
    return f'<section><header><h2>{esc(title)}</h2></header><div class="body">{body}</div></section>' if body else ""


def bullets(items) -> str:
    return '<ul class="list">' + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul>" if items else ""


def headline(tag: str, text: str, highlight: str) -> str:
    text, highlight = esc(text), esc(highlight)
    if highlight:
        text = text.replace(highlight, f"<em>{highlight}</em>", 1) if highlight in text else f"{text} <em>{highlight}</em>"
    return f"<{tag}>{text}</{tag}>"


def button_link(p: dict) -> str:
    step = p["next_step"]
    if step.get("link", "").startswith(("https://", "http://")):
        return step["link"]
    return f"mailto:{quote(step.get('email', ''), safe='@')}?subject={quote(step.get('subject', ''))}"


def hero(p: dict, base: Path, out: Path) -> tuple[str, str]:
    head = p.get("header") or {}
    kind = head.get("type", "plain")
    label = f'<p class="for">Proposal for {esc(p["prepared_for"])}{", " + esc(p["date"]) if p.get("date") else ""}</p>'
    buttons = (f'<div class="ctas"><a class="btn gold" href="#proposal">Read the proposal</a>'
               f'<a class="btn clear" href="{esc(button_link(p))}">{esc(p["next_step"].get("button", "Get in touch"))}</a></div>')
    first = (label + headline("h1", p["title"], p.get("highlight", ""))
             + (f'<p class="sub">{esc(p["subtitle"])}</p>' if p.get("subtitle") else "") + buttons)
    credit = f'<p class="credit">{esc(head["credit"])}</p>' if head.get("credit") else ""

    if kind == "photo":
        photo = base / head.get("photo", "")
        if not photo.is_file() or photo.suffix.lower() not in MIME:
            sys.exit(f"Header photo not found (JPG, PNG or WebP): {photo}")
        data = base64.b64encode(photo.read_bytes()).decode("ascii")
        picture = f'<img class="pic" alt="" src="data:{MIME[photo.suffix.lower()]};base64,{data}">'
        return (f'<header class="hero"><div class="stage">{picture}<div class="shade"></div>'
                f'<div class="inner">{first}</div>{credit}</div></header>'), ""

    if kind == "video":
        folder = (base / head.get("folder", "")).resolve()
        clip = folder / "ascent.mp4"
        stills = [folder / f"scene{i}.jpg" for i in range(1, 5)]
        missing = [f.name for f in [clip, *stills] if not f.is_file()]
        if missing:
            sys.exit(f"The video header needs {', '.join(missing)} in {folder}.\n"
                     "Make them with ../story-telling-header, or use its example folder.")
        target = out.parent / "header"
        target.mkdir(parents=True, exist_ok=True)
        for file in [clip, *stills]:
            shutil.copyfile(file, target / file.name)
        scenes = "".join(f'<img class="scene" alt="" src="header/{f.name}">' for f in stills)
        beats = [f'<div class="beat"><div class="inner">{first}<p class="hint">Scroll to go on</p></div></div>']
        for beat in head.get("scenes", [])[:3]:
            beats.append('<div class="beat"><div class="inner">' + headline("h2", beat.get("headline", ""), beat.get("highlight", ""))
                         + (f'<p class="sub">{esc(beat["text"])}</p>' if beat.get("text") else "") + "</div></div>")
        script = (ROOT / "templates" / "video-header.js").read_text(encoding="utf-8")
        return (f'<header class="hero video"><div class="stage">{scenes}<video muted playsinline preload="auto" data-src="header/ascent.mp4"></video>'
                f'<div class="shade"></div>{"".join(beats)}{credit}</div></header>'), f"<script>\n{script}</script>"

    return f'<header class="hero plain"><div class="stage"><div class="inner">{first}</div></div></header>', ""


def build(p: dict, base: Path, out: Path) -> str:
    top, script = hero(p, base, out)
    facts = "".join(f'<p><b>{esc(f["value"])}</b>{esc(f["label"])}</p>' for f in p.get("facts", []))

    quotes = "".join(f'<div class="quote"><blockquote>&ldquo;{esc(q["quote"])}&rdquo;</blockquote>{paragraphs(q.get("meaning"))}</div>'
                     for q in p.get("you_said", []))
    bars, compare = "", p.get("compare") or []
    if compare:
        top_value = max(float(c["value"]) for c in compare) or 1
        bars = '<div class="bars">' + "".join(
            f'<div class="bar{" good" if c.get("good") else ""}"><span>{esc(c["label"])}</span>'
            f'<div><i style="width:{float(c["value"]) / top_value * 82:.1f}%"></i><b>{esc(c["text"])}</b></div></div>' for c in compare) + "</div>"
    steps = "".join(f'<li><div><h3>{esc(s["name"])}</h3>{paragraphs(s["text"])}</div></li>' for s in p.get("steps", []))
    gets = "".join(f'<div class="get"><div><h3>{esc(d["name"])}</h3>{paragraphs(d["text"])}</div>'
                   + (f'<p class="so">{esc(d["so_that"])}</p>' if d.get("so_that") else "") + "</div>" for d in p.get("deliverables", []))
    plan = "".join(f'<div><time>{esc(t["when"])}</time><h3>{esc(t["what"])}</h3>{paragraphs(t.get("result"))}</div>' for t in p.get("timeline", []))
    money = p.get("investment") or {}
    prices = "".join(
        f'<div class="price{" main" if o.get("main") else ""}"><h3>{esc(o["name"])}</h3><p class="sum">{esc(o["price"])}</p>'
        f'<p class="per">{esc(o.get("per"))}</p>{bullets(o.get("includes"))}</div>' for o in money.get("options", []))

    sections = "".join([
        section(p.get("opening_title", "In short"), paragraphs(p.get("opening"), "lead")),
        section("What you told me", (f'<div class="quotes">{quotes}</div>' if quotes else "") + paragraphs(p.get("you_said_note"))),
        section("Why now", (paragraphs(p.get("why_now")) + bars) if p.get("why_now") or bars else ""),
        section("How it works", f'<ol class="steps">{steps}</ol>' if steps else ""),
        section("What you get", (f'<div class="gets">{gets}</div>' if gets else "") + paragraphs(p.get("not_included"))),
        section("The plan", f'<div class="plan">{plan}</div>' if plan else ""),
        section("What I need from you", bullets(p.get("your_part"))),
        section("Investment", paragraphs(money.get("intro")) + (f'<div class="prices">{prices}</div>' if prices else "") + paragraphs(money.get("note"))),
        section("If it does not work out", f'<div class="box">{paragraphs(p["fair_exit"])}</div>' if p.get("fair_exit") else ""),
        section("What success looks like", bullets(p.get("success")) + paragraphs(p.get("honest_note"))),
    ])
    step = p["next_step"]
    after = (f'<section class="next"><h2>{esc(step["title"])}</h2><p>{esc(step["text"])}</p>'
             f'<a class="btn gold" href="{esc(button_link(p))}">{esc(step.get("button", "Get in touch"))}</a></section>')
    sign = p["signature"]
    signature = "<br>".join(esc(x) for x in (sign.get("name"), sign.get("company"), sign.get("contact")) if x)
    ps = f'<section class="ps">{paragraphs(p.get("ps"))}<p class="sign">{signature}</p></section>'

    parts = {"PAGE_TITLE": esc(f'{p["title"]} {p.get("highlight", "")}'.strip()), "HERO": top,
             "FACTS": f'<div class="facts"><div>{facts}</div></div>' if facts else "",
             "SECTIONS": sections, "NEXT": after, "PS": ps, "SCRIPT": script,
             "FOOTER": esc(p.get("footer") or f'Prepared for {p["prepared_for"]} by {sign.get("name", "")}')}
    page = (ROOT / "templates" / "proposal.html").read_text(encoding="utf-8")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: parts[m.group(1)], page)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a proposal against the call notes and build the page")
    parser.add_argument("proposal", help="Your proposal.json")
    parser.add_argument("--notes", help="Your call notes or transcript (text or Markdown)")
    parser.add_argument("--output", default="dist/proposal.html")
    parser.add_argument("--draft", action="store_true", help="Build even when the check finds something")
    args = parser.parse_args()

    source = Path(args.proposal)
    for path in (args.proposal, args.notes):
        if path and not Path(path).is_file():
            sys.exit(f"File not found: {path}")
    try:
        p = json.loads(source.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as error:
        sys.exit(f"{source} is not valid JSON: line {error.lineno}, {error.msg}")
    notes = Path(args.notes).read_text(encoding="utf-8-sig") if args.notes else None
    problems = check(p, notes)
    if notes is None:
        print("No --notes given: quotes and amounts were not compared with your call.")
    elif not problems:
        print(f"Check passed: {len(p['you_said'])} quotes and all amounts are in your notes.")
    for problem in problems:
        print("  PROBLEM:", problem)
    if problems and (not args.draft or any(x.startswith("Missing") for x in problems)):
        print("Nothing was built. Correct the points above" + ("." if args.draft else ", or add --draft to look at the page anyway."))
        return 1

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(build(p, source.resolve().parent, output), encoding="utf-8")
    print(f"Done: {output} ({output.stat().st_size / 1024:.0f} KB)")
    if (p.get("header") or {}).get("type") == "video":
        print(f"The video needs a small local server: python -m http.server 8000 --directory {output.parent}\n"
              f"Then open http://localhost:8000/{output.name}")
    else:
        print("Open it with a double click.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
