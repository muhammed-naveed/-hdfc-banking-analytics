"""HDFC Retail Banking Analytics — Strict Single-Page 2-Tab Retention Dashboard."""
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
    # Top Row: Compact Header + Inline Filter Controls
    # ------------------------------------------------------------------
    hdr_col, f_seg_col, f_age_col, f_call_col = st.columns(
        [3.1, 1.0, 0.9, 0.8], gap="small"
    )

    with hdr_col:
        st.markdown(
            f"""
            <div class="hero-card">
                <div class="hero-logo-wrap">
                    <div class="hero-logo-float">
                        <img src="{logo_uri}" style="height:42px;" alt="HDFC Bank Logo"/>
                    </div>
                    <div>
                        <div style="font-family:'Fredoka',sans-serif;font-size:1.18rem;font-weight:700;color:{INK};line-height:1.05;">
                            Domain A: Retention — Whom to Ring First
                        </div>
                        <div style="font-size:0.76rem;font-weight:700;color:#475569;margin-top:2px;">
                            5,194 of 28,000 customers lost by {REPORT_DATE} — target verified high-risk cohorts.
                        </div>
                    </div>
                </div>
                <div style="display:flex;gap:6px;align-items:center;">
                    <span class="comic-pill alert"><span class="pulse-dot"></span> 18–24 &amp; Student</span>
                    <span class="comic-pill navy">{bank_rate:.2f}% Bank</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with f_seg_col:
        spotlight_seg = st.selectbox(
            "Segment (Tab 2)",
            options=SEGMENT_ORDER,
            index=2,
            key="spotlight_segment_picker",
        )
    with f_age_col:
        age_filter = st.selectbox(
            "Age Band (Tab 1)",
            options=["All Ages"] + AGE_ORDER,
            index=0,
        )
    with f_call_col:
        call_budget = st.selectbox(
            "Call Budget",
            options=[300, 500, 1000, 1500],
            index=1,
        )

    df = df_all if age_filter == "All Ages" else df_all[df_all["age_band"] == age_filter]

    # ------------------------------------------------------------------
    # KPI Metric Strip (Domain A Objectives 1-5)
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

    k1, k2, k3, k4, k5 = st.columns(5, gap="small")
    with k1:
        sub1 = (
            f"Slice: <b>{filt_churned:,}</b> / <b>{filt_total:,}</b>"
            if age_filter != "All Ages"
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
    with k2:
        st.markdown(
            f"""
            <div class="kpi-card gold-tint">
                <span class="kpi-tag" style="background:#FEF3C7;">Obj 2 · Top Segment</span>
                <div class="kpi-val">{stu_row['churn_pct']:.2f}%</div>
                <div class="kpi-sub"><b>Student</b> ({int(stu_row['customers']):,}) vs NRI {nri_row['churn_pct']:.2f}% <span class="badge-valid">Test 3</span></div>
                <div class="meter-track"><div class="meter-fill" style="width:{min(100, stu_row['churn_pct'] * 2.5):.1f}%;background-color:{SUNNY_GOLD};"></div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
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
    with k4:
        st.markdown(
            f"""
            <div class="kpi-card mint-tint">
                <span class="kpi-tag" style="background:#D1FAE5;">Obj 4 · A vs B</span>
                <div class="kpi-val">{_safe_rate(ab_a):.2f}% vs {_safe_rate(ab_b):.2f}%</div>
                <div class="kpi-sub">p = <b>{ab_p:.4f}</b> <span class="badge-myth">No Diff</span></div>
                <div class="meter-track"><div class="meter-fill" style="width:46%;background-color:{MINT_TEAL};"></div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k5:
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
    # Two Non-Scrollable Single-Page Tabs (Diverse Charts per Tab)
    # ------------------------------------------------------------------
    tab1, tab2 = st.tabs(
        [
            "Bank Overview & Churn Drivers",
            "Segment Deep-Dive & Call Plan",
        ]
    )

    # ==================================================================
    # TAB 1: 2x2 GRID (Donut + Vertical Bar + Spline Area + Lollipop)
    # ==================================================================
    with tab1:
        t1_r1_c1, t1_r1_c2 = st.columns([0.92, 1.18], gap="small")

        with t1_r1_c1:
            # Chart 1 (Donut): Share of Churned Customers across Segments
            churn_share = (
                df[df["is_churned"] == 1]
                .groupby("segment")
                .size()
                .reindex(SEGMENT_ORDER, fill_value=0)
                .reset_index(name="lost")
            )
            fig_donut = go.Figure(
                go.Pie(
                    labels=churn_share["segment"],
                    values=churn_share["lost"],
                    hole=0.56,
                    marker=dict(
                        colors=[HDFC_RED, SUNNY_GOLD, HDFC_NAVY, "#8B5CF6", MINT_TEAL],
                        line=dict(color=INK, width=1.8),
                    ),
                    textinfo="label+percent",
                    textfont=dict(size=10, color=INK),
                    hovertemplate="<b>%{label}</b><br>Lost: %{value:,} (%{percent})<extra></extra>",
                    showlegend=False,
                )
            )
            fig_donut.add_annotation(
                text=f"<b>{filt_churned:,}</b><br>Lost ({filt_rate:.1f}%)",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(family="Fredoka", size=12, color=INK),
            )
            style_cartoon_fig(fig_donut, "Share of Lost Customers (Donut)", height=204)
            fig_donut.update_layout(margin=dict(l=8, r=8, t=32, b=8))
            st.plotly_chart(fig_donut, width="stretch")

        with t1_r1_c2:
            # Chart 2 (Vertical Bar): Segment Churn Rate Comparison (Test 3)
            seg_filt = (
                df.groupby("segment")
                .agg(customers=("customer_id", "count"), churned=("is_churned", "sum"))
                .reset_index()
            )
            seg_filt["churn_pct"] = 100.0 * seg_filt["churned"] / seg_filt["customers"]
            seg_filt = seg_filt.sort_values("churn_pct", ascending=False)

            fig_seg = go.Figure(
                go.Bar(
                    x=seg_filt["segment"],
                    y=seg_filt["churn_pct"],
                    width=0.52,
                    marker=dict(
                        color=[
                            HDFC_RED
                            if s == "Student"
                            else (MINT_TEAL if s == "NRI" else HDFC_NAVY)
                            for s in seg_filt["segment"]
                        ],
                        line=dict(color=INK, width=2),
                    ),
                    text=[
                        f"{r:.2f}%<br>({n:,})"
                        for r, n in zip(seg_filt["churn_pct"], seg_filt["customers"])
                    ],
                    textposition="outside",
                    textfont=dict(size=10, color=INK),
                    hovertemplate="<b>%{x}</b><br>Churn: %{y:.2f}%<extra></extra>",
                )
            )
            fig_seg.add_hline(
                y=bank_rate,
                line_dash="dash",
                line_color=INK,
                line_width=1.6,
                annotation_text=f"Bank {bank_rate:.2f}%",
                annotation_position="top right",
            )
            fig_seg.update_yaxes(
                range=[0, max(32, seg_filt["churn_pct"].max() + 7)], title=None
            )
            style_cartoon_fig(
                fig_seg,
                "Segment Churn: Student 24.53% vs NRI 15.77% (Test 3: p < 0.0001)",
                height=204,
            )
            st.plotly_chart(fig_seg, width="stretch")

        t1_r2_c1, t1_r2_c2 = st.columns([1.15, 1.0], gap="small")

        with t1_r2_c1:
            # Chart 3 (Spline Area/Line): Monthly Exits Trend (Peak 2025-03 = 684)
            m_df = (
                df[df["is_churned"] == 1]
                .groupby("churn_month")
                .size()
                .reset_index(name="churned")
                .sort_values("churn_month")
            )
            max_row = m_df.loc[m_df["churned"].idxmax()]
            fig_m = go.Figure(
                go.Scatter(
                    x=m_df["churn_month"],
                    y=m_df["churned"],
                    mode="lines+markers+text",
                    line=dict(color=HDFC_NAVY, width=3, shape="spline"),
                    marker=dict(
                        size=[
                            14 if m == max_row["churn_month"] else 8
                            for m in m_df["churn_month"]
                        ],
                        color=[
                            HDFC_RED if m == max_row["churn_month"] else SUNNY_GOLD
                            for m in m_df["churn_month"]
                        ],
                        line=dict(color=INK, width=1.8),
                    ),
                    text=[f"{v}" for v in m_df["churned"]],
                    textposition="top center",
                    textfont=dict(family="Fredoka", size=10.5, color=INK),
                    fill="tozeroy",
                    fillcolor="rgba(0, 76, 143, 0.12)",
                    hovertemplate="<b>%{x}</b><br>Lost: %{y:,}<extra></extra>",
                )
            )
            fig_m.add_annotation(
                x=max_row["churn_month"],
                y=int(max_row["churned"]),
                text=f"Peak {max_row['churn_month']}: {int(max_row['churned'])}",
                showarrow=True,
                arrowhead=2,
                ax=0,
                ay=-24,
                bgcolor=SUNNY_GOLD,
                bordercolor=INK,
                borderwidth=1.5,
                font=dict(family="Fredoka", size=10.5, color=INK),
            )
            fig_m.update_yaxes(
                range=[0, max(860, int(m_df["churned"].max()) + 190)], title=None
            )
            style_cartoon_fig(
                fig_m, "Monthly Exits Trend (Busiest: 2025-03 with 684 Lost)", height=204
            )
            st.plotly_chart(fig_m, width="stretch")

        with t1_r2_c2:
            # Chart 4 (Lollipop): Age Band Churn (18-24 = 24.10%)
            age_plot = (
                df_all.groupby("age_band")
                .agg(customers=("customer_id", "count"), churned=("is_churned", "sum"))
                .reindex(AGE_ORDER)
                .reset_index()
            )
            age_plot["churn_pct"] = 100.0 * age_plot["churned"] / age_plot["customers"]

            fig_age = go.Figure()
            for _, row in age_plot.iterrows():
                fig_age.add_shape(
                    type="line",
                    x0=row["age_band"],
                    x1=row["age_band"],
                    y0=0,
                    y1=row["churn_pct"],
                    line=dict(color=INK, width=3),
                )
            fig_age.add_trace(
                go.Scatter(
                    x=age_plot["age_band"],
                    y=age_plot["churn_pct"],
                    mode="markers+text",
                    marker=dict(
                        size=[
                            19 if a == age_filter or (age_filter == "All Ages" and a == "18-24") else 13
                            for a in age_plot["age_band"]
                        ],
                        color=[
                            HDFC_RED
                            if a == "18-24"
                            else (SUNNY_GOLD if r >= bank_rate else MINT_TEAL)
                            for a, r in zip(age_plot["age_band"], age_plot["churn_pct"])
                        ],
                        line=dict(color=INK, width=2),
                    ),
                    text=[f"{r:.2f}%" for r in age_plot["churn_pct"]],
                    textposition="top center",
                    textfont=dict(family="Fredoka", size=10.5, color=INK),
                    customdata=list(zip(age_plot["churned"], age_plot["customers"])),
                    hovertemplate=(
                        "<b>Age %{x}</b><br>Churn: %{y:.2f}%<br>"
                        "Left: %{customdata[0]:,} / %{customdata[1]:,}<extra></extra>"
                    ),
                    showlegend=False,
                )
            )
            fig_age.add_hline(
                y=bank_rate,
                line_dash="dash",
                line_color=INK,
                line_width=1.6,
                annotation_text=f"Bank {bank_rate:.2f}%",
            )
            fig_age.update_yaxes(range=[0, 31], title=None)
            style_cartoon_fig(
                fig_age, "Age Band Churn: Youngest 18–24 Highest (24.10%)", height=204
            )
            st.plotly_chart(fig_age, width="stretch")

    # ==================================================================
    # TAB 2: SEGMENT DEEP-DIVE & CALL PLAN (Heatmap + Horizontal Bar + Grouped Bar)
    # ==================================================================
    with tab2:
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

        # Objective 6 Summary Strip + Priority CSV Download aligned in 1 row
        m1, m2, m3, m4, m5 = st.columns([1, 1, 1, 1, 1.1], gap="small")
        with m1:
            st.markdown(
                f"""
                <div class="kpi-card blue-tint">
                    <span class="kpi-tag" style="background:#DBEAFE;">{spotlight_seg} Size</span>
                    <div class="kpi-val">{seg_n:,}</div>
                    <div class="kpi-sub"><b>{seg_lost:,}</b> lost ({100*seg_n/bank_total:.1f}% book)</div>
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

        # Build prioritized call list for the selected segment
        active_seg = seg_df[seg_df["is_churned"] == 0].copy()
        cohort_risk = (
            seg_df.groupby(["age_band", "income_band", "has_loan"])
            .agg(total=("customer_id", "count"), churned=("is_churned", "sum"))
            .reset_index()
        )
        cohort_risk["risk_pct"] = (
            100.0 * (cohort_risk["churned"] + 1.855) / (cohort_risk["total"] + 10.0)
        )
        call_queue = (
            active_seg.merge(
                cohort_risk[["age_band", "income_band", "has_loan", "risk_pct"]],
                on=["age_band", "income_band", "has_loan"],
                how="left",
            )
            .sort_values(["risk_pct", "total_balance_inr"], ascending=[False, False])
            .head(call_budget)
        )
        csv_bytes = (
            call_queue[
                [
                    "customer_id",
                    "segment",
                    "age_band",
                    "income_band",
                    "city",
                    "has_loan",
                    "total_balance_inr",
                    "risk_pct",
                ]
            ]
            .assign(risk_pct=lambda d: d["risk_pct"].round(2))
            .to_csv(index=False)
            .encode("utf-8")
        )
        with m5:
            st.markdown(
                f"""
                <div class="kpi-card mint-tint" style="margin-bottom:4px;">
                    <span class="kpi-tag" style="background:#D1FAE5;">Call Queue</span>
                    <div class="kpi-sub">Top <b>{len(call_queue):,}</b> active {spotlight_seg}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.download_button(
                label=f"Export Call List ({len(call_queue):,})",
                data=csv_bytes,
                file_name=f"hdfc_{spotlight_seg.lower().replace(' ', '_')}_calls.csv",
                mime="text/csv",
                width="stretch",
            )

        # 3 Distinct Charts Row: Heatmap + Horizontal Bar + Grouped Bar
        t2_c1, t2_c2, t2_c3 = st.columns([1.22, 0.92, 1.0], gap="small")

        with t2_c1:
            # Chart 1 (Heatmap): Age x Income Churn Matrix in Segment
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
                    textfont=dict(size=9.5, color=INK),
                    hovertemplate="Age %{y} × Income %{x}<br>Churn: %{z:.2f}%<extra></extra>",
                    showscale=False,
                )
            )
            style_cartoon_fig(
                fig_hm, f"{spotlight_seg}: Age × Income Churn Heatmap", height=320
            )
            st.plotly_chart(fig_hm, width="stretch")

        with t2_c2:
            # Chart 2 (Horizontal Bar): Income Band Churn Ranking in Segment
            inc_plot = inc_tbl.sort_values("churn_pct", ascending=True).reset_index()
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
                    text=[
                        f" {r:.1f}% ({n:,})"
                        for r, n in zip(inc_plot["churn_pct"], inc_plot["customers"])
                    ],
                    textposition="outside",
                    textfont=dict(size=10, color=INK),
                    hovertemplate="<b>Income %{y}</b><br>Churn: %{x:.2f}%<extra></extra>",
                )
            )
            fig_inc.add_vline(
                x=bank_rate,
                line_dash="dash",
                line_color=INK,
                line_width=1.6,
                annotation_text=f"Bank {bank_rate:.2f}%",
                annotation_position="top right",
            )
            fig_inc.update_xaxes(
                range=[0, max(38, inc_plot["churn_pct"].max() + 10)], title=None
            )
            style_cartoon_fig(
                fig_inc, f"{spotlight_seg}: Income Band Ranking", height=320
            )
            st.plotly_chart(fig_inc, width="stretch")

        with t2_c3:
            # Chart 3 (Grouped Bar): A vs B Guardrail inside Segment vs Bank
            seg_a = seg_df[seg_df["ab_group"] == "A"]
            seg_b = seg_df[seg_df["ab_group"] == "B"]
            seg_no_loan = seg_df[seg_df["has_loan"] == 0]
            seg_has_loan = seg_df[seg_df["has_loan"] == 1]

            cats = ["Group A vs B (Test 2)", "No Loan vs Has Loan"]
            fig_grp = go.Figure(
                data=[
                    go.Bar(
                        name="Group A / No Loan",
                        x=cats,
                        y=[_safe_rate(ab_a), _safe_rate(seg_no_loan)],
                        marker=dict(color=[SUNNY_GOLD, HDFC_RED], line=dict(color=INK, width=2)),
                        text=[f"{_safe_rate(ab_a):.2f}%", f"{_safe_rate(seg_no_loan):.2f}%"],
                        textposition="outside",
                        textfont=dict(size=10.5, color=INK),
                    ),
                    go.Bar(
                        name="Group B / Has Loan",
                        x=cats,
                        y=[_safe_rate(ab_b), _safe_rate(seg_has_loan)],
                        marker=dict(color=["#93C5FD", MINT_TEAL], line=dict(color=INK, width=2)),
                        text=[f"{_safe_rate(ab_b):.2f}%", f"{_safe_rate(seg_has_loan):.2f}%"],
                        textposition="outside",
                        textfont=dict(size=10.5, color=INK),
                    ),
                ]
            )
            fig_grp.add_hline(y=bank_rate, line_dash="dash", line_color=INK, line_width=1.6)
            fig_grp.add_annotation(
                x=0,
                y=max(_safe_rate(ab_a), _safe_rate(ab_b)) + 4.5,
                text=f"p = {ab_p:.4f} (Equal)",
                showarrow=False,
                bgcolor="#FEF3C7",
                bordercolor=INK,
                borderwidth=1.5,
                font=dict(size=10, color=INK),
            )
            fig_grp.update_layout(barmode="group", showlegend=False)
            fig_grp.update_yaxes(
                range=[
                    0,
                    max(
                        31,
                        _safe_rate(seg_no_loan) + 7,
                        _safe_rate(seg_has_loan) + 7,
                    ),
                ],
                title=None,
            )
            style_cartoon_fig(
                fig_grp, f"A/B (p={ab_p:.4f}) & {spotlight_seg} Loan Split", height=320
            )
            st.plotly_chart(fig_grp, width="stretch")


if __name__ == "__main__":
    main()
