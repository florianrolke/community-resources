"""
Free-tier Apify fallback for live event discovery.

Uses apify/google-search-scraper (official actor, available on free-tier accounts)
instead of paid third-party actors (10times, Eventbrite, scraperlink) which require
a paid Apify subscription and return 403 on free accounts.

Same interface as discover_events_serp.py — drop-in replacement when Tavily keys
are exhausted OR Apify account is on a free plan.

Output CSV is compatible with normalize_events.py → dedupe_events.py → rank_opportunities.py.
Runs queries in parallel (default 5 workers) to keep runtime under 3 minutes for 70+ queries.
"""
from __future__ import annotations

import argparse
import json
import os
import requests
from pathlib import Path
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from scripts.api_clients import env_keys
from scripts.common import load_env, write_csv
from scripts.generate_event_queries import generate_person_queries, generate_queries

SERP_FIELDS = ["query", "stage", "title", "url", "snippet"]

ACTIVE_STAGES = {
    "broad_event_discovery",
    "local_suburb_discovery",
    "local_association_discovery",
    "regional_association_discovery",
    "national_association_discovery",
    "industry_trade_association",
    "person_local_discovery",
    "person_conference_discovery",
}

_print_lock = threading.Lock()


def _log(msg: str) -> None:
    with _print_lock:
        print(msg)


def _get_token(token_env: str = "") -> str:
    load_env()
    if token_env:
        token = os.getenv(token_env, "")
        if not token:
            raise RuntimeError(f"{token_env} is not set in the environment")
        return token
    token = next(iter(env_keys("APIFY_API_TOKEN", preferred=["7", "6", "5", "4", "3", "2", ""])), "")
    if not token:
        raise RuntimeError("No APIFY_API_TOKEN found in environment")
    return token


def run_query(token: str, query: str, stage: str, results_per_page: int = 10) -> list[dict]:
    try:
        response = requests.post(
            "https://api.apify.com/v2/acts/apify~google-search-scraper/run-sync-get-dataset-items",
            params={"token": token},
            json={"queries": query, "maxPagesPerQuery": 1, "resultsPerPage": results_per_page},
            timeout=120,
        )
        response.raise_for_status()
        rows = []
        for page in response.json():
            for r in page.get("organicResults", []):
                rows.append({
                    "query": query,
                    "stage": stage,
                    "title": r.get("title", ""),
                    "url": r.get("url", ""),
                    "snippet": r.get("description", ""),
                })
        _log(f"  [{stage}] {query[:70]} -> {len(rows)} results")
        return rows
    except Exception as e:
        _log(f"  [{stage}] {query[:70]} -> ERROR: {e}")
        return []


def run_batch(token: str, batch: list[dict], results_per_page: int = 10, max_wait: int = 1200) -> list[dict]:
    """One actor run for many queries (newline separated). Saves the 20-40 s start-up per query.

    Starts the run, waits for it, then reads the dataset. (The run-sync endpoint gives up after 300 s,
    and a batch of 20 queries can take longer.)
    """
    stage_of = {q["query"]: q["stage"] for q in batch}
    base = "https://api.apify.com/v2"
    try:
        start = requests.post(
            f"{base}/acts/apify~google-search-scraper/runs",
            params={"token": token},
            json={"queries": "\n".join(q["query"] for q in batch), "maxPagesPerQuery": 1,
                  "resultsPerPage": results_per_page},
            timeout=60,
        )
        start.raise_for_status()
        run = start.json()["data"]
        waited = 0
        while run.get("status") in {"READY", "RUNNING"} and waited < max_wait:
            got = requests.get(f"{base}/actor-runs/{run['id']}", params={"token": token, "waitForFinish": 60},
                               timeout=90)
            got.raise_for_status()
            run = got.json()["data"]
            waited += 60
        if run.get("status") != "SUCCEEDED":
            raise RuntimeError(f"run {run.get('id')} ended {run.get('status')}")
        items = requests.get(f"{base}/datasets/{run['defaultDatasetId']}/items",
                             params={"token": token, "clean": "true"}, timeout=120)
        items.raise_for_status()
        rows = []
        for page in items.json():
            term = (page.get("searchQuery") or {}).get("term", "")
            for r in page.get("organicResults", []):
                rows.append({"query": term, "stage": stage_of.get(term, ""), "title": r.get("title", ""),
                             "url": r.get("url", ""), "snippet": r.get("description", "")})
        _log(f"  [batch of {len(batch)}] -> {len(rows)} results")
        return rows
    except Exception as e:
        _log(f"  [batch of {len(batch)}] -> ERROR: {e}")
        return []


def discover_events(
    niche: str,
    city: str = "",
    state: str = "",
    year: str = "",
    association_levels: list[str] | None = None,
    known_associations: list[str] | None = None,
    results_per_page: int = 10,
    workers: int = 5,
    profile: dict | None = None,
    token_env: str = "",
    batch_size: int = 0,
) -> list[dict]:
    token = _get_token(token_env)

    if profile:
        all_queries = generate_person_queries(profile)
    else:
        all_queries = generate_queries(
            niche=niche,
            city=city,
            state=state,
            year=year,
            association_levels=association_levels,
            known_associations=known_associations,
        )
    queries = [q for q in all_queries if q["stage"] in ACTIVE_STAGES]
    print(f"Running {len(queries)} queries across {len({q['stage'] for q in queries})} stages ({workers} workers)...")

    all_rows: list[dict] = []
    if batch_size > 0:
        batches = [queries[i:i + batch_size] for i in range(0, len(queries), batch_size)]
        with ThreadPoolExecutor(max_workers=max(1, min(workers, len(batches)))) as pool:
            for rows in pool.map(lambda b: run_batch(token, b, results_per_page), batches):
                all_rows.extend(rows)
        print(f"\nTotal raw rows: {len(all_rows)}")
        return all_rows
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {
            pool.submit(run_query, token, q["query"], q["stage"], results_per_page): q
            for q in queries
        }
        for future in as_completed(futures):
            all_rows.extend(future.result())

    print(f"\nTotal raw rows: {len(all_rows)}")
    return all_rows


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Discover events via Google SERP — free-tier Apify fallback. "
            "Same interface as discover_events_serp.py. "
            "Defaults to local + regional + national + trade association coverage."
        )
    )
    parser.add_argument("--niche", default="", help="Industry or niche e.g. 'plumbing HVAC contractor' (or use --profile)")
    parser.add_argument("--profile", default="", help="person profile JSON: local meetups + next year's conferences")
    parser.add_argument("--token-env", default="", help="name of the env variable holding the Apify token")
    parser.add_argument("--city", default="")
    parser.add_argument("--state", default="")
    parser.add_argument("--year", default="")
    parser.add_argument(
        "--association-levels", nargs="*", default=["local", "regional", "national"],
        help="Coverage levels: local regional national (all enabled by default)"
    )
    parser.add_argument(
        "--known-associations", nargs="*", default=[],
        help="Specific trade/industry associations e.g. 'PHCC' 'ACCA' 'ASHRAE'"
    )
    parser.add_argument("--results-per-page", type=int, default=10)
    parser.add_argument("--workers", type=int, default=5, help="Parallel query workers (default 5)")
    parser.add_argument("--batch-size", type=int, default=0,
                        help="queries per actor run (e.g. 20). Much faster and cheaper than one run per query")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not args.niche and not args.profile:
        parser.error("give --niche or --profile")
    profile = json.loads(Path(args.profile).read_text(encoding="utf-8")) if args.profile else None

    rows = discover_events(
        niche=args.niche,
        city=args.city,
        state=args.state,
        year=args.year,
        association_levels=args.association_levels,
        known_associations=args.known_associations,
        results_per_page=args.results_per_page,
        workers=args.workers,
        profile=profile,
        token_env=args.token_env,
        batch_size=args.batch_size,
    )
    write_csv(args.output, rows, SERP_FIELDS)
    print(f"Saved {len(rows)} rows to {args.output}")


if __name__ == "__main__":
    main()
