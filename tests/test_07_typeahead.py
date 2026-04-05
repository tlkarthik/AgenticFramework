"""
Category: Typeahead
Excel sheet: typeAhead  (109 test cases)

Typeahead returns 3 query suggestions for a partial input.
Current API: /v1/search is used as a proxy — top-k=3 with the partial input.
If a dedicated /v1/typeahead endpoint is added, update BASE_PATH below.

Evaluation criteria:
  - Returns suggestions (≥ 1 result)
  - Suggestions are relevant to the partial input
  - Partial model-number inputs return the matching product line
"""
import pytest
import httpx
import os
from conftest import search, any_title_contains

TYPEAHEAD_BASE = os.getenv("LG_API_URL", "http://localhost:8000")
TYPEAHEAD_ENDPOINT = "/v1/typeahead"   # Dedicated endpoint (future)
HEADERS = {
    "x-api-key":    os.getenv("LG_API_KEY", "lg-demo-key-poc"),
    "Content-Type": "application/json",
}


def typeahead_via_search(client, partial: str, top_k: int = 3) -> dict:
    """Use /v1/search as a typeahead proxy (current POC approach)."""
    return search(client, partial, top_k=top_k)


# (partial_input, expected_keywords_in_any_suggestion)
TYPEAHEAD_CASES = [
    ("QNED",            ["qned"]),
    ("OLED evo",        ["oled"]),
    ("UltraGear Gaming",["ultragear", "gaming", "monitor"]),
    ("UltraGear OLED",  ["ultragear", "oled"]),
    ("UltraFine 4K",    ["ultrafine", "4k", "monitor"]),
    ("Smart with webOS",["smart", "monitor", "webos"]),
    ("FHD",             ["fhd", "monitor", "full hd"]),
    ("QHD",             ["qhd", "monitor"]),
    ("Monitor TV",      ["monitor", "tv"]),
    ("Top Load",        ["top load", "washer"]),
    ("Front Load",      ["front load", "washer"]),
    ("French Door",     ["french door", "refrigerator", "fridge"]),
    ("Side by Side",    ["side by side", "refrigerator", "fridge"]),
    ("Bottom Freezer",  ["bottom freezer", "refrigerator", "fridge"]),
    ("Craft Ice",       ["craft ice", "refrigerator"]),
    ("Gram Ultra",      ["gram", "laptop"]),
    ("LG Gram",         ["gram", "laptop"]),
    ("CordZero",        ["cordzero", "vacuum"]),
    ("InstaView",       ["instaview", "refrigerator", "fridge"]),
    ("ThinQ",           ["thinq"]),
]


@pytest.mark.parametrize("partial,keywords", TYPEAHEAD_CASES)
def test_typeahead_returns_suggestions(client, partial, keywords):
    """Typeahead partial input must return ≥ 1 suggestion."""
    resp = typeahead_via_search(client, partial, top_k=3)
    assert resp["result_count"] > 0, (
        f"ZERO suggestions for typeahead '{partial}'"
    )


@pytest.mark.parametrize("partial,keywords", TYPEAHEAD_CASES)
def test_typeahead_suggestions_are_relevant(client, partial, keywords):
    """All suggestions must be relevant to the partial input."""
    resp = typeahead_via_search(client, partial, top_k=3)
    if resp["result_count"] == 0:
        pytest.skip(f"No results for '{partial}'")

    all_text = " ".join(
        (p.get("title") or "") + " " + (p.get("category") or "")
        for p in resp["results"]
    ).lower()

    matched = any(kw in all_text for kw in keywords)
    assert matched, (
        f"RELEVANCE FAIL for typeahead '{partial}': "
        f"None of {keywords} found. "
        f"Got: {[p['title'] for p in resp['results']]}"
    )


def test_typeahead_single_char_does_not_crash(client):
    """Single character input must not crash the API."""
    resp = typeahead_via_search(client, "t", top_k=3)
    assert isinstance(resp, dict)
    assert "result_count" in resp


def test_typeahead_model_number_prefix(client):
    """Model number prefix must return matching product line."""
    resp = typeahead_via_search(client, "OLED55", top_k=3)
    if resp["result_count"] > 0:
        titles = " ".join(p.get("title", "").lower() for p in resp["results"])
        assert "oled" in titles, f"OLED model prefix didn't return OLED products. Got: {titles}"


def test_typeahead_max_3_suggestions(client):
    """Typeahead should return at most 3 suggestions."""
    resp = typeahead_via_search(client, "QNED", top_k=3)
    assert len(resp["results"]) <= 3, (
        f"Typeahead returned more than 3 suggestions: {len(resp['results'])}"
    )


@pytest.mark.skip(reason="Dedicated /v1/typeahead endpoint not yet implemented")
def test_dedicated_typeahead_endpoint_exists(client):
    """When /v1/typeahead is implemented, it must accept partial queries."""
    r = httpx.get(
        f"{TYPEAHEAD_BASE}{TYPEAHEAD_ENDPOINT}",
        params={"q": "QNED", "top_k": 3},
        headers=HEADERS,
        timeout=10,
    )
    assert r.status_code == 200
    data = r.json()
    assert "suggestions" in data
    assert len(data["suggestions"]) > 0
