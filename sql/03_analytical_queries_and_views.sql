-- ============================================================================
-- File: 03_analytical_queries_and_views.sql
-- Description: Reporting Views for Power BI & Analytical Window Queries
-- ============================================================================

-- 1. Consolidated View for Power BI Dashboard Direct Import
CREATE OR REPLACE VIEW V_MONTHLY_EXPENSE_DASHBOARD AS
SELECT
    f.txn_id,
    d.full_date           AS expense_date,
    d.billing_month,
    d.day_of_week,
    d.is_month_end,
    c.category_name,
    c.expense_nature,
    p.mode_name           AS payment_mode,
    p.channel_type,
    f.merchant_desc,
    f.txn_type,
    f.amount_inr,
    f.is_auto_categorised,
    b.monthly_limit_inr   AS category_budget_limit,
    b.alert_status        AS plsql_alert_status
FROM FACT_EXPENSES f
JOIN DIM_DATE d         ON f.date_key = d.date_key
JOIN DIM_CATEGORY c     ON f.category_id = c.category_id
JOIN DIM_PAYMENT_MODE p ON f.mode_id = p.mode_id
LEFT JOIN BUDGET_LIMITS b
       ON f.category_id = b.category_id
      AND d.billing_month = b.billing_month;

-- 2. Monthly Reconciliation Query (Gross Debit vs. Refunds vs. Net Spend)
SELECT
    d.billing_month,
    COUNT(f.txn_id)                                              AS total_txns,
    SUM(CASE WHEN f.txn_type = 'DEBIT'  THEN f.amount_inr ELSE 0 END) AS gross_debit_inr,
    SUM(CASE WHEN f.txn_type = 'REFUND' THEN f.amount_inr ELSE 0 END) AS refunds_inr,
    SUM(f.amount_inr)                                            AS net_spend_inr,
    20600.00                                                     AS monthly_budget_cap,
    20600.00 - SUM(f.amount_inr)                                 AS budget_variance_inr
FROM FACT_EXPENSES f
JOIN DIM_DATE d ON f.date_key = d.date_key
GROUP BY d.billing_month
ORDER BY d.billing_month;

-- 3. Window Function Analysis: Running Cumulative Spend & MoM Growth %
WITH monthly_totals AS (
    SELECT
        d.billing_month,
        SUM(f.amount_inr) AS net_spend
    FROM FACT_EXPENSES f
    JOIN DIM_DATE d ON f.date_key = d.date_key
    GROUP BY d.billing_month
)
SELECT
    billing_month,
    net_spend,
    SUM(net_spend) OVER (ORDER BY billing_month) AS cumulative_spend_inr,
    LAG(net_spend) OVER (ORDER BY billing_month) AS prev_month_spend_inr,
    ROUND(
        (net_spend - LAG(net_spend) OVER (ORDER BY billing_month))
        / NULLIF(LAG(net_spend) OVER (ORDER BY billing_month), 0) * 100,
        2
    ) AS mom_change_pct
FROM monthly_totals
ORDER BY billing_month;

-- 4. Category Spend Ranking & Percentage Share
SELECT
    c.category_name,
    COUNT(f.txn_id) AS txn_count,
    SUM(f.amount_inr) AS total_net_spend_inr,
    ROUND(SUM(f.amount_inr) * 100.0 / SUM(SUM(f.amount_inr)) OVER (), 2) AS spend_share_pct,
    RANK() OVER (ORDER BY SUM(f.amount_inr) DESC) AS spend_rank
FROM FACT_EXPENSES f
JOIN DIM_CATEGORY c ON f.category_id = c.category_id
GROUP BY c.category_name
ORDER BY spend_rank;
