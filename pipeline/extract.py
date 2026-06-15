"""
Extract: Load raw CSVs from data/raw/ into SQLite (data/processed/freshmart_raw.db).
"""

import os
import sqlite3
import pandas as pd

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
PROCESSED_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
RAW_DB = os.path.join(PROCESSED_DIR, "freshmart_raw.db")


def _validate_transactions(df: pd.DataFrame) -> None:
    null_counts = df[["transaction_id", "date", "store_id", "product_id", "unit_price", "quantity"]].isnull().sum()
    if null_counts.any():
        print(f"  [WARN] Null values found:\n{null_counts[null_counts > 0]}")

    bad_price = (df["unit_price"] <= 0).sum()
    if bad_price:
        print(f"  [WARN] {bad_price} rows with unit_price <= 0")

    bad_qty = (df["quantity"] <= 0).sum()
    if bad_qty:
        print(f"  [WARN] {bad_qty} rows with quantity <= 0")

    dates = pd.to_datetime(df["date"], errors="coerce")
    bad_dates = dates.isnull().sum()
    if bad_dates:
        print(f"  [WARN] {bad_dates} unparseable dates")
    else:
        print(f"  Date range: {dates.min().date()} → {dates.max().date()}")

    print(f"  Returns: {df['is_return'].sum()} rows ({df['is_return'].mean()*100:.1f}%)")


def extract() -> dict:
    os.makedirs(PROCESSED_DIR, exist_ok=True)

    # Remove stale DB so re-runs are idempotent
    if os.path.exists(RAW_DB):
        os.remove(RAW_DB)

    conn = sqlite3.connect(RAW_DB)

    results = {}

    # --- Transactions ---
    txn_path = os.path.join(RAW_DIR, "transactions.csv")
    df_txn = pd.read_csv(txn_path)
    print(f"\n[Extract] transactions.csv")
    _validate_transactions(df_txn)
    df_txn.to_sql("raw_transactions", conn, if_exists="replace", index=False)
    results["transactions"] = len(df_txn)
    print(f"  Loaded {len(df_txn):,} rows → raw_transactions")

    # --- Products ---
    prod_path = os.path.join(RAW_DIR, "products.csv")
    df_prod = pd.read_csv(prod_path)
    print(f"\n[Extract] products.csv")
    null_prod = df_prod[["product_id", "product_name", "category", "unit_price", "unit_cost"]].isnull().sum()
    if null_prod.any():
        print(f"  [WARN] Nulls: {null_prod[null_prod > 0].to_dict()}")
    bad_margin = (df_prod["unit_price"] <= df_prod["unit_cost"]).sum()
    if bad_margin:
        print(f"  [WARN] {bad_margin} products with unit_price <= unit_cost")
    df_prod.to_sql("raw_products", conn, if_exists="replace", index=False)
    results["products"] = len(df_prod)
    print(f"  Loaded {len(df_prod):,} rows → raw_products")

    # --- Stores ---
    store_path = os.path.join(RAW_DIR, "stores.csv")
    df_store = pd.read_csv(store_path)
    print(f"\n[Extract] stores.csv")
    df_store.to_sql("raw_stores", conn, if_exists="replace", index=False)
    results["stores"] = len(df_store)
    print(f"  Loaded {len(df_store):,} rows → raw_stores")

    conn.commit()
    conn.close()

    print(
        f"\n[Extract Summary] Extracted {results['transactions']:,} transactions, "
        f"{results['products']} products, {results['stores']} stores"
    )
    print(f"  Raw DB: {os.path.abspath(RAW_DB)}")
    return results


if __name__ == "__main__":
    extract()
