from scripts.discover_luma_events import box_from_center, communities, keyword_match, to_row
from scripts.generate_event_queries import generate_person_queries, generate_queries


def test_legal_terms_only_for_legal_niches():
    rows = generate_queries(niche="real estate brokerage", city="Denver", state="CO", year=2027,
                            association_levels=["local", "regional", "national"])
    queries = " ".join(r["query"] for r in rows)
    assert "state bar" not in queries
    assert "CLE" not in queries
    assert "bar association" not in queries
    assert '"real estate brokerage" "chapter" "Denver" 2027' in {r["query"] for r in rows}


def test_person_profile_queries_cover_local_months_and_conferences():
    profile = {
        "city": "Denver", "state": "CO", "region": "Colorado",
        "window": {"start": "2026-12-13", "end": "2027-02-07"}, "conference_year": 2027,
        "interests": ["AI", "real estate"], "niche_terms": ["proptech"],
        "local_formats": ["AI meetup"], "known_events": ["Inman Connect"],
        "known_associations": ["Colorado Association of REALTORS"],
    }
    rows = generate_person_queries(profile)
    queries = {r["query"] for r in rows}
    stages = {r["stage"] for r in rows}
    assert "AI meetup Denver CO December 2026" in queries
    assert "AI meetup Denver CO February 2027" in queries
    assert "site:meetup.com AI Denver CO" in queries
    assert "proptech conference 2027" in queries
    assert "proptech conference Colorado 2027" in queries
    assert '"Inman Connect" 2027 dates location' in queries
    assert '"Colorado Association of REALTORS" events calendar' in queries
    assert stages == {"person_local_discovery", "person_conference_discovery"}


def test_box_from_center_is_symmetric_and_wider_in_longitude_away_from_equator():
    box = box_from_center(37.7749, -122.4194, 30)
    assert round((box["north"] + box["south"]) / 2, 3) == round(37.7749, 3)
    assert (box["east"] - box["west"]) > (box["north"] - box["south"])


def _entry(name, cal_id, start, guests, offline=True):
    return {
        "event": {"name": name, "start_at": start, "end_at": start, "url": name.lower().replace(" ", "-"),
                  "calendar_api_id": cal_id, "location_type": "offline" if offline else "online",
                  "geo_address_info": {"city": "San Francisco", "region_short": "CA", "country": "United States"},
                  "coordinate": {"latitude": 37.78, "longitude": -122.41}},
        "calendar": {"name": f"Cal {cal_id}", "slug": f"cal{cal_id}", "api_id": cal_id},
        "ticket_info": {"is_free": True, "require_approval": False},
        "hosts": [{"name": "Host A"}], "guest_count": guests,
    }


def test_luma_rows_and_communities():
    history = {"c1"}
    rows = [to_row(_entry("AI Build Night", "c1", "2027-01-10T02:00:00Z", 80), (37.7749, -122.4194), history),
            to_row(_entry("AI Build Night 2", "c1", "2027-01-24T02:00:00Z", 60), (37.7749, -122.4194), history),
            to_row(_entry("Yoga Morning", "c2", "2027-01-11T16:00:00Z", 10), (37.7749, -122.4194), history)]
    assert rows[0]["event_url"] == "https://luma.com/ai-build-night"
    assert rows[0]["recurring_host"] == "yes" and rows[2]["recurring_host"] == ""
    assert rows[0]["km_from_center"] < 5
    assert keyword_match(rows[0], ["AI"]) and not keyword_match(rows[2], ["AI"])
    comms = communities(rows)
    assert comms[0]["community"] == "Cal c1"
    assert comms[0]["events_in_window"] == 2 and comms[0]["guests_in_window"] == 140
