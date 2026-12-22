-- =============================================================================
-- 02_data_cleaning.sql
-- Cleans orders_raw into an analytics-ready orders_clean table:
--   1. Deduplicates exact duplicate order_id rows using ROW_NUMBER().
--   2. Parses delivery_time_raw ("(min) 34.5" -> 34.5) and removes outliers (>150 min).
--   3. Standardizes weather ("conditions Sunny" -> "Sunny") and trims traffic.
--   4. Converts "NaN" strings into NULLs (or 'Unknown' for categoricals).
--   5. Derives delay metrics (delay_min, is_delayed), hour, day_of_week, meal_slot.
-- =============================================================================

DROP TABLE IF EXISTS orders_clean;

CREATE TABLE orders_clean AS
WITH deduplicated AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_datetime) AS rn
    FROM orders_raw
),
parsed AS (
    SELECT
        order_id,
        order_datetime,
        SUBSTR(order_datetime, 1, 10) AS order_date,
        CAST(STRFTIME('%H', order_datetime) AS INTEGER) AS order_hour,
        CAST(STRFTIME('%w', order_datetime) AS INTEGER) AS day_of_week_num, -- 0=Sun..6=Sat
        CASE CAST(STRFTIME('%w', order_datetime) AS INTEGER)
            WHEN 0 THEN 'Sunday'
            WHEN 1 THEN 'Monday'
            WHEN 2 THEN 'Tuesday'
            WHEN 3 THEN 'Wednesday'
            WHEN 4 THEN 'Thursday'
            WHEN 5 THEN 'Friday'
            WHEN 6 THEN 'Saturday'
        END AS day_of_week,
        CASE
            WHEN CAST(STRFTIME('%w', order_datetime) AS INTEGER) IN (0, 6) THEN 'Weekend'
            ELSE 'Weekday'
        END AS day_type,
        restaurant_id,
        driver_id,
        TRIM(city) AS city,
        TRIM(city_type) AS city_type,
        customer_lat,
        customer_lon,
        items_count,
        order_value_usd,
        CASE
            WHEN weather_raw IS NULL OR TRIM(weather_raw) IN ('', 'NaN') THEN 'Unknown'
            ELSE TRIM(REPLACE(weather_raw, 'conditions ', ''))
        END AS weather,
        CASE
            WHEN traffic_raw IS NULL OR TRIM(traffic_raw) IN ('', 'NaN') THEN 'Unknown'
            ELSE TRIM(traffic_raw)
        END AS traffic_density,
        COALESCE(multiple_deliveries, 0) AS multiple_deliveries,
        CASE WHEN TRIM(is_festival) = 'Yes' THEN 1 ELSE 0 END AS is_festival,
        prep_time_min,
        promised_time_min,
        CAST(TRIM(REPLACE(delivery_time_raw, '(min)', '')) AS REAL) AS delivery_time_min,
        CASE
            WHEN customer_rating_raw IS NULL OR TRIM(customer_rating_raw) IN ('', 'NaN') THEN NULL
            ELSE CAST(TRIM(customer_rating_raw) AS REAL)
        END AS customer_rating
    FROM deduplicated
    WHERE rn = 1
)
SELECT
    order_id,
    order_datetime,
    order_date,
    order_hour,
    day_of_week_num,
    day_of_week,
    day_type,
    CASE
        WHEN order_hour BETWEEN 6 AND 10 THEN 'Breakfast (06-10)'
        WHEN order_hour BETWEEN 11 AND 14 THEN 'Lunch (11-14)'
        WHEN order_hour BETWEEN 15 AND 17 THEN 'Afternoon (15-17)'
        WHEN order_hour BETWEEN 18 AND 22 THEN 'Dinner (18-22)'
        ELSE 'Late Night (23-05)'
    END AS meal_slot,
    restaurant_id,
    driver_id,
    city,
    city_type,
    customer_lat,
    customer_lon,
    items_count,
    order_value_usd,
    weather,
    traffic_density,
    multiple_deliveries,
    is_festival,
    prep_time_min,
    promised_time_min,
    delivery_time_min,
    ROUND(MAX(0.0, delivery_time_min - promised_time_min), 1) AS delay_min,
    CASE WHEN delivery_time_min > promised_time_min THEN 1 ELSE 0 END AS is_delayed,
    customer_rating
FROM parsed
WHERE delivery_time_min IS NOT NULL
  AND delivery_time_min BETWEEN 5 AND 150;

CREATE INDEX idx_orders_clean_hour ON orders_clean(order_hour);
CREATE INDEX idx_orders_clean_city ON orders_clean(city);
CREATE INDEX idx_orders_clean_delayed ON orders_clean(is_delayed);
CREATE INDEX idx_orders_clean_rest ON orders_clean(restaurant_id);
CREATE INDEX idx_orders_clean_drv ON orders_clean(driver_id);
