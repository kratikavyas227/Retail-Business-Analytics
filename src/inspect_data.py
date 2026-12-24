
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

file_path = BASE_DIR / "data" / "Online Retail.xlsx"

print("=" * 50)
print("RETAIL BUSINESS ANALYTICS PROJECT")
print("=" * 50)

df = pd.read_excel(file_path)

print("\n1. FIRST FIVE ROWS")
print(df.head())

print("\n2. DATASET SHAPE")
print(df.shape)

print("\n3. COLUMN NAMES")
print(df.columns.tolist())

print("\n4. DATA TYPES")
print(df.dtypes)

print("\n5. MISSING VALUES")
print(df.isnull().sum())

print("\n6. DUPLICATE ROWS")
print(df.duplicated().sum())

print("\n7. BASIC STATISTICS")
print(df.describe())

print("\nDATASET INSPECTION COMPLETED")
