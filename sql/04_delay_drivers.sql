-- =============================================================================
-- 04_delay_drivers.sql
-- Investigates operational and external factors associated with delayed deliveries.
-- =============================================================================

-- 1. Delay Rate by Traffic Density
SELECT
    traffic_density,
    COUNT(*) AS orders,
    ROUND(AVG(delivery_time_min), 2) AS avg_delivery_min,
    ROUND(AVG(delay_min), 2) AS avg_delay_min,
    ROUND(100.0 * AVG(is_delayed), 2) AS delay_rate_pct,
    ROUND(AVG(customer_rating), 2) AS avg_rating
FROM orders_clean
WHERE traffic_density != 'Unknown'
GROUP BY traffic_density
ORDER BY delay_rate_pct DESC;

-- 2. Delay Rate by Weather Condition
SELECT
    weather,
    COUNT(*) AS orders,
    ROUND(AVG(delivery_time_min), 2) AS avg_delivery_min,
    ROUND(AVG(delay_min), 2) AS avg_delay_min,
    ROUND(100.0 * AVG(is_delayed), 2) AS delay_rate_pct,
    ROUND(AVG(customer_rating), 2) AS avg_rating
FROM orders_clean
WHERE weather != 'Unknown'
GROUP BY weather
ORDER BY delay_rate_pct DESC;

-- 3. Delay Rate by Order Batching (Multiple Deliveries)
SELECT
    multiple_deliveries,
    COUNT(*) AS orders,
    ROUND(AVG(delivery_time_min), 2) AS avg_delivery_min,
    ROUND(100.0 * AVG(is_delayed), 2) AS delay_rate_pct,
    ROUND(AVG(customer_rating), 2) AS avg_rating
FROM orders_clean
GROUP BY multiple_deliveries
ORDER BY multiple_deliveries;

-- 4. Delay Rate by Vehicle Type (Joined with drivers)
SELECT
    d.vehicle_type,
    COUNT(*) AS orders,
    ROUND(AVG(o.delivery_time_min), 2) AS avg_delivery_min,
    ROUND(100.0 * AVG(o.is_delayed), 2) AS delay_rate_pct,
    ROUND(AVG(o.customer_rating), 2) AS avg_rating
FROM orders_clean o
JOIN drivers d ON o.driver_id = d.driver_id
GROUP BY d.vehicle_type
ORDER BY delay_rate_pct DESC;

-- 5. Festival vs. Regular Days
SELECT
    CASE WHEN is_festival = 1 THEN 'Festival Day' ELSE 'Regular Day' END AS day_category,
    COUNT(*) AS orders,
    ROUND(AVG(prep_time_min), 2) AS avg_prep_min,
    ROUND(AVG(delivery_time_min), 2) AS avg_delivery_min,
    ROUND(100.0 * AVG(is_delayed), 2) AS delay_rate_pct,
    ROUND(AVG(customer_rating), 2) AS avg_rating
FROM orders_clean
GROUP BY is_festival
ORDER BY is_festival DESC;

-- 6. Delay Rate by City & City Type
SELECT
    city,
    COUNT(*) AS orders,
    ROUND(AVG(delivery_time_min), 2) AS avg_delivery_min,
    ROUND(100.0 * AVG(is_delayed), 2) AS delay_rate_pct,
    ROUND(AVG(customer_rating), 2) AS avg_rating
FROM orders_clean
GROUP BY city
ORDER BY delay_rate_pct DESC;

-- 7. Top 10 Slowest Cuisines / Restaurant Prep Bottlenecks
SELECT
    r.cuisine,
    COUNT(*) AS orders,
    ROUND(AVG(o.prep_time_min), 2) AS avg_prep_min,
    ROUND(AVG(o.delivery_time_min), 2) AS avg_delivery_min,
    ROUND(100.0 * AVG(o.is_delayed), 2) AS delay_rate_pct
FROM orders_clean o
JOIN restaurants r ON o.restaurant_id = r.restaurant_id
GROUP BY r.cuisine
ORDER BY delay_rate_pct DESC;
