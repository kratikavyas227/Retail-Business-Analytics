
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

# -------------------------------------
# 1. PROJECT PATHS
# -------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "cleaned_sales.csv"

OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

sns.set_theme(style="whitegrid")

print("=" * 60)
print("RETAIL BUSINESS EXPLORATORY DATA ANALYSIS")
print("=" * 60)

# -------------------------------------
# 2. LOAD DATA
# -------------------------------------

df = pd.read_csv(DATA_PATH)

df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

print("\nDataset shape:", df.shape)

# -------------------------------------
# 3. BUSINESS KPI ANALYSIS
# -------------------------------------

total_revenue = df["Revenue"].sum()

total_orders = df["InvoiceNo"].nunique()

total_customers = df["CustomerID"].nunique()

total_products = df["StockCode"].nunique()

average_order_value = total_revenue / total_orders

print("\nBUSINESS KPIs")
print("-" * 40)

print("Total Revenue:", round(total_revenue, 2))
print("Total Orders:", total_orders)
print("Total Customers:", total_customers)
print("Unique Products:", total_products)
print("Average Order Value:", round(average_order_value, 2))

# -------------------------------------
# 4. MONTHLY REVENUE ANALYSIS
# -------------------------------------

df["YearMonth"] = df["InvoiceDate"].dt.to_period("M").astype(str)

monthly_sales = (
    df.groupby("YearMonth")["Revenue"]
    .sum()
    .sort_index()
)

print("\nMONTHLY REVENUE")
print(monthly_sales)

best_month = monthly_sales.idxmax()

print("\nHighest revenue month:", best_month)

plt.figure(figsize=(12, 6))

monthly_sales.plot(
    marker="o",
    linewidth=2
)

plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue (£)")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "monthly_revenue.png",
    dpi=300
)

plt.close()

# -------------------------------------
# 5. TOP 10 PRODUCTS BY REVENUE
# -------------------------------------

top_products = (
    df.groupby("Description")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print("\nTOP 10 PRODUCTS BY REVENUE")
print(top_products)

plt.figure(figsize=(12, 7))

top_products.sort_values().plot(
    kind="barh"
)

plt.title("Top 10 Products by Revenue")
plt.xlabel("Revenue (£)")
plt.ylabel("Product")

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "top_products.png",
    dpi=300
)

plt.close()

# -------------------------------------
# 6. TOP 10 COUNTRIES BY REVENUE
# -------------------------------------

country_sales = (
    df.groupby("Country")["Revenue"]
    .sum()
    .sort_values(ascending=False)
)

top_countries = country_sales.head(10)

print("\nTOP 10 COUNTRIES BY REVENUE")
print(top_countries)

plt.figure(figsize=(12, 7))

top_countries.sort_values().plot(
    kind="barh"
)

plt.title("Top 10 Countries by Revenue")
plt.xlabel("Revenue (£)")
plt.ylabel("Country")

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "top_countries.png",
    dpi=300
)

plt.close()

# -------------------------------------
# 7. DAILY SALES ANALYSIS
# -------------------------------------

df["Weekday"] = df["InvoiceDate"].dt.day_name()

weekday_order = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]

weekday_sales = (
    df.groupby("Weekday")["Revenue"]
    .sum()
    .reindex(weekday_order)
)

print("\nREVENUE BY WEEKDAY")
print(weekday_sales)

plt.figure(figsize=(10, 5))

weekday_sales.plot(kind="bar")

plt.title("Revenue by Day of Week")
plt.xlabel("Weekday")
plt.ylabel("Revenue (£)")
plt.xticks(rotation=30)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "weekday_sales.png",
    dpi=300
)

plt.close()

# -------------------------------------
# 8. CUSTOMER REVENUE ANALYSIS
# -------------------------------------

customer_sales = (
    df.dropna(subset=["CustomerID"])
    .groupby("CustomerID")
    .agg(
        TotalRevenue=("Revenue", "sum"),
        TotalOrders=("InvoiceNo", "nunique"),
        TotalQuantity=("Quantity", "sum")
    )
    .sort_values("TotalRevenue", ascending=False)
)

print("\nTOP 10 CUSTOMERS")
print(customer_sales.head(10))

customer_sales.head(10).to_csv(
    OUTPUT_DIR / "top_customers.csv"
)

# -------------------------------------
# 9. ORDER VALUE DISTRIBUTION
# -------------------------------------

order_sales = (
    df.groupby("InvoiceNo")["Revenue"]
    .sum()
)

plt.figure(figsize=(10, 6))

sns.histplot(
    order_sales,
    bins=50,
    kde=True
)

plt.title("Order Value Distribution")
plt.xlabel("Order Value (£)")
plt.ylabel("Number of Orders")

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "order_value_distribution.png",
    dpi=300
)

plt.close()

# -------------------------------------
# 10. QUANTITY VS REVENUE
# -------------------------------------

sample_df = df.sample(
    n=min(5000, len(df)),
    random_state=42
)

plt.figure(figsize=(10, 6))

sns.scatterplot(
    data=sample_df,
    x="Quantity",
    y="Revenue",
    alpha=0.4
)

plt.title("Quantity vs Revenue")
plt.xlabel("Quantity")
plt.ylabel("Revenue (£)")

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "quantity_vs_revenue.png",
    dpi=300
)

plt.close()

# -------------------------------------
# 11. PRODUCT PERFORMANCE
# -------------------------------------

product_analysis = (
    df.groupby("Description")
    .agg(
        UnitsSold=("Quantity", "sum"),
        Revenue=("Revenue", "sum"),
        Orders=("InvoiceNo", "nunique")
    )
    .sort_values("Revenue", ascending=False)
)

product_analysis.to_csv(
    OUTPUT_DIR / "product_analysis.csv"
)

# -------------------------------------
# 12. SAVE SUMMARY
# -------------------------------------

summary = pd.DataFrame({
    "Metric": [
        "Total Revenue",
        "Total Orders",
        "Total Customers",
        "Unique Products",
        "Average Order Value",
        "Highest Revenue Month"
    ],
    "Value": [
        total_revenue,
        total_orders,
        total_customers,
        total_products,
        average_order_value,
        best_month
    ]
})

summary.to_csv(
    OUTPUT_DIR / "business_kpi_summary.csv",
    index=False
)

print("\nEDA COMPLETED SUCCESSFULLY")

print("\nCharts and reports saved in:")
print(OUTPUT_DIR)

print("\nDAY 3 COMPLETED")
