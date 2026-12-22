"""
Load raw CSV tables into SQLite database (data/food_delivery.db) using sql/01_schema_and_load.sql.
"""

import csv
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
SQL_DIR = os.path.join(BASE_DIR, "sql")
DB_PATH = os.path.join(BASE_DIR, "data", "food_delivery.db")


def load_csv_into_table(conn: sqlite3.Connection, csv_path: str, table_name: str):
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames
        placeholders = ", ".join(["?"] * len(cols))
        col_list = ", ".join(cols)
        rows = [tuple(row[c] for c in cols) for row in reader]

    conn.executemany(
        f"INSERT INTO {table_name} ({col_list}) VALUES ({placeholders})",
        rows,
    )
    return len(rows)


def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    try:
        with open(os.path.join(SQL_DIR, "01_schema_and_load.sql"), "r", encoding="utf-8") as f:
            conn.executescript(f.read())

        n_rest = load_csv_into_table(conn, os.path.join(RAW_DIR, "restaurants.csv"), "restaurants")
        n_drv = load_csv_into_table(conn, os.path.join(RAW_DIR, "drivers.csv"), "drivers")
        n_ord = load_csv_into_table(conn, os.path.join(RAW_DIR, "orders_raw.csv"), "orders_raw")
        conn.commit()
        print(f"Loaded SQLite DB at {DB_PATH}:")
        print(f"  restaurants: {n_rest} rows")
        print(f"  drivers:     {n_drv} rows")
        print(f"  orders_raw:  {n_ord} rows")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
