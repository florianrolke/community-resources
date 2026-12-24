from scripts.common import read_csv
from scripts.find_linkedin_profiles import match_rows, normalize_linkedin_url, score_linkedin_match


def test_linkedin_match_confidence_examples():
    rows = match_rows(read_csv("tests/fixtures/mhi_contacts.csv"))
    by_name = {r["name"]: r for r in rows}
    assert by_name["Jordan Testwell"]["match_confidence"] in {"confirmed", "probable"}
    assert by_name["Example Homes"]["match_confidence"] == "confirmed"
    assert by_name["Taylor Nomatch"]["match_confidence"] == "needs-manual-verification"


def test_linkedin_url_normalization():
    assert normalize_linkedin_url("https://mx.linkedin.com/in/test-person/?trk=x") == "https://www.linkedin.com/in/test-person"


def test_weak_profile_not_confirmed_from_url_alone():
    confidence, _ = score_linkedin_match("Taylor Nomatch", "Example Law Firm", "person", "https://www.linkedin.com/in/someone-else", "Example Law Firm")
    assert confidence != "confirmed"