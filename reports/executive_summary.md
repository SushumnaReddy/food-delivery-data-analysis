# Food Delivery Data Analysis — Executive Summary

## 1. Headline KPIs (6-Month Analysis: Jul–Dec 2025)

After SQL deduplication and outlier removal (`15,150` raw rows → `14,957` clean orders across 5 cities, 120 restaurants, and 350 delivery partners):

| Metric | Value |
|---|---|
| **Total Clean Orders** | 14,957 |
| **Total GMV** | \$366,122.96 |
| **Average Delivery Time** | 36.44 min (vs. 34.31 min avg promised SLA) |
| **Average Kitchen Prep Time** | 16.35 min |
| **On-Time SLA Compliance** | 46.54% (6,961 orders) |
| **Delayed Orders (> Promised SLA)** | 53.46% (7,996 orders) |
| **Average Customer Rating** | 4.11 / 5.00 |

---

## 2. Peak Ordering Hours & Demand Concentration

![Order Volume & Delay Rate by Hour](figures/peak_hours_volume_delay.svg)

- **Dinner (18:00–22:00)** is the dominant demand window at **44.44%** of all orders (6,647 orders), followed by **Lunch (11:00–14:00)** at **28.03%** (4,193 orders). Together, Lunch and Dinner generate **72.47%** of total demand.
- **Top 3 Peak Hours**:
  1. **20:00** — 1,869 orders (12.50% of daily volume; 59.82% delayed)
  2. **19:00** — 1,791 orders (11.97% of daily volume; 60.25% delayed)
  3. **21:00** — 1,386 orders (9.27% of daily volume; 61.40% delayed)
- **Weekly Surge**: Saturday (2,635 orders), Sunday (2,364), and Friday (2,338) carry the heaviest order load, especially during evening hours.

![Order Demand Heatmap](figures/demand_heatmap_dow_hour.svg)

---

## 3. Impact of Delivery Delays on Customer Ratings

Customer satisfaction is tightly coupled to SLA adherence (**Pearson r = -0.8099** between delay minutes and rating):

| Delay Severity Bucket | Orders | Share | Avg Delivery Time | Avg Customer Rating |
|---|---:|---:|---:|---:|
| **On Time (0 min late)** | 6,961 | 46.54% | 26.27 min | **4.63 ★** |
| **Minor Delay (1–8 min)** | 4,239 | 28.34% | 37.74 min | **4.19 ★** |
| **Moderate Delay (9–18 min)** | 2,641 | 17.66% | 48.28 min | **3.37 ★** |
| **Severe Delay (19+ min)** | 1,116 | 7.46% | 66.89 min | **2.26 ★** |

> Even a **1–8 minute** SLA miss costs **-0.44 stars**, and severe delays (19+ min) slash ratings by **-2.37 stars**.

---

## 4. Root Causes of Delayed Deliveries

![Delay Drivers Comparison](figures/delay_drivers_comparison.svg)

### Univariate Breakdown & Chi-Square Validation
Every major operational and external factor is statistically significant ($\chi^2$ test of independence):
1. **Multi-Order Batching (`multiple_deliveries`, Cramér's V = 0.4139)**: Delay rate jumps from **33.71%** (0 extra stops) → **62.02%** (1 stop) → **85.86%** (2 stops) → **98.13%** (3 stops).
2. **Kitchen Prep / Cuisine Bottlenecks (Cramér's V = 0.2914)**: Indian (20.69 min prep, **73.87%** delayed) and Biryani (20.34 min prep, **70.49%** delayed) more than double the delay rate of Desserts (11.79 min prep, **34.67%** delayed).
3. **Traffic Density (Cramér's V = 0.2816)**: **74.90%** delayed in Jam traffic vs. **34.63%** in Low traffic (+12.92 min avg delivery).
4. **Festival Surges (Cramér's V = 0.2009)**: **90.11%** delayed on Festival Days (47.22 min avg) vs. **50.72%** on Regular Days (35.63 min avg).
5. **Vehicle Type (Cramér's V = 0.1670)**: Bicycles experience **83.81%** delays (48.71 min avg) vs. Motorcycles at **47.50%** (34.55 min avg).
6. **Delivery Distance (Cramér's V = 0.1491)**: Delay rate climbs from **45.03%** (<2.5 km) to **69.84%** (8+ km).
7. **Weather (Cramér's V = 0.1238)**: Stormy (**69.21%**) and Rainy (**62.97%**) vs. Sunny (**48.73%**).

### Multivariate Logistic Regression (Holdout ROC-AUC = 0.9370, Accuracy = 85.72%)

![Rating Impact & Model Feature Importance](figures/rating_vs_delay_impact.svg)

Controlling for all factors simultaneously reveals the **true independent drivers** (standardized log-odds per +1 SD):
- **#1 Kitchen Prep Time (`+2.31`, OR = 10.03×)** — the single strongest controllable predictor of SLA breaches.
- **#2 Order Batching (`+1.94`, OR = 6.94×)** — stacking 2+ stops almost guarantees a late order.
- **#3 Traffic Severity (`+1.14`, OR = 3.13×)** and **#4 Festival Days (`+0.86`, OR = 2.35×)**.
- **Key Nuance (Confounding Effect)**: Once prep time, batching, and traffic are controlled for, the raw `is_peak_hour` indicator flips negative (`-0.57`) because the platform's ETA model already pads promised times by +4 minutes during rush hours. Peak-hour delays are therefore **not** caused by clock time alone—they are driven by **kitchen bottlenecks and aggressive order batching during peaks**.

---

## 5. Actionable Recommendations

1. **Cap Multi-Order Batching During Peak & High-Traffic Windows**: Restricting batching to at most 1 extra stop during 12:00–14:00 and 18:00–21:00 (and 0 extra stops in Jam traffic or Stormy weather) directly addresses the 85–98% delay rates on 2–3 stop batches.
2. **Dynamic Prep-Time-Aware ETAs**: Incorporate restaurant- and cuisine-specific rolling prep times (especially for Indian/Biryani kitchens) into customer-facing ETAs and dispatch riders closer to food-ready time.
3. **Restrict Bicycle Assignments to Short Radius (<2.5 km)**: Reassigning long-distance (>3 km) orders from Bicycles (83.8% delayed) to Motorcycles/Scooters reduces extreme tail delays and protects customer ratings.
4. **Festival & Severe-Weather Surge Playbook**: Pre-schedule rider incentives 1 hour before dinner peaks (18:00) on Fri–Sun and festival days, and apply dynamic +8–12 min ETA buffers during Stormy/Rainy conditions so expectations match reality.
