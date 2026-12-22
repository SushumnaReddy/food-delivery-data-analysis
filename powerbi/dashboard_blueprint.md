# Power BI 3-Page Dashboard Blueprint

Import `powerbi/theme.json` (**View → Themes → Browse for themes**) for consistent typography and colors.

---

## Global Slicer Bar (Synced Across All 3 Pages)
- **Date Range** (`dim_date[order_date]`, Between slicer)
- **City** (`fact_orders[city]`, Dropdown)
- **Meal Slot** (`dim_time[meal_slot]`, Tile / Dropdown)
- **Festival Day** (`fact_orders[is_festival]`, Toggle)

---

## Page 1: Executive Operations Overview
**Goal**: At-a-glance health of order volume, delivery speed, SLA compliance, and customer ratings.

| Visual | Type | Fields / Measures |
|---|---|---|
| Top KPI Strip (5 Cards) | Card (New) | `Total Orders`, `Avg Delivery Time (min)`, `On-Time SLA %`, `Delay Rate %`, `Avg Customer Rating` |
| Monthly Volume & Speed Trend | Line & Clustered Column Chart | X: `dim_date[month_name]`, Column: `Total Orders`, Line: `Avg Delivery Time (min)` |
| Rating Impact by Delay Severity | Clustered Bar Chart | Y: Delay Bucket (On Time / 1–8m / 9–18m / 19+m), X: `Avg Customer Rating` (Data labels on) |
| City Performance Summary | Table with Data Bars | Rows: `city`; Values: `Total Orders`, `Avg Delivery Time (min)`, `Delay Rate %`, `Avg Customer Rating`, `Total GMV ($)` |

---

## Page 2: Peak Ordering Hours & Demand Patterns
**Goal**: Pinpoint peak ordering windows and show how demand surges strain delivery times.

| Visual | Type | Fields / Measures |
|---|---|---|
| Hourly Volume vs. Delay Rate | Line & Clustered Column Chart | X: `dim_time[hour_label]`, Column: `Total Orders`, Line: `Delay Rate %` |
| Day × Hour Demand Heatmap | Matrix with Background Color Scale | Rows: `dim_date[day_of_week]`, Columns: `dim_time[order_hour]`, Values: `Total Orders` |
| Meal Slot Share & Speed | Clustered Bar Chart | Y: `dim_time[meal_slot]`, X: `Total Orders`, Tooltip: `Delay Rate %`, `Avg Delivery Time (min)` |
| Weekday vs. Weekend Comparison | Multi-Row Card / Clustered Column | Axis: `dim_date[day_type]`, Values: `Total Orders`, `Avg Delivery Time (min)`, `Delay Rate %` |

---

## Page 3: Delay Root-Cause Explorer
**Goal**: Diagnose which operational and external factors drive SLA breaches.

| Visual | Type | Fields / Measures |
|---|---|---|
| Delay Rate by Order Batching | Clustered Bar Chart | Y: `fact_orders[multiple_deliveries]`, X: `Delay Rate %` |
| Delay Rate by Traffic Density | Clustered Bar Chart | Y: `fact_orders[traffic_density]`, X: `Delay Rate %` |
| Delay Rate by Weather | Clustered Bar Chart | Y: `fact_orders[weather]`, X: `Delay Rate %` |
| Delay Rate by Vehicle & Distance | Clustered Bar Charts (2) | Y: `dim_driver[vehicle_type]` / `fact_orders[distance_band]`, X: `Delay Rate %` |
| Interactive Delay Drill-Down | **Decomposition Tree** | Analyze: `Delay Rate %`; Explain by: `multiple_deliveries`, `traffic_density`, `cuisine`, `vehicle_type`, `weather`, `is_festival` |
