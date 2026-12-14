# Sales Performance and Revenue Dashboard
### 🔗 [View Live Interactive Dashboard](https://github.io)

An end-to-end sales analytics project: data generation, exploratory analysis, a written report, and an interactive dashboard that runs in the browser with no server.

![Monthly revenue](images/01_monthly_revenue.png)
Read the full write-up in [reports/sales_report.md](reports/sales_report.md)
## What's inside

| Path | Purpose |
|---|---|
| `data/sales_data.csv` | 5,644 orders, 2023-2025, 17 columns |
| `src/generate_data.py` | Reproducible synthetic dataset (seeded) |
| `src/analysis.py` | Data-quality checks, KPIs, charts, `reports/metrics.json` |
| `src/build_dashboard_data.py` | Converts the CSV to `dashboard/data.js` |
| `dashboard/index.html` | Interactive dashboard (Chart.js) |
| `reports/sales_report.md` | Findings and recommendations |
| `images/` | Charts used in the report |

## Dashboard

Open `dashboard/index.html` in a browser. Filter by year, region, category and channel to see revenue, profit, margin, orders, average order value, a monthly trend with prior-year comparison, discount impact, and regional, rep and sub-category tables.

To host it free, enable **GitHub Pages** (Settings, Pages, deploy from `main`, folder `/`) and open `/dashboard/`. The page loads Chart.js from a CDN, so it needs an internet connection.

## Key findings

- Revenue grew 62% from 2023 to 2025 ($976k to $1.58M) while margin stayed near 20%.
- Orders discounted over 20% lost money (-5.2% margin).
- Furniture (12.5%) and Wholesale (12.5%) pull margin down; Tables earn only 7.8%.
- Q4 delivers 31% of annual revenue.

Read the full write-up in [`reports/sales_report.md`](reports/sales_report.md).

## Run it yourself

```bash
git clone <your-repo-url>
cd sales-performance-dashboard
pip install -r requirements.txt
python src/generate_data.py          # optional: regenerates the CSV
python src/analysis.py
python src/build_dashboard_data.py
```

## Using your own data

The data here is **synthetic**, modeled on the structure of popular Kaggle sales datasets (for example, Superstore-style data). To use a real Kaggle dataset:

1. Download a CSV from Kaggle and place it in `data/`.
2. Rename or map its columns to: `order_date, region, channel, customer_segment, category, sub_category, sales_rep, quantity, discount, revenue, cost, profit` (add `order_id` for `analysis.py`).
3. If your data has no `cost` column, compute it as `revenue - profit`.
4. Rerun `analysis.py` and `build_dashboard_data.py`.

Check the dataset's license on Kaggle before publishing it in your repo.

## Skills demonstrated

Python (pandas, matplotlib), data cleaning and validation, KPI design, exploratory analysis, business storytelling, JavaScript data visualization.

## License

MIT
