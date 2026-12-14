#!/usr/bin/env python3
"""Program People Finder: who is publicly behind a new program, partner network or cohort, with checked contacts.

Finds people through their own LinkedIn posts (no LinkedIn login, no cookies), checks each LinkedIn profile, adds
phone numbers, work emails with a mailbox check and WhatsApp status, and exports a bordered spreadsheet plus a
share version without personal contact details.

  python -X utf8 people_finder.py demo                                   # $0, no keys: builds the sample sheet
  python -X utf8 people_finder.py find    --config my-program.json       # LinkedIn post search -> candidates
  python -X utf8 people_finder.py verify  --config my-program.json       # Exa reads every LinkedIn URL in people.json
  python -X utf8 people_finder.py enrich  --config my-program.json --dry-run   # cost estimate, spends nothing
  python -X utf8 people_finder.py enrich  --config my-program.json       # phones, work emails, email check, WhatsApp
  python -X utf8 people_finder.py export  --config my-program.json       # full sheet (private)
  python -X utf8 people_finder.py export  --config my-program.json --share   # LinkedIn, websites, company contacts

Options: --env-file PATH (repeatable), --apify-token-env NAME (default APIFY_API_TOKEN), --out FOLDER.
Every Apify run is cached by label (a rerun never pays twice), logged with its cost in apify_ledger.jsonl and
stopped before it would pass "max_usd" from the config.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent

# Actors whose input schema holds no cookie, session, login or QR field. Anything else is refused.
ALLOWED = {
    "harvestapi/linkedin-post-search",
    "scalelist/phone-finder",
    "sandy_yclept/work-email-finder",
    "bounceverify/bounceverify-email-verifier",
    "vero-api/whatsapp-number-checker",
    "devscrapper/whatsapp-number-validator",
}
FORBIDDEN_INPUT = ("cookie", "session", "li_at", "password", "login", "qr")
FREE_MAIL = ("gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com", "me.com", "aol.com", "proton.me")
COST = {"post": 0.002, "phone": 0.13, "email": 0.01, "check": 0.001, "whatsapp": 0.001}  # USD, observed Dec 2026


class QuotaExhausted(RuntimeError):
    """The actor sent a limit notice instead of data. Never read this as "nothing found"."""


# --------------------------------------------------------------------------------------------------- setup
class Job:
    def __init__(self, args: argparse.Namespace):
        for f in args.env_file or []:
            load_env(Path(f))
        load_env(HERE / ".env")
        self.cfg = json.loads(Path(args.config).read_text(encoding="utf-8")) if args.config else {}
        slug = self.cfg.get("slug") or "program"
        self.out = Path(args.out) if args.out else HERE / "output" / slug
        self.raw = self.out / "raw"
        self.raw.mkdir(parents=True, exist_ok=True)
        self.ledger = self.out / "apify_ledger.jsonl"
        self.token = os.getenv(args.apify_token_env or "APIFY_API_TOKEN", "")
        self.max_usd = float(self.cfg.get("max_usd", 15))
        pf = self.cfg.get("people_file", "people.json")
        self.people_path = Path(pf) if Path(pf).is_absolute() else Path(args.config).resolve().parent / pf \
            if args.config else HERE / pf

    def people(self) -> list[dict]:
        if not self.people_path.exists():
            sys.exit(f"No people file at {self.people_path}. Run find, review people.draft.json, save it as "
                     f"{self.people_path.name}.")
        return json.loads(self.people_path.read_text(encoding="utf-8"))

    # ------------------------------------------------------------------------------------------- Apify
    def spent(self) -> float:
        if not self.ledger.exists():
            return 0.0
        return sum((json.loads(l).get("cost_usd") or 0) for l in self.ledger.read_text(encoding="utf-8").splitlines()
                   if l.strip())

    def apify(self, actor: str, run_input: dict, label: str, est_usd: float, timeout: int = 1800) -> list[dict]:
        cached = self.raw / f"{label}.json"
        if cached.exists():
            return json.loads(cached.read_text(encoding="utf-8"))["items"]
        if actor not in ALLOWED:
            raise RuntimeError(f"{actor} is not on the checked no-login list")
        for k in run_input:
            if any(w in k.lower() for w in FORBIDDEN_INPUT):
                raise RuntimeError(f"refusing input field {k}")
        if not self.token:
            sys.exit("No Apify token. Put APIFY_API_TOKEN in .env or pass --apify-token-env NAME.")
        if self.spent() + est_usd > self.max_usd:
            raise RuntimeError(f"spend cap: ${self.spent():.2f} spent + ${est_usd:.2f} estimate > max_usd "
                               f"${self.max_usd:.2f} in the config")
        h = {"Authorization": f"Bearer {self.token}"}
        lim = requests.get("https://api.apify.com/v2/users/me/limits", headers=h, timeout=60).json().get("data", {})
        try:
            head = float(lim["limits"]["maxMonthlyUsageUsd"]) - float(lim["current"]["monthlyUsageUsd"])
            if head < est_usd + 1:
                raise RuntimeError(f"Apify account has ${head:.2f} left this month")
        except (KeyError, TypeError):
            pass
        run = requests.post(f"https://api.apify.com/v2/acts/{actor.replace('/', '~')}/runs", headers=h,
                            params={"timeout": timeout}, json=run_input, timeout=60).json()
        if "data" not in run:
            raise RuntimeError(f"{label}: could not start {actor}: {str(run)[:200]}")
        rid, t0 = run["data"]["id"], time.time()
        while True:
            time.sleep(5)
            try:
                run = requests.get(f"https://api.apify.com/v2/actor-runs/{rid}", headers=h, timeout=60).json()["data"]
            except (requests.RequestException, KeyError):
                continue
            if run["status"] not in ("READY", "RUNNING") or time.time() - t0 > timeout + 120:
                break
        cost = run.get("usageTotalUsd")
        for _ in range(5):  # the final charge often posts a few seconds after the run ends
            if cost:
                break
            time.sleep(4)
            run = requests.get(f"https://api.apify.com/v2/actor-runs/{rid}", headers=h, timeout=60).json()["data"]
            cost = run.get("usageTotalUsd")
        items = []
        if run["status"] == "SUCCEEDED":
            items = requests.get(f"https://api.apify.com/v2/datasets/{run['defaultDatasetId']}/items", headers=h,
                                 params={"format": "json", "clean": "true"}, timeout=180).json()
        note = ""
        try:
            log = requests.get(f"https://api.apify.com/v2/actor-runs/{rid}/log", headers=h, timeout=60).text
            m = re.search(r"((?:free users are limited|limited to \d+|upgrade to a paid)[^\n]{0,160})", log, re.I)
            note = m.group(1)[:200] if m else ""
        except requests.RequestException:
            pass
        rec = {"label": label, "actor": actor, "run_id": rid, "status": run["status"], "items": len(items),
               "cost_usd": cost, "log_note": note, "logged": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        with open(self.ledger, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        if run["status"] != "SUCCEEDED":
            raise RuntimeError(f"{label}: run {rid} ended {run['status']}")
        if items and all(set(i) <= {"message", "error", "status"} for i in items[:3]):
            raise QuotaExhausted(f"{label}: {str(items[0])[:200]}")
        if not items and note:
            raise QuotaExhausted(f"{label}: {note}")
        cached.write_text(json.dumps({"meta": rec, "items": items}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[{label}] {actor}: {len(items)} items, ${cost or 0:.3f} (job total ${self.spent():.2f}) {note}")
        return items


def load_env(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$", line)
        if m and m.group(1) not in os.environ:
            os.environ[m.group(1)] = m.group(2).strip().strip('"').strip("'")


# --------------------------------------------------------------------------------------------------- find
def claim_regex(program: str) -> re.Pattern:
    p = r"\s*".join(re.escape(w) for w in program.split())
    role = r"(?:pilot\s+)?(?:partner|member|fellow|ambassador|mentor|founder)s?"
    return re.compile(
        rf"\b(?:i['’]m|i am|we['’]re|we are|been)\s+(?:\w+\s+){{0,5}}{p}\s+{role}"
        rf"|(?:named|selected|chosen|accepted|approved|joined|joining)\s+(?:\w+\s+){{0,6}}{p}"
        rf"|(?:official|founding|first|proud)\s+(?:\w+\s+){{0,2}}{p}\s+(?:\w+\s+)?{role}"
        rf"|{p}\s+{role}\s+(?:for|in)\s+(?-i:[A-Z])"
        rf"|(?:our|my)\s+(?:first\s+)?{p}\s+(?:event|workshop|lunch|meetup|session|cohort|community day)", re.I)


APPLICANT = re.compile(r"\b(?:appl(?:y|ied|ying)|application|hope to be|want to be|would love to be|if selected|"
                       r"if chosen|if accepted|thinking about|considering)\b", re.I)


def find(job: Job) -> None:
    c = job.cfg
    since, n = c.get("since", ""), int(c.get("max_posts_per_search", 200))
    runs = []
    for i, kw in enumerate(c.get("keywords", [])):
        runs.append((f"posts-keyword-{i}", {"searchQueries": [kw], "sortBy": "date", "maxPosts": n}))
    if c.get("claim_phrases"):
        runs.append(("posts-claims", {"searchQueries": c["claim_phrases"], "sortBy": "relevance",
                                       "maxPosts": min(100, n)}))
    if c.get("organizer_companies") and c.get("keywords"):
        runs.append(("posts-organizer-staff", {"searchQueries": [c["keywords"][0]],
                                               "authorsCompanies": c["organizer_companies"], "maxPosts": n}))
    for i, url in enumerate(c.get("mention_profiles", [])):
        runs.append((f"posts-mentioning-{i}", {"searchQueries": [""], "mentioningMember": [url], "maxPosts": n}))
    for label, inp in runs:
        if since:
            inp["postedLimitDate"] = since
        est = COST["post"] * inp["maxPosts"] * max(1, len(inp["searchQueries"]))
        try:
            job.apify("harvestapi/linkedin-post-search", inp, label=label, est_usd=est)
        except RuntimeError as exc:
            print("SKIPPED", label, exc)
    candidates(job)


def candidates(job: Job) -> None:
    c = job.cfg
    kw = re.compile("|".join(r"\s*".join(re.escape(w) for w in k.split()) for k in c.get("keywords", ["."])), re.I)
    claim = claim_regex(c.get("program") or c["keywords"][0])
    org = [o.lower() for o in c.get("organizer_companies", [])]
    seen_post, best = set(), {}
    for f in sorted(job.raw.glob("posts-*.json")):
        for p in json.loads(f.read_text(encoding="utf-8"))["items"]:
            pid = p.get("id") or p.get("linkedinUrl")
            text = p.get("content") or ""
            if pid in seen_post or not (kw.search(text) or "mentioning" in f.stem):
                continue
            seen_post.add(pid)
            a = p.get("author") or {}
            head = a.get("info") or ""
            staff = any(o in head.lower() for o in org) and not re.search(r"\bex-|former", head, re.I)
            m = claim.search(text)
            applicant = bool(m and APPLICANT.search(text[max(0, m.start() - 150):m.end()]))
            if applicant:
                m = None
            row = {"author": a.get("name", ""), "linkedin": a.get("linkedinUrl", ""), "type": a.get("type", ""),
                   "headline": head[:160], "claim": m.group(0) if m else "", "organizer_staff": staff,
                   "applicant": applicant,
                   "date": ((p.get("postedAt") or {}).get("date") or "")[:10], "post": p.get("linkedinUrl", ""),
                   "mentions": "; ".join(sorted({
                       ((x.get("profile") or {}).get("linkedinUrl") or "") for x in p.get("contentAttributes") or []
                       if (x.get("profile") or {}).get("linkedinUrl")})),
                   "text": re.sub(r"\s+", " ", text)[:600]}
            key = row["linkedin"] or row["author"]
            old = best.get(key)
            if old:  # applied in any post: the reviewer decides
                row["applicant"] = row["applicant"] or old["applicant"]
            if not old or (row["claim"] and not old["claim"]):
                best[key] = row
            else:
                old["applicant"] = row["applicant"]
    rows = sorted(best.values(), key=lambda r: (not r["claim"], not r["organizer_staff"], r["date"]))
    job.out.joinpath("candidates.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(job.out / "candidates.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["author"])
        w.writeheader()
        w.writerows(rows)
    draft = [{"group": "partner" if r["claim"] else "team", "name": r["author"], "role": r["headline"],
              "company": "", "city": "", "linkedin": r["linkedin"], "website": "", "domain": "",
              "proof": f"{r['date']} {r['post']} \"{r['claim']}\"" if r["claim"] else f"{r['date']} {r['post']}"}
             for r in rows if (r["claim"] or r["organizer_staff"]) and r["type"] != "company" and not r["applicant"]]
    job.out.joinpath("people.draft.json").write_text(json.dumps(draft, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(rows)} post authors -> {job.out / 'candidates.csv'}")
    print(f"{len(draft)} with a claim in their own post or the organizer in their headline -> people.draft.json")
    print("Read every post before you keep a person. Save the reviewed list as", job.people_path)


# --------------------------------------------------------------------------------------------------- verify
def exa_keys() -> list[str]:
    names = ["EXA_API_KEY"] + [f"EXA_API_KEY_{i}" for i in range(2, 12)]
    return [os.environ[n] for n in names if os.environ.get(n)]


def verify(job: Job) -> None:
    keys = exa_keys()
    if not keys:
        sys.exit("No EXA_API_KEY in .env: verify needs Exa (free tier is enough for a few hundred profiles).")
    checks_path = job.out / "linkedin-checks.json"
    checks = json.loads(checks_path.read_text(encoding="utf-8")) if checks_path.exists() else {}
    terms = [t.lower() for t in job.cfg.get("keywords", []) + job.cfg.get("organizer_companies", [])]
    for p in job.people():
        url = p.get("linkedin")
        if not url or url in checks:
            continue
        text = ""
        for k in keys:
            r = requests.post("https://api.exa.ai/contents", headers={"x-api-key": k}, timeout=90,
                              json={"urls": [url], "text": {"maxCharacters": 4000}})
            if r.status_code in (401, 402, 429):
                continue
            res = (r.json().get("results") or [{}])[0]
            text = (res.get("title", "") + " " + res.get("text", "")).lower()
            break
        last = p["name"].split()[-1].lower()
        ties = [t for t in terms + [p.get("company", "").lower()] if t and t in text]
        status = ("confirmed" if last in text and ties else "name only, check by hand" if last in text
                  else "not readable, check by hand")
        checks[url] = {"name": p["name"], "status": status, "matched": ties}
        print(f"{p['name']}: {status} {ties}")
    checks_path.write_text(json.dumps(checks, ensure_ascii=False, indent=1), encoding="utf-8")


# --------------------------------------------------------------------------------------------------- enrich
def domain_of(p: dict) -> str:
    d = p.get("domain") or p.get("website") or ""
    return re.sub(r"^https?://(www\.)?", "", d).split("/")[0].lower()


def norm_phone(s: str, country: str = "US") -> str:
    d = re.sub(r"\D", "", str(s))
    if country == "US":
        if len(d) == 11 and d[0] == "1":
            d = d[1:]
        return "+1" + d if len(d) == 10 and d[0] not in "01" else ""
    return "+" + d if 8 <= len(d) <= 15 else ""


def enrich(job: Job, dry: bool = False) -> None:
    people, country = job.people(), job.cfg.get("country", "US")
    steps = job.cfg.get("enrich", ["phones", "emails", "check_emails", "whatsapp"])
    est = (len(people) * COST["phone"] * ("phones" in steps) + len(people) * COST["email"] * ("emails" in steps)
           + len(people) * 4 * COST["check"] + len(people) * 2 * COST["whatsapp"])
    print(f"{len(people)} people, steps {steps}: estimate about ${est:.2f} "
          f"(spent so far ${job.spent():.2f}, cap ${job.max_usd:.2f})")
    if dry:
        return
    if "phones" in steps:
        leads = []
        for p in people:
            if p.get("linkedin"):
                leads.append({"linkedin_profile_url": p["linkedin"]})
            elif domain_of(p):
                leads.append({"first_name": p["name"].split()[0], "last_name": p["name"].split()[-1],
                              "company_domain": domain_of(p)})
        if leads:
            job.apify("scalelist/phone-finder", {"leads": leads}, "phones", est_usd=COST["phone"] * len(leads))
    if "emails" in steps:
        ppl = [{"firstName": p["name"].split()[0], "lastName": p["name"].split()[-1], "domain": domain_of(p)}
               for p in people if domain_of(p)]
        if ppl:
            job.apify("sandy_yclept/work-email-finder", {"people": ppl, "confirmEmails": True, "readWebsites": True},
                      "work-emails", est_usd=COST["email"] * len(ppl))
    if "check_emails" in steps:
        emails = sorted({e for c in contacts(job).values() for e in c["emails"]})
        if emails:
            job.apify("bounceverify/bounceverify-email-verifier", {"emails": emails}, "email-check",
                      est_usd=COST["check"] * len(emails) + 0.02)
    if "whatsapp" in steps:
        nums = sorted({n for c in contacts(job).values() for n in c["phones"] + c["company_phones"]})
        if nums:
            try:
                job.apify("vero-api/whatsapp-number-checker", {"numbers": nums, "defaultCountry": country},
                          "whatsapp", est_usd=COST["whatsapp"] * len(nums) + 0.02)
            except (QuotaExhausted, RuntimeError) as exc:
                print("vero-api stopped:", exc, "-> devscrapper for the rest")
            done = whatsapp_status(job)
            rest = [n for n in nums if n not in done]
            if rest:
                job.apify("devscrapper/whatsapp-number-validator", {"phoneNumbers": [n.lstrip("+") for n in rest]},
                          "whatsapp-2", est_usd=COST["whatsapp"] * len(rest) + 0.02)
    print("Done. Next: export.")


def items(job: Job, label: str) -> list[dict]:
    f = job.raw / f"{label}.json"
    return json.loads(f.read_text(encoding="utf-8"))["items"] if f.exists() else []


def whatsapp_status(job: Job) -> dict:
    out = {}
    for x in items(job, "whatsapp") + items(job, "whatsapp-2"):
        num = norm_phone(x.get("input") or x.get("number") or x.get("phone_number") or x.get("phone") or "",
                         job.cfg.get("country", "US"))
        val = next((x[k] for k in ("hasWhatsApp", "registered", "exists", "isWhatsApp") if isinstance(x.get(k), bool)),
                   None)
        if num and val is not None and x.get("success") is not False and not x.get("error"):
            out[num] = val
    return out


def contacts(job: Job) -> dict:
    """name -> phones, email candidates, company email and phones, from every cached run."""
    people, country = job.people(), job.cfg.get("country", "US")
    by_li = {p["linkedin"].rstrip("/").lower(): p["name"] for p in people if p.get("linkedin")}
    out = {p["name"]: {"phones": [], "emails": [e for e in [p.get("email", "")] if e], "likely": "",
                       "company_email": "", "company_phones": []} for p in people}
    for x in items(job, "phones"):
        url = (x.get("linkedin_profile_url") or "").rstrip("/").lower()
        name = by_li.get(url) or next((p["name"] for p in people if p["name"].lower() ==
                                       f"{x.get('first_name') or ''} {x.get('last_name') or ''}".strip().lower()), None)
        ph = norm_phone(x.get("phone") or "", country)
        if name and ph and x.get("found", True) and ph not in out[name]["phones"]:
            out[name]["phones"].append(ph)
    for x in items(job, "work-emails"):
        name = next((p["name"] for p in people if p["name"].split()[0].lower() == (x.get("first_name") or "").lower()
                     and p["name"].split()[-1].lower() == (x.get("last_name") or "").lower()), None)
        if not name:
            continue
        o = out[name]
        for e in [x.get("email"), x.get("likely_email")]:
            if e and e.lower() not in o["emails"]:
                o["emails"].append(e.lower())
        o["likely"] = (x.get("likely_email") or "").lower()
        o["company_email"] = x.get("company_email") or o["company_email"]
        o["company_phones"] = [n for n in (norm_phone(y, country) for y in x.get("company_phones") or []) if n]
    return out


# --------------------------------------------------------------------------------------------------- export
FULL = ["#", "Name", "Role", "Company", "City", "LinkedIn", "LinkedIn check", "Email", "Email check", "Phone",
        "On WhatsApp", "Company email", "Company phone", "Website"]
SHARE = ["#", "Name", "Role", "Company", "City", "LinkedIn", "Website", "Company email", "Company phone"]
CHECK = {"valid": "Mailbox exists", "risky": "Not confirmable (server accepts any address)",
         "catch-all": "Not confirmable (server accepts any address)", "unknown": "Server did not answer"}


def pick_email(cands: list[str], status: dict, dom: str) -> tuple[str, str]:
    def rank(e: str) -> float:
        s, d = status.get(e, "unchecked"), e.split("@")[-1]
        if s == "invalid":
            return 99
        if s == "valid":
            return 0 if d == dom else 1 if d not in FREE_MAIL else 2
        if d == dom:
            return 3
        return 5 if s == "unchecked" else 9
    good = sorted((e for e in cands if rank(e) < 9), key=rank)
    if not good:
        return "", ""
    e = good[0]
    return e, CHECK.get(status.get(e, ""), "Not checked")


def build_rows(job: Job, share: bool) -> list[tuple[str, list]]:
    people, groups = job.people(), job.cfg.get("groups", {})
    cons = contacts(job)
    status = {}
    for x in items(job, "email-check"):
        if x.get("email"):
            s = (x.get("status") or "").lower()
            status[x["email"].lower()] = "catch-all" if x.get("is_catch_all") and s != "invalid" else s
    wa = whatsapp_status(job)
    checks_path = job.out / "linkedin-checks.json"
    li_checks = json.loads(checks_path.read_text(encoding="utf-8")) if checks_path.exists() else {}
    order = list(groups) + sorted({p.get("group", "") for p in people} - set(groups))
    out, n = [], 0
    for g in order:
        members = [p for p in people if p.get("group", "") == g]
        if not members:
            continue
        out.append(("section", [groups.get(g, g.title() or "People")]))
        for p in members:
            n += 1
            c = cons.get(p["name"], {})
            email, check = pick_email(c.get("emails", []), status, domain_of(p))
            phones = c.get("phones", [])
            on_wa = ", ".join(("yes" if wa.get(x) else "no") if x in wa else "not checked" for x in phones)
            comp_ph = ", ".join(c.get("company_phones", [])[:2])
            base = [n, p["name"], p.get("role", ""), p.get("company", ""), p.get("city", ""), p.get("linkedin", "")]
            if share:
                out.append(("row", base + [p.get("website", ""), c.get("company_email", ""), comp_ph]))
            else:
                out.append(("row", base + [li_checks.get(p.get("linkedin", ""), {}).get("status", ""), email, check,
                                           ", ".join(phones[:2]), on_wa, c.get("company_email", ""), comp_ph,
                                           p.get("website", "")]))
    return out


def export(job: Job, share: bool) -> None:
    rows, cols = build_rows(job, share), SHARE if share else FULL
    stem = (job.cfg.get("slug") or "program") + ("-share" if share else "-contacts")
    csv_path, xlsx_path = job.out / f"{stem}.csv", job.out / f"{stem}.xlsx"
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Group"] + cols)
        group = ""
        for kind, r in rows:
            if kind == "section":
                group = r[0]
            else:
                w.writerow([group] + r)
    try:
        write_xlsx(xlsx_path, job.cfg.get("program", "People"), cols, rows)
    except ImportError:
        print("openpyxl not installed: CSV only (pip install openpyxl for the bordered sheet)")
    people = sum(1 for k, _ in rows if k == "row")
    print(f"{people} people -> {csv_path}\n{' ' * len(str(people))}           {xlsx_path}")
    if not share:
        print("This sheet holds personal contact details: keep it private. Use --share for a version to post.")


def write_xlsx(path: Path, title: str, cols: list[str], rows: list[tuple[str, list]]) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    wb = Workbook()
    ws = wb.active
    ws.title = re.sub(r"[\[\]:*?/\\]", "", title)[:31] or "People"
    thin = Side(style="thin", color="9CA3AF")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    ws.append(cols)
    for cell in ws[1]:
        cell.font, cell.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F2937")
        cell.border, cell.alignment = box, Alignment(vertical="center", wrap_text=True)
    fills = ["DBEAFE", "DCFCE7", "FEF3C7", "FCE7F3", "E0E7FF"]
    sec = 0
    for kind, r in rows:
        if kind == "section":
            ws.append([r[0]] + [""] * (len(cols) - 1))
            for cell in ws[ws.max_row]:
                cell.fill, cell.border = PatternFill("solid", fgColor=fills[sec % len(fills)]), box
                cell.font = Font(bold=True)
            sec += 1
            continue
        ws.append(r)
        for i, cell in enumerate(ws[ws.max_row]):
            cell.border, cell.alignment = box, Alignment(vertical="top", wrap_text=True)
            v = str(cell.value or "")
            if v.startswith("http"):
                cell.hyperlink, cell.font = v, Font(color="1D4ED8", underline="single")
            elif "@" in v and cols[i].endswith("mail") and " " not in v:
                cell.hyperlink, cell.font = f"mailto:{v}", Font(color="1D4ED8", underline="single")
    widths = {"#": 5, "Name": 22, "Role": 40, "Company": 24, "City": 18, "LinkedIn": 44, "Website": 32}
    for i, c in enumerate(cols, start=1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = widths.get(c, 24)
    ws.freeze_panes = "B2"
    wb.save(path)


# --------------------------------------------------------------------------------------------------- demo
def demo(args: argparse.Namespace) -> None:
    out = HERE / "output" / "demo"
    if out.exists():
        out = HERE / "output" / f"demo-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    (out / "raw").mkdir(parents=True)
    for f in (HERE / "demo" / "raw").glob("*.json"):
        shutil.copy(f, out / "raw" / f.name)
    shutil.copy(HERE / "demo" / "linkedin-checks.json", out / "linkedin-checks.json")
    args.config, args.out = str(HERE / "demo" / "demo-config.json"), str(out)
    job = Job(args)
    export(job, share=False)
    export(job, share=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["demo", "find", "candidates", "verify", "enrich", "export"])
    ap.add_argument("--config")
    ap.add_argument("--out")
    ap.add_argument("--env-file", action="append")
    ap.add_argument("--apify-token-env", default="APIFY_API_TOKEN")
    ap.add_argument("--share", action="store_true", help="export: no personal phones or emails")
    ap.add_argument("--dry-run", action="store_true", help="enrich: print the cost estimate only")
    args = ap.parse_args()
    if args.command == "demo":
        return demo(args)
    if not args.config:
        sys.exit("--config is required (copy config.example.json)")
    job = Job(args)
    {"find": lambda: find(job), "candidates": lambda: candidates(job), "verify": lambda: verify(job),
     "enrich": lambda: enrich(job, args.dry_run), "export": lambda: export(job, args.share)}[args.command]()


if __name__ == "__main__":
    main()
