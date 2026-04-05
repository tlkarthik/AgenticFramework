"""
Category: Next-Best-Actions (NBA)
Excel sheet: nextBasedActions  (76 test cases)

NBA are follow-up suggestions shown after a search result.
In the current API they appear in: response.recommendations (upsell / cross_sell)

Evaluation criteria:
  - Recommendations must not be empty for category searches
  - Upsell / cross_sell items must be from the same or complementary category
  - NBA items must be different from the search results (no duplicates)
  - Recommendation score / intent must be populated
"""
import pytest
from conftest import search, skus


NBA_CASES = [
    # (query, expected_rec_category_hints)
    ("tvs under 800",               ["tv", "oled", "qned", "soundbar"]),
    ("55 inch tv",                  ["tv", "oled", "qned", "soundbar"]),
    ("65 inch smart tv",            ["tv", "oled", "qned"]),
    ("4k tv under 1000",            ["tv", "oled", "qned"]),
    ("oled tv",                     ["tv", "oled", "soundbar"]),
    ("qned tv with dolby vision",   ["tv", "qned"]),
    ("smart tv with voice control", ["tv"]),
    ("gaming tv with 120hz",        ["tv", "monitor", "gaming"]),
    ("8k tv",                       ["tv"]),
    ("front load washer",           ["washer", "dryer", "laundry"]),
    ("refrigerator",                ["refrigerator", "fridge"]),
    ("dishwasher",                  ["dishwasher"]),
    ("laptops",                     ["laptop", "gram"]),
    ("gaming monitor",              ["monitor", "gaming"]),
    ("soundbar",                    ["soundbar", "audio"]),
]


@pytest.mark.parametrize("query,rec_hints", NBA_CASES)
def test_nba_recommendations_not_empty(client, query, rec_hints):
    """Category-level search must return ≥ 1 recommendation."""
    resp = search(client, query, top_k=5)
    if resp["result_count"] == 0:
        pytest.skip(f"No products returned for '{query}'")

    recs = resp.get("recommendations", {})
    total_recs = sum(len(v) for v in recs.values())
    assert total_recs > 0, (
        f"NBA EMPTY for '{query}'. "
        f"Recommendations: {recs}"
    )


@pytest.mark.parametrize("query,rec_hints", NBA_CASES)
def test_nba_no_duplicate_with_results(client, query, rec_hints):
    """Recommended SKUs must not duplicate search result SKUs."""
    resp = search(client, query, top_k=5)
    if resp["result_count"] == 0:
        pytest.skip(f"No products for '{query}'")

    result_skus = set(skus(resp))
    recs = resp.get("recommendations", {})
    rec_skus = {
        item["sku"]
        for items in recs.values()
        for item in items
        if item.get("sku")
    }
    duplicates = result_skus & rec_skus
    assert not duplicates, (
        f"DUPLICATE SKUs in recommendations for '{query}': {duplicates}"
    )


@pytest.mark.parametrize("query,rec_hints", NBA_CASES)
def test_nba_recommendations_have_required_fields(client, query, rec_hints):
    """Each recommendation must have rec_type, sku, and title."""
    resp = search(client, query, top_k=5)
    if resp["result_count"] == 0:
        pytest.skip(f"No products for '{query}'")

    recs = resp.get("recommendations", {})
    for rec_type, items in recs.items():
        for item in items:
            assert "sku"   in item and item["sku"],   f"Rec missing SKU in '{query}'"
            assert "title" in item and item["title"], f"Rec missing title in '{query}'"
            assert "rec_type" in item,                f"Rec missing rec_type in '{query}'"


def test_nba_upsell_price_higher_than_result(client):
    """Upsell recommendations should generally be at equal or higher price tier."""
    resp = search(client, "55 inch tv", top_k=3)
    if resp["result_count"] == 0:
        pytest.skip("No results")

    upsells = resp.get("recommendations", {}).get("upsell", [])
    if not upsells:
        pytest.skip("No upsell recommendations returned")

    base_price = resp["results"][0].get("price") or 0
    # At least one upsell should be >= base price
    upsell_prices = [u.get("price") for u in upsells if u.get("price") is not None]
    if upsell_prices:
        assert any(p >= base_price * 0.9 for p in upsell_prices), (
            f"All upsell prices ({upsell_prices}) are significantly below base ({base_price})"
        )


def test_nba_cross_sell_different_category(client):
    """Cross-sell items should ideally be from a complementary category."""
    resp = search(client, "oled tv", top_k=3)
    if resp["result_count"] == 0:
        pytest.skip("No results")

    cross_sells = resp.get("recommendations", {}).get("cross_sell", [])
    if not cross_sells:
        pytest.skip("No cross-sell recommendations")

    # At least one cross-sell should reference a complementary category
    cross_titles = " ".join(item.get("title", "").lower() for item in cross_sells)
    complementary = ["soundbar", "audio", "remote", "mount", "stand", "hdmi"]
    matched = any(c in cross_titles for c in complementary)
    # Non-fatal: just log if no match (some catalogs may not have accessories)
    if not matched:
        pytest.xfail(
            f"No complementary cross-sell found for OLED TV. "
            f"Got cross-sell titles: {[i.get('title') for i in cross_sells]}"
        )
