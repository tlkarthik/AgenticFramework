"""
Analytics Dashboard — PRD section: Analytics Dashboard + Demo-mode Analytics
-----------------------------------------------------------------------------
Shows:
  - Summary stats (searches, sessions, zero-result rate, CTR)
  - Top queries by volume
  - Zero-result queries  (catalog gaps the retailer must fix)
  - Trending queries     (rising in last 24 h vs prior 24 h)
  - Top products surfaced in search results

Usage:
    python analytics.py              # 7-day view (default)
    python analytics.py --days 1     # last 24 h
    python analytics.py --seed       # seed with realistic demo data, then show dashboard
"""

import argparse
import json
import random
import sys
import uuid
from datetime import datetime, timedelta, timezone

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from rich.columns import Columns
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

import analytics_store

console = Console()


# ---------------------------------------------------------------------------
# Demo-mode seed data  (PRD: "Pre-populated sample data shown on day 1")
# ---------------------------------------------------------------------------

# Realistic LG search queries with expected result counts
_SEED_QUERIES = [
    # High-volume: TVs
    ("oled tv",                       18, "TVs"),
    ("65 inch 4k tv",                 24, "TVs"),
    ("oled tv 55 inch",               14, "TVs"),
    ("smart tv under 1000",           21, "TVs"),
    ("gaming tv 120hz",               16, "TVs"),
    ("lg oled c4",                     8, "TVs"),
    ("4k tv with dolby atmos",        19, "TVs"),
    ("curved monitor",                11, "Monitors"),
    ("ultrawide monitor for work",    15, "Monitors"),
    ("27 inch monitor 4k",            22, "Monitors"),
    # Appliances
    ("front load washing machine",    18, "Washers & Dryers"),
    ("french door refrigerator",      17, "Refrigerators"),
    ("energy star refrigerator",      14, "Refrigerators"),
    ("dishwasher quiet operation",    11, "Dishwashers"),
    ("induction cooktop",              9, "Cooktops & Hoods"),
    ("window air conditioner",        13, "Air Conditioners"),
    ("over the range microwave",       8, "Microwaves"),
    ("double oven range",             10, "Ranges & Wall Ovens"),
    # Laptops
    ("lightweight laptop for college", 12, "Laptops"),
    ("thin and light laptop",          14, "Laptops"),
    ("lg gram laptop",                 9, "Laptops"),
    ("business laptop 16 inch",       10, "Laptops"),
    # Audio
    ("soundbar with dolby atmos",      8, "Soundbars"),
    ("wireless earbuds noise cancelling", 5, "Wireless Headphones"),
    ("outdoor speaker",                6, "Speakers"),
    # Zero-result catalog gaps
    ("lg tv remote replacement",       0, None),
    ("smart home hub",                 0, None),
    ("extended warranty",              0, None),
    ("tv wall bracket",                0, None),
    ("laptop charger replacement",     0, None),
    ("washer dryer combo under 800",   0, None),
    ("mini fridge for dorm",           0, None),
]

# Top SKUs to surface in fake search results
_SEED_SKUS = {
    "TVs":               ["OLED65C4PUA", "OLED55C4PUA", "65QNED80UQA", "OLED48B4PUA", "75QNED90UQA"],
    "Monitors":          ["27GP950-B", "34WK95U-W", "34WK650-W", "27UP850N-W", "32UN880-B"],
    "Washers & Dryers":  ["WM9000HVA", "WM5500HWA", "WM6500HWA", "DLGX9501K", "WM1455HWA"],
    "Refrigerators":     ["LRMXS3006S", "LRFXS2503S", "LHFS28XBS", "LFCS22520S", "LSXS26326S"],
    "Laptops":           ["16Z90Q-K.AAC7U1", "17Z90Q-K.AAC7U1", "14Z90Q-K.AAS6U1",
                          "17Z90Q-K.AAS6U1", "16T90R-K.AAB8U1"],
    "Soundbars":         ["SP9YA", "SP11RA", "SPD7Y", "SC9S", "DS90QY"],
    "Dishwashers":       ["LDFN4542S", "LDPH5554S", "LDTS5552S", "LDP6797ST", "LDT5678SS"],
    "Air Conditioners":  ["LW1517IVSM", "LW2516ER", "LP1419IVSM", "LW1019IVSM", "LW6017R"],
    "Wireless Headphones": ["TONE-T90S", "TONE-T60Q"],
    "Speakers":          ["XBOOM360", "PN7", "PL7"],
}


def seed_demo_data(days: int = 7) -> None:
    """
    Generate realistic search event history spread over the past N days.
    Simulates the PRD's 'demo-mode analytics' shown to retailers on day 1.
    """
    analytics_store.init_db()
    console.print("[bold cyan]Seeding demo analytics data...[/]")

    import sqlite3
    con = sqlite3.connect(analytics_store.DB_PATH)

    total = 0
    now = datetime.now(timezone.utc)

    for query, result_count, category in _SEED_QUERIES:
        # Number of occurrences: popular queries get more, zero-results get fewer
        base_count = random.randint(3, 25) if result_count > 0 else random.randint(1, 8)

        # Trending effect: spike queries in last 24 h for 4 randomly chosen queries
        trending_boost = random.choice([True, False, False, False])

        for _ in range(base_count):
            # Spread over last N days, with recency bias
            if trending_boost and random.random() < 0.6:
                hours_ago = random.uniform(0, 20)   # recent spike
            else:
                hours_ago = random.uniform(0, days * 24)

            ts = (now - timedelta(hours=hours_ago)).strftime("%Y-%m-%d %H:%M:%S")
            session_id = str(uuid.uuid4())

            skus = _SEED_SKUS.get(category, []) if category else []
            top_skus = random.sample(skus, min(5, len(skus))) if skus else []

            con.execute(
                """
                INSERT INTO search_events
                    (ts, session_id, query, query_clean, result_count, is_zero,
                     filters, top_skus, category_hint)
                VALUES (?, ?, ?, ?, ?, ?, '{}', ?, ?)
                """,
                (
                    ts, session_id, query, query, result_count,
                    1 if result_count == 0 else 0,
                    json.dumps(top_skus),  # Fix #10: proper JSON, handles apostrophes in SKUs
                    category,
                ),
            )
            total += 1

            # Add click events for ~20% of successful searches
            if result_count > 0 and top_skus and random.random() < 0.20:
                clicked = random.choice(top_skus)
                con.execute(
                    "INSERT INTO click_events (ts, session_id, query, clicked_sku, rank) VALUES (?,?,?,?,?)",
                    (ts, session_id, query, clicked, random.randint(1, 3)),
                )

    con.commit()
    con.close()
    console.print(f"[green]Seeded {total} search events across {len(_SEED_QUERIES)} query types[/]\n")


# ---------------------------------------------------------------------------
# Dashboard panels
# ---------------------------------------------------------------------------

def _stat_panel(label: str, value: str, color: str = "white") -> Panel:
    return Panel(
        f"[bold {color}]{value}[/]",
        title=label,
        border_style=color,
        padding=(0, 2),
    )


def render_dashboard(days: int = 7) -> None:
    console.rule(f"[bold cyan]LG Product Search — Analytics Dashboard (last {days}d)[/]")

    stats = analytics_store.summary_stats(days)

    # Summary row
    zero_color = "red" if (stats["zero_result_rate"] or 0) > 8 else "green"
    console.print(
        Columns([
            _stat_panel("Total Searches",   str(stats["total_searches"]),  "cyan"),
            _stat_panel("Sessions",          str(stats["sessions"]),         "blue"),
            _stat_panel("Unique Queries",    str(stats["unique_queries"]),   "magenta"),
            _stat_panel("Zero-Result Rate",  f"{stats['zero_result_rate']}%", zero_color),
            _stat_panel("Click-Through",     f"{stats['ctr_pct']}%",         "yellow"),
            _stat_panel("Avg Results / Q",   str(stats["avg_results"]),      "white"),
            _stat_panel("Session Depth",
                        f"{analytics_store.session_depth(days)} queries/session", "green"),
        ], equal=True, expand=True)
    )
    console.print()

    # ---- Top Queries ----
    top_q = analytics_store.top_queries(15, days)
    if top_q:
        t = Table(title="Top Queries", box=box.ROUNDED, expand=False)
        t.add_column("#",          width=3, style="dim")
        t.add_column("Query",      ratio=3)
        t.add_column("Searches",   justify="right", width=10)
        t.add_column("Avg Results",justify="right", width=12)
        t.add_column("Last Seen",  width=20, style="dim")
        for i, r in enumerate(top_q, 1):
            t.add_row(
                str(i),
                r["query"],
                str(r["searches"]),
                str(int(r["avg_results"])),
                r["last_seen"][:16],
            )
        console.print(t)
        console.print()

    # ---- Zero-Result Queries (Catalog Gaps) ----
    zero_q = analytics_store.zero_result_queries(15, days)
    if zero_q:
        t = Table(
            title="[bold red]Zero-Result Queries — Catalog Gaps[/]",
            box=box.ROUNDED, expand=False,
        )
        t.add_column("#",           width=3, style="dim")
        t.add_column("Query",       ratio=3)
        t.add_column("Occurrences", justify="right", width=12)
        t.add_column("Last Seen",   width=20, style="dim")
        for i, r in enumerate(zero_q, 1):
            t.add_row(
                str(i),
                f"[red]{r['query']}[/]",
                str(r["occurrences"]),
                r["last_seen"][:16],
            )
        console.print(t)
        console.print()
        console.print(
            Panel(
                "\n".join(
                    f"  [bold]{i}.[/] Add products or synonyms for: [yellow]{r['query']}[/]"
                    for i, r in enumerate(zero_q[:3], 1)
                ),
                title="[bold]Copilot Recommendations[/]",
                border_style="yellow",
            )
        )
        console.print()

    # ---- Trending Queries ----
    trending = analytics_store.trending_queries(10)
    if trending:
        t = Table(
            title="Trending Queries (last 24 h vs prior 24 h)",
            box=box.ROUNDED, expand=False,
        )
        t.add_column("Query",        ratio=3)
        t.add_column("Recent (24 h)", justify="right", width=14)
        t.add_column("Prior (24 h)",  justify="right", width=13)
        t.add_column("Growth",        width=10)
        for r in trending:
            ratio = r["ratio"]
            if ratio >= 3:
                trend_str = "[bold green]NEW [/]"
            elif ratio >= 1.5:
                trend_str = f"[green]+{ratio:.1f}x[/]"
            else:
                trend_str = f"[dim]{ratio:.1f}x[/]"
            t.add_row(r["query"], str(r["recent"]), str(r["prior"]), trend_str)
        console.print(t)
        console.print()

    # ---- Top Products ----
    top_prods = analytics_store.top_products(10, days)
    if top_prods:
        t = Table(title="Top Products in Search Results", box=box.ROUNDED, expand=False)
        t.add_column("SKU",      width=18)
        t.add_column("Surfaces", justify="right", width=10)
        t.add_column("Clicks",   justify="right", width=8)
        t.add_column("CTR",      justify="right", width=8)
        for r in top_prods:
            ctr_color = "green" if r["ctr_pct"] >= 10 else "yellow" if r["ctr_pct"] >= 5 else "dim"
            t.add_row(
                r["sku"],
                str(r["surfaces"]),
                str(r["clicks"]),
                f"[{ctr_color}]{r['ctr_pct']}%[/]",
            )
        console.print(t)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Analytics dashboard for LG product search POC")
    parser.add_argument("--days",  type=int, default=7, help="Lookback window in days (default: 7)")
    parser.add_argument("--seed",  action="store_true",  help="Seed demo data then show dashboard")
    parser.add_argument("--reset", action="store_true",  help="Delete existing analytics DB before seeding")
    args = parser.parse_args()

    if args.reset and analytics_store.DB_PATH.exists():
        analytics_store.DB_PATH.unlink()
        console.print("[yellow]Analytics DB reset.[/]\n")

    if args.seed:
        seed_demo_data(days=args.days)

    analytics_store.init_db()
    render_dashboard(args.days)


if __name__ == "__main__":
    main()
