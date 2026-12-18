"""Pop-Bank UI theme: simple soft background, compact cards, strict no-scroll viewport."""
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
INK = "#1E293B"
SOFT_BLUE = "#9CC3EC"


def svg_to_data_uri(svg_path: Path) -> str:
    data = svg_path.read_bytes()
    b64 = base64.b64encode(data).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def inject_cartoon_css() -> None:
    """Inject theme CSS. Page never scrolls; everything is sized to fit the viewport."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@500;600;700;800&display=swap');

        /* ---- No-scroll viewport ---- */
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
            padding: 6px 14px 0 14px !important;
            max-width: 100% !important;
        }}
        div[data-testid="stVerticalBlock"] {{ gap: 6px !important; }}
        div[data-testid="stHorizontalBlock"] {{ gap: 8px !important; }}

        /* ---- Simple soft background ---- */
        .stApp {{
            background: linear-gradient(160deg, #F5F9FF 0%, #E9F0FA 55%, #E2EBF7 100%);
            font-family: 'Nunito', sans-serif;
            color: {INK};
        }}
        h1, h2, h3, h4 {{ font-family: 'Fredoka', sans-serif !important; color: {INK}; margin: 0 !important; }}

        @keyframes popIn {{
            0% {{ opacity: 0; transform: translateY(6px); }}
            100% {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes pulseDot {{
            0%, 100% {{ transform: scale(1); box-shadow: 0 0 0 0 rgba(237, 35, 42, 0.55); }}
            50% {{ transform: scale(1.14); box-shadow: 0 0 0 5px rgba(237, 35, 42, 0); }}
        }}

        /* ---- Hero ---- */
        .hero-card {{
            background: #FFFFFF;
            border: 2px solid {INK};
            border-radius: 14px;
            box-shadow: 3px 3px 0px {INK};
            padding: 4px 14px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
            height: 48px;
            margin-bottom: 4px;
        }}
        .hero-logo-wrap {{ display: flex; align-items: center; gap: 10px; min-width: 0; }}
        .comic-pill {{
            display: inline-flex; align-items: center; gap: 5px;
            padding: 2px 10px; border-radius: 999px; border: 2px solid {INK};
            box-shadow: 2px 2px 0px {INK}; font-weight: 800; font-size: 0.7rem;
            background: #FFFFFF; color: {INK}; white-space: nowrap;
        }}
        .comic-pill.alert {{ background: {PEACH_POP}; color: #991B1B; }}
        .comic-pill.navy {{ background: {HDFC_NAVY}; color: #FFFFFF; }}
        .pulse-dot {{
            display: inline-block; width: 7px; height: 7px; border-radius: 50%;
            background: {HDFC_RED}; border: 1.5px solid {INK}; animation: pulseDot 2s ease-in-out infinite;
        }}

        /* ---- Compact dropdowns ---- */
        div[data-testid="stSelectbox"] {{ margin: 0 !important; }}
        div[data-testid="stSelectbox"] [data-baseweb="select"] > div {{
            min-height: 28px !important;
            height: 28px !important;
            border: 2px solid {INK} !important;
            border-radius: 9px !important;
            box-shadow: 2px 2px 0px {INK} !important;
            background: #FFFFFF !important;
            font-size: 0.72rem !important;
            font-weight: 700 !important;
            padding-top: 0 !important;
            padding-bottom: 0 !important;
        }}
        div[data-testid="stSelectbox"] [data-baseweb="select"] > div > div {{
            padding-top: 0 !important; padding-bottom: 0 !important;
            padding-left: 8px !important; line-height: 24px !important;
        }}
        div[data-testid="stSelectbox"] svg {{ width: 14px; height: 14px; }}

        /* ---- KPI cards (compact) ---- */
        .kpi-card {{
            background: #FFFFFF;
            border: 2px solid {INK};
            border-radius: 12px;
            box-shadow: 3px 3px 0px {INK};
            padding: 4px 10px 5px 10px;
            height: 62px;
            overflow: hidden;
            animation: popIn 0.4s ease backwards;
        }}
        .kpi-card.red-tint {{ background: linear-gradient(180deg, #FFF1F1 0%, #FFFFFF 100%); }}
        .kpi-card.blue-tint {{ background: linear-gradient(180deg, #EAF3FF 0%, #FFFFFF 100%); }}
        .kpi-card.gold-tint {{ background: linear-gradient(180deg, #FFF8E1 0%, #FFFFFF 100%); }}
        .kpi-card.mint-tint {{ background: linear-gradient(180deg, #E8FAF5 0%, #FFFFFF 100%); }}
        .kpi-card.lav-tint {{ background: linear-gradient(180deg, #F3EFFF 0%, #FFFFFF 100%); }}
        .kpi-tag {{
            display: inline-block; font-size: 0.58rem; font-weight: 800; text-transform: uppercase;
            letter-spacing: 0.4px; padding: 0 7px; border-radius: 999px; border: 1.5px solid {INK};
            white-space: nowrap; line-height: 1.35;
        }}
        .kpi-val {{
            font-family: 'Fredoka', sans-serif; font-size: clamp(0.95rem, 1.2vw, 1.2rem);
            font-weight: 700; line-height: 1.15; color: {INK}; white-space: nowrap; margin-top: 1px;
        }}
        .kpi-sub {{
            font-size: 0.66rem; font-weight: 700; color: #475569; line-height: 1.2;
            white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
        }}

        /* ---- Tabs ---- */
        .stTabs {{ margin-top: 0 !important; }}
        .stTabs [data-baseweb="tab-list"] {{ gap: 8px; background: transparent; padding: 0 0 4px 0; }}
        .stTabs [data-baseweb="tab"] {{
            background: #FFFFFF; border: 2px solid {INK}; border-radius: 10px;
            box-shadow: 2px 2px 0px {INK}; padding: 0 14px; height: 30px;
            font-family: 'Fredoka', sans-serif; font-size: 0.82rem; font-weight: 600; color: {INK};
        }}
        .stTabs [data-baseweb="tab"]:hover {{ background: #FEF3C7; }}
        .stTabs [aria-selected="true"] {{
            background: {HDFC_NAVY} !important; color: #FFFFFF !important;
            box-shadow: 2px 2px 0px {HDFC_RED} !important;
        }}
        .stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none !important; }}
        .stTabs [data-baseweb="tab-panel"] {{ padding-top: 4px !important; }}

        /* ---- Chart cards: chart + its own filter live in one keyed container ---- */
        [class*="st-key-card_"] {{
            background: #FFFFFF;
            border: 2px solid {INK} !important;
            border-radius: 12px !important;
            box-shadow: 3px 3px 0px {INK};
            padding: 6px 10px 2px 10px !important;
            overflow: hidden;
            animation: popIn 0.4s ease;
            gap: 2px !important;
        }}
        .st-key-card_pick {{ height: 62px; padding-top: 4px !important; background: linear-gradient(180deg, #EAF3FF 0%, #FFFFFF 100%); }}
        .card-title {{
            font-family: 'Fredoka', sans-serif; font-size: 0.9rem; font-weight: 700; line-height: 1.15;
            color: {INK}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
        }}
        .card-sub {{
            font-size: 0.66rem; font-weight: 700; color: #475569; line-height: 1.2;
            white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
        }}
        .obj-tag {{
            display: inline-block; font-family: 'Nunito', sans-serif; font-size: 0.58rem; font-weight: 800;
            letter-spacing: 0.4px; background: #FEF3C7; border: 1.5px solid {INK};
            border-radius: 999px; padding: 0 6px; margin-right: 6px; vertical-align: middle;
        }}

        /* ---- Download button ---- */
        .stDownloadButton > button {{
            background: {SUNNY_GOLD}; color: {INK}; border: 2px solid {INK}; border-radius: 9px;
            box-shadow: 2px 2px 0px {INK}; font-family: 'Fredoka', sans-serif; font-weight: 600;
            font-size: 0.72rem; padding: 0 0.4rem; min-height: 28px; height: 28px;
        }}
        .stDownloadButton > button:hover {{ background: #FFD166; color: {INK}; }}

        /* ---- Badges ---- */
        .badge-valid, .badge-myth, .badge-danger {{
            display: inline-block; border: 1.5px solid {INK}; border-radius: 999px;
            padding: 0 6px; font-size: 0.6rem; font-weight: 800;
        }}
        .badge-valid {{ background: #D1FAE5; color: #065F46; }}
        .badge-myth {{ background: #FEF3C7; color: #92400E; }}
        .badge-danger {{ background: {PEACH_POP}; color: #991B1B; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_cartoon_fig(fig: go.Figure, height: int = 200) -> go.Figure:
    """Clean chart styling. Titles live in the card header, so the plot gets the full height."""
    fig.update_layout(
        title=dict(text=""),
        height=height,
        autosize=True,
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Nunito, sans-serif", size=11, color=INK),
        margin=dict(l=6, r=10, t=14, b=6),
        showlegend=False,
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=INK,
                        font=dict(family="Nunito, sans-serif", size=11.5, color=INK)),
    )
    fig.update_xaxes(showgrid=False, linecolor=INK, linewidth=1.4, automargin=True,
                     tickfont=dict(size=10.5, color=INK))
    fig.update_yaxes(gridcolor="#E5EAF2", gridwidth=1, linecolor=INK, linewidth=1.4, automargin=True,
                     tickfont=dict(size=10.5, color=INK), zeroline=False)
    return fig
