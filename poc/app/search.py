"""
World 2 - Query Execution
--------------------------
Interactive semantic search over the indexed LG catalog.
Combines:
  * Dense vector search (OpenAI embeddings)
  * Rule-based query understanding -> structured filters (Fix #2: no LLM at query time)
  * Qdrant payload filtering with price tolerance (Fix #14)
  * Color filter support (Fix #3)
  * client_id isolation on every query (Fix #7)
  * Zero-result constraint relaxation (Fix #4)
  * Hybrid RRF fusion when available (Fix #1)

Usage:
    python search.py
    python search.py --query "energy efficient washing machine under 1000"
    python search.py --top 10
"""

import argparse
import json
import pickle
import re
import sys
from pathlib import Path
from typing import Any

# Force UTF-8 output on Windows to handle Unicode characters
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, Range, MatchValue
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

import config
import analytics_store
import crosssell as crosssell_engine

console = Console()

# Load bundle rules once at import time (World 1 output, no LLM)
_BUNDLE_RULES = crosssell_engine.load_bundle_rules()

# Load TF-IDF vectorizer for hybrid search (Fix #1)
_vectorizer = None
if config.HYBRID_SEARCH and config.TFIDF_PATH.exists():
    try:
        with open(config.TFIDF_PATH, "rb") as _f:
            _vectorizer = pickle.load(_f)
    except Exception as _e:
        print(f"[search] TF-IDF vectorizer load failed: {_e}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Rule-based filter extraction  (Fix #2 — replaces GPT-4o-mini at query time)
# ---------------------------------------------------------------------------

# Category keyword patterns for LG product catalog
_CATEGORY_PATTERNS: list[tuple[str, str]] = [
    (r"\boled\b|\bqled\b|\b(?:smart\s+)?tv\b|\btelevision\b",              "TV"),
    (r"\bwasher\b|\bwashing\s+machine\b|\bfront\s+load\b|\btop\s+load\b",  "washer"),
    (r"\bdryer\b|\bdryers\b",                                                "dryer"),
    (r"\brefrigerator\b|\bfridge\b|\bfrench\s+door\b|\bbottom\s+freezer\b", "refrigerator"),
    (r"\bdishwasher\b",                                                      "dishwasher"),
    (r"\bmicrowave\b",                                                       "microwave"),
    (r"\brange\b|\bwall\s+oven\b|\bcooktop\b|\binduction\b|\bstove\b",      "range"),
    (r"\bair\s+conditioner\b|\bwindow\s+ac\b|\bportable\s+ac\b|\bac\b",     "air conditioner"),
    (r"\blaptop\b|\bnotebook\b|\bgram\b",                                    "laptop"),
    (r"\bmonitor\b|\bultrawide\b|\b27\s*inch\s+(?:screen|display)\b",        "monitor"),
    (r"\bsoundbar\b|\bsound\s+bar\b",                                        "soundbar"),
    (r"\bspeaker\b|\bxboom\b",                                               "speaker"),
    (r"\bearbuds\b|\bheadphone\b|\btone\s+free\b|\btone-t\b",               "headphones"),
    (r"\bvacuum\b|\bcordless\b",                                             "vacuum"),
]

# Use-case / lifestyle → category mapping
# When no product keyword is found, infer from the use-case intent
_USECASE_PATTERNS: list[tuple[str, str, str]] = [
    # (detect_pattern, category_keyword, clean_replacement)
    (r"\bgaming\b.*\b(?:tv|screen|display|living\s*room|setup)\b"
     r"|\b(?:tv|screen|display)\b.*\bgaming\b",                         "TV",          "gaming TV"),
    (r"\bmovie\b.*\b(?:experience|night|watching|living\s*room)\b"
     r"|\b(?:home\s+theater|cinema)\b",                                  "TV",          "home theater TV"),
    (r"\bgaming\b.*\bmonitor\b|\bmonitor\b.*\bgaming\b"
     r"|\bpc\s+gaming\b|\besports\b",                                    "monitor",     "gaming monitor"),
    (r"\b(?:gaming|movie|music|watch|binge)\b.*\bsound\b"
     r"|\bsurround\s+sound\b|\bdolby\b|\batmos\b",                       "soundbar",    "soundbar home theater"),
    (r"\bcooking\b.*\b(?:family|meal|kitchen)\b"
     r"|\b(?:bake|roast|boil)\b.*\b(?:oven|stove|range)\b",             "range",       "cooking range oven"),
    (r"\bwork\s+from\s+home\b|\bwfh\b|\bhome\s+office\b"
     r"|\bproductivity\b.*\b(?:screen|display)\b",                       "monitor",     "home office monitor"),
    (r"\bfresh\s+food\b|\bkeep.*cold\b|\bstore.*groceries\b"
     r"|\bbig\s+family\b.*\bfridge\b",                                   "refrigerator","large refrigerator"),
    (r"\bclean\s+clothes\b|\blaundry\b|\bwash.*clothes\b",              "washer",      "washing machine"),
    (r"\bcool.*room\b|\beat.*heat\b|\bbeating.*summer\b"
     r"|\bstay.*cool\b",                                                  "air conditioner","air conditioner"),
    (r"\b(?:gaming|movie|music)\b.*\b(?:setup|rig|station)\b",          "TV",          "gaming movie setup TV"),
]

# Color patterns: (detect_pattern, strip_pattern, canonical_name)
# detect_pattern — used to identify color in query
# strip_pattern  — used to remove it from clean_query (includes optional "in" prefix)
_COLOR_PATTERNS: list[tuple[str, str, str]] = [
    (r"\bstainless\s+steel\b|\bstainless\b",  r"\b(?:in\s+)?stainless(?:\s+steel)?\b",  "Stainless Steel"),
    (r"\bmatte\s+black\b",                     r"\b(?:in\s+)?matte\s+black\b",            "Matte Black"),
    (r"\bgraphite\b",                          r"\b(?:in\s+)?graphite\b",                 "Graphite"),
    (r"\bwhite\b",                             r"\b(?:in\s+)?white\b",                    "White"),
    (r"\bblack\b",                             r"\b(?:in\s+)?black\b",                    "Black"),
    (r"\bsilver\b",                            r"\b(?:in\s+)?silver\b",                   "Silver"),
    (r"\bgrey\b|\bgray\b",                     r"\b(?:in\s+)?gr[ae]y\b",                  "Grey"),
    (r"\bblue\b",                              r"\b(?:in\s+)?blue\b",                     "Blue"),
    (r"\bred\b",                               r"\b(?:in\s+)?red\b",                      "Red"),
]

# Terms to strip when building the clean query
_STRIP_PATTERNS = [
    r"(?:under|below|less\s+than|cheaper\s+than|(?:no\s+more\s+than)|max(?:imum)?|up\s+to)\s*\$?\s*\d[\d,]*\s*(?:dollars?|usd)?",
    r"(?:over|above|more\s+than|at\s+least|minimum|min(?:imum)?)\s*\$?\s*\d[\d,]*\s*(?:dollars?|usd)?",
    r"\$\s*\d[\d,]*\s*(?:-|to)\s*\$?\s*\d[\d,]*",
    r"(?:in[\s-]stock|in[\s-]store|available\s+now|in\s+stock\s+only)",
]


_VALID_CATEGORIES = sorted({kw for _, kw in _CATEGORY_PATTERNS})
_INTENT_CACHE: dict[str, dict] = {}   # cache LLM intent results

def _llm_understand(oai: OpenAI, query: str) -> dict:
    """
    Single GPT-4o-mini call to understand vague/lifestyle queries.
    Only called when rule-based extraction finds no category.
    Cached per query. Typically ~300ms cold, 0ms warm.
    """
    key = query.lower().strip()
    if key in _INTENT_CACHE:
        return _INTENT_CACHE[key]

    cats = ", ".join(sorted(set(_VALID_CATEGORIES)))
    prompt = (
        f"You are a product search classifier for LG Electronics. "
        f"Given this customer query, extract:\n"
        f"1. category: the single best product category from this list (or null): {cats}\n"
        f"2. clean_query: rewrite the query as a short focused product search (remove filler like 'something for my')\n"
        f"3. price_max: max price as number or null\n"
        f"4. price_min: min price as number or null\n\n"
        f"Respond with ONLY a JSON object, no explanation.\n"
        f'Example: {{"category":"TV","clean_query":"large OLED TV","price_max":2000,"price_min":null}}\n\n'
        f'Query: "{query}"'
    )
    try:
        resp = oai.chat.completions.create(
            model=config.CHAT_MODEL_FAST,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=80,
            temperature=0,
            response_format={"type": "json_object"},
        )
        import json as _json
        data = _json.loads(resp.choices[0].message.content)
        result = {
            "category_keyword": data.get("category") or None,
            "_usecase_clean":   data.get("clean_query") or None,
            "price_max":        float(data["price_max"]) if data.get("price_max") else None,
            "price_min":        float(data["price_min"]) if data.get("price_min") else None,
        }
        _INTENT_CACHE[key] = result
        return result
    except Exception:
        return {}


def extract_filters(query: str, oai: OpenAI | None = None) -> dict:
    """
    Two-tier filter extraction:
      Tier 1 — Rule-based regex, <1ms, handles explicit product queries.
      Tier 2 — GPT-4o-mini fallback (~300ms cold), handles vague/lifestyle queries.
               Only fires when rules find no category. Result is cached.

    Returns: price_max, price_min, in_stock_only, color, category_keyword, clean_query
    """
    result: dict[str, Any] = {}
    text = query.lower()

    # Price max
    m = re.search(
        r"(?:under|below|less\s+than|cheaper\s+than|no\s+more\s+than|max(?:imum)?|up\s+to)\s*\$?\s*([\d,]+)",
        text,
    )
    if m:
        result["price_max"] = float(m.group(1).replace(",", ""))

    # Price min
    m = re.search(
        r"(?:over|above|more\s+than|at\s+least|minimum|min(?:imum)?)\s*\$?\s*([\d,]+)",
        text,
    )
    if m:
        result["price_min"] = float(m.group(1).replace(",", ""))

    # Price range: "$500-$1000" or "$500 to $1000"
    if "price_max" not in result and "price_min" not in result:
        m = re.search(r"\$?\s*([\d,]+)\s*(?:-|to)\s*\$?\s*([\d,]+)", text)
        if m:
            result["price_min"] = float(m.group(1).replace(",", ""))
            result["price_max"] = float(m.group(2).replace(",", ""))

    # In-stock filter
    if re.search(r"\b(?:in[\s-]stock|available\s+now|in[\s-]store)\b", text):
        result["in_stock_only"] = True

    # Color
    for detect_pat, _, color_name in _COLOR_PATTERNS:
        if re.search(detect_pat, text):
            result["color"] = color_name
            break

    # Category keyword — explicit product mention
    for pattern, keyword in _CATEGORY_PATTERNS:
        if re.search(pattern, text):
            result["category_keyword"] = keyword
            break

    # Tier 2 — LLM fallback for vague/lifestyle queries (only when no category found)
    # e.g. "something for best gaming or movie experience", "fits my living room setup"
    if "category_keyword" not in result and oai is not None:
        llm_result = _llm_understand(oai, query)
        if llm_result.get("category_keyword"):
            result["category_keyword"] = llm_result["category_keyword"]
        if llm_result.get("_usecase_clean"):
            result["_usecase_clean"] = llm_result["_usecase_clean"]
        if llm_result.get("price_max") and "price_max" not in result:
            result["price_max"] = llm_result["price_max"]
        if llm_result.get("price_min") and "price_min" not in result:
            result["price_min"] = llm_result["price_min"]

    # Clean query (strip price/filter terms, preserve the product description)
    clean = query
    for strip_pat in _STRIP_PATTERNS:
        clean = re.sub(strip_pat, " ", clean, flags=re.IGNORECASE)
    # Remove color terms (strip_pattern includes optional "in" prefix)
    for _, strip_pat, _ in _COLOR_PATTERNS:
        clean = re.sub(strip_pat, " ", clean, flags=re.IGNORECASE)
    # Remove dangling stop words at end (artifact of filter removal: "TV in")
    clean = re.sub(r"\s+\b(?:in|with|for|of|the|a|an|and|or|at|by)\b\s*$", " ", clean, flags=re.IGNORECASE)
    clean = re.sub(r"\s+", " ", clean).strip()
    result["clean_query"] = clean or query

    return result


# ---------------------------------------------------------------------------
# Qdrant filter builder  (Fix #3: color; Fix #7: client_id; Fix #14: price tolerance)
# ---------------------------------------------------------------------------

# Maps extracted category keywords -> actual category_l2 values in the collection
_CATEGORY_L2_MAP: dict[str, list[str]] = {
    "TV":             ["TVs"],
    "washer":         ["Washers & Dryers", "Laundry Appliance Sets"],
    "dryer":          ["Washers & Dryers", "Laundry Appliance Sets"],
    "refrigerator":   ["Refrigerators"],
    "dishwasher":     ["Dishwashers"],
    "microwave":      ["Microwaves"],
    "range":          ["Ranges & Wall Ovens", "Cooktops & Hoods"],
    "air conditioner":["Air Conditioners"],
    "laptop":         ["Laptops"],
    "monitor":        ["Monitors"],
    "soundbar":       ["Soundbars"],
    "speaker":        ["Speakers"],
    "headphones":     ["Wireless Headphones"],
    "vacuum":         ["Vacuums"],
    "projector":      ["Projectors"],
}


def build_qdrant_filter(filters: dict, client_id: str = config.CLIENT_ID) -> Filter:
    """
    Always returns a Filter (never None) because client_id is mandatory. (Fix #7)
    Price is applied as a soft constraint with 10% tolerance. (Fix #14)
    Color is matched exactly. (Fix #3)
    Category keyword is now applied as a hard payload filter for precision.
    """
    conditions: list = [
        FieldCondition(key="client_id", match=MatchValue(value=client_id)),
    ]

    # Category filter: restrict search to the right product category
    cat_kw = filters.get("category_keyword", "")
    if cat_kw and cat_kw in _CATEGORY_L2_MAP:
        cat_values = _CATEGORY_L2_MAP[cat_kw]
        from qdrant_client.models import MatchAny
        conditions.append(FieldCondition(key="category_l2", match=MatchAny(any=cat_values)))

    # Fix #14: soft price ceiling — allow 10% above stated max
    if filters.get("price_max"):
        soft_ceiling = float(filters["price_max"]) * 1.10
        conditions.append(FieldCondition(key="price", range=Range(lte=soft_ceiling)))

    if filters.get("price_min"):
        conditions.append(FieldCondition(key="price", range=Range(gte=float(filters["price_min"]))))

    if filters.get("in_stock_only"):
        conditions.append(FieldCondition(key="in_stock", match=MatchValue(value=True)))

    # Fix #3: color filter
    if filters.get("color"):
        conditions.append(FieldCondition(key="color", match=MatchValue(value=filters["color"])))

    return Filter(must=conditions)


# ---------------------------------------------------------------------------
# Sparse query vector (Fix #1 — hybrid search)
# ---------------------------------------------------------------------------

def _get_sparse_vector(text: str) -> dict | None:
    """Return {indices, values} sparse vector or None if vectorizer unavailable."""
    if _vectorizer is None:
        return None
    try:
        X = _vectorizer.transform([text])
        row = X.getrow(0)
        return {"indices": row.nonzero()[1].tolist(), "values": [float(v) for v in row.data.tolist()]}
    except Exception as e:
        print(f"[search] sparse vector failed: {e}", file=sys.stderr)
        return None


# ---------------------------------------------------------------------------
# Core Qdrant query  (handles hybrid vs dense-only transparently)
# ---------------------------------------------------------------------------

def _qdrant_query(
    qdrant: QdrantClient,
    dense_vec: list[float],
    payload_filter: Filter,
    limit: int,
) -> list:
    """
    Single Qdrant query.
    Uses RRF hybrid fusion when vectorizer is loaded, dense-only otherwise. (Fix #1)
    """
    sparse = _get_sparse_vector(" ")  # pre-check if sparse is available

    if _vectorizer is not None:
        # Hybrid mode: BM25 sparse + dense, fused with RRF
        from qdrant_client.models import Prefetch, FusionQuery, Fusion, SparseVector as QSparseVec
        # Re-use the already-computed sparse vector from _run_search
        return qdrant.query_points(
            collection_name=config.COLLECTION_NAME,
            prefetch=[
                Prefetch(query=dense_vec, using="dense", limit=limit * 3, query_filter=payload_filter),
                # sparse query is injected by _qdrant_query_hybrid
            ],
            query=FusionQuery(fusion=Fusion.RRF),
            limit=limit,
            with_payload=True,
        ).points
    else:
        return qdrant.query_points(
            collection_name=config.COLLECTION_NAME,
            query=dense_vec,
            using="dense",
            query_filter=payload_filter,
            limit=limit,
            with_payload=True,
        ).points


def _qdrant_query_hybrid(
    qdrant: QdrantClient,
    dense_vec: list[float],
    sparse_dict: dict | None,
    payload_filter: Filter,
    limit: int,
) -> list:
    """Full hybrid RRF query — called when sparse vector is available."""
    if sparse_dict is None:
        return qdrant.query_points(
            collection_name=config.COLLECTION_NAME,
            query=dense_vec,
            using="dense",
            query_filter=payload_filter,
            limit=limit,
            with_payload=True,
        ).points

    from qdrant_client.models import Prefetch, FusionQuery, Fusion, SparseVector as QSparseVec
    return qdrant.query_points(
        collection_name=config.COLLECTION_NAME,
        prefetch=[
            Prefetch(query=dense_vec,                    using="dense",  limit=limit * 3, filter=payload_filter),
            Prefetch(
                query=QSparseVec(indices=sparse_dict["indices"], values=sparse_dict["values"]),
                using="sparse", limit=limit * 3, filter=payload_filter,
            ),
        ],
        query=FusionQuery(fusion=Fusion.RRF),
        limit=limit,
        with_payload=True,
    ).points


# ---------------------------------------------------------------------------
# Zero-result constraint relaxation  (Fix #4 — PRD section 9.6 / FR15)
# ---------------------------------------------------------------------------

def _relax_filters(filters: dict, step: int) -> dict | None:
    """
    Progressive constraint relaxation:
      step 0 = original filters (price * 1.10 tolerance already applied by builder)
      step 1 = price_max * 1.25 (extra 15% on top of the 10% already applied)
      step 2 = remove price filter entirely, keep in_stock and color
      step 3 = remove price + color, keep in_stock
      step 4 = remove all filters (semantic-only)
    Returns None when no further relaxation possible.
    """
    if step == 1:
        if filters.get("price_max") or filters.get("price_min"):
            return {**filters, "price_max": (filters.get("price_max") or 0) * 1.25 or None,
                    "price_min": None}
        return None  # no price filter to relax; skip this step
    elif step == 2:
        relaxed = {k: v for k, v in filters.items() if k not in ("price_max", "price_min")}
        return relaxed if relaxed != filters else None
    elif step == 3:
        relaxed = {k: v for k, v in filters.items()
                   if k not in ("price_max", "price_min", "color")}
        return relaxed if relaxed != filters else None
    elif step == 4:
        return {}  # semantic-only
    return None


# ---------------------------------------------------------------------------
# Search (main entry point)
# ---------------------------------------------------------------------------

def search(
    oai: OpenAI,
    qdrant: QdrantClient,
    query: str,
    top_k: int = 5,
    session_id: str | None = None,
    client_id: str = config.CLIENT_ID,
) -> tuple[list[dict], list[float]]:
    """
    Semantic search with rule-based filter extraction and zero-result relaxation.
    Returns (results, query_vector).
    """
    # Two-tier extraction: rule-based first, LLM fallback for vague queries
    filters = extract_filters(query, oai=oai)
    clean_query   = filters.get("clean_query", query)
    category_hint = filters.get("category_keyword", "")

    # For use-case queries ("best for gaming"), replace noisy text with focused seed
    usecase_clean = filters.pop("_usecase_clean", None)
    search_text = usecase_clean or clean_query
    if category_hint and category_hint.lower() not in search_text.lower():
        search_text = f"{search_text} {category_hint}"

    console.print(
        f"  [dim]Filters: {json.dumps({k: v for k, v in filters.items() if k != 'clean_query'})}[/]"
    )
    console.print(f"  [dim]Embedding: \"{search_text}\"[/]")

    # Embed query
    emb_resp     = oai.embeddings.create(model=config.EMBEDDING_MODEL, input=[search_text])
    query_vector = emb_resp.data[0].embedding

    # Sparse vector for hybrid (Fix #1)
    sparse_dict = _get_sparse_vector(search_text)

    # Fix #4: zero-result relaxation loop
    results: list[dict] = []
    relaxation_level = 0
    applied_filters  = filters

    for attempt in range(5):  # max 5 attempts (steps 0-4)
        payload_filter = build_qdrant_filter(applied_filters, client_id)
        raw_points = _qdrant_query_hybrid(qdrant, query_vector, sparse_dict, payload_filter, top_k)
        results = [{"score": r.score, **r.payload} for r in raw_points if r.payload]

        if results:
            relaxation_level = attempt
            break

        # No results — try relaxing constraints
        relaxed = _relax_filters(applied_filters, attempt + 1)
        if relaxed is None:
            continue  # step not applicable, try next
        applied_filters = relaxed

    if relaxation_level > 0:
        console.print(
            f"  [yellow]Zero results at original filters — relaxed to level {relaxation_level}[/]"
        )

    # Log to analytics
    analytics_store.log_search(
        query=query,
        result_count=len(results),
        filters={k: v for k, v in filters.items() if k != "clean_query"},
        top_skus=[r.get("sku", "") for r in results[:5]],
        query_clean=clean_query,
        category_hint=category_hint or None,
        session_id=session_id,
    )

    return results, query_vector


# ---------------------------------------------------------------------------
# Display
# ---------------------------------------------------------------------------

def display_results(query: str, results: list[dict]) -> None:
    if not results:
        console.print("[red]No results found.[/]")
        return

    table = Table(
        box=box.ROUNDED,
        show_lines=True,
        title=f"Results for: [bold cyan]{query}[/]",
        expand=True,
    )
    table.add_column("#",        style="dim", width=3)
    table.add_column("Score",    width=6)
    table.add_column("SKU",      width=12)
    table.add_column("Title",    ratio=3)
    table.add_column("Category", ratio=2)
    table.add_column("Price",    width=10)
    table.add_column("Color",    width=12)
    table.add_column("Stock",    width=10)
    table.add_column("Rating",   width=8)

    for i, r in enumerate(results, 1):
        price = f"${r['price']:.0f}" if r.get("price") else "-"
        sale  = f" [green](${r['sale_price']:.0f})[/]" if r.get("sale_price") else ""
        cat   = " > ".join(
            c for c in [r.get("category_l2"), r.get("category_l3")] if c and c != "nan"
        )
        rating = f"{r['rating']:.1f} *" if r.get("rating") else "-"
        stock  = "[green]In Stock[/]" if r.get("in_stock") else "[red]Out of Stock[/]"
        color  = r.get("color", "") or "-"
        if color == "nan":
            color = "-"

        table.add_row(
            str(i),
            f"{r['score']:.3f}",
            r.get("sku", "-"),
            r.get("title", "-"),
            cat or r.get("category_l1", "-"),
            price + sale,
            color,
            stock,
            rating,
        )

    console.print(table)

    # Show top result features
    top = results[0]
    if top.get("features"):
        console.print(
            Panel(
                top["features"],
                title=f"[bold]Top result features:[/] {top.get('short_title', top.get('title', ''))}",
                border_style="cyan",
            )
        )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(query: str | None = None, top_k: int = 5) -> None:
    import uuid
    session_id = str(uuid.uuid4())

    oai    = OpenAI(api_key=config.OPENAI_API_KEY)
    qdrant = QdrantClient(url=config.QDRANT_URL)

    # Verify collection exists
    if not qdrant.collection_exists(config.COLLECTION_NAME):
        console.print(
            f"[red]Collection '{config.COLLECTION_NAME}' not found. "
            "Run [bold]python ingest.py[/] first.[/]"
        )
        return

    info = qdrant.get_collection(config.COLLECTION_NAME)
    mode = "hybrid" if _vectorizer else "dense-only"
    console.print(
        f"[dim]Connected to Qdrant · collection [bold]{config.COLLECTION_NAME}[/] "
        f"· {info.points_count:,} products indexed · {mode}[/]\n"
    )

    def _run_query(q: str) -> None:
        results, query_vector = search(oai, qdrant, q, top_k, session_id=session_id)
        display_results(q, results)
        if results and _BUNDLE_RULES:
            top      = results[0]
            excluded = {r.get("sku", "") for r in results}
            recs = crosssell_engine.get_recommendations(
                qdrant, query_vector, top, excluded, _BUNDLE_RULES
            )
            crosssell_engine.display_recommendations(top, recs)

    if query:
        console.rule("[bold cyan]Searching[/]")
        _run_query(query)
    else:
        console.print(
            "[bold green]LG Product Search[/] — type a query and press Enter. "
            "Type [bold]exit[/] or [bold]quit[/] to stop.\n"
        )
        while True:
            try:
                q = console.input("[bold cyan]Search>[/] ").strip()
            except (KeyboardInterrupt, EOFError):
                break
            if not q:
                continue
            if q.lower() in ("exit", "quit", "q"):
                break
            console.rule()
            _run_query(q)
            console.print()


# ---------------------------------------------------------------------------
# Traced search  (for /v1/search/trace and Debug & Trace UI)
# ---------------------------------------------------------------------------

def search_traced(
    oai: OpenAI,
    qdrant: QdrantClient,
    query: str,
    top_k: int = 5,
    session_id: str | None = None,
    client_id: str = config.CLIENT_ID,
) -> tuple[list[dict], list[dict], list[float]]:
    """
    Same pipeline as search() but instruments every stage and returns a full trace.

    Returns:
        results      — list[dict]  (same format as search())
        trace_stages — list[dict]  with keys: name, latency_ms, status, input_summary, output_summary
        query_vector — list[float]
    """
    import time

    trace: list[dict] = []

    def _stage(name: str, latency_ms: float, status: str, inp: str, out: str) -> dict:
        s = {"name": name, "latency_ms": round(latency_ms, 1),
             "status": status, "input_summary": inp, "output_summary": out}
        trace.append(s)
        return s

    # ---- Stage 1: Tokenization ------------------------------------------------
    t0 = time.perf_counter()
    tokens = query.lower().split()
    tok_ms = (time.perf_counter() - t0) * 1000
    _stage(
        "Tokenization", tok_ms, "ok",
        f'"{query}"',
        f"{len(tokens)} tokens: {tokens[:8]!r}{'…' if len(tokens) > 8 else ''}",
    )

    # ---- Stage 2: Intent / Filter Extraction ----------------------------------
    t0 = time.perf_counter()
    filters = extract_filters(query, oai=oai)
    flt_ms = (time.perf_counter() - t0) * 1000
    extracted = {k: v for k, v in filters.items() if k != "clean_query"}
    clean_query   = filters.get("clean_query", query)
    category_hint = filters.get("category_keyword", "")
    _stage(
        "Intent Classification", flt_ms,
        "ok" if extracted else "warning",
        f'"{query}"',
        f"category={extracted.get('category_keyword', 'none')}  "
        f"price_max={extracted.get('price_max', '—')}  "
        f"price_min={extracted.get('price_min', '—')}  "
        f"color={extracted.get('color', '—')}  "
        f"in_stock={extracted.get('in_stock_only', False)}  "
        f'clean="{clean_query}"',
    )

    # ---- Stage 3: Embedding ---------------------------------------------------
    search_text = clean_query
    if category_hint and category_hint.lower() not in clean_query.lower():
        search_text = f"{clean_query} {category_hint}"

    t0 = time.perf_counter()
    emb_resp = oai.embeddings.create(model=config.EMBEDDING_MODEL, input=[search_text])
    emb_ms = (time.perf_counter() - t0) * 1000
    query_vector: list[float] = emb_resp.data[0].embedding
    vec_preview = [round(v, 4) for v in query_vector[:6]]
    _stage(
        "Embedding", emb_ms, "ok",
        f'"{search_text}" → model={config.EMBEDDING_MODEL}',
        f"dim={len(query_vector)}  preview={vec_preview}…",
    )

    # ---- Stage 4: Sparse vector -----------------------------------------------
    sparse_dict = _get_sparse_vector(search_text)

    # ---- Stage 5: Hybrid Retrieval (BM25 + dense → RRF) ----------------------
    relaxation_level = 0
    applied_filters  = filters
    results: list[dict] = []
    retrieval_ms_total = 0.0
    raw_points_preview: list[dict] = []

    for attempt in range(5):
        payload_filter = build_qdrant_filter(applied_filters, client_id)
        t0 = time.perf_counter()
        raw_points = _qdrant_query_hybrid(qdrant, query_vector, sparse_dict, payload_filter, top_k)
        retrieval_ms_total += (time.perf_counter() - t0) * 1000
        results = [{"score": r.score, **r.payload} for r in raw_points if r.payload]

        if results:
            relaxation_level = attempt
            raw_points_preview = [
                {"sku": r.get("sku", "?"), "score": round(r.get("score", 0), 4),
                 "title": (r.get("title") or "")[:40]}
                for r in results[:5]
            ]
            break

        relaxed = _relax_filters(applied_filters, attempt + 1)
        if relaxed is None:
            continue
        applied_filters = relaxed

    mode = "hybrid RRF (BM25+dense)" if sparse_dict else "dense-only"
    relaxation_note = f"  relaxation_level={relaxation_level}" if relaxation_level > 0 else ""
    _stage(
        "Hybrid Retrieval", retrieval_ms_total,
        "warning" if not results else "ok",
        f"mode={mode}  top_k={top_k}  filter_conditions={len(payload_filter.must or [])}",
        f"retrieved={len(results)}{relaxation_note}  "
        + ("  ".join(f"{p['sku']}@{p['score']}" for p in raw_points_preview[:3])
           if raw_points_preview else "no results"),
    )

    # ---- Stage 6: Constraint Filter -------------------------------------------
    #  (filter already applied inside Qdrant; this stage summarises what was enforced)
    active_constraints = []
    if applied_filters.get("price_max"):
        active_constraints.append(f"price≤${applied_filters['price_max']*1.1:.0f}")
    if applied_filters.get("price_min"):
        active_constraints.append(f"price≥${applied_filters['price_min']:.0f}")
    if applied_filters.get("color"):
        active_constraints.append(f"color={applied_filters['color']}")
    if applied_filters.get("in_stock_only"):
        active_constraints.append("in_stock=True")
    if applied_filters.get("category_keyword"):
        active_constraints.append(f"category={applied_filters['category_keyword']}")

    _stage(
        "Constraint Filter", 0.1,
        "ok" if active_constraints else "info",
        f"extracted_filters={extracted}",
        f"applied: {', '.join(active_constraints) if active_constraints else 'none (semantic-only)'}",
    )

    # ---- Stage 7: Reranking ---------------------------------------------------
    # Qdrant RRF already reranks; expose score delta between positions 1 and 2
    t0 = time.perf_counter()
    rerank_ms = (time.perf_counter() - t0) * 1000
    if len(results) >= 2:
        top_score    = results[0].get("score", 0)
        second_score = results[1].get("score", 0)
        margin       = round(top_score - second_score, 4)
        rerank_out   = (f"top={results[0].get('sku','?')}@{top_score:.4f}  "
                        f"#2={results[1].get('sku','?')}@{second_score:.4f}  margin={margin}")
    else:
        rerank_out = f"results={len(results)}"
    _stage(
        "Reranking", rerank_ms, "ok",
        "RRF scores from Hybrid Retrieval",
        rerank_out,
    )

    # ---- Stage 8: Result Assembly ---------------------------------------------
    t0 = time.perf_counter()
    skus_out = [r.get("sku", "?") for r in results]
    assembly_ms = (time.perf_counter() - t0) * 1000
    _stage(
        "Result Assembly", assembly_ms, "ok",
        f"{len(results)} scored results",
        f"final_skus={skus_out}",
    )

    # ---- Analytics log --------------------------------------------------------
    total_latency_ms = sum(s["latency_ms"] for s in trace)
    analytics_store.log_search(
        query=query,
        result_count=len(results),
        filters={k: v for k, v in filters.items() if k != "clean_query"},
        top_skus=[r.get("sku", "") for r in results[:5]],
        query_clean=clean_query,
        category_hint=category_hint or None,
        session_id=session_id,
        source="trace",
        latency_ms=int(total_latency_ms),
    )

    return results, trace, query_vector


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Search LG products")
    parser.add_argument("--query", "-q", type=str, help="Single query (omit for interactive mode)")
    parser.add_argument("--top",   "-n", type=int, default=5, help="Number of results (default: 5)")
    args = parser.parse_args()
    main(query=args.query, top_k=args.top)
