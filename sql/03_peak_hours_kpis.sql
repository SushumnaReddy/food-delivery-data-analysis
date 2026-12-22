-- =============================================================================
-- 03_peak_hours_kpis.sql
-- Core KPIs, peak ordering hours, day-of-week demand, and rating vs. delay impact.
-- =============================================================================

-- 1. Executive KPI Summary
SELECT
    COUNT(*) AS total_orders,
    ROUND(AVG(delivery_time_min), 2) AS avg_delivery_min,
    ROUND(AVG(prep_time_min), 2) AS avg_prep_min,
    ROUND(AVG(promised_time_min), 2) AS avg_promised_min,
    SUM(is_delayed) AS delayed_orders,
    ROUND(100.0 * AVG(is_delayed), 2) AS delay_rate_pct,
    ROUND(100.0 * (1.0 - AVG(is_delayed)), 2) AS on_time_sla_pct,
    ROUND(AVG(customer_rating), 2) AS avg_rating,
    ROUND(SUM(order_value_usd), 2) AS total_gmv_usd
FROM orders_clean;

-- 2. Peak Ordering Hours (with volume share and rank via Window Functions)
WITH hourly AS (
    SELECT
        order_hour,
        COUNT(*) AS orders,
        ROUND(AVG(delivery_time_min), 2) AS avg_delivery_min,
        ROUND(100.0 * AVG(is_delayed), 2) AS delay_rate_pct,
        ROUND(AVG(customer_rating), 2) AS avg_rating
    FROM orders_clean
    GROUP BY order_hour
)
SELECT
    order_hour,
    orders,
    ROUND(100.0 * orders / SUM(orders) OVER (), 2) AS pct_of_total_orders,
    avg_delivery_min,
    delay_rate_pct,
    avg_rating,
    RANK() OVER (ORDER BY orders DESC) AS demand_rank
FROM hourly
ORDER BY order_hour;

-- 3. Demand & Delay by Meal Slot
SELECT
    meal_slot,
    COUNT(*) AS orders,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders_clean), 2) AS share_pct,
    ROUND(AVG(delivery_time_min), 2) AS avg_delivery_min,
    ROUND(100.0 * AVG(is_delayed), 2) AS delay_rate_pct,
    ROUND(AVG(customer_rating), 2) AS avg_rating
FROM orders_clean
GROUP BY meal_slot
ORDER BY orders DESC;

-- 4. Weekday vs. Weekend & Day-of-Week Breakdown
SELECT
    day_of_week_num,
    day_of_week,
    day_type,
    COUNT(*) AS orders,
    ROUND(AVG(delivery_time_min), 2) AS avg_delivery_min,
    ROUND(100.0 * AVG(is_delayed), 2) AS delay_rate_pct,
    ROUND(AVG(customer_rating), 2) AS avg_rating
FROM orders_clean
GROUP BY day_of_week_num, day_of_week, day_type
ORDER BY day_of_week_num;

-- 5. Customer Rating Impact by Delay Severity Bucket
SELECT
    CASE
        WHEN delay_min = 0 THEN '01. On Time (0 min late)'
        WHEN delay_min <= 8 THEN '02. Minor Delay (1-8 min)'
        WHEN delay_min <= 18 THEN '03. Moderate Delay (9-18 min)'
        ELSE '04. Severe Delay (19+ min)'
    END AS delay_bucket,
    COUNT(*) AS orders,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders_clean), 2) AS share_pct,
    ROUND(AVG(delivery_time_min), 2) AS avg_delivery_min,
    ROUND(AVG(customer_rating), 2) AS avg_rating
FROM orders_clean
GROUP BY delay_bucket
ORDER BY delay_bucket;
