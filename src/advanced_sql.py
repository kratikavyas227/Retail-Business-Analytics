
import sqlite3
from pathlib import Path

# -----------------------------------------
# DATABASE CONNECTION
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "retail_analytics.db"

conn = sqlite3.connect(DB_PATH)

print("\nDATABASE CONNECTED SUCCESSFULLY")

# -----------------------------------------
# QUERY 1: TOP 10 CUSTOMERS
# -----------------------------------------

query1 = """
SELECT
    CustomerID,
    ROUND(SUM(Revenue), 2) AS TotalRevenue,
    COUNT(DISTINCT InvoiceNo) AS TotalOrders
FROM retail_sales
WHERE CustomerID IS NOT NULL
GROUP BY CustomerID
ORDER BY TotalRevenue DESC
LIMIT 10;
"""

print("\n1. TOP 10 CUSTOMERS")
print("--------------------------------")

print(conn.execute(query1).fetchall())

# -----------------------------------------
# QUERY 2: RANK PRODUCTS BY REVENUE
# -----------------------------------------

query2 = """
SELECT
    Description,
    ROUND(SUM(Revenue), 2) AS TotalRevenue,
    RANK() OVER (
        ORDER BY SUM(Revenue) DESC
    ) AS ProductRank
FROM retail_sales
GROUP BY Description
ORDER BY ProductRank
LIMIT 10;
"""

print("\n2. TOP PRODUCTS WITH RANK")
print("--------------------------------")

print(conn.execute(query2).fetchall())

# -----------------------------------------
# QUERY 3: MONTHLY REVENUE WITH LAG
# -----------------------------------------

query3 = """
WITH monthly_sales AS (
    SELECT
        strftime('%Y-%m', InvoiceDate) AS SalesMonth,
        SUM(Revenue) AS MonthlyRevenue
    FROM retail_sales
    GROUP BY strftime('%Y-%m', InvoiceDate)
)
SELECT
    SalesMonth,
    ROUND(MonthlyRevenue, 2) AS Revenue,
    ROUND(
        LAG(MonthlyRevenue) OVER (
            ORDER BY SalesMonth
        ), 2
    ) AS PreviousMonthRevenue
FROM monthly_sales
ORDER BY SalesMonth;
"""

print("\n3. MONTHLY REVENUE COMPARISON")
print("--------------------------------")

print(conn.execute(query3).fetchall())

# -----------------------------------------
# QUERY 4: REPEAT CUSTOMERS
# -----------------------------------------

query4 = """
SELECT
    CustomerID,
    COUNT(DISTINCT InvoiceNo) AS TotalOrders
FROM retail_sales
WHERE CustomerID IS NOT NULL
GROUP BY CustomerID
HAVING COUNT(DISTINCT InvoiceNo) > 1
ORDER BY TotalOrders DESC
LIMIT 20;
"""

print("\n4. REPEAT CUSTOMERS")
print("--------------------------------")

print(conn.execute(query4).fetchall())

# -----------------------------------------
# QUERY 5: CUSTOMER SEGMENTATION
# -----------------------------------------

query5 = """
WITH customer_sales AS (
    SELECT
        CustomerID,
        SUM(Revenue) AS TotalRevenue
    FROM retail_sales
    WHERE CustomerID IS NOT NULL
    GROUP BY CustomerID
)
SELECT
    CustomerID,
    ROUND(TotalRevenue, 2) AS TotalRevenue,
    CASE
        WHEN TotalRevenue >= 5000 THEN 'High Value'
        WHEN TotalRevenue >= 1000 THEN 'Medium Value'
        ELSE 'Low Value'
    END AS CustomerSegment
FROM customer_sales
ORDER BY TotalRevenue DESC
LIMIT 30;
"""

print("\n5. CUSTOMER SEGMENTATION")
print("--------------------------------")

print(conn.execute(query5).fetchall())

# -----------------------------------------
# QUERY 6: COUNTRY REVENUE CONTRIBUTION
# -----------------------------------------

query6 = """
WITH country_sales AS (
    SELECT
        Country,
        SUM(Revenue) AS TotalRevenue
    FROM retail_sales
    GROUP BY Country
)
SELECT
    Country,
    ROUND(TotalRevenue, 2) AS Revenue,
    ROUND(
        TotalRevenue * 100.0 /
        SUM(TotalRevenue) OVER (), 2
    ) AS RevenueContributionPercent
FROM country_sales
ORDER BY TotalRevenue DESC
LIMIT 10;
"""

print("\n6. COUNTRY REVENUE CONTRIBUTION")
print("--------------------------------")

print(conn.execute(query6).fetchall())

# -----------------------------------------
# CLOSE CONNECTION
# -----------------------------------------

conn.close()

print("\nADVANCED SQL ANALYSIS COMPLETED")
