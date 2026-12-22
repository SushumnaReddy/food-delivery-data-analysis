# Power BI Data Model & DAX Measures

## 1. Star-Schema Relationships (`data/processed/`)

Import the 5 CSV files from `data/processed/` into Power BI Desktop and configure the following **one-to-many (`1:*`) single-direction** relationships:

| From (Dimension) | Key Column | To (Fact) | Key Column |
|---|---|---|---|
| `dim_date` | `order_date` | `fact_orders` | `order_date` |
| `dim_time` | `order_hour` | `fact_orders` | `order_hour` |
| `dim_restaurant` | `restaurant_id` | `fact_orders` | `restaurant_id` |
| `dim_driver` | `driver_id` | `fact_orders` | `driver_id` |

> **Sorting tip**: In `dim_time`, sort `meal_slot` by `meal_slot_sort`. In `dim_date`, sort `day_of_week` by `day_of_week_num`.

---

## 2. Core DAX Measures

Create a dedicated `_Measures` table in Power BI Desktop and add the following DAX measures:

### Order Volume & Revenue
```dax
Total Orders =
COUNTROWS(fact_orders)

Total GMV ($) =
SUM(fact_orders[order_value_usd])

Avg Order Value ($) =
DIVIDE([Total GMV ($)], [Total Orders], 0)

Peak Hour Orders =
CALCULATE([Total Orders], fact_orders[is_peak_hour] = 1)

Peak Hour Order Share % =
DIVIDE([Peak Hour Orders], [Total Orders], 0)
```

### Delivery Speed & SLA Compliance
```dax
Avg Delivery Time (min) =
AVERAGE(fact_orders[delivery_time_min])

Median Delivery Time (min) =
MEDIAN(fact_orders[delivery_time_min])

Avg Prep Time (min) =
AVERAGE(fact_orders[prep_time_min])

Avg Travel Time (min) =
AVERAGE(fact_orders[travel_time_est_min])

Delayed Orders =
CALCULATE([Total Orders], fact_orders[is_delayed] = 1)

On-Time Orders =
CALCULATE([Total Orders], fact_orders[is_delayed] = 0)

Delay Rate % =
DIVIDE([Delayed Orders], [Total Orders], 0)

On-Time SLA % =
DIVIDE([On-Time Orders], [Total Orders], 0)

Avg Delay (Delayed Only, min) =
CALCULATE(
    AVERAGE(fact_orders[delay_min]),
    fact_orders[is_delayed] = 1
)
```

### Customer Satisfaction & Delay Impact
```dax
Avg Customer Rating =
AVERAGE(fact_orders[customer_rating])

Avg Rating (On-Time) =
CALCULATE(
    AVERAGE(fact_orders[customer_rating]),
    fact_orders[is_delayed] = 0
)

Avg Rating (Delayed) =
CALCULATE(
    AVERAGE(fact_orders[customer_rating]),
    fact_orders[is_delayed] = 1
)

Rating Drop from Delay =
[Avg Rating (Delayed)] - [Avg Rating (On-Time)]
```

### Conditional Formatting Helper (KPI Status)
```dax
Delay Rate Color =
SWITCH(
    TRUE(),
    [Delay Rate %] >= 0.65, "#DC2626",
    [Delay Rate %] >= 0.45, "#F59E0B",
    "#10B981"
)
```
