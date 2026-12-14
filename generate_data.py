"""Generate a synthetic sales dataset that mirrors the structure of popular
Kaggle sales datasets (Superstore-style). Re-running with the same seed
reproduces data/sales_data.csv exactly.

To use a real Kaggle dataset instead, see the README ("Using your own data").
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 6000

catalog = {
    "Technology": {"Laptops": (900, 0.30), "Phones": (600, 0.32), "Accessories": (45, 0.45)},
    "Furniture": {"Chairs": (220, 0.28), "Tables": (480, 0.18), "Storage": (130, 0.30)},
    "Office Supplies": {"Paper": (18, 0.48), "Binders": (12, 0.42), "Art": (9, 0.40)},
}
products = []
for cat, subs in catalog.items():
    for sub, (price, margin) in subs.items():
        for i in range(1, 4):
            products.append((cat, sub, f"{sub} {chr(64+i)}",
                             round(price * rng.uniform(0.8, 1.3), 2), margin))
prod = pd.DataFrame(products, columns=["category", "sub_category", "product", "unit_price", "base_margin"])

regions = {"North": 0.22, "South": 0.27, "East": 0.28, "West": 0.23}
region_growth = {"North": 0.08, "South": 0.14, "East": 0.05, "West": 0.10}
channels = {"Online": 0.5, "Retail Store": 0.32, "Wholesale": 0.18}
segments = {"Consumer": 0.52, "Corporate": 0.30, "Small Business": 0.18}
reps = {"North": ["Aiko Tan", "Ben Ortiz"], "South": ["Carla Reyes", "Dev Patel"],
        "East": ["Elena Rossi", "Femi Adeyemi"], "West": ["Grace Kim", "Hugo Martin"]}

# Order dates 2023-2025 with seasonality + growth
days = pd.date_range("2023-01-01", "2025-12-31")
season = np.array([0.85, 0.80, 0.90, 0.95, 1.0, 0.98, 0.95, 1.0, 1.05, 1.10, 1.30, 1.45])
w = np.array([season[d.month - 1] * (1 + 0.28 * (d.year - 2023)) for d in days])
dates = rng.choice(days, size=N, p=w / w.sum())

df = pd.DataFrame({"order_date": pd.to_datetime(dates)})
df["order_id"] = [f"ORD-{100000 + i}" for i in range(N)]
df["region"] = rng.choice(list(regions), N, p=list(regions.values()))
# South grows faster: thin out early-year South orders
keep = np.array([rng.random() < (1 / (1 + region_growth[r] * (2025 - d.year) * 3))
                 if r == "South" else True for r, d in zip(df.region, df.order_date)])
df = df[keep].reset_index(drop=True)
n = len(df)
df["channel"] = rng.choice(list(channels), n, p=list(channels.values()))
df["customer_segment"] = rng.choice(list(segments), n, p=list(segments.values()))
df["sales_rep"] = [rng.choice(reps[r]) for r in df.region]
p = prod.sample(n, replace=True, random_state=1).reset_index(drop=True)
df = pd.concat([df, p], axis=1)
df["quantity"] = np.where(df.category == "Office Supplies", rng.integers(2, 15, n), rng.integers(1, 5, n))
disc_opts = [0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40]
disc_p = [0.40, 0.15, 0.15, 0.10, 0.10, 0.07, 0.03]
df["discount"] = rng.choice(disc_opts, n, p=disc_p)
df.loc[df.channel == "Wholesale", "discount"] = np.clip(df.discount + 0.10, 0, 0.40)
df["unit_price"] = (df.unit_price * rng.normal(1.0, 0.04, n)).round(2)
df["revenue"] = (df.unit_price * df.quantity * (1 - df.discount)).round(2)
list_total = df.unit_price * df.quantity
cost_ratio = 1 - df.base_margin * rng.normal(1, 0.05, n)
df["cost"] = (list_total * cost_ratio).round(2)
df["profit"] = (df.revenue - df.cost).round(2)
df["ship_date"] = df.order_date + pd.to_timedelta(rng.integers(1, 8, n), unit="D")
df["customer_id"] = [f"CUST-{x}" for x in rng.integers(1000, 2200, n)]

cols = ["order_id", "order_date", "ship_date", "customer_id", "customer_segment", "region", "channel",
        "sales_rep", "category", "sub_category", "product", "quantity", "unit_price", "discount",
        "revenue", "cost", "profit"]
df = df.sort_values("order_date")[cols]
df.to_csv("data/sales_data.csv", index=False, date_format="%Y-%m-%d")
print(df.shape, df.revenue.sum().round(0), df.profit.sum().round(0))
