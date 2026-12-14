-- ============================================================================
-- File: 04_plsql_budget_check.sql
-- Description: PL/SQL Stored Procedure & Trigger for Automated Budget Breach
--              Detection and Alert Flagging
-- ============================================================================

SET SERVEROUTPUT ON;

-- 1. Stored Procedure: Evaluate Category & Total Monthly Spend Against Limits
CREATE OR REPLACE PROCEDURE SP_CHECK_MONTHLY_BUDGET (
    p_billing_month IN VARCHAR2
) AS
    CURSOR cur_cat_spend IS
        SELECT
            b.budget_id,
            c.category_name,
            b.monthly_limit_inr,
            NVL(SUM(f.amount_inr), 0) AS actual_spend_inr
        FROM BUDGET_LIMITS b
        JOIN DIM_CATEGORY c ON b.category_id = c.category_id
        LEFT JOIN DIM_DATE d ON d.billing_month = b.billing_month
        LEFT JOIN FACT_EXPENSES f ON f.category_id = b.category_id AND f.date_key = d.date_key
        WHERE b.billing_month = p_billing_month
        GROUP BY b.budget_id, c.category_name, b.monthly_limit_inr
        ORDER BY actual_spend_inr DESC;

    v_status       VARCHAR2(15);
    v_util_pct     NUMBER(6,2);
    v_total_actual NUMBER(10,2) := 0;
    v_total_limit  NUMBER(10,2) := 0;
BEGIN
    DBMS_OUTPUT.PUT_LINE('====================================================================');
    DBMS_OUTPUT.PUT_LINE('PL/SQL BUDGET AUDIT REPORT FOR BILLING MONTH: ' || p_billing_month);
    DBMS_OUTPUT.PUT_LINE('====================================================================');

    FOR rec IN cur_cat_spend LOOP
        v_util_pct := ROUND((rec.actual_spend_inr / rec.monthly_limit_inr) * 100, 2);

        IF rec.actual_spend_inr > rec.monthly_limit_inr THEN
            v_status := 'BREACH';
        ELSIF rec.actual_spend_inr >= (0.85 * rec.monthly_limit_inr) THEN
            v_status := 'WARNING';
        ELSE
            v_status := 'WITHIN BUDGET';
        END IF;

        UPDATE BUDGET_LIMITS
           SET alert_status = v_status,
               last_checked_ts = SYSTIMESTAMP
         WHERE budget_id = rec.budget_id;

        v_total_actual := v_total_actual + rec.actual_spend_inr;
        v_total_limit  := v_total_limit + rec.monthly_limit_inr;

        DBMS_OUTPUT.PUT_LINE(
            RPAD(rec.category_name, 22) || ' | Actual: Rs.' ||
            LPAD(TO_CHAR(rec.actual_spend_inr, '99,990.00'), 10) || ' | Limit: Rs.' ||
            LPAD(TO_CHAR(rec.monthly_limit_inr, '99,990.00'), 10) || ' | ' ||
            RPAD(v_status, 14) || ' (' || v_util_pct || '%)'
        );
    END LOOP;

    DBMS_OUTPUT.PUT_LINE('--------------------------------------------------------------------');
    DBMS_OUTPUT.PUT_LINE(
        'OVERALL MONTH TOTAL    | Actual: Rs.' ||
        LPAD(TO_CHAR(v_total_actual, '99,990.00'), 10) || ' | Cap:   Rs.' ||
        LPAD(TO_CHAR(v_total_limit, '99,990.00'), 10) || ' | ' ||
        CASE
            WHEN v_total_actual > v_total_limit THEN 'BREACH (+Rs.' || TO_CHAR(v_total_actual - v_total_limit, '9,990.00') || ')'
            WHEN v_total_actual >= 0.85 * v_total_limit THEN 'WARNING'
            ELSE 'WITHIN BUDGET'
        END
    );
    COMMIT;
END SP_CHECK_MONTHLY_BUDGET;
/

-- 2. Trigger: Real-Time Budget Check on New Expense Insert
CREATE OR REPLACE TRIGGER TRG_EXPENSE_BUDGET_AUDIT
AFTER INSERT ON FACT_EXPENSES
FOR EACH ROW
DECLARE
    v_billing_month VARCHAR2(7);
    v_limit_inr     NUMBER(10,2);
    v_current_spend NUMBER(10,2);
    v_new_status    VARCHAR2(15);
BEGIN
    SELECT billing_month INTO v_billing_month
      FROM DIM_DATE
     WHERE date_key = :NEW.date_key;

    SELECT monthly_limit_inr INTO v_limit_inr
      FROM BUDGET_LIMITS
     WHERE category_id = :NEW.category_id
       AND billing_month = v_billing_month;

    SELECT NVL(SUM(f.amount_inr), 0) INTO v_current_spend
      FROM FACT_EXPENSES f
      JOIN DIM_DATE d ON f.date_key = d.date_key
     WHERE f.category_id = :NEW.category_id
       AND d.billing_month = v_billing_month;

    IF v_current_spend > v_limit_inr THEN
        v_new_status := 'BREACH';
    ELSIF v_current_spend >= 0.85 * v_limit_inr THEN
        v_new_status := 'WARNING';
    ELSE
        v_new_status := 'WITHIN BUDGET';
    END IF;

    UPDATE BUDGET_LIMITS
       SET alert_status = v_new_status,
           last_checked_ts = SYSTIMESTAMP
     WHERE category_id = :NEW.category_id
       AND billing_month = v_billing_month;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        NULL; -- Skip if budget row not configured yet
END TRG_EXPENSE_BUDGET_AUDIT;
/

-- 3. Execute Audit Across All 6 Billing Months (Jul 2026 - Dec 2026)
BEGIN
    SP_CHECK_MONTHLY_BUDGET('2026-07');
    SP_CHECK_MONTHLY_BUDGET('2026-08');
    SP_CHECK_MONTHLY_BUDGET('2026-09');
    SP_CHECK_MONTHLY_BUDGET('2026-10');
    SP_CHECK_MONTHLY_BUDGET('2026-11');
    SP_CHECK_MONTHLY_BUDGET('2026-12');
END;
/
