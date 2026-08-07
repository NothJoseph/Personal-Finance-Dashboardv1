# Personal Finance Dashboard

A personal finance dashboard built with Python and Streamlit for tracking income, expenses, budgets, investments, and net worth.

This is my first portfolio project, built to practice Python, data analysis, financial calculations, testing, and building a simple web application.

## Features

* **Dashboard** — View income, expenses, spending by category, and monthly trends.
* **Transactions** — Add and track income and expenses using CSV storage.
* **Budgets** — Set monthly spending targets and compare them with actual spending.
* **Investment Calculator** — Project investment growth with compound returns and monthly contributions.
* **Net Worth** — Track assets and liabilities over time and view changes in net worth.

## Tech Stack

* **Python**
* **Streamlit** — Web application
* **Pandas** — Data processing
* **Matplotlib** — Charts and visualizations
* **Pytest** — Testing
* **CSV** — Local data storage

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/personal-finance-dashboard.git
cd personal-finance-dashboard
```

### 2. Create a virtual environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

The application will be available at:

```text
http://localhost:8501
```

## Project Structure

```text
personal-finance-dashboard/
├── app.py
├── modules/
│   ├── data_manager.py
│   ├── investment_calculator.py
│   └── visualizations.py
├── tests/
│   └── test_investment_calculator.py
├── data/
│   ├── transactions.csv
│   └── networth_history.csv
├── .streamlit/
│   └── config.toml
├── requirements.txt
└── README.md
```

### Structure Overview

* `app.py` — Main Streamlit application and user interface.
* `data_manager.py` — Handles transaction and net worth data.
* `investment_calculator.py` — Contains investment and compound-growth calculations.
* `visualizations.py` — Builds charts used throughout the dashboard.
* `tests/` — Automated tests for core calculations.
* `data/` — Sample data used by the application.

The project keeps the UI, data handling, calculations, and visualizations in separate files so each part can be developed and tested independently.

## Testing

Run the test suite with:

```bash
pytest -v
```

Current tests cover the investment calculations, including compound-growth projections and required monthly contributions.

## Data & Privacy

The repository includes sample financial data so the application can be used immediately after setup.

**Do not commit personal financial information to a public repository.**

If you use the application with your own income, expenses, or net worth data, add the corresponding files to `.gitignore` before committing them.

## Roadmap

* [x] Add investment calculation tests
* [ ] Add tests for data management
* [ ] Persist budget targets
* [ ] Add recurring transactions
* [ ] Add monthly PDF reports
* [ ] Replace CSV storage with SQLite
* [ ] Deploy a live version with Streamlit Community Cloud

## Purpose

This project is part of my ongoing work to build practical programming and financial analysis skills. Future projects will build on this foundation with more advanced data analysis, financial modeling, and quantitative techniques.
