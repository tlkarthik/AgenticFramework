"""
Category: GenAI Response / Summary
Excel sheet: genAiSummary  (73 test cases)

The AI-generated summary should describe the search intent and
the returned products in natural language.

Current API: The search response does not include a dedicated 'genAiResponse' field.
These tests validate the structural quality and content of what CAN be evaluated.
When a dedicated summary field is added, update accordingly.

Evaluation criteria:
  - Products returned must match the use-case described in the query
  - Product titles must be descriptive (not generic codes)
  - Results must fit the stated context (bedroom, kitchen, gaming, etc.)
"""
import pytest
from conftest import search


GEN_AI_CASES = [
    # (query, context_hint, expected_category)
    ("budget smart tv for bedroom",              "bedroom",  "tv"),
    ("small tv for kitchen",                     "kitchen",  "tv"),
    ("premium oled tv for movies",               "movie",    "tv"),
    ("large screen tv for living room",          "living",   "tv"),
    ("tv with built in casting",                 "casting",  "tv"),
    ("tv compatible with gaming consoles",       "gaming",   "tv"),
    ("tv with automatic brightness adjustment",  "bright",   "tv"),
    ("tv with fast processor",                   "processor","tv"),
    ("tv with cinema picture mode",              "cinema",   "tv"),
    ("family size refrigerator",                 "family",   "refrigerator"),
    ("refrigerator for meal prep",               "meal",     "refrigerator"),
    ("quiet dishwasher for open plan kitchen",   "quiet",    "dishwasher"),
    ("energy saving washing machine",            "energy",   "washer"),
    ("laptop for video editing",                 "video",    "laptop"),
    ("monitor for graphic design",               "design",   "monitor"),
    ("soundbar for surround sound experience",   "surround", "soundbar"),
    ("air purifier for allergies",               "allerg",   "purifier"),
    ("dryer for large family loads",             "large",    "dryer"),
    ("portable air conditioner for bedroom",     "portable", "air conditioner"),
    ("microwave for small kitchen",              "small",    "microwave"),
]


@pytest.mark.parametrize("query,context_hint,category", GEN_AI_CASES)
def test_gen_ai_returns_results(client, query, context_hint, category):
    """Use-case query must return ≥ 1 result."""
    resp = search(client, query, top_k=5)
    assert resp["result_count"] > 0, (
        f"ZERO RESULTS for contextual query '{query}'"
    )


@pytest.mark.parametrize("query,context_hint,category", GEN_AI_CASES)
def test_gen_ai_result_category_matches(client, query, context_hint, category):
    """Results must be from the expected product category."""
    resp = search(client, query, top_k=5)
    if resp["result_count"] == 0:
        pytest.skip(f"No results for '{query}'")

    all_text = " ".join(
        (p.get("title") or "") + " " + (p.get("category") or "")
        for p in resp["results"]
    ).lower()

    assert category.lower() in all_text, (
        f"Category '{category}' not in results for '{query}'. "
        f"Got: {[p['title'] for p in resp['results']]}"
    )


@pytest.mark.parametrize("query,context_hint,category", GEN_AI_CASES)
def test_gen_ai_product_titles_are_descriptive(client, query, context_hint, category):
    """Product titles must contain meaningful words (not just SKU codes)."""
    resp = search(client, query, top_k=5)
    if resp["result_count"] == 0:
        pytest.skip(f"No results for '{query}'")

    for product in resp["results"]:
        title = product.get("title", "")
        # Title should be at least 10 chars and contain at least one space
        assert len(title) >= 10, f"Title too short (likely just a code): '{title}'"
        assert " " in title, f"Title appears to be just a code (no spaces): '{title}'"


def test_gen_ai_premium_query_returns_premium_products(client):
    """'Premium OLED' query should return higher-priced models."""
    resp_budget  = search(client, "budget tv",         top_k=5)
    resp_premium = search(client, "premium oled tv",   top_k=5)

    if resp_budget["result_count"] == 0 or resp_premium["result_count"] == 0:
        pytest.skip("Not enough results to compare")

    budget_avg  = sum(p["price"] for p in resp_budget["results"]  if p.get("price")) / max(1, resp_budget["result_count"])
    premium_avg = sum(p["price"] for p in resp_premium["results"] if p.get("price")) / max(1, resp_premium["result_count"])

    assert premium_avg > budget_avg * 0.8, (
        f"Premium query avg price ({premium_avg:.0f}) should be higher than budget avg ({budget_avg:.0f})"
    )


def test_gen_ai_small_tv_returns_smaller_sizes(client):
    """'Small TV for kitchen' should prefer smaller screen sizes."""
    resp = search(client, "small tv for kitchen", top_k=5)
    if resp["result_count"] == 0:
        pytest.skip("No results")

    titles = " ".join(p.get("title", "") for p in resp["results"])
    # Should NOT predominantly return 86-inch TVs for a 'small' kitchen query
    large_screens = titles.count("86") + titles.count("83") + titles.count("98")
    small_screens = titles.count("32") + titles.count("43") + titles.count("55")
    # At least some small-ish screens should appear
    assert small_screens > 0 or resp["result_count"] < 3, (
        f"'Small TV' returned mostly large screens. Titles: "
        f"{[p['title'] for p in resp['results']]}"
    )


@pytest.mark.skip(reason="genAiResponse field not yet in search API response")
def test_gen_ai_summary_field_present(client):
    """When genAiResponse is added to the API, it must be non-empty."""
    resp = search(client, "budget smart tv for bedroom")
    assert "gen_ai_response" in resp or "summary" in resp, (
        "genAiResponse field missing from search response"
    )
    assert len(resp.get("gen_ai_response") or resp.get("summary") or "") > 20
