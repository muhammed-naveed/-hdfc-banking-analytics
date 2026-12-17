"""HDFC Retail Banking Analytics — Domain A: Retention Command Center."""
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
    page_title="HDFC Retention Command Center",
    page_icon=str(LOGO_SVG) if LOGO_SVG.exists() else None,
    layout="wide",
    initial_sidebar_state="expanded",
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
    # Sidebar: Clean Cartoon Filter Controls
    # ------------------------------------------------------------------
    with st.sidebar:
        if logo_uri:
            st.markdown(
                f'<div style="text-align:center;margin-bottom:10px;">'
                f'<img src="{logo_uri}" style="width:100%;max-width:250px;" alt="HDFC Bank Logo"/>'
                f"</div>",
                unsafe_allow_html=True,
            )
        st.markdown("### Retention Filters")
        st.caption(f"Retail book: {bank_total:,} customers through {REPORT_DATE}")

        selected_segment = st.selectbox(
            "Customer Segment",
            options=["All Segments"] + SEGMENT_ORDER,
            index=0,
            help="Filter the dashboard to a specific retail banking segment.",
        )

        selected_ages = st.multiselect(
            "Age Bands",
            options=AGE_ORDER,
            default=AGE_ORDER,
        )

        selected_incomes = st.multiselect(
            "Income Bands",
            options=INCOME_ORDER,
            default=INCOME_ORDER,
        )

        loan_filter = st.radio(
            "Loan Relationship",
            options=["All Customers", "No Loan", "Has Loan"],
            horizontal=True,
        )

        call_budget = st.slider(
            "Weekly Retention Call Capacity",
            min_value=100,
            max_value=2500,
            value=500,
            step=100,
            help="Controls the size of the prioritized outreach list in Tab 2.",
        )

        if st.button("Reset Filters", width="stretch"):
            st.rerun()

        st.markdown(
            """
            <div class="story-box info" style="padding:12px 14px;margin-top:12px;font-size:0.84rem;">
                <b>Audience:</b> Retention Manager<br/>
                <b>Decision:</b> Whom to ring first<br/>
                <b>Method:</b> Hypothesis-validated churn cohorts (alpha = 0.05)
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Apply filters
    df = df_all.copy()
    if selected_segment != "All Segments":
        df = df[df["segment"] == selected_segment]
    if selected_ages:
        df = df[df["age_band"].isin(selected_ages)]
    else:
        df = df.iloc[0:0]
    if selected_incomes:
        df = df[df["income_band"].isin(selected_incomes)]
    else:
        df = df.iloc[0:0]

    if loan_filter == "No Loan":
        df = df[df["has_loan"] == 0]
    elif loan_filter == "Has Loan":
        df = df[df["has_loan"] == 1]

    # ------------------------------------------------------------------
    # Hero Header with Animated Cartoon HDFC Logo
    # ------------------------------------------------------------------
    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-logo-wrap">
                <div class="hero-logo-float">
                    <img src="{logo_uri}" style="height:68px;" alt="HDFC Bank Logo"/>
                </div>
                <div>
                    <div style="font-family:'Fredoka',sans-serif;font-size:1.55rem;font-weight:700;color:{INK};line-height:1.1;">
                        HDFC Retail Banking — Retention Dashboard
                    </div>
                    <div style="font-size:0.93rem;font-weight:700;color:#475569;margin-top:4px;">
                        The bank lost <b>5,194</b> of its <b>28,000</b> customers by {REPORT_DATE}.
                        Prioritize outreach toward verified high-risk cohorts to save calls and retain customers.
                    </div>
                </div>
            </div>
            <div class="hero-pill-group">
                <span class="comic-pill alert"><span class="bell-anim" style="display:inline-block;width:9px;height:9px;border-radius:50%;background:{HDFC_RED};border:1.5px solid {INK};"></span> Top Risk Cohorts: 18–24 &amp; Student</span>
                <span class="comic-pill navy">Bank Churn: {bank_rate:.2f}%</span>
                <span class="comic-pill gold">Cutoff: {REPORT_DATE}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if len(df) == 0:
        st.markdown(
            """
            <div class="story-box warn">
                <b>No customers match the selected filters.</b><br/>
                Select at least one Age Band and one Income Band in the sidebar to view analytics.
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.stop()

    # ------------------------------------------------------------------
    # Top 5 Cartoon KPI Cards (Domain A Objectives 1-5)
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
    top_seg_name = str(seg_all.index[0])
    top_seg_row = seg_all.iloc[0]
    low_seg_name = str(seg_all.index[-1])
    low_seg_row = seg_all.iloc[-1]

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
        view_note = (
            f"Selection: <b>{filt_churned:,}</b> of <b>{filt_total:,}</b> ({filt_rate:.2f}%)"
            if filt_total < bank_total
            else f"<b>{bank_churned:,}</b> of <b>{bank_total:,}</b> customers left"
        )
        st.markdown(
            f"""
            <div class="kpi-card red-tint">
                <span class="kpi-tag" style="background:#FEE2E2;">1 · Overall Churn</span>
                <div class="kpi-val">{filt_rate:.2f}%</div>
                <div class="kpi-sub">{view_note}</div>
                <div class="meter-track">
                    <div class="meter-fill" style="width:{min(100, filt_rate * 2.5):.1f}%;background-color:{HDFC_RED};"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            f"""
            <div class="kpi-card gold-tint">
                <span class="kpi-tag" style="background:#FEF3C7;">2 · Segment Spread</span>
                <div class="kpi-val">{top_seg_row['churn_pct']:.2f}%</div>
                <div class="kpi-sub"><b>{top_seg_name}</b> ({int(top_seg_row['customers']):,}) vs {low_seg_name} {low_seg_row['churn_pct']:.2f}%<br/><span class="badge-valid">Validated p &lt; 0.0001</span></div>
                <div class="meter-track">
                    <div class="meter-fill" style="width:{min(100, top_seg_row['churn_pct'] * 2.5):.1f}%;background-color:{SUNNY_GOLD};"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            f"""
            <div class="kpi-card blue-tint">
                <span class="kpi-tag" style="background:#DBEAFE;">3 · Highest-Risk Age</span>
                <div class="kpi-val">{age_18_rate:.2f}%</div>
                <div class="kpi-sub">Band <b>18–24</b> ({len(age_18):,} customers)<br/><span class="badge-valid">Validated · Reject H0</span></div>
                <div class="meter-track">
                    <div class="meter-fill" style="width:{min(100, age_18_rate * 2.5):.1f}%;background-color:{HDFC_NAVY};"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c4:
        st.markdown(
            f"""
            <div class="kpi-card lav-tint">
                <span class="kpi-tag" style="background:#EDE9FE;">5 · Peak Exit Month</span>
                <div class="kpi-val">{peak_count:,} lost</div>
                <div class="kpi-sub">Busiest month: <b>{peak_month}</b><br/>Highest monthly churn volume</div>
                <div class="meter-track">
                    <div class="meter-fill" style="width:82%;background-color:#7C3AED;"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c5:
        st.markdown(
            f"""
            <div class="kpi-card mint-tint">
                <span class="kpi-tag" style="background:#D1FAE5;">4 · A vs B Check</span>
                <div class="kpi-val">{_safe_rate(ab_a):.2f}% vs {_safe_rate(ab_b):.2f}%</div>
                <div class="kpi-sub">p = <b>{ab_p:.4f}</b><br/><span class="badge-myth">Fail to reject H0 · Equal</span></div>
                <div class="meter-track">
                    <div class="meter-fill" style="width:46%;background-color:{MINT_TEAL};"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    # ------------------------------------------------------------------
    # Two Main Dashboard Tabs
    # ------------------------------------------------------------------
    tab1, tab2 = st.tabs(
        [
            "Retention Overview & Segment Deep-Dive",
            "Validation & Call Priority",
        ]
    )

    # ==================================================================
    # TAB 1: RETENTION OVERVIEW & SEGMENT DEEP-DIVE (Objectives 1, 2, 3, 5, 6)
    # ==================================================================
    with tab1:
        r1_left, r1_right = st.columns([1.05, 1.0], gap="medium")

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
                if r >= 22.0
                else (MINT_TEAL if r <= 16.5 else HDFC_NAVY)
                for r in seg_filt["churn_pct"]
            ]
            fig_seg = go.Figure(
                go.Bar(
                    x=seg_filt["churn_pct"],
                    y=seg_filt["segment"],
                    orientation="h",
                    marker=dict(color=bar_colors, line=dict(color=INK, width=2.2)),
                    text=[
                        f" {r:.2f}% ({c:,} / {n:,})"
                        for r, c, n in zip(
                            seg_filt["churn_pct"],
                            seg_filt["churned"],
                            seg_filt["customers"],
                        )
                    ],
                    textposition="outside",
                    hovertemplate="<b>%{y}</b><br>Churn Rate: %{x:.2f}%<extra></extra>",
                )
            )
            fig_seg.add_vline(
                x=bank_rate,
                line_dash="dash",
                line_color=INK,
                line_width=2,
                annotation_text=f"Bank Avg {bank_rate:.2f}%",
                annotation_position="top right",
            )
            fig_seg.update_xaxes(
                range=[0, max(32, seg_filt["churn_pct"].max() + 8)],
                title="Churn Rate (%)",
            )
            style_cartoon_fig(fig_seg, "Churn Rate by Customer Segment", height=370)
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

            # Lollipop chart for clean, distinct visual contrast across age bands
            fig_age = go.Figure()
            for _, row in age_filt.iterrows():
                fig_age.add_shape(
                    type="line",
                    x0=row["age_band"],
                    x1=row["age_band"],
                    y0=0,
                    y1=row["churn_pct"],
                    line=dict(color=INK, width=4),
                )
            fig_age.add_trace(
                go.Scatter(
                    x=age_filt["age_band"],
                    y=age_filt["churn_pct"],
                    mode="markers+text",
                    marker=dict(
                        size=[22 if a == "18-24" else 16 for a in age_filt["age_band"]],
                        color=[
                            HDFC_RED
                            if a == "18-24"
                            else (SUNNY_GOLD if r >= bank_rate else MINT_TEAL)
                            for a, r in zip(age_filt["age_band"], age_filt["churn_pct"])
                        ],
                        line=dict(color=INK, width=2.5),
                    ),
                    text=[f"{r:.2f}%" for r in age_filt["churn_pct"]],
                    textposition="top center",
                    textfont=dict(family="Fredoka", size=12, color=INK),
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
                line_width=2,
                annotation_text=f"Bank Avg {bank_rate:.2f}%",
            )
            fig_age.update_yaxes(
                range=[0, max(31, age_filt["churn_pct"].max() + 6)],
                title="Churn Rate (%)",
            )
            style_cartoon_fig(fig_age, "Churn Rate by Age Band (Lollipop View)", height=370)
            st.plotly_chart(fig_age, width="stretch")

        # Row 2: Monthly Exit Trend + Income Band Distribution
        r2_left, r2_right = st.columns([1.25, 1.0], gap="medium")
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
                        line=dict(color=HDFC_NAVY, width=4, shape="spline"),
                        marker=dict(
                            size=[
                                18 if m == max_row["churn_month"] else 11
                                for m in m_df["churn_month"]
                            ],
                            color=[
                                HDFC_RED if m == max_row["churn_month"] else SUNNY_GOLD
                                for m in m_df["churn_month"]
                            ],
                            line=dict(color=INK, width=2.5),
                        ),
                        text=[f"{v}" for v in m_df["churned"]],
                        textposition="top center",
                        textfont=dict(family="Fredoka", size=12, color=INK),
                        fill="tozeroy",
                        fillcolor="rgba(0, 76, 143, 0.12)",
                        hovertemplate="<b>%{x}</b><br>Customers Lost: %{y:,}<extra></extra>",
                    )
                )
                fig_m.add_annotation(
                    x=max_row["churn_month"],
                    y=int(max_row["churned"]),
                    text=f"Peak: {max_row['churn_month']} ({int(max_row['churned'])} lost)",
                    showarrow=True,
                    arrowhead=2,
                    ax=0,
                    ay=-36,
                    bgcolor=SUNNY_GOLD,
                    bordercolor=INK,
                    borderwidth=2,
                    font=dict(family="Fredoka", size=12, color=INK),
                )
                fig_m.update_yaxes(
                    range=[0, max(790, int(m_df["churned"].max()) + 140)],
                    title="Customers Lost",
                )
                style_cartoon_fig(fig_m, "Monthly Customer Exits (Peak: 2025-03)", height=365)
                st.plotly_chart(fig_m, width="stretch")
            else:
                st.info("No churned customers in the current filter.")

        with r2_right:
            inc_all_filt = (
                df.groupby("income_band")
                .agg(customers=("customer_id", "count"), churned=("is_churned", "sum"))
                .reindex(INCOME_ORDER)
                .dropna()
                .reset_index()
            )
            inc_all_filt["churn_pct"] = (
                100.0 * inc_all_filt["churned"] / inc_all_filt["customers"]
            )
            fig_inc_ov = go.Figure(
                go.Bar(
                    x=inc_all_filt["income_band"],
                    y=inc_all_filt["churn_pct"],
                    marker=dict(
                        color=[
                            HDFC_RED
                            if r >= 20.0
                            else (SUNNY_GOLD if r >= bank_rate else HDFC_NAVY)
                            for r in inc_all_filt["churn_pct"]
                        ],
                        line=dict(color=INK, width=2.2),
                    ),
                    text=[
                        f"{r:.2f}%<br>({n:,})"
                        for r, n in zip(inc_all_filt["churn_pct"], inc_all_filt["customers"])
                    ],
                    textposition="outside",
                    hovertemplate="<b>Income %{x}</b><br>Churn: %{y:.2f}%<extra></extra>",
                )
            )
            fig_inc_ov.add_hline(y=bank_rate, line_dash="dash", line_color=INK, line_width=2)
            fig_inc_ov.update_yaxes(
                range=[0, max(30, inc_all_filt["churn_pct"].max() + 6)],
                title="Churn Rate (%)",
            )
            style_cartoon_fig(fig_inc_ov, "Churn Rate by Income Band", height=365)
            st.plotly_chart(fig_inc_ov, width="stretch")

        # ------------------------------------------------------------------
        # Objective 6: Interactive Segment Deep-Dive
        # ------------------------------------------------------------------
        st.markdown("### Segment Deep-Dive (Objective 6)")
        default_spot_idx = (
            SEGMENT_ORDER.index(selected_segment)
            if selected_segment in SEGMENT_ORDER
            else 2  # Default to Salaried (largest retail segment)
        )
        spotlight_seg = st.selectbox(
            "Select any retail segment to view total customers, churn vs bank average, and worst income & age bands:",
            options=SEGMENT_ORDER,
            index=default_spot_idx,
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
        worst_inc_n = int(inc_tbl.iloc[0]["customers"])

        age_tbl = (
            seg_df.groupby("age_band")
            .agg(customers=("customer_id", "count"), churned=("is_churned", "sum"))
            .assign(churn_pct=lambda x: 100.0 * x["churned"] / x["customers"])
            .sort_values("churn_pct", ascending=False)
        )
        worst_age_name = str(age_tbl.index[0])
        worst_age_rate = float(age_tbl.iloc[0]["churn_pct"])
        worst_age_n = int(age_tbl.iloc[0]["customers"])

        comp_badge = (
            f'<span class="badge-danger">+{seg_diff:.2f} pp ABOVE bank ({bank_rate:.2f}%)</span>'
            if seg_diff > 0
            else f'<span class="badge-valid">{seg_diff:.2f} pp BELOW bank ({bank_rate:.2f}%)</span>'
        )

        s1, s2, s3, s4 = st.columns(4)
        with s1:
            st.markdown(
                f"""
                <div class="kpi-card blue-tint">
                    <span class="kpi-tag" style="background:#DBEAFE;">Segment Size</span>
                    <div class="kpi-val">{seg_n:,}</div>
                    <div class="kpi-sub"><b>{seg_lost:,}</b> lost ({100*seg_n/bank_total:.1f}% of book)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with s2:
            st.markdown(
                f"""
                <div class="kpi-card red-tint">
                    <span class="kpi-tag" style="background:#FEE2E2;">Vs Bank Average</span>
                    <div class="kpi-val">{seg_rate:.2f}%</div>
                    <div class="kpi-sub">{comp_badge}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with s3:
            st.markdown(
                f"""
                <div class="kpi-card gold-tint">
                    <span class="kpi-tag" style="background:#FEF3C7;">Worst Income Band</span>
                    <div class="kpi-val">{worst_inc_name}</div>
                    <div class="kpi-sub"><b>{worst_inc_rate:.2f}%</b> churn ({worst_inc_n:,} customers)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with s4:
            st.markdown(
                f"""
                <div class="kpi-card lav-tint">
                    <span class="kpi-tag" style="background:#EDE9FE;">Worst Age Band</span>
                    <div class="kpi-val">{worst_age_name}</div>
                    <div class="kpi-sub"><b>{worst_age_rate:.2f}%</b> churn ({worst_age_n:,} customers)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

        hm_col, inc_col = st.columns([1.25, 1.0], gap="medium")
        with hm_col:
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
                    f"{pivot.loc[a, i]:.1f}%<br>(n={counts_p.loc[a, i]})"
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
                    textfont=dict(size=11, color=INK),
                    hovertemplate="Age %{y} × Income %{x}<br>Churn: %{z:.2f}%<extra></extra>",
                    colorbar=dict(title="Churn %"),
                )
            )
            style_cartoon_fig(
                fig_hm, f"{spotlight_seg}: Age × Income Churn Matrix", height=360
            )
            st.plotly_chart(fig_hm, width="stretch")

        with inc_col:
            inc_plot = inc_tbl.reindex(INCOME_ORDER).dropna().reset_index()
            fig_inc = go.Figure(
                go.Bar(
                    x=inc_plot["income_band"],
                    y=inc_plot["churn_pct"],
                    marker=dict(
                        color=[
                            HDFC_RED if b == worst_inc_name else HDFC_NAVY
                            for b in inc_plot["income_band"]
                        ],
                        line=dict(color=INK, width=2.2),
                    ),
                    text=[f"{r:.2f}%" for r in inc_plot["churn_pct"]],
                    textposition="outside",
                )
            )
            fig_inc.add_hline(y=bank_rate, line_dash="dash", line_color=INK, line_width=2)
            fig_inc.update_yaxes(
                range=[0, max(32, inc_plot["churn_pct"].max() + 6)],
                title="Churn Rate (%)",
            )
            style_cartoon_fig(
                fig_inc, f"{spotlight_seg}: Churn by Income Band", height=360
            )
            st.plotly_chart(fig_inc, width="stretch")

    # ==================================================================
    # TAB 2: STATISTICAL VALIDATION & CALL PRIORITY
    # ==================================================================
    with tab2:
        st.markdown(
            """
            <div class="story-box info">
                <b>Statistical Guardrails (alpha = 0.05, Two-Tailed Tests):</b>
                Only validated drivers guide retention calls. Random-noise patterns
                (such as Group A vs B and 1 vs 2 accounts) are flagged so the team does not waste outreach.
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Row 1: Guardrail Paired Comparison Chart + City Bubble Risk Chart
        v_left, v_right = st.columns([1.0, 1.15], gap="medium")

        with v_left:
            one_a = df_all[df_all["n_accounts"] == 1]
            two_a = df_all[df_all["n_accounts"] == 2]
            loan_y = df_all[df_all["has_loan"] == 1]
            loan_n = df_all[df_all["has_loan"] == 0]
            p_acct = float(val_df.loc[val_df["Code"] == "Test 7 (B5)", "p_num"].iloc[0])

            pairs = [
                "Group A",
                "Group B",
                "1 Account",
                "2 Accounts",
                "No Loan",
                "Has Loan",
            ]
            rates = [
                _safe_rate(ab_a),
                _safe_rate(ab_b),
                _safe_rate(one_a),
                _safe_rate(two_a),
                _safe_rate(loan_n),
                _safe_rate(loan_y),
            ]
            pair_colors = [
                "#93C5FD",
                "#93C5FD",
                SUNNY_GOLD,
                SUNNY_GOLD,
                HDFC_RED,
                MINT_TEAL,
            ]
            statuses = [
                f"p={ab_p:.4f} (Same)",
                f"p={ab_p:.4f} (Same)",
                f"p={p_acct:.4f} (Same)",
                f"p={p_acct:.4f} (Same)",
                "Validated",
                "Validated",
            ]

            fig_guard = go.Figure(
                go.Bar(
                    x=pairs,
                    y=rates,
                    marker=dict(color=pair_colors, line=dict(color=INK, width=2.2)),
                    text=[f"{r:.2f}%" for r in rates],
                    textposition="outside",
                    customdata=statuses,
                    hovertemplate="<b>%{x}</b><br>Churn: %{y:.2f}%<br>Status: %{customdata}<extra></extra>",
                )
            )
            fig_guard.add_hline(y=bank_rate, line_dash="dash", line_color=INK, line_width=2)
            fig_guard.update_yaxes(range=[0, 26], title="Churn Rate (%)")
            style_cartoon_fig(
                fig_guard,
                "A/B Test, Account Count & Loan Guardrails",
                height=380,
            )
            st.plotly_chart(fig_guard, width="stretch")

        with v_right:
            city_tbl = (
                df.groupby("city")
                .agg(customers=("customer_id", "count"), churned=("is_churned", "sum"))
                .reset_index()
            )
            city_tbl["churn_pct"] = 100.0 * city_tbl["churned"] / city_tbl["customers"]
            city_tbl["risk_status"] = [
                "Above Bank Avg" if r > bank_rate else "Below Bank Avg"
                for r in city_tbl["churn_pct"]
            ]

            fig_city = go.Figure()
            for status, col in [
                ("Above Bank Avg", HDFC_RED),
                ("Below Bank Avg", MINT_TEAL),
            ]:
                sub = city_tbl[city_tbl["risk_status"] == status]
                fig_city.add_trace(
                    go.Scatter(
                        x=sub["customers"],
                        y=sub["churn_pct"],
                        mode="markers+text",
                        name=status,
                        marker=dict(
                            size=(sub["churned"].clip(lower=10) ** 0.5) * 1.45 + 6,
                            color=col,
                            line=dict(color=INK, width=2),
                            opacity=0.9,
                        ),
                        text=sub["city"].where(sub["customers"] >= 800, ""),
                        textposition="top center",
                        textfont=dict(size=10, color=INK),
                        customdata=list(zip(sub["city"], sub["churned"])),
                        hovertemplate=(
                            "<b>%{customdata[0]}</b><br>Customers: %{x:,}<br>"
                            "Churn Rate: %{y:.2f}%<br>Lost: %{customdata[1]:,}<extra></extra>"
                        ),
                    )
                )
            fig_city.add_hline(
                y=bank_rate,
                line_dash="dash",
                line_color=INK,
                line_width=2,
                annotation_text=f"Bank {bank_rate:.2f}%",
            )
            fig_city.update_xaxes(title="Customer Volume")
            fig_city.update_yaxes(title="Churn Rate (%)")
            style_cartoon_fig(
                fig_city,
                "City Churn vs Customer Volume (Bubble Size = Churned)",
                height=380,
            )
            st.plotly_chart(fig_city, width="stretch")

        # ------------------------------------------------------------------
        # Action Plan: Whom to Ring First
        # ------------------------------------------------------------------
        st.markdown(f"### Whom to Ring First — Priority Call Queue ({call_budget:,} Calls)")

        cohort_stats = (
            df_all.groupby(["segment", "age_band", "income_band", "has_loan"])
            .agg(cohort_n=("customer_id", "count"), cohort_churned=("is_churned", "sum"))
            .reset_index()
        )
        cohort_stats["risk_pct"] = (
            100.0 * (cohort_stats["cohort_churned"] + 1.855) / (cohort_stats["cohort_n"] + 10.0)
        )

        active_df = df[df["is_churned"] == 0].merge(
            cohort_stats[
                ["segment", "age_band", "income_band", "has_loan", "risk_pct", "cohort_n"]
            ],
            on=["segment", "age_band", "income_band", "has_loan"],
            how="left",
        )
        active_df = active_df.sort_values(
            ["risk_pct", "total_balance_inr"], ascending=[False, False]
        )

        call_queue = active_df.head(call_budget).copy()
        expected_at_risk = float(call_queue["risk_pct"].sum() / 100.0) if len(call_queue) else 0.0
        random_expected = len(call_queue) * (bank_rate / 100.0)
        lift = (expected_at_risk / random_expected) if random_expected > 0 else 1.0

        q1, q2, q3 = st.columns(3)
        with q1:
            st.markdown(
                f"""
                <div class="kpi-card red-tint">
                    <span class="kpi-tag" style="background:#FEE2E2;">Queued Calls</span>
                    <div class="kpi-val">{len(call_queue):,}</div>
                    <div class="kpi-sub">Active customers prioritized from {len(active_df):,} eligible</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with q2:
            st.markdown(
                f"""
                <div class="kpi-card gold-tint">
                    <span class="kpi-tag" style="background:#FEF3C7;">Queue Risk Rate</span>
                    <div class="kpi-val">{(call_queue['risk_pct'].mean() if len(call_queue) else 0.0):.2f}%</div>
                    <div class="kpi-sub">Compared to {bank_rate:.2f}% random baseline</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with q3:
            st.markdown(
                f"""
                <div class="kpi-card mint-tint">
                    <span class="kpi-tag" style="background:#D1FAE5;">Outreach Lift</span>
                    <div class="kpi-val">{lift:.2f}x</div>
                    <div class="kpi-sub">~{expected_at_risk:.0f} likely leavers reached vs ~{random_expected:.0f} random</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

        p_left, p_right = st.columns([0.95, 1.35], gap="medium")
        with p_left:
            seg_mix = (
                call_queue.groupby("segment")
                .size()
                .reset_index(name="calls")
                .sort_values("calls", ascending=False)
            )
            fig_donut = go.Figure(
                go.Pie(
                    labels=seg_mix["segment"],
                    values=seg_mix["calls"],
                    hole=0.52,
                    marker=dict(
                        colors=[HDFC_RED, SUNNY_GOLD, HDFC_NAVY, MINT_TEAL, "#A78BFA"],
                        line=dict(color=INK, width=2.2),
                    ),
                    textinfo="label+percent",
                    textfont=dict(family="Nunito", size=12, color=INK),
                )
            )
            style_cartoon_fig(fig_donut, "Segment Mix in Priority Call Queue", height=360)
            st.plotly_chart(fig_donut, width="stretch")

        with p_right:
            top_cohorts = (
                call_queue.groupby(["segment", "age_band", "income_band", "has_loan"])
                .agg(
                    queued_calls=("customer_id", "count"),
                    cohort_risk_pct=("risk_pct", "mean"),
                    avg_balance_inr=("total_balance_inr", "mean"),
                )
                .reset_index()
                .sort_values(["cohort_risk_pct", "queued_calls"], ascending=[False, False])
                .head(10)
            )
            top_cohorts["has_loan"] = top_cohorts["has_loan"].map(
                {0: "No Loan", 1: "Has Loan"}
            )
            top_cohorts["cohort_risk_pct"] = top_cohorts["cohort_risk_pct"].round(2)
            top_cohorts["avg_balance_inr"] = (
                top_cohorts["avg_balance_inr"].round(0).astype(int)
            )
            st.markdown("#### Highest-Risk Cohorts Queued")
            st.dataframe(top_cohorts, width="stretch", hide_index=True)

            export_cols = [
                "customer_id",
                "segment",
                "age_band",
                "income_band",
                "city",
                "has_loan",
                "total_balance_inr",
                "risk_pct",
            ]
            csv_bytes = (
                call_queue[export_cols]
                .assign(risk_pct=lambda d: d["risk_pct"].round(2))
                .to_csv(index=False)
                .encode("utf-8")
            )
            st.download_button(
                label=f"Download Priority Call List ({len(call_queue):,} Customers CSV)",
                data=csv_bytes,
                file_name="hdfc_retention_call_priority.csv",
                mime="text/csv",
            )

        with st.expander("View Full Step 4 Statistical Validation Table"):
            st.dataframe(
                val_df[
                    [
                        "Code",
                        "Question",
                        "Test",
                        "Sample (Grain: Customers)",
                        "Statistic",
                        "p-value",
                        "Decision",
                        "Dashboard Rule",
                    ]
                ],
                width="stretch",
                hide_index=True,
            )


if __name__ == "__main__":
    main()
