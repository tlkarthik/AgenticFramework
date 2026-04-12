"""
POST /v1/search  — AI-powered product search API  (PRD section 5, Journey 5)
-----------------------------------------------------------------------------
Wraps the full POC pipeline into a REST API:
  - Semantic search (OpenAI embeddings + Qdrant)
  - Query understanding (GPT-4o-mini filter extraction)
  - Cross-sell + upsell recommendations (bundle rules, no LLM at runtime)
  - Analytics event logging (SQLite)
  - API key auth (retailer-scoped)
  - OpenAPI spec auto-generated at /docs

Run:
    uvicorn api:app --reload --port 8000

Endpoints:
    POST /v1/search          Main search
    POST /v1/click           Log a click event
    GET  /v1/health          Liveness + index stats
    GET  /v1/analytics       Dashboard summary
    GET  /v1/catalog         Category + attribute registry summary
    GET  /docs               Interactive OpenAPI UI
    GET  /openapi.json       Machine-readable spec
    GET  /                   Product Search UI
    POST /v1/assist          Streaming AI commentary (SSE)
"""

import sys
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from openai import OpenAI, AsyncOpenAI
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue, Range

import analytics_store
import config
import crosssell as crosssell_engine
from search import extract_filters, build_qdrant_filter

# ---------------------------------------------------------------------------
# Two-layer cache  (PRD: ≤200ms warm, ≤800ms cold)
#   _embed_cache  : query_text -> vector  (embedding API is ~400ms cold)
#   _filter_cache : raw_query  -> filters (GPT-4o-mini is ~1s cold)
# In production: Redis with TTL per retailer.
# ---------------------------------------------------------------------------
_embed_cache:  dict[str, list[float]] = {}
_filter_cache: dict[str, dict]        = {}

# ---------------------------------------------------------------------------
# API key store  (in production: PostgreSQL retailer table + RLS)
# ---------------------------------------------------------------------------

_API_KEYS: dict[str, str] = {
    "lg-demo-key-poc": "lg-electronics",
    "dev-key-001":     "dev-sandbox",
}


# ---------------------------------------------------------------------------
# Lifespan — shared resources initialised once at startup
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.oai          = OpenAI(api_key=config.OPENAI_API_KEY)
    app.state.qdrant       = QdrantClient(url=config.QDRANT_URL)
    app.state.bundle_rules = crosssell_engine.load_bundle_rules()
    analytics_store.init_db()
    # Pre-warm OpenAI lazy imports so first request doesn't pay import overhead
    _ = app.state.oai.embeddings
    _ = app.state.oai.chat
    print(f"  Qdrant  : {config.QDRANT_URL}")
    print(f"  Collection : {config.COLLECTION_NAME}")
    info = app.state.qdrant.get_collection(config.COLLECTION_NAME)
    print(f"  Products: {info.points_count:,} indexed")
    print(f"  Bundle rules: {len(app.state.bundle_rules)} categories")
    yield


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(
    title="LG Product Search API",
    description=(
        "AI-powered semantic search, query understanding, and cross-sell recommendations "
        "for the LG electronics catalog. Built on OpenAI embeddings + Qdrant vector search."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Auth dependency
# ---------------------------------------------------------------------------

async def get_retailer(x_api_key: str = Header(..., description="Retailer API key")):
    # Check hardcoded keys first (POC bootstrap), then DB-backed keys
    retailer = _API_KEYS.get(x_api_key) or analytics_store.apikey_lookup(x_api_key)
    if not retailer:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return retailer


# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------

class SearchRequest(BaseModel):
    query:      str             = Field(...,  min_length=1, description="Natural language search query", examples=["OLED 55 inch TV under 2000"])
    top_k:      int             = Field(5,    ge=1, le=20, description="Number of results to return")
    session_id: str | None      = Field(None, description="Session identifier for analytics (auto-generated if omitted)")
    filters:    dict | None     = Field(None, description="Override auto-extracted filters: price_max, price_min, in_stock_only")


class ProductResult(BaseModel):
    rank:            int
    score:           float
    sku:             str
    title:           str
    short_title:     str | None
    category:        str | None
    price:           float | None
    sale_price:      float | None
    color:           str | None
    availability:    str | None
    in_stock:        bool
    rating:          float | None
    rating_count:    int | None
    features:        str | None
    image_url:       str | None
    pdp_url:         str | None
    extracted_attrs: dict | None


class RecommendationItem(BaseModel):
    rec_type:  str          = Field(..., description="upsell | cross_sell")
    sku:       str
    title:     str
    category:  str | None
    price:     float | None
    sale_price:float | None
    rating:    float | None
    image_url: str | None   = None
    pdp_url:   str | None   = None
    intent:    str | None   = Field(None, description="Why this product is recommended")


class SearchResponse(BaseModel):
    query:           str
    query_clean:     str
    filters_applied: dict
    latency_ms:      int
    tokens_used:     int
    result_count:    int
    zero_result:     bool
    session_id:      str
    results:         list[ProductResult]
    recommendations: dict[str, list[RecommendationItem]]


class ClickRequest(BaseModel):
    session_id:  str
    query:       str
    clicked_sku: str
    rank:        int = 1


class ClickResponse(BaseModel):
    logged: bool


class HealthResponse(BaseModel):
    status:          str
    qdrant:          str
    products_indexed:int
    collection:      str
    bundle_rules:    int
    version:         str


class AnalyticsResponse(BaseModel):
    period_days:     int
    total_searches:  int
    sessions:        int
    unique_queries:  int
    zero_result_rate:float | None
    ctr_pct:         float | None
    avg_results:     float | None
    session_depth:   float
    top_queries:     list[dict]
    zero_result_gaps:list[dict]
    trending:        list[dict]
    top_products:    list[dict]


class CatalogResponse(BaseModel):
    total_products: int
    categories:     list[dict]


class AssistProduct(BaseModel):
    title:     str
    price:     float | None = None
    sale_price:float | None = None
    category:  str  | None = None
    rating:    float| None = None
    sku:       str  | None = None

class AssistRequest(BaseModel):
    query:        str
    results:      list[AssistProduct] = []
    zero_result:  bool = False


# ---------------------------------------------------------------------------
# Core search helper  (sync — FastAPI runs in threadpool)
# ---------------------------------------------------------------------------

def _run_search(
    request: SearchRequest,
    oai: OpenAI,
    qdrant: QdrantClient,
    bundle_rules: dict,
    session_id: str,
) -> SearchResponse:
    t0 = time.perf_counter()

    # Steps 1+2 — query understanding + embedding (both cached after first call)
    cache_key = request.query.strip().lower()

    # Two-tier extraction: rules first, LLM fallback for vague queries (cached)
    auto_filters = _filter_cache.get(cache_key) or extract_filters(request.query, oai=oai)
    if cache_key not in _filter_cache:
        _filter_cache[cache_key] = auto_filters

    if request.filters:
        auto_filters = {**auto_filters, **request.filters}

    clean_query   = auto_filters.get("clean_query", request.query)
    category_hint = auto_filters.get("category_keyword", "")
    usecase_clean = auto_filters.pop("_usecase_clean", None)
    search_text   = usecase_clean or clean_query
    if category_hint and category_hint.lower() not in search_text.lower():
        search_text = f"{search_text} {category_hint}"

    tokens_used = 0
    if search_text in _embed_cache:
        query_vector = _embed_cache[search_text]
    else:
        emb_resp     = oai.embeddings.create(model=config.EMBEDDING_MODEL, input=[search_text])
        query_vector = emb_resp.data[0].embedding
        tokens_used  = emb_resp.usage.total_tokens
        _embed_cache[search_text] = query_vector

    # Step 3 — payload filter (Fix #7: client_id always included)
    payload_filter = build_qdrant_filter(auto_filters, client_id=config.CLIENT_ID)

    # Step 4 — vector search (hybrid or dense-only)
    from search import _get_sparse_vector, _qdrant_query_hybrid
    sparse_dict = _get_sparse_vector(search_text)
    raw_results = _qdrant_query_hybrid(qdrant, query_vector, sparse_dict, payload_filter, request.top_k)

    # Step 5 — build ProductResult list
    results: list[ProductResult] = []
    for rank, r in enumerate(raw_results, 1):
        p = r.payload
        cat = " > ".join(
            c for c in [p.get("category_l2"), p.get("category_l3")]
            if c and c != "nan"
        ) or p.get("category_l1", "")
        results.append(ProductResult(
            rank=rank,
            score=round(r.score, 4),
            sku=p.get("sku", ""),
            title=p.get("title", ""),
            short_title=p.get("short_title") or None,
            category=cat or None,
            price=p.get("price"),
            sale_price=p.get("sale_price"),
            color=p.get("color") if p.get("color") not in (None, "nan", "") else None,
            availability=p.get("availability"),
            in_stock=bool(p.get("in_stock")),
            rating=p.get("rating"),
            rating_count=p.get("rating_count"),
            features=p.get("features") or None,
            image_url=p.get("image_url") or None,
            pdp_url=p.get("pdp_url") or None,
            extracted_attrs=p.get("extracted_attrs") or None,
        ))

    # Step 6 — recommendations (no LLM — pure Qdrant)
    recs_raw: dict[str, list[RecommendationItem]] = {"upsell": [], "cross_sell": []}
    if results:
        top_payload = raw_results[0].payload
        excluded    = {r.payload.get("sku", "") for r in raw_results}
        recs        = crosssell_engine.get_recommendations(
            qdrant, query_vector, top_payload, excluded, bundle_rules
        )
        for rec_type, items in recs.items():
            for item in items:
                recs_raw[rec_type].append(RecommendationItem(
                    rec_type=item.get("_rec_type", rec_type),
                    sku=item.get("sku", ""),
                    title=item.get("title", ""),
                    category=item.get("category_l2") or None,
                    price=item.get("price"),
                    sale_price=item.get("sale_price"),
                    rating=item.get("rating"),
                    image_url=item.get("image_url") or None,
                    pdp_url=item.get("pdp_url") or None,
                    intent=item.get("_rec_intent") or None,
                ))

    # Step 7 — analytics logging (fire-and-forget, never raises)
    filters_for_log = {k: v for k, v in auto_filters.items() if k != "clean_query"}
    latency_ms = int((time.perf_counter() - t0) * 1000)
    analytics_store.log_search(
        query=request.query,
        result_count=len(results),
        filters=filters_for_log,
        top_skus=[r.sku for r in results[:5]],
        query_clean=clean_query,
        category_hint=category_hint or None,
        session_id=session_id,
        source="api",
        tokens_used=tokens_used,
        latency_ms=latency_ms,
    )

    return SearchResponse(
        query=request.query,
        query_clean=clean_query,
        filters_applied=filters_for_log,
        latency_ms=latency_ms,
        tokens_used=tokens_used,
        result_count=len(results),
        zero_result=len(results) == 0,
        session_id=session_id,
        results=results,
        recommendations=recs_raw,
    )


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.post(
    "/v1/search",
    response_model=SearchResponse,
    summary="Semantic product search",
    tags=["Search"],
)
def search(
    body: SearchRequest,
    request: Request,
    retailer: str = Depends(get_retailer),
):
    """
    Natural language product search with automatic query understanding,
    payload filtering, and cross-sell / upsell recommendations.

    - **query**: plain English (or filter-laden) query
    - **top_k**: how many results to return (1–20)
    - **session_id**: pass your own or omit to auto-generate
    - **filters**: optional override for `price_max`, `price_min`, `in_stock_only`
    """
    session_id = body.session_id or str(uuid.uuid4())
    return _run_search(
        body,
        request.app.state.oai,
        request.app.state.qdrant,
        request.app.state.bundle_rules,
        session_id,
    )


@app.post(
    "/v1/click",
    response_model=ClickResponse,
    summary="Log a product click",
    tags=["Search"],
)
def log_click(body: ClickRequest):
    """Record that a consumer clicked a result — used for CTR analytics."""
    analytics_store.log_click(
        query=body.query,
        clicked_sku=body.clicked_sku,
        rank=body.rank,
        session_id=body.session_id,
    )
    return ClickResponse(logged=True)


@app.get(
    "/v1/health",
    response_model=HealthResponse,
    summary="API health check",
    tags=["System"],
)
def health(request: Request):
    """Returns liveness status and index statistics."""
    try:
        info = request.app.state.qdrant.get_collection(config.COLLECTION_NAME)
        qdrant_status = "connected"
        points = info.points_count
    except Exception as e:
        qdrant_status = f"error: {e}"
        points = 0
    return HealthResponse(
        status="ok",
        qdrant=qdrant_status,
        products_indexed=points,
        collection=config.COLLECTION_NAME,
        bundle_rules=len(request.app.state.bundle_rules),
        version="1.0.0",
    )


@app.get(
    "/v1/analytics",
    response_model=AnalyticsResponse,
    summary="Retailer analytics dashboard",
    tags=["Analytics"],
)
def analytics(days: int = 7, retailer: str = Depends(get_retailer)):
    """
    Returns the full analytics dashboard payload:
    top queries, zero-result gaps, trending queries, top products.
    """
    stats = analytics_store.summary_stats(days)
    return AnalyticsResponse(
        period_days=days,
        total_searches=stats["total_searches"],
        sessions=stats["sessions"],
        unique_queries=stats["unique_queries"],
        zero_result_rate=stats["zero_result_rate"],
        ctr_pct=stats["ctr_pct"],
        avg_results=stats["avg_results"],
        session_depth=analytics_store.session_depth(days),
        top_queries=analytics_store.top_queries(15, days),
        zero_result_gaps=analytics_store.zero_result_queries(15, days),
        trending=analytics_store.trending_queries(10),
        top_products=analytics_store.top_products(10, days),
    )


@app.get(
    "/v1/catalog",
    response_model=CatalogResponse,
    summary="Catalog categories and attribute registry",
    tags=["Catalog"],
)
def catalog(request: Request, retailer: str = Depends(get_retailer)):
    """Returns product counts and discovered attribute schemas per category."""
    import json
    from pathlib import Path
    registry_path = Path(__file__).parent / "attribute_registry.json"
    if not registry_path.exists():
        raise HTTPException(status_code=503, detail="Attribute registry not built yet — run catalog_brain.py")
    registry = json.loads(registry_path.read_text())

    info = request.app.state.qdrant.get_collection(config.COLLECTION_NAME)

    categories = [
        {
            "name":            cat,
            "product_count":   data.get("product_count", 0),
            "summary":         data.get("summary", ""),
            "attribute_count": len(data.get("attributes", [])),
            "price_range":     {
                "min": data.get("price_histogram", {}).get("min"),
                "max": data.get("price_histogram", {}).get("max"),
                "median": data.get("price_histogram", {}).get("p50"),
            },
            "attributes": [
                {
                    "name": a["name"],
                    "type": a["type"],
                    "unit": a.get("unit", ""),
                }
                for a in data.get("attributes", [])
            ],
        }
        for cat, data in sorted(registry.items(), key=lambda x: -x[1].get("product_count", 0))
    ]

    return CatalogResponse(
        total_products=info.points_count,
        categories=categories,
    )


@app.post(
    "/v1/assist",
    summary="Streaming AI shopping assistant",
    tags=["Search"],
)
async def assist(body: AssistRequest, retailer: str = Depends(get_retailer)):
    """
    Streams a crisp GPT-4o-mini response via Server-Sent Events.
    Handles: zero results, comparisons, and regular search commentary.
    """
    async_oai = AsyncOpenAI(api_key=config.OPENAI_API_KEY)

    is_compare = any(w in body.query.lower() for w in ["compare", " vs ", " versus ", "difference between", "which is better"])

    if body.zero_result:
        system = (
            "You are Nexora, LG's AI shopping assistant. "
            "Be honest that we don't carry exactly what they asked, "
            "then in 1 sentence redirect them to what we DO have that's close. "
            "Never invent products. Max 2 sentences total. Be warm, not robotic."
        )
        user = (
            f'Customer searched: "{body.query}" — we found 0 matching products. '
            "Tell them we don't have this, but mention a related category or product type we do carry. "
            "Keep it under 40 words."
        )
    elif is_compare and len(body.results) >= 2:
        prod_lines = "\n".join(
            f"- {p.title} | ${p.sale_price or p.price or '?'} | Rating: {p.rating or 'N/A'}"
            for p in body.results[:3]
        )
        system = (
            "You are Nexora, LG's AI shopping assistant. "
            "Compare the products briefly — highlight 1-2 key differences in price or features. "
            "End with a clear recommendation. Max 3 sentences. Be specific, not generic."
        )
        user = (
            f'Customer wants to compare. Query: "{body.query}"\n'
            f"Products found:\n{prod_lines}\n"
            "Give a crisp comparison and name the best pick."
        )
    else:
        prod_lines = "\n".join(
            f"- {p.title} | ${p.sale_price or p.price or '?'}"
            for p in body.results[:3]
        )
        system = (
            "You are Nexora, LG's AI shopping assistant. "
            "In 2 sentences: highlight why the top result is a great choice for this customer, "
            "mention one specific feature or value point, and subtly encourage them to act now. "
            "Be enthusiastic but not salesy. Reference actual product names."
        )
        user = (
            f'Customer searched: "{body.query}"\n'
            f"Top results:\n{prod_lines}\n"
            "Give a crisp, personalized recommendation."
        )

    async def generate():
        try:
            stream = await async_oai.chat.completions.create(
                model=config.CHAT_MODEL_FAST,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user",   "content": user},
                ],
                stream=True,
                max_tokens=90,
                temperature=0.72,
            )
            async for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    yield f"data: {delta}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"data: [ERROR] {e}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get(
    "/",
    include_in_schema=False,
)
def serve_ui():
    """Serve the product search UI."""
    ui_path = Path(__file__).parent.parent / "frontend" / "ui.html"
    return FileResponse(ui_path, media_type="text/html")


# ===========================================================================
# /v1/search/trace  — 7-stage query pipeline trace
# ===========================================================================

class TraceStage(BaseModel):
    name:           str
    latency_ms:     float
    status:         str   # ok | warning | info
    input_summary:  str
    output_summary: str


class TraceResponse(BaseModel):
    query:       str
    session_id:  str
    total_ms:    float
    result_count:int
    stages:      list[TraceStage]
    results:     list[ProductResult]


@app.post(
    "/v1/search/trace",
    response_model=TraceResponse,
    summary="Traced query pipeline — returns per-stage diagnostics",
    tags=["Debug"],
)
def search_trace(
    body: SearchRequest,
    request: Request,
    retailer: str = Depends(get_retailer),
):
    """
    Runs the full search pipeline and returns structured per-stage trace data:
    tokenization → intent extraction → embedding → hybrid retrieval →
    constraint filter → reranking → result assembly.
    Ideal for the Debug & Trace UI.
    """
    from search import search_traced
    session_id = body.session_id or str(uuid.uuid4())
    results_raw, trace_stages, _ = search_traced(
        request.app.state.oai,
        request.app.state.qdrant,
        body.query,
        top_k=body.top_k,
        session_id=session_id,
    )

    results: list[ProductResult] = []
    for rank, r in enumerate(results_raw, 1):
        cat = " > ".join(
            c for c in [r.get("category_l2"), r.get("category_l3")]
            if c and c != "nan"
        ) or r.get("category_l1", "")
        results.append(ProductResult(
            rank=rank,
            score=round(r.get("score", 0), 4),
            sku=r.get("sku", ""),
            title=r.get("title", ""),
            short_title=r.get("short_title") or None,
            category=cat or None,
            price=r.get("price"),
            sale_price=r.get("sale_price"),
            color=r.get("color") if r.get("color") not in (None, "nan", "") else None,
            availability=r.get("availability"),
            in_stock=bool(r.get("in_stock")),
            rating=r.get("rating"),
            rating_count=r.get("rating_count"),
            features=r.get("features") or None,
            image_url=r.get("image_url") or None,
            pdp_url=r.get("pdp_url") or None,
            extracted_attrs=r.get("extracted_attrs") or None,
        ))

    total_ms = sum(s["latency_ms"] for s in trace_stages)
    return TraceResponse(
        query=body.query,
        session_id=session_id,
        total_ms=round(total_ms, 1),
        result_count=len(results),
        stages=[TraceStage(**s) for s in trace_stages],
        results=results,
    )


# ===========================================================================
# /v1/suggest  — typeahead / autocomplete
# ===========================================================================

class SuggestResponse(BaseModel):
    prefix:      str
    suggestions: list[str]


@app.get(
    "/v1/suggest",
    response_model=SuggestResponse,
    summary="Typeahead autocomplete suggestions",
    tags=["Search"],
)
def suggest(
    q: str,
    limit: int = 6,
    retailer: str = Depends(get_retailer),
):
    """
    Returns up to `limit` autocomplete suggestions based on past query history.
    Falls back to static popular queries when history is sparse.
    """
    if len(q.strip()) < 2:
        return SuggestResponse(prefix=q, suggestions=[])

    top = analytics_store.top_queries(50, days=90)
    prefix_lower = q.lower().strip()
    matched = [
        row["query"] for row in top
        if row["query"].lower().startswith(prefix_lower) and row["query"].lower() != prefix_lower
    ][:limit]

    # Fallback: static popular queries for cold start
    if len(matched) < 3:
        _POPULAR = [
            "OLED TV under 2000", "energy efficient washing machine", "refrigerator french door",
            "laptop under 1000", "soundbar for TV", "dishwasher stainless steel",
            "air conditioner 12000 BTU", "monitor ultrawide", "wireless headphones",
            "range induction cooktop",
        ]
        for p in _POPULAR:
            if p.lower().startswith(prefix_lower) and p not in matched:
                matched.append(p)
                if len(matched) >= limit:
                    break

    return SuggestResponse(prefix=q, suggestions=matched[:limit])


# ===========================================================================
# /v1/analytics/* — extended analytics
# ===========================================================================

@app.get(
    "/v1/analytics/tokens",
    summary="LLM token usage stats",
    tags=["Analytics"],
)
def analytics_tokens(days: int = 30, retailer: str = Depends(get_retailer)):
    """Returns LLM token consumption breakdown and cost estimate for the period."""
    return analytics_store.token_usage_stats(days=days, retailer=retailer)


@app.get(
    "/v1/analytics/traffic",
    summary="Traffic breakdown by source",
    tags=["Analytics"],
)
def analytics_traffic(days: int = 7, retailer: str = Depends(get_retailer)):
    """Returns search volume split by source: api / widget / direct."""
    return {
        "period_days": days,
        "by_source": analytics_store.traffic_by_source(days=days, retailer=retailer),
    }


@app.get(
    "/v1/analytics/impact",
    summary="Business impact and ROI stats",
    tags=["Analytics"],
)
def analytics_impact(
    days: int = 30,
    avg_order_value: float = 1160.0,
    retailer: str = Depends(get_retailer),
):
    """
    Revenue recovery, before-vs-after benchmarks, demand signals, and ROI projection.
    `avg_order_value` defaults to LG Electronics catalog median (~$1,160).
    """
    return analytics_store.impact_stats(days=days, retailer=retailer, avg_order_value=avg_order_value)


# ===========================================================================
# /v1/copilot/actions  — copilot action log + undo
# ===========================================================================

class CopilotActionCreate(BaseModel):
    action_text:   str
    actor:         str  = "copilot"
    scope:         str  = "global"
    affected_skus: int  = 0


class CopilotActionItem(BaseModel):
    id:            int
    retailer:      str
    action_text:   str
    actor:         str
    scope:         str
    affected_skus: int
    status:        str
    created_at:    str


@app.get(
    "/v1/copilot/actions",
    summary="List copilot action log",
    tags=["Copilot"],
)
def copilot_actions_list(
    limit: int = 50,
    retailer: str = Depends(get_retailer),
):
    return {"actions": analytics_store.copilot_list_actions(retailer=retailer, limit=limit)}


@app.post(
    "/v1/copilot/actions",
    summary="Log a copilot action",
    tags=["Copilot"],
)
def copilot_actions_create(
    body: CopilotActionCreate,
    retailer: str = Depends(get_retailer),
):
    action_id = analytics_store.copilot_log_action(
        retailer=retailer,
        action_text=body.action_text,
        actor=body.actor,
        scope=body.scope,
        affected_skus=body.affected_skus,
    )
    return {"id": action_id, "status": "applied"}


@app.post(
    "/v1/copilot/actions/{action_id}/undo",
    summary="Undo a copilot action",
    tags=["Copilot"],
)
def copilot_actions_undo(
    action_id: int,
    retailer: str = Depends(get_retailer),
):
    ok = analytics_store.copilot_undo_action(action_id=action_id, retailer=retailer)
    if not ok:
        raise HTTPException(status_code=404, detail="Action not found or already reverted")
    return {"id": action_id, "status": "reverted"}


# ===========================================================================
# /v1/api-keys  — API key management
# ===========================================================================

class ApiKeyCreate(BaseModel):
    name:     str
    key_type: str = "read"   # read | write


@app.get(
    "/v1/api-keys",
    summary="List API keys for retailer",
    tags=["Settings"],
)
def apikeys_list(retailer: str = Depends(get_retailer)):
    return {"keys": analytics_store.apikey_list(retailer=retailer)}


@app.post(
    "/v1/api-keys",
    summary="Create a new API key",
    tags=["Settings"],
)
def apikeys_create(body: ApiKeyCreate, retailer: str = Depends(get_retailer)):
    """Returns the full key value once — store it safely, it cannot be retrieved again."""
    return analytics_store.apikey_create(retailer=retailer, name=body.name, key_type=body.key_type)


@app.delete(
    "/v1/api-keys/{key_id}",
    summary="Revoke an API key",
    tags=["Settings"],
)
def apikeys_revoke(key_id: int, retailer: str = Depends(get_retailer)):
    ok = analytics_store.apikey_revoke(key_id=key_id, retailer=retailer)
    if not ok:
        raise HTTPException(status_code=404, detail="Key not found")
    return {"revoked": True}


# ===========================================================================
# /v1/workspace  — workspace settings
# ===========================================================================

class WorkspaceUpdate(BaseModel):
    store_name:    str | None = None
    industry:      str | None = None
    region:        str | None = None
    language:      str | None = None
    timezone:      str | None = None
    plan:          str | None = None


@app.get(
    "/v1/workspace",
    summary="Get workspace settings",
    tags=["Settings"],
)
def workspace_get(retailer: str = Depends(get_retailer)):
    return analytics_store.workspace_get(retailer=retailer)


@app.put(
    "/v1/workspace",
    summary="Update workspace settings",
    tags=["Settings"],
)
def workspace_update(body: WorkspaceUpdate, retailer: str = Depends(get_retailer)):
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    return analytics_store.workspace_upsert(retailer=retailer, **updates)


# ===========================================================================
# /v1/features  — feature toggles
# ===========================================================================

class FeatureUpdate(BaseModel):
    enabled: bool
    config:  dict | None = None


@app.get(
    "/v1/features",
    summary="List feature toggles",
    tags=["Features"],
)
def features_list(retailer: str = Depends(get_retailer)):
    return {"features": analytics_store.features_list(retailer=retailer)}


@app.put(
    "/v1/features/{feature_id}",
    summary="Enable/disable a feature",
    tags=["Features"],
)
def features_update(
    feature_id: str,
    body: FeatureUpdate,
    retailer: str = Depends(get_retailer),
):
    result = analytics_store.features_upsert(
        retailer=retailer,
        feature_id=feature_id,
        enabled=body.enabled,
        config=body.config or {},
    )
    if result is None:
        raise HTTPException(status_code=404, detail="Feature not found")
    return result


# ===========================================================================
# /v1/team  — team & roles
# ===========================================================================

class TeamInvite(BaseModel):
    email: str
    role:  str   # owner | manager | analyst | developer
    name:  str = ""


@app.get(
    "/v1/team",
    summary="List team members",
    tags=["Team"],
)
def team_list(retailer: str = Depends(get_retailer)):
    return {"members": analytics_store.team_list(retailer=retailer)}


@app.post(
    "/v1/team/invite",
    summary="Invite a team member",
    tags=["Team"],
)
def team_invite(body: TeamInvite, retailer: str = Depends(get_retailer)):
    valid_roles = {"owner", "manager", "analyst", "developer"}
    if body.role not in valid_roles:
        raise HTTPException(status_code=400, detail=f"role must be one of {valid_roles}")
    return analytics_store.team_invite(
        retailer=retailer, email=body.email, role=body.role, name=body.name
    )


@app.delete(
    "/v1/team/{member_id}",
    summary="Remove a team member",
    tags=["Team"],
)
def team_remove(member_id: int, retailer: str = Depends(get_retailer)):
    ok = analytics_store.team_remove(retailer=retailer, member_id=member_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Member not found")
    return {"removed": True}
