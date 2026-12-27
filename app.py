import streamlit as st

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
