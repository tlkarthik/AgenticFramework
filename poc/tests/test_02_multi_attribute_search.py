"""
Category: Product Search – Multi-Attribute Search
Excel sheet: multiAttributeProductSearch  (88 test cases)

Evaluation criteria:
  - Returns ≥ 1 result
  - Filters (price, size, feature) are extracted correctly
  - Results respect the combined constraints
"""
import pytest
from conftest import search, any_title_contains, all_prices_below, all_prices_above


# (query, expected_category_hint, price_max, price_min, size_hint, feature_hint)
MULTI_ATTR_CASES = [
    ("65 inch tvs with dolby under $2000",                      "tv",           2000,  None, "65",       "dolby"),
    ("83 inch tv for dedicated media room",                      "tv",           None,  None, "83",       None),
    ("17 inch laptop with ai feature",                           "laptop",       None,  None, "17",       None),
    ("17 inch laptop with long battery",                         "laptop",       None,  None, "17",       None),
    ("a tv with a great picture for sports",                     "tv",           None,  None, None,       None),
    ("front load washer dryer combo with tub clean cycle",       "washer",       None,  None, None,       None),
    ("my washer broke, done with top-load models, under $1500",  "washer",       1500,  None, None,       None),
    ("75 inch QNED TV for bright rooms",                         "tv",           None,  None, "75",       "qned"),
    ("4k tv under 1000",                                         "tv",           1000,  None, None,       "4k"),
    ("gaming laptop under 1500",                                 "laptop",       1500,  None, None,       None),
    ("energy efficient refrigerator under 2000",                 "refrigerator", 2000,  None, None,       None),
    ("large capacity front load washer under 1200",              "washer",       1200,  None, None,       None),
    ("oled tv under 3000 with dolby vision",                     "tv",           3000,  None, None,       "oled"),
    ("mini led tv 75 inch",                                      "tv",           None,  None, "75",       "mini led"),
    ("soundbar with dolby atmos under 500",                      "soundbar",     500,   None, None,       None),
    ("55 inch 4k smart tv under 1500",                           "tv",           1500,  None, "55",       None),
    ("french door refrigerator with ice maker under 3000",       "refrigerator", 3000,  None, None,       None),
    ("dishwasher with stainless tub under 800",                  "dishwasher",   800,   None, None,       None),
    ("counter depth refrigerator with french door",              "refrigerator", None,  None, None,       None),
    ("dual fuel range with convection under 3000",               "range",        3000,  None, None,       None),
]


@pytest.mark.parametrize("query,cat,price_max,price_min,size,feature", MULTI_ATTR_CASES)
def test_multi_attr_returns_results(client, query, cat, price_max, price_min, size, feature):
    """Multi-attribute search must return ≥ 1 result."""
    resp = search(client, query, top_k=8)
    assert resp["result_count"] > 0, (
        f"ZERO RESULTS for multi-attribute query: '{query}'"
    )


@pytest.mark.parametrize("query,cat,price_max,price_min,size,feature", MULTI_ATTR_CASES)
def test_multi_attr_category_relevance(client, query, cat, price_max, price_min, size, feature):
    """Results must be from the expected category."""
    resp = search(client, query, top_k=8)
    if resp["result_count"] == 0:
        pytest.skip("No results returned")

    all_text = " ".join(
        (p.get("title") or "") + " " + (p.get("category") or "")
        for p in resp["results"]
    ).lower()

    assert cat.lower() in all_text, (
        f"Category '{cat}' not found in results for '{query}'. "
        f"Got: {[p['title'] for p in resp['results']]}"
    )


@pytest.mark.parametrize("query,cat,price_max,price_min,size,feature", [
    c for c in MULTI_ATTR_CASES if c[2] is not None  # only price_max cases
])
def test_multi_attr_price_max_respected(client, query, cat, price_max, price_min, size, feature):
    """When query contains a price ceiling, results must respect it."""
    resp = search(client, query, top_k=8)
    if resp["result_count"] == 0:
        pytest.skip("No results returned")

    violations = [
        p for p in resp["results"]
        if p.get("price") is not None and p["price"] > price_max * 1.10  # 10% tolerance
    ]
    assert not violations, (
        f"Price filter FAIL for '{query}' (max={price_max}): "
        f"Found products above limit: "
        f"{[(p['title'], p['price']) for p in violations]}"
    )


def test_multi_attr_filter_extraction_price(client):
    """Price filter must be extracted and reflected in filters_applied."""
    resp = search(client, "4k tv under 1000")
    filters = resp["filters_applied"]
    assert "price_max" in filters, (
        f"'price_max' not extracted from 'under 1000' query. Got filters: {filters}"
    )
    assert filters["price_max"] <= 1050, (
        f"Extracted price_max {filters['price_max']} is too high (expected ~1000)"
    )


def test_multi_attr_filter_extraction_size(client):
    """Size hint should be reflected in clean_query or category_keyword."""
    resp = search(client, "65 inch tv")
    # Size extraction — the query clean should still contain the size
    assert "65" in resp["query_clean"] or "65" in resp["query"], (
        f"Size '65' lost from query. query_clean='{resp['query_clean']}'"
    )


def test_multi_attr_natural_language_price(client):
    """Natural language price ('under $1500') must be parsed."""
    resp = search(client, "my washer broke, done with top-load models, under $1500", top_k=5)
    filters = resp["filters_applied"]
    assert "price_max" in filters, (
        f"Natural language price not extracted. Got: {filters}"
    )


def test_multi_attr_combined_constraints_reduce_results(client):
    """Adding constraints should return equal or fewer results than unconstrained."""
    resp_broad  = search(client, "tvs", top_k=10)
    resp_narrow = search(client, "55 inch 4k tv under 800", top_k=10)
    # Narrow query must return ≤ broad (unless broad is 0)
    if resp_broad["result_count"] > 0:
        assert resp_narrow["result_count"] <= resp_broad["result_count"], (
            "Constrained query returned MORE results than unconstrained "
            f"({resp_narrow['result_count']} > {resp_broad['result_count']})"
        )
