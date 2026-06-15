"""
Transform: Execute staging and mart SQL files against the raw SQLite database.
Runs data quality checks after each layer.
"""

import os
import sqlite3

PROCESSED_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
RAW_DB = os.path.join(PROCESSED_DIR, "freshmart_raw.db")
SQL_DIR = os.path.join(os.path.dirname(__file__), "..", "sql")

STAGING_FILES = [
    "staging/stg_products.sql",
    "staging/stg_stores.sql",
    "staging/stg_transactions.sql",
]

MART_FILES = [
    "marts/mart_daily_sales.sql",
    "marts/mart_product_performance.sql",
    "marts/mart_store_comparison.sql",
    "marts/mart_customer_segments.sql",
]


def _run_sql_file(conn: sqlite3.Connection, rel_path: str) -> None:
    full_path = os.path.join(SQL_DIR, rel_path)
    with open(full_path, "r", encoding="utf-8") as f:
        sql = f.read()
    conn.executescript(sql)


def _table_count(conn: sqlite3.Connection, table: str) -> int:
    row = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()
    return row[0] if row else 0


def _data_quality_checks(conn: sqlite3.Connection) -> None:
    print("\n[Transform] Running data quality checks...")

    # 1. No negative revenue
    neg = conn.execute(
        "SELECT COUNT(*) FROM stg_transactions WHERE line_total < 0"
    ).fetchone()[0]
    status = "PASS" if neg == 0 else f"FAIL ({neg} rows)"
    print(f"  No negative line_total          : {status}")

    # 2. All store_ids in staging are valid
    orphan = conn.execute("""
        SELECT COUNT(*) FROM stg_transactions t
        LEFT JOIN stg_stores s ON t.store_id = s.store_id
        WHERE s.store_id IS NULL
    """).fetchone()[0]
    status = "PASS" if orphan == 0 else f"FAIL ({orphan} orphan store_ids)"
    print(f"  All store_ids valid              : {status}")

    # 3. Date range within last 13 months
    bad_dates = conn.execute("""
        SELECT COUNT(*) FROM stg_transactions
        WHERE date < date('2024-01-01', '-13 months')
           OR date > date('2024-12-31')
    """).fetchone()[0]
    status = "PASS" if bad_dates == 0 else f"WARN ({bad_dates} dates out of range)"
    print(f"  Date range within 13 months     : {status}")

    # 4. Mart tables populated
    for mart in ["mart_daily_sales", "mart_product_performance",
                 "mart_store_comparison", "mart_customer_segments"]:
        n = _table_count(conn, mart)
        status = "PASS" if n > 0 else "FAIL (0 rows)"
        print(f"  {mart:<40}: {status} ({n:,} rows)")


def transform() -> dict:
    conn = sqlite3.connect(RAW_DB)

    print("\n[Transform] Running staging layer...")
    for sql_file in STAGING_FILES:
        _run_sql_file(conn, sql_file)
        table = os.path.splitext(os.path.basename(sql_file))[0]
        n = _table_count(conn, table)
        print(f"  {table:<30} → {n:,} rows")

    print("\n[Transform] Running mart layer...")
    for sql_file in MART_FILES:
        _run_sql_file(conn, sql_file)
        table = os.path.splitext(os.path.basename(sql_file))[0]
        n = _table_count(conn, table)
        print(f"  {table:<30} → {n:,} rows")

    _data_quality_checks(conn)

    results = {
        table: _table_count(conn, table)
        for sql_file in MART_FILES
        for table in [os.path.splitext(os.path.basename(sql_file))[0]]
    }

    conn.commit()
    conn.close()

    print(f"\n[Transform Summary] All stages complete.")
    return results


if __name__ == "__main__":
    transform()
