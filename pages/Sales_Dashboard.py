import streamlit as st
st.success("Sales_Dashbord page opened successfully! 🎉")
"""Sales Analysis page."""
import numpy as np
import pandas as pd
import streamlit as st
from config import SALES_COLOR, PROFIT_COLOR, ACCENT_COLOR, GRAY_COLOR
from data import filter_data, top_n, summarize, monthly_totals, sort_age_groups
from ui import money, kpi_card, page_header, has_data, filter_widgets, show_kpis
from charts import plot_line, plot_bar, plot_hist, plot_pie, plot_trend, plot_category_region, show_figure, thousands


def show_sales_analysis(df):
    page_header("Sales Analysis", "Detailed analysis of sales and profit.")
    data = filter_widgets(df, "sales")
    if not has_data(data):
        return

    total_sales = data["Sales"].sum()
    total_profit = data["Profit"].sum()
    total_orders = data["Order_ID"].nunique()
    margin = total_profit / total_sales * 100 if total_sales else 0

    c1, c2, c3, c4 = st.columns(4)
    kpi_card(c1, "Total Sales", money(total_sales), SALES_COLOR)
    kpi_card(c2, "Total Profit", money(total_profit), PROFIT_COLOR)
    kpi_card(c3, "Profit Margin", f"{margin:.1f}%", ACCENT_COLOR)
    kpi_card(c4, "Average Sales per Order", money(total_sales / total_orders if total_orders else 0, 2), GRAY_COLOR)

    tab_month, tab_day, tab_groups, tab_profit, tab_trend = st.tabs(
        ["Monthly", "Daily", "Category, Region, Product", "Profit", "Trends"])

    monthly = monthly_totals(data, ["Sales", "Profit", "Quantity"])

    with tab_month:
        c1, c2 = st.columns([2, 1])
        with c1:
            plot_bar(monthly["Sales"].set_axis(monthly.index.strftime("%b %Y")),
                     "Monthly Sales", "Sales", SALES_COLOR)
        with c2:
            best = monthly["Sales"].idxmax()
            worst = monthly["Sales"].idxmin()
            st.write(f"**Best month:** {best.strftime('%B %Y')} ({money(monthly['Sales'].max())})")
            st.write(f"**Weakest month:** {worst.strftime('%B %Y')} ({money(monthly['Sales'].min())})")
            st.write(f"**Average per month:** {money(monthly['Sales'].mean())}")
        table = monthly.copy()
        table["Sales Growth %"] = (table["Sales"].pct_change() * 100).replace([np.inf, -np.inf], np.nan)
        table.index = table.index.strftime("%b %Y")
        table.index.name = "Month"
        st.dataframe(table.round(2))

    with tab_day:
        daily = data.set_index("Order_Date")["Sales"].resample("D").sum()
        plot_line(daily, "Daily Sales", "Sales", SALES_COLOR)
        c1, c2 = st.columns(2)
        with c1:
            weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            by_weekday = data.groupby(data["Order_Date"].dt.day_name())["Sales"].sum()
            by_weekday = by_weekday.reindex(weekday_order).fillna(0)
            plot_bar(by_weekday, "Sales by Day of the Week", "Sales", SALES_COLOR)
        with c2:
            plot_hist(daily[daily > 0], "Distribution of Daily Sales (days with sales)", "Daily Sales", SALES_COLOR)
        st.write("**Top 10 sales days**")
        top_days = daily.sort_values(ascending=False).head(10).round(2).reset_index()
        top_days.columns = ["Date", "Sales"]
        top_days["Date"] = top_days["Date"].dt.date
        st.dataframe(top_days, hide_index=True)

    with tab_groups:
        c1, c2 = st.columns(2)
        with c1:
            category_sales = top_n(data, "Category", "Sales", n=50)
            plot_bar(category_sales, "Sales by Category", "Sales", SALES_COLOR)
        with c2:
            if len(category_sales) <= 8:
                plot_pie(category_sales, "Share of Sales by Category")
            else:
                st.info("Too many categories for a readable pie chart - see the bar chart.")
        c3, c4 = st.columns(2)
        with c3:
            plot_bar(top_n(data, "Region", "Sales", n=50), "Sales by Region", "Sales", SALES_COLOR)
        with c4:
            plot_bar(top_n(data, "Product", "Sales"), "Top 10 Products by Sales", "Sales", SALES_COLOR,
                     horizontal=True)

    with tab_profit:
        c1, c2 = st.columns(2)
        with c1:
            plot_line(monthly["Profit"], "Monthly Profit", "Profit", PROFIT_COLOR)
        with c2:
            plot_hist(data["Profit"], "Distribution of Profit per Order", "Profit", PROFIT_COLOR)
        c3, c4 = st.columns(2)
        with c3:
            plot_bar(top_n(data, "Category", "Profit", n=50), "Profit by Category", "Profit", PROFIT_COLOR)
        with c4:
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.scatter(data["Sales"], data["Profit"], alpha=0.5, color=PROFIT_COLOR)
            ax.axhline(0, color=GRAY_COLOR, linewidth=1)
            ax.set_title("Sales vs Profit (each dot is an order)", fontweight="bold")
            ax.set_xlabel("Sales")
            ax.set_ylabel("Profit")
            fig.tight_layout()
            show_figure(fig)
        loss_orders = int((data["Profit"] < 0).sum())
        st.write(f"**Orders with a loss:** {loss_orders:,} of {len(data):,} "
                 f"({loss_orders / len(data) * 100:.1f}%)")

    with tab_trend:
        metric = st.radio("Trend for", ["Sales", "Profit"], horizontal=True, key="trend_metric")
        color = SALES_COLOR if metric == "Sales" else PROFIT_COLOR
        slope = plot_trend(monthly[metric], f"Monthly {metric} Trend", color)
        if len(monthly) < 3:
            st.info("Select a longer date range to see a meaningful trend.")
        elif slope > 0:
            st.success(f"{metric} is trending **upward** by about {money(abs(slope))} per month.")
        elif slope < 0:
            st.error(f"{metric} is trending **downward** by about {money(abs(slope))} per month.")
        else:
            st.info(f"{metric} is flat.")

        st.subheader(f"{metric} Trend by Category")
        by_category = (data.groupby([pd.Grouper(key="Order_Date", freq="MS"), "Category"])[metric]
                       .sum().unstack(fill_value=0))
        fig, ax = plt.subplots(figsize=(9, 4))
        by_category.plot(ax=ax, marker="o")
        ax.set_xlabel("")
        ax.set_ylabel(metric)
        thousands(ax.yaxis)
        fig.tight_layout()
        show_figure(fig)


if __name__ == '__main__':
    from data import load_data
    from config import DATA_FILE
    import os
    if os.path.exists(DATA_FILE):
        show_sales_analysis(load_data())
    else:
        st.error(f'Dataset not found: {DATA_FILE}')
