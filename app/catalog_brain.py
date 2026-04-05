"""
Catalog Brain - World 1 Intelligence Layer
-------------------------------------------
Phase 1: Schema Discovery
  - Groups products by category
  - Greedy set-cover sampling (maximise attribute-value pair coverage)
  - LLM discovers attribute names, types, canonical values, semantic expressions
  - Saves attribute_registry.json

Phase 2: HDBSCAN Cluster Graph  (Fix #6 — ADR-007)
  - Embeds all products in a category
  - HDBSCAN clustering to discover natural product clusters
  - Saves cluster labels into attribute_registry.json per category

Phase 3: Price Histogram
  - Computed from data (no LLM) per category
  - Provides grounded constraint-relaxation bands for zero-result handling

Phase 4: Implicit Attribute Extraction
  - LLM reads title + description + category schema -> structured attributes
  - Batched (10 products per call) using gpt-4o-mini for cost efficiency
  - Updates Qdrant payloads with 'extracted_attrs' field

Fixes applied:
  #6  HDBSCAN cluster graph added as Phase 2 (requires scikit-learn)
  #8  fix_unicode_escapes imported from utils (single source of truth)
  #9  max_tokens increased to 4096 + finish_reason check added
  #12 _SAMPLE_FIELDS expanded to include electronics-relevant fields

Usage:
    python catalog_brain.py                      # full pipeline (all categories)
    python catalog_brain.py --schema-only        # Phase 1+2+3 only (no LLM extraction)
    python catalog_brain.py --extract-sample 20  # extract from N products per category
    python catalog_brain.py --categories "TVs" "Refrigerators"
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import Any

import pandas as pd
from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    TextColumn,
    TimeElapsedColumn,
)

import config
from utils import fix_unicode_escapes  # Fix #8

# Force UTF-8 output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

console = Console()
REGISTRY_PATH = Path(__file__).parent / "attribute_registry.json"

# ---------------------------------------------------------------------------
# Greedy Set-Cover Sampling  (PRD section 9.1.2)
# ---------------------------------------------------------------------------

# Fix #12: expanded to cover electronics-relevant dimensions
_SAMPLE_FIELDS = [
    "color",
    "size",
    "category_level_3",
    "category_level_4",
    "availability",
    # Electronics-specific additions:
    "title",          # captures model tier signals (Pro, Ultra, Plus, etc.)
    "price",          # price band diversity
    "model_code",     # model family diversity
]
MAX_SAMPLE_SIZE = 40
MIN_MARGINAL_GAIN = 2   # stop when a new product adds fewer than 2 new pairs


def _row_pairs(row: pd.Series) -> frozenset[tuple]:
    """
    Return a set of (field, value) pairs for a product row.
    For title and model_code, extract meaningful tokens rather than full strings.
    """
    pairs: set[tuple] = set()
    for field in _SAMPLE_FIELDS:
        val = row.get(field)
        if not isinstance(val, str) or not val.strip() or val.lower() in ("nan", "none"):
            continue

        if field in ("title", "model_code"):
            # Extract short tokens (words) to avoid treating every title as unique
            for token in re.findall(r"\b[A-Za-z0-9]{2,}\b", val)[:6]:
                pairs.add((field, token.lower()))
        elif field == "price":
            # Quantise into price bands: <500, 500-1000, 1000-2000, 2000+
            try:
                p = float(re.search(r"[\d.]+", val.replace(",", "")).group())
                band = "<500" if p < 500 else "500-1k" if p < 1000 else "1k-2k" if p < 2000 else "2k+"
                pairs.add(("price_band", band))
            except (AttributeError, TypeError, ValueError):
                pass
        else:
            pairs.add((field, val.strip().lower()))
    return frozenset(pairs)


def greedy_sample(df: pd.DataFrame) -> pd.DataFrame:
    """
    Greedy set-cover: pick products that maximise new (field, value) pair coverage.
    Terminates when marginal gain < MIN_MARGINAL_GAIN or MAX_SAMPLE_SIZE reached.
    """
    seen: set[tuple] = set()
    selected: list[int] = []
    all_pairs = [_row_pairs(row) for _, row in df.iterrows()]
    remaining = list(range(len(df)))

    while remaining and len(selected) < MAX_SAMPLE_SIZE:
        best = max(remaining, key=lambda i: len(all_pairs[i] - seen))
        gain = len(all_pairs[best] - seen)
        if gain < MIN_MARGINAL_GAIN and selected:
            break
        selected.append(best)
        seen.update(all_pairs[best])
        remaining.remove(best)

    return df.iloc[selected].reset_index(drop=True)


# ---------------------------------------------------------------------------
# Phase 2 — HDBSCAN Cluster Graph  (ADR-007, Fix #6)
# ---------------------------------------------------------------------------

def build_cluster_graph(
    oai: OpenAI,
    category: str,
    cat_df: pd.DataFrame,
    max_products: int = 200,
) -> dict:
    """
    Embed a sample of products for this category and run HDBSCAN to discover
    natural product clusters. Cluster labels are saved in the registry so
    query-time logic can route queries to the most relevant cluster.

    Returns a dict with keys: n_clusters, labels (sku->cluster), cluster_sizes.
    Falls back gracefully if sklearn is unavailable.
    """
    try:
        from sklearn.cluster import HDBSCAN
        import numpy as np
    except ImportError:
        print("[catalog_brain] scikit-learn not found — skipping HDBSCAN (Fix #6)", file=sys.stderr)
        return {}

    console.print(f"  HDBSCAN clustering…", end=" ")

    # Use a sample for speed (embeddings are expensive)
    sample_df = cat_df.head(max_products)
    texts = []
    skus  = []
    for _, row in sample_df.iterrows():
        title = str(row.get("title", ""))
        cat3  = str(row.get("category_level_3", ""))
        texts.append(f"{title} {cat3}".strip())
        skus.append(str(row.get("id", "")))

    if len(texts) < 5:
        console.print("[dim]skipped (< 5 products)[/]")
        return {}

    # Embed in one batch (or two if > 100)
    all_embeddings = []
    for i in range(0, len(texts), 100):
        resp = oai.embeddings.create(
            model=config.EMBEDDING_MODEL,
            input=texts[i:i + 100],
        )
        all_embeddings.extend([d.embedding for d in resp.data])

    X = np.array(all_embeddings, dtype=np.float32)

    # HDBSCAN: min_cluster_size scales with dataset size
    min_cs = max(3, len(texts) // 10)
    clusterer = HDBSCAN(min_cluster_size=min_cs, metric="euclidean")
    labels = clusterer.fit_predict(X)

    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    noise_count = (labels == -1).sum()
    console.print(f"[green]done[/] ({n_clusters} clusters, {noise_count} noise points)")

    sku_to_label = {sku: int(lbl) for sku, lbl in zip(skus, labels)}
    cluster_sizes = {str(c): int((labels == c).sum()) for c in set(labels) if c != -1}

    return {
        "n_clusters":    n_clusters,
        "cluster_sizes": cluster_sizes,
        "sku_labels":    sku_to_label,  # sku -> cluster id (-1 = noise)
    }


# ---------------------------------------------------------------------------
# Phase 3 — Price Histogram  (PRD section 9.1.1)
# ---------------------------------------------------------------------------

def _parse_price(raw: Any) -> float | None:
    if not isinstance(raw, str):
        return None
    m = re.search(r"[\d,]+\.?\d*", raw.replace(",", ""))
    return float(m.group()) if m else None


def build_price_histogram(df: pd.DataFrame) -> dict:
    """Compute price distribution for grounded constraint relaxation."""
    prices = [p for p in (_parse_price(r) for r in df["price"]) if p is not None]
    if not prices:
        return {}
    s = pd.Series(prices)
    return {
        "min":  round(s.min(),  2),
        "max":  round(s.max(),  2),
        "mean": round(s.mean(), 2),
        "p10":  round(s.quantile(0.10), 2),
        "p25":  round(s.quantile(0.25), 2),
        "p50":  round(s.quantile(0.50), 2),
        "p75":  round(s.quantile(0.75), 2),
        "p90":  round(s.quantile(0.90), 2),
        "count": len(prices),
        "relaxation_bands": {
            "tight_10pct":  [round(s.quantile(0.25), 2), round(s.quantile(0.75), 2)],
            "medium_20pct": [round(s.quantile(0.10), 2), round(s.quantile(0.90), 2)],
            "wide_full":    [round(s.min(), 2),           round(s.max(), 2)],
        },
    }


# ---------------------------------------------------------------------------
# Phase 1 — Schema Discovery  (PRD section 9.1.2)
# ---------------------------------------------------------------------------

_SCHEMA_SYSTEM = """\
You are a retail catalog intelligence engine.
Given a sample of products from a single category, discover every meaningful searchable attribute.

For each attribute output:
  name             : snake_case key
  type             : "binary_hard" | "continuous_soft" | "preference_soft"
                     binary_hard    = exact match required (load_type, form_factor, screen_technology)
                     continuous_soft = numeric, relax with tolerance (price, capacity, screen_size)
                     preference_soft = influences ranking but NEVER hard-filters (color, finish, style)
  unit             : physical unit if numeric (kg, inches, cu_ft, tons)
  observed_values  : deduplicated list of values seen in the sample
  canonical_values : normalised versions (e.g. "stainless steel" not "SS body")
  semantic_expressions : dict mapping natural-language phrases -> filter expression or list of values
                         e.g. {"big family size": ">=8", "energy efficient": ["A++","A+++"]}

Respond ONLY with a JSON object:
{
  "category_name": "<name>",
  "summary": "<one-line description of this product category>",
  "attributes": [ ... ]
}
"""


def _build_product_summary(row: pd.Series) -> dict:
    """Compact product summary for the schema-discovery prompt."""
    summary: dict[str, Any] = {
        "sku":   str(row.get("id", "")),
        "title": str(row.get("title", "")),
        "category": " > ".join(
            c for c in [
                row.get("category_level_2"),
                row.get("category_level_3"),
                row.get("category_level_4"),
            ]
            if isinstance(c, str) and c.strip() and c.lower() != "nan"
        ),
        "color":       str(row.get("color", "")),
        "size":        str(row.get("size",  "")),
        "price":       str(row.get("price", "")),
        "description": fix_unicode_escapes(str(row.get("description", ""))[:400]),
    }
    # Strip nan / empty
    return {k: v for k, v in summary.items() if v and v.lower() not in ("nan", "none", "")}


def discover_schema(oai: OpenAI, category: str, sample_df: pd.DataFrame) -> dict:
    """One LLM call per category -> attribute registry entry."""
    products = [_build_product_summary(row) for _, row in sample_df.iterrows()]
    prompt = (
        f"Category: {category}\n"
        f"Sample ({len(products)} representative products):\n\n"
        + json.dumps(products, indent=2)
        + "\n\nDiscover all meaningful searchable attributes for this product category."
    )
    resp = oai.chat.completions.create(
        model=config.CHAT_MODEL_SMART,
        messages=[
            {"role": "system", "content": _SCHEMA_SYSTEM},
            {"role": "user",   "content": prompt},
        ],
        temperature=0,
        response_format={"type": "json_object"},
        max_tokens=4096,  # Fix #9: was 2000, risk of truncation on large categories
    )
    choice = resp.choices[0]
    if choice.finish_reason == "length":  # Fix #9: explicit truncation check
        print(f"[catalog_brain] WARNING: schema response truncated for {category}", file=sys.stderr)

    raw = choice.message.content or "{}"
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        console.print(f"  [red]JSON parse failed for {category}[/]")
        return {"category_name": category, "attributes": [], "error": "parse_failed"}


# ---------------------------------------------------------------------------
# Phase 4 — Implicit Attribute Extraction  (PRD section 9.1.4)
# ---------------------------------------------------------------------------

_EXTRACT_SYSTEM = """\
You are extracting structured product attributes from product listings.
Given the attribute schema for a category and a batch of products,
extract the attribute values present or clearly inferable from each product's text.

Rules:
- Only extract attributes that are genuinely present or clearly inferable
- Use the canonical attribute names and values from the schema
- For continuous attributes, output the numeric value (not a string)
- If an attribute is absent, omit it entirely

Respond ONLY with a JSON object:
{
  "products": [
    { "sku": "...", "attributes": { "attr_name": value, ... } },
    ...
  ]
}
"""


def _build_extraction_input(row: pd.Series) -> dict:
    features_raw = row.get("key_features_raw", "")
    features = ""
    if isinstance(features_raw, str) and features_raw.strip():
        try:
            items = json.loads(features_raw)
            features = "; ".join(i.get("feature", "") for i in items if isinstance(i, dict))
        except (json.JSONDecodeError, TypeError):
            features = features_raw
        features = fix_unicode_escapes(features)
    return {
        "sku":         str(row.get("id", "")),
        "title":       str(row.get("title", "")),
        "features":    features,
        "description": fix_unicode_escapes(str(row.get("description", ""))[:400]),
    }


def extract_attributes_batch(
    oai: OpenAI,
    schema: dict,
    products: list[dict],
) -> list[dict]:
    """Extract structured attributes from a batch of products using gpt-4o-mini."""
    schema_slim = {
        "category": schema.get("category_name", ""),
        "attributes": [
            {
                "name":             a.get("name"),
                "type":             a.get("type"),
                "unit":             a.get("unit", ""),
                "canonical_values": a.get("canonical_values", a.get("observed_values", []))[:20],
            }
            for a in schema.get("attributes", [])
        ],
    }
    prompt = (
        f"Category schema:\n{json.dumps(schema_slim, indent=2)}\n\n"
        f"Products to analyse:\n{json.dumps(products, indent=2)}"
    )
    resp = oai.chat.completions.create(
        model=config.CHAT_MODEL_FAST,
        messages=[
            {"role": "system", "content": _EXTRACT_SYSTEM},
            {"role": "user",   "content": prompt},
        ],
        temperature=0,
        response_format={"type": "json_object"},
        max_tokens=4096,  # Fix #9: was 2000
    )
    choice = resp.choices[0]
    if choice.finish_reason == "length":  # Fix #9: explicit truncation check
        print("[catalog_brain] WARNING: extraction response truncated", file=sys.stderr)

    raw = choice.message.content or "{}"
    try:
        result = json.loads(raw)
        return result.get("products", [])
    except json.JSONDecodeError:
        return []


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------

def display_schema(category: str, schema: dict) -> None:
    type_style = {
        "binary_hard":     "[red]HARD [/]",
        "continuous_soft": "[yellow]SOFT [/]",
        "preference_soft": "[green]PREF [/]",
    }
    table = Table(
        title=f"[bold]{category}[/] — {schema.get('summary', '')}",
        box=box.SIMPLE_HEAVY,
        show_lines=False,
        expand=False,
    )
    table.add_column("Type",  width=7)
    table.add_column("Attribute", style="bold")
    table.add_column("Unit", width=8)
    table.add_column("Sample values / expressions", ratio=1)

    for attr in schema.get("attributes", []):
        a_type = attr.get("type", "?")
        vals   = attr.get("canonical_values", attr.get("observed_values", []))
        vals_str = ", ".join(str(v) for v in vals[:6])
        if len(vals) > 6:
            vals_str += f" (+{len(vals)-6} more)"
        sem = attr.get("semantic_expressions", {})
        if sem:
            sem_str = " | ".join(f'"{k}"={v}' for k, v in list(sem.items())[:3])
            vals_str += f"\n  [dim]{sem_str}[/]"
        table.add_row(
            type_style.get(a_type, a_type),
            attr.get("name", "?"),
            attr.get("unit", ""),
            vals_str,
        )
    console.print(table)


def display_histogram(category: str, hist: dict) -> None:
    if not hist:
        return
    console.print(
        f"  [dim]Price range ${hist['min']:.0f}-${hist['max']:.0f} "
        f"| median ${hist['p50']:.0f} | mean ${hist['mean']:.0f} "
        f"| relaxation tight=[${hist['relaxation_bands']['tight_10pct'][0]:.0f},"
        f"${hist['relaxation_bands']['tight_10pct'][1]:.0f}][/]"
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(
    schema_only: bool = False,
    extract_sample: int | None = None,
    target_categories: list[str] | None = None,
) -> None:
    console.rule("[bold cyan]Catalog Brain — World 1 Intelligence Layer[/]")

    # Load catalog
    df = pd.read_csv(config.LG_CSV_PATH, low_memory=False)
    df = df[df["status"] == "ACTIVE"].reset_index(drop=True)
    console.print(
        f"Loaded [bold]{len(df):,}[/] active products across "
        f"[bold]{df['category_level_2'].nunique()}[/] categories\n"
    )

    oai    = OpenAI(api_key=config.OPENAI_API_KEY)
    qdrant = QdrantClient(url=config.QDRANT_URL)

    # Determine categories to process
    all_cats = (
        df.groupby("category_level_2").size()
        .sort_values(ascending=False)
        .index.tolist()
    )
    categories = (
        [c for c in all_cats if c in target_categories]
        if target_categories
        else [c for c in all_cats if df[df["category_level_2"] == c].shape[0] >= 5]
    )
    console.print(f"Processing [bold]{len(categories)}[/] categories\n")

    # ---- Phase 1: Schema Discovery ----
    console.rule("[bold]Phase 1 — Schema Discovery[/]")

    registry: dict = {}

    # Load existing registry to allow resuming
    if REGISTRY_PATH.exists():
        with open(REGISTRY_PATH) as f:
            registry = json.load(f)
        console.print(f"[dim]Resuming — {len(registry)} categories already in registry[/]\n")

    for cat in categories:
        cat_df = df[df["category_level_2"] == cat].reset_index(drop=True)

        if cat in registry and registry[cat].get("attributes"):
            console.print(f"  [dim]Skipping {cat} (already in registry)[/]")
            continue

        console.print(f"\n[bold cyan]{cat}[/] ({len(cat_df)} products)")

        # Greedy sample (Fix #12: expanded _SAMPLE_FIELDS)
        sample = greedy_sample(cat_df)
        console.print(f"  Sampled [bold]{len(sample)}[/] representative products (greedy set-cover)")

        # Schema discovery
        console.print(f"  Calling gpt-4o for schema discovery...", end=" ")
        schema = discover_schema(oai, cat, sample)
        console.print(f"[green]done[/] ({len(schema.get('attributes', []))} attributes)")

        # Phase 3: Price histogram
        schema["price_histogram"] = build_price_histogram(cat_df)
        schema["product_count"]   = len(cat_df)

        registry[cat] = schema

        # Display
        display_schema(cat, schema)
        display_histogram(cat, schema["price_histogram"])

        # Save after each category (crash-safe)
        with open(REGISTRY_PATH, "w") as f:
            json.dump(registry, f, indent=2)

        time.sleep(0.3)  # rate limit courtesy pause

    # ---- Phase 2: HDBSCAN Cluster Graph (Fix #6) ----
    console.rule("[bold]Phase 2 — HDBSCAN Cluster Graph[/]")
    for cat in categories:
        cat_df = df[df["category_level_2"] == cat].reset_index(drop=True)
        if "cluster_graph" in registry.get(cat, {}):
            console.print(f"  [dim]Skipping {cat} clustering (already done)[/]")
            continue
        console.print(f"\n[bold cyan]{cat}[/] ({len(cat_df)} products)")
        cluster_info = build_cluster_graph(oai, cat, cat_df)
        registry[cat]["cluster_graph"] = cluster_info

        with open(REGISTRY_PATH, "w") as f:
            json.dump(registry, f, indent=2)

    console.print(f"\n[green]Registry saved:[/] {REGISTRY_PATH}")
    console.print(f"Total categories: [bold]{len(registry)}[/]")

    if schema_only:
        _print_summary(registry)
        return

    # ---- Phase 4: Implicit Attribute Extraction ----
    console.rule("[bold]Phase 4 — Implicit Attribute Extraction[/]")
    console.print(
        "[dim]Using gpt-4o-mini, batches of 10 products. "
        + (f"Sampling {extract_sample} per category." if extract_sample else "Processing all products.")
        + "[/]\n"
    )

    total_extracted = 0
    BATCH = 10

    with Progress(
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=console,
    ) as progress:
        for cat in categories:
            cat_df = df[df["category_level_2"] == cat].reset_index(drop=True)
            schema = registry.get(cat, {})
            if not schema.get("attributes"):
                continue

            work_df  = cat_df.head(extract_sample) if extract_sample else cat_df
            n        = len(work_df)
            n_batches = (n + BATCH - 1) // BATCH
            task = progress.add_task(f"{cat[:35]:<35}", total=n_batches)

            for start in range(0, n, BATCH):
                batch_rows = work_df.iloc[start : start + BATCH]
                products   = [_build_extraction_input(row) for _, row in batch_rows.iterrows()]

                extracted = extract_attributes_batch(oai, schema, products)

                # Update Qdrant payload for each product
                for item in extracted:
                    sku   = item.get("sku", "")
                    attrs = item.get("attributes", {})
                    if not sku or not attrs:
                        continue
                    try:
                        qdrant.set_payload(
                            collection_name=config.COLLECTION_NAME,
                            payload={
                                "extracted_attrs": attrs,
                                "catalog_brain":   True,
                            },
                            points=Filter(
                                must=[FieldCondition(key="sku", match=MatchValue(value=sku))]
                            ),
                        )
                        total_extracted += 1
                    except Exception as e:
                        console.print(f"[red]Qdrant update failed for {sku}: {e}[/]")

                progress.advance(task)
                time.sleep(0.1)

    console.print(f"\n[green]Extraction complete.[/] Updated [bold]{total_extracted}[/] Qdrant payloads.")
    _print_summary(registry)


def _print_summary(registry: dict) -> None:
    console.rule("[bold]Catalog Brain Summary[/]")
    table = Table(box=box.ROUNDED, expand=False)
    table.add_column("Category")
    table.add_column("Products", justify="right")
    table.add_column("Attributes", justify="right")
    table.add_column("Clusters", justify="right")
    table.add_column("Price Range")
    table.add_column("HARD", justify="right", style="red")
    table.add_column("SOFT", justify="right", style="yellow")
    table.add_column("PREF", justify="right", style="green")

    for cat, schema in sorted(registry.items(), key=lambda x: -x[1].get("product_count", 0)):
        attrs   = schema.get("attributes", [])
        hist    = schema.get("price_histogram", {})
        cluster = schema.get("cluster_graph", {})
        price_range = f"${hist['min']:.0f}-${hist['max']:.0f}" if hist else "-"
        n_clusters  = str(cluster.get("n_clusters", "-"))
        hard = sum(1 for a in attrs if a.get("type") == "binary_hard")
        soft = sum(1 for a in attrs if a.get("type") == "continuous_soft")
        pref = sum(1 for a in attrs if a.get("type") == "preference_soft")
        table.add_row(
            cat,
            str(schema.get("product_count", "?")),
            str(len(attrs)),
            n_clusters,
            price_range,
            str(hard),
            str(soft),
            str(pref),
        )

    console.print(table)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Catalog Brain — attribute intelligence pipeline")
    parser.add_argument("--schema-only",    action="store_true", help="Run Phase 1+2+3 only (no extraction)")
    parser.add_argument("--extract-sample", type=int, default=None, metavar="N",
                        help="Limit extraction to N products per category (default: all)")
    parser.add_argument("--categories",     nargs="+", metavar="CAT",
                        help="Limit to specific categories (space-separated)")
    args = parser.parse_args()

    main(
        schema_only=args.schema_only,
        extract_sample=args.extract_sample,
        target_categories=args.categories,
    )
