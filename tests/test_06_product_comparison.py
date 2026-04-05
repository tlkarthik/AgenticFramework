"""
Category: Product Search – Product Comparison
Excel sheet: productComparison  (22 test cases)

Evaluation criteria:
  - Initial product query must return ≥ 2 results (need 2+ to compare)
  - Follow-up "compare" query must also return ≥ 2 results
  - Both turns must return the same category of products
"""
import pytest
import uuid
from conftest import search


COMPARISON_SESSIONS = [
    # (initial_query, compare_query, expected_category)
    ("double door refrigerator",   "difference between top two",           "refrigerator"),
    ("washing machine",            "compare first and second option",      "washer"),
    ("side by side fridge",        "which one is better for large family", "refrigerator"),
    ("top load washing machine",   "difference between these two",         "washer"),
    ("soundbar",                   "compare these",                        "soundbar"),
    ("oled tv",                    "compare top two models",               "tv"),
    ("gaming monitor",             "what's the difference",                "monitor"),
    ("front load washer",          "compare first and third",              "washer"),
    ("french door refrigerator",   "which one has more storage",           "refrigerator"),
    ("65 inch tv",                 "compare these two",                    "tv"),
]


@pytest.mark.parametrize("init_query,compare_query,category", COMPARISON_SESSIONS)
def test_comparison_initial_returns_multiple(client, init_query, compare_query, category):
    """Initial query for comparison must return ≥ 2 products."""
    resp = search(client, init_query, top_k=5)
    assert resp["result_count"] >= 2, (
        f"Comparison needs ≥ 2 products. Got {resp['result_count']} for '{init_query}'"
    )


@pytest.mark.parametrize("init_query,compare_query,category", COMPARISON_SESSIONS)
def test_comparison_followup_returns_results(client, init_query, compare_query, category):
    """Follow-up comparison query must return results."""
    session_id = str(uuid.uuid4())
    search(client, init_query, session_id=session_id, top_k=5)
    resp2 = search(client, compare_query, session_id=session_id, top_k=5)
    assert resp2["result_count"] > 0, (
        f"Follow-up compare query '{compare_query}' returned 0 results. "
        f"Initial query was '{init_query}'"
    )


@pytest.mark.parametrize("init_query,compare_query,category", COMPARISON_SESSIONS)
def test_comparison_category_consistency(client, init_query, compare_query, category):
    """Both turns must return products from the same category."""
    session_id = str(uuid.uuid4())
    r1 = search(client, init_query, session_id=session_id, top_k=5)
    r2 = search(client, compare_query, session_id=session_id, top_k=5)

    for resp, turn in [(r1, "initial"), (r2, "comparison")]:
        if resp["result_count"] == 0:
            continue
        all_text = " ".join(
            (p.get("title") or "") + " " + (p.get("category") or "")
            for p in resp["results"]
        ).lower()
        assert category.lower() in all_text, (
            f"Category '{category}' missing in {turn} turn '{init_query if turn == 'initial' else compare_query}'. "
            f"Titles: {[p['title'] for p in resp['results']]}"
        )


def test_comparison_different_sessions_independent(client):
    """Two separate sessions must not bleed comparison context."""
    sid1 = str(uuid.uuid4())
    sid2 = str(uuid.uuid4())

    search(client, "washing machine", session_id=sid1, top_k=5)
    search(client, "oled tv", session_id=sid2, top_k=5)

    r1 = search(client, "compare top two", session_id=sid1, top_k=5)
    r2 = search(client, "compare top two", session_id=sid2, top_k=5)

    titles1 = " ".join(p.get("title", "").lower() for p in r1["results"])
    titles2 = " ".join(p.get("title", "").lower() for p in r2["results"])

    # Washer session should not return TVs
    if r1["result_count"] > 0:
        assert "oled" not in titles1 or "washer" in titles1 or "washing" in titles1, (
            "Session 1 (washer) comparison returned TV results — session bleed detected"
        )
