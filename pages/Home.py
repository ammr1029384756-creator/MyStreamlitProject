"""Home page."""
import numpy as np
import pandas as pd
import streamlit as st
from config import SALES_COLOR, PROFIT_COLOR, ACCENT_COLOR, GRAY_COLOR
from data import filter_data, top_n, summarize, monthly_totals, sort_age_groups
from ui import money, kpi_card, page_header, has_data, filter_widgets, show_kpis
from charts import plot_line, plot_bar, plot_hist, plot_pie, plot_trend, plot_category_region, show_figure, thousands


def show_home(df):
    page_header("Sales Analytics System",
                "Explore sales, profit, products, regions and customers - and predict profit with machine learning.")

    st.markdown(
        "Welcome! This application turns the sales records in `cleaned_sales_data.csv` into "
        "interactive dashboards, charts and tables. It also trains a simple machine learning "
        "model that predicts the **Profit** of an order."
    )

    left, right = st.columns(2)
    with left:
        st.subheader("Project Objectives")
        st.markdown(
            "- Summarize overall sales performance with KPI cards and charts\n"
            "- Explore the raw data and check its quality\n"
            "- Analyze sales and profit over time\n"
            "- Compare products, categories and regions\n"
            "- Understand customers and age groups\n"
            "- Predict profit with a Scikit-learn regression model\n"
            "- Evaluate how accurate the model is"
        )
        st.subheader("Technologies Used")
        st.markdown(
            "- **Python** - programming language\n"
            "- **Streamlit** - web application\n"
            "- **Pandas and NumPy** - data handling\n"
            "- **Matplotlib and Seaborn** - charts\n"
            "- **Scikit-learn** - machine learning"
        )
    with right:
        st.subheader("Dataset Information")
        c1, c2, c3 = st.columns(3)
        kpi_card(c1, "Records", f"{len(df):,}")
        kpi_card(c2, "Columns", f"{len(df.columns)}", PROFIT_COLOR)
        kpi_card(c3, "Customers", f"{df['Customer'].nunique():,}", ACCENT_COLOR)
        st.write(f"**Date range:** {df['Order_Date'].min().date()} to {df['Order_Date'].max().date()}")
        st.write(f"**Categories:** {df['Category'].nunique()}  |  **Regions:** {df['Region'].nunique()}  |  "
                 f"**Products:** {df['Product'].nunique()}")

        descriptions = {
            "Order_ID": "Order identifier", "Order_Date": "Date of the order",
            "Customer": "Customer name", "Product": "Product sold",
            "Category": "Product category", "Region": "Sales region",
            "Quantity": "Units sold", "Unit_Price": "Price of one unit",
            "Sales": "Sales amount", "Profit": "Profit made",
            "Age_Group": "Customer age group",
        }
        column_table = pd.DataFrame({
            "Column": df.columns,
            "Type": [str(t) for t in df.dtypes],
            "Meaning": [descriptions.get(c, "") for c in df.columns],
        })
        st.dataframe(column_table, hide_index=True)

    st.subheader("How to Navigate")
    st.info("Use the **sidebar menu on the left** to open a page. Only the selected page is shown. "
            "On analysis pages, open the **Filters** box to narrow the data by date, category, "
            "region or product - all KPIs and charts update automatically.")


if __name__ == '__main__':
    from data import load_data
    from config import DATA_FILE
    import os
    if os.path.exists(DATA_FILE):
        show_home(load_data())
    else:
        st.error(f'Dataset not found: {DATA_FILE}')
