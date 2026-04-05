"""
Category: Product Search – SKU Search
Excel sheet: SKUSearch  (23 test cases)

Evaluation criteria:
  - Exact SKU lookup must return that product as rank #1 (or within top 3)
  - SKU search must not return 0 results
  - Partial SKU (prefix) search should still find the product
"""
import pytest
from conftest import search, skus


# (sku, expected_title_fragment)  — from Excel SKUSearch sheet
SKU_CASES = [
    ("LSCE365ST",   "range"),
    ("AXSVA1",      None),          # accessory — any result is fine
    ("AXRGALA01",   None),
    ("LT500P",      None),
    ("LT600P",      None),
    ("LT700P",      None),
    ("LT120F",      None),
    ("LT1033HNR",   None),
    ("ADQ56656401", None),
    ("5215ER2002G", None),
    # Additional SKU test cases
    ("86QNED85TUA", "qned"),
    ("OLED55C4PUA", "oled"),
    ("WM4000HWA",   "washer"),
    ("LRMVS3006S",  "refrigerator"),
    ("DLE3500W",    "dryer"),
]


@pytest.mark.parametrize("sku,title_hint", SKU_CASES)
def test_sku_search_returns_result(client, sku, title_hint):
    """SKU search must return ≥ 1 result."""
    resp = search(client, sku, top_k=5)
    assert resp["result_count"] > 0, (
        f"ZERO RESULTS for SKU search '{sku}'. "
        "Exact SKU lookup should always find the product."
    )


@pytest.mark.parametrize("sku,title_hint", SKU_CASES)
def test_sku_search_top_result_matches(client, sku, title_hint):
    """The searched SKU should appear in the top 3 results."""
    resp = search(client, sku, top_k=5)
    if resp["result_count"] == 0:
        pytest.skip(f"No results for SKU '{sku}'")

    top_skus = skus(resp)[:3]
    top_skus_lower = [s.upper() for s in top_skus]
    assert sku.upper() in top_skus_lower, (
        f"SKU '{sku}' not in top-3 results. Got: {top_skus[:3]}"
    )


@pytest.mark.parametrize("sku,title_hint", [
    c for c in SKU_CASES if c[1] is not None
])
def test_sku_search_title_contains_category(client, sku, title_hint):
    """Title of the matched product should reference the expected category."""
    resp = search(client, sku, top_k=3)
    if resp["result_count"] == 0:
        pytest.skip(f"No results for SKU '{sku}'")

    all_titles = " ".join(p.get("title", "").lower() for p in resp["results"])
    assert title_hint.lower() in all_titles, (
        f"Expected '{title_hint}' in titles for SKU '{sku}'. Got: "
        f"{[p['title'] for p in resp['results']]}"
    )


def test_sku_search_case_insensitive(client):
    """SKU search should be case-insensitive."""
    sku = "86QNED85TUA"
    resp_upper = search(client, sku.upper(), top_k=3)
    resp_lower = search(client, sku.lower(), top_k=3)
    assert resp_upper["result_count"] > 0, f"Upper-case SKU '{sku.upper()}' returned 0 results"
    assert resp_lower["result_count"] > 0, f"Lower-case SKU '{sku.lower()}' returned 0 results"


def test_sku_search_with_whitespace(client):
    """SKU with surrounding whitespace must still be found."""
    resp = search(client, "  86QNED85TUA  ", top_k=3)
    assert resp["result_count"] > 0, "SKU with whitespace returned 0 results"


def test_sku_search_not_confused_with_model_description(client):
    """SKU-format strings should resolve to a specific product, not a category."""
    resp = search(client, "OLED55C4PUA", top_k=5)
    if resp["result_count"] == 0:
        pytest.skip("SKU not in catalog")
    # Top result should be highly specific (OLED + 55 inch)
    top = resp["results"][0]
    assert "oled" in top["title"].lower() or "55" in top["title"].lower(), (
        f"SKU 'OLED55C4PUA' did not resolve to an OLED 55\" TV. Got: {top['title']}"
    )
