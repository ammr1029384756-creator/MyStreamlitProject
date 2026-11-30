import streamlit as st
st.success(" Model Evaluation page opened successfully! 🎉")
"""Dataset Explorer page."""
import numpy as np
import pandas as pd
import streamlit as st
from config import SALES_COLOR, PROFIT_COLOR, ACCENT_COLOR, GRAY_COLOR
from data import filter_data, top_n, summarize, monthly_totals, sort_age_groups
from ui import money, kpi_card, page_header, has_data, filter_widgets, show_kpis
from charts import plot_line, plot_bar, plot_hist, plot_pie, plot_trend, plot_category_region, show_figure, thousands


def show_dataset_explorer(df):
    page_header("Dataset Explorer", "Search, filter and download the sales records.")

    tab_browse, tab_all, tab_quality = st.tabs(["Search and Filter", "Complete Dataset", "Data Quality"])

    with tab_browse:
        data = filter_widgets(df, "explorer", show_age=True)

        c1, c2 = st.columns([1, 2])
        search = c1.text_input("Search records", placeholder="Order ID, customer, product...")
        selected_columns = c2.multiselect("Columns to display", list(df.columns), default=list(df.columns))
        if not selected_columns:
            st.warning("No columns selected - showing all columns.")
            selected_columns = list(df.columns)

        if search:
            match = pd.Series(False, index=data.index)
            for col in TEXT_COLUMNS:
                match = match | data[col].str.contains(search, case=False, regex=False)
            data = data[match]

        st.write(f"Showing **{len(data):,}** of {len(df):,} records "
                 f"and {len(selected_columns)} column(s).")
        if has_data(data):
            shown = data[selected_columns]
            st.dataframe(shown)
            csv_bytes = shown.to_csv(index=False).encode("utf-8")
            st.download_button("Download filtered data as CSV", data=csv_bytes,
                               file_name="filtered_sales_data.csv", mime="text/csv")

    with tab_all:
        st.write(f"The complete dataset ({len(df):,} rows).")
        st.dataframe(df)

    with tab_quality:
        raw_missing, raw_rows = get_raw_missing_report()
        duplicates = int(df.duplicated().sum())

        c1, c2, c3, c4 = st.columns(4)
        kpi_card(c1, "Shape (rows, columns)", str(df.shape))
        kpi_card(c2, "Rows / Columns", f"{df.shape[0]:,} / {df.shape[1]}", PROFIT_COLOR)
        kpi_card(c3, "Missing Values (after cleaning)", f"{int(df.isna().sum().sum())}", ACCENT_COLOR)
        kpi_card(c4, "Duplicate Records", f"{duplicates}", GRAY_COLOR)

        st.subheader("Data Types and Missing Values")
        info = pd.DataFrame({
            "Column": df.columns,
            "Data Type": [str(t) for t in df.dtypes],
            "Missing in original file": [int(raw_missing.get(col, 0)) for col in df.columns],
            "Missing after cleaning": [int(df[col].isna().sum()) for col in df.columns],
        })
        st.dataframe(info, hide_index=True)
        st.caption("Cleaning rules: invalid dates are removed, missing numbers are filled with the median "
                   "(Sales is recalculated from Quantity x Unit_Price when possible), and missing text "
                   "or Age_Group becomes 'Unknown'.")
        if raw_rows != len(df):
            st.info(f"{raw_rows - len(df)} row(s) were removed because Order_Date was missing or invalid.")

        st.subheader("Duplicate Records")
        if duplicates == 0:
            st.success("There are no fully duplicated rows.")
        else:
            st.warning(f"{duplicates} duplicated row(s) found.")
            st.dataframe(df[df.duplicated(keep=False)])
        st.caption(f"Repeated Order_ID values: {int(df['Order_ID'].duplicated().sum())}")

        st.subheader("Summary Statistics")
        st.dataframe(df[NUMBER_COLUMNS].describe().round(2))


if __name__ == '__main__':
    from data import load_data
    from config import DATA_FILE
    import os
    if os.path.exists(DATA_FILE):
        show_dataset_explorer(load_data())
    else:
        st.error(f'Dataset not found: {DATA_FILE}')
