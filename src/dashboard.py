
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# -------------------------------------------------
# PAGE CONFIGURATION
# -------------------------------------------------

st.set_page_config(
    page_title="Retail Business Intelligence",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

SALES_PATH = DATA_DIR / "cleaned_sales.csv"
RFM_PATH = OUTPUT_DIR / "customer_rfm_analysis.csv"
COHORT_PATH = OUTPUT_DIR / "cohort_retention.csv"

# -------------------------------------------------
# LOAD DATA
# -------------------------------------------------

@st.cache_data
def load_data():
    sales = pd.read_csv(SALES_PATH)
    sales["InvoiceDate"] = pd.to_datetime(sales["InvoiceDate"])

    rfm = pd.read_csv(RFM_PATH)
    cohort = pd.read_csv(COHORT_PATH, index_col=0)

    return sales, rfm, cohort

try:
    df, rfm, cohort = load_data()
except FileNotFoundError as error:
    st.error(f"Required file is missing: {error}")
    st.info(
        "Run the Day 2, Day 5 and Day 6 scripts before starting the dashboard."
    )
    st.stop()

# -------------------------------------------------
# SIDEBAR FILTERS
# -------------------------------------------------

st.sidebar.title("Dashboard Filters")

countries = sorted(df["Country"].dropna().unique())

selected_countries = st.sidebar.multiselect(
    "Select Countries",
    options=countries,
    default=countries
)

min_date = df["InvoiceDate"].min().date()
max_date = df["InvoiceDate"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) != 2:
    st.warning("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = date_range

if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()

# -------------------------------------------------
# FILTER SALES DATA
# -------------------------------------------------

filtered_df = df[
    (df["Country"].isin(selected_countries)) &
    (df["InvoiceDate"].dt.date >= start_date) &
    (df["InvoiceDate"].dt.date <= end_date)
].copy()

# -------------------------------------------------
# DASHBOARD TITLE
# -------------------------------------------------

st.title("📊 Retail Business Intelligence Dashboard")

st.caption(
    "An interactive business analytics platform built using "
    "Python, Pandas, SQL and Streamlit."
)

st.divider()

if filtered_df.empty:
    st.warning("No sales records match your selected filters.")
    st.stop()

# -------------------------------------------------
# KPI CALCULATIONS
# -------------------------------------------------

total_revenue = filtered_df["Revenue"].sum()

total_orders = filtered_df["InvoiceNo"].nunique()

total_customers = filtered_df["CustomerID"].nunique()

total_products = filtered_df["StockCode"].nunique()

average_order_value = (
    total_revenue / total_orders if total_orders else 0
)

# -------------------------------------------------
# KPI CARDS
# -------------------------------------------------

st.subheader("Business Performance")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Revenue", f"£{total_revenue:,.2f}")
c2.metric("Total Orders", f"{total_orders:,}")
c3.metric("Customers", f"{total_customers:,}")
c4.metric("Products", f"{total_products:,}")
c5.metric("Average Order Value", f"£{average_order_value:,.2f}")

st.divider()

# -------------------------------------------------
# MONTHLY REVENUE
# -------------------------------------------------

st.subheader("Monthly Revenue Trend")

filtered_df["YearMonth"] = (
    filtered_df["InvoiceDate"].dt.to_period("M").astype(str)
)

monthly = (
    filtered_df.groupby("YearMonth")["Revenue"]
    .sum()
    .reset_index()
)

fig_monthly = px.line(
    monthly,
    x="YearMonth",
    y="Revenue",
    markers=True,
    title="Revenue by Month"
)

st.plotly_chart(fig_monthly, use_container_width=True)

# -------------------------------------------------
# PRODUCT AND COUNTRY ANALYSIS
# -------------------------------------------------

left, right = st.columns(2)

with left:
    st.subheader("Top 10 Products")

    products = (
        filtered_df.groupby("Description")["Revenue"]
        .sum()
        .nlargest(10)
        .reset_index()
        .sort_values("Revenue")
    )

    fig_products = px.bar(
        products,
        x="Revenue",
        y="Description",
        orientation="h",
        title="Top Products by Revenue"
    )

    st.plotly_chart(fig_products, use_container_width=True)

with right:
    st.subheader("Revenue by Country")

    country_sales = (
        filtered_df.groupby("Country")["Revenue"]
        .sum()
        .nlargest(10)
        .reset_index()
    )

    fig_country = px.bar(
        country_sales,
        x="Country",
        y="Revenue",
        title="Top 10 Countries by Revenue"
    )

    st.plotly_chart(fig_country, use_container_width=True)

st.divider()

# -------------------------------------------------
# CUSTOMER SEGMENTATION
# -------------------------------------------------

st.subheader("Customer Segmentation — RFM Analysis")

segment_summary = (
    rfm.groupby("Segment")
    .agg(
        Customers=("CustomerID", "count"),
        Revenue=("Monetary", "sum")
    )
    .reset_index()
)

segment_summary["Revenue"] = segment_summary["Revenue"].round(2)

left, right = st.columns(2)

with left:
    fig_segment = px.bar(
        segment_summary,
        x="Segment",
        y="Customers",
        color="Segment",
        title="Customers by Segment"
    )

    st.plotly_chart(fig_segment, use_container_width=True)

with right:
    fig_segment_revenue = px.pie(
        segment_summary,
        names="Segment",
        values="Revenue",
        title="Revenue Contribution by Segment"
    )

    st.plotly_chart(fig_segment_revenue, use_container_width=True)

st.dataframe(
    segment_summary,
    use_container_width=True,
    hide_index=True
)

st.divider()

# -------------------------------------------------
# COHORT RETENTION
# -------------------------------------------------

st.subheader("Customer Cohort Retention")

cohort_display = cohort.copy()

cohort_display.index = cohort_display.index.astype(str)
cohort_display.columns = [
    str(column) for column in cohort_display.columns
]

st.dataframe(
    cohort_display.style.format("{:.1f}%"),
    use_container_width=True
)

st.caption(
    "Blank cells represent months that cannot be observed "
    "within the dataset period."
)

st.divider()

# -------------------------------------------------
# CUSTOMER TABLE
# -------------------------------------------------

st.subheader("Top Customers")

top_customers = (
    filtered_df.dropna(subset=["CustomerID"])
    .groupby("CustomerID")
    .agg(
        TotalRevenue=("Revenue", "sum"),
        TotalOrders=("InvoiceNo", "nunique"),
        TotalQuantity=("Quantity", "sum")
    )
    .sort_values("TotalRevenue", ascending=False)
    .head(20)
    .reset_index()
)

st.dataframe(
    top_customers,
    use_container_width=True,
    hide_index=True
)

# -------------------------------------------------
# DOWNLOAD FILTERED DATA
# -------------------------------------------------

st.subheader("Download Reports")

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Sales CSV",
    data=csv_data,
    file_name="filtered_retail_sales.csv",
    mime="text/csv"
)

# -------------------------------------------------
# BUSINESS INSIGHTS
# -------------------------------------------------

st.subheader("Business Insights")

best_country = (
    filtered_df.groupby("Country")["Revenue"].sum().idxmax()
)

best_month = monthly.loc[
    monthly["Revenue"].idxmax(), "YearMonth"
]

st.write(f"- Highest revenue country in the selected data: **{best_country}**")
st.write(f"- Highest revenue month in the selected data: **{best_month}**")
st.write(f"- Average order value: **£{average_order_value:,.2f}**")

st.caption(
    "Project developed for Data Analyst placement preparation."
)
