"""
Data quality tests for the FreshMart NZ pipeline.
Run from the project root: pytest tests/test_pipeline.py -v
"""

import os
import sqlite3
import pytest
from datetime import datetime, timedelta

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW_DIR = os.path.join(PROJECT_ROOT, "data", "raw")
RAW_DB = os.path.join(PROJECT_ROOT, "data", "processed", "freshmart_raw.db")
ANALYTICS_DB = os.path.join(PROJECT_ROOT, "data", "processed", "freshmart_analytics.db")


@pytest.fixture(scope="module")
def raw_conn():
    if not os.path.exists(RAW_DB):
        pytest.skip("Raw DB not found. Run the pipeline first.")
    conn = sqlite3.connect(RAW_DB)
    yield conn
    conn.close()


@pytest.fixture(scope="module")
def analytics_conn():
    if not os.path.exists(ANALYTICS_DB):
        pytest.skip("Analytics DB not found. Run the pipeline first.")
    conn = sqlite3.connect(ANALYTICS_DB)
    yield conn
    conn.close()


# ---------------------------------------------------------------------------
# Test 1: Extraction row counts
# ---------------------------------------------------------------------------

def test_extraction_row_counts(raw_conn):
    """Transactions > 9000, products == 150, stores == 8."""
    txn_count = raw_conn.execute("SELECT COUNT(*) FROM raw_transactions").fetchone()[0]
    prod_count = raw_conn.execute("SELECT COUNT(*) FROM raw_products").fetchone()[0]
    store_count = raw_conn.execute("SELECT COUNT(*) FROM raw_stores").fetchone()[0]

    assert txn_count > 9000, f"Expected >9000 transactions, got {txn_count}"
    assert prod_count == 150, f"Expected 150 products, got {prod_count}"
    assert store_count == 8, f"Expected 8 stores, got {store_count}"


# ---------------------------------------------------------------------------
# Test 2: No negative revenue in staging
# ---------------------------------------------------------------------------

def test_no_negative_revenue(raw_conn):
    """All stg_transactions.line_total must be >= 0."""
    neg = raw_conn.execute(
        "SELECT COUNT(*) FROM stg_transactions WHERE line_total < 0"
    ).fetchone()[0]
    assert neg == 0, f"Found {neg} rows with negative line_total"


# ---------------------------------------------------------------------------
# Test 3: Date range validation
# ---------------------------------------------------------------------------

def test_date_range(raw_conn):
    """All transaction dates must fall within the last 13 months."""
    floor = (datetime(2024, 12, 31) - timedelta(days=13 * 31)).strftime("%Y-%m-%d")
    ceiling = "2024-12-31"

    bad = raw_conn.execute(
        f"SELECT COUNT(*) FROM stg_transactions WHERE date < '{floor}' OR date > '{ceiling}'"
    ).fetchone()[0]
    assert bad == 0, f"{bad} dates fall outside the expected range [{floor}, {ceiling}]"


# ---------------------------------------------------------------------------
# Test 4: All store_ids are valid
# ---------------------------------------------------------------------------

def test_store_ids_valid(raw_conn):
    """Every store_id in stg_transactions must exist in stg_stores."""
    orphan = raw_conn.execute("""
        SELECT COUNT(*) FROM stg_transactions t
        LEFT JOIN stg_stores s ON t.store_id = s.store_id
        WHERE s.store_id IS NULL
    """).fetchone()[0]
    assert orphan == 0, f"Found {orphan} transactions with unknown store_ids"


# ---------------------------------------------------------------------------
# Test 5: Mart table completeness
# ---------------------------------------------------------------------------

def test_mart_completeness(analytics_conn):
    """All 4 mart tables must exist in the analytics DB and contain rows."""
    marts = [
        "mart_daily_sales",
        "mart_product_performance",
        "mart_store_comparison",
        "mart_customer_segments",
    ]
    for mart in marts:
        try:
            count = analytics_conn.execute(f"SELECT COUNT(*) FROM {mart}").fetchone()[0]
        except sqlite3.OperationalError:
            pytest.fail(f"Table '{mart}' does not exist in analytics DB")
        assert count > 0, f"Table '{mart}' exists but has 0 rows"
