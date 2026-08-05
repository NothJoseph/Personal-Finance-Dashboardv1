"""
app.py

The only file in this project that imports streamlit. Its job is narrow:
render widgets, call functions from modules/, display the results. All the
actual logic lives elsewhere — if you're ever debugging a calculation bug,
you should almost never need to look in this file.

Run with:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
from datetime import date

from modules import data_manager as dm
from modules import investment_calculator as calc
from modules import visualizations as viz

st.set_page_config(page_title="Personal Finance Dashboard", layout="wide")

# ---------------------------------------------------------------------------
# Sidebar navigation
#
# Streamlit reruns this ENTIRE script top to bottom every time you interact
# with any widget (click a button, move a slider, submit a form). That's a
# core mental model to have going in — it's not like React where only
# affected components re-render. This is why we don't do expensive one-time
# setup here without caching (see @st.cache_data below), and why simple
# if/elif routing based on a sidebar radio button is enough to build
# "multi-page" navigation: the script just re-executes with a different
# selected value each time.
# ---------------------------------------------------------------------------
st.sidebar.title("💰 Finance Dashboard")
page = st.sidebar.radio(
    "Navigate",
    ["Dashboard", "Add Transaction", "Budget Categories", "Investment Calculator", "Net Worth Tracker"],
)


# ---------------------------------------------------------------------------
# Caching data loads
#
# @st.cache_data memoizes this function: Streamlit hashes the inputs (none,
# here) and skips re-running the function body if it's already been called
# with those inputs, instead returning the cached result. Without this,
# every single widget interaction anywhere on the page would re-read the
# CSV from disk — harmless at 11 rows, wasteful once you have years of
# transactions logged. The cache is automatically invalidated whenever we
# explicitly call st.cache_data.clear(), which we do after every write.
# ---------------------------------------------------------------------------
@st.cache_data
def get_transactions():
    return dm.load_transactions()


@st.cache_data
def get_networth():
    return dm.load_networth_history()


# ============================================================ DASHBOARD ===
if page == "Dashboard":
    st.title("Dashboard")
    df = get_transactions()

    if df.empty:
        st.info("No transactions yet — add some on the 'Add Transaction' page.")
    else:
        summary = dm.get_summary(df)
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Income", f"${summary['total_income']:,.2f}")
        col2.metric("Total Expenses", f"${summary['total_expenses']:,.2f}")
        col3.metric("Net Cash Flow", f"${summary['net']:,.2f}", delta=f"${summary['net']:,.2f}")

        st.divider()
        left, right = st.columns(2)
        with left:
            monthly = dm.get_monthly_summary(df)
            if not monthly.empty:
                st.pyplot(viz.plot_income_vs_expenses(monthly))
        with right:
            breakdown = dm.get_category_breakdown(df)
            if not breakdown.empty:
                st.pyplot(viz.plot_category_breakdown(breakdown))

        st.divider()
        st.subheader("Recent Transactions")
        st.dataframe(
            df.sort_values("date", ascending=False).head(10),
            use_container_width=True,
            hide_index=True,
        )


# ====================================================== ADD TRANSACTION ===
elif page == "Add Transaction":
    st.title("Add Transaction")

    # st.form batches widget inputs together so the script only reruns once,
    # on submit — rather than once per keystroke/selection. This matters
    # for anything with multiple inputs: without a form, changing the
    # "type" dropdown would trigger a full script rerun before you've even
    # touched the amount field.
    with st.form("add_transaction_form", clear_on_submit=True):
        txn_type = st.selectbox("Type", ["expense", "income"])
        category_options = (
            dm.DEFAULT_EXPENSE_CATEGORIES if txn_type == "expense" else dm.DEFAULT_INCOME_CATEGORIES
        )
        category = st.selectbox("Category", category_options)
        txn_date = st.date_input("Date", value=date.today())
        description = st.text_input("Description")
        amount = st.number_input("Amount ($)", min_value=0.0, step=1.0, format="%.2f")

        submitted = st.form_submit_button("Add Transaction")
        if submitted:
            if amount <= 0:
                st.error("Amount must be greater than zero.")
            else:
                dm.add_transaction(txn_date, txn_type, category, description, amount)
                st.cache_data.clear()  # invalidate cached reads so the new row shows up
                st.success(f"Added {txn_type}: ${amount:,.2f} ({category})")

    st.divider()
    st.subheader("All Transactions")
    st.dataframe(get_transactions().sort_values("date", ascending=False), use_container_width=True, hide_index=True)


# ====================================================== BUDGET CATEGORIES =
elif page == "Budget Categories":
    st.title("Budget Categories")
    st.caption("Set a monthly target per category and see how this month's actual spending compares.")

    df = get_transactions()

    # Session state persists values across reruns WITHIN a browser session
    # (it resets if you close the tab). We use it here instead of writing
    # budgets to CSV because these targets are more like a "what-if" planning
    # tool than permanent financial records — though nothing stops you from
    # extending data_manager.py with a save_budgets() function later if you
    # want these to persist across sessions too.
    if "budgets" not in st.session_state:
        st.session_state.budgets = {cat: 0.0 for cat in dm.DEFAULT_EXPENSE_CATEGORIES}

    cols = st.columns(2)
    for i, category in enumerate(dm.DEFAULT_EXPENSE_CATEGORIES):
        with cols[i % 2]:
            st.session_state.budgets[category] = st.number_input(
                f"{category} budget ($/mo)",
                min_value=0.0,
                value=st.session_state.budgets[category],
                step=10.0,
                key=f"budget_{category}",
            )

    if not df.empty:
        this_month = pd.Timestamp.today().to_period("M")
        current = df[(df["type"] == "expense") & (df["date"].dt.to_period("M") == this_month)]
        actual_by_category = current.groupby("category")["amount"].sum()

        st.divider()
        st.subheader("This Month: Budget vs. Actual")
        rows = []
        for category, budget in st.session_state.budgets.items():
            if budget == 0:
                continue
            actual = actual_by_category.get(category, 0.0)
            rows.append({
                "Category": category,
                "Budget": budget,
                "Actual": actual,
                "Remaining": budget - actual,
                "% Used": f"{(actual / budget * 100):.0f}%" if budget else "—",
            })
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.info("Set a nonzero budget above for at least one category to see the comparison.")


# ================================================ INVESTMENT CALCULATOR ===
elif page == "Investment Calculator":
    st.title("Investment Growth Calculator")
    st.caption("Projects compound growth on a starting balance plus monthly contributions.")

    col1, col2 = st.columns(2)
    with col1:
        principal = st.number_input("Starting balance ($)", min_value=0.0, value=1000.0, step=100.0)
        monthly_contribution = st.number_input("Monthly contribution ($)", min_value=0.0, value=200.0, step=25.0)
    with col2:
        annual_rate_pct = st.slider("Expected annual return (%)", 0.0, 15.0, 7.0, 0.5)
        years = st.slider("Time horizon (years)", 1, 40, 10)

    projection = calc.future_value_with_contributions(
        principal=principal,
        monthly_contribution=monthly_contribution,
        annual_rate=annual_rate_pct / 100,
        years=years,
    )

    final_row = projection.iloc[-1]
    c1, c2, c3 = st.columns(3)
    c1.metric("Final Balance", f"${final_row['balance']:,.0f}")
    c2.metric("Total Contributed", f"${final_row['total_contributed']:,.0f}")
    c3.metric("Investment Growth", f"${final_row['total_growth']:,.0f}")

    st.pyplot(viz.plot_investment_growth(projection))

    st.divider()
    st.subheader("Work Backward From a Goal")
    st.caption("How much would you need to contribute monthly to hit a target?")
    target = st.number_input("Target amount ($)", min_value=0.0, value=50000.0, step=1000.0)
    required = calc.required_monthly_contribution(
        target_amount=target,
        principal=principal,
        annual_rate=annual_rate_pct / 100,
        years=years,
    )
    st.info(f"To reach **${target:,.0f}** in **{years} years** at **{annual_rate_pct}%** annual return, "
            f"starting from **${principal:,.0f}**, you'd need to contribute **${required:,.2f}/month**.")

    with st.expander("Why does this differ from a simple 'return × years' estimate?"):
        st.write(
            "Compounding means each period's growth is calculated on the *previous* "
            "balance, which already includes prior growth — so the growth curve "
            "accelerates rather than staying linear. This is the same underlying "
            "principle behind the time value of money, present/future value "
            "calculations, and bond/loan amortization schedules you'll run into "
            "throughout finance coursework."
        )


# ===================================================== NET WORTH TRACKER ==
elif page == "Net Worth Tracker":
    st.title("Net Worth Tracker")

    with st.form("add_networth_form", clear_on_submit=True):
        entry_date = st.date_input("As of date", value=date.today())
        assets = st.number_input("Total assets ($)", min_value=0.0, step=100.0)
        liabilities = st.number_input("Total liabilities ($)", min_value=0.0, step=100.0)
        submitted = st.form_submit_button("Add Entry")
        if submitted:
            dm.add_networth_entry(entry_date, assets, liabilities)
            st.cache_data.clear()
            st.success(f"Logged net worth of ${assets - liabilities:,.2f} for {entry_date}")

    df = get_networth()
    if not df.empty:
        st.divider()
        latest = df.sort_values("date").iloc[-1]
        st.metric("Current Net Worth", f"${latest['net_worth']:,.2f}")
        st.pyplot(viz.plot_networth_trend(df.sort_values("date")))

        st.divider()
        st.subheader("History")
        st.dataframe(df.sort_values("date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("No net worth entries yet — add one above.")
