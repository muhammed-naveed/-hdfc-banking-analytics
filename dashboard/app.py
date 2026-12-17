"""HDFC Retail Banking Analytics — Domain A: Retention Dashboard (Non-Scrollable Single-Page)."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data_loader import (
    AGE_ORDER,
    INCOME_ORDER,
    REPORT_DATE,
    SEGMENT_ORDER,
    compute_validation_summary,
    load_customers_df,
)
from theme import (
    HDFC_NAVY,
    HDFC_RED,
    INK,
    MINT_TEAL,
    SUNNY_GOLD,
    inject_cartoon_css,
    style_cartoon_fig,
    svg_to_data_uri,
)

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
LOGO_SVG = ASSETS_DIR / "hdfc_logo.svg"

st.set_page_config(
    page_title="HDFC Retention Dashboard",
    page_icon=str(LOGO_SVG) if LOGO_SVG.exists() else None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_cartoon_css()


def _safe_rate(df: pd.DataFrame) -> float:
    return float(100.0 * df["is_churned"].mean()) if len(df) else 0.0


def main() -> None:
    df_all = load_customers_df()
    val_df = compute_validation_summary(df_all)

    bank_total = len(df_all)
    bank_churned = int(df_all["is_churned"].sum())
    bank_rate = 100.0 * bank_churned / bank_total

    logo_uri = svg_to_data_uri(LOGO_SVG) if LOGO_SVG.exists() else ""

    # ------------------------------------------------------------------
    # Sidebar: Optional Filters (Collapsed by default for clean single-page)
    # ------------------------------------------------------------------
    with st.sidebar:
        if logo_uri:
            st.markdown(
                f'<div style="text-align:center;margin-bottom:8px;">'
                f'<img src="{logo_uri}" style="width:100%;max-width:240px;" alt="HDFC Bank Logo"/>'
                f"</div>",
                unsafe_allow_html=True,
            )
        st.markdown("### Dashboard Filters")
        st.caption(f"Retail book: {bank_total:,} customers through {REPORT_DATE}")

        selected_ages = st.multiselect(
            "Age Bands (Tab 1)",
            options=AGE_ORDER,
            default=AGE_ORDER,
        )
        selected_incomes = st.multiselect(
            "Income Bands (Tab 1)",
            options=INCOME_ORDER,
            default=INCOME_ORDER,
        )
        call_budget = st.slider(
            "Outreach Call Capacity (Tab 2 CSV)",
            min_value=100,
            max_value=2000,
            value=500,
            step=100,
        )
        if st.button("Reset Filters", width="stretch"):
            st.rerun()

        st.markdown(
            """
            <div class="story-box info" style="padding:10px 12px;margin-top:8px;font-size:0.82rem;">
                <b>Reader:</b> Retention Manager<br/>
                <b>Decision:</b> Whom to ring first<br/>
                <b>Scope:</b> Step 3 Area B &amp; F · Step 4 Tests 2 &amp; 3
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Apply sidebar filters to Tab 1 view
    df = df_all.copy()
    if selected_ages and selected_incomes:
        df = df[df["age_band"].isin(selected_ages) & df["income_band"].isin(selected_incomes)]
    else:
        df = df.iloc[0:0]

    # ------------------------------------------------------------------
    # Compact Single-Page Hero Header with Animated HDFC Logo
    # ------------------------------------------------------------------
    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-logo-wrap">
                <div class="hero-logo-float">
                    <img src="{logo_uri}" style="height:52px;" alt="HDFC Bank Logo"/>
                </div>
                <div>
                    <div style="font-family:'Fredoka',sans-serif;font-size:1.32rem;font-weight:700;color:{INK};line-height:1.08;">
                        Domain A: Retention Dashboard — Whom to Ring First
                    </div>
                    <div style="font-size:0.83rem;font-weight:700;color:#475569;margin-top:2px;">
                        5,194 of 28,000 customers left by {REPORT_DATE}. Prioritize calls on confirmed at-risk cohorts rather than customers who would stay.
                    </div>
                </div>
            </div>
            <div class="hero-pill-group">
                <span class="comic-pill alert"><span class="pulse-dot"></span> Priority: Students &amp; 18–24</span>
                <span class="comic-pill navy">Bank Churn: {bank_rate:.2f}%</span>
                <span class="comic-pill gold">Step 4 Validated</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if len(df) == 0:
        st.markdown(
            """
            <div class="story-box warn">
                <b>No customers match the selected sidebar filters.</b>
                Select at least one Age Band and one Income Band.
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.stop()

    # ------------------------------------------------------------------
    # Top 5 Compact KPI Cards (Domain A Objectives 1-5)
    # ------------------------------------------------------------------
    filt_total = len(df)
    filt_churned = int(df["is_churned"].sum())
    filt_rate = _safe_rate(df)

    seg_all = (
        df_all.groupby("segment")
        .agg(customers=("customer_id", "count"), churned=("is_churned", "sum"))
        .assign(churn_pct=lambda x: 100.0 * x["churned"] / x["customers"])
        .sort_values("churn_pct", ascending=False)
    )
    stu_row = seg_all.loc["Student"]
    nri_row = seg_all.loc["NRI"]

    age_18 = df_all[df_all["age_band"] == "18-24"]
    age_18_rate = _safe_rate(age_18)

    monthly_all = (
        df_all[df_all["is_churned"] == 1]
        .groupby("churn_month")
        .size()
        .sort_values(ascending=False)
    )
    peak_month = str(monthly_all.index[0])
    peak_count = int(monthly_all.iloc[0])

    ab_a = df_all[df_all["ab_group"] == "A"]
    ab_b = df_all[df_all["ab_group"] == "B"]
    ab_p = float(val_df.loc[val_df["Code"] == "Test 2 (F2)", "p_num"].iloc[0])

    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        sub1 = (
            f"Filtered: <b>{filt_churned:,}</b> of <b>{filt_total:,}</b>"
            if filt_total < bank_total
            else f"<b>{bank_churned:,}</b> of <b>{bank_total:,}</b> left"
        )
        st.markdown(
            f"""
            <div class="kpi-card red-tint">
                <span class="kpi-tag" style="background:#FEE2E2;">Obj 1 · Overall</span>
                <div class="kpi-val">{filt_rate:.2f}%</div>
                <div class="kpi-sub">{sub1}</div>
                <div class="meter-track"><div class="meter-fill" style="width:{min(100, filt_rate * 2.5):.1f}%;background-color:{HDFC_RED};"></div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            f"""
            <div class="kpi-card gold-tint">
                <span class="kpi-tag" style="background:#FEF3C7;">Obj 2 · Top Segment</span>
                <div class="kpi-val">{stu_row['churn_pct']:.2f}%</div>
                <div class="kpi-sub"><b>Student</b> ({int(stu_row['customers']):,}) vs NRI {nri_row['churn_pct']:.2f}% <span class="badge-valid">Test 3: Real</span></div>
                <div class="meter-track"><div class="meter-fill" style="width:{min(100, stu_row['churn_pct'] * 2.5):.1f}%;background-color:{SUNNY_GOLD};"></div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            f"""
            <div class="kpi-card blue-tint">
                <span class="kpi-tag" style="background:#DBEAFE;">Obj 3 · Youngest</span>
                <div class="kpi-val">{age_18_rate:.2f}%</div>
                <div class="kpi-sub">Band <b>18–24</b> ({len(age_18):,} customers)</div>
                <div class="meter-track"><div class="meter-fill" style="width:{min(100, age_18_rate * 2.5):.1f}%;background-color:{HDFC_NAVY};"></div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c4:
        st.markdown(
            f"""
            <div class="kpi-card mint-tint">
                <span class="kpi-tag" style="background:#D1FAE5;">Obj 4 · A vs B</span>
                <div class="kpi-val">{_safe_rate(ab_a):.2f}% vs {_safe_rate(ab_b):.2f}%</div>
                <div class="kpi-sub">p = <b>{ab_p:.4f}</b> <span class="badge-myth">Test 2: No Diff</span></div>
                <div class="meter-track"><div class="meter-fill" style="width:46%;background-color:{MINT_TEAL};"></div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c5:
        st.markdown(
            f"""
            <div class="kpi-card lav-tint">
                <span class="kpi-tag" style="background:#EDE9FE;">Obj 5 · Peak Month</span>
                <div class="kpi-val">{peak_count:,} lost</div>
                <div class="kpi-sub">Busiest month: <b>{peak_month}</b></div>
                <div class="meter-track"><div class="meter-fill" style="width:82%;background-color:#7C3AED;"></div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ------------------------------------------------------------------
    # Two Non-Scrollable Single-Page Tabs
    # ------------------------------------------------------------------
    tab1, tab2 = st.tabs(
        [
            "Who Leaves & Validation (Objectives 1–5)",
            "Segment Deep-Dive & Call Priority (Objective 6)",
        ]
    )

    # ==================================================================
    # TAB 1: NON-SCROLLABLE 2x2 GRID COVERING OBJECTIVES 1-5
    # ==================================================================
    with tab1:
        r1_left, r1_right = st.columns([1.05, 1.0], gap="small")

        with r1_left:
            seg_filt = (
                df.groupby("segment")
                .agg(customers=("customer_id", "count"), churned=("is_churned", "sum"))
                .reset_index()
            )
            seg_filt["churn_pct"] = 100.0 * seg_filt["churned"] / seg_filt["customers"]
            seg_filt = seg_filt.sort_values("churn_pct", ascending=True)

            bar_colors = [
                HDFC_RED
                if s == "Student"
                else (MINT_TEAL if s == "NRI" else HDFC_NAVY)
                for s in seg_filt["segment"]
            ]
            fig_seg = go.Figure(
                go.Bar(
                    x=seg_filt["churn_pct"],
                    y=seg_filt["segment"],
                    orientation="h",
                    marker=dict(color=bar_colors, line=dict(color=INK, width=2)),
                    text=[
                        f" {r:.2f}% ({n:,})"
                        for r, n in zip(seg_filt["churn_pct"], seg_filt["customers"])
                    ],
                    textposition="outside",
                    hovertemplate="<b>%{y}</b><br>Churn: %{x:.2f}%<extra></extra>",
                )
            )
            fig_seg.add_vline(
                x=bank_rate,
                line_dash="dash",
                line_color=INK,
                line_width=1.8,
                annotation_text=f"Bank {bank_rate:.2f}%",
                annotation_position="top right",
            )
            fig_seg.update_xaxes(
                range=[0, max(32, seg_filt["churn_pct"].max() + 8)],
                title=None,
            )
            style_cartoon_fig(
                fig_seg, "Segment Churn: Student (24.53%) vs NRI (15.77%)", height=232
            )
            st.plotly_chart(fig_seg, width="stretch")

        with r1_right:
            age_filt = (
                df.groupby("age_band")
                .agg(customers=("customer_id", "count"), churned=("is_churned", "sum"))
                .reindex(AGE_ORDER)
                .dropna()
                .reset_index()
            )
            age_filt["churn_pct"] = 100.0 * age_filt["churned"] / age_filt["customers"]

            fig_age = go.Figure()
            for _, row in age_filt.iterrows():
                fig_age.add_shape(
                    type="line",
                    x0=row["age_band"],
                    x1=row["age_band"],
                    y0=0,
                    y1=row["churn_pct"],
                    line=dict(color=INK, width=3.5),
                )
            fig_age.add_trace(
                go.Scatter(
                    x=age_filt["age_band"],
                    y=age_filt["churn_pct"],
                    mode="markers+text",
                    marker=dict(
                        size=[20 if a == "18-24" else 14 for a in age_filt["age_band"]],
                        color=[
                            HDFC_RED
                            if a == "18-24"
                            else (SUNNY_GOLD if r >= bank_rate else MINT_TEAL)
                            for a, r in zip(age_filt["age_band"], age_filt["churn_pct"])
                        ],
                        line=dict(color=INK, width=2.2),
                    ),
                    text=[f"{r:.2f}%" for r in age_filt["churn_pct"]],
                    textposition="top center",
                    textfont=dict(family="Fredoka", size=11, color=INK),
                    customdata=list(zip(age_filt["churned"], age_filt["customers"])),
                    hovertemplate=(
                        "<b>Age %{x}</b><br>Churn: %{y:.2f}%<br>"
                        "Left: %{customdata[0]:,} of %{customdata[1]:,}<extra></extra>"
                    ),
                    showlegend=False,
                )
            )
            fig_age.add_hline(
                y=bank_rate,
                line_dash="dash",
                line_color=INK,
                line_width=1.8,
                annotation_text=f"Bank {bank_rate:.2f}%",
            )
            fig_age.update_yaxes(
                range=[0, max(31, age_filt["churn_pct"].max() + 6)],
                title=None,
            )
            style_cartoon_fig(
                fig_age, "Age Band Churn: Youngest 18–24 Highest (24.10%)", height=232
            )
            st.plotly_chart(fig_age, width="stretch")

        r2_left, r2_right = st.columns([1.15, 1.0], gap="small")

        with r2_left:
            m_df = (
                df[df["is_churned"] == 1]
                .groupby("churn_month")
                .size()
                .reset_index(name="churned")
                .sort_values("churn_month")
            )
            if len(m_df) > 0:
                max_row = m_df.loc[m_df["churned"].idxmax()]
                fig_m = go.Figure()
                fig_m.add_trace(
                    go.Scatter(
                        x=m_df["churn_month"],
                        y=m_df["churned"],
                        mode="lines+markers+text",
                        line=dict(color=HDFC_NAVY, width=3.5, shape="spline"),
                        marker=dict(
                            size=[
                                15 if m == max_row["churn_month"] else 9
                                for m in m_df["churn_month"]
                            ],
                            color=[
                                HDFC_RED if m == max_row["churn_month"] else SUNNY_GOLD
                                for m in m_df["churn_month"]
                            ],
                            line=dict(color=INK, width=2),
                        ),
                        text=[f"{v}" for v in m_df["churned"]],
                        textposition="top center",
                        textfont=dict(family="Fredoka", size=11, color=INK),
                        fill="tozeroy",
                        fillcolor="rgba(0, 76, 143, 0.12)",
                        hovertemplate="<b>%{x}</b><br>Lost: %{y:,}<extra></extra>",
                    )
                )
                fig_m.add_annotation(
                    x=max_row["churn_month"],
                    y=int(max_row["churned"]),
                    text=f"Peak {max_row['churn_month']}: {int(max_row['churned'])} lost",
                    showarrow=True,
                    arrowhead=2,
                    ax=0,
                    ay=-28,
                    bgcolor=SUNNY_GOLD,
                    bordercolor=INK,
                    borderwidth=1.8,
                    font=dict(family="Fredoka", size=11, color=INK),
                )
                fig_m.update_yaxes(
                    range=[0, max(860, int(m_df["churned"].max()) + 180)],
                    title=None,
                )
                style_cartoon_fig(
                    fig_m, "Monthly Exits: Busiest Month 2025-03 (684 Lost)", height=228
                )
                st.plotly_chart(fig_m, width="stretch")
            else:
                st.info("No churned customers in selection.")

        with r2_right:
            stu_df = df_all[df_all["segment"] == "Student"]
            oth_df = df_all[df_all["segment"] != "Student"]
            p_stu = float(val_df.loc[val_df["Code"] == "Test 3 (B2)", "p_num"].iloc[0])
            p_stu_txt = "p < 0.0001 (Not Chance)" if p_stu < 0.0001 else f"p = {p_stu:.4f}"

            labels_v = ["Group A", "Group B", "Student", "All Others"]
            vals_v = [
                _safe_rate(ab_a),
                _safe_rate(ab_b),
                _safe_rate(stu_df),
                _safe_rate(oth_df),
            ]
            cols_v = ["#93C5FD", "#93C5FD", HDFC_RED, MINT_TEAL]
            notes_v = [
                f"{_safe_rate(ab_a):.2f}%",
                f"{_safe_rate(ab_b):.2f}%",
                f"{_safe_rate(stu_df):.2f}%",
                f"{_safe_rate(oth_df):.2f}%",
            ]
            fig_val = go.Figure(
                go.Bar(
                    x=labels_v,
                    y=vals_v,
                    width=0.5,
                    marker=dict(color=cols_v, line=dict(color=INK, width=2)),
                    text=notes_v,
                    textposition="outside",
                    hovertemplate="<b>%{x}</b><br>Churn: %{y:.2f}%<extra></extra>",
                )
            )
            fig_val.add_vline(x=1.5, line_dash="dot", line_color="#94A3B8", line_width=2)
            fig_val.add_annotation(
                x=0.5,
                y=26.5,
                text=f"Test 2: p = {ab_p:.4f} (No Diff)",
                showarrow=False,
                bgcolor="#FEF3C7",
                bordercolor=INK,
                borderwidth=1.5,
                font=dict(size=10.5, color=INK),
            )
            fig_val.add_annotation(
                x=2.5,
                y=26.5,
                text=f"Test 3: {p_stu_txt}",
                showarrow=False,
                bgcolor="#D1FAE5",
                bordercolor=INK,
                borderwidth=1.5,
                font=dict(size=10.5, color=INK),
            )
            fig_val.update_yaxes(range=[0, 30.5], title=None)
            style_cartoon_fig(
                fig_val, "Step 4 Tests: A vs B (Equal) & Students (Confirmed)", height=228
            )
            st.plotly_chart(fig_val, width="stretch")

    # ==================================================================
    # TAB 2: NON-SCROLLABLE SEGMENT DEEP-DIVE & CALL PRIORITY (OBJECTIVE 6)
    # ==================================================================
    with tab2:
        sel_col, m1, m2, m3, m4 = st.columns([1.15, 1, 1, 1, 1], gap="small")

        with sel_col:
            spotlight_seg = st.selectbox(
                "Pick Segment (Objective 6)",
                options=SEGMENT_ORDER,
                index=2,
                key="spotlight_segment_picker",
            )

        seg_df = df_all[df_all["segment"] == spotlight_seg]
        seg_n = len(seg_df)
        seg_lost = int(seg_df["is_churned"].sum())
        seg_rate = _safe_rate(seg_df)
        seg_diff = seg_rate - bank_rate

        inc_tbl = (
            seg_df.groupby("income_band")
            .agg(customers=("customer_id", "count"), churned=("is_churned", "sum"))
            .assign(churn_pct=lambda x: 100.0 * x["churned"] / x["customers"])
            .sort_values("churn_pct", ascending=False)
        )
        worst_inc_name = str(inc_tbl.index[0])
        worst_inc_rate = float(inc_tbl.iloc[0]["churn_pct"])

        age_tbl = (
            seg_df.groupby("age_band")
            .agg(customers=("customer_id", "count"), churned=("is_churned", "sum"))
            .assign(churn_pct=lambda x: 100.0 * x["churned"] / x["customers"])
            .sort_values("churn_pct", ascending=False)
        )
        worst_age_name = str(age_tbl.index[0])
        worst_age_rate = float(age_tbl.iloc[0]["churn_pct"])

        comp_badge = (
            f'<span class="badge-danger">+{seg_diff:.2f} pp vs bank</span>'
            if seg_diff > 0
            else f'<span class="badge-valid">{seg_diff:.2f} pp vs bank</span>'
        )

        with m1:
            st.markdown(
                f"""
                <div class="kpi-card blue-tint">
                    <span class="kpi-tag" style="background:#DBEAFE;">Customers</span>
                    <div class="kpi-val">{seg_n:,}</div>
                    <div class="kpi-sub"><b>{seg_lost:,}</b> left ({100*seg_n/bank_total:.1f}% share)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with m2:
            st.markdown(
                f"""
                <div class="kpi-card red-tint">
                    <span class="kpi-tag" style="background:#FEE2E2;">Vs Bank ({bank_rate:.2f}%)</span>
                    <div class="kpi-val">{seg_rate:.2f}%</div>
                    <div class="kpi-sub">{comp_badge}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with m3:
            st.markdown(
                f"""
                <div class="kpi-card gold-tint">
                    <span class="kpi-tag" style="background:#FEF3C7;">Worst Income</span>
                    <div class="kpi-val">{worst_inc_name}</div>
                    <div class="kpi-sub"><b>{worst_inc_rate:.2f}%</b> churn</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with m4:
            st.markdown(
                f"""
                <div class="kpi-card lav-tint">
                    <span class="kpi-tag" style="background:#EDE9FE;">Worst Age</span>
                    <div class="kpi-val">{worst_age_name}</div>
                    <div class="kpi-sub"><b>{worst_age_rate:.2f}%</b> churn</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # Single Compact 3-Column Row (~360px height)
        c_hm, c_inc, c_call = st.columns([1.2, 0.9, 1.05], gap="small")

        with c_hm:
            pivot = (
                seg_df.groupby(["age_band", "income_band"])["is_churned"]
                .mean()
                .mul(100)
                .unstack("income_band")
                .reindex(index=AGE_ORDER, columns=INCOME_ORDER)
            )
            counts_p = (
                seg_df.groupby(["age_band", "income_band"])["customer_id"]
                .count()
                .unstack("income_band")
                .reindex(index=AGE_ORDER, columns=INCOME_ORDER)
                .fillna(0)
                .astype(int)
            )
            text_grid = [
                [
                    f"{pivot.loc[a, i]:.1f}%<br>({counts_p.loc[a, i]})"
                    if pd.notna(pivot.loc[a, i])
                    else "—"
                    for i in INCOME_ORDER
                ]
                for a in AGE_ORDER
            ]
            fig_hm = go.Figure(
                go.Heatmap(
                    z=pivot.values,
                    x=INCOME_ORDER,
                    y=AGE_ORDER,
                    colorscale=[[0, "#DBEAFE"], [0.5, SUNNY_GOLD], [1, HDFC_RED]],
                    text=text_grid,
                    texttemplate="%{text}",
                    textfont=dict(size=10, color=INK),
                    hovertemplate="Age %{y} × Income %{x}<br>Churn: %{z:.2f}%<extra></extra>",
                    showscale=False,
                )
            )
            style_cartoon_fig(
                fig_hm, f"{spotlight_seg}: Age × Income Churn % (n)", height=365
            )
            st.plotly_chart(fig_hm, width="stretch")

        with c_inc:
            inc_plot = inc_tbl.reindex(INCOME_ORDER).dropna().reset_index()
            fig_inc = go.Figure(
                go.Bar(
                    x=inc_plot["churn_pct"],
                    y=inc_plot["income_band"],
                    orientation="h",
                    marker=dict(
                        color=[
                            HDFC_RED if b == worst_inc_name else HDFC_NAVY
                            for b in inc_plot["income_band"]
                        ],
                        line=dict(color=INK, width=2),
                    ),
                    text=[f" {r:.1f}%" for r in inc_plot["churn_pct"]],
                    textposition="outside",
                )
            )
            fig_inc.add_vline(
                x=bank_rate,
                line_dash="dash",
                line_color=INK,
                line_width=1.8,
                annotation_text=f"Bank {bank_rate:.2f}%",
                annotation_position="top right",
            )
            fig_inc.update_xaxes(
                range=[0, max(35, inc_plot["churn_pct"].max() + 8)],
                title=None,
            )
            style_cartoon_fig(
                fig_inc, f"{spotlight_seg}: Churn by Income Band", height=365
            )
            st.plotly_chart(fig_inc, width="stretch")

        with c_call:
            # Whom to Ring First within this segment
            active_seg = seg_df[seg_df["is_churned"] == 0].copy()
            cohort_risk = (
                seg_df.groupby(["age_band", "income_band"])
                .agg(total=("customer_id", "count"), churned=("is_churned", "sum"))
                .reset_index()
            )
            cohort_risk["risk_pct"] = (
                100.0 * (cohort_risk["churned"] + 1.855) / (cohort_risk["total"] + 10.0)
            )
            active_ranked = (
                active_seg.merge(
                    cohort_risk[["age_band", "income_band", "risk_pct"]],
                    on=["age_band", "income_band"],
                    how="left",
                )
                .sort_values(["risk_pct", "total_balance_inr"], ascending=[False, False])
            )
            call_queue = active_ranked.head(call_budget)

            top_pockets = (
                active_ranked.groupby(["age_band", "income_band"])
                .agg(
                    Active=("customer_id", "count"),
                    Risk_Pct=("risk_pct", "mean"),
                )
                .reset_index()
                .sort_values("Risk_Pct", ascending=False)
                .head(7)
            )
            top_pockets["Risk_Pct"] = top_pockets["Risk_Pct"].round(1)
            top_pockets.columns = ["Age", "Income", "Active", "Risk %"]

            st.markdown(
                f"""
                <div class="story-box gold" style="padding:7px 10px;margin:0 0 6px 0;font-size:0.8rem;">
                    <b>Whom to Ring First ({spotlight_seg}):</b>
                    Top active pockets ranked by cohort churn risk.
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.dataframe(top_pockets, width="stretch", hide_index=True, height=250)

            csv_bytes = (
                call_queue[
                    [
                        "customer_id",
                        "segment",
                        "age_band",
                        "income_band",
                        "city",
                        "total_balance_inr",
                        "risk_pct",
                    ]
                ]
                .assign(risk_pct=lambda d: d["risk_pct"].round(2))
                .to_csv(index=False)
                .encode("utf-8")
            )
            st.download_button(
                label=f"Download {spotlight_seg} Call List ({len(call_queue):,})",
                data=csv_bytes,
                file_name=f"hdfc_{spotlight_seg.lower().replace(' ', '_')}_call_list.csv",
                mime="text/csv",
                width="stretch",
            )


if __name__ == "__main__":
    main()
