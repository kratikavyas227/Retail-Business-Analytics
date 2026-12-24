# Retail Business Analytics Intelligence Platform

## Project Overview
An end-to-end retail analytics project that transforms raw online retail transaction data into actionable business insights using Python, Pandas, SQL, and Streamlit.

## Objectives
- Analyse retail sales and revenue trends.
- Identify top-performing products and countries.
- Understand customer purchasing behaviour.
- Perform RFM customer segmentation.
- Analyse customer cohort retention.
- Build an interactive business intelligence dashboard.

## Technology Stack
- Python
- Pandas and NumPy
- Matplotlib
- SQLite and SQL
- Streamlit

## Project Structure
```text
Retail_Business_Analytics/
├── data/
├── database/
├── dashboards/
├── outputs/
├── reports/
├── src/
├── .gitignore
└── README.md
```

## Analytics Modules
1. Data inspection and cleaning
2. Exploratory Data Analysis
3. SQL business analytics
4. RFM customer segmentation
5. Cohort retention analysis
6. Interactive Streamlit dashboard
7. Advanced business analytics
8. Pareto product analysis
9. Python and SQL integration

## How to Run

Install dependencies:

```bash
pip install pandas numpy matplotlib openpyxl streamlit
```

Run the analytics modules from the project root:

```bash
python src/data_cleaning.py
python src/eda.py
python src/create_database.py
python src/sql_analysis.py
python src/rfm_analysis.py
python src/cohort_analysis.py
python src/advanced_analytics.py
python src/advanced_sql.py
python src/sql_python_integration.py
```

Run the dashboard:

```bash
streamlit run src/dashboard.py
```

## Dataset
UCI Online Retail dataset.

The dataset contains transaction records from an online retail business. Place the downloaded `Online Retail.xlsx` file inside the `data/` folder before running the pipeline.

## Key Business Questions
- Which products generate the highest revenue?
- Which countries contribute most to sales?
- How frequently do customers return?
- Which customer segments are most valuable?
- How does monthly revenue change?
- Which products contribute most to total revenue?

## Author
M.Tech Computational Materials Engineering Student  
IIT Roorkee

## Note
This project is intended for educational and portfolio purposes. All findings should be interpreted based on the dataset and analysis performed.