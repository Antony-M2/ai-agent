"""Generates a reproducible sample e-commerce orders CSV (synthetic data, fixed seed)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

REGIONS = {"North America": 1.15, "Europe": 1.0, "Asia Pacific": 0.9, "Latin America": 0.75}
CATEGORIES = {"Electronics": 240.0, "Home": 85.0, "Outdoor": 120.0, "Books": 22.0}


def build_sample(path: Path, rows: int = 4000, seed: int = 7) -> Path:
    rng = np.random.default_rng(seed)
    dates = pd.to_datetime("2026-01-01") + pd.to_timedelta(rng.integers(0, 334, rows), unit="D")
    region = rng.choice(list(REGIONS), rows, p=[0.35, 0.3, 0.25, 0.1])
    category = rng.choice(list(CATEGORIES), rows, p=[0.25, 0.3, 0.2, 0.25])
    growth = 1 + (dates.month.to_numpy() - 1) * 0.015  # gentle upward trend through the year
    base = np.array([CATEGORIES[c] for c in category]) * np.array([REGIONS[r] for r in region]) * growth
    df = pd.DataFrame({
        "order_id": np.arange(100_000, 100_000 + rows),
        "order_date": dates.date,
        "region": region,
        "category": category,
        "quantity": rng.integers(1, 5, rows),
        "unit_price": np.round(base * rng.lognormal(0, 0.25, rows), 2),
        "returned": rng.random(rows) < 0.06,
    })
    df["order_value"] = (df["quantity"] * df["unit_price"]).round(2)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.sort_values("order_date").to_csv(path, index=False)
    return path
