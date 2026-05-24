"""
03_dashboard.py
Generates a complete multi-page sales analytics dashboard
saved as dashboard_sales.png and individual chart PNGs.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from matplotlib.ticker import FuncFormatter
import warnings
warnings.filterwarnings("ignore")
import os

os.makedirs("charts", exist_ok=True)

# ── Colour palette ─────────────────────────────────────────────────────────────
C1, C2, C3 = "#1F4E79", "#2E75B6", "#BDD7EE"
GREEN, RED  = "#1B5E20", "#C62828"
ACCENT      = "#F0F4F8"
PALETTE     = ["#1F4E79","#2E75B6","#4DA6FF","#7EC8E3","#C5E3F7","#BDD7EE","#90BBDA"]

def rupee(x, pos=None):
    if x >= 1e7:  return f"₹{x/1e7:.1f}Cr"
    if x >= 1e5:  return f"₹{x/1e5:.1f}L"
    return f"₹{x:,.0f}"

def thousands(x, pos=None):
    return f"{x:,.0f}"

# ── Load all CSVs ──────────────────────────────────────────────────────────────
kpis     = pd.read_csv("data/kpis.csv").iloc[0]
monthly  = pd.read_csv("data/monthly_sales.csv")
cat_perf = pd.read_csv("data/category_performance.csv")
top_prod = pd.read_csv("data/top_products.csv")
region   = pd.read_csv("data/regional_performance.csv")
seg_perf = pd.read_csv("data/segment_performance.csv")
rfm_seg  = pd.read_csv("data/rfm_segments.csv")
disc     = pd.read_csv("data/discount_impact.csv")
quarterly= pd.read_csv("data/quarterly_sales.csv")

monthly["Month Year"] = pd.to_datetime(monthly["Month Year"])
monthly = monthly.sort_values("Month Year")

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE 1 — KPI Dashboard
# ══════════════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(22, 26), facecolor="#F5F7FA")
fig.suptitle("Sales Analytics Dashboard", fontsize=26, fontweight="bold",
             color=C1, y=0.99, fontfamily="DejaVu Sans")
fig.text(0.5, 0.975, "Interactive KPI Report | 2021–2023", ha="center",
         fontsize=13, color="#666666")

gs = gridspec.GridSpec(5, 4, figure=fig, hspace=0.55, wspace=0.4,
                       top=0.96, bottom=0.02, left=0.05, right=0.97)

# ── Row 0: KPI Cards ──────────────────────────────────────────────────────────
kpi_items = [
    ("Total Revenue",    f"₹{kpis['Total Revenue']/1e7:.2f} Cr",  C1),
    ("Total Profit",     f"₹{kpis['Total Profit']/1e5:.1f} L",    GREEN),
    ("Avg Order Value",  f"₹{kpis['Avg Order Value']:,.0f}",       C2),
    ("Overall Margin",   f"{kpis['Overall Margin %']:.1f}%",       "#6A0DAD"),
    ("Total Orders",     f"{kpis['Total Orders']:,}",              "#B8500A"),
    ("Unique Customers", f"{kpis['Unique Customers']:,}",          "#00695C"),
]
for col, (label, val, color) in enumerate(kpi_items[:4]):
    ax = fig.add_subplot(gs[0, col])
    ax.set_facecolor(color)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.set_xticks([]); ax.set_yticks([])
    for spine in ax.spines.values(): spine.set_visible(False)
    ax.text(0.5, 0.60, val,  ha="center", va="center", fontsize=22,
            fontweight="bold", color="white", transform=ax.transAxes)
    ax.text(0.5, 0.20, label, ha="center", va="center", fontsize=11,
            color="white", alpha=0.85, transform=ax.transAxes)

ax5 = fig.add_subplot(gs[0, :2])   # reuse gs for last 2 KPIs as mini-text  -- actually keep 4
# add last 2 KPIs as mini colored boxes below header row via annotation
fig.text(0.38, 0.945, f"Total Orders: {kpis['Total Orders']:,}",
         fontsize=12, color=C1, fontweight="bold",
         bbox=dict(boxstyle="round,pad=0.3", facecolor=C3, edgecolor=C2))
fig.text(0.62, 0.945, f"Unique Customers: {kpis['Unique Customers']:,}",
         fontsize=12, color=C1, fontweight="bold",
         bbox=dict(boxstyle="round,pad=0.3", facecolor=C3, edgecolor=C2))

# ── Row 1: Monthly Sales Trend ─────────────────────────────────────────────────
ax1 = fig.add_subplot(gs[1, :])
ax1.set_facecolor(ACCENT)
ax1.plot(monthly["Month Year"], monthly["Revenue"], color=C1,
         linewidth=2.5, marker="o", markersize=4, label="Revenue")
ax1.fill_between(monthly["Month Year"], monthly["Revenue"],
                 alpha=0.15, color=C2)
ax1_twin = ax1.twinx()
ax1_twin.bar(monthly["Month Year"], monthly["Profit"],
             width=15, alpha=0.4, color=GREEN, label="Profit")
ax1.yaxis.set_major_formatter(FuncFormatter(rupee))
ax1_twin.yaxis.set_major_formatter(FuncFormatter(rupee))
ax1.set_title("Monthly Revenue & Profit Trend", fontsize=14, fontweight="bold", color=C1, pad=10)
ax1.set_xlabel("Month", fontsize=10)
ax1.set_ylabel("Revenue", fontsize=10, color=C1)
ax1_twin.set_ylabel("Profit", fontsize=10, color=GREEN)
ax1.legend(loc="upper left", fontsize=9)
ax1_twin.legend(loc="upper right", fontsize=9)
ax1.tick_params(axis="x", rotation=45, labelsize=8)
ax1.grid(axis="y", alpha=0.3, linestyle="--")

# ── Row 2: Category Sales + Top Products ──────────────────────────────────────
ax2 = fig.add_subplot(gs[2, :2])
ax2.set_facecolor(ACCENT)
bars = ax2.barh(cat_perf["Category"], cat_perf["Revenue"],
                color=PALETTE[:len(cat_perf)], edgecolor="white")
for bar, margin in zip(bars, cat_perf["Margin %"]):
    ax2.text(bar.get_width() * 1.01, bar.get_y() + bar.get_height()/2,
             f"Margin: {margin:.1f}%", va="center", fontsize=9, color="#444")
ax2.xaxis.set_major_formatter(FuncFormatter(rupee))
ax2.set_title("Revenue by Category", fontsize=13, fontweight="bold", color=C1, pad=8)
ax2.set_xlabel("Revenue")
ax2.grid(axis="x", alpha=0.3, linestyle="--")

ax3 = fig.add_subplot(gs[2, 2:])
ax3.set_facecolor(ACCENT)
colors3 = [C1 if i == 0 else C2 if i == 1 else C3 for i in range(len(top_prod))]
ax3.barh(top_prod["Product Name"][::-1], top_prod["Revenue"][::-1],
         color=colors3[::-1], edgecolor="white")
ax3.xaxis.set_major_formatter(FuncFormatter(rupee))
ax3.set_title("Top 10 Products by Revenue", fontsize=13, fontweight="bold", color=C1, pad=8)
ax3.set_xlabel("Revenue")
ax3.grid(axis="x", alpha=0.3, linestyle="--")
ax3.tick_params(axis="y", labelsize=9)

# ── Row 3: Regional Donut + Segment Bar + RFM ─────────────────────────────────
ax4 = fig.add_subplot(gs[3, 0])
ax4.set_facecolor(ACCENT)
wedges, texts, autotexts = ax4.pie(
    region["Revenue"], labels=region["Region"],
    autopct="%1.1f%%", colors=PALETTE[:len(region)],
    wedgeprops=dict(width=0.55, edgecolor="white"),
    startangle=140, pctdistance=0.75
)
for at in autotexts: at.set_fontsize(9)
ax4.set_title("Revenue by Region", fontsize=12, fontweight="bold", color=C1, pad=8)

ax5 = fig.add_subplot(gs[3, 1])
ax5.set_facecolor(ACCENT)
ax5.bar(seg_perf["Segment"], seg_perf["Revenue"],
        color=[C1, C2, C3], edgecolor="white")
ax5.set_title("Revenue by Segment", fontsize=12, fontweight="bold", color=C1, pad=8)
ax5.yaxis.set_major_formatter(FuncFormatter(rupee))
ax5.tick_params(axis="x", labelsize=8)
ax5.grid(axis="y", alpha=0.3, linestyle="--")

ax6 = fig.add_subplot(gs[3, 2:])
ax6.set_facecolor(ACCENT)
rfm_colors = {"Champions":"#1B5E20","Loyal Customers":"#388E3C",
              "Potential Loyalists":"#2E75B6","At Risk":"#E65100","Lost / Inactive":"#C62828"}
colors_rfm = [rfm_colors.get(s, C2) for s in rfm_seg["Segment"]]
bars6 = ax6.bar(rfm_seg["Segment"], rfm_seg["Customers"], color=colors_rfm, edgecolor="white")
for bar in bars6:
    ax6.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
             f"{int(bar.get_height())}", ha="center", fontsize=9, fontweight="bold")
ax6.set_title("RFM Customer Segments", fontsize=12, fontweight="bold", color=C1, pad=8)
ax6.set_ylabel("# Customers")
ax6.tick_params(axis="x", rotation=20, labelsize=8)
ax6.grid(axis="y", alpha=0.3, linestyle="--")

# ── Row 4: Quarterly Trend + Discount Impact ───────────────────────────────────
ax7 = fig.add_subplot(gs[4, :2])
ax7.set_facecolor(ACCENT)
x = np.arange(len(quarterly))
w = 0.35
ax7.bar(x - w/2, quarterly["Revenue"], w, label="Revenue", color=C1)
ax7.bar(x + w/2, quarterly["Profit"],  w, label="Profit",  color=GREEN, alpha=0.8)
ax7.set_xticks(x)
ax7.set_xticklabels(quarterly["Period"], rotation=45, ha="right", fontsize=7)
ax7.yaxis.set_major_formatter(FuncFormatter(rupee))
ax7.set_title("Quarterly Revenue vs Profit", fontsize=12, fontweight="bold", color=C1, pad=8)
ax7.legend(fontsize=9)
ax7.grid(axis="y", alpha=0.3, linestyle="--")

ax8 = fig.add_subplot(gs[4, 2:])
ax8.set_facecolor(ACCENT)
disc_colors = [GREEN, C2, "#E65100", RED]
bars8 = ax8.bar(disc["Discount Band"], disc["Avg_Profit"],
                color=disc_colors[:len(disc)], edgecolor="white")
for bar in bars8:
    val = bar.get_height()
    color = GREEN if val >= 0 else RED
    ax8.text(bar.get_x() + bar.get_width()/2, val + (50 if val >= 0 else -200),
             f"₹{val:,.0f}", ha="center", fontsize=9, color=color, fontweight="bold")
ax8.axhline(0, color="black", linewidth=0.8, linestyle="--")
ax8.set_title("Avg Profit by Discount Band", fontsize=12, fontweight="bold", color=C1, pad=8)
ax8.set_ylabel("Avg Profit (₹)")
ax8.tick_params(axis="x", rotation=15, labelsize=9)
ax8.grid(axis="y", alpha=0.3, linestyle="--")

plt.savefig("charts/dashboard_sales.png", dpi=150, bbox_inches="tight",
            facecolor="#F5F7FA")
plt.close()
print("✅ Saved: charts/dashboard_sales.png")

# ══════════════════════════════════════════════════════════════════════════════
#  Individual Charts
# ══════════════════════════════════════════════════════════════════════════════

# Chart 1: MoM Growth
fig2, ax = plt.subplots(figsize=(14, 5), facecolor=ACCENT)
colors_mom = [GREEN if v >= 0 else RED for v in monthly["MoM Growth %"].fillna(0)]
ax.bar(monthly["Month Year"], monthly["MoM Growth %"].fillna(0), color=colors_mom, edgecolor="white")
ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
ax.set_title("Month-over-Month Revenue Growth %", fontsize=14, fontweight="bold", color=C1)
ax.set_ylabel("Growth %")
ax.tick_params(axis="x", rotation=45, labelsize=8)
ax.grid(axis="y", alpha=0.3, linestyle="--")
plt.tight_layout()
plt.savefig("charts/mom_growth.png", dpi=130, bbox_inches="tight")
plt.close()
print("✅ Saved: charts/mom_growth.png")

# Chart 2: Category Profit Margin Heatmap
fig3, ax = plt.subplots(figsize=(7, 4), facecolor=ACCENT)
ax.set_facecolor(ACCENT)
sc = ax.bar(cat_perf["Category"], cat_perf["Margin %"], color=[C1, C2, C3])
ax.set_title("Profit Margin % by Category", fontsize=13, fontweight="bold", color=C1)
ax.set_ylabel("Margin %")
for bar, val in zip(sc, cat_perf["Margin %"]):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f"{val:.1f}%", ha="center", fontsize=11, fontweight="bold", color=C1)
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("charts/category_margin.png", dpi=130, bbox_inches="tight")
plt.close()
print("✅ Saved: charts/category_margin.png")

print("\n🎉 All charts saved to charts/ folder.")
print("   Open charts/dashboard_sales.png for the full dashboard.")