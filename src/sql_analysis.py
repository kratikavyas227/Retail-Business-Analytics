
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "retail_analytics.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

def run_query(title, query):
    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)

    cursor.execute(query)

    columns = [description[0] for description in cursor.description]
    print(" | ".join(columns))

    for row in cursor.fetchmany(15):
        print(row)


# 1. Total revenue
run_query(
    "1. TOTAL REVENUE",
    """
    SELECT ROUND(SUM(Revenue), 2) AS TotalRevenue
    FROM retail_sales;
    """
)

# 2. Total orders
run_query(
    "2. TOTAL ORDERS",
    """
    SELECT COUNT(DISTINCT InvoiceNo) AS TotalOrders
    FROM retail_sales;
    """
)

# 3. Total unique customers
run_query(
    "3. TOTAL CUSTOMERS",
    """
    SELECT COUNT(DISTINCT CustomerID) AS TotalCustomers
    FROM retail_sales
    WHERE CustomerID IS NOT NULL;
    """
)

# 4. Average order value
run_query(
    "4. AVERAGE ORDER VALUE",
    """
    SELECT ROUND(
        SUM(Revenue) / COUNT(DISTINCT InvoiceNo), 2
    ) AS AverageOrderValue
    FROM retail_sales;
    """
)

# 5. Revenue by country
run_query(
    "5. REVENUE BY COUNTRY",
    """
    SELECT Country, ROUND(SUM(Revenue), 2) AS Revenue
    FROM retail_sales
    GROUP BY Country
    ORDER BY Revenue DESC;
    """
)

# 6. Top 10 products
run_query(
    "6. TOP 10 PRODUCTS",
    """
    SELECT Description,
           ROUND(SUM(Revenue), 2) AS Revenue
    FROM retail_sales
    GROUP BY Description
    ORDER BY Revenue DESC
    LIMIT 10;
    """
)

# 7. Monthly revenue
run_query(
    "7. MONTHLY REVENUE",
    """
    SELECT SUBSTR(InvoiceDate, 1, 7) AS Month,
           ROUND(SUM(Revenue), 2) AS Revenue
    FROM retail_sales
    GROUP BY Month
    ORDER BY Month;
    """
)

# 8. Customers with more than 5 orders
run_query(
    "8. REPEAT CUSTOMERS",
    """
    SELECT CustomerID,
           COUNT(DISTINCT InvoiceNo) AS TotalOrders
    FROM retail_sales
    WHERE CustomerID IS NOT NULL
    GROUP BY CustomerID
    HAVING COUNT(DISTINCT InvoiceNo) > 5
    ORDER BY TotalOrders DESC;
    """
)

# 9. Top 10 customers by revenue
run_query(
    "9. TOP CUSTOMERS",
    """
    SELECT CustomerID,
           ROUND(SUM(Revenue), 2) AS TotalRevenue
    FROM retail_sales
    WHERE CustomerID IS NOT NULL
    GROUP BY CustomerID
    ORDER BY TotalRevenue DESC
    LIMIT 10;
    """
)

# 10. Revenue category using CASE
run_query(
    "10. ORDER VALUE CATEGORIES",
    """
    SELECT
        CASE
            WHEN OrderRevenue < 100 THEN 'Low'
            WHEN OrderRevenue < 500 THEN 'Medium'
            ELSE 'High'
        END AS OrderCategory,
        COUNT(*) AS NumberOfOrders
    FROM (
        SELECT InvoiceNo, SUM(Revenue) AS OrderRevenue
        FROM retail_sales
        GROUP BY InvoiceNo
    )
    GROUP BY OrderCategory;
    """
)

# 11. Customers with revenue above 10,000
run_query(
    "11. HIGH VALUE CUSTOMERS",
    """
    SELECT CustomerID,
           ROUND(SUM(Revenue), 2) AS Revenue
    FROM retail_sales
    WHERE CustomerID IS NOT NULL
    GROUP BY CustomerID
    HAVING SUM(Revenue) > 10000
    ORDER BY Revenue DESC;
    """
)

# 12. Product ranking using RANK
run_query(
    "12. PRODUCT RANKING",
    """
    SELECT Product, Revenue,
           RANK() OVER (ORDER BY Revenue DESC) AS ProductRank
    FROM (
        SELECT Description AS Product,
               ROUND(SUM(Revenue), 2) AS Revenue
        FROM retail_sales
        GROUP BY Description
    )
    LIMIT 15;
    """
)

# 13. Month-on-month revenue using LAG
run_query(
    "13. MONTHLY REVENUE GROWTH",
    """
    WITH monthly AS (
        SELECT SUBSTR(InvoiceDate, 1, 7) AS Month,
               SUM(Revenue) AS Revenue
        FROM retail_sales
        GROUP BY Month
    )
    SELECT Month,
           ROUND(Revenue, 2) AS Revenue,
           ROUND(
               LAG(Revenue) OVER (ORDER BY Month), 2
           ) AS PreviousMonthRevenue
    FROM monthly
    ORDER BY Month;
    """
)

# 14. Revenue contribution by country
run_query(
    "14. COUNTRY REVENUE CONTRIBUTION",
    """
    SELECT Country,
           ROUND(SUM(Revenue), 2) AS Revenue,
           ROUND(
               100.0 * SUM(Revenue) /
               (SELECT SUM(Revenue) FROM retail_sales),
               2
           ) AS RevenuePercentage
    FROM retail_sales
    GROUP BY Country
    ORDER BY Revenue DESC;
    """
)

# 15. Customers with multiple orders
run_query(
    "15. CUSTOMER RETENTION CANDIDATES",
    """
    SELECT
        COUNT(*) AS CustomersWithMultipleOrders
    FROM (
        SELECT CustomerID
        FROM retail_sales
        WHERE CustomerID IS NOT NULL
        GROUP BY CustomerID
        HAVING COUNT(DISTINCT InvoiceNo) > 1
    );
    """
)

connection.close()
print("\nDAY 4 SQL ANALYSIS COMPLETED")
