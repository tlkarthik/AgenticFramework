# LG Product Search POC — Architecture, Design & PRD Shortcuts

## Goal of This POC

Prove that an AI-powered semantic search pipeline can improve product discovery for a mid-market retailer (LG Electronics) using:
- OpenAI embeddings for semantic understanding
- Qdrant vector database for fast nearest-neighbor search
- LLM-powered catalog intelligence run **once offline** (not at query time)
- Sub-200ms warm query latency via in-process caching
- A FastAPI REST layer ready to embed in a retailer's e-commerce stack

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        WORLD 1 — OFFLINE (run once)                 │
│                                                                     │
│  LG_SampleData.csv                                                  │
│       │                                                             │
│       ▼                                                             │
│  [ingest.py]                                                        │
│  • Parse CSV, clean unicode, build embedding text per product       │
│  • OpenAI text-embedding-3-small (batch 100) → 1536-dim vectors     │
│  • TF-IDF sparse vectors (sklearn) for hybrid BM25 search           │
│  • Upsert to Qdrant: dense + sparse vectors + structured payload    │
│  • client_id stamped on every point (multi-tenant isolation)        │
│       │                                                             │
│       ▼                                                             │
│  [catalog_brain.py]                                                 │
│  Phase 1: Greedy set-cover sampling → gpt-4o schema discovery      │
│  Phase 2: HDBSCAN clustering on category embeddings (ADR-007)      │
│  Phase 3: Price histograms for relaxation bands                     │
│  Phase 4: gpt-4o-mini implicit attribute extraction → Qdrant       │
│  Output:  attribute_registry.json, tfidf_vectorizer.pkl             │
│       │                                                             │
│       ▼                                                             │
│  [crosssell.py — World 1]                                           │
│  • gpt-4o reads registry → cross-sell & upsell rules per category  │
│  Output: bundle_rules.json                                          │
└─────────────────────────────────────────────────────────────────────┘

              ┌───────────────────────────────────────┐
              │         QDRANT (Docker)               │
              │  collection: lg_products              │
              │  • dense vector  (1536-dim cosine)    │
              │  • sparse vector (TF-IDF BM25 proxy)  │
              │  • payload: sku, price, category,     │
              │    color, in_stock, client_id, …      │
              └───────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                   WORLD 2 — ONLINE (per query, no LLM)              │
│                                                                     │
│  User query: "OLED 55 inch TV under 2000"                           │
│       │                                                             │
│       ▼                                                             │
│  [search.py — extract_filters()]                                    │
│  • Regex-based rule parser: price_max=2200, category="TV"          │
│  • <1ms, zero API calls                                             │
│       │                                                             │
│       ▼                                                             │
│  [search.py — embed + build filter]                                 │
│  • OpenAI embedding for clean query (cached in-process)             │
│  • TF-IDF sparse vector from saved vectorizer                       │
│  • Qdrant filter: client_id + price ≤2200 (10% soft ceiling)       │
│       │                                                             │
│       ▼                                                             │
│  [Qdrant — hybrid RRF query]                                        │
│  • Prefetch dense top-15, prefetch sparse top-15                    │
│  • Reciprocal Rank Fusion → final top-5                             │
│       │                                                             │
│       ▼                                                             │
│  [Zero-result relaxation — if 0 results]                            │
│  Step 1: price_max × 1.25                                           │
│  Step 2: remove price filter                                        │
│  Step 3: remove color filter                                        │
│  Step 4: semantic-only (no payload filters)                         │
│       │                                                             │
│       ▼                                                             │
│  [crosssell.py — get_recommendations()]                             │
│  • Reuses same query_vector (no new embedding)                      │
│  • Qdrant query for upsell: same category, price ≥ 120%            │
│  • Qdrant query for cross-sell: complementary categories            │
│       │                                                             │
│       ▼                                                             │
│  [analytics_store.py — log_search()]                                │
│  • SQLite event log (session, query, result_count, top_skus)        │
│  • Never blocks search (errors logged to stderr, not raised)        │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│              REST API LAYER (api.py — FastAPI)                      │
│                                                                     │
│  POST /v1/search   — main search + recommendations                  │
│  POST /v1/click    — CTR analytics                                  │
│  GET  /v1/health   — liveness + Qdrant stats                        │
│  GET  /v1/analytics — dashboard (top queries, zero-result gaps)     │
│  GET  /v1/catalog  — category + attribute registry                  │
│  GET  /docs        — interactive OpenAPI UI                         │
│                                                                     │
│  Caches: _filter_cache (query → filters), _embed_cache (text → vec) │
│  Auth:   X-API-Key header (retailer-scoped)                         │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Key Algorithms

### 1. Greedy Set-Cover Sampling (catalog_brain.py)
**Problem**: gpt-4o has a token limit. We can't send all 2015 products.  
**Solution**: Pick the minimum set of products that covers the maximum number of distinct (field, value) pairs. Each new product chosen is the one that adds the most *new* information.

```
Input:  Category dataframe (e.g., 150 TVs)
Output: 15–40 representative products

Algorithm:
  seen = {}
  while len(selected) < 40 and marginal_gain >= 2:
    best = argmax(new_pairs(product) - seen)
    selected.append(best)
    seen.update(new_pairs(best))
```

### 2. Hybrid Search with RRF (ingest.py + search.py)
**Dense**: OpenAI embeddings capture semantic similarity ("energy efficient" matches "Energy Star certified").  
**Sparse**: TF-IDF catches exact terms ("LG gram 16") that dense search may under-weight.  
**RRF Fusion**: Reciprocal Rank Fusion merges the two ranked lists:

```
score_rrf(doc) = 1/(k + rank_dense) + 1/(k + rank_sparse)   where k=60
```
Qdrant computes this natively via `FusionQuery(fusion=Fusion.RRF)`.

### 3. Zero-Result Relaxation (search.py)
**Problem**: "OLED TV under $500" may return 0 results (LG OLEDs start ~$800).  
**Solution**: Progressively relax constraints, showing results with a warning:

```
Step 0: price ≤ $500 × 1.10 = $550 (soft ceiling already applied)
Step 1: price ≤ $500 × 1.25 = $625
Step 2: no price filter, keep color + in_stock
Step 3: no price + no color, keep in_stock
Step 4: semantic-only — show relevant products at any price
```

### 4. LLM-free Filter Extraction (search.py)
**Old**: GPT-4o-mini called on every query (~1s, ~$0.0001/query)  
**New**: Regex rules in <1ms with zero cost:

```
"OLED 65 inch under $2000 in white"
 → price_max=2000, category="TV", color="White"
 → clean_query="OLED 65 inch"
```
Pattern library covers: price (under/over/range), 13 category keywords, 9 color values, in-stock.

### 5. HDBSCAN Product Clustering (catalog_brain.py)
Embeds up to 200 products per category and clusters them to discover natural product families (e.g., "entry OLED", "premium OLED", "gaming OLED"). Used by query routing in production.

---

## Assumptions & Shortcuts Taken vs. Original PRD

| PRD Requirement | POC Implementation | Shortcut / Gap |
|---|---|---|
| **Multi-tenant SaaS** with row-level security per retailer | Single `client_id="lg_electronics"` hardcoded in config | Production needs per-retailer DB isolation + JWT auth |
| **Redis Streams + TimescaleDB** for analytics | SQLite flat file (`analytics.db`) | Works for demo, not for concurrent writes or time-series queries |
| **Redis cache** with TTL per retailer | In-process Python dict (`_filter_cache`, `_embed_cache`) | Dies on restart; no TTL; not shared across workers |
| **BM25 via Qdrant fastembed** | TF-IDF sparse vectors via sklearn | TF-IDF ≈ BM25 but not identical; fastembed uses ONNX which may lack Python 3.14 wheels |
| **Local BGE-M3 embedding** (≤800ms cold SLA) | OpenAI text-embedding-3-small | ~400ms cold API latency; production needs local model for cost + latency SLA |
| **PostgreSQL retailer table** for API key auth | In-memory dict `_API_KEYS` in api.py | No rotation, no expiry, no scoping |
| **LiteLLM provider abstraction** | Thin `LLMClient` wrapper around OpenAI | Wraps OpenAI only; LiteLLM integration deferred |
| **Query understanding: semantic_expressions** lookup from registry | Regex-only parser | Registry `semantic_expressions` (e.g., `{"energy efficient": ["A++","A+++"]}`) not yet wired into filter |
| **HNSW filtered search** with ACORN (ADR-005) | Standard Qdrant HNSW with payload filter | ACORN is a Qdrant Enterprise feature; standard HNSW used here |
| **Incremental catalog delta** processing | Full re-ingest on `--reset` | No partial re-ingest based on CSV delta |
| **Product deduplication** across brands | No deduplication | Out of scope for LG single-brand POC |
| **A/B test framework** for ranking | No A/B infrastructure | Deferred to production |
| **Image embeddings** (visual search) | Text-only embeddings | Would need CLIP or GPT-4V for visual search |
| **Spell correction / query expansion** | No spell correction | Production needs a typo-tolerant layer (SymSpell or similar) |

---

## Files and Responsibilities

| File | World | Purpose |
|---|---|---|
| `config.py` | Both | Central config, env loading, constants |
| `utils.py` | Both | Shared utilities (fix_unicode_escapes, sku_to_point_id) |
| `llm_client.py` | Both | Provider-agnostic LLM wrapper |
| `ingest.py` | 1 | CSV → Qdrant (dense + sparse vectors, client_id) |
| `catalog_brain.py` | 1 | Schema discovery, HDBSCAN, price histograms, attribute extraction |
| `crosssell.py` | 1+2 | Bundle rule generation (W1) + online recommendations (W2) |
| `search.py` | 2 | Rule-based filter extraction, hybrid RRF search, zero-result relaxation |
| `analytics_store.py` | 2 | SQLite event store (write + read) |
| `analytics.py` | 2 | Rich terminal dashboard + demo data seeder |
| `api.py` | 2 | FastAPI REST endpoints |

---

## Run Order

```bash
# 1. One-time setup
python ingest.py --reset          # builds Qdrant collection (hybrid if sklearn available)
python catalog_brain.py --schema-only  # builds attribute_registry.json
python crosssell.py --rules-only  # builds bundle_rules.json

# 2. Optional: seed demo analytics
python analytics.py --seed --reset

# 3. Start API
uvicorn api:app --reload --port 8000

# 4. Interactive search
python search.py
python search.py --query "OLED 55 inch TV under 2000"
```

---

## Latency Profile

| Stage | Warm | Cold |
|---|---|---|
| Filter extraction (regex) | <1ms | <1ms |
| Embedding lookup (cached) | 0ms | ~400ms (OpenAI API) |
| Qdrant hybrid query | 5–15ms | 5–15ms |
| Recommendations (2 Qdrant queries) | 10–30ms | 10–30ms |
| **Total warm** | **~56ms** | — |
| **Total cold** | — | **~1.8–3s** |

PRD targets: ≤200ms warm ✅, ≤800ms cold ❌ (OpenAI API latency; fix: local BGE-M3)
