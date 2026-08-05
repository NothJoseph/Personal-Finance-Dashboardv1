"""
data_manager.py

Handles all reading and writing of financial data. Nothing in this file
knows that Streamlit exists — it just works with pandas DataFrames and CSV
files. That separation matters: it means you (or anyone else) can write a
plain pytest test against these functions without spinning up a browser,
and it means if you ever swap CSVs for a real database (SQLite, Postgres),
only THIS file changes — app.py doesn't have to know or care.

Why CSV and not a database for a project this size? Two reasons:
1. Pandas reads/writes CSV natively in one line (pd.read_csv / to_csv),
   so there's zero setup friction.
2. CSVs are human-readable and diff-able in git. You can open transactions.csv
   in a text editor or Excel and immediately understand your own data — that's
   valuable while you're still learning what shape your data should take.

Once this project outgrows CSV (multiple users, concurrent writes, thousands
of rows), SQLite is the natural next step, and pandas talks to it easily too.
"""

from pathlib import Path
import pandas as pd

# Resolve paths relative to THIS file, not to wherever the script happens to
# be launched from. This is a common Streamlit gotcha: `streamlit run app.py`
# sets the working directory to wherever you ran the command, which isn't
# always the repo root. Anchoring to __file__ makes the app location-independent.
BASE_DIR = Path(__file__).resolve().parent.parent
TRANSACTIONS_PATH = BASE_DIR / "data" / "transactions.csv"
NETWORTH_PATH = BASE_DIR / "data" / "networth_history.csv"

TRANSACTION_COLUMNS = ["date", "type", "category", "description", "amount"]
NETWORTH_COLUMNS = ["date", "assets", "liabilities"]

DEFAULT_EXPENSE_CATEGORIES = [
    "Rent", "Groceries", "Utilities", "Transportation", "Subscriptions",
    "Dining Out", "Entertainment", "Insurance", "Debt Payment", "Other",
]
DEFAULT_INCOME_CATEGORIES = [
    "Paycheck", "Freelance", "Interest", "Gift", "Other Income",
]


def load_transactions() -> pd.DataFrame:
    """Load all transactions, parsing dates so pandas treats them as
    actual datetime objects rather than plain strings. This matters because
    it's what lets you later do df['date'].dt.month or sort chronologically
    without writing your own string-parsing logic."""
    if not TRANSACTIONS_PATH.exists():
        return pd.DataFrame(columns=TRANSACTION_COLUMNS)
    df = pd.read_csv(TRANSACTIONS_PATH, parse_dates=["date"])
    return df


def save_transactions(df: pd.DataFrame) -> None:
    """Overwrite the CSV with the full current DataFrame.

    Why overwrite-the-whole-file instead of appending a line? Because
    pandas doesn't guarantee column order or formatting on a raw append,
    and we want a single source of truth: the DataFrame in memory during
    a session IS the data, and the CSV is just its saved snapshot."""
    df.to_csv(TRANSACTIONS_PATH, index=False)


def add_transaction(date, txn_type: str, category: str, description: str, amount: float) -> pd.DataFrame:
    """Append one transaction and persist it. Returns the updated DataFrame
    so the caller (app.py) can immediately re-render without a second read."""
    df = load_transactions()
    new_row = pd.DataFrame([{
        "date": pd.to_datetime(date),
        "type": txn_type,
        "category": category,
        "description": description,
        "amount": float(amount),
    }])
    df = pd.concat([df, new_row], ignore_index=True)
    save_transactions(df)
    return df


def get_summary(df: pd.DataFrame) -> dict:
    """Total income, total expenses, and net cash flow.

    Using .loc with a boolean mask (df['type'] == 'income') instead of a
    for-loop is the idiomatic pandas approach — it's vectorized (runs as
    compiled C under the hood via NumPy), so it stays fast even as your
    transaction history grows into the thousands of rows."""
    total_income = df.loc[df["type"] == "income", "amount"].sum()
    total_expenses = df.loc[df["type"] == "expense", "amount"].sum()
    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "net": total_income - total_expenses,
    }


def get_category_breakdown(df: pd.DataFrame) -> pd.Series:
    """Sum of expenses per category, sorted descending. This is the Series
    that feeds the pie/bar chart in visualizations.py — keeping the groupby
    logic here (not in the chart function) means the chart function doesn't
    need to know anything about column names, just 'give me labels and values.'"""
    expenses = df[df["type"] == "expense"]
    return expenses.groupby("category")["amount"].sum().sort_values(ascending=False)


def get_monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Income vs. expenses per calendar month.

    dt.to_period('M') collapses every date in a month down to a single
    '2026-06' label, which is exactly what you want for a month-over-month
    bar chart — you don't want June 3rd and June 18th to be separate bars."""
    if df.empty:
        return pd.DataFrame(columns=["month", "income", "expenses"])
    df = df.copy()
    df["month"] = df["date"].dt.to_period("M").astype(str)
    pivot = df.pivot_table(index="month", columns="type", values="amount", aggfunc="sum", fill_value=0)
    pivot = pivot.reindex(columns=["income", "expense"], fill_value=0)
    pivot.columns = ["income", "expenses"]
    return pivot.reset_index()


def load_networth_history() -> pd.DataFrame:
    if not NETWORTH_PATH.exists():
        return pd.DataFrame(columns=NETWORTH_COLUMNS)
    df = pd.read_csv(NETWORTH_PATH, parse_dates=["date"])
    df["net_worth"] = df["assets"] - df["liabilities"]
    return df


def add_networth_entry(date, assets: float, liabilities: float) -> pd.DataFrame:
    df = load_networth_history().drop(columns=["net_worth"], errors="ignore")
    new_row = pd.DataFrame([{
        "date": pd.to_datetime(date),
        "assets": float(assets),
        "liabilities": float(liabilities),
    }])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(NETWORTH_PATH, index=False)
    return load_networth_history()
