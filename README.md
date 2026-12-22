# Food Delivery Data Analysis (SQL • Python • Power BI)

End-to-end operational analytics project examining **14,957 food delivery orders** across 5 metropolitan cities to uncover peak ordering hours, diagnose root causes of delayed deliveries, and quantify the impact of delays on customer ratings.

---

## Key Highlights

- **Peak Demand**: Dinner (18:00–22:00, **44.4%**) and Lunch (11:00–14:00, **28.0%**) drive **72.5%** of all orders, peaking at **20:00 (12.5%)** and **19:00 (12.0%)**.
- **SLA & Customer Ratings**: **53.5%** of orders exceed promised SLA; customer ratings drop from **4.63★** (on-time) to **2.26★** (19+ min late), with a strong negative correlation (`r = -0.81`).
- **Top Independent Delay Drivers** (Logistic Regression, **ROC-AUC = 0.937**):
  1. **Kitchen Prep Time** (`+2.31` std. log-odds)
  2. **Multi-Order Batching** (`+1.94`, delay rate rises from 33.7% → 98.1% at 3 extra stops)
  3. **Traffic Density** (`+1.14`, Jam 74.9% vs. Low 34.6%)
  4. **Festival Surges** (`+0.86`, 90.1% delayed vs. 50.7% regular days)
  5. **Delivery Distance & Bicycle Assignments** (8+ km: 69.8% delayed; Bicycles: 83.8% delayed)

---

## Project Structure

```text
sushu/
├── data/
│   ├── raw/                     # Raw multi-table CSVs (orders_raw, restaurants, drivers)
│   ├── processed/               # Power BI star-schema CSVs (fact_orders + 4 dim tables)
│   └── food_delivery.db         # SQLite database with staging & cleaned tables
├── sql/
│   ├── 01_schema_and_load.sql   # Relational table definitions
│   ├── 02_data_cleaning.sql     # Deduplication, parsing, outlier removal, feature flags
│   ├── 03_peak_hours_kpis.sql   # Executive KPIs, peak hours (window functions), rating impact
│   └── 04_delay_drivers.sql     # Delay rates by traffic, weather, batching, vehicle, cuisine
├── src/
│   ├── generate_data.py         # Reproducible realistic raw dataset generator
│   ├── load_sqlite.py           # Loads raw CSVs into SQLite
│   ├── run_sql_analysis.py      # Executes all SQL scripts and prints formatted results
│   └── run_analysis.py          # Python EDA, Chi-square, Logistic Regression, SVG charts & BI export
├── notebooks/
│   ├── 01_eda_and_cleaning.ipynb
│   └── 02_delay_root_cause_analysis.ipynb
├── powerbi/
│   ├── dax_measures.md          # Star-schema relationships & DAX formulas
│   ├── dashboard_blueprint.md   # 3-page dashboard specification
│   └── theme.json               # Custom Power BI visual theme
└── reports/
    ├── executive_summary.md     # Full findings & business recommendations
    ├── analysis_metrics.json    # Saved statistical & model metrics
    └── figures/                 # Publication-grade SVG charts
```

---

## How to Reproduce

### 1. Run the Full Pipeline (Zero External Dependencies Beyond `numpy`)
```bash
python3 src/generate_data.py
python3 src/load_sqlite.py
python3 src/run_sql_analysis.py
python3 src/run_analysis.py
```

### 2. Explore in Jupyter Notebooks (Optional)
```bash
pip install -r requirements.txt
jupyter notebook notebooks/
```

### 3. Build the Power BI Dashboard
1. Open **Power BI Desktop** and import the 5 CSVs from `data/processed/`.
2. Connect the star schema (`dim_date`, `dim_time`, `dim_restaurant`, `dim_driver` → `fact_orders`) using `powerbi/dax_measures.md`.
3. Apply `powerbi/theme.json` (**View → Themes → Browse for themes**).
4. Build the 3 pages outlined in `powerbi/dashboard_blueprint.md`.

---

## Visual Summary

| Peak Hours & Delay Rate | Day × Hour Demand Heatmap |
| :---: | :---: |
| ![Peak Hours](reports/figures/peak_hours_volume_delay.svg) | ![Heatmap](reports/figures/demand_heatmap_dow_hour.svg) |

| Operational Delay Drivers | Rating Impact & Standardized Model Drivers |
| :---: | :---: |
| ![Delay Drivers](reports/figures/delay_drivers_comparison.svg) | ![Rating & Model](reports/figures/rating_vs_delay_impact.svg) |
