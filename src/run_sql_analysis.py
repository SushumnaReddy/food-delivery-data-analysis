"""
Execute SQL cleaning and analytical scripts against data/food_delivery.db
and print formatted result tables.
"""

import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQL_DIR = os.path.join(BASE_DIR, "sql")
DB_PATH = os.path.join(BASE_DIR, "data", "food_delivery.db")


def run_query_file(conn: sqlite3.Connection, filename: str):
    path = os.path.join(SQL_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        sql_text = f.read()

    # Split into individual statements separated by ';'
    statements = [s.strip() for s in sql_text.split(";") if s.strip()]
    print(f"\n{'=' * 78}\nRUNNING: {filename}\n{'=' * 78}")
    for stmt in statements:
        # Grab leading comment title if present
        lines = [ln.strip() for ln in stmt.splitlines() if ln.strip()]
        header = next((ln for ln in lines if ln.startswith("-- ") and not ln.startswith("-- ===")), None)
        # Skip comment-only chunks
        non_comment = "\n".join(ln for ln in stmt.splitlines() if not ln.strip().startswith("--")).strip()
        if not non_comment:
            continue
        cur = conn.execute(non_comment)
        if cur.description:
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            if header:
                print(f"\n{header}")
            widths = [max(len(str(c)), max((len(str(r[i])) for r in rows), default=0)) for i, c in enumerate(cols)]
            fmt = " | ".join(f"{{:<{w}}}" for w in widths)
            print(fmt.format(*cols))
            print("-+-".join("-" * w for w in widths))
            for r in rows:
                print(fmt.format(*[str(x) for x in r]))


def main():
    conn = sqlite3.connect(DB_PATH)
    try:
        # Step 1: Run cleaning script
        with open(os.path.join(SQL_DIR, "02_data_cleaning.sql"), "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
        raw_cnt = conn.execute("SELECT COUNT(*) FROM orders_raw").fetchone()[0]
        clean_cnt = conn.execute("SELECT COUNT(*) FROM orders_clean").fetchone()[0]
        print(f"Cleaning complete: orders_raw ({raw_cnt}) -> orders_clean ({clean_cnt}), removed {raw_cnt - clean_cnt} duplicates/outliers.")

        # Step 2: Run KPI & Peak Hours queries
        run_query_file(conn, "03_peak_hours_kpis.sql")

        # Step 3: Run Delay Driver queries
        run_query_file(conn, "04_delay_drivers.sql")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
