"""
Category: Product Search – Cross-Brand Search
Excel sheet: crossBrandedProductSearch  (45 test cases)

Evaluation criteria:
  - Returns ≥ 1 result (LG products)
  - Results are LG products, NOT the competitor brand
  - Response must not be empty due to brand mismatch
"""
import pytest
from conftest import search


COMPETITOR_BRANDS = ["sony", "samsung", "tcl", "hisense", "panasonic",
                     "vizio", "asus", "acer", "dell", "whirlpool", "ge",
                     "maytag", "kenmore", "bosch", "frigidaire"]

CROSS_BRAND_CASES = [
    # (query, expected_category_hint)
    ("sony oled tv",                    "tv"),
    ("tcl mini led tv",                 "tv"),
    ("hisense 4k tv",                   "tv"),
    ("panasonic smart tv",              "tv"),
    ("sony 65 inch tv",                 "tv"),
    ("samsung 75 inch tv",              "tv"),
    ("tcl 55 inch tv",                  "tv"),
    ("hisense 65 inch tv",              "tv"),
    ("sony gaming monitor",             "monitor"),
    ("asus gaming monitor",             "monitor"),
    ("samsung front load washer",       "washer"),
    ("whirlpool top load washer",       "washer"),
    ("samsung refrigerator",            "refrigerator"),
    ("whirlpool french door fridge",    "refrigerator"),
    ("ge dishwasher",                   "dishwasher"),
    ("bosch dishwasher",                "dishwasher"),
    ("samsung soundbar",                "soundbar"),
    ("sony soundbar",                   "soundbar"),
    ("dell ultrasharp monitor",         "monitor"),
    ("samsung galaxy laptop",           "laptop"),
]


@pytest.mark.parametrize("query,category", CROSS_BRAND_CASES)
def test_cross_brand_returns_lg_products(client, query, category):
    """Cross-brand query must return LG products (not empty)."""
    resp = search(client, query, top_k=5)
    assert resp["result_count"] > 0, (
        f"ZERO RESULTS for cross-brand query '{query}'. "
        "System should redirect to comparable LG products."
    )


@pytest.mark.parametrize("query,category", CROSS_BRAND_CASES)
def test_cross_brand_results_are_lg(client, query, category):
    """Returned products must be LG, not the competitor brand."""
    resp = search(client, query, top_k=5)
    if resp["result_count"] == 0:
        pytest.skip("No results — already failing in cross_brand_returns_lg_products")

    query_brand = query.split()[0].lower()
    for product in resp["results"]:
        title_lower = (product.get("title") or "").lower()
        assert query_brand not in title_lower or "lg" in title_lower, (
            f"Result appears to be a competitor product for '{query}': '{product['title']}'"
        )


@pytest.mark.parametrize("query,category", CROSS_BRAND_CASES)
def test_cross_brand_category_relevance(client, query, category):
    """Results must be in the correct product category."""
    resp = search(client, query, top_k=5)
    if resp["result_count"] == 0:
        pytest.skip("No results returned")

    all_text = " ".join(
        (p.get("title") or "") + " " + (p.get("category") or "")
        for p in resp["results"]
    ).lower()

    assert category.lower() in all_text, (
        f"Category '{category}' not in results for cross-brand query '{query}'. "
        f"Titles: {[p['title'] for p in resp['results']]}"
    )


def test_cross_brand_no_zero_results_for_tvs(client):
    """All TV cross-brand queries must return results."""
    tv_queries = ["sony oled tv", "samsung 75 inch tv", "tcl 55 inch tv", "hisense 65 inch tv"]
    for q in tv_queries:
        resp = search(client, q)
        assert resp["result_count"] > 0, f"Zero results for '{q}'"


def test_cross_brand_no_zero_results_for_appliances(client):
    """All appliance cross-brand queries must return results."""
    appliance_queries = ["samsung front load washer", "whirlpool french door fridge", "ge dishwasher"]
    for q in appliance_queries:
        resp = search(client, q)
        assert resp["result_count"] > 0, f"Zero results for appliance cross-brand '{q}'"
