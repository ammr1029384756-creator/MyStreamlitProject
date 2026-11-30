"""Dataset loading, cleaning, filtering, and summaries."""
import re
import pandas as pd
import numpy as np
import streamlit as st
from config import DATA_FILE, REQUIRED_COLUMNS, TEXT_COLUMNS, NUMBER_COLUMNS


def load_data():
    """Read the CSV file, clean it and return a Pandas DataFrame."""
    df = pd.read_csv(DATA_FILE)
    df.columns = df.columns.str.strip()

    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        raise ValueError("These columns are missing from the CSV file: " + ", ".join(missing_columns))

    df = df[REQUIRED_COLUMNS].copy()

    # Order_Date -> datetime (invalid dates become NaT and those rows are removed)
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
    df = df.dropna(subset=["Order_Date"])

    # Numeric columns -> numbers
    for col in NUMBER_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # If Sales is missing but Quantity and Unit_Price exist, calculate it
    missing_sales = df["Sales"].isna()
    df.loc[missing_sales, "Sales"] = df["Quantity"] * df["Unit_Price"]

    # Remaining missing numbers are filled with the column median
    for col in NUMBER_COLUMNS:
        df[col] = df[col].fillna(df[col].median()).fillna(0)

    # Text columns (including Age_Group) -> clean text, missing becomes "Unknown"
    for col in TEXT_COLUMNS:
        text = df[col].astype(str).str.strip()
        text = text.where(~text.isin(["", "nan", "NaN", "None"]), "Unknown")
        df[col] = text.fillna("Unknown")

    df = df.sort_values("Order_Date").reset_index(drop=True)
    return df

def get_raw_missing_report():
    """Count missing values in the original CSV (before cleaning)."""
    raw = pd.read_csv(DATA_FILE)
    raw.columns = raw.columns.str.strip()
    return raw.isna().sum(), len(raw)

def sort_age_groups(groups):
    """Sort age groups like '18-25', '26-35' by their first number."""
    def sort_key(group):
        match = re.search(r"\d+", str(group))
        if match:
            return (0, int(match.group()), str(group))
        return (1, 0, str(group))
    return sorted(groups, key=sort_key)

def filter_data(df, date_range=None, categories=None, regions=None, products=None, age_groups=None):
    """Return only the rows that match the selected filters (empty list = no filter)."""
    result = df.copy()

    if date_range is not None:
        if isinstance(date_range, (tuple, list)):
            if len(date_range) == 2:
                start, end = date_range
            elif len(date_range) == 1:
                start, end = date_range[0], result["Order_Date"].max()
            else:
                start, end = result["Order_Date"].min(), result["Order_Date"].max()
        else:
            start, end = date_range, date_range
        result = result[(result["Order_Date"] >= pd.Timestamp(start)) &
                        (result["Order_Date"] < pd.Timestamp(end) + pd.Timedelta(days=1))]

    if categories:
        result = result[result["Category"].isin(categories)]
    if regions:
        result = result[result["Region"].isin(regions)]
    if products:
        result = result[result["Product"].isin(products)]
    if age_groups:
        result = result[result["Age_Group"].isin(age_groups)]

    return result

def top_n(df, group_column, value_column, n=10, ascending=False):
    """Total of value_column per group, sorted, first n rows."""
    totals = df.groupby(group_column)[value_column].sum()
    return totals.sort_values(ascending=ascending).head(n)

def summarize(df, group_column):
    """Orders, quantity, sales, profit and profit margin per group."""
    summary = df.groupby(group_column).agg(
        Orders=("Order_ID", "nunique"),
        Quantity=("Quantity", "sum"),
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
    ).reset_index()
    summary["Profit_Margin_%"] = np.where(summary["Sales"] != 0, summary["Profit"] / summary["Sales"] * 100, 0)
    return summary.round(2)

def monthly_totals(df, columns):
    """Monthly totals of the given columns (index = first day of each month)."""
    return df.set_index("Order_Date")[columns].resample("MS").sum()
def sort_age_groups(groups):
    """Sort age groups like '18-25', '26-35' by their first number."""
    def sort_key(group):
        match = re.search(r"\d+", str(group))
        if match:
            return (0, int(match.group()), str(group))
        return (1, 0, str(group))

    return sorted(groups, key=sort_key)
