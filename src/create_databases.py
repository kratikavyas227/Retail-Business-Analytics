
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_PATH = BASE_DIR / "data" / "cleaned_sales.csv"
DB_PATH = BASE_DIR / "database" / "retail_analytics.db"

DB_PATH.parent.mkdir(exist_ok=True)

print("Loading cleaned sales data...")

df = pd.read_csv(CSV_PATH)

# Convert date to a consistent text format
df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"]
).dt.strftime("%Y-%m-%d %H:%M:%S")

# Replace pandas missing values with SQL NULL
df = df.astype(object).where(pd.notna(df), None)

connection = sqlite3.connect(DB_PATH)

df.to_sql(
    "retail_sales",
    connection,
    if_exists="replace",
    index=False,
    chunksize=10000
)

cursor = connection.cursor()

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_invoice
ON retail_sales(InvoiceNo)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_customer
ON retail_sales(CustomerID)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_invoice_date
ON retail_sales(InvoiceDate)
""")

connection.commit()

cursor.execute("SELECT COUNT(*) FROM retail_sales")
row_count = cursor.fetchone()[0]

print("\nDATABASE CREATED SUCCESSFULLY")
print("Database:", DB_PATH)
print("Rows inserted:", row_count)

connection.close()
