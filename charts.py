"""Reusable chart functions."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import FuncFormatter
import streamlit as st
from config import SALES_COLOR, PROFIT_COLOR, ACCENT_COLOR, GRAY_COLOR

sns.set_theme(style='whitegrid')

def show_figure(fig):
    st.pyplot(fig)
    plt.close(fig)

def thousands(axis):
    axis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}"))

def plot_line(series, title, ylabel, color):
    fig, ax = plt.subplots(figsize=(8, 4))
    marker = "o" if len(series) <= 36 else None
    ax.plot(series.index, series.values, color=color, linewidth=2, marker=marker)
    ax.set_title(title, fontweight="bold")
    ax.set_ylabel(ylabel)
    thousands(ax.yaxis)
    fig.autofmt_xdate()
    fig.tight_layout()
    show_figure(fig)

def plot_bar(series, title, ylabel, color, horizontal=False):
    fig, ax = plt.subplots(figsize=(8, 4))
    labels = [str(label) for label in series.index]
    if horizontal:
        ax.barh(labels[::-1], series.values[::-1], color=color)  # biggest bar on top
        ax.set_xlabel(ylabel)
        thousands(ax.xaxis)
    else:
        ax.bar(labels, series.values, color=color)
        ax.set_ylabel(ylabel)
        thousands(ax.yaxis)
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    ax.set_title(title, fontweight="bold")
    fig.tight_layout()
    show_figure(fig)

def plot_hist(values, title, xlabel, color):
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.histplot(values, bins=30, kde=True, color=color, ax=ax)
    ax.set_title(title, fontweight="bold")
    ax.set_xlabel(xlabel)
    fig.tight_layout()
    show_figure(fig)

def plot_pie(series, title):
    fig, ax = plt.subplots(figsize=(5, 5))
    colors = sns.color_palette("Blues_r", len(series))
    ax.pie(series.values, labels=[str(i) for i in series.index], autopct="%1.1f%%",
           startangle=90, colors=colors)
    ax.set_title(title, fontweight="bold")
    ax.axis("equal")
    fig.tight_layout()
    show_figure(fig)

def plot_trend(series, title, color):
    """Monthly line + 3-month average + straight trend line. Returns the monthly slope."""
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(series.index, series.values, marker="o", color=color, label="Monthly total")
    ax.plot(series.index, series.rolling(3).mean(), color=ACCENT_COLOR, linestyle="--",
            label="3-month average")
    slope = 0.0
    if len(series) >= 2:
        x = np.arange(len(series))
        slope, intercept = np.polyfit(x, series.values, 1)
        ax.plot(series.index, slope * x + intercept, color=GRAY_COLOR, linestyle=":", label="Linear trend")
    ax.set_title(title, fontweight="bold")
    thousands(ax.yaxis)
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    show_figure(fig)
    return slope

def plot_category_region(data, value_column):
    """Grouped bar chart and heatmap of Category x Region."""
    table = data.pivot_table(index="Category", columns="Region", values=value_column,
                             aggfunc="sum", fill_value=0)
    c1, c2 = st.columns(2)
    with c1:
        fig, ax = plt.subplots(figsize=(8, 4.5))
        table.plot(kind="bar", ax=ax)
        ax.set_title(f"{value_column} by Category and Region", fontweight="bold")
        ax.set_xlabel("")
        ax.set_ylabel(value_column)
        thousands(ax.yaxis)
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
        fig.tight_layout()
        show_figure(fig)
    with c2:
        fig, ax = plt.subplots(figsize=(8, 4.5))
        sns.heatmap(table, annot=True, fmt=",.0f", cmap="Blues", ax=ax)
        ax.set_title(f"{value_column} heatmap", fontweight="bold")
        fig.tight_layout()
        show_figure(fig)
