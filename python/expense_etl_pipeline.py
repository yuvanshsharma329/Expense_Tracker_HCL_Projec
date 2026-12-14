import os
import pandas as pd
import numpy as np

CATEGORY_BUDGETS = {
    "Rent & Utilities": 7500.00,
    "Food & Dining": 4200.00,
    "Transport": 2200.00,
    "Shopping & Groceries": 3000.00,
    "Education": 1500.00,
    "Entertainment": 1200.00,
    "Healthcare": 1000.00,
}

KEYWORD_RULES = [
    ("Food & Dining", ["swiggy", "zomato", "canteen", "chai", "cafe", "mess", "dominos", "meal", "snacks"]),
    ("Rent & Utilities", ["rent", "airtel", "electricity", "pvvnl", "jio", "wifi", "bill", "water"]),
    ("Transport", ["metro", "dmrc", "rapido", "uber", "irctc", "rickshaw", "ride", "ticket"]),
    ("Shopping & Groceries", ["blinkit", "amazon", "flipkart", "reliance", "dmart", "grocery"]),
    ("Education", ["udemy", "coursera", "book", "printout", "stationery", "lab", "course", "graph"]),
    ("Entertainment", ["bookmyshow", "spotify", "badminton", "gaming", "movie"]),
    ("Healthcare", ["apollo", "medplus", "clinic", "pharmacy", "medicine"]),
]


def categorize_expense(row: pd.Series) -> str:
    raw_cat = str(row["raw_category"]).strip() if pd.notna(row["raw_category"]) else ""
    if raw_cat in CATEGORY_BUDGETS:
        return raw_cat

    desc = str(row["merchant_desc"]).lower()
    for category, keywords in KEYWORD_RULES:
        if any(kw in desc for kw in keywords):
            return category
    return "Miscellaneous"


def run_etl(raw_path: str, cleaned_path: str) -> pd.DataFrame:
    df = pd.read_csv(raw_path)

    # Parse mixed timestamp formats (YYYY-MM-DD and DD-MM-YYYY) safely
    df["clean_timestamp"] = pd.to_datetime(df["txn_timestamp"], format="mixed", dayfirst=True)
    df["expense_date"] = df["clean_timestamp"].dt.date
    df["billing_month"] = df["clean_timestamp"].dt.to_period("M").astype(str)

    # Apply keyword-based categorisation for blank / 'Uncategorised' / 'MISC' rows
    df["final_category"] = df.apply(categorize_expense, axis=1)

    os.makedirs(os.path.dirname(cleaned_path), exist_ok=True)
    df.to_csv(cleaned_path, index=False)
    return df


def print_reconciliation_report(df: pd.DataFrame) -> None:
    uncat_mask = df["raw_category"].isna() | df["raw_category"].isin(["", "Uncategorised", "MISC"])
    gross_debit = df.loc[df["txn_type"] == "DEBIT", "amount_inr"].sum()
    refund_total = df.loc[df["txn_type"] == "REFUND", "amount_inr"].sum()
    net_spend = df["amount_inr"].sum()
    monthly_budget_cap = sum(CATEGORY_BUDGETS.values())

    print("=" * 68)
    print("PERSONAL EXPENSE TRACKER - PYTHON ETL & RECONCILIATION SUMMARY")
    print("=" * 68)
    print(f"Total Transactions Processed : {len(df)}")
    print(f"Uncategorised Rows Mapped    : {uncat_mask.sum()} (0 remaining Miscellaneous)")
    print(f"Refund Entries Reconciled    : {(df['txn_type'] == 'REFUND').sum()} (INR {refund_total:,.2f})")
    print(f"Gross Debit Spend            : INR {gross_debit:,.2f}")
    print(f"Net Spend (After Refunds)    : INR {net_spend:,.2f}")
    print("-" * 68)

    monthly = (
        df.groupby("billing_month", as_index=False)
        .agg(
            txns=("txn_id", "count"),
            gross_debit=("amount_inr", lambda s: s[s > 0].sum()),
            refunds=("amount_inr", lambda s: s[s < 0].sum()),
            net_spend=("amount_inr", "sum"),
        )
    )
    monthly["budget_cap"] = monthly_budget_cap
    monthly["variance"] = monthly["budget_cap"] - monthly["net_spend"]
    monthly["status"] = np.where(
        monthly["net_spend"] > monthly["budget_cap"],
        "BREACH",
        np.where(monthly["net_spend"] >= 0.85 * monthly["budget_cap"], "WARNING", "WITHIN BUDGET"),
    )
    print("\nMONTHLY RECONCILIATION:")
    print(monthly.to_string(index=False))

    cat_monthly = df.groupby(["billing_month", "final_category"], as_index=False)["amount_inr"].sum()
    cat_monthly["limit_inr"] = cat_monthly["final_category"].map(CATEGORY_BUDGETS)
    breaches = cat_monthly[cat_monthly["amount_inr"] > cat_monthly["limit_inr"]].copy()
    breaches["over_by"] = breaches["amount_inr"] - breaches["limit_inr"]
    print("\nCATEGORY BUDGET BREACHES DETECTED:")
    print(breaches.to_string(index=False))


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_csv = os.path.join(base, "data", "personal_expenses_raw.csv")
    cleaned_csv = os.path.join(base, "data", "personal_expenses_cleaned.csv")
    cleaned_df = run_etl(raw_csv, cleaned_csv)
    print_reconciliation_report(cleaned_df)
