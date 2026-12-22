-- =============================================================================
-- 01_schema_and_load.sql
-- Defines the staging (raw) relational schema for Food Delivery Data Analysis.
-- Compatible with SQLite (default) and easily adaptable to PostgreSQL / MySQL.
-- =============================================================================

DROP TABLE IF EXISTS orders_raw;
DROP TABLE IF EXISTS restaurants;
DROP TABLE IF EXISTS drivers;

CREATE TABLE restaurants (
    restaurant_id      TEXT PRIMARY KEY,
    restaurant_name    TEXT NOT NULL,
    city               TEXT NOT NULL,
    cuisine            TEXT NOT NULL,
    avg_prep_time_min  REAL NOT NULL,
    restaurant_rating  REAL NOT NULL,
    restaurant_lat     REAL NOT NULL,
    restaurant_lon     REAL NOT NULL
);

CREATE TABLE drivers (
    driver_id          TEXT PRIMARY KEY,
    city               TEXT NOT NULL,
    driver_age         INTEGER NOT NULL,
    vehicle_type       TEXT NOT NULL,
    experience_months  INTEGER NOT NULL,
    driver_rating      REAL NOT NULL
);

CREATE TABLE orders_raw (
    order_id             TEXT NOT NULL,
    order_datetime       TEXT NOT NULL,
    restaurant_id        TEXT NOT NULL,
    driver_id            TEXT NOT NULL,
    city                 TEXT NOT NULL,
    city_type            TEXT NOT NULL,
    customer_lat         REAL NOT NULL,
    customer_lon         REAL NOT NULL,
    items_count          INTEGER NOT NULL,
    order_value_usd      REAL NOT NULL,
    weather_raw          TEXT,
    traffic_raw          TEXT,
    multiple_deliveries  INTEGER,
    is_festival          TEXT,
    prep_time_min        REAL,
    promised_time_min    INTEGER,
    delivery_time_raw    TEXT,
    customer_rating_raw  TEXT
);
