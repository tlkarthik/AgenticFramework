"""
Nexora Production - Multi-Tenant Search Engine
Adapted from POC search.py with tenant isolation.

CRITICAL CHANGES FROM POC:
- Tenant context required for every search
- Dynamic collection name: get_collection_name(tenant_slug)
- Tenant-scoped Redis cache
- No hardcoded CLIENT_ID
- Removed CLI interface (API only)
"""

import re
import json
from typing import Any, Optional
from dataclasses import dataclass

from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, Range, MatchValue

from app.core.config import get_settings, get_collection_name
from app.cache.redis_client import TenantScopedCache

settings = get_settings()


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class SearchRequest:
    """Search request from consumer widget."""
    query: str
    top_k: int = 10
    language: str = "en"
    session_id: Optional[str] = None
    filters: Optional[dict] = None


@dataclass
class SearchResult:
    """Single product result."""
    sku: str
    title: str
    price: float
    image_url: Optional[str]
    category: Optional[str]
    brand: str
    score: float  # Qdrant similarity score
    rank: int  # Position in results (1-indexed)


@dataclass
class SearchResponse:
    """Complete search response."""
    results: list[SearchResult]
    query_understanding: dict  # Extracted filters, intent
    total_found: int
    latency_ms: float


# ============================================================================
# RULE-BASED FILTER EXTRACTION (No LLM)
# ============================================================================

# Category keyword patterns (LG product catalog)
_CATEGORY_PATTERNS: list[tuple[str, str]] = [
    (r"\boled\b|\bqled\b|\b(?:smart\s+)?tv\b|\btelevision\b", "TV"),
    (r"\bwasher\b|\bwashing\s+machine\b|\bfront\s+load\b|\btop\s+load\b", "washer"),
    (r"\bdryer\b|\bdryers\b", "dryer"),
    (r"\brefrigerator\b|\bfridge\b|\bfrench\s+door\b|\bbottom\s+freezer\b", "refrigerator"),
    (r"\bdishwasher\b", "dishwasher"),
    (r"\bmicrowave\b", "microwave"),
    (r"\brange\b|\bwall\s+oven\b|\bcooktop\b|\binduction\b|\bstove\b", "range"),
    (r"\bair\s+conditioner\b|\bwindow\s+ac\b|\bportable\s+ac\b|\bac\b", "air conditioner"),
    (r"\blaptop\b|\bnotebook\b|\bgram\b", "laptop"),
    (r"\bmonitor\b|\bultrawide\b|\b27\s*inch\s+(?:screen|display)\b", "monitor"),
    (r"\bsoundbar\b|\bsound\s+bar\b", "soundbar"),
    (r"\bspeaker\b|\bxboom\b", "speaker"),
    (r"\bearbuds\b|\bheadphone\b|\btone\s+free\b|\btone-t\b", "headphones"),
    (r"\bvacuum\b|\bcordless\b", "vacuum"),
]

# Color patterns
_COLOR_PATTERNS: list[tuple[str, str, str]] = [
    (r"\bstainless\s+steel\b|\bstainless\b", r"\b(?:in\s+)?stainless(?:\s+steel)?\b", "Stainless Steel"),
    (r"\bmatte\s+black\b", r"\b(?:in\s+)?matte\s+black\b", "Matte Black"),
    (r"\bgraphite\b", r"\b(?:in\s+)?graphite\b", "Graphite"),
    (r"\bwhite\b", r"\b(?:in\s+)?white\b", "White"),
    (r"\bblack\b", r"\b(?:in\s+)?black\b", "Black"),
    (r"\bsilver\b", r"\b(?:in\s+)?silver\b", "Silver"),
    (r"\bgrey\b|\bgray\b", r"\b(?:in\s+)?gr[ae]y\b", "Grey"),
]

# Terms to strip from clean query
_STRIP_PATTERNS = [
    r"(?:under|below|less\s+than|cheaper\s+than|(?:no\s+more\s+than)|max(?:imum)?|up\s+to)\s*\$?\s*\d[\d,]*\s*(?:dollars?|usd)?",
    r"(?:over|above|more\s+than|at\s+least|minimum|min(?:imum)?)\s*\$?\s*\d[\d,]*\s*(?:dollars?|usd)?",
    r"\$\s*\d[\d,]*\s*(?:-|to)\s*\$?\s*\d[\d,]*",
    r"(?:in[\s-]stock|in[\s-]store|available\s+now|in\s+stock\s+only)",
]


def extract_filters(query: str) -> dict:
    """
    Extract structured filters from natural language query.

    Uses regex patterns (no LLM at query time for speed).

    Args:
        query: Natural language search query

    Returns:
        {
            "price_max": float,
            "price_min": float,
            "in_stock_only": bool,
            "color": str,
            "category_keyword": str,
            "clean_query": str  # Query with filter terms removed
        }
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

    # Price range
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

    # Category keyword
    for pattern, keyword in _CATEGORY_PATTERNS:
        if re.search(pattern, text):
            result["category_keyword"] = keyword
            break

    # Clean query (strip filter terms)
    clean = query
    for strip_pat in _STRIP_PATTERNS:
        clean = re.sub(strip_pat, " ", clean, flags=re.IGNORECASE)
    for _, strip_pat, _ in _COLOR_PATTERNS:
        clean = re.sub(strip_pat, " ", clean, flags=re.IGNORECASE)

    # Remove extra whitespace
    clean = re.sub(r"\s+", " ", clean).strip()
    result["clean_query"] = clean

    return result


# ============================================================================
# QDRANT FILTER BUILDER
# ============================================================================

def build_qdrant_filter(
    tenant_slug: str,
    filters: dict,
    copilot_rules: Optional[list[dict]] = None,
) -> Filter:
    """
    Build Qdrant filter with tenant isolation.

    CRITICAL: ALWAYS includes tenant filter via client_id.
    This is the Qdrant-level tenant isolation (in addition to per-tenant collections).

    Args:
        tenant_slug: Tenant identifier (for client_id filter)
        filters: Extracted filters from query
        copilot_rules: Active copilot rules (boost/demote/exclude)

    Returns:
        Qdrant Filter object with all conditions
    """
    conditions = []

    # CRITICAL: Tenant isolation filter
    # Even though we use per-tenant collections, double-check with client_id
    conditions.append(
        FieldCondition(key="client_id", match=MatchValue(value=tenant_slug))
    )

    # Category filter
    if filters.get("category_keyword"):
        conditions.append(
            FieldCondition(
                key="category",
                match=MatchValue(value=filters["category_keyword"])
            )
        )

    # Price filters (with 5% tolerance for edge cases)
    if filters.get("price_max"):
        max_price = filters["price_max"] * 1.05  # 5% tolerance
        conditions.append(
            FieldCondition(key="price", range=Range(lte=max_price))
        )

    if filters.get("price_min"):
        min_price = filters["price_min"] * 0.95  # 5% tolerance
        conditions.append(
            FieldCondition(key="price", range=Range(gte=min_price))
        )

    # Color filter
    if filters.get("color"):
        conditions.append(
            FieldCondition(key="color", match=MatchValue(value=filters["color"]))
        )

    # In-stock filter
    if filters.get("in_stock_only"):
        conditions.append(
            FieldCondition(key="in_stock", match=MatchValue(value=True))
        )

    # Copilot exclusions (if any)
    if copilot_rules:
        for rule in copilot_rules:
            if rule["action_type"] == "exclude_product":
                # Add negative filter for excluded SKUs
                excluded_skus = rule.get("affected_skus", [])
                for sku in excluded_skus:
                    # Note: Qdrant doesn't have direct "NOT IN" operator
                    # This would require more complex filter logic
                    # For now, handle at post-processing level
                    pass

    return Filter(must=conditions) if conditions else None


# ============================================================================
# SEARCH ENGINE
# ============================================================================

class SearchEngine:
    """
    Multi-tenant semantic search engine.

    Each instance is scoped to a single tenant.
    """

    def __init__(
        self,
        tenant_slug: str,
        qdrant_client: QdrantClient,
        openai_client: OpenAI,
        cache: TenantScopedCache,
    ):
        self.tenant_slug = tenant_slug
        self.collection_name = get_collection_name(tenant_slug)
        self.qdrant = qdrant_client
        self.openai = openai_client
        self.cache = cache

    async def search(
        self,
        request: SearchRequest,
        copilot_rules: Optional[list[dict]] = None,
    ) -> SearchResponse:
        """
        Execute semantic search with tenant isolation.

        Args:
            request: Search request (query, top_k, filters)
            copilot_rules: Active copilot rules for this tenant

        Returns:
            SearchResponse with results and metadata
        """
        import time
        start_time = time.time()

        # 1. Extract filters from query
        extracted_filters = extract_filters(request.query)
        clean_query = extracted_filters.get("clean_query", request.query)

        # Merge with explicit filters from request
        if request.filters:
            extracted_filters.update(request.filters)

        # 2. Get embedding (cached)
        embedding = await self.cache.get_embedding(self.tenant_slug, clean_query)

        if embedding is None:
            # Generate embedding
            resp = self.openai.embeddings.create(
                input=clean_query,
                model=settings.EMBEDDING_MODEL,
            )
            embedding = resp.data[0].embedding

            # Cache for 15 minutes
            await self.cache.set_embedding(self.tenant_slug, clean_query, embedding)

        # 3. Build Qdrant filter
        qdrant_filter = build_qdrant_filter(
            self.tenant_slug,
            extracted_filters,
            copilot_rules,
        )

        # 4. Search Qdrant
        try:
            search_results = self.qdrant.search(
                collection_name=self.collection_name,
                query_vector=embedding,
                query_filter=qdrant_filter,
                limit=request.top_k,
                with_payload=True,
            )
        except Exception as e:
            # Collection doesn't exist yet (new tenant)
            if "not found" in str(e).lower():
                return SearchResponse(
                    results=[],
                    query_understanding=extracted_filters,
                    total_found=0,
                    latency_ms=(time.time() - start_time) * 1000,
                )
            raise

        # 5. Convert to SearchResult objects
        results = []
        for rank, hit in enumerate(search_results, start=1):
            payload = hit.payload

            result = SearchResult(
                sku=payload.get("sku", ""),
                title=payload.get("title", ""),
                price=payload.get("price", 0.0),
                image_url=payload.get("image_url"),
                category=payload.get("category"),
                brand=payload.get("brand", ""),
                score=hit.score,
                rank=rank,
            )
            results.append(result)

        # 6. Apply copilot post-processing (exclude products)
        if copilot_rules:
            excluded_skus = set()
            for rule in copilot_rules:
                if rule["action_type"] == "exclude_product":
                    excluded_skus.update(rule.get("affected_skus", []))

            if excluded_skus:
                results = [r for r in results if r.sku not in excluded_skus]

        latency_ms = (time.time() - start_time) * 1000

        return SearchResponse(
            results=results,
            query_understanding=extracted_filters,
            total_found=len(results),
            latency_ms=latency_ms,
        )

    async def get_recommendations(
        self,
        sku: str,
        recommendation_type: str = "cross_sell",
        limit: int = 3,
    ) -> list[SearchResult]:
        """
        Get product recommendations (upsell/cross-sell).

        Args:
            sku: Source product SKU
            recommendation_type: "cross_sell" or "upsell"
            limit: Number of recommendations

        Returns:
            List of recommended products
        """
        # TODO: Implement recommendation logic
        # For now, return empty list
        return []
