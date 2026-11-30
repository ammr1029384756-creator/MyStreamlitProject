"""Reusable Streamlit interface helpers."""
import pandas as pd
import streamlit as st
from config import CURRENCY, SALES_COLOR, PROFIT_COLOR, ACCENT_COLOR, GRAY_COLOR
from data import filter_data, sort_age_groups


def money(value, decimals=0):
    return f"{CURRENCY}{value:,.{decimals}f}"

def apply_style():
    """A little CSS for the KPI cards."""
    st.markdown(
        """
        <style>
        .kpi-card {background: rgba(46, 94, 170, 0.08); border-left: 6px solid #2E5EAA;
                   padding: 14px 18px; border-radius: 8px; margin-bottom: 12px;}
        .kpi-label {font-size: 0.85rem; opacity: 0.75;}
        .kpi-value {font-size: 1.55rem; font-weight: 700;}
        </style>
        """,
        unsafe_allow_html=True,
    )

def kpi_card(column, label, value, color=SALES_COLOR):
    html = (f'<div class="kpi-card" style="border-left-color:{color};">'
            f'<div class="kpi-label">{label}</div><div class="kpi-value">{value}</div></div>')
    column.markdown(html, unsafe_allow_html=True)

def page_header(title, subtitle):
    st.title(title)
    st.caption(subtitle)

def has_data(data):
    """Show a warning and return False if the filtered data is empty."""
    if data.empty:
        st.warning("No records match the selected filters. Please change the filters.")
        return False
    return True

def filter_widgets(df, key, show_product=True, show_age=False):
    """Draw the filter controls and return the filtered DataFrame."""
    min_date = df["Order_Date"].min().date()
    max_date = df["Order_Date"].max().date()

    with st.expander("Filters (leave a list empty to include everything)", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        date_range = c1.date_input("Date range", value=(min_date, max_date),
                                   min_value=min_date, max_value=max_date, key=f"{key}_date")
        categories = c2.multiselect("Category", sorted(df["Category"].unique()), key=f"{key}_category")
        regions = c3.multiselect("Region", sorted(df["Region"].unique()), key=f"{key}_region")
        products = None
        if show_product:
            products = c4.multiselect("Product", sorted(df["Product"].unique()), key=f"{key}_product")
        age_groups = None
        if show_age:
            age_groups = st.multiselect("Age Group", sort_age_groups(df["Age_Group"].unique()),
                                        key=f"{key}_age")

    return filter_data(df, date_range, categories, regions, products, age_groups)

def show_kpis(data):
    """The five main KPI cards."""
    total_sales = data["Sales"].sum()
    total_profit = data["Profit"].sum()
    total_orders = data["Order_ID"].nunique()
    total_quantity = data["Quantity"].sum()
    average_sales = total_sales / total_orders if total_orders else 0

    c1, c2, c3, c4, c5 = st.columns(5)
    kpi_card(c1, "Total Sales", money(total_sales), SALES_COLOR)
    kpi_card(c2, "Total Profit", money(total_profit), PROFIT_COLOR)
    kpi_card(c3, "Total Orders", f"{total_orders:,}", ACCENT_COLOR)
    kpi_card(c4, "Total Quantity Sold", f"{total_quantity:,.0f}", GRAY_COLOR)
    kpi_card(c5, "Average Sales per Order", money(average_sales, 2), SALES_COLOR)
