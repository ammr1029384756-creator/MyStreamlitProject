"""Dashboard page."""
import numpy as np
import pandas as pd
import streamlit as st
from config import SALES_COLOR, PROFIT_COLOR, ACCENT_COLOR, GRAY_COLOR
from data import filter_data, top_n, summarize, monthly_totals, sort_age_groups
from ui import money, kpi_card, page_header, has_data, filter_widgets, show_kpis
from charts import plot_line, plot_bar, plot_hist, plot_pie, plot_trend, plot_category_region, show_figure, thousands


def show_dashboard(df):
    page_header("Dashboard", "Overall sales performance. Use the filters to update every card and chart.")
    data = filter_widgets(df, "dashboard")
    if not has_data(data):
        return

    show_kpis(data)
    st.markdown("---")

    monthly = monthly_totals(data, ["Sales", "Profit"])
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Sales Over Time")
        plot_line(monthly["Sales"], "Monthly Sales", "Sales", SALES_COLOR)
    with c2:
        st.subheader("Profit Over Time")
        plot_line(monthly["Profit"], "Monthly Profit", "Profit", PROFIT_COLOR)

    c3, c4 = st.columns(2)
    with c3:
        st.subheader("Sales by Category")
        plot_bar(top_n(data, "Category", "Sales", n=50), "Sales by Category", "Sales", SALES_COLOR)
    with c4:
        st.subheader("Sales by Region")
        plot_bar(top_n(data, "Region", "Sales", n=50), "Sales by Region", "Sales", SALES_COLOR)

    st.subheader("Top-Selling Products")
    plot_bar(top_n(data, "Product", "Sales"), "Top 10 Products by Sales", "Sales", SALES_COLOR,
             horizontal=True)


if __name__ == '__main__':
    from data import load_data
    from config import DATA_FILE
    import os
    if os.path.exists(DATA_FILE):
        show_dashboard(load_data())
    else:
        st.error(f'Dataset not found: {DATA_FILE}')
