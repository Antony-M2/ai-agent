"""Sample orders database and policy knowledge base."""

from __future__ import annotations

import re
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / ".data"
ORDERS_DB = DATA_DIR / "orders.db"
POLICIES = (Path(__file__).parent / "policies.md").read_text(encoding="utf-8")


def ensure_orders(path: Path = ORDERS_DB) -> Path:
    if path.exists():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    today = date.today()
    rows = [
        (1001, "ava@example.com", "Wireless Earbuds", 59.0, "delivered", today - timedelta(days=12), "1Z999AA10123456784"),
        (1002, "liam@example.com", "4K Monitor", 329.0, "shipped", today - timedelta(days=2), "1Z999AA10123456785"),
        (1003, "priya@example.com", "Air Fryer", 89.0, "processing", today - timedelta(days=1), None),
        (1004, "chen@example.com", "Running Shoes", 110.0, "delivered", today - timedelta(days=45), "1Z999AA10123456786"),
        (1005, "sofia@example.com", "Dumbbell Set", 140.0, "cancelled", today - timedelta(days=5), None),
    ]
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE orders (order_id INTEGER PRIMARY KEY, email TEXT, item TEXT, amount REAL, "
                "status TEXT, updated DATE, tracking TEXT)")
    con.execute("CREATE TABLE refunds (order_id INTEGER, amount REAL, reason TEXT, approved_by TEXT, created DATE)")
    con.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?)", [(*r[:5], r[5].isoformat(), r[6]) for r in rows])
    con.commit()
    con.close()
    return path


def get_order(order_id: int, path: Path = ORDERS_DB) -> dict | None:
    con = sqlite3.connect(ensure_orders(path))
    con.row_factory = sqlite3.Row
    row = con.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
    con.close()
    return dict(row) if row else None


def record_refund(order_id: int, amount: float, reason: str, approved_by: str, path: Path = ORDERS_DB) -> None:
    con = sqlite3.connect(ensure_orders(path))
    con.execute("INSERT INTO refunds VALUES (?,?,?,?,?)", (order_id, amount, reason, approved_by, date.today().isoformat()))
    con.commit()
    con.close()


def search_policies(query: str, top_k: int = 2) -> list[str]:
    sections = [s.strip() for s in POLICIES.split("## ") if s.strip()]
    words = set(re.findall(r"[a-z]+", query.lower()))
    scored = sorted(sections, key=lambda s: -len(words & set(re.findall(r"[a-z]+", s.lower()))))
    return scored[:top_k]
