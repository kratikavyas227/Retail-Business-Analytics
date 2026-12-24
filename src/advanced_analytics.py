
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "cleaned_sales.csv"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

df = pd.read_csv(
    DATA_PATH,
    dtype={"InvoiceNo": "string"},
    low_memory=False
)

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

df["Revenue"] = pd.to_numeric(
    df["Revenue"],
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

df = df.dropna(
    subset=["InvoiceDate", "Revenue"]
)

print("\nDATA LOADED SUCCESSFULLY")
print("Rows:", len(df))

# --------------------------------------------------
# 3. MONTH-OVER-MONTH REVENUE GROWTH
# --------------------------------------------------

df["MonthPeriod"] = (
    df["InvoiceDate"].dt.to_period("M")
)

monthly = (
    df.groupby("MonthPeriod")["Revenue"]
    .sum()
    .reset_index()
)

monthly["MoM_Growth_Percent"] = (
    monthly["Revenue"].pct_change() * 100
)

monthly["MonthPeriod"] = (
    monthly["MonthPeriod"].astype(str)
)

monthly["MoM_Growth_Percent"] = (
    monthly["MoM_Growth_Percent"].round(2)
)

monthly.to_csv(
    OUTPUT_DIR / "monthly_growth_analysis.csv",
    index=False
)

print("\nMONTHLY REVENUE AND GROWTH")
print(monthly.tail(12).to_string(index=False))

# Monthly revenue chart

plt.figure(figsize=(12, 6))

plt.plot(
    monthly["MonthPeriod"],
    monthly["Revenue"],
    marker="o"
)

plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "advanced_monthly_revenue.png"
)

plt.close()

# --------------------------------------------------
# 4. PRODUCT PERFORMANCE ANALYSIS
# --------------------------------------------------

product = (
    df.groupby(["StockCode", "Description"], dropna=False)
    .agg(
        TotalRevenue=("Revenue", "sum"),
        TotalQuantity=("Quantity", "sum"),
        TotalOrders=("InvoiceNo", "nunique"),
        AverageUnitPrice=("UnitPrice", "mean")
    )
    .reset_index()
)

product = product.sort_values(
    "TotalRevenue",
    ascending=False
)

product["AverageUnitPrice"] = (
    product["AverageUnitPrice"].round(2)
)

product.to_csv(
    OUTPUT_DIR / "advanced_product_analysis.csv",
    index=False
)

print("\nTOP 10 PRODUCTS")
print(product.head(10).to_string(index=False))

# --------------------------------------------------
# 5. PARETO ANALYSIS
# --------------------------------------------------

pareto = product[
    product["TotalRevenue"] > 0
].copy()

total_revenue = pareto["TotalRevenue"].sum()

pareto["RevenueContributionPercent"] = (
    pareto["TotalRevenue"] / total_revenue * 100
)

pareto["CumulativeContributionPercent"] = (
    pareto["RevenueContributionPercent"].cumsum()
)

pareto["RevenueContributionPercent"] = (
    pareto["RevenueContributionPercent"].round(2)
)

pareto["CumulativeContributionPercent"] = (
    pareto["CumulativeContributionPercent"].round(2)
)

pareto.to_csv(
    OUTPUT_DIR / "pareto_product_analysis.csv",
    index=False
)

products_for_80_percent = (
    pareto["CumulativeContributionPercent"] <= 80
).sum()

print("\nPARETO ANALYSIS")
print("Total products:", len(pareto))
print("Products contributing up to 80% revenue:",
      products_for_80_percent)

# Pareto chart

top_pareto = pareto.head(20)

fig, ax1 = plt.subplots(figsize=(12, 6))

ax1.bar(
    range(len(top_pareto)),
    top_pareto["TotalRevenue"]
)

ax1.set_xlabel("Products")
ax1.set_ylabel("Revenue")
ax1.set_title("Pareto Analysis - Top 20 Products")

ax2 = ax1.twinx()

ax2.plot(
    range(len(top_pareto)),
    top_pareto["CumulativeContributionPercent"],
    marker="o"
)

ax2.set_ylabel("Cumulative Revenue Contribution (%)")
ax2.axhline(y=80, linestyle="--")

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "pareto_analysis.png"
)

plt.close()

# --------------------------------------------------
# 6. COUNTRY PERFORMANCE
# --------------------------------------------------

country = (
    df.groupby("Country")
    .agg(
        TotalRevenue=("Revenue", "sum"),
        TotalOrders=("InvoiceNo", "nunique"),
        TotalQuantity=("Quantity", "sum")
    )
    .reset_index()
    .sort_values("TotalRevenue", ascending=False)
)

country.to_csv(
    OUTPUT_DIR / "advanced_country_analysis.csv",
    index=False
)

print("\nTOP 10 COUNTRIES")
print(country.head(10).to_string(index=False))

# --------------------------------------------------
# 7. BUSINESS KPI SUMMARY
# --------------------------------------------------

best_month = monthly.loc[
    monthly["Revenue"].idxmax()
]

best_product = product.iloc[0]

best_country = country.iloc[0]

print("\nBUSINESS KPI SUMMARY")
print("----------------------------")

print("Total Revenue:", round(df["Revenue"].sum(), 2))

print("Total Orders:", df["InvoiceNo"].nunique())

print("Unique Customers:", df["CustomerID"].nunique())

print("Best Revenue Month:", best_month["MonthPeriod"])

print("Best Product:", best_product["Description"])

print("Best Country:", best_country["Country"])

print("\nDAY 8 ANALYSIS COMPLETED")
print("Check the outputs folder for your files.")
