
import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "customer_transactions.csv"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("CUSTOMER SEGMENTATION USING RFM ANALYSIS")
print("=" * 60)

# Load customer transactions
df = pd.read_csv(DATA_PATH)

df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

# Remove records without CustomerID
df = df.dropna(subset=["CustomerID"])

# Calculate the date after the last transaction
analysis_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

# Calculate RFM metrics
rfm = df.groupby("CustomerID").agg(
    Recency=("InvoiceDate", lambda x: (analysis_date - x.max()).days),
    Frequency=("InvoiceNo", "nunique"),
    Monetary=("Revenue", "sum")
).reset_index()

# Round monetary values
rfm["Monetary"] = rfm["Monetary"].round(2)

# Create RFM scores from 1 to 5
# Higher recency score means more recent purchase.
rfm["R_Score"] = pd.qcut(
    rfm["Recency"].rank(method="first"),
    5,
    labels=[5, 4, 3, 2, 1]
).astype(int)

rfm["F_Score"] = pd.qcut(
    rfm["Frequency"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

rfm["M_Score"] = pd.qcut(
    rfm["Monetary"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

# Combined RFM score
rfm["RFM_Score"] = (
    rfm["R_Score"].astype(str) +
    rfm["F_Score"].astype(str) +
    rfm["M_Score"].astype(str)
)

# Assign customer segments
def segment_customer(row):

    if row["R_Score"] >= 4 and row["F_Score"] >= 4 and row["M_Score"] >= 4:
        return "Champions"

    elif row["R_Score"] >= 3 and row["F_Score"] >= 4:
        return "Loyal Customers"

    elif row["R_Score"] >= 4 and row["F_Score"] <= 2:
        return "Recent Customers"

    elif row["R_Score"] <= 2 and row["F_Score"] >= 3:
        return "At Risk"

    elif row["R_Score"] <= 2 and row["F_Score"] <= 2:
        return "Lost / Inactive"

    else:
        return "Potential Loyalists"

rfm["Segment"] = rfm.apply(segment_customer, axis=1)

# Sort customers by monetary value
rfm = rfm.sort_values("Monetary", ascending=False)

# Save customer-level RFM results
rfm.to_csv(OUTPUT_DIR / "customer_rfm_analysis.csv", index=False)

# Segment summary
segment_summary = rfm.groupby("Segment").agg(
    Customers=("CustomerID", "count"),
    AverageRecency=("Recency", "mean"),
    AverageFrequency=("Frequency", "mean"),
    TotalRevenue=("Monetary", "sum"),
    AverageSpending=("Monetary", "mean")
).reset_index()

segment_summary["RevenuePercentage"] = (
    segment_summary["TotalRevenue"] /
    segment_summary["TotalRevenue"].sum() * 100
).round(2)

segment_summary["AverageRecency"] = (
    segment_summary["AverageRecency"].round(2)
)

segment_summary["AverageFrequency"] = (
    segment_summary["AverageFrequency"].round(2)
)

segment_summary["AverageSpending"] = (
    segment_summary["AverageSpending"].round(2)
)

segment_summary["TotalRevenue"] = (
    segment_summary["TotalRevenue"].round(2)
)

segment_summary.to_csv(
    OUTPUT_DIR / "rfm_segment_summary.csv",
    index=False
)

print("\nRFM SUMMARY")
print("-" * 60)
print("Total customers:", len(rfm))
print("Analysis date:", analysis_date.date())

print("\nCUSTOMER SEGMENTS")
print(segment_summary.to_string(index=False))

print("\nTOP 10 CUSTOMERS")
print(
    rfm[
        ["CustomerID", "Recency", "Frequency",
         "Monetary", "RFM_Score", "Segment"]
    ].head(10).to_string(index=False)
)

print("\nRFM ANALYSIS COMPLETED SUCCESSFULLY")
print("Files saved in:", OUTPUT_DIR)
