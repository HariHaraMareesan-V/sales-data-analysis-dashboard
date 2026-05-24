"""
01_data_cleaning.py
Loads raw superstore CSV, cleans and preprocesses it, saves cleaned version.
"""

import pandas as pd
import numpy as np
import os

# ── 1. Load ───────────────────────────────────────────────────────────────────
RAW_PATH     = "data/superstore_sales.csv"
CLEANED_PATH = "data/superstore_cleaned.csv"

print("=" * 60)
print("STEP 1: LOADING RAW DATA")
print("=" * 60)

df = pd.read_csv(RAW_PATH)
print(f"Shape      : {df.shape}")
print(f"Columns    : {list(df.columns)}")
print(f"\nFirst 3 rows:\n{df.head(3)}")

# ── 2. Inspect ────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 2: INITIAL INSPECTION")
print("=" * 60)
print(f"\nMissing values:\n{df.isnull().sum()}")
print(f"\nData types:\n{df.dtypes}")
print(f"\nDuplicate rows: {df.duplicated().sum()}")

# ── 3. Fix data types ─────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 3: FIXING DATA TYPES")
print("=" * 60)

df["Order Date"] = pd.to_datetime(df["Order Date"])
df["Ship Date"]  = pd.to_datetime(df["Ship Date"])

# Derive date parts
df["Year"]        = df["Order Date"].dt.year
df["Month"]       = df["Order Date"].dt.month
df["Month Name"]  = df["Order Date"].dt.strftime("%b")
df["Quarter"]     = df["Order Date"].dt.quarter
df["Month Year"]  = df["Order Date"].dt.to_period("M").astype(str)
df["Day of Week"] = df["Order Date"].dt.day_name()
df["Ship Days"]   = (df["Ship Date"] - df["Order Date"]).dt.days

print("✅ Date columns parsed and date parts extracted.")

# ── 4. Handle missing values ──────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 4: HANDLING MISSING VALUES")
print("=" * 60)

before = len(df)
df = df.dropna(subset=["Sales", "Profit", "Category"])
df["Discount"] = df["Discount"].fillna(0)
after = len(df)
print(f"Rows removed due to nulls: {before - after}")
print(f"Remaining rows           : {after}")

# ── 5. Remove duplicates ──────────────────────────────────────────────────────
before = len(df)
df = df.drop_duplicates(subset=["Order ID", "Product Name"])
print(f"\nDuplicates removed: {before - len(df)}")

# ── 6. Fix / validate numeric columns ────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 5: VALIDATING NUMERIC COLUMNS")
print("=" * 60)

# Clip negative quantities (data entry errors)
neg_qty = (df["Quantity"] <= 0).sum()
df = df[df["Quantity"] > 0]
print(f"Rows with invalid quantity removed: {neg_qty}")

# Round currency columns
df["Sales"]      = df["Sales"].round(2)
df["Profit"]     = df["Profit"].round(2)
df["Unit Price"] = df["Unit Price"].round(2)

# Derive Profit Margin %
df["Profit Margin %"] = ((df["Profit"] / df["Sales"]) * 100).round(2)

# Revenue = Sales (alias for clarity)
df["Revenue"] = df["Sales"]

print(f"Sales range     : ₹{df['Sales'].min():,.2f} – ₹{df['Sales'].max():,.2f}")
print(f"Profit range    : ₹{df['Profit'].min():,.2f} – ₹{df['Profit'].max():,.2f}")
print(f"Avg Margin      : {df['Profit Margin %'].mean():.2f}%")

# ── 7. Summary stats ──────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("CLEANED DATASET SUMMARY")
print("=" * 60)
print(f"Final shape: {df.shape}")
print(f"\nDescriptive stats:\n{df[['Sales','Profit','Quantity','Discount']].describe().round(2)}")

# ── 8. Save ───────────────────────────────────────────────────────────────────
df.to_csv(CLEANED_PATH, index=False)
print(f"\n✅ Cleaned data saved to: {CLEANED_PATH}")