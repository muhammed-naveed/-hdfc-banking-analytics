"""HDFC Retail Banking Analytics — Single-Page, 2-Tab Retention Dashboard (Domain A).

Every chart sits in its own card with its own filter(s). There are no global filters.
The page never scrolls: chart heights are computed from the browser window height, which a tiny
script reads once on load (it adds ?vh=<height> to the URL). Default below is used if it can't.
"""
from __future__ import annotations

import math
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from data_loader import (
    AGE_ORDER,
    INCOME_ORDER,
    REPORT_DATE,
    SEGMENT_ORDER,
    _zprop,
    compute_validation_summary,
    load_customers_df,
)
from theme import (
    HDFC_NAVY,
    HDFC_RED,
    INK,
    MINT_TEAL,
    SOFT_BLUE,
    SUNNY_GOLD,
    inject_cartoon_css,
    style_cartoon_fig,
    svg_to_data_uri,
)

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
LOGO_SVG = ASSETS_DIR / "hdfc_logo.svg"

DEFAULT_VIEWPORT_H = 780  # browser window height in CSS px, used only if auto-detect fails
ALL_SEG = "All segments"
ALL_AGE = "All ages"
PLOT_CFG = {"displayModeBar": False, "responsive": True}

st.set_page_config(
    page_title="HDFC Retention Dashboard",
    page_icon=str(LOGO_SVG) if LOGO_SVG.exists() else None,
    layout="wide",
    initial_sidebar_state="collapsed",
)
inject_cartoon_css()


def _viewport_h() -> int:
    try:
        vh = int(st.query_params.get("vh", DEFAULT_VIEWPORT_H))
    except (TypeError, ValueError):
        vh = DEFAULT_VIEWPORT_H
    return min(max(vh, 560), 1500)


VH = _viewport_h()
# page chrome (padding, header, tabs, KPI strip, gaps) ~ 214px; each card adds ~58px around its plot
CH = max(130, int((VH - 214) / 2 - 58))


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------
def _safe_rate(df: pd.DataFrame) -> float:
    return float(100.0 * df["is_churned"].mean()) if len(df) else 0.0


def _fmt_p(p: float) -> str:
    if p != p:
        return "p = n/a"
    return "p < 0.0001" if p < 0.0001 else f"p = {p:.4f}"


def _ztest_p(x1: int, n1: int, x2: int, n2: int) -> float:
    if n1 == 0 or n2 == 0:
        return float("nan")
    pool = (x1 + x2) / (n1 + n2)
    if pool in (0.0, 1.0):
        return float("nan")
    return _zprop(x1, n1, x2, n2)[1]


def _subset(df: pd.DataFrame, seg: str | None = None) -> pd.DataFrame:
    return df if (not seg or seg == ALL_SEG) else df[df["segment"] == seg]


def _group_rates(df: pd.DataFrame, col: str, order: list[str]) -> pd.DataFrame:
    g = (
        df.groupby(col)
        .agg(customers=("customer_id", "count"), churned=("is_churned", "sum"))
        .reindex(order)
        .rename_axis(col)
        .reset_index()
    )
    g[["customers", "churned"]] = g[["customers", "churned"]].fillna(0).astype(int)
    g["churn_pct"] = (100.0 * g["churned"] / g["customers"].where(g["customers"] > 0)).fillna(0.0)
    return g


def _head(title: str, tag: str, sub: str) -> str:
    return (
        f'<div class="card-title"><span class="obj-tag">{tag}</span>{title}</div>'
        f'<div class="card-sub">{sub}</div>'
    )


def _empty_fig(msg: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False,
                       font=dict(size=12, color=INK))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return style_cartoon_fig(fig, height=CH)


def _show(fig: go.Figure, key: str) -> None:
    st.plotly_chart(fig, width="stretch", key=key, config=PLOT_CFG)


def _kpi(tint: str, tag_bg: str, tag: str, val: str, sub: str) -> str:
    return (
        f'<div class="kpi-card {tint}"><span class="kpi-tag" style="background:{tag_bg};">{tag}</span>'
        f'<div class="kpi-val">{val}</div><div class="kpi-sub">{sub}</div></div>'
    )


def _seg_filter(key: str, with_all: bool = True) -> str:
    opts = ([ALL_SEG] if with_all else []) + SEGMENT_ORDER
    return st.selectbox("Segment", opts, key=key, label_visibility="collapsed",
                        format_func=lambda v: f"Segment: {v}")


def main() -> None:
    df_all = load_customers_df()
    val_df = compute_validation_summary(df_all)

    bank_total = len(df_all)
    bank_churned = int(df_all["is_churned"].sum())
    bank_rate = 100.0 * bank_churned / bank_total
    logo_uri = svg_to_data_uri(LOGO_SVG) if LOGO_SVG.exists() else ""

    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-logo-wrap">
                <img src="{logo_uri}" style="height:32px;" alt="HDFC Bank Logo"/>
                <div style="min-width:0;">
                    <div style="font-family:'Fredoka',sans-serif;font-size:1.05rem;font-weight:700;color:{INK};line-height:1.1;white-space:nowrap;">
                        Domain A: Retention — Whom to Ring First
                    </div>
                    <div style="font-size:0.7rem;font-weight:700;color:#475569;white-space:nowrap;">
                        {bank_churned:,} of {bank_total:,} customers lost by {REPORT_DATE} — target verified high-risk cohorts.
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

    tab1, tab2 = st.tabs(["Bank Overview & Churn Drivers", "Segment Deep-Dive & Call Plan"])

    # ==================================================================
    # TAB 1 — Objectives 1-5
    # ==================================================================
    with tab1:
        seg_all = _group_rates(df_all, "segment", SEGMENT_ORDER).set_index("segment")
        stu, nri = seg_all.loc["Student"], seg_all.loc["NRI"]
        age_18 = df_all[df_all["age_band"] == "18-24"]
        monthly_all = (df_all[df_all["is_churned"] == 1].groupby("churn_month").size()
                       .sort_values(ascending=False))
        peak_month, peak_count = str(monthly_all.index[0]), int(monthly_all.iloc[0])
        a_all, b_all = df_all[df_all["ab_group"] == "A"], df_all[df_all["ab_group"] == "B"]
        ab_p_all = float(val_df.loc[val_df["Code"] == "Test 2 (F2)", "p_num"].iloc[0])

        k1, k2, k3, k4, k5 = st.columns(5, gap="small")
        k1.markdown(_kpi("red-tint", "#FEE2E2", "Obj 1 · Overall", f"{bank_rate:.2f}%",
                         f"<b>{bank_churned:,}</b> of <b>{bank_total:,}</b> left"), unsafe_allow_html=True)
        k2.markdown(_kpi("gold-tint", "#FEF3C7", "Obj 2 · Top Segment", f"{stu['churn_pct']:.2f}%",
                         f"<b>Student</b> ({int(stu['customers']):,}) vs NRI {nri['churn_pct']:.2f}% "
                         f'<span class="badge-valid">Test 3</span>'), unsafe_allow_html=True)
        k3.markdown(_kpi("blue-tint", "#DBEAFE", "Obj 3 · Youngest", f"{_safe_rate(age_18):.2f}%",
                         f"Band <b>18–24</b> ({len(age_18):,} customers)"), unsafe_allow_html=True)
        k4.markdown(_kpi("mint-tint", "#D1FAE5", "Obj 4 · A vs B",
                         f"{_safe_rate(a_all):.2f}% vs {_safe_rate(b_all):.2f}%",
                         f'p = <b>{ab_p_all:.4f}</b> <span class="badge-myth">No Diff</span>'),
                    unsafe_allow_html=True)
        k5.markdown(_kpi("lav-tint", "#EDE9FE", "Obj 5 · Peak Month", f"{peak_count:,} lost",
                         f"Busiest month: <b>{peak_month}</b>"), unsafe_allow_html=True)

        # ---------- Row 1: Donut | Horizontal bar | Line ----------
        c1, c2, c3 = st.columns([0.95, 1.1, 1.1], gap="small")

        # Obj 1 — DONUT: left vs stayed
        with c1:
            with st.container(border=True, key="card_donut"):
                hl, hf = st.columns([1.2, 1], gap="small", vertical_alignment="center")
                with hf:
                    seg_sel = _seg_filter("f_donut_seg")
                d = _subset(df_all, seg_sel)
                left, n = int(d["is_churned"].sum()), len(d)
                with hl:
                    st.markdown(_head("How many left?", "OBJ 1", f"{left:,} of {n:,} customers left"),
                                unsafe_allow_html=True)
                fig = go.Figure(go.Pie(
                    labels=["Left", "Stayed"], values=[left, n - left], hole=0.62, sort=False,
                    marker=dict(colors=[HDFC_RED, SOFT_BLUE], line=dict(color=INK, width=2)),
                    textinfo="none", direction="clockwise",
                    hovertemplate="<b>%{label}</b>: %{value:,} (%{percent})<extra></extra>",
                ))
                fig.add_annotation(text=f"<b>{_safe_rate(d):.2f}%</b><br>left", x=0.5, y=0.5,
                                   showarrow=False, font=dict(family="Fredoka", size=15, color=INK))
                style_cartoon_fig(fig, height=CH)
                fig.update_layout(showlegend=True, margin=dict(l=6, r=6, t=8, b=28),
                                  legend=dict(orientation="h", x=0.5, xanchor="center", y=0, yanchor="top",
                                              font=dict(size=11)))
                _show(fig, "ch_donut")

        # Obj 2 — HORIZONTAL BAR: segment churn
        with c2:
            with st.container(border=True, key="card_seg"):
                hl, hf = st.columns([1.3, 1], gap="small", vertical_alignment="center")
                with hf:
                    age_sel = st.selectbox("Age band", [ALL_AGE] + AGE_ORDER, key="f_seg_age",
                                           label_visibility="collapsed", format_func=lambda v: f"Age: {v}")
                d = df_all if age_sel == ALL_AGE else df_all[df_all["age_band"] == age_sel]
                g = _group_rates(d, "segment", SEGMENT_ORDER).sort_values("churn_pct")
                base = _safe_rate(d)
                top_seg = g.iloc[-1]["segment"] if len(d) else "-"
                with hl:
                    p3 = float(val_df.loc[val_df["Code"] == "Test 3 (B2)", "p_num"].iloc[0])
                    extra = f" · Student vs others {_fmt_p(p3)}" if age_sel == ALL_AGE else ""
                    st.markdown(_head("Which segment leaves most?", "OBJ 2",
                                      f"Dashed line = {'bank' if age_sel == ALL_AGE else 'slice'} {base:.2f}%{extra}"),
                                unsafe_allow_html=True)
                if d.empty:
                    fig = _empty_fig("No customers in this slice")
                else:
                    cols = [HDFC_RED if s == top_seg else (MINT_TEAL if i == 0 else HDFC_NAVY)
                            for i, s in enumerate(g["segment"])]
                    fig = go.Figure(go.Bar(
                        x=g["churn_pct"], y=g["segment"], orientation="h", width=0.62,
                        marker=dict(color=cols, line=dict(color=INK, width=1.6)),
                        text=[f"{r:.2f}%" for r in g["churn_pct"]],
                        textposition="inside", insidetextanchor="start",
                        textfont=dict(size=11, color=["#FFFFFF" if c != MINT_TEAL else INK for c in cols]),
                        customdata=list(zip(g["churned"], g["customers"])),
                        hovertemplate="<b>%{y}</b><br>Churn: %{x:.2f}%<br>Left: %{customdata[0]:,} of %{customdata[1]:,}<extra></extra>",
                    ))
                    fig.add_vline(x=base, line_dash="dash", line_color=INK, line_width=1.5)
                    fig.update_xaxes(range=[0, max(10.0, float(g["churn_pct"].max()) * 1.12)], title=None)
                    style_cartoon_fig(fig, height=CH)
                _show(fig, "ch_seg")

        # Obj 3 — LINE: churn across age bands
        with c3:
            with st.container(border=True, key="card_age"):
                hl, hf = st.columns([1.3, 1], gap="small", vertical_alignment="center")
                with hf:
                    seg_sel = _seg_filter("f_age_seg")
                d = _subset(df_all, seg_sel)
                g = _group_rates(d, "age_band", AGE_ORDER)
                base = _safe_rate(d)
                top_age = g.loc[g["churn_pct"].idxmax(), "age_band"] if len(d) else "-"
                with hl:
                    st.markdown(_head("Which age band leaves most?", "OBJ 3",
                                      f"Highest: {top_age} · {'bank' if seg_sel == ALL_SEG else seg_sel} avg {base:.2f}%"),
                                unsafe_allow_html=True)
                if d.empty:
                    fig = _empty_fig("No customers in this slice")
                else:
                    fig = go.Figure(go.Scatter(
                        x=g["age_band"], y=g["churn_pct"], mode="lines+markers+text",
                        line=dict(color=HDFC_NAVY, width=3),
                        marker=dict(size=[15 if a == top_age else 10 for a in g["age_band"]],
                                    color=[HDFC_RED if a == top_age else (SUNNY_GOLD if r >= base else MINT_TEAL)
                                           for a, r in zip(g["age_band"], g["churn_pct"])],
                                    line=dict(color=INK, width=1.8)),
                        text=[f"{r:.1f}%" for r in g["churn_pct"]],
                        textposition="top center", cliponaxis=False, textfont=dict(size=10.5, color=INK),
                        customdata=list(zip(g["churned"], g["customers"])),
                        hovertemplate="<b>Age %{x}</b><br>Churn: %{y:.2f}%<br>Left: %{customdata[0]:,} of %{customdata[1]:,}<extra></extra>",
                    ))
                    fig.update_yaxes(range=[0, max(10.0, float(g["churn_pct"].max()) * 1.3)], title=None)
                    fig.update_xaxes(range=[-0.4, 5.4])
                    style_cartoon_fig(fig, height=CH)
                _show(fig, "ch_age")

        # ---------- Row 2: Column chart | Dot plot ----------
        c4, c5 = st.columns([1.35, 1], gap="small")

        # Obj 5 — COLUMN: exits per month
        with c4:
            with st.container(border=True, key="card_month"):
                hl, hf = st.columns([1.55, 1], gap="small", vertical_alignment="center")
                with hf:
                    seg_sel = _seg_filter("f_month_seg")
                d = _subset(df_all, seg_sel)
                m = (d[d["is_churned"] == 1].groupby("churn_month").size().rename("lost")
                     .reset_index().sort_values("churn_month"))
                if m.empty:
                    sub, pk = "No exits in this slice", None
                else:
                    pk = m.loc[m["lost"].idxmax()]
                    sub = f"Busiest month: {pk['churn_month']} with {int(pk['lost']):,} lost · {int(m['lost'].sum()):,} in total"
                with hl:
                    st.markdown(_head("When do customers leave?", "OBJ 5", sub), unsafe_allow_html=True)
                if pk is None:
                    fig = _empty_fig("No exits in this slice")
                else:
                    fig = go.Figure(go.Bar(
                        x=m["churn_month"], y=m["lost"], width=0.6,
                        marker=dict(color=[HDFC_RED if x == pk["churn_month"] else HDFC_NAVY
                                           for x in m["churn_month"]],
                                    line=dict(color=INK, width=1.6)),
                        text=[f"{v:,}" for v in m["lost"]], textposition="outside", cliponaxis=False,
                        textfont=dict(size=10.5, color=INK),
                        hovertemplate="<b>%{x}</b><br>Lost: %{y:,}<extra></extra>",
                    ))
                    fig.update_xaxes(type="category", title=None)
                    fig.update_yaxes(range=[0, float(m["lost"].max()) * 1.18], title=None)
                    style_cartoon_fig(fig, height=CH)
                _show(fig, "ch_month")

        # Obj 4 — DOT PLOT with 95% interval: A vs B
        with c5:
            with st.container(border=True, key="card_ab"):
                hl, hf = st.columns([1.3, 1], gap="small", vertical_alignment="center")
                with hf:
                    seg_sel = _seg_filter("f_ab_seg")
                d = _subset(df_all, seg_sel)
                a, b = d[d["ab_group"] == "A"], d[d["ab_group"] == "B"]
                ra, rb = _safe_rate(a), _safe_rate(b)
                p_ab = _ztest_p(int(a["is_churned"].sum()), len(a), int(b["is_churned"].sum()), len(b))
                verdict = "no evidence of a difference" if (p_ab != p_ab or p_ab >= 0.05) else "significant difference"
                with hl:
                    st.markdown(_head("Do groups A and B differ?", "OBJ 4", f"{_fmt_p(p_ab)} · {verdict}"),
                                unsafe_allow_html=True)
                if len(a) == 0 or len(b) == 0:
                    fig = _empty_fig("Not enough customers in this slice")
                else:
                    ci = [1.96 * 100.0 * math.sqrt(max(r / 100.0 * (1 - r / 100.0), 0) / n)
                          for r, n in ((ra, len(a)), (rb, len(b)))]
                    fig = go.Figure(go.Scatter(
                        x=[ra, rb], y=[f"Group B  (n={len(b):,})", f"Group A  (n={len(a):,})"][::-1],
                        mode="markers+text",
                        marker=dict(size=18, color=[SUNNY_GOLD, HDFC_NAVY], line=dict(color=INK, width=2)),
                        error_x=dict(type="data", array=ci, visible=True, color=INK, thickness=2.5, width=8),
                        text=[f"{ra:.2f}%", f"{rb:.2f}%"], textposition="top center", cliponaxis=False,
                        textfont=dict(size=11.5, color=INK),
                        hovertemplate="<b>%{y}</b><br>Churn: %{x:.2f}% (95% interval shown)<extra></extra>",
                    ))
                    lo = max(0.0, min(ra - ci[0], rb - ci[1]) - 6)
                    hi = max(ra + ci[0], rb + ci[1]) + 6
                    fig.update_xaxes(range=[lo, hi], title=None, ticksuffix="%", showgrid=True,
                                     gridcolor="#E5EAF2")
                    fig.update_yaxes(range=[-0.6, 1.6], showgrid=False)
                    style_cartoon_fig(fig, height=CH)
                _show(fig, "ch_ab")

    # ==================================================================
    # TAB 2 — Objective 6 (any segment) + call plan
    # ==================================================================
    with tab2:
        s0, s1, s2, s3, s4 = st.columns(5, gap="small")
        with s0:
            with st.container(border=True, key="card_pick"):
                st.markdown('<span class="kpi-tag" style="background:#DBEAFE;">Obj 6 · Pick segment</span>',
                            unsafe_allow_html=True)
                spot = st.selectbox("Segment", SEGMENT_ORDER, index=0, key="f_kpi_seg",
                                    label_visibility="collapsed")
        seg_df = df_all[df_all["segment"] == spot]
        seg_n, seg_lost = len(seg_df), int(seg_df["is_churned"].sum())
        seg_rate = _safe_rate(seg_df)
        seg_diff = seg_rate - bank_rate
        inc_t = _group_rates(seg_df, "income_band", INCOME_ORDER).sort_values("churn_pct", ascending=False)
        age_t = _group_rates(seg_df, "age_band", AGE_ORDER).sort_values("churn_pct", ascending=False)
        w_inc, w_inc_r = str(inc_t.iloc[0]["income_band"]), float(inc_t.iloc[0]["churn_pct"])
        w_age, w_age_r = str(age_t.iloc[0]["age_band"]), float(age_t.iloc[0]["churn_pct"])
        badge = (f'<span class="badge-danger">+{seg_diff:.2f} pp vs bank</span>' if seg_diff > 0
                 else f'<span class="badge-valid">{seg_diff:.2f} pp vs bank</span>')
        s1.markdown(_kpi("blue-tint", "#DBEAFE", f"{spot} size", f"{seg_n:,}",
                         f"<b>{seg_lost:,}</b> lost ({100 * seg_n / bank_total:.1f}% of book)"),
                    unsafe_allow_html=True)
        s2.markdown(_kpi("red-tint", "#FEE2E2", f"Churn vs bank ({bank_rate:.2f}%)", f"{seg_rate:.2f}%", badge),
                    unsafe_allow_html=True)
        s3.markdown(_kpi("gold-tint", "#FEF3C7", "Worst income band", w_inc, f"<b>{w_inc_r:.2f}%</b> churn"),
                    unsafe_allow_html=True)
        s4.markdown(_kpi("lav-tint", "#EDE9FE", "Worst age band", w_age, f"<b>{w_age_r:.2f}%</b> churn"),
                    unsafe_allow_html=True)

        r1a, r1b = st.columns(2, gap="small")

        # Income band — AREA chart
        with r1a:
            with st.container(border=True, key="card_inc"):
                hl, hf = st.columns([1.5, 1], gap="small", vertical_alignment="center")
                with hf:
                    sg = _seg_filter("f_inc_seg", with_all=False)
                d = df_all[df_all["segment"] == sg]
                g = _group_rates(d, "income_band", INCOME_ORDER)
                worst = g.loc[g["churn_pct"].idxmax(), "income_band"]
                with hl:
                    st.markdown(_head("Churn by income band", "OBJ 6",
                                      f"Worst: {worst} · bank average {bank_rate:.2f}%"),
                                unsafe_allow_html=True)
                fig = go.Figure(go.Scatter(
                    x=g["income_band"], y=g["churn_pct"], mode="lines+markers+text",
                    line=dict(color=HDFC_NAVY, width=3, shape="spline", smoothing=0.6),
                    fill="tozeroy", fillcolor="rgba(0,76,143,0.14)",
                    marker=dict(size=[14 if b == worst else 9 for b in g["income_band"]],
                                color=[HDFC_RED if b == worst else SUNNY_GOLD for b in g["income_band"]],
                                line=dict(color=INK, width=1.8)),
                    text=[f"{r:.1f}%" for r in g["churn_pct"]], textposition="top center", cliponaxis=False,
                    textfont=dict(size=10.5, color=INK),
                    customdata=list(zip(g["churned"], g["customers"])),
                    hovertemplate="<b>Income %{x}</b><br>Churn: %{y:.2f}%<br>Left: %{customdata[0]:,} of %{customdata[1]:,}<extra></extra>",
                ))
                fig.update_yaxes(range=[0, max(10.0, float(g["churn_pct"].max()) * 1.3)], title=None)
                fig.update_xaxes(range=[-0.35, 4.35])
                style_cartoon_fig(fig, height=CH)
                _show(fig, "ch_inc")

        # Age band — LOLLIPOP
        with r1b:
            with st.container(border=True, key="card_age2"):
                hl, hf = st.columns([1.5, 1], gap="small", vertical_alignment="center")
                with hf:
                    sg = _seg_filter("f_age2_seg", with_all=False)
                d = df_all[df_all["segment"] == sg]
                g = _group_rates(d, "age_band", AGE_ORDER)
                worst = g.loc[g["churn_pct"].idxmax(), "age_band"]
                with hl:
                    st.markdown(_head("Churn by age band", "OBJ 6",
                                      f"Worst: {worst} · bank average {bank_rate:.2f}%"),
                                unsafe_allow_html=True)
                fig = go.Figure()
                fig.add_trace(go.Bar(x=g["age_band"], y=g["churn_pct"], width=0.05,
                                     marker=dict(color=INK), hoverinfo="skip"))
                fig.add_trace(go.Scatter(
                    x=g["age_band"], y=g["churn_pct"], mode="markers+text",
                    marker=dict(size=[18 if a == worst else 13 for a in g["age_band"]],
                                color=[HDFC_RED if a == worst else (SUNNY_GOLD if r >= bank_rate else MINT_TEAL)
                                       for a, r in zip(g["age_band"], g["churn_pct"])],
                                line=dict(color=INK, width=2)),
                    text=[f"{r:.1f}%" for r in g["churn_pct"]], textposition="top center", cliponaxis=False,
                    textfont=dict(size=10.5, color=INK),
                    customdata=list(zip(g["churned"], g["customers"])),
                    hovertemplate="<b>Age %{x}</b><br>Churn: %{y:.2f}%<br>Left: %{customdata[0]:,} of %{customdata[1]:,}<extra></extra>",
                ))
                fig.update_yaxes(range=[0, max(10.0, float(g["churn_pct"].max()) * 1.3)], title=None)
                style_cartoon_fig(fig, height=CH)
                _show(fig, "ch_age2")

        r2a, r2b = st.columns(2, gap="small")

        # Age x income — HEATMAP
        with r2a:
            with st.container(border=True, key="card_hm"):
                hl, hf = st.columns([1.5, 1], gap="small", vertical_alignment="center")
                with hf:
                    sg = _seg_filter("f_hm_seg", with_all=False)
                d = df_all[df_all["segment"] == sg]
                with hl:
                    st.markdown(_head("Age × income churn heatmap", "OBJ 6",
                                      "Redder = higher churn · hover for customer counts"),
                                unsafe_allow_html=True)
                pivot = (d.groupby(["age_band", "income_band"])["is_churned"].mean().mul(100)
                         .unstack("income_band").reindex(index=AGE_ORDER, columns=INCOME_ORDER))
                counts = (d.groupby(["age_band", "income_band"])["customer_id"].count()
                          .unstack("income_band").reindex(index=AGE_ORDER, columns=INCOME_ORDER)
                          .fillna(0).astype(int))
                text = [[f"{pivot.loc[a, i]:.1f}%" if pd.notna(pivot.loc[a, i]) else ""
                         for i in INCOME_ORDER] for a in AGE_ORDER]
                fig = go.Figure(go.Heatmap(
                    z=pivot.values, x=INCOME_ORDER, y=AGE_ORDER,
                    colorscale=[[0, "#DBEAFE"], [0.5, SUNNY_GOLD], [1, HDFC_RED]],
                    text=text, texttemplate="%{text}", textfont=dict(size=10.5, color=INK),
                    customdata=counts.values, xgap=2, ygap=2, showscale=False,
                    hovertemplate="Age %{y} × Income %{x}<br>Churn: %{z:.2f}%<br>Customers: %{customdata:,}<extra></extra>",
                ))
                fig.update_yaxes(autorange="reversed", showgrid=False)
                style_cartoon_fig(fig, height=CH)
                _show(fig, "ch_hm")

        # Call plan — STACKED COLUMNS by age band (loan / no loan)
        with r2b:
            with st.container(border=True, key="card_call"):
                hl, hf1, hf2, hf3 = st.columns([1.15, 1.0, 0.8, 0.85], gap="small", vertical_alignment="center")
                with hf1:
                    sg = _seg_filter("f_call_seg", with_all=False)
                with hf2:
                    budget = st.selectbox("Call budget", [300, 500, 1000, 1500], index=1, key="f_call_budget",
                                          label_visibility="collapsed", format_func=lambda v: f"Calls: {v:,}")
                d = df_all[df_all["segment"] == sg]
                active = d[d["is_churned"] == 0].copy()
                cohort = (d.groupby(["age_band", "income_band", "has_loan"])
                          .agg(total=("customer_id", "count"), churned=("is_churned", "sum")).reset_index())
                cohort["risk_pct"] = 100.0 * (cohort["churned"] + 1.855) / (cohort["total"] + 10.0)
                queue = (active.merge(cohort[["age_band", "income_band", "has_loan", "risk_pct"]],
                                      on=["age_band", "income_band", "has_loan"], how="left")
                         .sort_values(["risk_pct", "total_balance_inr"], ascending=[False, False])
                         .head(budget))
                csv_bytes = (queue[["customer_id", "segment", "age_band", "income_band", "city", "has_loan",
                                    "total_balance_inr", "risk_pct"]]
                             .assign(risk_pct=lambda x: x["risk_pct"].round(2))
                             .to_csv(index=False).encode("utf-8"))
                with hf3:
                    st.download_button("Export CSV", data=csv_bytes,
                                       file_name=f"hdfc_{sg.lower().replace(' ', '_')}_calls.csv",
                                       mime="text/csv", width="stretch", key="dl_calls")
                if queue.empty:
                    sub = "No active customers to call"
                else:
                    top_age = queue["age_band"].value_counts().idxmax()
                    sub = f"Top {len(queue):,} active {sg} · most calls go to age {top_age}"
                with hl:
                    st.markdown(_head("Call plan: who to ring", "ACTION", sub), unsafe_allow_html=True)
                if queue.empty:
                    fig = _empty_fig("No active customers to call")
                else:
                    mix = (queue.groupby(["age_band", "has_loan"]).size().unstack("has_loan", fill_value=0)
                           .reindex(AGE_ORDER, fill_value=0))
                    for col in (0, 1):
                        if col not in mix.columns:
                            mix[col] = 0
                    fig = go.Figure()
                    for col, name, colr in ((0, "No loan", HDFC_RED), (1, "Has loan", SOFT_BLUE)):
                        fig.add_trace(go.Bar(
                            x=mix.index, y=mix[col], name=name, width=0.6,
                            marker=dict(color=colr, line=dict(color=INK, width=1.6)),
                            text=[f"{v:,}" if v else "" for v in mix[col]], textposition="inside",
                            textfont=dict(size=10, color=INK),
                            hovertemplate="<b>Age %{x}</b><br>" + name + ": %{y:,} calls<extra></extra>",
                        ))
                    fig.update_layout(barmode="stack", uniformtext=dict(minsize=8, mode="hide"))
                    style_cartoon_fig(fig, height=CH)
                    fig.update_layout(showlegend=True, margin=dict(l=6, r=10, t=22, b=6),
                                      legend=dict(orientation="h", x=1, xanchor="right", y=1.12, yanchor="bottom",
                                                  font=dict(size=10.5)))
                _show(fig, "ch_call")

    # One-time: read the browser window height so charts fit exactly, then reload with ?vh=
    components.html(
        """<script>
        (function(){try{var p=window.parent;var h=Math.round(p.innerHeight/10)*10;
        var u=new URL(p.location.href);var cur=parseInt(u.searchParams.get('vh')||'0');
        if(Math.abs(cur-h)>15){u.searchParams.set('vh',h);p.location.replace(u.toString());}}catch(e){}})();
        </script>""",
        height=0,
    )


if __name__ == "__main__":
    main()
