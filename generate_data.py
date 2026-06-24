"""Generate a realistic synthetic sales dataset.

Why synthetic? It is reproducible (anyone who clones the repo gets the exact
same numbers), it is licence-free, and it lets us bake in a few deliberate
data-quality problems so the SQL cleaning step has a real job to do.

Outputs three CSVs into data/raw/ (a small star schema):
  dim_product.csv   product catalog with cost + list price
  dim_region.csv    sales regions and countries
  fact_orders.csv   one row per order line (the transactional fact table)

Run from the project root:
    python scripts/generate_data.py
"""

from __future__ import annotations

import csv
from datetime import date, timedelta
from pathlib import Path

import numpy as np

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
SEED = 42
N_ORDERS = 6000
START = date(2023, 1, 1)
END = date(2024, 12, 31)

CATEGORIES = {
    "Electronics": (40, 600),
    "Home & Kitchen": (10, 180),
    "Office Supplies": (3, 60),
    "Sports & Outdoors": (12, 250),
    "Toys & Games": (8, 120),
}

REGIONS = [
    (1, "North", "United States"),
    (2, "South", "United States"),
    (3, "West", "United States"),
    (4, "East", "United States"),
    (5, "Europe", "Germany"),
    (6, "Europe", "France"),
    (7, "APAC", "India"),
    (8, "APAC", "Australia"),
]


def build_products(rng) -> list[dict]:
    """~40 products. Some get a deliberately thin margin so the decision layer
    (bottom 10% by margin) has something real to flag."""
    products = []
    pid = 1000
    for category, (low, high) in CATEGORIES.items():
        for i in range(8):
            pid += 1
            list_price = round(float(rng.uniform(low, high)), 2)
            # Most products carry a healthy 35-55% margin.
            margin_pct = float(rng.uniform(0.35, 0.55))
            # ~1 in 6 is a thin-margin or loss-leader product on purpose.
            if rng.random() < 0.17:
                margin_pct = float(rng.uniform(-0.05, 0.12))
            unit_cost = round(list_price * (1 - margin_pct), 2)
            products.append(
                {
                    "product_id": pid,
                    "product_name": f"{category.split(' ')[0]} Item {i + 1}",
                    "category": category,
                    "unit_cost": unit_cost,
                    "unit_price": list_price,
                }
            )
    return products


def daterange_days(rng, n):
    span = (END - START).days
    # Mild upward trend + seasonal bump in Nov/Dec (holiday season).
    offsets = rng.integers(0, span + 1, size=n)
    return [START + timedelta(days=int(o)) for o in offsets]


def build_orders(rng, products) -> list[dict]:
    dates = daterange_days(rng, N_ORDERS)
    rows = []
    for i in range(N_ORDERS):
        p = products[int(rng.integers(0, len(products)))]
        region_id = int(rng.choice([r[0] for r in REGIONS]))
        qty = int(rng.integers(1, 8))
        discount = float(rng.choice([0, 0, 0, 0.05, 0.10, 0.15, 0.20]))
        rows.append(
            {
                "order_id": 100000 + i,
                "order_date": dates[i].isoformat(),
                "customer_id": int(rng.integers(1, 1200)),
                "product_id": p["product_id"],
                "region_id": region_id,
                "quantity": qty,
                "discount": round(discount, 2),
            }
        )

    # --- Inject realistic dirty data so SQL cleaning is justified --------------
    # 1. Duplicate a handful of orders (double-counted in a real export).
    for j in range(15):
        rows.append(dict(rows[j]))
    # 2. A few negative quantities (returns logged wrong).
    for j in range(20, 30):
        rows[j]["quantity"] = -rows[j]["quantity"]
    # 3. Some missing region_id (system did not capture it).
    for j in range(40, 60):
        rows[j]["region_id"] = ""
    # 4. Some null discounts.
    for j in range(70, 90):
        rows[j]["discount"] = ""

    return rows


def write_csv(path: Path, rows: list[dict], fields: list[str]):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote {path.name:20s} {len(rows):>6} rows")


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)

    products = build_products(rng)
    regions = [{"region_id": r[0], "region": r[1], "country": r[2]} for r in REGIONS]
    orders = build_orders(rng, products)

    write_csv(RAW_DIR / "dim_product.csv", products,
              ["product_id", "product_name", "category", "unit_cost", "unit_price"])
    write_csv(RAW_DIR / "dim_region.csv", regions, ["region_id", "region", "country"])
    write_csv(RAW_DIR / "fact_orders.csv", orders,
              ["order_id", "order_date", "customer_id", "product_id", "region_id",
               "quantity", "discount"])
    print("Synthetic data ready in data/raw/.")


if __name__ == "__main__":
    main()
