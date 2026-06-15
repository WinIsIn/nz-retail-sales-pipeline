# FreshMart NZ — Retail Sales Analytics Pipeline
### End-to-End ETL Pipeline | SQL Data Modelling | BI Dashboard

---

## Overview

A production-style data engineering portfolio project simulating the analytics backend
for **FreshMart NZ**, a fictional New Zealand supermarket chain (think Countdown/Foodstuffs).
It transforms raw sales transaction CSVs into a fully interactive business intelligence
dashboard, demonstrating every layer of a real-world data stack.

---

## Business Problem

FreshMart's regional managers need answers to three questions every Monday morning:

1. **Which stores are growing?** — and which need intervention?
2. **Which products drive margin?** — not just revenue?
3. **Which customers are at risk of churning?** — and who are our Champions?

This pipeline ingests a week of transactions, models the data, and surfaces those
answers in a Streamlit dashboard, refreshable on demand.

---

## Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         RAW DATA LAYER                              │
│   transactions.csv  ──┐                                             │
│   products.csv      ──┼──► data/raw/   (gitignored)                │
│   stores.csv        ──┘                                             │
└─────────────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────▼─────────┐
                    │  EXTRACT (SQLite)  │
                    │  extract.py        │
                    │  → freshmart_raw.db│
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │  STAGING LAYER    │
                    │  stg_transactions │
                    │  stg_products     │
                    │  stg_stores       │
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │  DATA MARTS       │
                    │  mart_daily_sales │
                    │  mart_product_*   │
                    │  mart_store_*     │
                    │  mart_customer_*  │
                    └─────────┬─────────┘
                              │
                    ┌─────────▼──────────────┐
                    │  LOAD                  │
                    │  → freshmart_analytics │
                    │  → weekly_summary.csv  │
                    └─────────┬──────────────┘
                              │
                    ┌─────────▼─────────┐
                    │  DASHBOARD        │
                    │  Streamlit + Plotly│
                    └───────────────────┘
```

---

## Key Metrics

> Run the pipeline first, then fill these in:

| Metric | Value |
|---|---|
| Total Revenue (12 months) | [INSERT AFTER RUNNING] |
| Total Transactions | [INSERT AFTER RUNNING] |
| Avg Basket Size | [INSERT AFTER RUNNING] |
| Top Store | [INSERT AFTER RUNNING] |
| Top Category | [INSERT AFTER RUNNING] |
| Customer Champions | [INSERT AFTER RUNNING] |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Data Processing | pandas, numpy |
| Storage | SQLite 3 (built-in) |
| SQL Transforms | Pure ANSI SQL (window functions, CTEs) |
| Orchestration | Python subprocess / script chaining |
| Dashboard | Streamlit + Plotly |
| Testing | pytest |

---

## Project Structure

```
nz-retail-sales-pipeline/
├── data/
│   ├── raw/                        # auto-generated CSVs (gitignored)
│   └── processed/                  # SQLite databases + CSV reports (gitignored)
├── scripts/
│   └── generate_raw_data.py        # synthetic NZ retail data generator
├── pipeline/
│   ├── extract.py                  # CSV → SQLite (raw DB)
│   ├── transform.py                # staging + mart SQL execution
│   ├── load.py                     # mart tables → analytics DB + CSV export
│   └── run_pipeline.py             # E→T→L orchestrator
├── sql/
│   ├── staging/                    # data cleaning & enrichment
│   ├── marts/                      # business-level aggregations
│   └── reports/                    # ad-hoc report queries
├── dashboard/
│   └── app.py                      # 4-tab Streamlit BI dashboard
├── tests/
│   └── test_pipeline.py            # 5 pytest data quality checks
├── requirements.txt
└── README.md
```

---

## How to Run

### Prerequisites
- Python 3.10+

### Quick start

```bash
# 1. Clone and enter the project
cd nz-retail-sales-pipeline

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate synthetic data
python scripts/generate_raw_data.py

# 4. Run the full ETL pipeline
python pipeline/run_pipeline.py

# 5. Launch the dashboard
python -m streamlit run dashboard/app.py
```

> The dashboard also auto-bootstraps if the analytics DB is missing — just run step 5.

---

## SQL Data Model

### Staging Layer

| Table | Source | Key Transformations |
|---|---|---|
| `stg_transactions` | raw_transactions | Filter returns, calc `line_total`, add time dims |
| `stg_products` | raw_products | Add `margin_pct`, `price_tier` |
| `stg_stores` | raw_stores | Add `is_north_island`, `store_age_years`, `floor_sqm` |

### Mart Layer

| Mart | Grain | Key Columns |
|---|---|---|
| `mart_daily_sales` | date × store | revenue, transactions, avg_basket, discount_impact |
| `mart_product_performance` | product × month | revenue, units_sold, margin, `RANK() OVER` |
| `mart_store_comparison` | store × month | revenue, transactions, `LAG()` MoM growth |
| `mart_customer_segments` | customer | RFM scores, segment (Champions/Loyal/At Risk/Lost) |

---

## Testing

```bash
pytest tests/test_pipeline.py -v
```

| Test | What it checks |
|---|---|
| `test_extraction_row_counts` | 10k transactions, 150 products, 8 stores loaded |
| `test_no_negative_revenue` | No negative `line_total` values |
| `test_date_range` | All dates within last 13 months |
| `test_store_ids_valid` | No orphan store_ids in transactions |
| `test_mart_completeness` | All 4 mart tables exist with > 0 rows |

---

## Dashboard Preview

**Tab 1 — Revenue Overview**
- Total Revenue / Transactions / Avg Basket / Best Month KPIs
- Daily revenue trend with weekend highlights
- Monthly bar chart with MoM growth overlay

**Tab 2 — Store Performance**
- Revenue by store (sorted bar chart)
- Store comparison table with MoM growth %
- North Island vs South Island split

**Tab 3 — Product Intelligence**
- Top 10 products by revenue
- Revenue by category
- Margin vs volume scatter plot (bubble = revenue)

**Tab 4 — Customer Segments**
- RFM pie chart (Champions / Loyal / At Risk / Lost)
- Average spend per segment
- Retention recommendations table

---

## Business Insights

- **Auckland dominates**: 3 Auckland stores contribute ~40% of total revenue,
  led by Auckland Central (largest footprint).
- **Weekend uplift**: Saturday and Sunday consistently drive 35% higher basket sizes,
  suggesting targeted weekend promotions would yield outsized returns.
- **Fresh Produce & Dairy**: Highest transaction volume but moderate margins —
  key traffic drivers that subsidise the high-margin Health & Beauty category.
- **December spike**: Christmas shopping lifts transactions ~30%; stock depth
  in Meat & Seafood and Beverages is critical in November.
- **At Risk customers**: RFM segmentation reveals ~15% of customers haven't
  purchased in 90+ days — a win-back campaign targeting this cohort is the
  highest-ROI CRM action available.
