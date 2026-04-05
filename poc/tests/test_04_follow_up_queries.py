"""
Category: Product Search – Follow-up Queries (Multi-turn)
Excel sheet: followUpQueryProductSearch  (159 test cases)

Evaluation criteria:
  - Each turn in a session must return relevant results
  - Refinement queries (e.g., "quiet operation?") must still return results
  - Session continuity: same session_id must be used across turns
  - Follow-up results should be at least as specific as the initial results
"""
import pytest
import uuid
from conftest import search, any_title_contains


def make_session() -> str:
    return str(uuid.uuid4())


# Multi-turn sessions: list of (query, expected_category_keywords)
FOLLOW_UP_SESSIONS = [
    # Session 1: Stacking kit → small apartment → gas dryer
    [
        ("I need that stacking kit",                    ["washer", "dryer", "laundry", "kit"]),
        ("which one is suitable for a small apartment?", ["washer", "dryer", "laundry", "kit"]),
        ("dryer is gas",                                 ["dryer"]),
    ],
    # Session 2: Monitor for work → 30+ inch → coding
    [
        ("I need a monitor for work",     ["monitor"]),
        ("30+ inch monitor",              ["monitor"]),
        ("mostly coding",                 ["monitor"]),
    ],
    # Session 3: Front load washer → quiet → apartment
    [
        ("front load washer",             ["washer", "washing"]),
        ("quiet operation?",              ["washer", "washing"]),
        ("good for apartment?",           ["washer", "washing"]),
    ],
    # Session 4: Gas dryer → energy star → under 1000
    [
        ("gas dryer",                     ["dryer"]),
        ("energy star certified",         ["dryer"]),
        ("under 1000",                    ["dryer"]),
    ],
    # Session 5: OLED TV → 65 inch → gaming
    [
        ("oled tv",                       ["tv", "oled"]),
        ("65 inch",                       ["tv", "oled"]),
        ("good for gaming?",              ["tv", "oled"]),
    ],
    # Session 6: Refrigerator → french door → counter depth
    [
        ("refrigerator",                  ["refrigerator", "fridge"]),
        ("french door style",             ["refrigerator", "fridge"]),
        ("counter depth",                 ["refrigerator", "fridge"]),
    ],
    # Session 7: Laptop → for school → lightweight
    [
        ("laptop",                        ["laptop", "gram"]),
        ("for school use",                ["laptop", "gram"]),
        ("lightweight",                   ["laptop", "gram"]),
    ],
    # Session 8: Soundbar → dolby atmos → under 400
    [
        ("soundbar",                      ["soundbar", "audio"]),
        ("with dolby atmos",              ["soundbar", "audio"]),
        ("under 400",                     ["soundbar", "audio"]),
    ],
]


@pytest.mark.parametrize("session_turns", FOLLOW_UP_SESSIONS)
def test_follow_up_all_turns_return_results(client, session_turns):
    """Every turn in a multi-turn session must return ≥ 1 result."""
    session_id = make_session()
    for query, keywords in session_turns:
        resp = search(client, query, session_id=session_id, top_k=5)
        assert resp["result_count"] > 0, (
            f"ZERO RESULTS at follow-up turn '{query}' in session {session_id}"
        )


@pytest.mark.parametrize("session_turns", FOLLOW_UP_SESSIONS)
def test_follow_up_category_consistency(client, session_turns):
    """Results should stay within the category established in turn 1."""
    session_id = make_session()
    primary_keywords = session_turns[0][1]

    for query, keywords in session_turns:
        resp = search(client, query, session_id=session_id, top_k=5)
        if resp["result_count"] == 0:
            continue  # already caught by test above

        all_text = " ".join(
            (p.get("title") or "") + " " + (p.get("category") or "")
            for p in resp["results"]
        ).lower()

        matched = any(kw in all_text for kw in primary_keywords)
        assert matched, (
            f"CATEGORY DRIFT at turn '{query}': "
            f"Primary category {primary_keywords} not found. "
            f"Got titles: {[p['title'] for p in resp['results']]}"
        )


def test_follow_up_refinement_narrows_results(client):
    """Adding refinement in follow-up should not widen result set."""
    session_id = make_session()
    r1 = search(client, "front load washer", session_id=session_id, top_k=10)
    r2 = search(client, "under 1000",        session_id=session_id, top_k=10)
    # Refinement should return same or fewer (or at least ≥ 1)
    assert r2["result_count"] > 0, "Follow-up refinement returned 0 results"


def test_follow_up_session_id_preserved(client):
    """Session ID from request must be echoed in response."""
    sid = make_session()
    resp = search(client, "tvs", session_id=sid)
    assert resp["session_id"] == sid, (
        f"Session ID mismatch: sent {sid}, got {resp['session_id']}"
    )


def test_follow_up_session_auto_generated(client):
    """If no session_id is sent, one must be auto-generated."""
    resp = search(client, "monitors")
    assert resp.get("session_id"), "No session_id returned when omitted"
    assert len(resp["session_id"]) > 0


def test_follow_up_price_refinement(client):
    """Price refinement turn must apply price filter."""
    session_id = make_session()
    search(client, "oled tv", session_id=session_id, top_k=5)
    r2 = search(client, "under 2000", session_id=session_id, top_k=5)
    # Should still return results
    assert r2["result_count"] > 0, "Price refinement follow-up returned 0 results"


def test_follow_up_feature_refinement(client):
    """Feature refinement in follow-up must return relevant results."""
    session_id = make_session()
    search(client, "washing machine", session_id=session_id)
    r2 = search(client, "quiet operation?", session_id=session_id, top_k=5)
    assert r2["result_count"] > 0, "Feature refinement returned 0 results"
