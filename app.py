import streamlit as st

from config import PROCESSED_DIR
from src.data_cleaning import clean_dataset

REQUIRED_PROCESSED_FILES = [
    "orders_clean.csv",
    "delivered_orders.csv",
    "refunds.csv",
    "cancelled_orders.csv",
    "test_orders.csv",
    "customers_clean.csv",
    "stores_clean.csv",
    "riders_clean.csv",
    "experiment_clean.csv",
    "rider_costs_clean.csv",
    "cleaning_report.json",
]

missing_files = [
    name for name in REQUIRED_PROCESSED_FILES
    if not (PROCESSED_DIR / name).exists()
]

if missing_files:
    with st.spinner("Preparing and validating NIGHTOWL datasets..."):
        try:
            clean_dataset()
        except Exception as exc:
            st.error("Dataset preparation failed. Check the application logs.")
            raise exc

    still_missing = [
        name for name in REQUIRED_PROCESSED_FILES
        if not (PROCESSED_DIR / name).exists()
    ]
    if still_missing:
        st.error(f"Dataset preparation incomplete: {still_missing}")
        st.stop()


st.set_page_config(page_title="NIGHTOWL | Business Intelligence", page_icon="◒", layout="wide", initial_sidebar_state="expanded")

pages = {
    "Performance": [
        st.Page("pages/01_Executive_Overview.py", title="Executive Overview", default=True),
        st.Page("pages/02_Night_vs_Day.py", title="Night vs Day"),
        st.Page("pages/03_City_Performance.py", title="City Performance"),
        st.Page("pages/04_Unit_Economics.py", title="Unit Economics"),
    ],
    "Customers & Decisions": [
        st.Page("pages/05_Experiment_Analysis.py", title="Experiment Analysis"),
        st.Page("pages/06_Customer_Insights.py", title="Customer Insights"),
        st.Page("pages/07_Forecast.py", title="Forecast & Scenarios"),
        st.Page("pages/08_AI_Assistant.py", title="AI Assistant"),
    ],
}
page = st.navigation(pages, position="sidebar", expanded=True)
page.run()
