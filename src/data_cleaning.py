
import pandas as pd
import numpy as np
from pathlib import Path

# ----------------------------------------
# 1. PROJECT PATHS
# ----------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_PATH = BASE_DIR / "data" / "Online Retail.xlsx"

OUTPUT_DIR = BASE_DIR / "data"

OUTPUT_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("RETAIL DATA CLEANING")
print("=" * 60)

# ----------------------------------------
# 2. LOAD RAW DATA
# ----------------------------------------

df = pd.read_excel(RAW_PATH)

print("\nOriginal dataset shape:", df.shape)

# Preserve raw data by never overwriting the original file.

# ----------------------------------------
# 3. STANDARDIZE COLUMN NAMES
# ----------------------------------------

df.columns = (
    df.columns
    .str.strip()
    .str.replace(" ", "", regex=False)
)

print("\nColumn names:")
print(df.columns.tolist())

# ----------------------------------------
# 4. REMOVE EXACT DUPLICATES
# ----------------------------------------

duplicates = df.duplicated().sum()

print("\nDuplicate records:", duplicates)

df = df.drop_duplicates().copy()

print("After removing duplicates:", df.shape)

# ----------------------------------------
# 5. CONVERT DATA TYPES
# ----------------------------------------

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

df["Quantity"] = pd.to_numeric(
    df["Quantity"],
    errors="coerce"
)

df["UnitPrice"] = pd.to_numeric(
    df["UnitPrice"],
    errors="coerce"
)

df["CustomerID"] = pd.to_numeric(
    df["CustomerID"],
    errors="coerce"
)

# ----------------------------------------
# 6. HANDLE MISSING VALUES
# ----------------------------------------

print("\nMissing values before cleaning:")
print(df.isnull().sum())

# Date is essential for time-based analysis.
df = df.dropna(subset=["InvoiceDate"])

# Description is essential for product-level analysis.
df["Description"] = df["Description"].astype("string").str.strip()

# CustomerID is intentionally not required here.
# Anonymous transactions remain useful for overall sales analysis.

# ----------------------------------------
# 7. STANDARDIZE TEXT
# ----------------------------------------

df["Country"] = (
    df["Country"]
    .astype("string")
    .str.strip()
)

df["Description"] = (
    df["Description"]
    .str.replace(r"\s+", " ", regex=True)
)

# ----------------------------------------
# 8. IDENTIFY CANCELLED INVOICES
# ----------------------------------------

df["InvoiceNo"] = df["InvoiceNo"].astype(str).str.strip()

df["IsCancelled"] = (
    df["InvoiceNo"].str.upper().str.startswith("C")
)

cancelled_count = df["IsCancelled"].sum()

print("\nCancelled invoice records:", cancelled_count)

# Keep cancellation records in a separate dataset.
cancelled_df = df[df["IsCancelled"]].copy()

# Completed transaction candidates.
sales_df = df[~df["IsCancelled"]].copy()

# ----------------------------------------
# 9. IDENTIFY INVALID TRANSACTIONS
# ----------------------------------------

invalid_quantity = sales_df["Quantity"] <= 0
invalid_price = sales_df["UnitPrice"] <= 0

invalid_count = (invalid_quantity | invalid_price).sum()

print("\nInvalid sales candidates:", invalid_count)

# Preserve invalid records for investigation.
invalid_df = sales_df[
    invalid_quantity | invalid_price
].copy()

# Positive quantity and positive unit price.
sales_df = sales_df[
    (~invalid_quantity) & (~invalid_price)
].copy()

# ----------------------------------------
# 10. CREATE REVENUE COLUMN
# ----------------------------------------

sales_df["Revenue"] = (
    sales_df["Quantity"] * sales_df["UnitPrice"]
)

# ----------------------------------------
# 11. CREATE TIME FEATURES
# ----------------------------------------

sales_df["Year"] = sales_df["InvoiceDate"].dt.year

sales_df["Month"] = sales_df["InvoiceDate"].dt.month

sales_df["MonthName"] = sales_df["InvoiceDate"].dt.strftime("%B")

sales_df["Day"] = sales_df["InvoiceDate"].dt.day

sales_df["Hour"] = sales_df["InvoiceDate"].dt.hour

sales_df["Weekday"] = sales_df["InvoiceDate"].dt.day_name()

# ----------------------------------------
# 12. CUSTOMER DATASET
# ----------------------------------------

customer_df = sales_df[
    sales_df["CustomerID"].notna()
].copy()

# ----------------------------------------
# 13. SAVE CLEANED DATASETS
# ----------------------------------------

sales_path = OUTPUT_DIR / "cleaned_sales.csv"

customer_path = OUTPUT_DIR / "customer_transactions.csv"

cancelled_path = OUTPUT_DIR / "cancelled_transactions.csv"

invalid_path = OUTPUT_DIR / "invalid_transactions.csv"

sales_df.to_csv(sales_path, index=False)

customer_df.to_csv(customer_path, index=False)

cancelled_df.to_csv(cancelled_path, index=False)

invalid_df.to_csv(invalid_path, index=False)

# ----------------------------------------
# 14. FINAL REPORT
# ----------------------------------------

print("\n" + "=" * 60)
print("CLEANING SUMMARY")
print("=" * 60)

print("Raw records:", len(pd.read_excel(RAW_PATH)))
print("Clean sales records:", len(sales_df))
print("Customer-linked records:", len(customer_df))
print("Cancelled records:", len(cancelled_df))
print("Invalid sales records:", len(invalid_df))

print("\nMissing values in cleaned sales:")
print(sales_df.isnull().sum())

print("\nTotal sales revenue:")
print(round(sales_df["Revenue"].sum(), 2))

print("\nUnique invoices:")
print(sales_df["InvoiceNo"].nunique())

print("\nUnique customers:")
print(customer_df["CustomerID"].nunique())

print("\nFiles saved successfully:")
print(sales_path)
print(customer_path)
print(cancelled_path)
print(invalid_path)

print("\nDAY 2 CLEANING COMPLETED")
