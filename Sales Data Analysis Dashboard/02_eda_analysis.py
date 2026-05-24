"""
02_eda_analysis.py
Exploratory Data Analysis — sales trends, product performance,
regional breakdown, customer segmentation.
"""

import pandas as pd
import numpy as np

# ── Load cleaned data ─────────────────────────────────────────────────────────
df = pd.read_csv("data/superstore_cleaned.csv", parse_dates=["Order Date", "Ship Date"])

print("=" * 60)
print("EXPLORATORY DATA ANALYSIS — SALES DASHBOARD")
print("=" * 60)

# ═════════════════════════════════════════════════════════════════════════════
# ANALYSIS 1: Overall KPIs
# ═════════════════════════════════════════════════════════════════════════════
print("\n📊 KPI SUMMARY")
print("-" * 40)
total_revenue  = df["Sales"].sum()
total_profit   = df["Profit"].sum()
total_orders   = df["Order ID"].nunique()
total_customers= df["Customer ID"].nunique()
avg_order_val  = df.groupby("Order ID")["Sales"].sum().mean()
avg_margin     = (total_profit / total_revenue) * 100

print(f"  Total Revenue     : ₹{total_revenue:>14,.2f}")
print(f"  Total Profit      : ₹{total_profit:>14,.2f}")
print(f"  Total Orders      : {total_orders:>15,}")
print(f"  Unique Customers  : {total_customers:>15,}")
print(f"  Avg Order Value   : ₹{avg_order_val:>14,.2f}")
print(f"  Overall Margin    : {avg_margin:>14.2f}%")

# Save KPIs for dashboard
kpis = pd.DataFrame([{
    "Total Revenue": round(total_revenue, 2),
    "Total Profit": round(total_profit, 2),
    "Total Orders": total_orders,
    "Unique Customers": total_customers,
    "Avg Order Value": round(avg_order_val, 2),
    "Overall Margin %": round(avg_margin, 2),
}])
kpis.to_csv("data/kpis.csv", index=False)

# ═════════════════════════════════════════════════════════════════════════════
# ANALYSIS 2: Monthly Sales Trend
# ═════════════════════════════════════════════════════════════════════════════
print("\n📈 MONTHLY SALES TREND")
print("-" * 40)
monthly = (
    df.groupby("Month Year")
      .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"))
      .reset_index()
      .sort_values("Month Year")
)
monthly["MoM Growth %"] = monthly["Revenue"].pct_change().mul(100).round(2)
print(monthly.tail(6).to_string(index=False))
monthly.to_csv("data/monthly_sales.csv", index=False)
print("  ✅ Saved: data/monthly_sales.csv")

# ═════════════════════════════════════════════════════════════════════════════
# ANALYSIS 3: Category & Sub-Category Performance
# ═════════════════════════════════════════════════════════════════════════════
print("\n🛒 SALES BY CATEGORY")
print("-" * 40)
cat_perf = (
    df.groupby("Category")
      .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"),
           Orders=("Order ID","nunique"), Units=("Quantity","sum"))
      .assign(**{"Margin %": lambda x: (x["Profit"]/x["Revenue"]*100).round(2)})
      .sort_values("Revenue", ascending=False)
      .reset_index()
)
print(cat_perf.to_string(index=False))
cat_perf.to_csv("data/category_performance.csv", index=False)

print("\n📦 TOP 10 PRODUCTS BY REVENUE")
print("-" * 40)
top_products = (
    df.groupby("Product Name")
      .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"), Units=("Quantity","sum"))
      .sort_values("Revenue", ascending=False)
      .head(10)
      .reset_index()
)
print(top_products.to_string(index=False))
top_products.to_csv("data/top_products.csv", index=False)

# ═════════════════════════════════════════════════════════════════════════════
# ANALYSIS 4: Regional Performance
# ═════════════════════════════════════════════════════════════════════════════
print("\n🗺  REGIONAL PERFORMANCE")
print("-" * 40)
region_perf = (
    df.groupby("Region")
      .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"),
           Orders=("Order ID","nunique"))
      .assign(**{"Margin %": lambda x: (x["Profit"]/x["Revenue"]*100).round(2)})
      .sort_values("Revenue", ascending=False)
      .reset_index()
)
print(region_perf.to_string(index=False))
region_perf.to_csv("data/regional_performance.csv", index=False)

print("\n🏙  TOP 10 STATES BY REVENUE")
print("-" * 40)
state_perf = (
    df.groupby("State")
      .agg(Revenue=("Sales","sum"))
      .sort_values("Revenue", ascending=False)
      .head(10)
      .reset_index()
)
print(state_perf.to_string(index=False))
state_perf.to_csv("data/state_performance.csv", index=False)

# ═════════════════════════════════════════════════════════════════════════════
# ANALYSIS 5: Customer Segment Analysis
# ═════════════════════════════════════════════════════════════════════════════
print("\n👥 CUSTOMER SEGMENT ANALYSIS")
print("-" * 40)
seg_perf = (
    df.groupby("Segment")
      .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"),
           Customers=("Customer ID","nunique"), Orders=("Order ID","nunique"))
      .assign(**{"Avg Order Value": lambda x: (x["Revenue"]/x["Orders"]).round(2),
                 "Margin %": lambda x: (x["Profit"]/x["Revenue"]*100).round(2)})
      .sort_values("Revenue", ascending=False)
      .reset_index()
)
print(seg_perf.to_string(index=False))
seg_perf.to_csv("data/segment_performance.csv", index=False)

# ═════════════════════════════════════════════════════════════════════════════
# ANALYSIS 6: RFM Customer Segmentation
# ═════════════════════════════════════════════════════════════════════════════
print("\n💎 RFM CUSTOMER SEGMENTATION")
print("-" * 40)
snapshot_date = df["Order Date"].max() + pd.Timedelta(days=1)

rfm = (
    df.groupby("Customer ID")
      .agg(
          Recency  = ("Order Date",   lambda x: (snapshot_date - x.max()).days),
          Frequency= ("Order ID",     "nunique"),
          Monetary = ("Sales",        "sum"),
      )
      .reset_index()
)

# Score each dimension (1=worst, 4=best)
rfm["R_Score"] = pd.qcut(rfm["Recency"],   q=4, labels=[4,3,2,1]).astype(int)
rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), q=4, labels=[1,2,3,4]).astype(int)
rfm["M_Score"] = pd.qcut(rfm["Monetary"],  q=4, labels=[1,2,3,4]).astype(int)
rfm["RFM_Score"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]

def rfm_segment(score):
    if score >= 10: return "Champions"
    elif score >= 8: return "Loyal Customers"
    elif score >= 6: return "Potential Loyalists"
    elif score >= 4: return "At Risk"
    else:            return "Lost / Inactive"

rfm["Segment"] = rfm["RFM_Score"].apply(rfm_segment)

seg_summary = (
    rfm.groupby("Segment")
       .agg(Customers=("Customer ID","count"),
            Avg_Monetary=("Monetary","mean"),
            Avg_Recency=("Recency","mean"))
       .round(2)
       .reset_index()
       .sort_values("Customers", ascending=False)
)
print(seg_summary.to_string(index=False))
rfm.to_csv("data/rfm_scores.csv", index=False)
seg_summary.to_csv("data/rfm_segments.csv", index=False)

# ═════════════════════════════════════════════════════════════════════════════
# ANALYSIS 7: Discount Impact on Profit
# ═════════════════════════════════════════════════════════════════════════════
print("\n💸 DISCOUNT IMPACT ANALYSIS")
print("-" * 40)
df["Discount Band"] = pd.cut(df["Discount"],
    bins=[-0.01, 0, 0.10, 0.20, 1.0],
    labels=["No Discount", "Low (1-10%)", "Medium (11-20%)", "High (>20%)"]
)
disc_impact = (
    df.groupby("Discount Band", observed=True)
      .agg(Orders=("Order ID","count"), Avg_Profit=("Profit","mean"),
           Total_Revenue=("Sales","sum"))
      .round(2)
      .reset_index()
)
print(disc_impact.to_string(index=False))
disc_impact.to_csv("data/discount_impact.csv", index=False)

# ═════════════════════════════════════════════════════════════════════════════
# ANALYSIS 8: Quarterly Trend
# ═════════════════════════════════════════════════════════════════════════════
quarterly = (
    df.groupby(["Year","Quarter"])
      .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"))
      .round(2).reset_index()
)
quarterly["Period"] = quarterly["Year"].astype(str) + " Q" + quarterly["Quarter"].astype(str)
quarterly.to_csv("data/quarterly_sales.csv", index=False)

print("\n✅ All analysis CSVs saved to data/")
print("   Run 03_dashboard.py to generate charts.")