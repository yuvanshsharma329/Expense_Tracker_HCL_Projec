import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8


def generate_er_diagram(out_path: str) -> None:
    fig, ax = plt.subplots(figsize=(11.5, 6.2), dpi=220)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 58)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(50, 55.2, "End-to-End ETL Architecture & Oracle Star-Schema Data Model",
            ha="center", va="center", fontsize=14, fontweight="bold", color="#0F172A")
    ax.text(50, 52.6, "Personal Expense Tracker & Budget Dashboard  |  Python -> Oracle SQL/PL-SQL -> Power BI",
            ha="center", va="center", fontsize=9.5, color="#475569")

    stages = [
        (4,  "1. Raw Bank / UPI CSV", "personal_expenses_raw.csv\n212 txns (Jul-Dec 2026)", "#EFF6FF", "#2563EB"),
        (29, "2. Python ETL & Rules", "pandas cleaning, date parse,\nregex auto-categorisation", "#ECFDF5", "#059669"),
        (54, "3. Oracle DB & PL/SQL", "Star-schema tables, views,\nSP_CHECK_MONTHLY_BUDGET", "#FEF3C7", "#D97706"),
        (79, "4. Power BI Dashboard", "KPI cards, donut, trend line,\ninteractive slicers & drilldown", "#F3E8FF", "#7C3AED"),
    ]
    for x, title, sub, bg, border in stages:
        box = patches.FancyBboxPatch((x, 42.5), 17, 7.2, boxstyle="round,pad=0.5,rounding_size=1.0",
                                     facecolor=bg, edgecolor=border, linewidth=1.6)
        ax.add_patch(box)
        ax.text(x + 8.5, 47.7, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color="#0F172A")
        ax.text(x + 8.5, 44.6, sub, ha="center", va="center", fontsize=7.5, color="#334155")

    for ax_x in [21.8, 46.8, 71.8]:
        ax.annotate("", xy=(ax_x + 6.4, 46.1), xytext=(ax_x, 46.1),
                    arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.8, color="#475569"))

    ax.plot([3, 97], [39.8, 39.8], color="#E2E8F0", linestyle="--", linewidth=1.1)
    ax.text(50, 38.0, "ORACLE RELATIONAL STAR SCHEMA (3NF / DIMENSIONAL MODEL)",
            ha="center", va="center", fontsize=9.5, fontweight="bold", color="#1E293B")

    def draw_table(x, y, w, h, header, fields, header_color="#1E3A8A", body_color="#F8FAFC"):
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.6",
                                      facecolor=body_color, edgecolor=header_color, linewidth=1.4)
        ax.add_patch(rect)
        hdr_h = 3.2
        hdr = patches.FancyBboxPatch((x, y + h - hdr_h), w, hdr_h, boxstyle="round,pad=0.2,rounding_size=0.6",
                                     facecolor=header_color, edgecolor=header_color, linewidth=1.0)
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - hdr_h / 2, header, ha="center", va="center",
                fontsize=8.5, fontweight="bold", color="white")
        step = (h - hdr_h - 0.8) / len(fields)
        for idx, f in enumerate(fields):
            fy = y + h - hdr_h - 0.9 - idx * step
            weight = "bold" if ("PK" in f or "FK" in f) else "normal"
            col = "#0F172A" if "PK" in f else ("#1D4ED8" if "FK" in f else "#334155")
            ax.text(x + 0.9, fy, f, ha="left", va="center", fontsize=7.3, fontweight=weight, color=col)

    draw_table(36.5, 9.5, 27, 25.5, "FACT_EXPENSES (Fact Table)", [
        "PK  txn_id VARCHAR2(15)",
        "FK  category_id NUMBER(4)",
        "FK  date_key NUMBER(8)",
        "FK  mode_id NUMBER(4)",
        "     merchant_desc VARCHAR2(120)",
        "     txn_type VARCHAR2(10)",
        "     amount_inr NUMBER(10,2)",
        "     is_auto_categorised CHAR(1)",
        "     created_ts TIMESTAMP"
    ], header_color="#0F172A", body_color="#F1F5F9")

    draw_table(3.5, 21.5, 25, 13.5, "DIM_CATEGORY", [
        "PK  category_id NUMBER(4)",
        "     category_name VARCHAR2(40)",
        "     expense_nature VARCHAR2(15)",
        "     keyword_pattern VARCHAR2(150)"
    ], header_color="#1E40AF")

    draw_table(3.5, 3.0, 25, 14.5, "BUDGET_LIMITS & ALERTS", [
        "PK  budget_id NUMBER(6)",
        "FK  category_id NUMBER(4)",
        "     billing_month VARCHAR2(7)",
        "     monthly_limit_inr NUMBER(10,2)",
        "     alert_status VARCHAR2(15)"
    ], header_color="#B45309", body_color="#FFFBEB")

    draw_table(71.5, 21.5, 25, 13.5, "DIM_DATE", [
        "PK  date_key NUMBER(8)",
        "     full_date DATE",
        "     billing_month VARCHAR2(7)",
        "     day_of_week VARCHAR2(12)",
        "     is_month_end CHAR(1)"
    ], header_color="#047857")

    draw_table(71.5, 4.5, 25, 12.5, "DIM_PAYMENT_MODE", [
        "PK  mode_id NUMBER(4)",
        "     mode_name VARCHAR2(25)",
        "     channel_type VARCHAR2(20)"
    ], header_color="#6D28D9")

    ax.plot([28.7, 36.3], [28.5, 28.5], color="#1E40AF", lw=1.5)
    ax.plot([16.0, 16.0], [21.3, 17.7], color="#B45309", lw=1.5)
    ax.plot([63.7, 71.3], [27.0, 27.0], color="#047857", lw=1.5)
    ax.plot([63.7, 71.3], [12.0, 12.0], color="#6D28D9", lw=1.5)

    plt.tight_layout(pad=0.3)
    plt.savefig(out_path, dpi=220)
    plt.close()


def generate_budget_charts(df: pd.DataFrame, out_path: str) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")

    cat_order = ["Rent & Utilities", "Shopping & Groceries", "Food & Dining", "Transport",
                 "Entertainment", "Education", "Healthcare"]
    short_names = ["Rent &\nUtilities", "Shopping &\nGroceries", "Food &\nDining", "Transport",
                   "Entertain-\nment", "Education", "Health-\ncare"]
    budget_vals = [7500, 3000, 4200, 2200, 1200, 1500, 1000]
    cat_m_grp = df.groupby(["final_category", "billing_month"])["amount_inr"].sum().reset_index()
    avg_vals = [cat_m_grp[cat_m_grp["final_category"] == c]["amount_inr"].mean() for c in cat_order]
    max_vals = [cat_m_grp[cat_m_grp["final_category"] == c]["amount_inr"].max() for c in cat_order]

    x = np.arange(len(cat_order))
    w = 0.27
    ax1.bar(x - w, budget_vals, width=w, label="Monthly Budget Cap", color="#94A3B8")
    ax1.bar(x, avg_vals, width=w, label="6-Month Avg Spend", color="#2563EB")
    bars_max = ax1.bar(x + w, max_vals, width=w, label="Peak Single-Month Spend", color="#F59E0B")

    for idx, b in enumerate(bars_max):
        if max_vals[idx] > budget_vals[idx]:
            b.set_color("#DC2626")
            ax1.text(b.get_x() + b.get_width() / 2, max_vals[idx] + 180, "BREACH",
                     ha="center", fontsize=6.5, fontweight="bold", color="#DC2626")

    ax1.set_xticks(x)
    ax1.set_xticklabels(short_names, fontsize=7.8)
    ax1.set_ylabel("INR (Rs.)", fontsize=8.5, fontweight="bold", color="#334155")
    ax1.set_title("Category Budget Cap vs. Average & Peak Monthly Spend", fontsize=10, fontweight="bold", color="#0F172A")
    ax1.set_ylim(0, 9200)
    ax1.legend(fontsize=7.6, frameon=True, facecolor="#F8FAFC")
    ax1.grid(axis="y", linestyle=":", alpha=0.6)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    m_df = df.groupby("billing_month").agg(
        gross=("amount_inr", lambda s: s[s > 0].sum()),
        refund=("amount_inr", lambda s: abs(s[s < 0].sum())),
        net=("amount_inr", "sum")
    ).reset_index()

    xm = np.arange(len(m_df))
    ax2.bar(xm - 0.18, m_df["gross"], width=0.35, label="Gross Debit Spend", color="#60A5FA")
    ax2.bar(xm + 0.18, m_df["net"], width=0.35, label="Net Spend (After Refunds)", color="#1E3A8A")
    ax2.axhline(20600, color="#DC2626", linestyle="--", lw=1.5, label="Total Budget Limit (Rs. 20,600)")
    ax2.axhline(20600 * 0.85, color="#D97706", linestyle=":", lw=1.3, label="85% Warning Threshold (Rs. 17,510)")

    for idx, row in m_df.iterrows():
        if row["refund"] > 0:
            ax2.text(idx, row["gross"] + 450, f"Refund:\n-Rs.{row['refund']:,.0f}",
                     ha="center", fontsize=6.8, fontweight="bold", color="#059669")

    ax2.set_xticks(xm)
    ax2.set_xticklabels(["Jul 26", "Aug 26", "Sep 26", "Oct 26", "Nov 26", "Dec 26*"], fontsize=8.2)
    ax2.set_ylabel("INR (Rs.)", fontsize=8.5, fontweight="bold", color="#334155")
    ax2.set_title("Monthly Gross vs. Net Spend Reconciliation & Thresholds", fontsize=10, fontweight="bold", color="#0F172A")
    ax2.set_ylim(0, 27800)
    ax2.legend(fontsize=7.3, loc="upper left", frameon=True, facecolor="#F8FAFC")
    ax2.grid(axis="y", linestyle=":", alpha=0.6)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout(pad=1.2)
    plt.savefig(out_path, dpi=220)
    plt.close()


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    df = pd.read_csv(os.path.join(base, "data", "personal_expenses_cleaned.csv"))
    generate_er_diagram(os.path.join(base, "docs", "er_star_schema.png"))
    generate_budget_charts(df, os.path.join(base, "docs", "budget_breach_charts.png"))
    print("Visual assets saved to docs/ successfully.")
