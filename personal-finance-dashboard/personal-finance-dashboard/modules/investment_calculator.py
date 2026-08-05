"""
investment_calculator.py

Pure calculation functions for compound growth projections. "Pure" here
means: given the same inputs, always the same outputs, no side effects
(no file reads, no printing, no UI). This is deliberate — it's the same
principle a hedge fund's actual pricing/risk engine follows, because pure
functions are trivially testable (assert calculate_x(...) == expected)
and safe to reuse anywhere: a script, a notebook, a web app, a backtester.
"""

import pandas as pd


def future_value_with_contributions(
    principal: float,
    monthly_contribution: float,
    annual_rate: float,
    years: int,
    compounds_per_year: int = 12,
) -> pd.DataFrame:
    """
    Projects investment growth year-by-year using compound interest with
    regular contributions — the same shape of math behind retirement
    calculators, 401(k) projections, and the 'time value of money' concept
    that's foundational to almost everything in finance (DCF valuation,
    bond pricing, loan amortization all descend from this same idea).

    The core formula per compounding period:
        balance = balance * (1 + periodic_rate) + contribution

    Why iterate period-by-period instead of using the closed-form annuity
    formula (FV = P(1+r)^n + PMT * [((1+r)^n - 1) / r])? Two reasons:
    1. It's far easier to read and verify by eye — you can literally trace
       what happens month to month, which matters when you're learning.
    2. It naturally produces a full row-by-row history for charting,
       which the closed-form formula doesn't give you for free — you'd
       have to run it once per year anyway to get intermediate points.

    Parameters
    ----------
    principal : starting balance (your initial investment)
    monthly_contribution : amount added every month
    annual_rate : expected annual return as a decimal (0.07 = 7%)
    years : number of years to project
    compounds_per_year : compounding frequency (12 = monthly, the norm
        for most brokerage/retirement account projections)

    Returns
    -------
    DataFrame with one row per year: year, balance, total_contributed,
    total_growth (so you can see how much of your final balance came from
    your own money vs. market growth — a genuinely motivating number to
    look at early in an investing journey).
    """
    periodic_rate = annual_rate / compounds_per_year
    balance = principal
    total_contributed = principal
    records = [{
        "year": 0,
        "balance": round(balance, 2),
        "total_contributed": round(total_contributed, 2),
        "total_growth": round(balance - total_contributed, 2),
    }]

    for year in range(1, years + 1):
        for _ in range(compounds_per_year):
            balance = balance * (1 + periodic_rate) + monthly_contribution
            total_contributed += monthly_contribution
        records.append({
            "year": year,
            "balance": round(balance, 2),
            "total_contributed": round(total_contributed, 2),
            "total_growth": round(balance - total_contributed, 2),
        })

    return pd.DataFrame(records)


def required_monthly_contribution(
    target_amount: float,
    principal: float,
    annual_rate: float,
    years: int,
    compounds_per_year: int = 12,
) -> float:
    """
    The reverse question: 'I want $X by year Y — how much do I need to
    contribute monthly?' Solved with the closed-form future-value-of-an-
    annuity formula, algebraically rearranged to solve for payment (PMT).

    This is genuinely useful for goal-setting (e.g. 'I want $50k saved by
    the time I graduate') rather than just watching a number grow.
    """
    n = years * compounds_per_year
    r = annual_rate / compounds_per_year

    fv_of_principal = principal * (1 + r) ** n
    remaining_target = target_amount - fv_of_principal

    if remaining_target <= 0:
        return 0.0

    if r == 0:
        return remaining_target / n

    annuity_factor = ((1 + r) ** n - 1) / r
    return remaining_target / annuity_factor
