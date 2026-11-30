import streamlit as st
st.success("Product & Regional Analysis page opened successfully! 🎉")
"""Product Regional Analysis page."""
import numpy as np
import pandas as pd
import streamlit as st
from config import SALES_COLOR, PROFIT_COLOR, ACCENT_COLOR, GRAY_COLOR
from data import filter_data, top_n, summarize, monthly_totals, sort_age_groups
from ui import money, kpi_card, page_header, has_data, filter_widgets, show_kpis
from charts import plot_line, plot_bar, plot_hist, plot_pie, plot_trend, plot_category_region, show_figure, thousands


def show_product_regional_analysis(df):
    page_header("Product & Regional Analysis", "Which products and regions perform best and worst?")
    data = filter_widgets(df, "product", show_product=False)
    if not has_data(data):
        return

    st.subheader("Best Products")
    c1, c2 = st.columns(2)
    with c1:
        plot_bar(top_n(data, "Product", "Sales"), "Top 10 Products by Sales", "Sales", SALES_COLOR,
                 horizontal=True)
    with c2:
        plot_bar(top_n(data, "Product", "Profit"), "Top 10 Products by Profit", "Profit", PROFIT_COLOR,
                 horizontal=True)

    st.subheader("Lowest-Performing Products")
    metric = st.radio("Rank lowest-performing products by", ["Sales", "Profit"], horizontal=True,
                      key="lowest_metric")
    lowest = top_n(data, "Product", metric, n=10, ascending=True)
    c1, c2 = st.columns([2, 1])
    with c1:
        plot_bar(lowest, f"10 Lowest Products by {metric}", metric, ACCENT_COLOR, horizontal=True)
    with c2:
        st.dataframe(lowest.round(2).reset_index())

    st.subheader("Regional Performance")
    c1, c2 = st.columns(2)
    with c1:
        plot_bar(top_n(data, "Region", "Sales", n=50), "Sales by Region", "Sales", SALES_COLOR)
    with c2:
        plot_bar(top_n(data, "Region", "Profit", n=50), "Profit by Region", "Profit", PROFIT_COLOR)
    st.dataframe(summarize(data, "Region").sort_values("Sales", ascending=False), hide_index=True)

    st.subheader("Sales by Category and Region")
    plot_category_region(data, "Sales")

    st.subheader("Product Quantity Comparison")
    product_options = sorted(data["Product"].unique())
    best_by_quantity = list(top_n(data, "Product", "Quantity", n=5).index)
    chosen = st.multiselect("Choose products to compare", product_options, default=best_by_quantity)
    if chosen:
        quantities = data[data["Product"].isin(chosen)].groupby("Product")["Quantity"].sum()
        plot_bar(quantities.sort_values(ascending=False), "Quantity Sold", "Quantity", GRAY_COLOR)
    else:
        st.info("Select at least one product to compare.")

    st.subheader("Product Performance Table")
    sort_by = st.selectbox("Sort table by", ["Sales", "Profit", "Quantity", "Orders", "Profit_Margin_%"])
    product_table = summarize(data, "Product").sort_values(sort_by, ascending=False)
    st.dataframe(product_table, hide_index=True)


if __name__ == '__main__':
    from data import load_data
    from config import DATA_FILE
    import os
    if os.path.exists(DATA_FILE):
        show_product_regional_analysis(load_data())
    else:
        st.error(f'Dataset not found: {DATA_FILE}')
