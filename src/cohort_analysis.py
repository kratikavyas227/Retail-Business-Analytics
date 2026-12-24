
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "customer_transactions.csv"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

print("=" * 65)
print("CUSTOMER COHORT AND RETENTION ANALYSIS")
print("=" * 65)

# 1. Load data
df = pd.read_csv(DATA_PATH)

df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df = df.dropna(subset=["CustomerID"])

# 2. Create transaction month
df["InvoiceMonth"] = (
    df["InvoiceDate"].dt.to_period("M")
)

# 3. Find each customer's first purchase month
df["CohortMonth"] = (
    df.groupby("CustomerID")["InvoiceMonth"]
    .transform("min")
)

# 4. Calculate month number from first purchase
df["CohortIndex"] = (
    (df["InvoiceMonth"].dt.year - df["CohortMonth"].dt.year) * 12
    + (df["InvoiceMonth"].dt.month - df["CohortMonth"].dt.month)
    + 1
)

# 5. Count unique customers in each cohort and month
cohort_data = (
    df.groupby(["CohortMonth", "CohortIndex"])["CustomerID"]
    .nunique()
    .reset_index()
)

cohort_counts = cohort_data.pivot(
    index="CohortMonth",
    columns="CohortIndex",
    values="CustomerID"
)

# 6. Calculate retention percentages
cohort_sizes = cohort_counts.iloc[:, 0]

retention = cohort_counts.divide(
    cohort_sizes,
    axis=0
) * 100

retention = retention.round(2)

# 7. Save results
cohort_counts.to_csv(
    OUTPUT_DIR / "cohort_customer_counts.csv"
)

retention.to_csv(
    OUTPUT_DIR / "cohort_retention.csv"
)

# 8. Create retention heatmap
plt.figure(figsize=(14, 8))

sns.heatmap(
    retention,
    annot=True,
    fmt=".1f",
    cmap="YlGnBu",
    linewidths=0.5,
    vmin=0,
    vmax=100
)

plt.title("Customer Cohort Retention (%)")
plt.xlabel("Months Since First Purchase")
plt.ylabel("Customer Acquisition Cohort")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "cohort_retention_heatmap.png",
    dpi=300
)

plt.close()

# 9. Calculate overall first-month and second-month retention
first_month_customers = cohort_counts.iloc[:, 0].sum()

second_month_customers = (
    cohort_counts[2].sum()
    if 2 in cohort_counts.columns else 0
)

second_month_eligible = (
    cohort_counts[2].notna().sum()
    if 2 in cohort_counts.columns else 0
)

print("\nCOHORT CUSTOMER COUNTS")
print(cohort_counts.to_string())

print("\nCOHORT RETENTION (%)")
print(retention.to_string())

print("\nRETENTION SUMMARY")
print("Customers in first purchase cohorts:", first_month_customers)
print("Customers observed in second month:", second_month_customers)
print("Cohorts with an observed second month:", second_month_eligible)

print("\nFILES SAVED:")
print("cohort_customer_counts.csv")
print("cohort_retention.csv")
print("cohort_retention_heatmap.png")

print("\nCOHORT ANALYSIS COMPLETED SUCCESSFULLY")
