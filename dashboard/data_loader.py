"""Data loading and statistical validation helpers for the HDFC Retention Dashboard."""
from __future__ import annotations

import gzip
import math
import os
import shutil
import sqlite3
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st
from scipy import stats

DASHBOARD_DIR = Path(__file__).resolve().parent
COMPRESSED_DB = DASHBOARD_DIR / "data" / "hdfc.db.gz"
RAW_DB = DASHBOARD_DIR.parent / "data" / "raw" / "hdfc.db"

CUTOFF_DATE = "2024-10-15"
REPORT_DATE = "2025-06-30"

INCOME_ORDER = ["<3L", "3-6L", "6-10L", "10-20L", "20L+"]
AGE_ORDER = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]
SEGMENT_ORDER = ["Student", "Self-employed", "Salaried", "Senior Citizen", "NRI"]


@st.cache_resource(show_spinner="Unpacking compressed HDFC database...")
def get_database_path() -> str:
    """Decompress dashboard/data/hdfc.db.gz once into temp storage and return path."""
    if COMPRESSED_DB.exists():
        gz_stat = COMPRESSED_DB.stat()
        runtime_db = (
            Path(tempfile.gettempdir())
            / f"hdfc_retention_{gz_stat.st_size}_{int(gz_stat.st_mtime)}.db"
        )
        if not runtime_db.exists():
            tmp_part = runtime_db.with_suffix(".db.part")
            with gzip.open(COMPRESSED_DB, "rb") as f_in, open(tmp_part, "wb") as f_out:
                shutil.copyfileobj(f_in, f_out)
            os.replace(tmp_part, runtime_db)
        return str(runtime_db)

    if RAW_DB.exists():
        return str(RAW_DB)

    raise FileNotFoundError(
        f"Database not found at {COMPRESSED_DB} or {RAW_DB}. "
        "Run scripts/compress_db.py first."
    )


def _zprop(x1: int, n1: int, x2: int, n2: int) -> tuple[float, float]:
    """Two-tailed Z-test for two proportions (matching notebooks/05_validation.ipynb)."""
    p1, p2 = x1 / n1, x2 / n2
    p_pool = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se
    return float(z), float(2 * stats.norm.sf(abs(z)))


def _ftest(a: pd.Series, b: pd.Series) -> tuple[float, float]:
    """Two-tailed F-test for equality of two variances."""
    va, vb = float(a.var(ddof=1)), float(b.var(ddof=1))
    f_stat = max(va, vb) / min(va, vb)
    d1 = len(a if va >= vb else b) - 1
    d2 = len(b if va >= vb else a) - 1
    return float(f_stat), float(min(1.0, 2 * stats.f.sf(f_stat, d1, d2)))


@st.cache_data(show_spinner=False)
def load_customers_df() -> pd.DataFrame:
    """Load the 28,000-customer retention table with clean account, holding, and loan features."""
    db_path = get_database_path()
    conn = sqlite3.connect(db_path, check_same_thread=False)
    try:
        query = f"""
        WITH acct AS (
            SELECT customer_id,
                   COUNT(*) AS n_accounts,
                   COALESCE(SUM(balance_inr), 0) AS total_balance_inr
            FROM accounts
            GROUP BY customer_id
        ),
        hold_all AS (
            SELECT customer_id,
                   COUNT(*) AS n_holdings
            FROM products
            WHERE product NOT IN ('Home Loan', 'Personal Loan', 'Auto Loan')
            GROUP BY customer_id
        ),
        loan_all AS (
            SELECT customer_id,
                   1 AS has_loan,
                   MAX(default_flag) AS any_loan_default
            FROM loans
            GROUP BY customer_id
        ),
        loan_cutoff AS (
            SELECT customer_id,
                   1 AS has_loan_cutoff
            FROM loans
            WHERE disbursal_date <= '{CUTOFF_DATE}'
            GROUP BY customer_id
        )
        SELECT c.customer_id,
               c.join_date,
               c.city,
               c.state,
               c.age_band,
               c.gender,
               c.segment,
               c.income_band,
               c.num_products,
               c.ab_group,
               c.is_churned,
               c.churn_date,
               COALESCE(a.n_accounts, 0) AS n_accounts,
               COALESCE(a.total_balance_inr, 0) AS total_balance_inr,
               COALESCE(h.n_holdings, 0) AS n_holdings,
               COALESCE(l.has_loan, 0) AS has_loan,
               COALESCE(l.any_loan_default, 0) AS any_loan_default,
               COALESCE(lc.has_loan_cutoff, 0) AS has_loan_cutoff,
               CASE WHEN c.join_date <= '{CUTOFF_DATE}' THEN 1 ELSE 0 END AS on_books_cutoff
        FROM customers c
        LEFT JOIN acct a ON a.customer_id = c.customer_id
        LEFT JOIN hold_all h ON h.customer_id = c.customer_id
        LEFT JOIN loan_all l ON l.customer_id = c.customer_id
        LEFT JOIN loan_cutoff lc ON lc.customer_id = c.customer_id
        ORDER BY c.customer_id
        """
        df = pd.read_sql_query(query, conn)
    finally:
        conn.close()

    df["churn_month"] = df["churn_date"].where(df["is_churned"] == 1).str.slice(0, 7)
    df["tenure_months"] = (
        (pd.Timestamp(CUTOFF_DATE) - pd.to_datetime(df["join_date"])).dt.days / 30.4375
    ).clip(lower=0).astype(int)
    return df


@st.cache_data(show_spinner=False)
def compute_validation_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Recompute Step 4 statistical tests directly on the loaded customer table."""
    rows = []

    def add_row(
        code: str,
        title: str,
        test_name: str,
        n_desc: str,
        stat_label: str,
        p_val: float,
        plain: str,
        guardrail: str,
    ) -> None:
        decision = "reject H0" if p_val < 0.05 else "fail to reject H0"
        p_str = "< 0.0001" if p_val < 0.0001 else f"{p_val:.4f}"
        rows.append(
            {
                "Code": code,
                "Question": title,
                "Test": test_name,
                "Sample (Grain: Customers)": n_desc,
                "Statistic": stat_label,
                "p-value": p_str,
                "p_num": p_val,
                "Decision": decision,
                "Takeaway": plain,
                "Dashboard Rule": guardrail,
            }
        )

    a = df[df["ab_group"] == "A"]
    b = df[df["ab_group"] == "B"]

    # Test 1: Student share A vs B
    z1, p1 = _zprop(
        int((a["segment"] == "Student").sum()),
        len(a),
        int((b["segment"] == "Student").sum()),
        len(b),
    )
    add_row(
        "Test 1",
        "Were groups A and B alike on Student share?",
        "Z-test (2 proportions)",
        f"n_A={len(a):,}, n_B={len(b):,}",
        f"z = {z1:.2f}",
        p1,
        f"Students: {100*(a['segment']=='Student').mean():.2f}% (A) vs {100*(b['segment']=='Student').mean():.2f}% (B).",
        "Split was fair on segment mix.",
    )

    # Test 2: Churn in A vs B (Objective 4)
    z2, p2 = _zprop(int(a["is_churned"].sum()), len(a), int(b["is_churned"].sum()), len(b))
    add_row(
        "Test 2 (F2)",
        "Do groups A and B differ in churn rate?",
        "Z-test (2 proportions)",
        f"n_A={len(a):,}, n_B={len(b):,}",
        f"z = {z2:.2f}",
        p2,
        f"A: {100*a['is_churned'].mean():.2f}% vs B: {100*b['is_churned'].mean():.2f}%.",
        "Do NOT claim A or B performed better.",
    )

    # Test 3: Students vs others (Objective 2)
    stu = df[df["segment"] == "Student"]
    oth = df[df["segment"] != "Student"]
    z3, p3 = _zprop(int(stu["is_churned"].sum()), len(stu), int(oth["is_churned"].sum()), len(oth))
    add_row(
        "Test 3 (B2)",
        "Do Students churn more than everyone else?",
        "Z-test (2 proportions)",
        f"n_Stu={len(stu):,}, n_Oth={len(oth):,}",
        f"z = {z3:.2f}",
        p3,
        f"Students: {100*stu['is_churned'].mean():.2f}% vs Others: {100*oth['is_churned'].mean():.2f}%.",
        "Validated: prioritize Student retention calls.",
    )

    # Test 4.23: Age 18-24 vs others (Objective 3)
    yng = df[df["age_band"] == "18-24"]
    rst = df[df["age_band"] != "18-24"]
    zy, py = _zprop(int(yng["is_churned"].sum()), len(yng), int(rst["is_churned"].sum()), len(rst))
    add_row(
        "Test 4.23 (B4)",
        "Do customers aged 18–24 churn more than others?",
        "Z-test (2 proportions)",
        f"n_18-24={len(yng):,}, n_Oth={len(rst):,}",
        f"z = {zy:.2f}",
        py,
        f"18–24: {100*yng['is_churned'].mean():.2f}% vs Others: {100*rst['is_churned'].mean():.2f}%.",
        "Validated: flag young customers for outreach.",
    )

    # Test 5: Balance in A vs B
    _, pf = _ftest(a["total_balance_inr"], b["total_balance_inr"])
    t_res = stats.ttest_ind(a["total_balance_inr"], b["total_balance_inr"], equal_var=(pf >= 0.05))
    add_row(
        "Test 5",
        "Are groups A and B alike in total balance?",
        "F-test then t-test",
        f"n_A={len(a):,}, n_B={len(b):,}",
        f"t = {t_res.statistic:.2f}",
        float(t_res.pvalue),
        f"Avg ₹{a['total_balance_inr'].mean():,.0f} (A) vs ₹{b['total_balance_inr'].mean():,.0f} (B).",
        "No meaningful balance imbalance.",
    )

    # Test 7: 1 account vs 2 accounts (B5)
    one = df[df["n_accounts"] == 1]
    two = df[df["n_accounts"] == 2]
    z7, p7 = _zprop(int(two["is_churned"].sum()), len(two), int(one["is_churned"].sum()), len(one))
    add_row(
        "Test 7 (B5)",
        "Do customers with 2 accounts churn less?",
        "Z-test (2 proportions)",
        f"n_1={len(one):,}, n_2={len(two):,}",
        f"z = {z7:.2f}",
        p7,
        f"1 acct: {100*one['is_churned'].mean():.2f}% vs 2 accts: {100*two['is_churned'].mean():.2f}%.",
        "Not supported: do NOT push a 2nd account to stop churn.",
    )

    # Test 7-own: Loan vs no loan at cut-off (4.21)
    cf = df[df["on_books_cutoff"] == 1]
    ly = cf[cf["has_loan_cutoff"] == 1]
    ln0 = cf[cf["has_loan_cutoff"] == 0]
    zl, pl = _zprop(int(ly["is_churned"].sum()), len(ly), int(ln0["is_churned"].sum()), len(ln0))
    add_row(
        "Test 4.21",
        "Do customers with a loan churn differently?",
        "Z-test (2 proportions)",
        f"n_Loan={len(ly):,}, n_None={len(ln0):,} (cut-off)",
        f"z = {zl:.2f}",
        pl,
        f"With loan: {100*ly['is_churned'].mean():.2f}% vs No loan: {100*ln0['is_churned'].mean():.2f}%.",
        "Validated: loan holders churn significantly less.",
    )

    # Test 1-own: Female vs Male
    fm = df[df["gender"] == "Female"]
    ml = df[df["gender"] == "Male"]
    zg, pg = _zprop(int(fm["is_churned"].sum()), len(fm), int(ml["is_churned"].sum()), len(ml))
    add_row(
        "Test 4.10",
        "Do women and men churn at different rates?",
        "Z-test (2 proportions)",
        f"n_F={len(fm):,}, n_M={len(ml):,}",
        f"z = {zg:.2f}",
        pg,
        f"Female: {100*fm['is_churned'].mean():.2f}% vs Male: {100*ml['is_churned'].mean():.2f}%.",
        "Not supported: don't prioritize calls by gender.",
    )

    return pd.DataFrame(rows)
