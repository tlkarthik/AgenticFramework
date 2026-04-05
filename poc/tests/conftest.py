"""
Shared fixtures for LG AI Search automated test suite.
Maps to the 15 categories in LG TestCases Summary.xlsx
"""
import pytest
import httpx
import os

BASE_URL = os.getenv("LG_API_URL", "http://localhost:8000")
API_KEY  = os.getenv("LG_API_KEY",  "lg-demo-key-poc")

HEADERS = {
    "x-api-key":    API_KEY,
    "Content-Type": "application/json",
}

TIMEOUT = 30  # seconds


@pytest.fixture(scope="session")
def client():
    """Reusable httpx client for the entire test session."""
    with httpx.Client(base_url=BASE_URL, headers=HEADERS, timeout=TIMEOUT) as c:
        yield c


@pytest.fixture(scope="session", autouse=True)
def assert_api_healthy(client):
    """Fail fast if the API is not up before any test runs."""
    try:
        r = client.get("/v1/health")
        assert r.status_code == 200, f"Health check failed: {r.text}"
        data = r.json()
        assert data["status"] == "ok", f"API status not ok: {data}"
        assert data["products_indexed"] > 0, "No products indexed — run ingest.py first"
    except httpx.ConnectError:
        pytest.fail(
            f"Cannot connect to API at {BASE_URL}. "
            "Start the server with: uvicorn api:app --reload --port 8000"
        )


def search(client, query: str, top_k: int = 5, session_id: str | None = None,
           filters: dict | None = None) -> dict:
    """Helper: POST /v1/search and return parsed JSON."""
    payload = {"query": query, "top_k": top_k}
    if session_id:
        payload["session_id"] = session_id
    if filters:
        payload["filters"] = filters
    r = client.post("/v1/search", json=payload)
    assert r.status_code == 200, f"Search failed [{r.status_code}] for '{query}': {r.text[:300]}"
    return r.json()


def skus(resp: dict) -> list[str]:
    """Return list of SKUs from a search response."""
    return [p["sku"] for p in resp.get("results", [])]


def titles(resp: dict) -> list[str]:
    """Return list of titles (lowercased) from a search response."""
    return [p["title"].lower() for p in resp.get("results", [])]


def categories(resp: dict) -> list[str]:
    """Return list of categories (lowercased) from a search response."""
    return [
        (p.get("category") or "").lower()
        for p in resp.get("results", [])
    ]


def any_title_contains(resp: dict, *keywords: str) -> bool:
    """True if ANY result title contains at least one of the keywords."""
    kws = [k.lower() for k in keywords]
    return any(
        any(kw in t for kw in kws)
        for t in titles(resp)
    )


def all_prices_below(resp: dict, limit: float) -> bool:
    """True if ALL results with a price are below `limit`."""
    priced = [p for p in resp["results"] if p.get("price") is not None]
    if not priced:
        return False
    return all(p["price"] <= limit * 1.05 for p in priced)   # 5% tolerance


def all_prices_above(resp: dict, floor: float) -> bool:
    priced = [p for p in resp["results"] if p.get("price") is not None]
    if not priced:
        return False
    return all(p["price"] >= floor * 0.95 for p in priced)
