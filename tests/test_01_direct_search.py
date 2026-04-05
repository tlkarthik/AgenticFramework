"""
Category: Product Search – Direct Search
Excel sheet: directProductSearch  (185 test cases)

Evaluation criteria:
  - Returns ≥ 1 result
  - At least one result title / category matches the search intent
  - Latency within acceptable bounds
"""
import pytest
from conftest import search, any_title_contains, categories


# ---------------------------------------------------------------------------
# Parameterized test data: (query, expected_keywords_in_title_or_category)
# Drawn from Excel directProductSearch sheet
# ---------------------------------------------------------------------------
DIRECT_SEARCH_CASES = [
    # (query, [keyword_hints])
    ("tvs",                                         ["tv", "oled", "qned", "nanocell"]),
    ("appliance accessories",                        ["accessory", "accessories", "kit", "filter", "rack"]),
    ("black front load washer coldwash technology",  ["washer", "washing"]),
    ("bottom freezer refrigerators",                 ["refrigerator", "fridge", "freezer"]),
    ("builtin microwaves",                           ["microwave"]),
    ("cooking appliances",                           ["range", "cooktop", "oven", "microwave", "cooking"]),
    ("counter depth fridges",                        ["refrigerator", "fridge"]),
    ("craft ice refrigerators",                      ["refrigerator", "fridge"]),
    ("dishwashers",                                  ["dishwasher"]),
    ("dryers",                                       ["dryer"]),
    ("electric ranges",                              ["range"]),
    ("french door refrigerators",                    ["refrigerator", "fridge"]),
    ("front load washers",                           ["washer", "washing"]),
    ("gaming monitors",                              ["monitor", "gaming"]),
    ("gas dryers",                                   ["dryer"]),
    ("home theater systems",                         ["soundbar", "speaker", "audio", "theater"]),
    ("kitchen appliances",                           ["refrigerator", "range", "dishwasher", "microwave", "oven"]),
    ("laptops",                                      ["laptop", "gram"]),
    ("laundry",                                      ["washer", "dryer", "laundry"]),
    ("microwaves",                                   ["microwave"]),
    ("monitors",                                     ["monitor"]),
    ("oled tvs",                                     ["oled"]),
    ("qned tvs",                                     ["qned"]),
    ("refrigerators",                                ["refrigerator", "fridge"]),
    ("side by side refrigerators",                   ["refrigerator", "fridge"]),
    ("smart tvs",                                    ["tv", "smart", "oled", "qned"]),
    ("soundbars",                                    ["soundbar", "audio"]),
    ("top load washers",                             ["washer", "washing"]),
    ("ultragear monitors",                           ["ultragear", "monitor", "gaming"]),
    ("vacuums",                                      ["vacuum", "cordzero", "cleaner"]),
    ("wall ovens",                                   ["oven"]),
    ("washing machines",                             ["washer", "washing"]),
    ("air purifiers",                                ["air purifier", "purifier"]),
    ("portable air conditioners",                    ["air conditioner", "portable"]),
    ("window air conditioners",                      ["air conditioner", "window"]),
]


@pytest.mark.parametrize("query,keywords", DIRECT_SEARCH_CASES)
def test_direct_search_returns_results(client, query, keywords):
    """Every direct search must return ≥ 1 result."""
    resp = search(client, query)
    assert resp["result_count"] > 0, (
        f"ZERO RESULTS for direct query '{query}'. "
        "This is a direct search — at least 1 LG product should always be found."
    )


@pytest.mark.parametrize("query,keywords", DIRECT_SEARCH_CASES)
def test_direct_search_result_relevance(client, query, keywords):
    """Results must be topically relevant to the query."""
    resp = search(client, query)
    assert resp["result_count"] > 0, f"No results for '{query}' — skip relevance check"

    # Check titles AND categories for any matching keyword
    all_text = []
    for p in resp["results"]:
        all_text.append((p.get("title") or "").lower())
        all_text.append((p.get("category") or "").lower())

    matched = any(
        any(kw in text for kw in keywords)
        for text in all_text
    )
    assert matched, (
        f"RELEVANCE FAIL for '{query}': "
        f"None of {keywords} found in results. "
        f"Got titles: {[p['title'] for p in resp['results']]}"
    )


@pytest.mark.parametrize("query,keywords", DIRECT_SEARCH_CASES)
def test_direct_search_latency(client, query, keywords):
    """Latency should be under 5 000 ms for any search."""
    resp = search(client, query)
    assert resp["latency_ms"] < 5000, (
        f"SLOW RESPONSE for '{query}': {resp['latency_ms']} ms (limit: 5 000 ms)"
    )


def test_direct_search_zero_result_flag_is_accurate(client):
    """zero_result field must be True iff result_count == 0."""
    resp = search(client, "tvs")
    assert resp["zero_result"] == (resp["result_count"] == 0)


def test_direct_search_response_schema(client):
    """Response must contain all required top-level fields."""
    resp = search(client, "laptops")
    required = ["query", "query_clean", "filters_applied", "latency_ms",
                "result_count", "zero_result", "session_id", "results", "recommendations"]
    for field in required:
        assert field in resp, f"Missing field '{field}' in search response"


def test_direct_search_product_fields(client):
    """Every result must contain the required product fields."""
    resp = search(client, "refrigerators", top_k=3)
    required_fields = ["rank", "score", "sku", "title", "in_stock"]
    for product in resp["results"]:
        for field in required_fields:
            assert field in product, f"Product missing field '{field}': {product}"
        assert product["rank"] >= 1
        assert 0.0 <= product["score"] <= 1.0 or product["score"] > 0


def test_direct_search_top_k_respected(client):
    """top_k parameter must be respected."""
    resp = search(client, "tvs", top_k=3)
    assert len(resp["results"]) <= 3, (
        f"Expected ≤ 3 results with top_k=3, got {len(resp['results'])}"
    )


def test_direct_search_top_k_max(client):
    resp = search(client, "monitors", top_k=10)
    assert len(resp["results"]) <= 10


def test_direct_search_results_ranked_by_score(client):
    """Results should be ordered by descending score."""
    resp = search(client, "oled tvs", top_k=5)
    scores = [p["score"] for p in resp["results"]]
    assert scores == sorted(scores, reverse=True) or len(scores) <= 1, (
        f"Results not sorted by descending score: {scores}"
    )


def test_direct_search_sku_not_empty(client):
    """SKU must not be blank for any result."""
    resp = search(client, "dishwashers", top_k=5)
    for p in resp["results"]:
        assert p["sku"].strip() != "", f"Empty SKU in result: {p}"
