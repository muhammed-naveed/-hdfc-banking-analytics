"""Cartoonish Pop-Bank UI theme, compact single-screen CSS, animations, and Plotly styling."""
from __future__ import annotations

import base64
from pathlib import Path
import plotly.graph_objects as go
import streamlit as st

HDFC_NAVY = "#004C8F"
HDFC_RED = "#ED232A"
SUNNY_GOLD = "#FFB703"
MINT_TEAL = "#2EC4B6"
SKY_SOFT = "#E0F2FE"
PEACH_POP = "#FFE8E6"
CREAM_BG = "#FFFDF7"
INK = "#1E293B"


def svg_to_data_uri(svg_path: Path) -> str:
    data = svg_path.read_bytes()
    b64 = base64.b64encode(data).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def inject_cartoon_css() -> None:
    """Inject compact, animated neo-cartoon theme tuned for a single-page viewport."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@500;600;700;800&display=swap');

        /* Compact single-page viewport tuning */
        header[data-testid="stHeader"] {{
            background: transparent;
            height: 2rem;
        }}
        footer {{
            display: none !important;
        }}
        .block-container {{
            padding-top: 0.65rem !important;
            padding-bottom: 0.35rem !important;
            padding-left: 1.4rem !important;
            padding-right: 1.4rem !important;
            max-width: 100% !important;
        }}
        div[data-testid="stVerticalBlock"] {{
            gap: 0.45rem !important;
        }}

        /* App Canvas with subtle comic dot grid */
        .stApp {{
            background-color: {CREAM_BG};
            background-image: radial-gradient(#CBD5E1 1.1px, transparent 1.1px);
            background-size: 22px 22px;
            font-family: 'Nunito', sans-serif;
            color: {INK};
        }}

        /* Sidebar cartoon styling */
        section[data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #EFF6FF 0%, #FFFDF7 100%);
            border-right: 3px solid {INK};
        }}
        section[data-testid="stSidebar"] .block-container {{
            padding-top: 0.8rem !important;
        }}
        section[data-testid="stSidebar"] .stMarkdown h1,
        section[data-testid="stSidebar"] .stMarkdown h2,
        section[data-testid="stSidebar"] .stMarkdown h3 {{
            font-family: 'Fredoka', sans-serif !important;
            color: {HDFC_NAVY};
        }}

        h1, h2, h3, h4, .cartoon-title {{
            font-family: 'Fredoka', sans-serif !important;
            color: {INK};
            letter-spacing: 0.2px;
            margin: 0 !important;
        }}

        /* Keyframe Animations */
        @keyframes popIn {{
            0% {{ opacity: 0; transform: translateY(10px) scale(0.98); }}
            70% {{ opacity: 1; transform: translateY(-2px) scale(1.005); }}
            100% {{ opacity: 1; transform: translateY(0) scale(1); }}
        }}

        @keyframes floaty {{
            0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
            50% {{ transform: translateY(-4px) rotate(-1.2deg); }}
        }}

        @keyframes pulseDot {{
            0%, 100% {{ transform: scale(1); box-shadow: 0 0 0 0 rgba(237, 35, 42, 0.55); }}
            50% {{ transform: scale(1.15); box-shadow: 0 0 0 6px rgba(237, 35, 42, 0); }}
        }}

        @keyframes stripeSlide {{
            0% {{ background-position: 0 0; }}
            100% {{ background-position: 40px 0; }}
        }}

        /* Compact Hero Banner */
        .hero-card {{
            background: linear-gradient(135deg, #FFFFFF 0%, #EFF6FF 65%, #FEF3C7 100%);
            border: 3px solid {INK};
            border-radius: 18px;
            box-shadow: 5px 5px 0px {INK};
            padding: 8px 16px;
            margin-bottom: 2px;
            animation: popIn 0.45s cubic-bezier(0.22, 1, 0.36, 1);
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
        }}
        .hero-logo-wrap {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        .hero-logo-float {{
            animation: floaty 3.6s ease-in-out infinite;
            display: inline-block;
        }}
        .hero-pill-group {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            align-items: center;
        }}
        .comic-pill {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 5px 12px;
            border-radius: 999px;
            border: 2px solid {INK};
            box-shadow: 2.5px 2.5px 0px {INK};
            font-weight: 800;
            font-size: 0.78rem;
            background: #FFFFFF;
            color: {INK};
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        .comic-pill:hover {{
            transform: translate(-1px, -1px);
            box-shadow: 4px 4px 0px {INK};
        }}
        .comic-pill.alert {{
            background: {PEACH_POP};
            color: #991B1B;
        }}
        .comic-pill.navy {{
            background: {HDFC_NAVY};
            color: #FFFFFF;
        }}
        .comic-pill.gold {{
            background: {SUNNY_GOLD};
            color: {INK};
        }}
        .pulse-dot {{
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: {HDFC_RED};
            border: 1.5px solid {INK};
            animation: pulseDot 2s ease-in-out infinite;
        }}

        /* Compact KPI Cards */
        .kpi-card {{
            background: #FFFFFF;
            border: 2.5px solid {INK};
            border-radius: 16px;
            box-shadow: 4px 4px 0px {INK};
            padding: 8px 12px;
            height: 100%;
            transition: transform 0.16s ease, box-shadow 0.16s ease;
            animation: popIn 0.45s ease backwards;
        }}
        .kpi-card:hover {{
            transform: translate(-2px, -2px);
            box-shadow: 6px 6px 0px {HDFC_NAVY};
        }}
        .kpi-card.red-tint {{ background: linear-gradient(180deg, #FFF5F5 0%, #FFFFFF 100%); }}
        .kpi-card.blue-tint {{ background: linear-gradient(180deg, #EFF6FF 0%, #FFFFFF 100%); }}
        .kpi-card.gold-tint {{ background: linear-gradient(180deg, #FFFBEB 0%, #FFFFFF 100%); }}
        .kpi-card.mint-tint {{ background: linear-gradient(180deg, #ECFDF5 0%, #FFFFFF 100%); }}
        .kpi-card.lav-tint {{ background: linear-gradient(180deg, #F5F3FF 0%, #FFFFFF 100%); }}

        .kpi-tag {{
            display: inline-block;
            font-size: 0.67rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            padding: 1px 8px;
            border-radius: 999px;
            border: 1.8px solid {INK};
            margin-bottom: 3px;
        }}
        .kpi-val {{
            font-family: 'Fredoka', sans-serif;
            font-size: 1.48rem;
            font-weight: 700;
            line-height: 1.08;
            color: {INK};
            margin: 1px 0 2px 0;
        }}
        .kpi-sub {{
            font-size: 0.76rem;
            font-weight: 700;
            color: #475569;
            line-height: 1.2;
        }}

        /* Candy progress meter inside cards */
        .meter-track {{
            width: 100%;
            height: 8px;
            background: #E2E8F0;
            border: 1.8px solid {INK};
            border-radius: 999px;
            overflow: hidden;
            margin-top: 6px;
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

        /* Cartoon Story Callout Boxes */
        .story-box {{
            background: #FFFFFF;
            border: 2.5px solid {INK};
            border-radius: 14px;
            box-shadow: 4px 4px 0px {INK};
            padding: 10px 14px;
            margin: 4px 0;
            animation: popIn 0.4s ease;
        }}
        .story-box.warn {{ background: #FFF1F2; }}
        .story-box.safe {{ background: #ECFDF5; }}
        .story-box.info {{ background: #EFF6FF; }}
        .story-box.gold {{ background: #FFFBEB; }}

        /* Styled Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 10px;
            background: transparent;
            padding: 2px 0 4px 0;
        }}
        .stTabs [data-baseweb="tab"] {{
            background: #FFFFFF;
            border: 2.5px solid {INK};
            border-radius: 14px;
            box-shadow: 3px 3px 0px {INK};
            padding: 6px 16px;
            font-family: 'Fredoka', sans-serif;
            font-size: 0.94rem;
            font-weight: 600;
            color: {INK};
            transition: transform 0.15s ease, box-shadow 0.15s ease, background 0.15s ease;
        }}
        .stTabs [data-baseweb="tab"]:hover {{
            transform: translate(-2px, -2px);
            box-shadow: 4px 4px 0px {INK};
            background: #FEF3C7;
        }}
        .stTabs [aria-selected="true"] {{
            background: {HDFC_NAVY} !important;
            color: #FFFFFF !important;
            box-shadow: 3px 3px 0px {HDFC_RED} !important;
        }}

        /* Buttons & Download buttons */
        .stButton > button, .stDownloadButton > button {{
            background: {SUNNY_GOLD};
            color: {INK};
            border: 2.5px solid {INK};
            border-radius: 12px;
            box-shadow: 3px 3px 0px {INK};
            font-family: 'Fredoka', sans-serif;
            font-weight: 600;
            padding: 0.35rem 0.75rem;
            transition: transform 0.12s ease, box-shadow 0.12s ease;
        }}
        .stButton > button:hover, .stDownloadButton > button:hover {{
            transform: translate(-2px, -2px);
            box-shadow: 5px 5px 0px {INK};
            background: #FFD166;
            color: {INK};
        }}

        /* Chart containers */
        div[data-testid="stPlotlyChart"] {{
            background: #FFFFFF;
            border: 2.5px solid {INK};
            border-radius: 16px;
            box-shadow: 4px 4px 0px {INK};
            padding: 6px 8px 2px 8px;
            animation: popIn 0.5s ease;
        }}

        /* Dataframes */
        div[data-testid="stDataFrame"] {{
            border: 2.5px solid {INK};
            border-radius: 14px;
            box-shadow: 4px 4px 0px {INK};
            overflow: hidden;
        }}

        /* Badge helpers */
        .badge-valid {{
            display: inline-block;
            background: #D1FAE5;
            color: #065F46;
            border: 1.5px solid {INK};
            border-radius: 999px;
            padding: 0px 7px;
            font-size: 0.68rem;
            font-weight: 800;
        }}
        .badge-myth {{
            display: inline-block;
            background: #FEF3C7;
            color: #92400E;
            border: 1.5px solid {INK};
            border-radius: 999px;
            padding: 0px 7px;
            font-size: 0.68rem;
            font-weight: 800;
        }}
        .badge-danger {{
            display: inline-block;
            background: {PEACH_POP};
            color: #991B1B;
            border: 1.5px solid {INK};
            border-radius: 999px;
            padding: 0px 7px;
            font-size: 0.68rem;
            font-weight: 800;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_cartoon_fig(fig: go.Figure, title: str = "", height: int = 235) -> go.Figure:
    """Apply consistent comic-clean styling tuned for single-page charts."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(family="Fredoka, Nunito, sans-serif", size=14.5, color=INK),
            x=0.02,
            xanchor="left",
            y=0.96,
        ),
        height=height,
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(248, 250, 252, 0.7)",
        font=dict(family="Nunito, sans-serif", size=11.5, color=INK),
        margin=dict(l=14, r=14, t=38, b=18),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor=INK,
            font=dict(family="Nunito, sans-serif", size=12, color=INK),
        ),
        transition=dict(duration=450, easing="cubic-in-out"),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=INK,
        linewidth=1.8,
        tickfont=dict(family="Nunito, sans-serif", size=11, color=INK),
    )
    fig.update_yaxes(
        gridcolor="#E2E8F0",
        gridwidth=1,
        linecolor=INK,
        linewidth=1.8,
        tickfont=dict(family="Nunito, sans-serif", size=11, color=INK),
    )
    return fig
