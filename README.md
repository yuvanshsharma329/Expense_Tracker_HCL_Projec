# Personal Expense Tracker and Budget Dashboard

**Student:** Yuvansh Sharma (B.Tech CSE, 2nd Year / Sem III, Section CSE-36)  
**Roll No.:** 2500320101366 | **Admission No.:** 25B01010481  
**Institution:** ABES Engineering College, Ghaziabad  
**Batch:** `ABES_OND26_2nd year_Data Analytics_CSE2+CSE3_Batch 09`  
**Live Interactive Web Dashboard:** [https://yuvanshsharma329.github.io/Expense_Tracker_HCL_Project/](https://yuvanshsharma329.github.io/Expense_Tracker_HCL_Project/)

---

## Dashboard Preview

![Power BI Dashboard View](docs/powerbi_dashboard_view.png)

---

## ETL Architecture & Oracle Star Schema

![ETL Architecture and Star Schema](docs/er_star_schema.png)

---

## Budget Breach & Reconciliation Analysis

![Budget Breach Charts](docs/budget_breach_charts.png)

---

## Project Overview
An end-to-end personal finance analytics pipeline built using **Python (`pandas`)**, **Oracle SQL & PL/SQL**, and **Power BI**. The system ingests raw UPI/card/cash transaction logs, cleans inconsistent date formats, auto-categorises unlabelled expenses via keyword rules, reconciles refunds, flags monthly budget breaches in Oracle PL/SQL, and visualises spending patterns in an interactive dashboard.

## Repository Structure

```text
Expense_Tracker_HCL_Project/
├── index.html                             # Interactive browser dashboard (GitHub Pages ready)
├── README.md                              # Project documentation & visual previews
├── requirements.txt                       # Python dependencies
├── .gitignore
├── data/
│   ├── personal_expenses_raw.csv          # 212 raw transactions (Jul 2026 - Dec 2026)
│   └── personal_expenses_cleaned.csv      # Cleaned & reconciled dataset
├── python/
│   ├── expense_etl_pipeline.py            # Date parsing, keyword categorisation & reconciliation
│   └── generate_dashboard_charts.py       # Reproduces ER diagram & budget breach visuals
├── sql/
│   ├── 01_schema_ddl.sql                  # Oracle star-schema DDL & constraints
│   ├── 02_seed_dimensions_and_load.sql    # Dimension seeds & 212 fact INSERT statements
│   ├── 03_analytical_queries_and_views.sql# Power BI view & SQL window-function queries
│   └── 04_plsql_budget_check.sql          # SP_CHECK_MONTHLY_BUDGET procedure & audit trigger
├── powerbi/
│   └── DAX_Measures_and_Model_Guide.md    # Power BI model schema & DAX measure formulas
└── docs/
    ├── er_star_schema.png                 # ETL architecture & star-schema diagram
    ├── powerbi_dashboard_view.png         # Power BI dashboard layout preview
    └── budget_breach_charts.png           # Category & monthly reconciliation charts
```

## Key Reconciliation & Audit Metrics (Jul 2026 – Dec 2026)
- **Total Transactions Processed:** 212 (`208 DEBIT`, `4 REFUND`)
- **Uncategorised Rows Auto-Mapped:** 24 rows resolved with `0` remaining uncategorised
- **Gross Debit Spend:** `₹1,02,877.93`
- **Refunds Reconciled:** `-₹2,274.00`
- **Net Reconciled Spend:** `₹1,00,603.93` (`0.00%` variance across Python, Oracle SQL, and Power BI)
- **Monthly Budget Cap:** `₹20,600.00 / month`
- **PL/SQL Breach Detection:** Flagged **October 2026** (`₹22,613.36`, `+₹2,013.36` over cap) along with 7 category-level monthly breaches (`Shopping & Groceries`, `Transport`, and `Rent & Utilities`).
