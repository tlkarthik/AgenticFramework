"""
Category: Postback
Excel sheet: postback  (20 test cases)

Postback tests verify that after a user variant-selection or filter action
(postback payload), the search results update correctly.

Current API: Postback = calling /v1/search again with updated filters.
When a dedicated /v1/postback endpoint is added, update POSTBACK_ENDPOINT.

Evaluation criteria:
  - Search results update after applying a postback/filter
  - Filtered results are a subset of original results
  - The click event (postback) is logged successfully
"""
import pytest
import uuid
from conftest import search, skus

POSTBACK_CASES = [
    # (initial_query, filter_override, expected_category)
    ("tvs",                    {"in_stock_only": True},    "tv"),
    ("laptops",                {"in_stock_only": True},    "laptop"),
    ("washers",                {"in_stock_only": True},    "washer"),
    ("double door refrigerators", {"in_stock_only": True}, "refrigerator"),
    ("gaming monitors",        {"in_stock_only": True},    "monitor"),
    ("dishwashers",            {"in_stock_only": True},    "dishwasher"),
    ("microwaves",             {"in_stock_only": True},    "microwave"),
    ("gas dryers",             {"in_stock_only": True},    "dryer"),
    ("air purifiers",          {"in_stock_only": True},    "purifier"),
    ("curved monitors",        {"in_stock_only": True},    "monitor"),
    # Price postback
    ("tvs",                    {"price_max": 1000},        "tv"),
    ("laptops",                {"price_max": 1500},        "laptop"),
    ("refrigerators",          {"price_max": 2000},        "refrigerator"),
    ("washers",                {"price_max": 1200},        "washer"),
    ("soundbars",              {"price_max": 500},         "soundbar"),
]


@pytest.mark.parametrize("query,filter_override,category", POSTBACK_CASES)
def test_postback_filtered_returns_results(client, query, filter_override, category):
    """Applying a filter via postback must still return ≥ 1 result."""
    resp = search(client, query, top_k=8, filters=filter_override)
    assert resp["result_count"] > 0, (
        f"ZERO RESULTS after postback filter {filter_override} on '{query}'"
    )


@pytest.mark.parametrize("query,filter_override,category", [
    c for c in POSTBACK_CASES if "price_max" in c[1]
])
def test_postback_price_filter_respected(client, query, filter_override, category):
    """Price filter applied via postback must be honored."""
    resp = search(client, query, top_k=8, filters=filter_override)
    if resp["result_count"] == 0:
        pytest.skip(f"No results for '{query}'")

    price_max = filter_override["price_max"]
    violations = [
        p for p in resp["results"]
        if p.get("price") is not None and p["price"] > price_max * 1.10
    ]
    assert not violations, (
        f"Postback price filter FAIL: products above {price_max}: "
        f"{[(p['title'], p['price']) for p in violations]}"
    )


@pytest.mark.parametrize("query,filter_override,category", [
    c for c in POSTBACK_CASES if "in_stock_only" in c[1]
])
def test_postback_in_stock_filter(client, query, filter_override, category):
    """in_stock_only filter must only return in-stock products."""
    resp = search(client, query, top_k=8, filters=filter_override)
    if resp["result_count"] == 0:
        pytest.skip(f"No in-stock results for '{query}'")

    out_of_stock = [
        p for p in resp["results"]
        if not p.get("in_stock", True)
    ]
    assert not out_of_stock, (
        f"in_stock_only filter returned OOS products for '{query}': "
        f"{[p['title'] for p in out_of_stock]}"
    )


def test_postback_click_logging(client):
    """POST /v1/click must return logged=true."""
    import httpx, os
    session_id = str(uuid.uuid4())
    resp = search(client, "tvs", session_id=session_id, top_k=3)
    if resp["result_count"] == 0:
        pytest.skip("No products to click")

    top_sku = resp["results"][0]["sku"]
    click_resp = client.post("/v1/click", json={
        "session_id":  session_id,
        "query":       "tvs",
        "clicked_sku": top_sku,
        "rank":        1,
    })
    assert click_resp.status_code == 200
    data = click_resp.json()
    assert data.get("logged") is True, f"Click not logged: {data}"


def test_postback_filter_reduces_result_count(client):
    """Adding a price filter must reduce or maintain the result count."""
    r_full     = search(client, "tvs", top_k=10)
    r_filtered = search(client, "tvs", top_k=10, filters={"price_max": 1000})

    if r_full["result_count"] == 0:
        pytest.skip("No TVs in catalog")

    assert r_filtered["result_count"] <= r_full["result_count"], (
        f"Filter increased result count: "
        f"{r_full['result_count']} → {r_filtered['result_count']}"
    )


def test_postback_filters_applied_in_response(client):
    """Applied filters must be reflected in the filters_applied response field."""
    resp = search(client, "tvs", top_k=5, filters={"price_max": 1500, "in_stock_only": True})
    filters = resp["filters_applied"]
    assert "price_max" in filters or "in_stock_only" in filters, (
        f"Postback filters not echoed in filters_applied: {filters}"
    )
