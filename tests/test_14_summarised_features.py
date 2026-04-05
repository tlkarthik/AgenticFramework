"""
Category: Summarised Features
Excel sheet: summarisedFeatures  (119 test cases)

Product key-features must be summarized into 2–4 concise, meaningful bullets.
In the current API they appear as: product.features (a raw text field).

Evaluation criteria:
  - Every product result must have a non-empty features field
  - Features must contain ≥ 2 distinct benefit phrases
  - Features must not be empty / placeholder text
  - Features for TVs should mention display/picture quality
  - Features for washers should mention capacity/wash cycle
"""
import pytest
from conftest import search


SUMMARISED_CASES = [
    # (query, required_feature_keyword)
    ("oled tvs",             ["oled", "picture", "display", "contrast", "color"]),
    ("qned tvs",             ["qned", "color", "display", "hdr", "backlighting"]),
    ("gaming monitors",      ["refresh", "hz", "gaming", "display", "response"]),
    ("lg gram laptops",      ["battery", "lightweight", "display", "intel", "gram"]),
    ("front load washers",   ["capacity", "wash", "energy", "spin", "steam"]),
    ("top load washers",     ["capacity", "wash", "agitator", "cycle", "impeller"]),
    ("french door refrigerators", ["capacity", "storage", "ice", "freezer", "shelf"]),
    ("dishwashers",          ["wash", "cycle", "noise", "rack", "clean"]),
    ("soundbars",            ["dolby", "audio", "channel", "bass", "bluetooth"]),
    ("gas dryers",           ["dry", "cycle", "capacity", "heat", "steam"]),
    ("air purifiers",        ["filter", "hepa", "clean", "air", "purif"]),
    ("microwaves",           ["watt", "power", "cook", "sensor", "capacity"]),
    ("electric ranges",      ["burner", "oven", "convection", "cook", "capacity"]),
    ("wall ovens",           ["convection", "oven", "cook", "capacity", "self-clean"]),
]


@pytest.mark.parametrize("query,feature_keywords", SUMMARISED_CASES)
def test_summarised_features_not_empty(client, query, feature_keywords):
    """Every product result must have a non-empty features field."""
    resp = search(client, query, top_k=5)
    if resp["result_count"] == 0:
        pytest.skip(f"No results for '{query}'")

    missing_features = [
        p for p in resp["results"]
        if not p.get("features") or len(p["features"].strip()) == 0
    ]
    assert not missing_features, (
        f"MISSING FEATURES for '{query}': "
        f"{[p['title'] for p in missing_features]}"
    )


@pytest.mark.parametrize("query,feature_keywords", SUMMARISED_CASES)
def test_summarised_features_contain_relevant_keywords(client, query, feature_keywords):
    """Product features must mention category-relevant keywords."""
    resp = search(client, query, top_k=5)
    if resp["result_count"] == 0:
        pytest.skip(f"No results for '{query}'")

    for product in resp["results"]:
        features_text = (product.get("features") or "").lower()
        if not features_text:
            continue
        matched = any(kw in features_text for kw in feature_keywords)
        assert matched, (
            f"FEATURE RELEVANCE FAIL for '{query}', product '{product['title']}': "
            f"None of {feature_keywords} found in features: '{features_text[:200]}'"
        )


@pytest.mark.parametrize("query,feature_keywords", SUMMARISED_CASES)
def test_summarised_features_minimum_length(client, query, feature_keywords):
    """Features must be at least 30 characters (not a truncated code)."""
    resp = search(client, query, top_k=5)
    if resp["result_count"] == 0:
        pytest.skip(f"No results for '{query}'")

    for product in resp["results"]:
        features = product.get("features") or ""
        if features:
            assert len(features) >= 30, (
                f"Features too short for '{product['title']}': '{features}'"
            )


def test_summarised_features_are_strings(client):
    """Features field must be a string, not a list or None."""
    resp = search(client, "tvs", top_k=5)
    for product in resp["results"]:
        feat = product.get("features")
        if feat is not None:
            assert isinstance(feat, str), (
                f"Features must be a string, got {type(feat).__name__} "
                f"for '{product['title']}'"
            )


def test_summarised_features_no_placeholder_text(client):
    """Features must not contain placeholder text like 'N/A' or 'None'."""
    resp = search(client, "refrigerators", top_k=8)
    placeholders = ["n/a", "none", "not available", "tbd", "coming soon", "null"]
    for product in resp["results"]:
        features = (product.get("features") or "").lower()
        for ph in placeholders:
            assert ph not in features, (
                f"Placeholder '{ph}' in features for '{product['title']}': "
                f"'{product['features']}'"
            )


def test_summarised_features_oled_tv_mentions_display(client):
    """OLED TV features must mention display/picture quality."""
    resp = search(client, "oled evo tv", top_k=3)
    if resp["result_count"] == 0:
        pytest.skip("No OLED results")

    display_keywords = ["oled", "picture", "display", "contrast", "hdr", "color", "brightness"]
    for product in resp["results"]:
        features = (product.get("features") or "").lower()
        if not features:
            continue
        matched = any(kw in features for kw in display_keywords)
        assert matched, (
            f"OLED TV features don't mention display quality: "
            f"'{product['title']}' features: '{features[:200]}'"
        )


def test_summarised_features_washer_mentions_capacity(client):
    """Washer features must mention capacity or wash performance."""
    resp = search(client, "front load washer", top_k=3)
    if resp["result_count"] == 0:
        pytest.skip("No washer results")

    capacity_keywords = ["cu.ft", "capacity", "load", "wash", "cycle", "spin", "steam"]
    for product in resp["results"]:
        features = (product.get("features") or "").lower()
        if not features:
            continue
        matched = any(kw in features for kw in capacity_keywords)
        assert matched, (
            f"Washer features don't mention capacity/performance: "
            f"'{product['title']}' features: '{features[:200]}'"
        )
