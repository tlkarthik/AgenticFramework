"""
Category: Facets
Excel sheet: facets  (73 test cases)

Facets are the filter options returned alongside search results
(e.g., price ranges, sizes, features, brands).

Current API: The /v1/search response does NOT have a top-level 'facets' field.
These tests verify:
  1. The search returns results that COULD be faceted (diverse categories / sizes / prices)
  2. When /v1/facets or facets in search response is implemented, it validates correctly.

Evaluation criteria:
  - Query must return ≥ 1 result in the correct top-level category
  - Price range in results must be diverse (suggest meaningful facet ranges)
  - Category facet must match the query intent
"""
import pytest
from conftest import search


FACET_CASES = [
    # (query, expected_category, expected_diverse_prices)
    ("50 inch 4k tv",               "tv",           True),
    ("75 inch tv",                  "tv",           True),
    ("oled evo tv",                 "tv",           True),
    ("tv with dolby atmos",         "tv",           True),
    ("smart tv with web browser",   "tv",           True),
    ("tv with hdmi 2.1",            "tv",           True),
    ("wall mountable tv",           "tv",           True),
    ("smart tv with streaming apps","tv",           True),
    ("tv with ai picture",          "tv",           True),
    ("bottom freezer refrigerator", "refrigerator", True),
    ("french door refrigerator",    "refrigerator", True),
    ("front load washer",           "washer",       True),
    ("gaming monitor",              "monitor",      True),
    ("laptop for college",          "laptop",       True),
    ("dishwasher under 1000",       "dishwasher",   False),   # filtered — less diversity expected
    ("gas dryer",                   "dryer",        True),
    ("soundbar with subwoofer",     "soundbar",     True),
    ("air purifier",                "purifier",     True),
    ("microwave over the range",    "microwave",    True),
    ("electric range with air fry", "range",        True),
]


@pytest.mark.parametrize("query,category,diverse_prices", FACET_CASES)
def test_facets_results_in_correct_category(client, query, category, diverse_prices):
    """Search results must be from the expected product category."""
    resp = search(client, query, top_k=8)
    assert resp["result_count"] > 0, f"ZERO RESULTS for facet query '{query}'"

    all_text = " ".join(
        (p.get("title") or "") + " " + (p.get("category") or "")
        for p in resp["results"]
    ).lower()

    assert category.lower() in all_text, (
        f"Expected category '{category}' for '{query}'. "
        f"Got titles: {[p['title'] for p in resp['results']]}"
    )


@pytest.mark.parametrize("query,category,diverse_prices", [
    c for c in FACET_CASES if c[2]  # only diverse-price cases
])
def test_facets_price_diversity(client, query, category, diverse_prices):
    """Broad category search must return price-diverse results (for meaningful facets)."""
    resp = search(client, query, top_k=8)
    if resp["result_count"] < 2:
        pytest.skip(f"Not enough results for '{query}' to test price diversity")

    prices = [p["price"] for p in resp["results"] if p.get("price") is not None]
    if len(prices) < 2:
        pytest.skip("Not enough priced products")

    price_range = max(prices) - min(prices)
    assert price_range > 0, (
        f"No price diversity for '{query}'. All prices identical: {prices}"
    )


def test_facets_size_diversity_for_tv(client):
    """TV search must return multiple screen sizes (for size facet)."""
    resp = search(client, "tvs", top_k=10)
    if resp["result_count"] < 3:
        pytest.skip("Not enough TV results")

    sizes = set()
    for p in resp["results"]:
        title = (p.get("title") or "").lower()
        for size in ["55", "65", "75", "83", "86", "77", "48", "42"]:
            if size in title:
                sizes.add(size)

    assert len(sizes) >= 2, (
        f"TV search should return multiple sizes for faceting. Found sizes: {sizes}"
    )


def test_facets_category_diversity_for_appliances(client):
    """'Appliances' query should return results from multiple sub-categories."""
    resp = search(client, "appliances", top_k=10)
    if resp["result_count"] < 3:
        pytest.skip("Not enough appliance results")

    categories = set()
    for p in resp["results"]:
        cat = (p.get("category") or "").lower()
        if cat:
            categories.add(cat.split(" > ")[0] if " > " in cat else cat)

    assert len(categories) >= 2, (
        f"'Appliances' should return multiple sub-categories for faceting. Got: {categories}"
    )


@pytest.mark.skip(reason="Dedicated facets field not yet in search response")
def test_facets_field_in_response(client):
    """When facets are added to response, they must have name, values, counts."""
    resp = search(client, "tvs", top_k=5)
    assert "facets" in resp, "Facets missing from response"
    for facet in resp["facets"]:
        assert "name" in facet
        assert "values" in facet
        assert len(facet["values"]) > 0
