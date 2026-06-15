"""
Orchestrator: runs Extract → Transform → Load in sequence.
Run from the project root:  python pipeline/run_pipeline.py
"""

import os
import sys
import time
import sqlite3
from datetime import datetime

# Allow imports from the project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pipeline.extract import extract
from pipeline.transform import transform
from pipeline.load import load

PROCESSED_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
ANALYTICS_DB = os.path.join(PROCESSED_DIR, "freshmart_analytics.db")


def _pipeline_kpis() -> dict:
    """Pull headline KPIs from the analytics DB for the final summary."""
    if not os.path.exists(ANALYTICS_DB):
        return {}
    conn = sqlite3.connect(ANALYTICS_DB)
    try:
        total_rev = conn.execute(
            "SELECT ROUND(SUM(total_revenue), 2) FROM mart_daily_sales"
        ).fetchone()[0]
        top_store = conn.execute(
            "SELECT store_name FROM mart_store_comparison "
            "GROUP BY store_id, store_name ORDER BY SUM(total_revenue) DESC LIMIT 1"
        ).fetchone()
        top_cat = conn.execute(
            "SELECT category FROM mart_product_performance "
            "GROUP BY category ORDER BY SUM(total_revenue) DESC LIMIT 1"
        ).fetchone()
        weekly_rev = conn.execute(
            "SELECT ROUND(AVG(total_revenue),2) FROM ("
            "  SELECT SUM(total_revenue) AS total_revenue "
            "  FROM mart_daily_sales GROUP BY year, month"
            ")"
        ).fetchone()[0]
        return {
            "total_revenue": total_rev,
            "top_store": top_store[0] if top_store else "N/A",
            "top_category": top_cat[0] if top_cat else "N/A",
            "avg_monthly_revenue": weekly_rev,
        }
    finally:
        conn.close()


def run():
    print("=" * 60)
    print("  FreshMart NZ — Retail Sales Analytics Pipeline")
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    pipeline_start = time.time()

    # ---- EXTRACT ----
    print("\n>>> STEP 1/3: EXTRACT")
    t0 = time.time()
    try:
        extract_results = extract()
    except Exception as e:
        print(f"[ERROR] Extract failed: {e}")
        raise
    print(f"    Extract completed in {time.time() - t0:.1f}s")

    # ---- TRANSFORM ----
    print("\n>>> STEP 2/3: TRANSFORM")
    t0 = time.time()
    try:
        transform_results = transform()
    except Exception as e:
        print(f"[ERROR] Transform failed: {e}")
        raise
    print(f"    Transform completed in {time.time() - t0:.1f}s")

    # ---- LOAD ----
    print("\n>>> STEP 3/3: LOAD")
    t0 = time.time()
    try:
        load_results = load()
    except Exception as e:
        print(f"[ERROR] Load failed: {e}")
        raise
    print(f"    Load completed in {time.time() - t0:.1f}s")

    elapsed = time.time() - pipeline_start

    # ---- FINAL SUMMARY ----
    kpis = _pipeline_kpis()

    print("\n" + "=" * 60)
    print("  PIPELINE COMPLETE")
    print("=" * 60)
    print(f"  Total time       : {elapsed:.1f} seconds")
    print()
    print("  Tables loaded:")
    for table, rows in load_results.items():
        print(f"    {table:<40} {rows:>6,} rows")
    print()
    if kpis:
        print(f"  Total revenue    : NZD ${kpis['total_revenue']:,.2f}")
        print(f"  Avg monthly rev  : NZD ${kpis['avg_monthly_revenue']:,.2f}")
        print(f"  Top store        : {kpis['top_store']}")
        print(f"  Top category     : {kpis['top_category']}")
    print()
    print("  To view the dashboard:")
    print("    python -m streamlit run dashboard/app.py")
    print("=" * 60)


if __name__ == "__main__":
    run()
