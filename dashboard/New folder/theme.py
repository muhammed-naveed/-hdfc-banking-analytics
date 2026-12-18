"""Cartoonish Pop-Bank UI theme with strict 100vh no-scroll viewport enforcement."""
from __future__ import annotations

import base64
from pathlib import Path
import plotly.graph_objects as go
import streamlit as st

HDFC_NAVY = "#004C8F"
HDFC_RED = "#ED232A"
SUNNY_GOLD = "#FFB703"
MINT_TEAL = "#2EC4B6"
PEACH_POP = "#FFE8E6"
CREAM_BG = "#FFFDF7"
INK = "#1E293B"


def svg_to_data_uri(svg_path: Path) -> str:
    data = svg_path.read_bytes()
    b64 = base64.b64encode(data).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def inject_cartoon_css() -> None:
    """Inject animated neo-cartoon theme with strict non-scrollable 100vh viewport fit."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@500;600;700;800&display=swap');

        /* 1. Strict 100vh non-scrollable viewport enforcement */
        html, body, .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        .main {{
            height: 100vh !important;
            max-height: 100vh !important;
            overflow: hidden !important;
        }}
        header[data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        section[data-testid="stSidebar"],
        [data-testid="stSidebarCollapsedControl"],
        footer {{
            display: none !important;
        }}
        .main .block-container,
        [data-testid="stMainBlockContainer"] {{
            height: 100vh !important;
            max-height: 100vh !important;
            overflow: hidden !important;
            padding: 0.45rem 1.15rem 0.3rem 1.15rem !important;
            max-width: 100% !important;
        }}
        div[data-testid="stVerticalBlock"] {{
            gap: 0.35rem !important;
        }}

        /* App Canvas with subtle comic dot grid */
        .stApp {{
            background-color: {CREAM_BG};
            background-image: radial-gradient(#CBD5E1 1.05px, transparent 1.05px);
            background-size: 20px 20px;
            font-family: 'Nunito', sans-serif;
            color: {INK};
        }}

        h1, h2, h3, h4, .cartoon-title {{
            font-family: 'Fredoka', sans-serif !important;
            color: {INK};
            margin: 0 !important;
        }}

        /* Keyframe Animations */
        @keyframes popIn {{
            0% {{ opacity: 0; transform: translateY(8px) scale(0.985); }}
            100% {{ opacity: 1; transform: translateY(0) scale(1); }}
        }}
        @keyframes floaty {{
            0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
            50% {{ transform: translateY(-3px) rotate(-1deg); }}
        }}
        @keyframes pulseDot {{
            0%, 100% {{ transform: scale(1); box-shadow: 0 0 0 0 rgba(237, 35, 42, 0.55); }}
            50% {{ transform: scale(1.14); box-shadow: 0 0 0 5px rgba(237, 35, 42, 0); }}
        }}
        @keyframes stripeSlide {{
            0% {{ background-position: 0 0; }}
            100% {{ background-position: 40px 0; }}
        }}

        /* Compact Hero Bar */
        .hero-card {{
            background: linear-gradient(135deg, #FFFFFF 0%, #EFF6FF 65%, #FEF3C7 100%);
            border: 2.5px solid {INK};
            border-radius: 16px;
            box-shadow: 4px 4px 0px {INK};
            padding: 6px 14px;
            animation: popIn 0.4s ease;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
            min-height: 54px;
        }}
        .hero-logo-wrap {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .hero-logo-float {{
            animation: floaty 3.6s ease-in-out infinite;
            display: inline-block;
        }}
        .comic-pill {{
            display: inline-flex;
            align-items: center;
            gap: 5px;
            padding: 3px 10px;
            border-radius: 999px;
            border: 2px solid {INK};
            box-shadow: 2px 2px 0px {INK};
            font-weight: 800;
            font-size: 0.72rem;
            background: #FFFFFF;
            color: {INK};
            white-space: nowrap;
        }}
        .comic-pill.alert {{ background: {PEACH_POP}; color: #991B1B; }}
        .comic-pill.navy {{ background: {HDFC_NAVY}; color: #FFFFFF; }}
        .pulse-dot {{
            display: inline-block;
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: {HDFC_RED};
            border: 1.5px solid {INK};
            animation: pulseDot 2s ease-in-out infinite;
        }}

        /* Compact Inline Filter Selectboxes */
        div[data-testid="stSelectbox"] label {{
            font-size: 0.72rem !important;
            font-weight: 800 !important;
            color: {HDFC_NAVY} !important;
            margin-bottom: 1px !important;
            min-height: 0 !important;
        }}
        div[data-testid="stSelectbox"] > div > div {{
            border: 2px solid {INK} !important;
            border-radius: 12px !important;
            box-shadow: 2.5px 2.5px 0px {INK} !important;
            background: #FFFFFF !important;
            min-height: 34px !important;
            font-size: 0.82rem !important;
            font-weight: 700 !important;
        }}

        /* Compact KPI Cards */
        .kpi-card {{
            background: #FFFFFF;
            border: 2.5px solid {INK};
            border-radius: 14px;
            box-shadow: 3.5px 3.5px 0px {INK};
            padding: 6px 10px;
            height: 100%;
            transition: transform 0.15s ease, box-shadow 0.15s ease;
            animation: popIn 0.45s ease backwards;
        }}
        .kpi-card:hover {{
            transform: translate(-2px, -2px);
            box-shadow: 5px 5px 0px {HDFC_NAVY};
        }}
        .kpi-card.red-tint {{ background: linear-gradient(180deg, #FFF5F5 0%, #FFFFFF 100%); }}
        .kpi-card.blue-tint {{ background: linear-gradient(180deg, #EFF6FF 0%, #FFFFFF 100%); }}
        .kpi-card.gold-tint {{ background: linear-gradient(180deg, #FFFBEB 0%, #FFFFFF 100%); }}
        .kpi-card.mint-tint {{ background: linear-gradient(180deg, #ECFDF5 0%, #FFFFFF 100%); }}
        .kpi-card.lav-tint {{ background: linear-gradient(180deg, #F5F3FF 0%, #FFFFFF 100%); }}

        .kpi-tag {{
            display: inline-block;
            font-size: 0.63rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.45px;
            padding: 1px 7px;
            border-radius: 999px;
            border: 1.5px solid {INK};
            margin-bottom: 2px;
        }}
        .kpi-val {{
            font-family: 'Fredoka', sans-serif;
            font-size: 1.28rem;
            font-weight: 700;
            line-height: 1.08;
            color: {INK};
        }}
        .kpi-sub {{
            font-size: 0.72rem;
            font-weight: 700;
            color: #475569;
            line-height: 1.18;
            margin-top: 1px;
        }}
        .meter-track {{
            width: 100%;
            height: 6px;
            background: #E2E8F0;
            border: 1.5px solid {INK};
            border-radius: 999px;
            overflow: hidden;
            margin-top: 4px;
        }}
        .meter-fill {{
            height: 100%;
            border-radius: 999px;
            background-image: linear-gradient(
                45deg,
                rgba(255,255,255,0.28) 25%,
                transparent 25%,
                transparent 50%,
                rgba(255,255,255,0.28) 50%,
                rgba(255,255,255,0.28) 75%,
                transparent 75%,
                transparent
            );
            background-size: 20px 20px;
            animation: stripeSlide 1.4s linear infinite;
        }}

        /* Styled Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            background: transparent;
            padding: 0 0 2px 0;
        }}
        .stTabs [data-baseweb="tab"] {{
            background: #FFFFFF;
            border: 2.2px solid {INK};
            border-radius: 12px;
            box-shadow: 2.5px 2.5px 0px {INK};
            padding: 4px 14px;
            font-family: 'Fredoka', sans-serif;
            font-size: 0.88rem;
            font-weight: 600;
            color: {INK};
            transition: transform 0.14s ease, box-shadow 0.14s ease;
        }}
        .stTabs [data-baseweb="tab"]:hover {{
            transform: translate(-1px, -1px);
            background: #FEF3C7;
        }}
        .stTabs [aria-selected="true"] {{
            background: {HDFC_NAVY} !important;
            color: #FFFFFF !important;
            box-shadow: 2.5px 2.5px 0px {HDFC_RED} !important;
        }}

        /* Download Button */
        .stDownloadButton > button {{
            background: {SUNNY_GOLD};
            color: {INK};
            border: 2.2px solid {INK};
            border-radius: 12px;
            box-shadow: 3px 3px 0px {INK};
            font-family: 'Fredoka', sans-serif;
            font-weight: 600;
            font-size: 0.82rem;
            padding: 0.3rem 0.75rem;
            min-height: 34px;
        }}
        .stDownloadButton > button:hover {{
            transform: translate(-1px, -1px);
            box-shadow: 4px 4px 0px {INK};
            background: #FFD166;
            color: {INK};
        }}

        /* Chart Containers */
        div[data-testid="stPlotlyChart"] {{
            background: #FFFFFF;
            border: 2.5px solid {INK};
            border-radius: 14px;
            box-shadow: 3.5px 3.5px 0px {INK};
            padding: 4px 6px 2px 6px;
            animation: popIn 0.45s ease;
        }}

        /* Badges */
        .badge-valid {{
            display: inline-block;
            background: #D1FAE5;
            color: #065F46;
            border: 1.5px solid {INK};
            border-radius: 999px;
            padding: 0px 6px;
            font-size: 0.64rem;
            font-weight: 800;
        }}
        .badge-myth {{
            display: inline-block;
            background: #FEF3C7;
            color: #92400E;
            border: 1.5px solid {INK};
            border-radius: 999px;
            padding: 0px 6px;
            font-size: 0.64rem;
            font-weight: 800;
        }}
        .badge-danger {{
            display: inline-block;
            background: {PEACH_POP};
            color: #991B1B;
            border: 1.5px solid {INK};
            border-radius: 999px;
            padding: 0px 6px;
            font-size: 0.64rem;
            font-weight: 800;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_cartoon_fig(fig: go.Figure, title: str = "", height: int = 210) -> go.Figure:
    """Apply clean comic styling tuned for non-scrollable single-page charts."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(family="Fredoka, Nunito, sans-serif", size=13.5, color=INK),
            x=0.02,
            xanchor="left",
            y=0.96,
        ),
        height=height,
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(248, 250, 252, 0.65)",
        font=dict(family="Nunito, sans-serif", size=11, color=INK),
        margin=dict(l=12, r=12, t=34, b=14),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor=INK,
            font=dict(family="Nunito, sans-serif", size=11.5, color=INK),
        ),
        transition=dict(duration=400, easing="cubic-in-out"),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=INK,
        linewidth=1.6,
        tickfont=dict(family="Nunito, sans-serif", size=10.5, color=INK),
    )
    fig.update_yaxes(
        gridcolor="#E2E8F0",
        gridwidth=1,
        linecolor=INK,
        linewidth=1.6,
        tickfont=dict(family="Nunito, sans-serif", size=10.5, color=INK),
    )
    return fig
