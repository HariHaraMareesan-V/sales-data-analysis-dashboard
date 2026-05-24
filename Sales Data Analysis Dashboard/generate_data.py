"""
generate_data.py
Generates a realistic synthetic Superstore-style sales dataset.
Run this ONCE to create data/superstore_sales.csv
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

random.seed(42)
np.random.seed(42)

# ── Config ────────────────────────────────────────────────────────────────────
N_ROWS = 10000
START_DATE = datetime(2021, 1, 1)
END_DATE   = datetime(2023, 12, 31)

REGIONS     = ["North", "South", "East", "West"]
STATES      = {
    "North": ["Delhi", "Punjab", "Haryana", "Uttar Pradesh", "Uttarakhand"],
    "South": ["Tamil Nadu", "Kerala", "Karnataka", "Andhra Pradesh", "Telangana"],
    "East":  ["West Bengal", "Odisha", "Bihar", "Jharkhand", "Assam"],
    "West":  ["Maharashtra", "Gujarat", "Rajasthan", "Goa", "Madhya Pradesh"],
}

CATEGORIES = {
    "Technology":    ["Laptops", "Smartphones", "Tablets", "Monitors", "Printers",
                      "Keyboards", "Webcams", "Hard Drives", "Routers", "Headphones"],
    "Furniture":     ["Office Chairs", "Desks", "Bookshelves", "Filing Cabinets",
                      "Conference Tables", "Sofas", "Lamps", "Whiteboards"],
    "Office Supplies":["Pens", "Notebooks", "Staplers", "Paper Reams", "Folders",
                       "Tape", "Markers", "Scissors", "Envelopes", "Binders"],
}

SEGMENTS    = ["Consumer", "Corporate", "Home Office"]
SHIP_MODES  = ["Standard Class", "Second Class", "First Class", "Same Day"]

BASE_PRICES = {
    "Laptops": 55000,    "Smartphones": 25000, "Tablets": 30000,
    "Monitors": 18000,   "Printers": 12000,    "Keyboards": 2500,
    "Webcams": 3500,     "Hard Drives": 5000,  "Routers": 4000,
    "Headphones": 3000,  "Office Chairs": 8000,"Desks": 12000,
    "Bookshelves": 6000, "Filing Cabinets": 7000,"Conference Tables": 20000,
    "Sofas": 15000,      "Lamps": 2000,         "Whiteboards": 5000,
    "Pens": 50,          "Notebooks": 150,      "Staplers": 300,
    "Paper Reams": 400,  "Folders": 80,         "Tape": 40,
    "Markers": 120,      "Scissors": 90,        "Envelopes": 200,
    "Binders": 160,
}

DISCOUNT_RATES = {
    "Technology": 0.10, "Furniture": 0.15, "Office Supplies": 0.20
}

rows = []
for i in range(N_ROWS):
    order_date  = START_DATE + timedelta(days=random.randint(0, (END_DATE - START_DATE).days))
    ship_date   = order_date + timedelta(days=random.randint(1, 7))
    region      = random.choice(REGIONS)
    state       = random.choice(STATES[region])
    segment     = random.choice(SEGMENTS)
    ship_mode   = random.choices(SHIP_MODES, weights=[50, 25, 15, 10])[0]
    category    = random.choices(list(CATEGORIES.keys()), weights=[35, 25, 40])[0]
    product     = random.choice(CATEGORIES[category])
    base_price  = BASE_PRICES[product]
    quantity    = random.randint(1, 10) if category == "Office Supplies" else random.randint(1, 3)
    discount    = random.choice([0, 0, DISCOUNT_RATES[category]])
    unit_price  = round(base_price * (1 + random.uniform(-0.15, 0.15)), 2)
    sales       = round(unit_price * quantity * (1 - discount), 2)
    profit_pct  = random.uniform(0.08, 0.30) if discount == 0 else random.uniform(-0.05, 0.15)
    profit      = round(sales * profit_pct, 2)
    customer_id = f"CUST-{random.randint(1000, 5000):04d}"

    rows.append({
        "Order ID":     f"ORD-{i+1:05d}",
        "Order Date":   order_date.strftime("%Y-%m-%d"),
        "Ship Date":    ship_date.strftime("%Y-%m-%d"),
        "Ship Mode":    ship_mode,
        "Customer ID":  customer_id,
        "Segment":      segment,
        "Region":       region,
        "State":        state,
        "Category":     category,
        "Product Name": product,
        "Quantity":     quantity,
        "Unit Price":   unit_price,
        "Discount":     discount,
        "Sales":        sales,
        "Profit":       profit,
    })

df = pd.DataFrame(rows)
os.makedirs("data", exist_ok=True)
df.to_csv("data/superstore_sales.csv", index=False)
print(f"✅ Dataset created: data/superstore_sales.csv  ({len(df):,} rows)")
print(df.head())