"""Cartoonish Pop-Bank UI theme, CSS animations, and Plotly styling for HDFC Retention."""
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
    """Inject a playful, clean, animated neo-cartoon theme anchored in HDFC colors."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@500;600;700;800&display=swap');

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
        }}

        /* Keyframe Animations */
        @keyframes popIn {{
            0% {{ opacity: 0; transform: translateY(14px) scale(0.97); }}
            70% {{ opacity: 1; transform: translateY(-3px) scale(1.01); }}
            100% {{ opacity: 1; transform: translateY(0) scale(1); }}
        }}

        @keyframes floaty {{
            0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
            50% {{ transform: translateY(-5px) rotate(-1.5deg); }}
        }}

        @keyframes ringBell {{
            0%, 100% {{ transform: rotate(0deg); }}
            10% {{ transform: rotate(14deg); }}
            20% {{ transform: rotate(-12deg); }}
            30% {{ transform: rotate(10deg); }}
            40% {{ transform: rotate(-8deg); }}
            50% {{ transform: rotate(0deg); }}
        }}

        @keyframes pulseGlow {{
            0%, 100% {{ box-shadow: 0 0 0 0 rgba(237, 35, 42, 0.35); }}
            50% {{ box-shadow: 0 0 0 8px rgba(237, 35, 42, 0); }}
        }}

        @keyframes stripeSlide {{
            0% {{ background-position: 0 0; }}
            100% {{ background-position: 40px 0; }}
        }}

        /* Hero Banner */
        .hero-card {{
            background: linear-gradient(135deg, #FFFFFF 0%, #EFF6FF 65%, #FEF3C7 100%);
            border: 3px solid {INK};
            border-radius: 24px;
            box-shadow: 6px 6px 0px {INK};
            padding: 18px 24px;
            margin-bottom: 18px;
            animation: popIn 0.55s cubic-bezier(0.22, 1, 0.36, 1);
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 16px;
        }}
        .hero-logo-wrap {{
            display: flex;
            align-items: center;
            gap: 16px;
        }}
        .hero-logo-float {{
            animation: floaty 3.6s ease-in-out infinite;
            display: inline-block;
        }}
        .hero-pill-group {{
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            align-items: center;
        }}
        .comic-pill {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 7px 14px;
            border-radius: 999px;
            border: 2.5px solid {INK};
            box-shadow: 3px 3px 0px {INK};
            font-weight: 800;
            font-size: 0.84rem;
            background: #FFFFFF;
            color: {INK};
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        .comic-pill:hover {{
            transform: translate(-2px, -2px);
            box-shadow: 5px 5px 0px {INK};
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
        .bell-anim {{
            display: inline-block;
            animation: ringBell 2.4s ease-in-out infinite;
            transform-origin: top center;
        }}

        /* KPI Cards */
        .kpi-card {{
            background: #FFFFFF;
            border: 3px solid {INK};
            border-radius: 20px;
            box-shadow: 5px 5px 0px {INK};
            padding: 16px 18px;
            height: 100%;
            transition: transform 0.18s ease, box-shadow 0.18s ease;
            animation: popIn 0.5s ease backwards;
        }}
        .kpi-card:hover {{
            transform: translate(-3px, -3px);
            box-shadow: 8px 8px 0px {HDFC_NAVY};
        }}
        .kpi-card.red-tint {{ background: linear-gradient(180deg, #FFF5F5 0%, #FFFFFF 100%); }}
        .kpi-card.blue-tint {{ background: linear-gradient(180deg, #EFF6FF 0%, #FFFFFF 100%); }}
        .kpi-card.gold-tint {{ background: linear-gradient(180deg, #FFFBEB 0%, #FFFFFF 100%); }}
        .kpi-card.mint-tint {{ background: linear-gradient(180deg, #ECFDF5 0%, #FFFFFF 100%); }}
        .kpi-card.lav-tint {{ background: linear-gradient(180deg, #F5F3FF 0%, #FFFFFF 100%); }}

        .kpi-tag {{
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.6px;
            padding: 3px 10px;
            border-radius: 999px;
            border: 2px solid {INK};
            margin-bottom: 8px;
        }}
        .kpi-val {{
            font-family: 'Fredoka', sans-serif;
            font-size: 2.05rem;
            font-weight: 700;
            line-height: 1.1;
            color: {INK};
            margin: 2px 0 4px 0;
        }}
        .kpi-sub {{
            font-size: 0.85rem;
            font-weight: 700;
            color: #475569;
            line-height: 1.3;
        }}

        /* Candy progress meter inside cards */
        .meter-track {{
            width: 100%;
            height: 12px;
            background: #E2E8F0;
            border: 2px solid {INK};
            border-radius: 999px;
            overflow: hidden;
            margin-top: 10px;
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
            border: 3px solid {INK};
            border-radius: 20px;
            box-shadow: 5px 5px 0px {INK};
            padding: 16px 20px;
            margin: 10px 0 16px 0;
            animation: popIn 0.45s ease;
        }}
        .story-box.warn {{
            background: #FFF1F2;
            border-color: {INK};
        }}
        .story-box.safe {{
            background: #ECFDF5;
        }}
        .story-box.info {{
            background: #EFF6FF;
        }}
        .story-box.gold {{
            background: #FFFBEB;
        }}

        /* Styled Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 10px;
            background: transparent;
            padding: 4px 0 10px 0;
        }}
        .stTabs [data-baseweb="tab"] {{
            background: #FFFFFF;
            border: 2.5px solid {INK};
            border-radius: 16px;
            box-shadow: 3px 3px 0px {INK};
            padding: 10px 18px;
            font-family: 'Fredoka', sans-serif;
            font-size: 1rem;
            font-weight: 600;
            color: {INK};
            transition: transform 0.15s ease, box-shadow 0.15s ease, background 0.15s ease;
        }}
        .stTabs [data-baseweb="tab"]:hover {{
            transform: translate(-2px, -2px);
            box-shadow: 5px 5px 0px {INK};
            background: #FEF3C7;
        }}
        .stTabs [aria-selected="true"] {{
            background: {HDFC_NAVY} !important;
            color: #FFFFFF !important;
            box-shadow: 4px 4px 0px {HDFC_RED} !important;
        }}

        /* Buttons & Download buttons */
        .stButton > button, .stDownloadButton > button {{
            background: {SUNNY_GOLD};
            color: {INK};
            border: 2.5px solid {INK};
            border-radius: 14px;
            box-shadow: 3px 3px 0px {INK};
            font-family: 'Fredoka', sans-serif;
            font-weight: 600;
            transition: transform 0.12s ease, box-shadow 0.12s ease;
        }}
        .stButton > button:hover, .stDownloadButton > button:hover {{
            transform: translate(-2px, -2px);
            box-shadow: 5px 5px 0px {INK};
            background: #FFD166;
            color: {INK};
        }}
        .stButton > button:active, .stDownloadButton > button:active {{
            transform: translate(2px, 2px);
            box-shadow: 1px 1px 0px {INK};
        }}

        /* Chart containers */
        div[data-testid="stPlotlyChart"] {{
            background: #FFFFFF;
            border: 3px solid {INK};
            border-radius: 20px;
            box-shadow: 5px 5px 0px {INK};
            padding: 10px 12px 4px 12px;
            animation: popIn 0.55s ease;
        }}

        /* Dataframes */
        div[data-testid="stDataFrame"] {{
            border: 3px solid {INK};
            border-radius: 16px;
            box-shadow: 4px 4px 0px {INK};
            overflow: hidden;
        }}

        /* Badge helpers */
        .badge-valid {{
            display: inline-block;
            background: #D1FAE5;
            color: #065F46;
            border: 2px solid {INK};
            border-radius: 999px;
            padding: 2px 10px;
            font-size: 0.76rem;
            font-weight: 800;
        }}
        .badge-myth {{
            display: inline-block;
            background: #FEF3C7;
            color: #92400E;
            border: 2px solid {INK};
            border-radius: 999px;
            padding: 2px 10px;
            font-size: 0.76rem;
            font-weight: 800;
        }}
        .badge-danger {{
            display: inline-block;
            background: {PEACH_POP};
            color: #991B1B;
            border: 2px solid {INK};
            border-radius: 999px;
            padding: 2px 10px;
            font-size: 0.76rem;
            font-weight: 800;
            animation: pulseGlow 2.2s infinite;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_cartoon_fig(fig: go.Figure, title: str = "", height: int = 380) -> go.Figure:
    """Apply consistent comic-clean styling to Plotly charts."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(family="Fredoka, Nunito, sans-serif", size=18, color=INK),
            x=0.02,
            xanchor="left",
        ),
        height=height,
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(248, 250, 252, 0.7)",
        font=dict(family="Nunito, sans-serif", size=13, color=INK),
        margin=dict(l=18, r=18, t=54, b=24),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor=INK,
            font=dict(family="Nunito, sans-serif", size=13, color=INK),
        ),
        transition=dict(duration=450, easing="cubic-in-out"),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=INK,
        linewidth=2,
        tickfont=dict(family="Nunito, sans-serif", size=12, color=INK),
    )
    fig.update_yaxes(
        gridcolor="#E2E8F0",
        gridwidth=1,
        linecolor=INK,
        linewidth=2,
        tickfont=dict(family="Nunito, sans-serif", size=12, color=INK),
    )
    return fig
