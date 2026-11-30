"""Machine learning model, evaluation and profit prediction pages."""
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from config import TARGET, NUMERIC_FEATURES, CATEGORICAL_FEATURES, FEATURES, MIN_ROWS_FOR_MODEL, SALES_COLOR, PROFIT_COLOR, ACCENT_COLOR, GRAY_COLOR
from ui import money, kpi_card, page_header
from charts import plot_bar, plot_hist, show_figure
from data import sort_age_groups


def train_model(df):
    """
    Train a Random Forest that predicts Profit.
    Returns a dictionary with the pipeline, test results and metrics,
    or None if there is not enough data.
    """
    data = df[FEATURES + [TARGET]].dropna()
    if len(data) < MIN_ROWS_FOR_MODEL:
        return None

    X = data[FEATURES]
    y = data[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Scale numbers, one-hot encode text columns
    preprocessor = ColumnTransformer([
        ("num", StandardScaler(), NUMERIC_FEATURES),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL_FEATURES),
    ])
    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", RandomForestRegressor(n_estimators=100, random_state=42)),
    ])
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    metrics = {
        "MAE": mean_absolute_error(y_test, y_pred),
        "MSE": mse,
        "RMSE": float(np.sqrt(mse)),
        "R2": r2_score(y_test, y_pred),
    }
    return {
        "pipeline": pipeline,
        "metrics": metrics,
        "y_test": y_test,
        "y_pred": y_pred,
        "X_test": X_test,
        "train_size": len(X_train),
        "test_size": len(X_test),
    }

def get_feature_importance(model_info):
    """Add up the importance of one-hot columns so each original feature gets one value."""
    pipeline = model_info["pipeline"]
    names = pipeline.named_steps["preprocessor"].get_feature_names_out()
    importances = pipeline.named_steps["model"].feature_importances_

    totals = {feature: 0.0 for feature in FEATURES}
    for name, importance in zip(names, importances):
        clean_name = name.split("__", 1)[1]  # e.g. "Category_Furniture"
        for feature in FEATURES:
            if clean_name == feature or clean_name.startswith(feature + "_"):
                totals[feature] += importance
                break
    return pd.Series(totals).sort_values(ascending=False)

def show_model_evaluation(df):
    page_header("Model Evaluation", "How well can we predict Profit?")

    model_info = train_model(df)
    if model_info is None:
        st.warning(f"At least {MIN_ROWS_FOR_MODEL} complete records are needed to train the model.")
        return

    st.subheader("Target and Features")
    feature_table = pd.DataFrame({
        "Column": [TARGET] + NUMERIC_FEATURES + CATEGORICAL_FEATURES,
        "Role": ["Target (what we predict)"] + ["Feature (number)"] * 3 + ["Feature (category)"] * 4,
        "Preprocessing": ["None"] + ["StandardScaler"] * 3 + ["OneHotEncoder"] * 4,
    })
    c1, c2 = st.columns([1, 1])
    with c1:
        st.dataframe(feature_table, hide_index=True)
    with c2:
        st.markdown(
            "- **Algorithm:** Random Forest Regressor (100 trees)\n"
            f"- **Split:** {model_info['train_size']:,} training rows / {model_info['test_size']:,} test rows (80/20)\n"
            "- **Not used:** `Order_ID`, `Customer` (identifiers) and `Order_Date`\n"
            "- **No data leakage:** `Profit` is never used as an input. `Sales` is allowed because it is "
            "known from Quantity x Unit_Price before the profit is known, and the model is tested on "
            "rows it never saw during training."
        )

    st.subheader("Evaluation Metrics (on the test set)")
    metrics = model_info["metrics"]
    c1, c2, c3, c4 = st.columns(4)
    kpi_card(c1, "MAE (Mean Absolute Error)", f"{metrics['MAE']:.2f}", SALES_COLOR)
    kpi_card(c2, "MSE (Mean Squared Error)", f"{metrics['MSE']:.2f}", PROFIT_COLOR)
    kpi_card(c3, "RMSE (Root Mean Squared Error)", f"{metrics['RMSE']:.2f}", ACCENT_COLOR)
    kpi_card(c4, "R² Score", f"{metrics['R2']:.3f}", GRAY_COLOR)
    st.caption("MAE, MSE and RMSE: lower is better. R²: closer to 1 is better (0 means no better than "
               "predicting the average profit).")

    y_test = model_info["y_test"].values
    y_pred = model_info["y_pred"]
    errors = y_test - y_pred

    st.subheader("Actual vs Predicted Profit")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(y_test, y_pred, alpha=0.6, color=PROFIT_COLOR)
    low = min(y_test.min(), y_pred.min())
    high = max(y_test.max(), y_pred.max())
    ax.plot([low, high], [low, high], color=ACCENT_COLOR, linestyle="--", label="Perfect prediction")
    ax.set_xlabel("Actual Profit")
    ax.set_ylabel("Predicted Profit")
    ax.legend()
    fig.tight_layout()
    show_figure(fig)

    st.subheader("Prediction Errors")
    c1, c2 = st.columns(2)
    with c1:
        plot_hist(errors, "Distribution of Errors (Actual - Predicted)", "Error", SALES_COLOR)
    with c2:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.scatter(y_pred, errors, alpha=0.6, color=SALES_COLOR)
        ax.axhline(0, color=ACCENT_COLOR, linestyle="--")
        ax.set_title("Errors vs Predicted Profit", fontweight="bold")
        ax.set_xlabel("Predicted Profit")
        ax.set_ylabel("Error")
        fig.tight_layout()
        show_figure(fig)

    st.subheader("Feature Importance")
    importance = get_feature_importance(model_info)
    plot_bar(importance, "Which inputs matter most?", "Importance", PROFIT_COLOR, horizontal=True)

    st.subheader("Sample Predictions (test set)")
    sample = model_info["X_test"][["Product", "Category", "Region", "Quantity", "Sales"]].copy()
    sample["Actual Profit"] = y_test
    sample["Predicted Profit"] = y_pred
    sample["Error"] = errors
    st.dataframe(sample.head(10).round(2), hide_index=True)

def show_profit_prediction(df):
    page_header("Profit Prediction", "Enter order details to predict the profit with the trained model.")

    model_info = train_model(df)  # same cached model as the Model Evaluation page
    if model_info is None:
        st.warning(f"At least {MIN_ROWS_FOR_MODEL} complete records are needed to train the model.")
        return
    pipeline = model_info["pipeline"]

    categories = sorted(df["Category"].unique())
    regions = sorted(df["Region"].unique())
    age_groups = sort_age_groups(df["Age_Group"].unique())

    c1, c2 = st.columns(2)
    category = c1.selectbox("Category", categories)
    region = c2.selectbox("Region", regions)

    # Show only the products sold in the chosen category (all products if none found)
    products = sorted(df.loc[df["Category"] == category, "Product"].unique())
    if not products:
        products = sorted(df["Product"].unique())
    product = c1.selectbox("Product", products)
    age_group = c2.selectbox("Age Group", age_groups)

    default_price = float(df.loc[df["Product"] == product, "Unit_Price"].median())
    if np.isnan(default_price) or default_price <= 0:
        default_price = 1.0
    quantity = c1.number_input("Quantity", min_value=1, value=1, step=1)
    unit_price = c2.number_input("Unit Price", min_value=0.01, value=round(default_price, 2), step=1.0,
                                 key=f"price_{product}")

    st.caption("Sales is calculated automatically: Sales = Quantity x Unit Price")

    if st.button("Predict Profit"):
        # Validate the inputs
        if quantity is None or unit_price is None or pd.isna(quantity) or pd.isna(unit_price):
            st.error("Please enter both Quantity and Unit Price.")
            return
        if quantity < 1 or int(quantity) != quantity:
            st.error("Quantity must be a whole number of at least 1.")
            return
        if unit_price <= 0:
            st.error("Unit Price must be greater than 0.")
            return

        try:
            sales = float(quantity) * float(unit_price)
            new_order = pd.DataFrame([{
                "Quantity": float(quantity),
                "Unit_Price": float(unit_price),
                "Sales": sales,
                "Category": category,
                "Region": region,
                "Product": product,
                "Age_Group": age_group,
            }])[FEATURES]
            predicted_profit = float(pipeline.predict(new_order)[0])
        except Exception as error:
            st.error(f"The prediction could not be made: {error}")
            return

        st.subheader("Prediction Result")
        c1, c2, c3 = st.columns(3)
        kpi_card(c1, "Predicted Sales", money(sales, 2), SALES_COLOR)
        kpi_card(c2, "Predicted Profit", money(predicted_profit, 2),
                 PROFIT_COLOR if predicted_profit >= 0 else ACCENT_COLOR)
        kpi_card(c3, "Expected Profit Margin", f"{predicted_profit / sales * 100:.1f}%", GRAY_COLOR)

        if predicted_profit < 0:
            st.warning("The model expects a loss for this combination.")
        if quantity > df["Quantity"].max() or unit_price > df["Unit_Price"].max():
            st.warning("These values are larger than anything in the training data, so the prediction "
                       "may be less reliable.")
        st.caption(f"On the test set the model's typical error (MAE) is about "
                   f"{money(model_info['metrics']['MAE'], 2)}.")
