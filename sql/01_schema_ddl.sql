-- ============================================================================
-- File: 01_schema_ddl.sql
-- Project: Personal Expense Tracker and Budget Dashboard
-- Author: Yuvansh Sharma (B.Tech CSE, Sem III, Section CSE-36)
-- Database: Oracle 19c / 21c XE
-- ============================================================================

-- Drop existing objects if re-running setup
BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW V_MONTHLY_EXPENSE_DASHBOARD';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE FACT_EXPENSES CASCADE CONSTRAINTS';
    EXECUTE IMMEDIATE 'DROP TABLE BUDGET_LIMITS CASCADE CONSTRAINTS';
    EXECUTE IMMEDIATE 'DROP TABLE DIM_CATEGORY CASCADE CONSTRAINTS';
    EXECUTE IMMEDIATE 'DROP TABLE DIM_DATE CASCADE CONSTRAINTS';
    EXECUTE IMMEDIATE 'DROP TABLE DIM_PAYMENT_MODE CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

-- 1. Dimension Table: Expense Categories
CREATE TABLE DIM_CATEGORY (
    category_id      NUMBER(4)      PRIMARY KEY,
    category_name    VARCHAR2(40)   NOT NULL UNIQUE,
    expense_nature   VARCHAR2(15)   NOT NULL CHECK (expense_nature IN ('Essential', 'Discretionary', 'Academic')),
    keyword_pattern  VARCHAR2(150)  NOT NULL
);

-- 2. Dimension Table: Calendar Dates
CREATE TABLE DIM_DATE (
    date_key         NUMBER(8)      PRIMARY KEY, -- YYYYMMDD format
    full_date        DATE           NOT NULL UNIQUE,
    billing_month    VARCHAR2(7)    NOT NULL,        -- YYYY-MM format
    day_of_week      VARCHAR2(12)   NOT NULL,
    is_month_end     CHAR(1)        DEFAULT 'N' CHECK (is_month_end IN ('Y', 'N'))
);

-- 3. Dimension Table: Payment Modes
CREATE TABLE DIM_PAYMENT_MODE (
    mode_id          NUMBER(4)      PRIMARY KEY,
    mode_name        VARCHAR2(25)   NOT NULL UNIQUE,
    channel_type     VARCHAR2(20)   NOT NULL
);

-- 4. Reference & Alert Table: Monthly Category Budget Limits
CREATE TABLE BUDGET_LIMITS (
    budget_id          NUMBER(6)      PRIMARY KEY,
    category_id        NUMBER(4)      NOT NULL REFERENCES DIM_CATEGORY(category_id),
    billing_month      VARCHAR2(7)    NOT NULL,
    monthly_limit_inr  NUMBER(10,2)   NOT NULL CHECK (monthly_limit_inr > 0),
    alert_status       VARCHAR2(15)   DEFAULT 'WITHIN BUDGET'
                                      CHECK (alert_status IN ('WITHIN BUDGET', 'WARNING', 'BREACH')),
    last_checked_ts    TIMESTAMP      DEFAULT SYSTIMESTAMP,
    CONSTRAINT uq_budget_cat_month UNIQUE (category_id, billing_month)
);

-- 5. Central Fact Table: Personal Expense & Refund Transactions
CREATE TABLE FACT_EXPENSES (
    txn_id               VARCHAR2(15)   PRIMARY KEY,
    category_id          NUMBER(4)      NOT NULL REFERENCES DIM_CATEGORY(category_id),
    date_key             NUMBER(8)      NOT NULL REFERENCES DIM_DATE(date_key),
    mode_id              NUMBER(4)      NOT NULL REFERENCES DIM_PAYMENT_MODE(mode_id),
    merchant_desc        VARCHAR2(120)  NOT NULL,
    txn_type             VARCHAR2(10)   NOT NULL CHECK (txn_type IN ('DEBIT', 'REFUND')),
    amount_inr           NUMBER(10,2)   NOT NULL,
    is_auto_categorised  CHAR(1)        DEFAULT 'N' CHECK (is_auto_categorised IN ('Y', 'N')),
    created_ts           TIMESTAMP      DEFAULT SYSTIMESTAMP,
    CONSTRAINT chk_txn_sign CHECK (
        (txn_type = 'DEBIT' AND amount_inr > 0) OR
        (txn_type = 'REFUND' AND amount_inr < 0)
    )
);

-- Performance Indexes for Star-Schema Joins & Slicers
CREATE INDEX idx_fact_cat_id   ON FACT_EXPENSES(category_id);
CREATE INDEX idx_fact_date_key ON FACT_EXPENSES(date_key);
CREATE INDEX idx_fact_mode_id  ON FACT_EXPENSES(mode_id);
CREATE INDEX idx_dim_date_mon  ON DIM_DATE(billing_month);
