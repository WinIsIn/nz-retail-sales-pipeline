"""
Load: Copy mart tables from the raw/transform DB into the final analytics DB.
Also exports the weekly summary report as a CSV.
"""

import os
import sqlite3
import pandas as pd
from datetime import datetime

PROCESSED_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
RAW_DB = os.path.join(PROCESSED_DIR, "freshmart_raw.db")
ANALYTICS_DB = os.path.join(PROCESSED_DIR, "freshmart_analytics.db")
WEEKLY_CSV = os.path.join(PROCESSED_DIR, "weekly_summary.csv")
SQL_DIR = os.path.join(os.path.dirname(__file__), "..", "sql")

MART_TABLES = [
    "mart_daily_sales",
    "mart_product_performance",
    "mart_store_comparison",
    "mart_customer_segments",
]


def load() -> dict:
    if os.path.exists(ANALYTICS_DB):
        os.remove(ANALYTICS_DB)

    src = sqlite3.connect(RAW_DB)
    dst = sqlite3.connect(ANALYTICS_DB)

    results = {}
    total_records = 0

    print("\n[Load] Writing mart tables to analytics DB...")
    for table in MART_TABLES:
        df = pd.read_sql(f"SELECT * FROM {table}", src)
        df.to_sql(table, dst, if_exists="replace", index=False)
        results[table] = len(df)
        total_records += len(df)
        print(f"  {table:<40} → {len(df):,} rows")

    # Also copy staging tables (used by dashboard)
    for stg in ["stg_transactions", "stg_products", "stg_stores"]:
        df = pd.read_sql(f"SELECT * FROM {stg}", src)
        df.to_sql(stg, dst, if_exists="replace", index=False)

    # Generate weekly summary CSV
    print("\n[Load] Generating weekly_summary.csv...")
    weekly_sql_path = os.path.join(SQL_DIR, "reports", "weekly_summary.sql")
    with open(weekly_sql_path, "r", encoding="utf-8") as f:
        weekly_sql = f.read()

    # Execute weekly summary against the raw DB (has all staging tables)
    df_weekly = pd.read_sql(weekly_sql, src)
    df_weekly.to_csv(WEEKLY_CSV, index=False)
    print(f"  weekly_summary.csv  → {len(df_weekly)} weeks")

    # Add pipeline run metadata to analytics DB
    meta = pd.DataFrame([{
        "run_at": datetime.now().isoformat(),
        "total_records_loaded": total_records,
        "tables_loaded": len(MART_TABLES),
    }])
    meta.to_sql("pipeline_run_log", dst, if_exists="append", index=False)

    src.close()
    dst.commit()
    dst.close()

    run_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(
        f"\n[Load Summary] {total_records:,} total records loaded | "
        f"Pipeline run: {run_ts}"
    )
    print(f"  Analytics DB: {os.path.abspath(ANALYTICS_DB)}")
    return results


if __name__ == "__main__":
    load()
