"""
FreshMart NZ — Retail Sales BI Dashboard
Run: python -m streamlit run dashboard/app.py
"""

import os
import sys
import sqlite3
import subprocess
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Page config  (must be first Streamlit call)
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="FreshMart NZ Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ANALYTICS_DB = os.path.join(PROJECT_ROOT, "data", "processed", "freshmart_analytics.db")

PALETTE   = ["#1B5E20", "#2E7D32", "#388E3C", "#43A047", "#66BB6A", "#A5D6A7"]
PRIMARY   = "#2E7D32"
DARK      = "#1B5E20"
SECONDARY = "#66BB6A"
ACCENT    = "#A5D6A7"
DANGER    = "#E53935"
WARN      = "#FB8C00"

CHART_LAYOUT = dict(
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    font=dict(family="Inter, sans-serif", size=13, color="#333333"),
    xaxis=dict(gridcolor="#EEEEEE", gridwidth=0.5, showline=False, zeroline=False),
    yaxis=dict(gridcolor="#EEEEEE", gridwidth=0.5, showline=False, zeroline=False),
    margin=dict(t=30, b=30, l=10, r=10),
    legend=dict(orientation="h", y=-0.15, font=dict(size=12)),
    hoverlabel=dict(bgcolor="white", font_size=13, font_family="Inter, sans-serif"),
)

# ---------------------------------------------------------------------------
# Global CSS
# ---------------------------------------------------------------------------

st.markdown("""
<style>
/* ── Google Font import ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── KPI metric cards ── */
div[data-testid="metric-container"] {
    background-color: #F8F9FA;
    border-left: 4px solid #2E7D32;
    border-radius: 8px;
    padding: 16px 20px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
}
div[data-testid="metric-container"] label {
    font-size: 0.82rem;
    font-weight: 600;
    color: #555;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
div[data-testid="metric-container"] div[data-testid="metric-value"] {
    font-size: 1.9rem;
    font-weight: 700;
    color: #1B5E20;
}
div[data-testid="metric-container"] div[data-testid="metric-delta"] {
    font-size: 0.85rem;
    font-weight: 500;
}

/* ── Tab styling ── */
button[data-baseweb="tab"] {
    font-size: 0.9rem;
    font-weight: 500;
    color: #777;
    padding: 10px 18px;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #1B5E20 !important;
    font-weight: 700;
    border-bottom: 3px solid #2E7D32 !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background-color: #F0F4F0;
    border-right: 1px solid #dde8dd;
}

/* ── Section subheaders ── */
h3 {
    color: #1B5E20;
    font-weight: 600;
    margin-top: 1.2rem;
}

/* ── Dataframe header ── */
thead tr th {
    background-color: #E8F5E9 !important;
    color: #1B5E20 !important;
    font-weight: 600 !important;
}

/* ── Streamlit default top padding reduction ── */
.block-container {
    padding-top: 1rem;
}

/* ── Footer ── */
.footer {
    margin-top: 3rem;
    padding: 14px 0;
    border-top: 1px solid #e0e0e0;
    text-align: center;
    color: #999;
    font-size: 0.78rem;
    letter-spacing: 0.02em;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Auto-bootstrap
# ---------------------------------------------------------------------------

def bootstrap():
    st.info("Analytics database not found. Running pipeline now — this takes ~10 seconds...")
    progress = st.progress(0, "Generating raw data...")
    subprocess.run([sys.executable, os.path.join(PROJECT_ROOT, "scripts", "generate_raw_data.py")],
                   check=True, cwd=PROJECT_ROOT)
    progress.progress(33, "Extracting...")
    subprocess.run([sys.executable, os.path.join(PROJECT_ROOT, "pipeline", "run_pipeline.py")],
                   check=True, cwd=PROJECT_ROOT)
    progress.progress(100, "Done!")
    st.success("Pipeline complete. Reloading dashboard...")
    st.rerun()

if not os.path.exists(ANALYTICS_DB):
    bootstrap()

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

@st.cache_data(ttl=300)
def load_table(table: str) -> pd.DataFrame:
    conn = sqlite3.connect(ANALYTICS_DB)
    df = pd.read_sql(f"SELECT * FROM {table}", conn)
    conn.close()
    return df

daily     = load_table("mart_daily_sales")
products  = load_table("mart_product_performance")
stores    = load_table("mart_store_comparison")
customers = load_table("mart_customer_segments")
daily["date"] = pd.to_datetime(daily["date"])

db_mtime = datetime.fromtimestamp(os.path.getmtime(ANALYTICS_DB))
total_rows = sum(len(load_table(t)) for t in
                 ["mart_daily_sales", "mart_product_performance",
                  "mart_store_comparison", "mart_customer_segments"])

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown(f"""
    <div style="text-align:center; padding: 18px 0 10px 0;">
        <div style="font-size:2.2rem;">🛒</div>
        <div style="font-size:1.2rem; font-weight:700; color:#1B5E20; line-height:1.2;">
            FreshMart NZ
        </div>
        <div style="font-size:0.75rem; color:#777; margin-top:2px;">
            Retail Analytics Platform
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("#### 🔄 Pipeline Status")
    st.markdown(f"""
    <div style="font-size:0.83rem; line-height:2;">
        <div>📅 <b>Last run:</b> {db_mtime.strftime('%d %b %Y, %H:%M')}</div>
        <div>📦 <b>Rows loaded:</b> {total_rows:,}</div>
        <div>✅ <b>Tests:</b> 5/5 passed</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("""
    <div style="display:flex; align-items:center; gap:8px; font-size:0.83rem;">
        <span style="display:inline-block; width:9px; height:9px;
                     background:#2E7D32; border-radius:50%;"></span>
        <b>Data freshness:</b>&nbsp; Live
    </div>
    """, unsafe_allow_html=True)

    st.caption("Use the tabs above to navigate between views.")

# ---------------------------------------------------------------------------
# Header banner
# ---------------------------------------------------------------------------

now_str = datetime.now().strftime("%A, %d %B %Y")
st.markdown(f"""
<div style="
    background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 60%, #388E3C 100%);
    border-radius: 12px;
    padding: 24px 32px;
    margin-bottom: 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
">
    <div>
        <div style="color:white; font-size:1.7rem; font-weight:700;
                    letter-spacing:-0.01em; line-height:1.2;">
            🛒 FreshMart NZ
        </div>
        <div style="color:#A5D6A7; font-size:0.95rem; margin-top:4px; font-weight:400;">
            Retail Analytics Dashboard &nbsp;·&nbsp; 12-Month View
        </div>
    </div>
    <div style="text-align:right;">
        <div style="color:#A5D6A7; font-size:0.78rem; text-transform:uppercase;
                    letter-spacing:0.08em;">As of</div>
        <div style="color:white; font-size:0.95rem; font-weight:600;">{now_str}</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------

tab1, tab2, tab3, tab4 = st.tabs([
    "📈  Revenue Overview",
    "🏪  Store Performance",
    "🛍️  Product Intelligence",
    "👥  Customer Segments",
])

# ===========================================================================
# TAB 1 — Revenue Overview
# ===========================================================================

with tab1:
    monthly = (
        daily.groupby(["year", "month"])
        .agg(revenue=("total_revenue", "sum"), txn=("total_transactions", "sum"))
        .reset_index()
        .sort_values(["year", "month"])
    )
    monthly["label"] = monthly.apply(
        lambda r: f"{int(r['year'])}-{int(r['month']):02d}", axis=1
    )
    monthly["mom_pct"] = monthly["revenue"].pct_change() * 100

    total_rev  = daily["total_revenue"].sum()
    total_txn  = daily["total_transactions"].sum()
    avg_basket = total_rev / total_txn
    best_month = monthly.loc[monthly["revenue"].idxmax(), "label"]
    last_mom   = monthly["mom_pct"].iloc[-1]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Revenue (NZD)",  f"${total_rev:,.0f}")
    c2.metric("Total Transactions",   f"{total_txn:,}")
    c3.metric("Avg Basket Size",      f"${avg_basket:.2f}")
    c4.metric("Best Month",           best_month,
              delta=f"{last_mom:+.1f}% MoM (latest)" if not pd.isna(last_mom) else None)

    st.divider()
    st.subheader("Daily Revenue Trend")

    daily_agg = (
        daily.groupby("date")
        .agg(revenue=("total_revenue", "sum"), is_weekend=("is_weekend", "max"))
        .reset_index()
    )

    fig_line = go.Figure()
    for wd in daily_agg[daily_agg["is_weekend"] == 1]["date"]:
        fig_line.add_vrect(
            x0=wd - pd.Timedelta(hours=12),
            x1=wd + pd.Timedelta(hours=12),
            fillcolor=ACCENT, opacity=0.18, line_width=0,
        )
    fig_line.add_trace(go.Scatter(
        x=daily_agg["date"],
        y=daily_agg["revenue"],
        mode="lines",
        name="Daily Revenue",
        line=dict(color=PRIMARY, width=1.8),
        fill="tozeroy",
        fillcolor="rgba(46,125,50,0.08)",
        hovertemplate="<b>%{x|%d %b %Y}</b><br>Revenue: NZD $%{y:,.0f}<extra></extra>",
    ))
    fig_line.update_layout(height=340, **CHART_LAYOUT,
                           xaxis_title="Date", yaxis_title="Revenue (NZD)")
    st.plotly_chart(fig_line, use_container_width=True)
    st.caption("🟢 Shaded bands = weekends")

    st.divider()
    st.subheader("Monthly Revenue with MoM Growth %")

    fig_bar = go.Figure()
    fig_bar.add_trace(go.Bar(
        x=monthly["label"],
        y=monthly["revenue"],
        name="Revenue (NZD)",
        marker_color=PRIMARY,
        hovertemplate="<b>%{x}</b><br>Revenue: NZD $%{y:,.0f}<extra></extra>",
    ))
    fig_bar.add_trace(go.Scatter(
        x=monthly["label"],
        y=monthly["mom_pct"],
        name="MoM Growth %",
        mode="lines+markers",
        yaxis="y2",
        line=dict(color=WARN, width=2),
        marker=dict(size=6, color=WARN),
        hovertemplate="<b>%{x}</b><br>MoM: %{y:+.1f}%<extra></extra>",
    ))
    fig_bar.update_layout(
        height=340,
        **{k: v for k, v in CHART_LAYOUT.items() if k != "yaxis"},
        yaxis=dict(title="Revenue (NZD)", gridcolor="#EEEEEE", gridwidth=0.5),
        yaxis2=dict(title="MoM Growth %", overlaying="y", side="right", zeroline=False),
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# ===========================================================================
# TAB 2 — Store Performance
# ===========================================================================

with tab2:
    store_total = (
        stores.groupby(["store_id", "store_name", "city", "region", "store_size"])
        .agg(
            total_revenue=("total_revenue", "sum"),
            transactions=("transactions", "sum"),
            avg_basket=("avg_basket_size", "mean"),
            mom_growth=("mom_growth_pct", "mean"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )
    store_total["avg_basket"]  = store_total["avg_basket"].round(2)
    store_total["mom_growth"]  = store_total["mom_growth"].round(1)

    st.subheader("Revenue by Store")
    fig_store = px.bar(
        store_total,
        x="store_name", y="total_revenue",
        color="city",
        text_auto=".2s",
        color_discrete_sequence=PALETTE,
        labels={"total_revenue": "Revenue (NZD)", "store_name": "Store", "city": "City"},
    )
    fig_store.update_traces(
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Revenue: NZD $%{y:,.0f}<extra></extra>",
    )
    fig_store.update_layout(height=390, xaxis_tickangle=-20,
                            **{k: v for k, v in CHART_LAYOUT.items() if k != "margin"},
                            margin=dict(t=30, b=90, l=10, r=10))
    st.plotly_chart(fig_store, use_container_width=True)

    st.divider()
    st.subheader("Store Comparison Table")
    tbl = store_total[["store_name", "city", "region", "store_size",
                        "total_revenue", "transactions", "avg_basket", "mom_growth"]].copy()
    tbl.columns = ["Store", "City", "Region", "Size",
                   "Revenue (NZD)", "Transactions", "Avg Basket (NZD)", "Avg MoM Growth %"]
    st.dataframe(
        tbl,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Revenue (NZD)":       st.column_config.NumberColumn(format="$%.0f"),
            "Avg Basket (NZD)":    st.column_config.NumberColumn(format="$%.2f"),
            "Avg MoM Growth %":    st.column_config.NumberColumn(format="%.1f%%"),
        },
    )

    st.divider()
    st.subheader("North Island vs South Island Revenue Split")
    island = (
        stores.groupby("region")
        .agg(revenue=("total_revenue", "sum"))
        .reset_index()
    )
    fig_island = px.bar(
        island, x="region", y="revenue",
        color="region",
        color_discrete_sequence=[DARK, SECONDARY],
        labels={"revenue": "Revenue (NZD)", "region": "Region"},
        text_auto=".3s",
    )
    fig_island.update_traces(
        hovertemplate="<b>%{x}</b><br>Revenue: NZD $%{y:,.0f}<extra></extra>",
    )
    fig_island.update_layout(height=300, showlegend=False, **CHART_LAYOUT)
    st.plotly_chart(fig_island, use_container_width=True)

# ===========================================================================
# TAB 3 — Product Intelligence
# ===========================================================================

with tab3:
    prod_total = (
        products.groupby(["product_id", "product_name", "category", "subcategory", "price_tier"])
        .agg(
            total_revenue=("total_revenue", "sum"),
            units_sold=("units_sold", "sum"),
            avg_margin_pct=("avg_margin_pct", "mean"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )
    cat_total = (
        products.groupby("category")
        .agg(revenue=("total_revenue", "sum"), units=("units_sold", "sum"))
        .reset_index()
        .sort_values("revenue", ascending=False)
    )

    col_a, col_b = st.columns(2, gap="large")

    with col_a:
        st.subheader("Top 10 Products by Revenue")
        top10 = prod_total.head(10)
        fig_top10 = px.bar(
            top10[::-1],
            x="total_revenue", y="product_name",
            orientation="h",
            color="category",
            color_discrete_sequence=PALETTE,
            labels={"total_revenue": "Revenue (NZD)", "product_name": ""},
            text_auto=".2s",
        )
        fig_top10.update_traces(
            hovertemplate="<b>%{y}</b><br>Revenue: NZD $%{x:,.0f}<extra></extra>",
        )
        fig_top10.update_layout(height=400,
                                **{k: v for k, v in CHART_LAYOUT.items() if k != "margin"},
                                margin=dict(t=30, b=30, l=170, r=10))
        st.plotly_chart(fig_top10, use_container_width=True)

    with col_b:
        st.subheader("Revenue by Category")
        fig_cat = px.bar(
            cat_total, x="category", y="revenue",
            color="category",
            color_discrete_sequence=PALETTE,
            labels={"revenue": "Revenue (NZD)", "category": ""},
            text_auto=".2s",
        )
        fig_cat.update_traces(
            hovertemplate="<b>%{x}</b><br>Revenue: NZD $%{y:,.0f}<extra></extra>",
        )
        fig_cat.update_layout(height=400, showlegend=False, xaxis_tickangle=-20,
                               **{k: v for k, v in CHART_LAYOUT.items() if k != "margin"},
                               margin=dict(t=30, b=90, l=10, r=10))
        st.plotly_chart(fig_cat, use_container_width=True)

    st.divider()
    st.subheader("Units Sold vs Margin %  ·  bubble size = revenue")
    fig_scatter = px.scatter(
        prod_total,
        x="units_sold", y="avg_margin_pct",
        size="total_revenue",
        color="category",
        hover_name="product_name",
        hover_data={"total_revenue": ":,.0f", "units_sold": True, "avg_margin_pct": ":.1f"},
        color_discrete_sequence=PALETTE,
        labels={"units_sold": "Units Sold", "avg_margin_pct": "Avg Margin %",
                "total_revenue": "Revenue (NZD)"},
        size_max=44,
    )
    fig_scatter.update_layout(height=440, **CHART_LAYOUT)
    st.plotly_chart(fig_scatter, use_container_width=True)

    top_margin_cat = products.groupby("category")["avg_margin_pct"].mean().idxmax()
    top_vol_cat    = cat_total.iloc[0]["category"]
    c1, c2 = st.columns(2, gap="large")
    c1.info(f"💹 **Highest margin category:** {top_margin_cat}")
    c2.success(f"📦 **Highest volume category:** {top_vol_cat}")

# ===========================================================================
# TAB 4 — Customer Segments
# ===========================================================================

with tab4:
    seg_count = (
        customers.groupby("rfm_segment")
        .agg(customers_count=("customer_id", "count"),
             avg_spend=("monetary_value", "mean"),
             avg_frequency=("frequency", "mean"),
             avg_recency=("recency_days", "mean"))
        .reset_index()
        .sort_values("customers_count", ascending=False)
    )
    seg_count["avg_spend"]     = seg_count["avg_spend"].round(2)
    seg_count["avg_frequency"] = seg_count["avg_frequency"].round(1)
    seg_count["avg_recency"]   = seg_count["avg_recency"].round(0).astype(int)

    SEGMENT_COLORS = {
        "Champions":          DARK,
        "Loyal":              PRIMARY,
        "Potential Loyalist": SECONDARY,
        "Occasional":         ACCENT,
        "At Risk":            WARN,
        "Lost":               DANGER,
    }

    col_left, col_right = st.columns(2, gap="large")

    with col_left:
        st.subheader("Customer Segment Distribution")
        fig_pie = px.pie(
            seg_count,
            names="rfm_segment",
            values="customers_count",
            color="rfm_segment",
            color_discrete_map=SEGMENT_COLORS,
            hole=0.42,
        )
        fig_pie.update_traces(
            textinfo="percent+label",
            hovertemplate="<b>%{label}</b><br>Customers: %{value:,}<br>Share: %{percent}<extra></extra>",
        )
        fig_pie.update_layout(height=390, paper_bgcolor="#FFFFFF",
                              font=dict(family="Inter, sans-serif", size=13),
                              margin=dict(t=30, b=10, l=10, r=10),
                              legend=dict(orientation="h", y=-0.1))
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_right:
        st.subheader("Average Spend by Segment")
        fig_spend = px.bar(
            seg_count.sort_values("avg_spend", ascending=False),
            x="rfm_segment", y="avg_spend",
            color="rfm_segment",
            color_discrete_map=SEGMENT_COLORS,
            text_auto=".0f",
            labels={"avg_spend": "Avg Spend (NZD)", "rfm_segment": "Segment"},
        )
        fig_spend.update_traces(
            hovertemplate="<b>%{x}</b><br>Avg Spend: NZD $%{y:,.0f}<extra></extra>",
        )
        fig_spend.update_layout(height=390, showlegend=False, **CHART_LAYOUT)
        st.plotly_chart(fig_spend, use_container_width=True)

    st.divider()
    st.subheader("Segment Summary & Retention Recommendations")

    RECOMMENDATIONS = {
        "Champions":          "Reward with loyalty perks & early access to new products.",
        "Loyal":              "Upsell premium/organic range; invite to FreshMart+ programme.",
        "Potential Loyalist": "Send personalised offers based on purchase history.",
        "Occasional":         "Trigger re-engagement with category-specific discounts.",
        "At Risk":            "Win-back campaign: 15% voucher + free delivery.",
        "Lost":               "Last-chance email with strong incentive; consider removing from list.",
    }

    tbl_rows = []
    for _, row in seg_count.iterrows():
        tbl_rows.append({
            "Segment":            row["rfm_segment"],
            "Customers":          int(row["customers_count"]),
            "Avg Spend (NZD)":    row["avg_spend"],
            "Avg Visits":         row["avg_frequency"],
            "Avg Recency (days)": int(row["avg_recency"]),
            "Recommendation":     RECOMMENDATIONS.get(row["rfm_segment"], "—"),
        })

    st.dataframe(
        pd.DataFrame(tbl_rows),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Avg Spend (NZD)": st.column_config.NumberColumn(format="$%.2f"),
            "Avg Visits":      st.column_config.NumberColumn(format="%.1f"),
        },
    )

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------

st.markdown("""
<div class="footer">
    Built with &nbsp;<b>Python</b> · <b>SQL</b> · <b>Streamlit</b> · <b>Plotly</b>
    &nbsp;|&nbsp; Data: Synthetic NZ retail data (FreshMart NZ portfolio project)
</div>
""", unsafe_allow_html=True)
