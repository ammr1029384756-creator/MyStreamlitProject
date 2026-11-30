import streamlit as st

st.success("Profit Prediction page opened successfully! 🎉")
import streamlit as st
from data import load_data
from config import DATA_FILE
from ml import show_profit_prediction
import os

def show_page(df):
    show_profit_prediction(df)

if __name__ == '__main__':
    if os.path.exists(DATA_FILE):
        show_page(load_data())
    else:
        st.error(f'Dataset not found: {DATA_FILE}')
