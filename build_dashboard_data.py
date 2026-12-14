"""Compile data/sales_data.csv into dashboard/data.js (compact arrays) so the
dashboard works offline and on GitHub Pages without a server."""
import json
import pandas as pd

df = pd.read_csv("data/sales_data.csv", parse_dates=["order_date"])
cols = ["order_date", "region", "channel", "customer_segment", "category", "sub_category",
        "sales_rep", "quantity", "discount", "revenue", "cost", "profit"]
out = df[cols].copy()
out["order_date"] = out.order_date.dt.strftime("%Y-%m-%d")
payload = {"cols": cols, "rows": out.values.tolist()}
with open("dashboard/data.js", "w") as f:
    f.write("window.SALES_DATA = " + json.dumps(payload, separators=(",", ":")) + ";")
print(len(out), "rows written")
