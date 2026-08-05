"""
visualizations.py

Every function here takes data in, returns a Matplotlib Figure object out.
None of them call plt.show(). This is the single most important habit to
build when using Matplotlib inside Streamlit (or any GUI framework):
plt.show() opens a blocking window meant for a desktop script — it does
nothing useful inside a web app and will just cause confusing behavior.

Instead, app.py will take the Figure this function returns and hand it to
st.pyplot(fig), which is how Streamlit knows to render it as an image in
the browser. Returning the figure object (rather than relying on Matplotlib's
global current-figure state) also means these functions are safe to call
multiple times in a row without figures bleeding into each other — a classic
bug when people mix plt.plot() calls across reruns.
"""

import matplotlib.pyplot as plt
import pandas as pd


def plot_income_vs_expenses(monthly_df: pd.DataFrame):
    """Grouped bar chart: income vs. expenses per month."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    x = range(len(monthly_df))
    width = 0.35

    ax.bar([i - width / 2 for i in x], monthly_df["income"], width, label="Income", color="#2ca02c")
    ax.bar([i + width / 2 for i in x], monthly_df["expenses"], width, label="Expenses", color="#d62728")

    ax.set_xticks(list(x))
    ax.set_xticklabels(monthly_df["month"], rotation=45, ha="right")
    ax.set_ylabel("Amount ($)")
    ax.set_title("Income vs. Expenses by Month")
    ax.legend()
    fig.tight_layout()
    return fig


def plot_category_breakdown(category_series: pd.Series):
    """Pie chart of expenses by category.

    Why a pie chart here specifically, when they're often criticized as a
    chart type? Because the underlying question — 'what share of my total
    spending does each category represent' — is literally a part-to-whole
    question, which is the one case pie charts are well-suited for. Using
    a bar chart for month-over-month comparison above and a pie chart for
    part-to-whole here isn't arbitrary; it's matching the chart type to the
    question being asked.
    """
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(
        category_series.values,
        labels=category_series.index,
        autopct="%1.1f%%",
        startangle=90,
    )
    ax.set_title("Expense Breakdown by Category")
    fig.tight_layout()
    return fig


def plot_networth_trend(networth_df: pd.DataFrame):
    """Line chart of net worth over time, with assets and liabilities
    shown separately so the composition is visible, not just the net
    number."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(networth_df["date"], networth_df["assets"], label="Assets", color="#1f77b4", marker="o")
    ax.plot(networth_df["date"], networth_df["liabilities"], label="Liabilities", color="#ff7f0e", marker="o")
    ax.plot(networth_df["date"], networth_df["net_worth"], label="Net Worth", color="#2ca02c", linewidth=2.5, marker="o")
    ax.set_ylabel("Amount ($)")
    ax.set_title("Net Worth Over Time")
    ax.legend()
    fig.autofmt_xdate(rotation=45)
    fig.tight_layout()
    return fig


def plot_investment_growth(projection_df: pd.DataFrame):
    """Stacked area chart distinguishing 'money you put in' from 'growth
    the market gave you' — the most motivating way to visualize compounding,
    since it makes the growth curve visually accelerate rather than showing
    a plain straight line."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.stackplot(
        projection_df["year"],
        projection_df["total_contributed"],
        projection_df["total_growth"],
        labels=["Your Contributions", "Investment Growth"],
        colors=["#1f77b4", "#2ca02c"],
        alpha=0.85,
    )
    ax.set_xlabel("Years")
    ax.set_ylabel("Balance ($)")
    ax.set_title("Projected Investment Growth")
    ax.legend(loc="upper left")
    fig.tight_layout()
    return fig
