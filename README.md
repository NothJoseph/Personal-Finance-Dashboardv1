# Personal Finance Dashboard

DESCRIPTION SOON

## Features

- **Dashboard** — income/expense summary, monthly bar chart, category pie chart
- **Add Transaction** — log income or expenses to a persistent CSV "database"
- **Budget Categories** — set monthly targets, compare against actual spending
- **Investment Calculator** — compound growth projection with monthly contributions, plus a "solve for required monthly contribution" tool
- **Net Worth Tracker** — log assets/liabilities over time, view the trend

## Setup

```bash
git clone https://github.com/<your-username>/personal-finance-dashboard.git
cd personal-finance-dashboard
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens automatically at `http://localhost:8501`.

## Project structure

```
personal-finance-dashboard/
├── app.py                          # Streamlit UI — the only file that imports streamlit
├── modules/
│   ├── data_manager.py             # CSV read/write, summaries, groupbys
│   ├── investment_calculator.py    # Pure compound-growth math
│   └── visualizations.py           # Matplotlib figure builders
├── tests/
│   └── test_investment_calculator.py  # Unit tests for the growth/goal-seeking math
├── data/
│   ├── transactions.csv            # Sample seed data — replace with your own
│   └── networth_history.csv
├── .streamlit/config.toml          # App theme
└── requirements.txt
```

### Why this structure? (STILL IN THE WORKS)

The project is split into three layers on purpose:

1. **Data layer** (`data_manager.py`) — knows how to read/write CSVs and
   compute summaries. No Streamlit imports here.
2. **Logic layer** (`investment_calculator.py`) — pure functions: same
   input always gives the same output, no file I/O, no UI. This is what
   makes them trivially unit-testable.
3. **Presentation layer** (`app.py`, `visualizations.py`) — renders the
   above to the screen.

Streamlit reruns your entire script on every interaction, which makes it
tempting to write everything as one long procedural script. That works for
a demo, but it means calculation bugs and UI bugs live in the same 400-line
file, and you can't test your math without launching a browser. Keeping
modules Streamlit-agnostic means:

- You can `import modules.investment_calculator as calc` in a Jupyter
  notebook or a `pytest` file and test the math directly.
- If you ever rebuild the front end in Flask, Django, or React+FastAPI
  instead of Streamlit, only `app.py` needs to change.

## Running the tests

```bash
pytest -v
```

`tests/test_investment_calculator.py` covers the compound-growth projection
and the goal-seeking ("how much do I need to save monthly?") calculation,
including a round-trip test that checks the two functions agree with each
other — feed the required contribution back into the projector and confirm
it actually lands on the target. Testing lives on `investment_calculator.py`
first because it's pure math with no file I/O or UI dependency, which makes
it the cheapest place in the codebase to test and the place where a silent
bug would be most consequential (wrong numbers shown to every user, with no
crash to reveal it).

## A note on the real financial data

(I will add this later)

## Roadmap ideas

- [x] Add `pytest` unit tests for `investment_calculator.py`
- [ ] Add unit tests for `data_manager.py`
- [ ] Persist budget targets to CSV instead of session state (survive app restarts)
- [ ] Add recurring transaction support (e.g. auto-log rent every month)
- [ ] Export a monthly summary to PDF
- [ ] Swap CSV storage for SQLite once transaction volume grows
- [ ] Deploy to Streamlit Community Cloud for a live demo link
