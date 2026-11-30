"""Main entry point for Sales Analytics System."""

import os
from pathlib import Path

import streamlit as st

from config import DATA_FILE, PAGES
from data import load_data
from ui import apply_style

from pages.Home import show_home
from pages.dashbord import show_dashboard
from pages.Dataset_Explorer import show_dataset_explorer
from pages.Sales_Dashboard import show_sales_analysis
from pages.Product_Regional_Analysis import show_product_regional_analysis
from pages.Customer_Delivery_Analysis import show_customer_analysis

from ml import show_model_evaluation, show_profit_prediction


def main():

    # Page configuration
    st.set_page_config(
        page_title="Sales Analytics System",
        page_icon="📊",
        layout="wide"
    )

    # Apply project styling
    apply_style()

    # Check whether dataset exists
    if not os.path.exists(DATA_FILE):
        st.error("The file cleaned_sales_data.csv was not found.")
        st.info("Place cleaned_sales_data.csv in the same folder as app.py.")
        st.write("Expected location:", DATA_FILE)
        return

    # Load dataset
    try:
        df = load_data()

    except Exception as error:
        st.error(f"The dataset could not be loaded: {error}")
        return

    # Check dataset
    if df.empty:
        st.error("The dataset has no valid rows after cleaning.")
        return

    # Sidebar
    st.sidebar.title("Sales Analytics System")

    # Sidebar wallpaper
    image_path = Path(__file__).parent / "wallpaper.jpeg"

    if image_path.exists():
        st.sidebar.image(str(image_path), width=150)

    # Instructor information
    st.sidebar.markdown("---")
    st.sidebar.title("Instructor")
    st.sidebar.write("Muhammad Azeem")
    st.sidebar.write("Made by Dr.Doom")

    # Navigation
    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "Navigation",
        PAGES
    )

    # Dataset information
    st.sidebar.markdown("---")
    st.sidebar.caption(f"{len(df):,} records loaded")

    # Page selection
    if page == "Home":
        show_home(df)

    elif page == "Dashboard":
        show_dashboard(df)

    elif page == "Dataset Explorer":
        show_dataset_explorer(df)

    elif page == "Sales Analysis":
        show_sales_analysis(df)

    elif page == "Product & Regional Analysis":
        show_product_regional_analysis(df)

    elif page == "Customer Analysis":
        show_customer_analysis(df)

    elif page == "Model Evaluation":
        show_model_evaluation(df)

    elif page == "Profit Prediction":
        show_profit_prediction(df)


# Run the application
if __name__ == "__main__":
    main()