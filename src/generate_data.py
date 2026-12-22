"""
Generate realistic multi-table raw food delivery data for SQL, Python, and Power BI analysis.

Outputs (in data/raw/):
  - restaurants.csv (120 restaurants)
  - drivers.csv     (350 delivery partners)
  - orders_raw.csv  (~15,150 rows including intentional duplicates and dirty fields for SQL cleaning)
"""

import csv
import math
import os
import random
from datetime import datetime, timedelta
import numpy as np

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

CITIES = {
    "Bengaluru": {"lat": 12.9716, "lon": 77.5946, "weight": 0.28, "type_probs": [0.75, 0.20, 0.05]},
    "Mumbai":    {"lat": 19.0760, "lon": 72.8777, "weight": 0.25, "type_probs": [0.80, 0.17, 0.03]},
    "Delhi":     {"lat": 28.6139, "lon": 77.2090, "weight": 0.22, "type_probs": [0.72, 0.22, 0.06]},
    "Hyderabad": {"lat": 17.3850, "lon": 78.4867, "weight": 0.15, "type_probs": [0.60, 0.30, 0.10]},
    "Pune":      {"lat": 18.5204, "lon": 73.8567, "weight": 0.10, "type_probs": [0.50, 0.38, 0.12]},
}
CITY_TYPES = ["Metropolitan", "Urban", "Semi-Urban"]

CUISINES = [
    ("Indian", 15.0),
    ("Biryani", 14.0),
    ("Pizza", 13.5),
    ("Burgers", 10.5),
    ("Chinese", 13.0),
    ("South Indian", 11.0),
    ("Desserts", 8.0),
    ("Healthy Bowls", 11.5),
]

VEHICLES = [
    ("Motorcycle", 0.52, 26.0),       # km/h base speed
    ("Scooter", 0.30, 22.0),
    ("Electric Scooter", 0.12, 20.0),
    ("Bicycle", 0.06, 12.5),
]

WEATHERS = [
    ("Sunny",  0.34, 1.00),
    ("Cloudy", 0.24, 1.04),
    ("Windy",  0.14, 1.08),
    ("Fog",    0.10, 1.18),
    ("Rainy",  0.12, 1.32),
    ("Stormy", 0.06, 1.48),
]

# Hourly demand weights (0..23): clear lunch (12-14) and dinner (19-22) peaks
HOUR_WEIGHTS = np.array([
    0.015, 0.008, 0.005, 0.003, 0.003, 0.004,
    0.008, 0.016, 0.028, 0.032, 0.030, 0.045,
    0.088, 0.095, 0.062, 0.034, 0.030, 0.042,
    0.068, 0.112, 0.122, 0.086, 0.042, 0.022,
])
HOUR_WEIGHTS = HOUR_WEIGHTS / HOUR_WEIGHTS.sum()


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def generate_restaurants(n: int = 120):
    city_names = list(CITIES.keys())
    city_weights = [CITIES[c]["weight"] for c in city_names]
    restaurants = []
    prefixes = [
        "Spice", "Urban", "Golden", "Royal", "Bistro", "Fresh", "Tandoor",
        "Wok", "Flame", "Noodle", "Craft", "Oven", "Green", "Curry", "Street",
    ]
    suffixes = [
        "Kitchen", "House", "Express", "Hub", "Corner", "Table", "Co.", "Bowl", "Works", "Grill"
    ]
    for i in range(1, n + 1):
        city = np.random.choice(city_names, p=city_weights)
        base = CITIES[city]
        cuisine, base_prep = random.choice(CUISINES)
        lat = round(base["lat"] + np.random.normal(0, 0.045), 6)
        lon = round(base["lon"] + np.random.normal(0, 0.045), 6)
        avg_prep = round(max(6.0, np.random.normal(base_prep, 2.8)), 1)
        rating = round(float(np.clip(np.random.normal(4.2, 0.38), 2.8, 4.9)), 1)
        name = f"{random.choice(prefixes)} {random.choice(suffixes)} #{i:03d}"
        restaurants.append({
            "restaurant_id": f"REST_{i:04d}",
            "restaurant_name": name,
            "city": city,
            "cuisine": cuisine,
            "avg_prep_time_min": avg_prep,
            "restaurant_rating": rating,
            "restaurant_lat": lat,
            "restaurant_lon": lon,
        })
    return restaurants


def generate_drivers(n: int = 350):
    city_names = list(CITIES.keys())
    city_weights = [CITIES[c]["weight"] for c in city_names]
    veh_names = [v[0] for v in VEHICLES]
    veh_probs = [v[1] for v in VEHICLES]
    drivers = []
    for i in range(1, n + 1):
        city = np.random.choice(city_names, p=city_weights)
        vehicle = np.random.choice(veh_names, p=veh_probs)
        age = int(np.clip(np.random.normal(28, 5.5), 19, 48))
        exp_months = int(np.clip(np.random.exponential(16), 1, 72))
        base_rating = round(float(np.clip(np.random.normal(4.55, 0.32), 3.1, 5.0)), 2)
        drivers.append({
            "driver_id": f"DRV_{i:04d}",
            "city": city,
            "driver_age": age,
            "vehicle_type": vehicle,
            "experience_months": exp_months,
            "driver_rating": base_rating,
        })
    return drivers


def generate_orders(restaurants, drivers, n_orders: int = 15000):
    rest_by_city = {}
    for r in restaurants:
        rest_by_city.setdefault(r["city"], []).append(r)

    drv_by_city = {}
    for d in drivers:
        drv_by_city.setdefault(d["city"], []).append(d)

    veh_speed = {v[0]: v[2] for v in VEHICLES}
    weather_names = [w[0] for w in WEATHERS]
    weather_probs = [w[1] for w in WEATHERS]
    weather_mult = {w[0]: w[2] for w in WEATHERS}

    city_names = list(CITIES.keys())
    city_weights = [CITIES[c]["weight"] for c in city_names]

    start_date = datetime(2025, 7, 1)
    total_days = 184  # Jul 1 to Dec 31, 2025

    # Festival dates (higher volume & delay)
    festival_days = {
        datetime(2025, 8, 15).date(),
        datetime(2025, 8, 27).date(),
        datetime(2025, 10, 2).date(),
        datetime(2025, 10, 20).date(),
        datetime(2025, 10, 21).date(),
        datetime(2025, 11, 1).date(),
        datetime(2025, 12, 24).date(),
        datetime(2025, 12, 25).date(),
        datetime(2025, 12, 31).date(),
    }

    # Day-of-week weights: Fri/Sat/Sun busier
    day_pool = []
    day_weights = []
    for offset in range(total_days):
        dt = start_date + timedelta(days=offset)
        dow = dt.weekday()  # 0=Mon .. 6=Sun
        w = 1.0
        if dow == 4:
            w = 1.25
        elif dow == 5:
            w = 1.42
        elif dow == 6:
            w = 1.35
        if dt.date() in festival_days:
            w *= 1.65
        day_pool.append(dt)
        day_weights.append(w)
    day_weights = np.array(day_weights) / sum(day_weights)

    orders = []
    for i in range(1, n_orders + 1):
        day_dt = day_pool[int(np.random.choice(len(day_pool), p=day_weights))]
        is_weekend = day_dt.weekday() >= 5
        is_festival = day_dt.date() in festival_days

        # Shift dinner peak slightly higher on weekends
        hw = HOUR_WEIGHTS.copy()
        if is_weekend:
            hw[19:23] *= 1.20
            hw[12:14] *= 0.92
            hw /= hw.sum()

        hour = int(np.random.choice(24, p=hw))
        minute = random.randint(0, 59)
        second = random.randint(0, 59)
        order_dt = day_dt.replace(hour=hour, minute=minute, second=second)

        city = str(np.random.choice(city_names, p=city_weights))
        city_type = str(np.random.choice(CITY_TYPES, p=CITIES[city]["type_probs"]))
        rest = random.choice(rest_by_city[city])
        drv = random.choice(drv_by_city[city])

        # Customer location: 0.6 to ~12 km away
        angle = random.uniform(0, 2 * math.pi)
        dist_deg = float(np.clip(np.random.gamma(2.2, 0.016), 0.005, 0.11))
        cust_lat = round(rest["restaurant_lat"] + dist_deg * math.cos(angle), 6)
        cust_lon = round(rest["restaurant_lon"] + dist_deg * math.sin(angle), 6)
        distance_km = haversine_km(rest["restaurant_lat"], rest["restaurant_lon"], cust_lat, cust_lon)

        # Traffic depends on hour & city_type
        is_rush = (12 <= hour <= 14) or (18 <= hour <= 21)
        if is_rush:
            t_probs = [0.10, 0.26, 0.38, 0.26] if city_type == "Metropolitan" else [0.18, 0.34, 0.32, 0.16]
        elif 22 <= hour or hour <= 6:
            t_probs = [0.68, 0.24, 0.06, 0.02]
        else:
            t_probs = [0.32, 0.42, 0.20, 0.06]
        traffic = str(np.random.choice(["Low", "Medium", "High", "Jam"], p=t_probs))
        traffic_mult = {"Low": 1.00, "Medium": 1.22, "High": 1.52, "Jam": 1.92}[traffic]

        weather = str(np.random.choice(weather_names, p=weather_probs))
        w_mult = weather_mult[weather]

        # Batching (multiple deliveries) higher during peaks & festivals
        if is_rush or is_festival:
            m_probs = [0.38, 0.40, 0.17, 0.05]
        else:
            m_probs = [0.66, 0.26, 0.07, 0.01]
        multi_deliv = int(np.random.choice([0, 1, 2, 3], p=m_probs))

        # Kitchen prep time: rises during lunch/dinner rush and festivals
        prep_surge = 1.22 if is_rush else 1.0
        if is_festival:
            prep_surge *= 1.18
        items_count = int(np.clip(np.random.poisson(2.6) + 1, 1, 10))
        prep_time = round(
            float(np.clip(np.random.normal(rest["avg_prep_time_min"] * prep_surge + items_count * 0.6, 3.0), 5.0, 45.0)),
            1,
        )

        # Travel time
        speed_kmh = veh_speed[drv["vehicle_type"]]
        # Experienced drivers slightly faster
        exp_factor = 0.94 if drv["experience_months"] >= 24 else (1.06 if drv["experience_months"] <= 4 else 1.0)
        base_travel_min = (distance_km / speed_kmh) * 60.0
        travel_time = base_travel_min * traffic_mult * w_mult * exp_factor

        # Additional operational delays
        batch_penalty = multi_deliv * np.random.uniform(4.2, 6.8)
        festival_penalty = np.random.uniform(5.0, 11.0) if is_festival else 0.0
        noise = np.random.normal(0, 3.2)

        delivery_time = round(float(np.clip(prep_time + travel_time + batch_penalty + festival_penalty + noise, 10.0, 110.0)), 1)

        # Promised SLA ETA (realistic platform estimate before extreme surprises)
        promised_eta = round(float(np.clip(20.0 + distance_km * 3.1 + (4.0 if is_rush else 0.0), 25.0, 52.0)), 0)

        delay_min = max(0.0, delivery_time - promised_eta)

        # Customer rating strongly impacted by delay, weather/driver quality slightly
        if delay_min == 0:
            base_cr = 4.68
        elif delay_min <= 8:
            base_cr = 4.18
        elif delay_min <= 18:
            base_cr = 3.35
        else:
            base_cr = 2.25
        base_cr += (drv["driver_rating"] - 4.5) * 0.25
        cust_rating = round(float(np.clip(np.random.normal(base_cr, 0.42), 1.0, 5.0)), 1)

        order_value = round(float(np.clip(items_count * np.random.normal(6.8, 2.2), 4.5, 95.0)), 2)

        # Inject realistic raw-data quirks (~3% of rows) for SQL cleaning step
        delivery_raw = f"(min) {delivery_time}" if random.random() < 0.72 else f"{delivery_time}"
        weather_raw = f"conditions {weather}" if random.random() < 0.65 else weather
        traffic_raw = f" {traffic} " if random.random() < 0.20 else traffic
        rating_raw = str(cust_rating)
        if random.random() < 0.015:
            rating_raw = "NaN"
        if random.random() < 0.008:
            weather_raw = "NaN"
        if random.random() < 0.006:
            traffic_raw = "NaN"
        if random.random() < 0.003:
            # Extreme corrupted duration to be filtered out in cleaning
            delivery_raw = "(min) 240.0"

        orders.append({
            "order_id": f"ORD_{i:06d}",
            "order_datetime": order_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "restaurant_id": rest["restaurant_id"],
            "driver_id": drv["driver_id"],
            "city": city,
            "city_type": city_type,
            "customer_lat": cust_lat,
            "customer_lon": cust_lon,
            "items_count": items_count,
            "order_value_usd": order_value,
            "weather_raw": weather_raw,
            "traffic_raw": traffic_raw,
            "multiple_deliveries": multi_deliv,
            "is_festival": "Yes" if is_festival else "No",
            "prep_time_min": prep_time,
            "promised_time_min": int(promised_eta),
            "delivery_time_raw": delivery_raw,
            "customer_rating_raw": rating_raw,
        })

    # Inject 150 exact duplicate rows for SQL deduplication
    duplicates = random.sample(orders, 150)
    orders.extend(duplicates)
    random.shuffle(orders)
    return orders


def write_csv(path: str, rows: list):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main():
    restaurants = generate_restaurants(120)
    drivers = generate_drivers(350)
    orders = generate_orders(restaurants, drivers, n_orders=15000)

    write_csv(os.path.join(RAW_DIR, "restaurants.csv"), restaurants)
    write_csv(os.path.join(RAW_DIR, "drivers.csv"), drivers)
    write_csv(os.path.join(RAW_DIR, "orders_raw.csv"), orders)

    print(f"Generated {len(restaurants)} restaurants -> data/raw/restaurants.csv")
    print(f"Generated {len(drivers)} drivers -> data/raw/drivers.csv")
    print(f"Generated {len(orders)} raw order rows (incl. 150 duplicates) -> data/raw/orders_raw.csv")


if __name__ == "__main__":
    main()
