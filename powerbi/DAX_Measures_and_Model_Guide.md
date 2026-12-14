# Power BI Data Model & DAX Measures Guide

## 1. Data Connection
- **Source View:** `V_MONTHLY_EXPENSE_DASHBOARD` (Oracle Database) or `data/personal_expenses_cleaned.csv`
- **Model Type:** Star Schema (`FACT_EXPENSES` linked to `DIM_CATEGORY`, `DIM_DATE`, `DIM_PAYMENT_MODE`, and `BUDGET_LIMITS`)

## 2. Core DAX Measures

```dax
Total Net Spend = SUM(FACT_EXPENSES[amount_inr])

Gross Debit Spend =
CALCULATE(
    SUM(FACT_EXPENSES[amount_inr]),
    FACT_EXPENSES[txn_type] = "DEBIT"
)

Total Refunds =
CALCULATE(
    SUM(FACT_EXPENSES[amount_inr]),
    FACT_EXPENSES[txn_type] = "REFUND"
)

Monthly Budget Cap = SUM(BUDGET_LIMITS[monthly_limit_inr])

Budget Variance = [Monthly Budget Cap] - [Total Net Spend]

Budget Utilization % =
DIVIDE([Total Net Spend], [Monthly Budget Cap], 0)

PLSQL Breach Alerts =
CALCULATE(
    COUNTROWS(BUDGET_LIMITS),
    BUDGET_LIMITS[alert_status] = "BREACH"
)
```

## 3. Visual Layout & Slicers
- **Top KPI Strip:** Total Net Spend (`₹1,00,604`), Avg Monthly Spend (`₹16,767`), Total Refunds (`-₹2,274`), PL/SQL Breach Alerts (`7 Category Breaches / 1 Overall Month Breach`), Primary Payment Mode (`UPI - 71.0%`).
- **Category Spend Donut Chart:** Net spend distribution across all 7 categories.
- **Monthly Trend Line Chart:** Monthly net spend trajectory against the `₹20,600` monthly budget threshold line.
- **Payment Mode Horizontal Bar:** Net spend split across UPI, Card, Cash, and Amazon Pay.
- **PL/SQL Breach Matrix Table:** Displays category-month combinations flagged as `BREACH` by `SP_CHECK_MONTHLY_BUDGET`.
- **Left Slicer Pane:** Billing Month, Payment Mode, PL/SQL Budget Status, plus drill-down hierarchy (`Year > Billing Month > Category > Merchant > Transaction ID`).
