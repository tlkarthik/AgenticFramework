"""
Cross-Sell & Upsell Engine  (PRD section 4 — Recommendations)
--------------------------------------------------------------
Two PRD worlds maintained:

  World 1 (offline, run once):
    generate_bundle_rules() — LLM reads the attribute registry and decides
    which categories naturally complement each other, and WHY.
    Saved to bundle_rules.json.

  World 2 (online, per query, no LLM):
    get_recommendations() — reads pre-computed rules, fires 2-4 fast
    Qdrant queries, returns cross-sell + upsell products.

Usage:
    python crosssell.py                          # generate rules + demo
    python crosssell.py --query "OLED 55 tv"     # demo with a specific query
    python crosssell.py --rules-only             # (re)generate bundle rules only
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue, Range
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

import config

console = Console()

BUNDLE_RULES_PATH = Path(__file__).parent / "bundle_rules.json"
REGISTRY_PATH     = Path(__file__).parent / "attribute_registry.json"

# ---------------------------------------------------------------------------
# World 1 — Bundle Rule Generation  (offline, LLM-heavy)
# ---------------------------------------------------------------------------

_BUNDLE_SYSTEM = """\
You are a retail merchandising expert building cross-sell and upsell rules for an electronics
and appliance retailer (LG product catalog).

Given the full list of product categories available in the catalog, define:
1. cross_sell: which other categories a buyer of this category would ALSO likely need
2. upsell_signal: what makes a product a genuine upgrade (higher price + what attribute improves)
3. rationale: 1-sentence shopper psychology explanation

Rules:
- Only reference categories that exist in the provided list
- Cross-sell must be a DIFFERENT category (not the same)
- Limit to 2-3 cross-sell categories per entry (quality over quantity)
- Upsell is always within the SAME category

Respond with ONLY a JSON object:
{
  "CategoryName": {
    "cross_sell": [
      {
        "category": "exact category name from list",
        "intent": "short phrase explaining why (e.g. 'audio upgrade for new TV')"
      }
    ],
    "upsell_signal": "e.g. larger screen + higher resolution",
    "rationale": "one-sentence shopper psychology"
  },
  ...
}
Include ALL categories in the input list.
"""


def generate_bundle_rules(oai: OpenAI, registry: dict) -> dict:
    """
    One LLM call (gpt-4o) — generates cross-sell + upsell rules for every
    category in the attribute registry. Saved to bundle_rules.json.
    """
    categories = list(registry.keys())
    category_summaries = {
        cat: {
            "product_count": registry[cat].get("product_count", 0),
            "summary":       registry[cat].get("summary", ""),
            "attributes":    [a["name"] for a in registry[cat].get("attributes", [])],
        }
        for cat in categories
    }

    prompt = (
        f"Available categories ({len(categories)} total):\n"
        + json.dumps(category_summaries, indent=2)
        + "\n\nGenerate cross-sell and upsell rules for every category."
    )

    resp = oai.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": _BUNDLE_SYSTEM},
            {"role": "user",   "content": prompt},
        ],
        temperature=0,
        response_format={"type": "json_object"},
        max_tokens=3000,
    )
    raw = resp.choices[0].message.content or "{}"
    try:
        rules = json.loads(raw)
    except json.JSONDecodeError:
        console.print("[red]Bundle rule parse failed — check LLM output[/]")
        rules = {}

    with open(BUNDLE_RULES_PATH, "w") as f:
        json.dump(rules, f, indent=2)
    return rules


def load_bundle_rules() -> dict:
    if BUNDLE_RULES_PATH.exists():
        with open(BUNDLE_RULES_PATH) as f:
            return json.load(f)
    return {}


# ---------------------------------------------------------------------------
# World 2 — Online Recommendations  (no LLM, Qdrant-only)
# ---------------------------------------------------------------------------

def _qdrant_top(
    qdrant: QdrantClient,
    query_vector: list[float],
    category: str,
    excluded_skus: set[str],
    price_min: float | None = None,
    limit: int = 3,
) -> list[dict]:
    """Find top-N products in `category` matching `query_vector`, skipping shown SKUs."""
    conditions = [FieldCondition(key="category_l2", match=MatchValue(value=category))]
    if price_min is not None:
        conditions.append(FieldCondition(key="price", range=Range(gte=price_min)))

    resp = qdrant.query_points(
        collection_name=config.COLLECTION_NAME,
        query=query_vector,
        using="dense",
        query_filter=Filter(must=conditions),
        limit=limit + len(excluded_skus),   # over-fetch to allow dedup
        with_payload=True,
    )
    results = []
    for r in resp.points:
        if r.payload and r.payload.get("sku") not in excluded_skus:
            results.append({"score": r.score, **r.payload})
        if len(results) >= limit:
            break
    return results


def get_recommendations(
    qdrant: QdrantClient,
    query_vector: list[float],
    top_result: dict,
    excluded_skus: set[str],
    bundle_rules: dict,
    max_crosssell: int = 2,
    max_upsell: int = 1,
) -> dict[str, list[dict]]:
    """
    World 2 entry point — pure Qdrant, no LLM.

    Returns:
      {
        "upsell":     [ {sku, title, price, ...}, ... ],
        "cross_sell": [ {sku, title, price, intent, ...}, ... ],
      }
    """
    category  = top_result.get("category_l2", "")
    price     = top_result.get("price") or 0
    result_skus = excluded_skus | {top_result.get("sku", "")}

    rules = bundle_rules.get(category, {})
    output: dict[str, list] = {"upsell": [], "cross_sell": []}

    # ---- Upsell: same category, meaningfully higher price ----
    upsell_floor = price * 1.20 if price else None   # at least 20% more expensive
    if upsell_floor:
        upsell_hits = _qdrant_top(
            qdrant, query_vector, category,
            result_skus, price_min=upsell_floor, limit=max_upsell,
        )
        for u in upsell_hits:
            u["_rec_type"]   = "upsell"
            u["_rec_intent"] = rules.get("upsell_signal", "premium upgrade")
        output["upsell"] = upsell_hits

    # ---- Cross-sell: different categories from bundle rules ----
    cross_sell_rules = rules.get("cross_sell", [])
    for rule in cross_sell_rules[:max_crosssell]:
        cs_cat    = rule.get("category", "")
        cs_intent = rule.get("intent", "")
        if not cs_cat:
            continue
        hits = _qdrant_top(qdrant, query_vector, cs_cat, result_skus, limit=1)
        for h in hits:
            h["_rec_type"]   = "cross_sell"
            h["_rec_intent"] = cs_intent
            h["_rec_cat"]    = cs_cat
        output["cross_sell"].extend(hits)

    return output


# ---------------------------------------------------------------------------
# Display
# ---------------------------------------------------------------------------

def display_recommendations(
    top_result: dict,
    recs: dict[str, list[dict]],
) -> None:
    upsell    = recs.get("upsell", [])
    crosssell = recs.get("cross_sell", [])

    if not upsell and not crosssell:
        return

    rows: list[tuple] = []

    for u in upsell:
        orig_price  = top_result.get("price") or 0
        upgrade_pct = int(((u.get("price") or 0) - orig_price) / orig_price * 100) if orig_price else 0
        price_str   = f"${u['price']:.0f}" if u.get("price") else "—"
        sale_str    = f" ([green]${u['sale_price']:.0f}[/])" if u.get("sale_price") else ""
        rating      = f"{u['rating']:.1f}*" if u.get("rating") else "—"
        rows.append((
            "[bold yellow]UPSELL[/]",
            u.get("sku", "—"),
            u.get("title", "—"),
            f"{price_str}{sale_str}",
            rating,
            f"[dim]{u.get('_rec_intent', '')} (+{upgrade_pct}%)[/]",
        ))

    for cs in crosssell:
        price_str = f"${cs['price']:.0f}" if cs.get("price") else "—"
        sale_str  = f" ([green]${cs['sale_price']:.0f}[/])" if cs.get("sale_price") else ""
        rating    = f"{cs['rating']:.1f}*" if cs.get("rating") else "—"
        rows.append((
            f"[bold cyan]+ {cs.get('_rec_cat','').upper()[:12]}[/]",
            cs.get("sku", "—"),
            cs.get("title", "—"),
            f"{price_str}{sale_str}",
            rating,
            f"[dim]{cs.get('_rec_intent', '')}[/]",
        ))

    table = Table(
        title=f"Complete Your Setup  (based on: {top_result.get('short_title', top_result.get('title',''))[:50]})",
        box=box.SIMPLE_HEAVY,
        show_lines=False,
        expand=True,
    )
    table.add_column("Type",    width=16)
    table.add_column("SKU",     width=14)
    table.add_column("Product", width=38, no_wrap=True)
    table.add_column("Price",   width=14)
    table.add_column("Rating",  width=8)
    table.add_column("Why",     ratio=1)

    for rec_type, sku, title, price_str, rating, why in rows:
        table.add_row(rec_type, sku, title[:36], price_str, rating, why)

    console.print(table)


# ---------------------------------------------------------------------------
# Standalone demo
# ---------------------------------------------------------------------------

def _demo(query: str, top_k: int = 5) -> None:
    """Run a search and show recommendations — for demo/testing.  (Fix #15)"""
    # Import here to avoid circular imports at module load time
    from search import search, display_results

    oai    = OpenAI(api_key=config.OPENAI_API_KEY)
    qdrant = QdrantClient(url=config.QDRANT_URL)
    rules  = load_bundle_rules()

    console.rule(f"[bold cyan]Search + Recommendations: \"{query}\"[/]")

    # Fix #15: delegate to search.search() instead of duplicating the pipeline
    results, query_vector = search(oai, qdrant, query, top_k)
    display_results(query, results)

    if results:
        top_result    = results[0]
        excluded_skus = {r.get("sku", "") for r in results}
        recs = get_recommendations(qdrant, query_vector, top_result, excluded_skus, rules)
        display_recommendations(top_result, recs)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Cross-sell & upsell engine")
    parser.add_argument("--rules-only", action="store_true", help="(Re)generate bundle rules and exit")
    parser.add_argument("--query",      type=str, default=None, help="Demo query")
    parser.add_argument("--top",        type=int, default=5,    help="Number of search results")
    args = parser.parse_args()

    oai = OpenAI(api_key=config.OPENAI_API_KEY)

    # ---- World 1: generate (or load) bundle rules ----
    if not BUNDLE_RULES_PATH.exists() or args.rules_only:
        if not REGISTRY_PATH.exists():
            console.print("[red]attribute_registry.json not found — run catalog_brain.py first.[/]")
            return

        with open(REGISTRY_PATH) as f:
            registry = json.load(f)

        console.rule("[bold]World 1 — Generating Bundle Rules[/]")
        console.print(f"  {len(registry)} categories -> gpt-4o… ", end="")
        rules = generate_bundle_rules(oai, registry)
        console.print(f"[green]done[/] — {len(rules)} categories covered")
        console.print(f"  Saved to [bold]{BUNDLE_RULES_PATH}[/]\n")

        # Print a sample
        _print_rules_summary(rules)

        if args.rules_only:
            return
    else:
        rules = load_bundle_rules()
        console.print(f"[dim]Bundle rules loaded from {BUNDLE_RULES_PATH} ({len(rules)} categories)[/]\n")

    # ---- Demo query ----
    queries = (
        [args.query] if args.query
        else [
            "OLED 55 inch TV",
            "front load washing machine",
            "LG gram laptop 16 inch",
        ]
    )
    for q in queries:
        _demo(q, top_k=args.top)
        console.print()


def _print_rules_summary(rules: dict) -> None:
    console.rule("[bold]Bundle Rules Summary[/]")
    table = Table(box=box.ROUNDED, expand=False)
    table.add_column("Category",     ratio=2)
    table.add_column("Cross-Sells",  ratio=3)
    table.add_column("Upsell Signal",ratio=2)

    for cat, rule in sorted(rules.items()):
        cs_list = ", ".join(
            f"{cs['category']} ({cs['intent']})"
            for cs in rule.get("cross_sell", [])
        )
        table.add_row(
            cat,
            cs_list or "[dim]—[/]",
            rule.get("upsell_signal", "—"),
        )
    console.print(table)


if __name__ == "__main__":
    main()
