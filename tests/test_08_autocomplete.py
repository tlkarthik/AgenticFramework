"""
Category: Autocomplete
Excel sheet: autoComplete  (154 test cases)

Autocomplete completes a partial query into a full natural-language query.
Current API: /v1/search proxy (returns products for the partial input).
When /v1/autocomplete is added, update AUTOCOMPLETE_ENDPOINT.

Evaluation criteria:
  - One-word inputs must return a valid continuation (≥ 1 product result)
  - Multi-word partials must return relevant results
  - Completion must not be a non-sequitur
"""
import pytest
import httpx
import os
from conftest import search

AUTOCOMPLETE_ENDPOINT = "/v1/autocomplete"  # future dedicated endpoint


def autocomplete_via_search(client, partial: str) -> dict:
    return search(client, partial, top_k=5)


# queryType -> partial inputs from Excel autoComplete sheet
ONE_WORD_CASES = [
    "laptop", "tv", "washing", "refrigerator", "dishwasher",
    "monitor", "range", "cooktop", "microwave", "soundbar",
    "dryer", "washer", "vacuum", "purifier", "oven",
]

TWO_WORD_CASES = [
    "front load",
    "top load",
    "french door",
    "side by",
    "oled tv",
    "qned tv",
    "gaming monitor",
    "air purifier",
    "gas dryer",
    "smart tv",
]

CONTEXTUAL_CASES = [
    ("lg gram",          "laptop"),
    ("cordzero vacuum",  "vacuum"),
    ("instaview fridge", "refrigerator"),
    ("ultragear monitor","monitor"),
    ("thinq appliances", None),   # any result is fine
]


@pytest.mark.parametrize("partial", ONE_WORD_CASES)
def test_autocomplete_one_word_returns_results(client, partial):
    """One-word autocomplete must return ≥ 1 result."""
    resp = autocomplete_via_search(client, partial)
    assert resp["result_count"] > 0, (
        f"ZERO results for one-word autocomplete '{partial}'"
    )


@pytest.mark.parametrize("partial", TWO_WORD_CASES)
def test_autocomplete_two_word_returns_results(client, partial):
    """Two-word partial must return ≥ 1 result."""
    resp = autocomplete_via_search(client, partial)
    assert resp["result_count"] > 0, (
        f"ZERO results for two-word autocomplete '{partial}'"
    )


@pytest.mark.parametrize("partial,expected_category", CONTEXTUAL_CASES)
def test_autocomplete_contextual_relevance(client, partial, expected_category):
    """Contextual autocomplete must return results in the correct category."""
    resp = autocomplete_via_search(client, partial)
    assert resp["result_count"] > 0, f"No results for '{partial}'"

    if expected_category:
        all_text = " ".join(
            (p.get("title") or "") + " " + (p.get("category") or "")
            for p in resp["results"]
        ).lower()
        assert expected_category.lower() in all_text, (
            f"Expected category '{expected_category}' for '{partial}'. "
            f"Got: {[p['title'] for p in resp['results']]}"
        )


def test_autocomplete_empty_string_handled(client):
    """Empty or whitespace-only input must not crash the API (may return 0 results)."""
    try:
        resp = autocomplete_via_search(client, "   ")
        assert isinstance(resp, dict)
    except Exception as e:
        pytest.fail(f"Empty autocomplete input caused exception: {e}")


def test_autocomplete_partial_brand_name(client):
    """Partial LG brand phrases should auto-complete to relevant products."""
    for partial in ["lg gram", "lg oled", "lg qned"]:
        resp = autocomplete_via_search(client, partial)
        assert resp["result_count"] > 0, f"No results for brand autocomplete '{partial}'"


@pytest.mark.parametrize("partial", ONE_WORD_CASES)
def test_autocomplete_latency_one_word(client, partial):
    """One-word autocomplete must respond within 3 000 ms."""
    resp = autocomplete_via_search(client, partial)
    assert resp["latency_ms"] < 3000, (
        f"Autocomplete too slow for '{partial}': {resp['latency_ms']} ms"
    )


@pytest.mark.skip(reason="Dedicated /v1/autocomplete endpoint not yet implemented")
def test_dedicated_autocomplete_endpoint(client):
    """When implemented, /v1/autocomplete must return a 'completion' field."""
    r = httpx.get(
        f"http://localhost:8000{AUTOCOMPLETE_ENDPOINT}",
        params={"q": "front load wash"},
        headers={"x-api-key": "lg-demo-key-poc"},
        timeout=10,
    )
    assert r.status_code == 200
    data = r.json()
    assert "completion" in data or "suggestions" in data
