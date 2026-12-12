"""
Find every public in-person Luma event around a city, free and without an API key.

Why this exists: Luma is where most AI meetups, build nights and founder events are listed, and web search
indexes it poorly. In a San Francisco Bay Area test (Oct 2026), Google/Exa/Tavily searches found 41 Luma events
while Luma's own map query found 310 for the same area.

How it works: Luma's public discover endpoint returns all upcoming events inside a map box
(north/south/east/west). This script turns a city center plus radius into that box, pages through the results,
keeps offline events inside your date window, optionally filters them by keywords, and writes:

  1. an events CSV that feeds straight into normalize_events -> dedupe_events -> rank_opportunities
  2. a communities CSV: the Luma calendars (hosts) behind those events, ranked by how many events they run and
     how many people register. Recurring, well-attended calendars are the communities worth joining.

Usage:
    python -X utf8 -m scripts.discover_luma_events --lat 37.7749 --lng -122.4194 --radius-km 25 \
        --start 2026-12-13 --end 2027-02-07 --keywords AI agents health \
        --output data/sf-luma-events.csv --communities data/sf-luma-communities.csv

    # or read city, center, radius, window and interests from a person profile (see samples/)
    python -X utf8 -m scripts.discover_luma_events --profile samples/person-profile.example.json \
        --output data/luma-events.csv --communities data/luma-communities.csv

Optional --history file(s): earlier raw box dumps (JSON written with --raw-out). Calendars that also appear there
are marked as recurring, which is a good sign the community is active and not a one-off.

Lessons from real runs:
- Keep calls sequential with a short pause; parallel Luma calls sometimes come back empty without an error.
- "Free" on Luma can hide a door charge in the description. Read the event page before promising "free".
- Luma end times are sometimes wrong (multi-day ranges on a 3-hour meetup). Trust the start time.
- "Approval required" events often accept people who fill in the questions properly.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests

from scripts.common import write_csv

DISCOVER_URL = "https://api.lu.ma/discover/get-paginated-events"
HEADERS = {"User-Agent": "Mozilla/5.0 (live-event-intelligence-skills)"}

RAW_EVENT_FIELDS = [
    "event_name", "date_start", "date_end", "venue", "city", "state", "country", "category", "source",
    "event_url", "organizer", "organizer_url", "cost", "tags", "description", "confidence", "evidence",
    "guests", "approval", "hosts", "km_from_center", "recurring_host",
]
COMMUNITY_FIELDS = [
    "community", "luma_url", "events_in_window", "guests_in_window", "next_event", "next_event_url",
    "recurring_host", "sample_events",
]


def box_from_center(lat: float, lng: float, radius_km: float) -> dict[str, float]:
    """Map box around a point. One degree of latitude is about 111 km; longitude shrinks with cos(lat)."""
    dlat = radius_km / 111.0
    dlng = radius_km / (111.0 * max(math.cos(math.radians(lat)), 0.01))
    return {"north": round(lat + dlat, 4), "south": round(lat - dlat, 4),
            "east": round(lng + dlng, 4), "west": round(lng - dlng, 4)}


def km_between(lat1, lng1, lat2, lng2) -> float | None:
    if None in (lat1, lng1, lat2, lng2):
        return None
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(6371 * 2 * math.asin(math.sqrt(a)), 1)


def fetch_box(box: dict[str, float], max_pages: int = 40, pause: float = 0.4) -> list[dict]:
    """All upcoming events Luma lists inside the box (50 per page, cursor paging)."""
    rows, cursor = [], None
    for _ in range(max_pages):
        params = dict(box, pagination_limit=50)
        if cursor:
            params["pagination_cursor"] = cursor
        response = requests.get(DISCOVER_URL, params=params, headers=HEADERS, timeout=60)
        response.raise_for_status()
        data = response.json()
        rows += data.get("entries", [])
        cursor = data.get("next_cursor")
        if not data.get("has_more") or not cursor:
            break
        time.sleep(pause)
    return rows


def parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def cost_text(ticket: dict) -> str:
    if ticket.get("is_free"):
        return "Free (check page for door charge)"
    price = ticket.get("price") or {}
    if isinstance(price, dict) and price.get("cents") is not None:
        return f"{price.get('cents', 0) / 100:.0f} {str(price.get('currency', '')).upper()}".strip()
    return "Paid or see page"


def to_row(entry: dict, center: tuple[float, float] | None, history: set[str]) -> dict:
    ev = entry.get("event") or {}
    geo = ev.get("geo_address_info") or {}
    coord = ev.get("coordinate") or {}
    cal = entry.get("calendar") or {}
    ticket = entry.get("ticket_info") or {}
    hosts = [h.get("name") for h in entry.get("hosts") or [] if h.get("name")]
    km = km_between(center[0], center[1], coord.get("latitude"), coord.get("longitude")) if center else None
    slug = ev.get("url", "")
    cal_slug = cal.get("slug") or ""
    return {
        "event_name": ev.get("name", ""),
        "date_start": ev.get("start_at", ""),
        "date_end": ev.get("end_at", ""),
        "venue": geo.get("full_address") or geo.get("address") or "",
        "city": geo.get("city", ""),
        "state": geo.get("region_short") or geo.get("region", ""),
        "country": geo.get("country", ""),
        "category": "meetup",
        "source": "luma",
        "event_url": f"https://luma.com/{slug}" if slug else "",
        "organizer": cal.get("name", ""),
        "organizer_url": f"https://luma.com/{cal_slug}" if cal_slug else "",
        "cost": cost_text(ticket),
        "tags": "",
        "description": "",
        "confidence": "confirmed",
        "evidence": f"Luma discover API, {entry.get('guest_count') or 0} registered",
        "guests": entry.get("guest_count") or 0,
        "approval": "yes" if ticket.get("require_approval") else "no",
        "hosts": "; ".join(hosts[:5]),
        "km_from_center": "" if km is None else km,
        "recurring_host": "yes" if (ev.get("calendar_api_id") or cal.get("api_id")) in history else "",
        "_calendar_id": ev.get("calendar_api_id") or cal.get("api_id") or "",
        "_offline": ev.get("location_type") == "offline",
    }


def load_history(paths: list[str]) -> set[str]:
    ids: set[str] = set()
    for p in paths or []:
        try:
            for e in json.loads(Path(p).read_text(encoding="utf-8")):
                ev = e.get("event") or {}
                cid = ev.get("calendar_api_id") or (e.get("calendar") or {}).get("api_id")
                if cid:
                    ids.add(cid)
        except (OSError, ValueError):
            print(f"history file skipped: {p}")
    return ids


def keyword_match(row: dict, keywords: list[str]) -> bool:
    if not keywords:
        return True
    text = " ".join([row["event_name"], row["organizer"], row["hosts"]]).lower()
    return any(re.search(rf"\b{re.escape(k.lower())}", text) for k in keywords)


def discover(lat: float, lng: float, radius_km: float, start: date, end: date, keywords: list[str] | None = None,
             history_files: list[str] | None = None, raw_out: str = "") -> tuple[list[dict], list[dict]]:
    box = box_from_center(lat, lng, radius_km)
    entries = fetch_box(box)
    print(f"Luma box {box}: {len(entries)} upcoming events")
    if raw_out:
        Path(raw_out).parent.mkdir(parents=True, exist_ok=True)
        Path(raw_out).write_text(json.dumps(entries, ensure_ascii=False, indent=1), encoding="utf-8")
    history = load_history(history_files or [])
    lo = datetime.combine(start, datetime.min.time(), tzinfo=timezone.utc) - timedelta(hours=14)
    hi = datetime.combine(end, datetime.min.time(), tzinfo=timezone.utc) + timedelta(days=1, hours=14)
    rows = []
    for entry in entries:
        row = to_row(entry, (lat, lng), history)
        when = parse_iso(row["date_start"])
        if not row["_offline"] or not when or not (lo <= when <= hi):
            continue
        km = row["km_from_center"]
        if km != "" and km > radius_km * 1.5:
            continue
        if keyword_match(row, keywords or []):
            rows.append(row)
    rows.sort(key=lambda r: r["date_start"])
    print(f"{len(rows)} in-person events between {start} and {end}" + (f" matching {keywords}" if keywords else ""))
    return rows, communities(rows)


def communities(rows: list[dict]) -> list[dict]:
    groups: dict[str, list[dict]] = {}
    for r in rows:
        if r["organizer"]:
            groups.setdefault(r["_calendar_id"] or r["organizer"], []).append(r)
    out = []
    for items in groups.values():
        items.sort(key=lambda r: r["date_start"])
        out.append({
            "community": items[0]["organizer"],
            "luma_url": items[0]["organizer_url"],
            "events_in_window": len(items),
            "guests_in_window": sum(int(r["guests"] or 0) for r in items),
            "next_event": f'{items[0]["date_start"][:10]} {items[0]["event_name"]}',
            "next_event_url": items[0]["event_url"],
            "recurring_host": "yes" if any(r["recurring_host"] for r in items) else "",
            "sample_events": " | ".join(r["event_name"] for r in items[:4]),
        })
    out.sort(key=lambda c: (c["events_in_window"], c["guests_in_window"]), reverse=True)
    return out


def main():
    parser = argparse.ArgumentParser(description="Find in-person Luma events around a city (free, no key).")
    parser.add_argument("--profile", default="", help="person profile JSON (city center, radius, window, interests)")
    parser.add_argument("--lat", type=float)
    parser.add_argument("--lng", type=float)
    parser.add_argument("--radius-km", type=float, default=25)
    parser.add_argument("--start", default="", help="YYYY-MM-DD, default today")
    parser.add_argument("--end", default="", help="YYYY-MM-DD, default start + 56 days")
    parser.add_argument("--keywords", nargs="*", default=[], help="keep events whose name/host matches any")
    parser.add_argument("--history", nargs="*", default=[], help="earlier --raw-out JSON files")
    parser.add_argument("--raw-out", default="", help="save the raw Luma response for later --history use")
    parser.add_argument("--output", required=True)
    parser.add_argument("--communities", default="")
    args = parser.parse_args()

    profile = json.loads(Path(args.profile).read_text(encoding="utf-8")) if args.profile else {}
    lat = args.lat if args.lat is not None else profile.get("lat")
    lng = args.lng if args.lng is not None else profile.get("lng")
    if lat is None or lng is None:
        parser.error("give --lat and --lng, or a --profile with lat and lng")
    radius = profile.get("radius_km", args.radius_km) if args.profile else args.radius_km
    window = profile.get("window") or {}
    start = date.fromisoformat(args.start or window.get("start") or date.today().isoformat())
    end = date.fromisoformat(args.end or window.get("end") or (start + timedelta(days=56)).isoformat())
    keywords = args.keywords or profile.get("luma_keywords") or []

    rows, comms = discover(lat, lng, radius, start, end, keywords, args.history, args.raw_out)
    write_csv(args.output, [{k: r[k] for k in RAW_EVENT_FIELDS} for r in rows], RAW_EVENT_FIELDS)
    print(f"wrote {args.output}")
    if args.communities:
        write_csv(args.communities, comms, COMMUNITY_FIELDS)
        print(f"wrote {args.communities} ({len(comms)} communities)")


if __name__ == "__main__":
    main()
