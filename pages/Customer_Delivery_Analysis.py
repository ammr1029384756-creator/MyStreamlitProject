import streamlit as st

"""Customer Analysis page."""
import numpy as np
import pandas as pd
import streamlit as st
from config import SALES_COLOR, PROFIT_COLOR, ACCENT_COLOR, GRAY_COLOR
from data import filter_data, top_n, summarize, monthly_totals, sort_age_groups
from ui import money, kpi_card, page_header, has_data, filter_widgets, show_kpis
from charts import plot_line, plot_bar, plot_hist, plot_pie, plot_trend, plot_category_region, show_figure, thousands


def show_customer_analysis(df):
    page_header("Customer Analysis", "Customer behaviour and age-group performance.")
    data = filter_widgets(df, "customer")
    if not has_data(data):
        return

    unique_customers = data["Customer"].nunique()
    total_orders = data["Order_ID"].nunique()
    c1, c2, c3, c4 = st.columns(4)
    kpi_card(c1, "Unique Customers", f"{unique_customers:,}", SALES_COLOR)
    kpi_card(c2, "Average Sales per Customer", money(data["Sales"].sum() / unique_customers, 2), PROFIT_COLOR)
    kpi_card(c3, "Average Profit per Customer", money(data["Profit"].sum() / unique_customers, 2), ACCENT_COLOR)
    kpi_card(c4, "Orders per Customer", f"{total_orders / unique_customers:.2f}", GRAY_COLOR)

    st.subheader("Top 10 Customers")
    c1, c2 = st.columns(2)
    with c1:
        plot_bar(top_n(data, "Customer", "Sales"), "Top 10 Customers by Sales", "Sales", SALES_COLOR,
                 horizontal=True)
    with c2:
        plot_bar(top_n(data, "Customer", "Profit"), "Top 10 Customers by Profit", "Profit", PROFIT_COLOR,
                 horizontal=True)

    st.subheader("Sales and Profit by Customer")
    customer_table = summarize(data, "Customer").sort_values("Sales", ascending=False)
    search = st.text_input("Search for a customer", key="customer_search")
    if search:
        customer_table = customer_table[customer_table["Customer"].str.contains(search, case=False, regex=False)]
    st.dataframe(customer_table, hide_index=True)

    st.subheader("Customer Purchasing Trends")
    c1, c2 = st.columns(2)
    with c1:
        active = data.set_index("Order_Date")["Customer"].resample("MS").nunique()
        plot_line(active, "Active Customers per Month", "Customers", SALES_COLOR)
    with c2:
        orders_per_customer = data.groupby("Customer")["Order_ID"].nunique()
        plot_hist(orders_per_customer, "Orders per Customer", "Number of orders", ACCENT_COLOR)

    customer_options = list(customer_table["Customer"]) if not search else sorted(data["Customer"].unique())
    if customer_options:
        selected = st.selectbox("Choose a customer to see their purchases over time", customer_options)
        one_customer = data[data["Customer"] == selected]
        c1, c2 = st.columns(2)
        with c1:
            plot_line(monthly_totals(one_customer, ["Sales"])["Sales"], f"Monthly Sales - {selected}",
                      "Sales", SALES_COLOR)
        with c2:
            st.dataframe(one_customer[["Order_ID", "Order_Date", "Product", "Quantity", "Sales", "Profit"]],
                         hide_index=True)

    st.subheader("Age Group Analysis")
    age_order = sort_age_groups(data["Age_Group"].unique())
    by_age = data.groupby("Age_Group")[["Sales", "Profit", "Quantity"]].sum().reindex(age_order)
    c1, c2, c3 = st.columns(3)
    with c1:
        plot_bar(by_age["Sales"], "Sales by Age Group", "Sales", SALES_COLOR)
    with c2:
        plot_bar(by_age["Profit"], "Profit by Age Group", "Profit", PROFIT_COLOR)
    with c3:
        plot_bar(by_age["Quantity"], "Quantity by Age Group", "Quantity", GRAY_COLOR)
    age_table = summarize(data, "Age_Group")
    age_table["Age_Group"] = pd.Categorical(age_table["Age_Group"], categories=age_order, ordered=True)
    st.dataframe(age_table.sort_values("Age_Group"), hide_index=True)


if __name__ == '__main__':
    from data import load_data
    from config import DATA_FILE
    import os
    if os.path.exists(DATA_FILE):
        show_customer_analysis(load_data())
    else:
        st.error(f'Dataset not found: {DATA_FILE}')
