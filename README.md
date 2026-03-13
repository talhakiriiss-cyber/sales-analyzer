# 📊 Business Sales Analyzer

A Python-powered sales analysis tool that transforms raw business data into actionable insights, forecasts, and visual reports.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Pandas](https://img.shields.io/badge/Pandas-2.0+-green.svg)

## Features

- **Monthly Trend Analysis** — Track revenue growth over time
- **Product Performance Ranking** — Identify top sellers and underperformers
- **Category Breakdown** — Compare performance across product categories
- **Revenue Forecasting** — Predict next 3 months using weighted moving average
- **Inventory Optimization** — Get restock/discount recommendations
- **Discount Impact Analysis** — Measure how discounts affect sales
- **Auto-Generated Charts** — Professional visualizations ready for presentations
- **Actionable Recommendations** — Data-driven business advice

## Quick Start

```bash
git clone https://github.com/yourusername/sales-analyzer.git
cd sales-analyzer
pip install -r requirements.txt
python analyzer.py
```

## Use with Your Own Data

```python
from analyzer import SalesAnalyzer
import pandas as pd

# Load your data
data = pd.read_csv('your_sales_data.csv')

# Run analysis
analyzer = SalesAnalyzer(data)
analyzer.generate_report()
```

Your CSV should have these columns: `date`, `product`, `category`, `quantity`, `price`, `cost`

## Sample Output

### Revenue Chart
![Monthly Revenue](output/monthly_revenue.png)

### Category Breakdown
![Categories](output/category_breakdown.png)

### Product Ranking
![Products](output/product_ranking.png)

### Console Report
```
OVERVIEW
   Total Revenue:     $285,432.50
   Total Profit:      $142,890.25
   Overall Margin:    50.1%
   
TOP SELLERS
   1. USB-C Hub 7-in-1 — $52,340 revenue, 64% margin
   2. Smart Watch X200 — $48,120 revenue, 50% margin
   
RECOMMENDATIONS
   1. Revenue growing at 3.2% monthly. Consider expanding inventory.
   2. 'Accessories' leads in revenue. Focus marketing here.
```

## Technologies

- **Pandas** — Data manipulation
- **Matplotlib** — Chart generation
- **NumPy** — Statistical calculations

## Author

**Talha Kiris** — Python Developer | Automation & Web Scraping

- GitHub: [@talha_kiris](https://github.com/talha_kiris)
- Fiverr: [talha_kiris](https://fiverr.com/talha_kiris)
