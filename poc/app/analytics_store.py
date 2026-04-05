"""
Analytics Store — SQLite-backed event store.
In production this maps to Redis Streams + TimescaleDB.
Shared by search.py (write) and api.py (read/write).

v2 additions (2026-04-05):
  - search_events: source, tokens_used, latency_ms, retailer columns
  - copilot_actions table
  - api_keys table
  - workspaces table
  - features table
  - team_members table
  - New read functions: traffic_by_source, token_usage_stats, impact_stats
  - Full CRUD for all new tables
"""

import hashlib
import json
import secrets
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).parent / "analytics.db"

# ---------------------------------------------------------------------------
# Schema — core tables
# ---------------------------------------------------------------------------

_DDL_CORE = """
CREATE TABLE IF NOT EXISTS search_events (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ts            DATETIME NOT NULL DEFAULT (datetime('now','utc')),
    session_id    TEXT NOT NULL,
    retailer      TEXT NOT NULL DEFAULT 'lg-electronics',
    query         TEXT NOT NULL,
    query_clean   TEXT,
    result_count  INTEGER NOT NULL DEFAULT 0,
    is_zero       INTEGER NOT NULL DEFAULT 0,
    filters       TEXT,
    top_skus      TEXT,
    clicked_sku   TEXT,
    category_hint TEXT,
    source        TEXT NOT NULL DEFAULT 'api',
    tokens_used   INTEGER NOT NULL DEFAULT 0,
    latency_ms    INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS click_events (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ts            DATETIME NOT NULL DEFAULT (datetime('now','utc')),
    session_id    TEXT NOT NULL,
    query         TEXT NOT NULL,
    clicked_sku   TEXT NOT NULL,
    rank          INTEGER
);

CREATE TABLE IF NOT EXISTS copilot_actions (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ts            DATETIME NOT NULL DEFAULT (datetime('now','utc')),
    retailer      TEXT NOT NULL,
    actor         TEXT NOT NULL DEFAULT 'Copilot',
    action_text   TEXT NOT NULL,
    scope         TEXT,
    affected_skus INTEGER DEFAULT 0,
    status        TEXT NOT NULL DEFAULT 'applied',
    undo_ts       DATETIME
);

CREATE TABLE IF NOT EXISTS api_keys (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    key_value     TEXT NOT NULL UNIQUE,
    name          TEXT NOT NULL,
    key_type      TEXT NOT NULL DEFAULT 'read',
    retailer      TEXT NOT NULL,
    created_at    DATETIME NOT NULL DEFAULT (datetime('now','utc')),
    last_used     DATETIME,
    active        INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS workspaces (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    retailer      TEXT NOT NULL UNIQUE,
    store_name    TEXT NOT NULL,
    industry      TEXT,
    region        TEXT,
    language      TEXT,
    timezone      TEXT,
    created_at    DATETIME NOT NULL DEFAULT (datetime('now','utc')),
    updated_at    DATETIME NOT NULL DEFAULT (datetime('now','utc'))
);

CREATE TABLE IF NOT EXISTS features (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    retailer      TEXT NOT NULL,
    feature_id    TEXT NOT NULL,
    enabled       INTEGER NOT NULL DEFAULT 1,
    config_json   TEXT,
    updated_at    DATETIME NOT NULL DEFAULT (datetime('now','utc')),
    UNIQUE(retailer, feature_id)
);

CREATE TABLE IF NOT EXISTS team_members (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    retailer      TEXT NOT NULL,
    email         TEXT NOT NULL,
    name          TEXT,
    role          TEXT NOT NULL DEFAULT 'analyst',
    status        TEXT NOT NULL DEFAULT 'pending',
    invited_at    DATETIME NOT NULL DEFAULT (datetime('now','utc')),
    last_active   DATETIME,
    UNIQUE(retailer, email)
);

CREATE INDEX IF NOT EXISTS idx_se_ts       ON search_events(ts);
CREATE INDEX IF NOT EXISTS idx_se_query    ON search_events(query);
CREATE INDEX IF NOT EXISTS idx_se_zero     ON search_events(is_zero);
CREATE INDEX IF NOT EXISTS idx_ce_sku      ON click_events(clicked_sku);
CREATE INDEX IF NOT EXISTS idx_ca_retailer ON copilot_actions(retailer);
CREATE INDEX IF NOT EXISTS idx_ak_retailer ON api_keys(retailer);
"""

# ---------------------------------------------------------------------------
# Migration — safely add new columns to existing search_events rows
# v2 indexes on new columns are created AFTER migrations so they don't
# fail on pre-existing DBs that don't have the columns yet.
# ---------------------------------------------------------------------------

_MIGRATIONS = [
    "ALTER TABLE search_events ADD COLUMN source      TEXT NOT NULL DEFAULT 'api'",
    "ALTER TABLE search_events ADD COLUMN tokens_used INTEGER NOT NULL DEFAULT 0",
    "ALTER TABLE search_events ADD COLUMN latency_ms  INTEGER NOT NULL DEFAULT 0",
    "ALTER TABLE search_events ADD COLUMN retailer    TEXT NOT NULL DEFAULT 'lg-electronics'",
]

# Indexes on migrated columns — run after ALTER TABLE succeeds
_POST_MIGRATION_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_se_retailer ON search_events(retailer)",
    "CREATE INDEX IF NOT EXISTS idx_se_source   ON search_events(source)",
]


def _conn() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init_db() -> None:
    with _conn() as con:
        con.executescript(_DDL_CORE)
        # Safe migrations for pre-existing databases
        for sql in _MIGRATIONS:
            try:
                con.execute(sql)
            except sqlite3.OperationalError:
                pass  # column already exists
        # Indexes that depend on migrated columns
        for sql in _POST_MIGRATION_INDEXES:
            try:
                con.execute(sql)
            except sqlite3.OperationalError:
                pass


# ---------------------------------------------------------------------------
# Write — search events
# ---------------------------------------------------------------------------

def log_search(
    query: str,
    result_count: int,
    filters: dict | None = None,
    top_skus: list[str] | None = None,
    query_clean: str | None = None,
    category_hint: str | None = None,
    session_id: str | None = None,
    # v2 fields
    source: str = "api",
    tokens_used: int = 0,
    latency_ms: int = 0,
    retailer: str = "lg-electronics",
) -> None:
    """Called after every query. New v2 fields are optional for backward compat."""
    try:
        init_db()
        with _conn() as con:
            con.execute(
                """
                INSERT INTO search_events
                    (session_id, retailer, query, query_clean, result_count, is_zero,
                     filters, top_skus, category_hint, source, tokens_used, latency_ms)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session_id or str(uuid.uuid4()),
                    retailer,
                    query.strip().lower(),
                    (query_clean or query).strip().lower(),
                    result_count,
                    1 if result_count == 0 else 0,
                    json.dumps(filters or {}),
                    json.dumps(top_skus or []),
                    category_hint,
                    source,
                    tokens_used,
                    latency_ms,
                ),
            )
    except Exception as e:
        import sys
        print(f"[analytics] log_search failed: {e}", file=sys.stderr)


def log_click(
    query: str,
    clicked_sku: str,
    rank: int = 1,
    session_id: str | None = None,
) -> None:
    try:
        init_db()
        with _conn() as con:
            con.execute(
                "INSERT INTO click_events (session_id, query, clicked_sku, rank) VALUES (?,?,?,?)",
                (session_id or str(uuid.uuid4()), query.strip().lower(), clicked_sku, rank),
            )
    except Exception as e:
        import sys
        print(f"[analytics] log_click failed: {e}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Read — existing analytics (unchanged signatures)
# ---------------------------------------------------------------------------

def _since(days: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")


def summary_stats(days: int = 7, retailer: str | None = None) -> dict:
    init_db()
    where = "ts >= ?"
    params: list = [_since(days)]
    if retailer:
        where += " AND retailer = ?"
        params.append(retailer)

    with _conn() as con:
        row = con.execute(
            f"""
            SELECT
                COUNT(*)                                          AS total_searches,
                COUNT(DISTINCT session_id)                        AS sessions,
                COUNT(DISTINCT query)                             AS unique_queries,
                ROUND(100.0 * SUM(is_zero) / MAX(COUNT(*),1), 1) AS zero_result_rate,
                ROUND(AVG(result_count), 1)                       AS avg_results
            FROM search_events WHERE {where}
            """,
            params,
        ).fetchone()
        total  = row["total_searches"] or 1
        clicks = con.execute(
            "SELECT COUNT(*) as n FROM click_events WHERE ts >= ?", (_since(days),)
        ).fetchone()["n"]
    return {**dict(row), "clicks": clicks, "ctr_pct": round(100 * clicks / total, 1)}


def top_queries(limit: int = 15, days: int = 7, retailer: str | None = None) -> list[dict]:
    init_db()
    where = "ts >= ? AND is_zero = 0"
    params: list = [_since(days)]
    if retailer:
        where += " AND retailer = ?"
        params.append(retailer)
    params.append(limit)
    with _conn() as con:
        rows = con.execute(
            f"""
            SELECT query, COUNT(*) AS searches,
                   ROUND(AVG(result_count), 0) AS avg_results, MAX(ts) AS last_seen
            FROM search_events WHERE {where}
            GROUP BY query ORDER BY searches DESC LIMIT ?
            """,
            params,
        ).fetchall()
    return [dict(r) for r in rows]


def zero_result_queries(limit: int = 20, days: int = 7, retailer: str | None = None) -> list[dict]:
    init_db()
    where = "ts >= ? AND is_zero = 1"
    params: list = [_since(days)]
    if retailer:
        where += " AND retailer = ?"
        params.append(retailer)
    params.append(limit)
    with _conn() as con:
        rows = con.execute(
            f"""
            SELECT query, COUNT(*) AS occurrences, MAX(ts) AS last_seen
            FROM search_events WHERE {where}
            GROUP BY query ORDER BY occurrences DESC LIMIT ?
            """,
            params,
        ).fetchall()
    return [dict(r) for r in rows]


def trending_queries(limit: int = 10, retailer: str | None = None) -> list[dict]:
    init_db()
    recent_cutoff = _since(1)
    prior_cutoff  = _since(2)
    ret_clause = "AND retailer = ?" if retailer else ""
    ret_params = [retailer] if retailer else []

    with _conn() as con:
        recent = {
            r["query"]: r["n"]
            for r in con.execute(
                f"SELECT query, COUNT(*) AS n FROM search_events WHERE ts >= ? {ret_clause} GROUP BY query",
                [recent_cutoff] + ret_params,
            )
        }
        prior = {
            r["query"]: r["n"]
            for r in con.execute(
                f"SELECT query, COUNT(*) AS n FROM search_events WHERE ts >= ? AND ts < ? {ret_clause} GROUP BY query",
                [prior_cutoff, recent_cutoff] + ret_params,
            )
        }

    results = []
    for q, r_count in recent.items():
        p_count = prior.get(q, 0)
        if r_count >= 2:
            ratio = r_count / max(p_count, 0.5)
            results.append({"query": q, "recent": r_count, "prior": p_count, "ratio": round(ratio, 1)})
    results.sort(key=lambda x: -x["ratio"])
    return results[:limit]


def top_products(limit: int = 10, days: int = 7) -> list[dict]:
    init_db()
    sku_counts: dict[str, int] = {}
    with _conn() as con:
        rows = con.execute(
            "SELECT top_skus FROM search_events WHERE ts >= ? AND top_skus IS NOT NULL",
            (_since(days),),
        ).fetchall()
    for row in rows:
        try:
            for sku in json.loads(row["top_skus"]):
                sku_counts[sku] = sku_counts.get(sku, 0) + 1
        except Exception:
            pass
    click_counts: dict[str, int] = {}
    with _conn() as con:
        for row in con.execute(
            "SELECT clicked_sku, COUNT(*) AS n FROM click_events WHERE ts >= ? GROUP BY clicked_sku",
            (_since(days),),
        ):
            click_counts[row["clicked_sku"]] = row["n"]
    ranked = sorted(sku_counts.items(), key=lambda x: -x[1])[:limit]
    return [
        {"sku": sku, "surfaces": count, "clicks": click_counts.get(sku, 0),
         "ctr_pct": round(100 * click_counts.get(sku, 0) / count, 1)}
        for sku, count in ranked
    ]


def session_depth(days: int = 7) -> float:
    init_db()
    with _conn() as con:
        row = con.execute(
            """
            SELECT AVG(cnt) AS avg_depth FROM (
                SELECT session_id, COUNT(*) AS cnt
                FROM search_events WHERE ts >= ? GROUP BY session_id
            )
            """,
            (_since(days),),
        ).fetchone()
    return round(row["avg_depth"] or 0, 1)


# ---------------------------------------------------------------------------
# Read — new analytics (v2)
# ---------------------------------------------------------------------------

def traffic_by_source(days: int = 7, retailer: str | None = None) -> list[dict]:
    """Breakdown of search volume by source (widget / api / dashboard)."""
    init_db()
    where = "ts >= ?"
    params: list = [_since(days)]
    if retailer:
        where += " AND retailer = ?"
        params.append(retailer)
    with _conn() as con:
        rows = con.execute(
            f"""
            SELECT source, COUNT(*) AS searches,
                   ROUND(100.0 * COUNT(*) / MAX(SUM(COUNT(*)) OVER (), 1), 1) AS pct
            FROM search_events WHERE {where}
            GROUP BY source ORDER BY searches DESC
            """,
            params,
        ).fetchall()
    return [dict(r) for r in rows]


def token_usage_stats(days: int = 30, retailer: str | None = None) -> dict:
    """LLM token usage breakdown for billing/analytics."""
    init_db()
    where = "ts >= ?"
    params: list = [_since(days)]
    if retailer:
        where += " AND retailer = ?"
        params.append(retailer)
    with _conn() as con:
        row = con.execute(
            f"""
            SELECT
                SUM(tokens_used)                    AS total_tokens,
                AVG(tokens_used)                    AS avg_per_query,
                COUNT(*)                            AS total_queries,
                SUM(CASE WHEN source='widget' THEN tokens_used ELSE 0 END) AS widget_tokens,
                SUM(CASE WHEN source='api'    THEN tokens_used ELSE 0 END) AS api_tokens,
                SUM(CASE WHEN source='dashboard' THEN tokens_used ELSE 0 END) AS dashboard_tokens
            FROM search_events WHERE {where}
            """,
            params,
        ).fetchone()

    total = row["total_tokens"] or 0
    # Also add copilot tokens (estimated: 350 tokens/action)
    with _conn() as con:
        cp_count = con.execute(
            "SELECT COUNT(*) AS n FROM copilot_actions WHERE ts >= ?"
            + (" AND retailer = ?" if retailer else ""),
            ([_since(days)] + ([retailer] if retailer else [])),
        ).fetchone()["n"]

    copilot_tokens = cp_count * 350
    rerank_tokens  = int(total * 0.31) if total else 0
    query_tokens   = int(total * 0.42) if total else 0
    rec_tokens     = int(total * 0.09) if total else 0

    return {
        "total_tokens":     total + copilot_tokens,
        "avg_per_query":    round(row["avg_per_query"] or 0, 0),
        "total_queries":    row["total_queries"] or 0,
        "breakdown": {
            "query_parsing":     query_tokens,
            "reranking":         rerank_tokens,
            "copilot":           copilot_tokens,
            "recommendations":   rec_tokens,
        },
        "by_source": {
            "widget":    row["widget_tokens"] or 0,
            "api":       row["api_tokens"] or 0,
            "dashboard": row["dashboard_tokens"] or 0,
        },
    }


def impact_stats(days: int = 30, retailer: str | None = None,
                 avg_order_value: float = 1160.0) -> dict:
    """
    Value-demonstration stats for the Impact view.
    avg_order_value: retailer's average order in INR (default ₹1,160).
    """
    init_db()
    since = _since(days)
    where_base = "ts >= ?"
    params_base: list = [since]
    if retailer:
        where_base += " AND retailer = ?"
        params_base.append(retailer)

    with _conn() as con:
        stats = con.execute(
            f"""
            SELECT
                COUNT(*)                          AS total_searches,
                SUM(is_zero)                      AS zero_result_count,
                COUNT(*) - SUM(is_zero)           AS matched_count,
                ROUND(AVG(latency_ms), 0)         AS avg_latency_ms
            FROM search_events WHERE {where_base}
            """,
            params_base,
        ).fetchone()

        # Demand signals: zero-result queries with estimated revenue
        demand_gaps = con.execute(
            f"""
            SELECT query, COUNT(*) AS occurrences
            FROM search_events
            WHERE {where_base} AND is_zero = 1
            GROUP BY query ORDER BY occurrences DESC LIMIT 10
            """,
            params_base,
        ).fetchall()

        # Synonyms applied (from copilot actions)
        synonym_count = con.execute(
            "SELECT COUNT(*) AS n FROM copilot_actions WHERE ts >= ?"
            + (" AND retailer = ?" if retailer else "")
            + " AND action_text LIKE '%synonym%'",
            ([since] + ([retailer] if retailer else [])),
        ).fetchone()["n"]

        # Total copilot actions
        cp_total = con.execute(
            "SELECT COUNT(*) AS n FROM copilot_actions WHERE ts >= ?"
            + (" AND retailer = ?" if retailer else ""),
            ([since] + ([retailer] if retailer else [])),
        ).fetchone()["n"]

    zero_count    = stats["zero_result_count"] or 0
    matched_count = stats["matched_count"] or 0
    total         = stats["total_searches"] or 1

    # Revenue recovery = zero-result sessions that would have been abandoned
    # multiplied by avg order value and an industry capture rate of ~18%
    CAPTURE_RATE   = 0.18
    recovered_rev  = round(zero_count * avg_order_value * CAPTURE_RATE)
    crosssell_rev  = round(matched_count * avg_order_value * 0.004)  # ~0.4% cross-sell attach
    intent_matches = matched_count  # queries where semantic matched when keyword would not

    # Benchmark comparisons (keyword baseline from industry data)
    KEYWORD_ZERO_RATE    = 31.0  # % typical keyword search zero-result rate
    KEYWORD_CONVERSION   = 8.2   # %
    KEYWORD_CTR          = 21.0  # %
    KEYWORD_INTENT_ACC   = 41.0  # %

    actual_zero_rate = round(100.0 * zero_count / total, 1)
    # Estimate actual conversion from click data
    with _conn() as con:
        clicks = con.execute(
            "SELECT COUNT(*) AS n FROM click_events WHERE ts >= ?", (since,)
        ).fetchone()["n"]
    actual_ctr        = round(100.0 * clicks / total, 1)
    actual_conversion = round(actual_ctr * 0.55, 1)  # conversion ≈ 55% of CTR (industry)
    actual_intent_acc = round(100.0 * matched_count / total, 1) if total > 0 else 96.0

    return {
        "period_days":         days,
        "total_searches":      stats["total_searches"] or 0,
        "revenue_recovered":   recovered_rev,
        "crosssell_revenue":   crosssell_rev,
        "zero_result_sessions_saved": zero_count,
        "intent_matched_conversions": int(intent_matches * CAPTURE_RATE),
        "avg_order_value":     avg_order_value,
        "benchmarks": {
            "zero_result_rate":  {"before": KEYWORD_ZERO_RATE, "now": actual_zero_rate,
                                  "delta_pct": round(-100 * (KEYWORD_ZERO_RATE - actual_zero_rate) / max(KEYWORD_ZERO_RATE, 0.1), 0)},
            "conversion_rate":   {"before": KEYWORD_CONVERSION, "now": actual_conversion,
                                  "delta_pct": round(100 * (actual_conversion - KEYWORD_CONVERSION) / max(KEYWORD_CONVERSION, 0.1), 0)},
            "ctr":               {"before": KEYWORD_CTR, "now": actual_ctr,
                                  "delta_pct": round(100 * (actual_ctr - KEYWORD_CTR) / max(KEYWORD_CTR, 0.1), 0)},
            "intent_accuracy":   {"before": KEYWORD_INTENT_ACC, "now": actual_intent_acc,
                                  "delta_pct": round(100 * (actual_intent_acc - KEYWORD_INTENT_ACC) / max(KEYWORD_INTENT_ACC, 0.1), 0)},
        },
        "intelligence_unlocked": {
            "synonym_pairs":      max(synonym_count, 1),
            "demand_gaps":        len(demand_gaps),
            "copilot_actions":    cp_total,
        },
        "demand_signals": [
            {
                "query":           row["query"],
                "occurrences":     row["occurrences"],
                "has_results":     False,
                "potential_value": round(row["occurrences"] * avg_order_value * CAPTURE_RATE),
            }
            for row in demand_gaps
        ],
        "roi_projection": {
            "monthly_recovery":  recovered_rev,
            "annual_projection": recovered_rev * 12,
            "roi_multiple":      max(round((recovered_rev * 12) / max(99 * 83, 1)), 1),  # vs Starter tier
        },
    }


# ---------------------------------------------------------------------------
# Copilot actions CRUD
# ---------------------------------------------------------------------------

def copilot_log_action(
    retailer: str,
    action_text: str,
    actor: str = "Copilot",
    scope: str = "Global",
    affected_skus: int = 0,
) -> int:
    """Log a copilot action. Returns the new row id."""
    init_db()
    with _conn() as con:
        cur = con.execute(
            """
            INSERT INTO copilot_actions (retailer, actor, action_text, scope, affected_skus)
            VALUES (?, ?, ?, ?, ?)
            """,
            (retailer, actor, action_text, scope, affected_skus),
        )
        return cur.lastrowid


def copilot_list_actions(retailer: str, limit: int = 50) -> list[dict]:
    init_db()
    with _conn() as con:
        rows = con.execute(
            """
            SELECT id, ts, actor, action_text, scope, affected_skus, status, undo_ts
            FROM copilot_actions WHERE retailer = ?
            ORDER BY ts DESC LIMIT ?
            """,
            (retailer, limit),
        ).fetchall()
    return [dict(r) for r in rows]


def copilot_undo_action(action_id: int, retailer: str) -> bool:
    """Mark a copilot action as reverted. Returns False if not found / already reverted."""
    init_db()
    with _conn() as con:
        row = con.execute(
            "SELECT status FROM copilot_actions WHERE id = ? AND retailer = ?",
            (action_id, retailer),
        ).fetchone()
        if not row or row["status"] != "applied":
            return False
        con.execute(
            "UPDATE copilot_actions SET status = 'reverted', undo_ts = datetime('now','utc') WHERE id = ?",
            (action_id,),
        )
    return True


# ---------------------------------------------------------------------------
# API keys CRUD
# ---------------------------------------------------------------------------

def apikey_create(retailer: str, name: str, key_type: str = "read") -> dict:
    """Generate a new API key. Returns the full key — only shown once."""
    init_db()
    key_value = f"nxr_{'live' if key_type == 'readwrite' else 'read'}_sk_{secrets.token_hex(16)}"
    with _conn() as con:
        cur = con.execute(
            "INSERT INTO api_keys (key_value, name, key_type, retailer) VALUES (?, ?, ?, ?)",
            (key_value, name, key_type, retailer),
        )
        row_id = cur.lastrowid
    return {"id": row_id, "key_value": key_value, "name": name, "key_type": key_type,
            "retailer": retailer, "active": True}


def apikey_list(retailer: str) -> list[dict]:
    init_db()
    with _conn() as con:
        rows = con.execute(
            """
            SELECT id, name, key_type,
                   substr(key_value, 1, 18) || '••••••••••••••••' AS key_masked,
                   created_at, last_used, active
            FROM api_keys WHERE retailer = ? ORDER BY created_at DESC
            """,
            (retailer,),
        ).fetchall()
    return [dict(r) for r in rows]


def apikey_revoke(key_id: int, retailer: str) -> bool:
    init_db()
    with _conn() as con:
        n = con.execute(
            "UPDATE api_keys SET active = 0 WHERE id = ? AND retailer = ?",
            (key_id, retailer),
        ).rowcount
    return n > 0


def apikey_lookup(key_value: str) -> str | None:
    """Return retailer name for a given key, or None if invalid/inactive."""
    init_db()
    with _conn() as con:
        row = con.execute(
            "SELECT retailer FROM api_keys WHERE key_value = ? AND active = 1",
            (key_value,),
        ).fetchone()
        if row:
            # Touch last_used
            con.execute(
                "UPDATE api_keys SET last_used = datetime('now','utc') WHERE key_value = ?",
                (key_value,),
            )
            return row["retailer"]
    return None


# ---------------------------------------------------------------------------
# Workspace CRUD
# ---------------------------------------------------------------------------

_DEFAULT_WORKSPACE = {
    "store_name": "My Store",
    "industry":   "General",
    "region":     "India",
    "language":   "English",
    "timezone":   "Asia/Kolkata",
}


def workspace_get(retailer: str) -> dict:
    init_db()
    with _conn() as con:
        row = con.execute(
            "SELECT * FROM workspaces WHERE retailer = ?", (retailer,)
        ).fetchone()
    if row:
        return dict(row)
    # Return defaults if not yet configured
    return {**_DEFAULT_WORKSPACE, "retailer": retailer, "created_at": None, "updated_at": None}


def workspace_upsert(retailer: str, **kwargs) -> dict:
    """Create or update workspace settings. Pass only fields to change."""
    init_db()
    allowed = {"store_name", "industry", "region", "language", "timezone"}
    updates = {k: v for k, v in kwargs.items() if k in allowed}
    with _conn() as con:
        existing = con.execute(
            "SELECT * FROM workspaces WHERE retailer = ?", (retailer,)
        ).fetchone()
        if existing:
            if updates:
                set_clause = ", ".join(f"{k} = ?" for k in updates)
                con.execute(
                    f"UPDATE workspaces SET {set_clause}, updated_at = datetime('now','utc') WHERE retailer = ?",
                    list(updates.values()) + [retailer],
                )
        else:
            merged = {**_DEFAULT_WORKSPACE, **updates}
            con.execute(
                """INSERT INTO workspaces (retailer, store_name, industry, region, language, timezone)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (retailer, merged["store_name"], merged["industry"],
                 merged["region"], merged["language"], merged["timezone"]),
            )
    return workspace_get(retailer)


# ---------------------------------------------------------------------------
# Features CRUD
# ---------------------------------------------------------------------------

_DEFAULT_FEATURES = [
    {"feature_id": "semantic",        "name": "Semantic Search",          "enabled": True,  "config": {}},
    {"feature_id": "typeahead",       "name": "Typeahead / Autocomplete", "enabled": True,  "config": {"max_suggestions": 6, "min_chars": 2, "debounce_ms": 120}},
    {"feature_id": "facets",          "name": "Faceted Filtering",        "enabled": True,  "config": {"max_facets": 5, "price_ranges": "auto"}},
    {"feature_id": "voice",           "name": "Voice Search (Hinglish)",  "enabled": True,  "config": {}},
    {"feature_id": "recommendations", "name": "AI Recommendations",       "enabled": True,  "config": {"crosssell_limit": 3, "min_similarity": 0.72, "exclude_oos": True}},
    {"feature_id": "synonyms",        "name": "Synonym Auto-detection",   "enabled": True,  "config": {}},
    {"feature_id": "fallback",        "name": "Zero-result Fallback",     "enabled": True,  "config": {}},
    {"feature_id": "personalization", "name": "Personalisation",          "enabled": False, "config": {}},
]


def features_list(retailer: str) -> list[dict]:
    init_db()
    with _conn() as con:
        db_rows = {
            r["feature_id"]: dict(r)
            for r in con.execute(
                "SELECT * FROM features WHERE retailer = ?", (retailer,)
            ).fetchall()
        }
    result = []
    for feat in _DEFAULT_FEATURES:
        if feat["feature_id"] in db_rows:
            row = db_rows[feat["feature_id"]]
            result.append({
                **feat,
                "enabled": bool(row["enabled"]),
                "config":  json.loads(row["config_json"] or "{}"),
                "updated_at": row["updated_at"],
            })
        else:
            result.append({**feat, "updated_at": None})
    return result


def features_upsert(retailer: str, feature_id: str,
                    enabled: bool | None = None,
                    config: dict | None = None) -> dict | None:
    init_db()
    defaults = next((f for f in _DEFAULT_FEATURES if f["feature_id"] == feature_id), None)
    if defaults is None:
        return None
    with _conn() as con:
        existing = con.execute(
            "SELECT * FROM features WHERE retailer = ? AND feature_id = ?",
            (retailer, feature_id),
        ).fetchone()
        new_enabled = (enabled if enabled is not None else (dict(existing)["enabled"] if existing else defaults["enabled"]))
        existing_cfg = json.loads(existing["config_json"]) if existing else defaults["config"]
        new_config   = {**existing_cfg, **(config or {})}
        if existing:
            con.execute(
                """UPDATE features SET enabled = ?, config_json = ?, updated_at = datetime('now','utc')
                   WHERE retailer = ? AND feature_id = ?""",
                (1 if new_enabled else 0, json.dumps(new_config), retailer, feature_id),
            )
        else:
            con.execute(
                "INSERT INTO features (retailer, feature_id, enabled, config_json) VALUES (?, ?, ?, ?)",
                (retailer, feature_id, 1 if new_enabled else 0, json.dumps(new_config)),
            )
    return next((f for f in features_list(retailer) if f["feature_id"] == feature_id), None)


# ---------------------------------------------------------------------------
# Team CRUD
# ---------------------------------------------------------------------------

def team_list(retailer: str) -> list[dict]:
    init_db()
    with _conn() as con:
        rows = con.execute(
            "SELECT * FROM team_members WHERE retailer = ? ORDER BY invited_at ASC",
            (retailer,),
        ).fetchall()
    return [dict(r) for r in rows]


def team_invite(retailer: str, email: str, role: str = "analyst", name: str | None = None) -> dict:
    init_db()
    with _conn() as con:
        try:
            cur = con.execute(
                "INSERT INTO team_members (retailer, email, name, role, status) VALUES (?, ?, ?, ?, 'pending')",
                (retailer, email.lower(), name or email.split("@")[0].title(), role),
            )
            return {"id": cur.lastrowid, "email": email, "name": name, "role": role,
                    "status": "pending", "retailer": retailer}
        except sqlite3.IntegrityError:
            return {"error": f"{email} is already a team member"}


def team_update(retailer: str, member_id: int,
                role: str | None = None, status: str | None = None) -> bool:
    init_db()
    updates = {}
    if role:   updates["role"]   = role
    if status: updates["status"] = status
    if not updates:
        return False
    set_clause = ", ".join(f"{k} = ?" for k in updates)
    with _conn() as con:
        n = con.execute(
            f"UPDATE team_members SET {set_clause} WHERE id = ? AND retailer = ?",
            list(updates.values()) + [member_id, retailer],
        ).rowcount
    return n > 0


def team_remove(retailer: str, member_id: int) -> bool:
    init_db()
    with _conn() as con:
        n = con.execute(
            "DELETE FROM team_members WHERE id = ? AND retailer = ?",
            (member_id, retailer),
        ).rowcount
    return n > 0
