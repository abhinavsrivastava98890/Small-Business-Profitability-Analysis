"""
Small Business Profitability Analysis - Interactive Analytics Dashboard
Built with Streamlit and Matplotlib.
Project ID: DA-019
"""

import sys
import os
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Ensure src module is discoverable
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))
from clean_data import validate_and_clean_data
from metrics import enrich_sales_dataframe

# ---------------------------------------------------------
# Page Configuration & Styling
# ---------------------------------------------------------
st.set_page_config(
    page_title="Small Business Profitability Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for polished card UI
st.markdown("""
<style>
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 16px 20px;
        border-left: 5px solid #2b5c8f;
        box-shadow: 0 2px 4px rgba(0,0,0,0.04);
        margin-bottom: 12px;
    }
    .metric-title {
        font-size: 0.85rem;
        color: #6c757d;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .metric-value {
        font-size: 1.85rem;
        font-weight: 700;
        color: #1a252f;
        margin-top: 4px;
    }
    .metric-sub {
        font-size: 0.8rem;
        color: #28a745;
        font-weight: 500;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 18px;
        border-radius: 6px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Data Loading & Caching
# ---------------------------------------------------------
@st.cache_data
def load_and_process_data():
    csv_path = os.path.join(os.path.dirname(__file__), "data", "small_business_sales.csv")
    raw_df = pd.read_csv(csv_path)
    cleaned = validate_and_clean_data(raw_df)
    enriched = enrich_sales_dataframe(cleaned)
    return enriched

df = load_and_process_data()

# ---------------------------------------------------------
# Sidebar Controls & Interactive Filters
# ---------------------------------------------------------
st.sidebar.image("https://cdn-icons-png.flxml.com/512/3135/3135715.png", width=55) if False else None
st.sidebar.title("🎛️ Business Filters")
st.sidebar.caption("Filter transactions in real-time")

# Category filter
all_categories = sorted(df["Category"].unique().tolist())
selected_categories = st.sidebar.multiselect(
    "Product Categories",
    options=all_categories,
    default=all_categories
)

# Month filter
month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
available_months = [m for m in month_order if m in df["Month_Name"].unique()]
selected_months = st.sidebar.multiselect(
    "Months",
    options=available_months,
    default=available_months
)

# Customer Segment
all_segments = sorted(df["Customer_Segment"].dropna().unique().tolist())
selected_segments = st.sidebar.multiselect(
    "Customer Segments",
    options=all_segments,
    default=all_segments
)

# Payment Method
all_payments = sorted(df["Payment_Method"].dropna().unique().tolist())
selected_payments = st.sidebar.multiselect(
    "Payment Methods",
    options=all_payments,
    default=all_payments
)

# Return status filter
return_option = st.sidebar.radio(
    "Order Return Filter",
    options=["All Orders", "Delivered Only (No Returns)", "Returned Orders Only"],
    index=0
)

# Discount Slider
discount_range = st.sidebar.slider(
    "Discount Range (%)",
    min_value=0,
    max_value=int(df["Discount_Percent"].max()),
    value=(0, int(df["Discount_Percent"].max()))
)

# Apply Filters
filtered_df = df.copy()

if selected_categories:
    filtered_df = filtered_df[filtered_df["Category"].isin(selected_categories)]
if selected_months:
    filtered_df = filtered_df[filtered_df["Month_Name"].isin(selected_months)]
if selected_segments:
    filtered_df = filtered_df[filtered_df["Customer_Segment"].isin(selected_segments)]
if selected_payments:
    filtered_df = filtered_df[filtered_df["Payment_Method"].isin(selected_payments)]

filtered_df = filtered_df[
    (filtered_df["Discount_Percent"] >= discount_range[0]) & 
    (filtered_df["Discount_Percent"] <= discount_range[1])
]

if return_option == "Delivered Only (No Returns)":
    filtered_df = filtered_df[filtered_df["Return_Status"] == "No"]
elif return_option == "Returned Orders Only":
    filtered_df = filtered_df[filtered_df["Return_Status"] == "Yes"]

# ---------------------------------------------------------
# Header & Executive Summary
# ---------------------------------------------------------
st.title("📈 Small Business Profitability & Sales Intelligence")
st.markdown("**Project ID:** DA-019 &nbsp;|&nbsp; **Domain:** Retail & Business Analytics")
st.markdown("---")

# Calculate High-level KPIs
total_txns = len(filtered_df)
net_revenue = filtered_df["Net_Revenue"].sum()
total_cogs = filtered_df["Total_COGS"].sum()
net_profit = filtered_df["Net_Profit"].sum()
realized_margin = (net_profit / net_revenue * 100) if net_revenue > 0 else 0.0
total_units = filtered_df["Units_Sold"].sum()
return_count = (filtered_df["Return_Status"] == "Yes").sum()
return_rate = (return_count / total_txns * 100) if total_txns > 0 else 0.0

# ---------------------------------------------------------
# KPI Metric Scorecards (Row 1)
# ---------------------------------------------------------
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.markdown(f"""
    <div class="metric-card" style="border-left-color: #1f77b4;">
        <div class="metric-title">Net Revenue</div>
        <div class="metric-value">₹{net_revenue/1000:,.1f}k</div>
        <div class="metric-sub">Across {total_txns:,} orders</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    profit_color = "#28a745" if net_profit >= 0 else "#dc3545"
    st.markdown(f"""
    <div class="metric-card" style="border-left-color: {profit_color};">
        <div class="metric-title">Net Profit</div>
        <div class="metric-value" style="color: {profit_color};">₹{net_profit/1000:,.1f}k</div>
        <div class="metric-sub">After COGS & Discounts</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card" style="border-left-color: #ff7f0e;">
        <div class="metric-title">Realized Margin</div>
        <div class="metric-value">{realized_margin:.1f}%</div>
        <div class="metric-sub">Net Profit / Net Revenue</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card" style="border-left-color: #6f42c1;">
        <div class="metric-title">Units Sold</div>
        <div class="metric-value">{total_units:,}</div>
        <div class="metric-sub">Physical goods moved</div>
    </div>
    """, unsafe_allow_html=True)

with col5:
    st.markdown(f"""
    <div class="metric-card" style="border-left-color: #d62728;">
        <div class="metric-title">Return Rate</div>
        <div class="metric-value">{return_rate:.1f}%</div>
        <div class="metric-sub">{return_count} returned items</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# ---------------------------------------------------------
# Main Tabs Navigation
# ---------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Category & Seasonal Trends",
    "🏷️ Discount Impact & Margin Erosion",
    "🏆 Product Portfolio Rankings",
    "🔍 Data Explorer & Raw Records"
])

# ---------------------------------------------------------
# TAB 1: Category & Seasonal Trends
# ---------------------------------------------------------
with tab1:
    st.subheader("Category Breakdown & Monthly Dynamics")
    
    col_left, col_right = st.columns(2)
    
    with col_left:
        # Category summary
        cat_df = filtered_df[filtered_df["Return_Status"] == "No"].groupby("Category").agg({
            "Net_Revenue": "sum",
            "Net_Profit": "sum"
        }).sort_values(by="Net_Profit", ascending=False)
        
        cat_df["Margin_Pct"] = (cat_df["Net_Profit"] / cat_df["Net_Revenue"] * 100).fillna(0)
        
        fig_cat, ax_cat = plt.subplots(figsize=(6.5, 4.2), dpi=200)
        x = np.arange(len(cat_df))
        width = 0.36
        
        ax_cat.bar(x - width/2, cat_df["Net_Revenue"]/1000, width, label="Net Revenue (₹'000)", color="#2b5c8f")
        rects = ax_cat.bar(x + width/2, cat_df["Net_Profit"]/1000, width, label="Net Profit (₹'000)", color="#2ca02c")
        
        ax_cat.set_xticks(x)
        ax_cat.set_xticklabels(cat_df.index, rotation=15, ha="right", fontsize=8.5)
        ax_cat.set_ylabel("₹ in Thousands", fontsize=9)
        ax_cat.set_title("Category: Revenue vs Net Profit", fontsize=11, fontweight="bold")
        ax_cat.legend(fontsize=8)
        ax_cat.grid(axis="y", linestyle="--", alpha=0.3)
        
        for i, r in enumerate(rects):
            h = r.get_height()
            m = cat_df["Margin_Pct"].iloc[i]
            ax_cat.annotate(f"{m:.0f}%", xy=(r.get_x() + r.get_width()/2, h),
                            xytext=(0, 2), textcoords="offset points", ha="center", fontsize=7.5, color="#1e6b1e")
        
        plt.tight_layout()
        st.pyplot(fig_cat)
        
    with col_right:
        # Monthly trend
        valid_df = filtered_df[filtered_df["Return_Status"] == "No"].copy()
        monthly_df = valid_df.groupby("Month").agg({
            "Net_Revenue": "sum",
            "Net_Profit": "sum",
            "Month_Name": "first"
        }).reset_index().sort_values("Month")
        monthly_df["Margin_Pct"] = (monthly_df["Net_Profit"] / monthly_df["Net_Revenue"] * 100).fillna(0)
        
        fig_mon, ax_mon1 = plt.subplots(figsize=(6.5, 4.2), dpi=200)
        ax_mon2 = ax_mon1.twinx()
        
        months = monthly_df["Month_Name"]
        ax_mon1.plot(months, monthly_df["Net_Revenue"]/1000, color="#1f77b4", marker="o", lw=1.8, label="Revenue (₹'000)")
        ax_mon1.plot(months, monthly_df["Net_Profit"]/1000, color="#2ca02c", marker="s", lw=1.8, label="Profit (₹'000)")
        ax_mon1.fill_between(months, monthly_df["Net_Profit"]/1000, color="#2ca02c", alpha=0.1)
        
        ax_mon2.plot(months, monthly_df["Margin_Pct"], color="#d62728", linestyle="--", marker="^", lw=1.5, label="Margin %")
        
        ax_mon1.set_title("12-Month Profitability & Seasonality", fontsize=11, fontweight="bold")
        ax_mon1.set_ylabel("Revenue & Profit (₹'000)", fontsize=8.5, color="#1f77b4")
        ax_mon2.set_ylabel("Margin %", fontsize=8.5, color="#d62728")
        ax_mon1.grid(True, linestyle=":", alpha=0.4)
        
        lines1, labels1 = ax_mon1.get_legend_handles_labels()
        lines2, labels2 = ax_mon2.get_legend_handles_labels()
        ax_mon1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=7.5)
        
        plt.tight_layout()
        st.pyplot(fig_mon)

    st.info("💡 **Key Finding:** *Electronics* generates high top-line gross revenue, but *Stationery* and *Personal Care* yield significantly higher profit margins (>50%). Notice sales surge in Q4 (Oct-Dec) driven by festive demand.")

# ---------------------------------------------------------
# TAB 2: Discount & Margin Erosion
# ---------------------------------------------------------
with tab2:
    st.subheader("Discount Bracket Analysis & Margin Erosion")
    
    col_disc1, col_disc2 = st.columns([1.2, 1])
    
    with col_disc1:
        disc_summary = filtered_df[filtered_df["Return_Status"] == "No"].groupby("Discount_Bracket", observed=False).agg({
            "Net_Revenue": "sum",
            "Net_Profit": "sum",
            "Transaction_ID": "count"
        }).reset_index()
        disc_summary["Realized_Margin"] = (disc_summary["Net_Profit"] / disc_summary["Net_Revenue"] * 100).fillna(0)
        
        fig_disc, ax_disc = plt.subplots(figsize=(6.5, 4.0), dpi=200)
        colors = ["#2ca02c", "#70b028", "#d4ac0d", "#e67e22", "#d9534f"]
        bars = ax_disc.bar(disc_summary["Discount_Bracket"].astype(str), disc_summary["Realized_Margin"], color=colors, width=0.55)
        
        ax_disc.set_title("Realized Margin (%) by Discount Tier", fontsize=11, fontweight="bold")
        ax_disc.set_ylabel("Profit Margin (%)", fontsize=9)
        ax_disc.grid(axis="y", linestyle="--", alpha=0.3)
        plt.xticks(rotation=20, ha="right", fontsize=8)
        
        for b in bars:
            h = b.get_height()
            ax_disc.annotate(f"{h:.1f}%", xy=(b.get_x() + b.get_width()/2, h),
                             xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8, fontweight="bold")
                             
        plt.tight_layout()
        st.pyplot(fig_disc)
        
    with col_disc2:
        st.markdown("#### 🎯 Business Takeaway on Discounts")
        st.markdown("""
        * **0% Discount Orders:** Deliver peak profitability of **~55% margin**.
        * **1% - 10% Low Discount:** Retains healthy **~45% margin** while driving customer conversion.
        * **>20% Deep Discount:** Profit margin experiences steep erosion down to **under 25%**.
        """)
        
        st.warning("⚠️ **Threshold Alert:** Excessive discounts (>25%) cut profits faster than volume gains can compensate. Cap promotional discount campaigns at 15-20%.")

# ---------------------------------------------------------
# TAB 3: Product Portfolio Rankings
# ---------------------------------------------------------
with tab3:
    st.subheader("Product Performance: Top 5 vs Bottom 5 by Margin")
    
    prod_summary = filtered_df[filtered_df["Return_Status"] == "No"].groupby(["Product_Name", "Category"]).agg({
        "Net_Revenue": "sum",
        "Net_Profit": "sum",
        "Units_Sold": "sum"
    }).reset_index()
    prod_summary["Margin_Pct"] = (prod_summary["Net_Profit"] / prod_summary["Net_Revenue"] * 100).fillna(0)
    prod_summary = prod_summary.sort_values("Margin_Pct", ascending=False)
    
    top5 = prod_summary.head(5).copy()
    bot5 = prod_summary.tail(5).copy()
    comb = pd.concat([bot5, top5]).reset_index(drop=True)
    
    fig_prod, ax_prod = plt.subplots(figsize=(8.5, 4.5), dpi=200)
    y_pos = np.arange(len(comb))
    colors = ["#e74c3c" if m < 35 else "#27ae60" for m in comb["Margin_Pct"]]
    bars_p = ax_prod.barh(y_pos, comb["Margin_Pct"], color=colors, height=0.55)
    
    ax_prod.set_yticks(y_pos)
    ax_prod.set_yticklabels(comb["Product_Name"], fontsize=8.5)
    ax_prod.set_xlabel("Profit Margin (%)", fontsize=9)
    ax_prod.set_title("Margin Ranking: Top 5 (High Margin) vs Bottom 5 (Compressed Margin)", fontsize=11, fontweight="bold")
    ax_prod.grid(axis="x", linestyle="--", alpha=0.3)
    
    for b, m in zip(bars_p, comb["Margin_Pct"]):
        ax_prod.annotate(f"{m:.1f}%", xy=(b.get_width(), b.get_y() + b.get_height()/2),
                         xytext=(4, 0), textcoords="offset points", ha="left", va="center", fontsize=8)
                         
    plt.tight_layout()
    st.pyplot(fig_prod)
    
    col_t, col_b = st.columns(2)
    with col_t:
        st.markdown("**⭐ Top 5 Margin Drivers (Focus on Volume):**")
        st.dataframe(top5[["Product_Name", "Category", "Margin_Pct", "Net_Profit"]].style.format({
            "Margin_Pct": "{:.1f}%", "Net_Profit": "₹{:,.0f}"
        }), hide_index=True)
    with col_b:
        st.markdown("**⚠️ Bottom 5 Margin Products (Cost Renegotiation Needed):**")
        st.dataframe(bot5[["Product_Name", "Category", "Margin_Pct", "Net_Profit"]].style.format({
            "Margin_Pct": "{:.1f}%", "Net_Profit": "₹{:,.0f}"
        }), hide_index=True)

# ---------------------------------------------------------
# TAB 4: Data Explorer & Raw Records
# ---------------------------------------------------------
with tab4:
    st.subheader("Filtered Transactions Data Explorer")
    
    search_query = st.text_input("🔍 Search by Product Name or Transaction ID", "")
    display_df = filtered_df.copy()
    if search_query:
        display_df = display_df[
            display_df["Product_Name"].str.contains(search_query, case=False, na=False) |
            display_df["Transaction_ID"].str.contains(search_query, case=False, na=False)
        ]
        
    display_cols = [
        "Transaction_ID", "Date", "Product_Name", "Category",
        "Unit_Price", "Units_Sold", "Discount_Percent", "Net_Revenue",
        "Total_COGS", "Net_Profit", "Profit_Margin_Pct", "Return_Status"
    ]
    
    st.dataframe(
        display_df[display_cols].style.format({
            "Unit_Price": "₹{:,.2f}",
            "Net_Revenue": "₹{:,.2f}",
            "Total_COGS": "₹{:,.2f}",
            "Net_Profit": "₹{:,.2f}",
            "Profit_Margin_Pct": "{:.1f}%",
            "Discount_Percent": "{:.0f}%"
        }),
        height=380,
        width="stretch"
    )
    
    csv_data = display_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Dataset as CSV",
        data=csv_data,
        file_name="filtered_small_business_sales.csv",
        mime="text/csv"
    )

st.markdown("---")
st.caption("Developed by Data Analytics Project Team (DA-019) • Built with Streamlit, Python & Pandas")
