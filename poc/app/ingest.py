"""
World 1 - Catalog Intelligence / Ingest
----------------------------------------
Reads LG_SampleData.csv, builds rich embedding text per product,
embeds with OpenAI text-embedding-3-small, and upserts into Qdrant.

Fixes applied:
  #1  Hybrid search: dense + TF-IDF sparse vectors with RRF (when HYBRID_SEARCH=True)
  #5  Stable SKU-derived UUID point IDs (no positional drift on re-ingest)
  #7  client_id added to every payload (multi-tenancy isolation)
  #8  fix_unicode_escapes imported from utils (single source of truth)

Usage:
    python ingest.py           # incremental upsert (safe to re-run)
    python ingest.py --reset   # drop + recreate collection (required for HYBRID_SEARCH change)
"""

import argparse
import json
import pickle
import re
import sys
from typing import Any

# Force UTF-8 output on Windows to handle Unicode characters
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import pandas as pd
from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    PointStruct,
    VectorParams,
)
from rich.console import Console
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    TextColumn,
    TimeElapsedColumn,
)

import config
from utils import fix_unicode_escapes, sku_to_point_id  # Fix #8

console = Console()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def parse_price(raw: str) -> float | None:
    """'1299.00 USD' -> 1299.0, handles NaN."""
    if not isinstance(raw, str):
        return None
    m = re.search(r"[\d,]+\.?\d*", raw.replace(",", ""))
    return float(m.group()) if m else None


def parse_features(raw: Any) -> str:
    """JSON array of {feature: ...} dicts -> semicolon-joined string."""
    if not isinstance(raw, str) or not raw.strip():
        return ""
    try:
        items = json.loads(raw)
        features = "; ".join(
            i.get("feature", "") for i in items if isinstance(i, dict)
        )
        return fix_unicode_escapes(features)
    except (json.JSONDecodeError, TypeError):
        return fix_unicode_escapes(str(raw))


def build_embedding_text(row: pd.Series) -> str:
    """
    Build the canonical text that will be embedded for this product.
    Combines all semantically meaningful fields — what a consumer would
    naturally describe when searching.
    """
    parts = []

    # Title
    if isinstance(row.get("title"), str):
        parts.append(row["title"])

    # Category path
    cats = [
        row.get("category_level_1"),
        row.get("category_level_2"),
        row.get("category_level_3"),
        row.get("category_level_4"),
    ]
    cat_path = " > ".join(c for c in cats if isinstance(c, str) and c.strip())
    if cat_path:
        parts.append(f"Category: {cat_path}")

    # Key features
    features = parse_features(row.get("key_features_raw"))
    if features:
        parts.append(f"Features: {features}")

    # Description
    if isinstance(row.get("description"), str) and row["description"].strip():
        parts.append(fix_unicode_escapes(row["description"][:500]))

    # Structured attributes
    attrs = []
    if isinstance(row.get("color"), str) and row["color"].strip():
        attrs.append(f"Color: {row['color']}")
    if isinstance(row.get("size"), str) and row["size"].strip():
        attrs.append(f"Size: {row['size']}")
    price = parse_price(row.get("price"))
    if price is not None:
        attrs.append(f"Price: ${price:.2f}")
    if attrs:
        parts.append(" | ".join(attrs))

    return "\n".join(parts)


def build_payload(row: pd.Series) -> dict:
    """Structured Qdrant payload for payload-filtered search."""
    price = parse_price(row.get("price"))
    sale_price = parse_price(row.get("sale_price"))
    sku = str(row.get("id", ""))

    return {
        # Fix #7: client_id on every payload for multi-tenant isolation
        "client_id":   config.CLIENT_ID,
        "sku":         sku,
        "model_code":  str(row.get("model_code", "")),
        "title":       str(row.get("title", "")),
        "short_title": str(row.get("short_title", "")),
        "category_l1": str(row.get("category_level_1", "")),
        "category_l2": str(row.get("category_level_2", "")),
        "category_l3": str(row.get("category_level_3", "")),
        "category_l4": str(row.get("category_level_4", "")),
        "price":        price,
        "sale_price":   sale_price,
        "color":        str(row.get("color", "")),
        "size":         str(row.get("size", "")),
        "availability": str(row.get("availability", "")),
        "status":       str(row.get("status", "")),
        "rating":       _safe_float(row.get("product_rating")),
        "rating_count": _safe_int(row.get("rating_count")),
        "image_url":    str(row.get("image_link", "")),
        "pdp_url":      str(row.get("pdp_link", "")),
        "features":     parse_features(row.get("key_features_raw")),
        "in_stock":     str(row.get("availability", "")).lower() == "in stock",
    }


def _safe_float(val: Any) -> float | None:
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _safe_int(val: Any) -> int | None:
    try:
        return int(val)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------------------
# Embed
# ---------------------------------------------------------------------------

def embed_batch(client: OpenAI, texts: list[str]) -> list[list[float]]:
    resp = client.embeddings.create(
        model=config.EMBEDDING_MODEL,
        input=texts,
    )
    return [item.embedding for item in resp.data]


# ---------------------------------------------------------------------------
# Sparse vectors (Fix #1 — TF-IDF BM25-approximation)
# ---------------------------------------------------------------------------

def _try_build_sparse(texts: list[str]) -> tuple[list[dict] | None, Any]:
    """
    Build TF-IDF sparse vectors for all product texts.
    Returns (sparse_vecs, vectorizer) or (None, None) if sklearn unavailable.
    """
    try:
        import numpy as np
        from sklearn.feature_extraction.text import TfidfVectorizer

        console.print("  Building TF-IDF vocabulary (BM25 proxy)…", end=" ")
        vectorizer = TfidfVectorizer(
            max_features=30_000,
            sublinear_tf=True,   # log(1 + tf) — closer to BM25 saturation
            dtype=np.float32,
        )
        X = vectorizer.fit_transform(texts)
        console.print(f"[green]done[/] (vocab={len(vectorizer.vocabulary_):,}, nnz={X.nnz:,})")

        sparse_vecs = []
        for i in range(X.shape[0]):
            row = X.getrow(i)
            indices = row.nonzero()[1].tolist()
            values = [float(v) for v in row.data.tolist()]
            sparse_vecs.append({"indices": indices, "values": values})

        # Persist for query time
        with open(config.TFIDF_PATH, "wb") as f:
            pickle.dump(vectorizer, f)
        console.print(f"  Vectorizer saved -> {config.TFIDF_PATH.name}")

        return sparse_vecs, vectorizer

    except ImportError:
        console.print(
            "[yellow]scikit-learn not found — falling back to dense-only.[/]\n"
            "  Install: pip install scikit-learn>=1.4.0  then re-run with --reset"
        )
        return None, None


# ---------------------------------------------------------------------------
# Qdrant collection setup
# ---------------------------------------------------------------------------

def setup_collection(qdrant: QdrantClient, reset: bool, use_hybrid: bool) -> None:
    exists = qdrant.collection_exists(config.COLLECTION_NAME)
    if exists and reset:
        console.print(f"[yellow]Dropping existing collection '{config.COLLECTION_NAME}'[/]")
        qdrant.delete_collection(config.COLLECTION_NAME)
        exists = False

    if not exists:
        console.print(f"[green]Creating collection '{config.COLLECTION_NAME}'[/]")
        if use_hybrid:
            # Fix #1: named vectors for hybrid RRF fusion
            from qdrant_client.models import SparseVectorParams, SparseIndexParams
            qdrant.create_collection(
                collection_name=config.COLLECTION_NAME,
                vectors_config={"dense": VectorParams(size=config.VECTOR_DIM, distance=Distance.COSINE)},
                sparse_vectors_config={"sparse": SparseVectorParams(index=SparseIndexParams(on_disk=False))},
            )
            console.print("  Mode: [bold]hybrid[/] (dense + sparse)")
        else:
            # Always use named "dense" vector so search.py's using="dense" works in all modes
            qdrant.create_collection(
                collection_name=config.COLLECTION_NAME,
                vectors_config={"dense": VectorParams(size=config.VECTOR_DIM, distance=Distance.COSINE)},
            )
            console.print("  Mode: [bold]dense-only[/]")
    else:
        console.print(f"[blue]Collection '{config.COLLECTION_NAME}' already exists — upserting[/]")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(reset: bool = False) -> None:
    console.rule("[bold cyan]World 1 — LG Catalog Ingest[/]")

    # Load CSV
    console.print(f"Loading [bold]{config.LG_CSV_PATH.name}[/]…")
    df = pd.read_csv(config.LG_CSV_PATH, low_memory=False)
    console.print(f"  {len(df):,} products loaded, {len(df.columns)} columns")

    # Keep only ACTIVE products
    if "status" in df.columns:
        before = len(df)
        df = df[df["status"] == "ACTIVE"].reset_index(drop=True)
        console.print(f"  {before - len(df)} non-ACTIVE rows dropped -> {len(df):,} remain")

    # Keep only IN-STOCK products — no point indexing what can't be bought
    if "availability" in df.columns:
        before = len(df)
        df = df[df["availability"].str.lower().str.strip() == "in stock"].reset_index(drop=True)
        console.print(f"  {before - len(df)} out-of-stock rows dropped -> {len(df):,} remain")

    # Clients
    oai    = OpenAI(api_key=config.OPENAI_API_KEY)
    qdrant = QdrantClient(url=config.QDRANT_URL)

    # Build texts + payloads
    console.print("Building embedding texts…")
    texts    = [build_embedding_text(row) for _, row in df.iterrows()]
    payloads = [build_payload(row)        for _, row in df.iterrows()]

    # Fix #5: stable SKU-derived UUIDs (no positional drift)
    point_ids = [sku_to_point_id(p["sku"]) for p in payloads]

    # Fix #1: attempt sparse vector generation
    use_hybrid   = config.HYBRID_SEARCH
    sparse_vecs  = None
    if use_hybrid:
        sparse_vecs, _ = _try_build_sparse(texts)
        if sparse_vecs is None:
            use_hybrid = False  # sklearn unavailable, fall back gracefully

    setup_collection(qdrant, reset, use_hybrid)

    # Embed in batches + upsert
    n     = len(texts)
    batch = config.EMBED_BATCH_SIZE
    total_batches = (n + batch - 1) // batch

    with Progress(
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("Embedding & upserting…", total=total_batches)

        for i in range(0, n, batch):
            batch_end     = min(i + batch, n)
            batch_texts   = texts[i:batch_end]
            batch_pays    = payloads[i:batch_end]
            batch_ids     = point_ids[i:batch_end]
            batch_sparse  = sparse_vecs[i:batch_end] if sparse_vecs else None

            vectors = embed_batch(oai, batch_texts)

            if use_hybrid and batch_sparse:
                from qdrant_client.models import SparseVector as QSparseVec
                points = [
                    PointStruct(
                        id=pid,
                        vector={
                            "dense":  vec,
                            "sparse": QSparseVec(indices=sv["indices"], values=sv["values"]),
                        },
                        payload=pay,
                    )
                    for pid, vec, pay, sv in zip(batch_ids, vectors, batch_pays, batch_sparse)
                ]
            else:
                points = [
                    PointStruct(id=pid, vector={"dense": vec}, payload=pay)
                    for pid, vec, pay in zip(batch_ids, vectors, batch_pays)
                ]

            qdrant.upsert(collection_name=config.COLLECTION_NAME, points=points)
            progress.advance(task)

    info = qdrant.get_collection(config.COLLECTION_NAME)
    mode = "hybrid" if use_hybrid else "dense-only"
    console.print(
        f"\n[bold green]Done![/] Collection [bold]{config.COLLECTION_NAME}[/] "
        f"now has [bold]{info.points_count:,}[/] points ({mode})."
    )
    if not use_hybrid and config.HYBRID_SEARCH:
        console.print(
            "[dim]To enable hybrid search: pip install scikit-learn>=1.4.0 "
            "then re-run with --reset[/]"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest LG products into Qdrant")
    parser.add_argument("--reset", action="store_true", help="Drop and recreate collection")
    args = parser.parse_args()
    main(reset=args.reset)
