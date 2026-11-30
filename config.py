"""Project settings and dataset column names."""
import os

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cleaned_sales_data.csv")

CURRENCY = "$"

SALES_COLOR = "#2E5EAA"

PROFIT_COLOR = "#1B998B"

ACCENT_COLOR = "#F46036"

GRAY_COLOR = "#6C757D"

REQUIRED_COLUMNS = [
    "Order_ID", "Order_Date", "Customer", "Product", "Category",
    "Region", "Quantity", "Unit_Price", "Sales", "Profit", "Age_Group",
]

TEXT_COLUMNS = ["Order_ID", "Customer", "Product", "Category", "Region", "Age_Group"]

NUMBER_COLUMNS = ["Quantity", "Unit_Price", "Sales", "Profit"]

TARGET = "Profit"

NUMERIC_FEATURES = ["Quantity", "Unit_Price", "Sales"]

CATEGORICAL_FEATURES = ["Category", "Region", "Product", "Age_Group"]

FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

MIN_ROWS_FOR_MODEL = 30

PAGES = [
    "Home",
    "Dashboard",
    "Dataset Explorer",
    "Sales Analysis",
    "Product & Regional Analysis",
    "Customer Analysis",
    "Model Evaluation",
    "Profit Prediction",
]
