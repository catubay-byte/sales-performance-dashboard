"""Exploratory analysis: data-quality checks, KPIs, charts (images/) and a
metrics.json that feeds the written report."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": .25, "font.size": 10})
TEAL, AMBER, CORAL, INK = "#0F766E", "#D99A00", "#C2410C", "#14232B"

df = pd.read_csv("data/sales_data.csv", parse_dates=["order_date", "ship_date"])
df["year"] = df.order_date.dt.year
df["month"] = df.order_date.dt.to_period("M").dt.to_timestamp()
df["margin"] = df.profit / df.revenue

# ---- data quality
dq = {"rows": len(df), "duplicates": int(df.order_id.duplicated().sum()),
      "missing_cells": int(df.isna().sum().sum()),
      "negative_profit_rows": int((df.profit < 0).sum())}

# ---- KPIs
m = {"data_quality": dq}
yr = df.groupby("year").agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "nunique"))
yr["margin"] = yr.profit / yr.revenue
yr["rev_growth"] = yr.revenue.pct_change().astype(object).where(yr.revenue.pct_change().notna(), None)
m["yearly"] = yr.round(4).reset_index().to_dict("records")
m["total"] = {"revenue": df.revenue.sum(), "profit": df.profit.sum(), "margin": df.profit.sum() / df.revenue.sum(),
              "aov": df.revenue.mean()}

def seg(col):
    g = df.groupby(col).agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "count"))
    g["margin"] = g.profit / g.revenue
    return g.sort_values("revenue", ascending=False)

for c in ["region", "category", "channel", "customer_segment", "sales_rep", "sub_category"]:
    m[c] = seg(c).round(4).reset_index().to_dict("records")

df["disc_band"] = pd.cut(df.discount, [-.01, 0, .1, .2, .4], labels=["0%", "1-10%", "11-20%", "21-40%"])
db = df.groupby("disc_band", observed=True).agg(revenue=("revenue", "sum"), profit=("profit", "sum"))
db["margin"] = db.profit / db.revenue
m["discount_bands"] = db.round(4).reset_index().astype({"disc_band": str}).to_dict("records")
m["seasonality"] = (df.groupby(df.order_date.dt.month).revenue.sum() / df.revenue.sum()).round(4).to_dict()
json.dump(m, open("reports/metrics.json", "w"), indent=2, default=float)

# ---- charts
mon = df.groupby("month").revenue.sum()
fig, ax = plt.subplots(figsize=(9, 3.8))
ax.plot(mon.index, mon.values, color=TEAL, lw=2)
ax.fill_between(mon.index, mon.values, color=TEAL, alpha=.1)
ax.set_title("Monthly revenue, 2023-2025", loc="left", weight="bold")
ax.yaxis.set_major_formatter(lambda v, _: f"${v/1000:.0f}k")
fig.tight_layout(); fig.savefig("images/01_monthly_revenue.png"); plt.close()

fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
c = seg("category"); r = seg("region")
axes[0].barh(c.index[::-1], c.revenue[::-1], color=TEAL)
axes[0].set_title("Revenue by category", loc="left", weight="bold")
axes[1].bar(r.index, r.margin * 100, color=[CORAL if v < r.margin.mean() else TEAL for v in r.margin])
axes[1].set_title("Profit margin by region (%)", loc="left", weight="bold")
for a in axes: a.grid(axis="y" if a is axes[1] else "x", alpha=.25); a.grid(axis="x" if a is axes[1] else "y", alpha=0)
axes[0].xaxis.set_major_formatter(lambda v, _: f"${v/1e6:.1f}M")
fig.tight_layout(); fig.savefig("images/02_category_region.png"); plt.close()

fig, ax = plt.subplots(figsize=(6.5, 3.8))
ax.bar(db.index.astype(str), db.margin * 100, color=[TEAL, TEAL, AMBER, CORAL])
ax.set_title("Deeper discounts erode margin", loc="left", weight="bold")
ax.set_ylabel("Profit margin (%)"); ax.set_xlabel("Discount band")
fig.tight_layout(); fig.savefig("images/03_discount_margin.png"); plt.close()

fig, ax = plt.subplots(figsize=(7, 3.8))
s = seg("sales_rep").sort_values("revenue")
ax.barh(s.index, s.revenue, color=AMBER)
ax.set_title("Revenue by sales rep", loc="left", weight="bold")
ax.xaxis.set_major_formatter(lambda v, _: f"${v/1e3:.0f}k")
fig.tight_layout(); fig.savefig("images/04_sales_reps.png"); plt.close()
print(json.dumps({k: m[k] for k in ["data_quality", "yearly", "total", "discount_bands"]}, indent=1, default=float))
print(seg("region")); print(seg("category")); print(seg("channel")); print(seg("sub_category"))
