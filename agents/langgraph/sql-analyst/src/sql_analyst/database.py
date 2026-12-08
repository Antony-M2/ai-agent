"""Creates a realistic, deterministic sample sales database (SQLite) on first use."""

from __future__ import annotations

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parents[2] / ".data" / "sales.db"

CATEGORIES = {
    "Electronics": [("Wireless Earbuds", 59.0), ("4K Monitor", 329.0), ("Mechanical Keyboard", 119.0),
                    ("USB-C Hub", 39.0)],
    "Home & Kitchen": [("Air Fryer", 89.0), ("Coffee Grinder", 49.0), ("Chef Knife", 75.0)],
    "Books": [("Data Science Handbook", 42.0), ("Practical Python", 35.0), ("AI Engineering", 55.0)],
    "Sports": [("Yoga Mat", 25.0), ("Running Shoes", 110.0), ("Dumbbell Set", 140.0)],
    "Beauty": [("Face Serum", 32.0), ("Hair Dryer", 65.0)],
}
REGIONS = ["North America", "Europe", "Asia Pacific", "Latin America"]
SCHEMA = """
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, name TEXT NOT NULL, region TEXT NOT NULL,
                        signup_date DATE NOT NULL, segment TEXT CHECK (segment IN ('consumer','business')));
CREATE TABLE products  (product_id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL,
                        unit_price REAL NOT NULL);
CREATE TABLE orders    (order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers,
                        order_date DATE NOT NULL, status TEXT CHECK (status IN ('completed','refunded','cancelled')));
CREATE TABLE order_items (order_id INTEGER NOT NULL REFERENCES orders, product_id INTEGER NOT NULL REFERENCES products,
                          quantity INTEGER NOT NULL, unit_price REAL NOT NULL, discount REAL NOT NULL DEFAULT 0);
"""


def ensure_database(path: Path = DEFAULT_DB) -> Path:
    if path.exists():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    con = sqlite3.connect(path)
    con.executescript(SCHEMA)
    pid = 0
    for category, items in CATEGORIES.items():
        for name, price in items:
            pid += 1
            con.execute("INSERT INTO products VALUES (?,?,?,?)", (pid, name, category, price))
    first = ["Ava", "Liam", "Noah", "Mia", "Arjun", "Priya", "Chen", "Yuki", "Lucas", "Sofia", "Omar", "Elena"]
    last = ["Smith", "Garcia", "Kumar", "Wang", "Muller", "Silva", "Tanaka", "Rossi", "Khan", "Novak"]
    for cid in range(1, 201):
        con.execute("INSERT INTO customers VALUES (?,?,?,?,?)", (
            cid, f"{rng.choice(first)} {rng.choice(last)}", rng.choice(REGIONS),
            (date(2023, 1, 1) + timedelta(days=rng.randint(0, 700))).isoformat(),
            rng.choice(["consumer", "consumer", "business"])))
    start = date(2024, 1, 1)
    for oid in range(1, 3001):
        day = start + timedelta(days=rng.randint(0, 729))
        status = rng.choices(["completed", "refunded", "cancelled"], weights=[90, 6, 4])[0]
        con.execute("INSERT INTO orders VALUES (?,?,?,?)", (oid, rng.randint(1, 200), day.isoformat(), status))
        for _ in range(rng.randint(1, 3)):
            product = rng.randint(1, pid)
            price = con.execute("SELECT unit_price FROM products WHERE product_id=?", (product,)).fetchone()[0]
            con.execute("INSERT INTO order_items VALUES (?,?,?,?,?)", (
                oid, product, rng.randint(1, 4), price, rng.choice([0, 0, 0, 0.1, 0.15])))
    con.commit()
    con.close()
    return path


def schema_description(path: Path) -> str:
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        ddl = [row[0] for row in con.execute("SELECT sql FROM sqlite_master WHERE type='table'")]
        samples = []
        for (table,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'"):
            rows = con.execute(f"SELECT * FROM {table} LIMIT 2").fetchall()  # noqa: S608 - table names from schema
            samples.append(f"-- {table} sample rows: {rows}")
        return "\n".join(ddl + samples)
    finally:
        con.close()


def run_query(path: Path, sql: str, max_rows: int = 50) -> list[tuple]:
    """Execute a single read-only SELECT statement."""
    statement = sql.strip().rstrip(";")
    if not statement.lower().startswith(("select", "with")) or ";" in statement:
        raise ValueError("Only a single SELECT / WITH query is allowed")
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)  # read-only connection: no writes possible
    try:
        cur = con.execute(statement)
        columns = tuple(d[0] for d in cur.description or [])
        return [columns, *cur.fetchmany(max_rows)]
    finally:
        con.close()
