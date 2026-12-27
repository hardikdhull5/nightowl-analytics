from pathlib import Path
import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

PAPER = "#F3EFE5"
CARD = "#FAF8F2"
SIDEBAR = "#EAE4D8"
INK = "#20231F"
RED = "#D65A38"
SAGE = "#849078"
BRASS = "#B99A58"
MUTED = "#69685F"
LINE = "#D9D3C7"
WHITE = "#FFFEFA"

pio.templates.default = "plotly_white"


def setup(title):
    """Apply the shared NIGHTOWL visual system to a navigated page."""
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

    :root {{
        --paper: {PAPER};
        --card: {CARD};
        --ink: {INK};
        --red: {RED};
        --sage: {SAGE};
        --muted: {MUTED};
        --line: {LINE};
    }}

    html, body, [class*="css"] {{
        font-family: 'DM Sans', sans-serif;
        color: var(--ink);
    }}

    .stApp {{
        background: var(--paper);
    }}

    [data-testid="stHeader"] {{
        background: transparent;
    }}

    [data-testid="stSidebar"] {{
        background: {SIDEBAR};
        border-right: 1px solid var(--line);
    }}

    [data-testid="stSidebar"] * {{
        color: var(--ink) !important;
    }}

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
        color: var(--ink) !important;
    }}

    .block-container {{
        max-width: 1450px;
        padding-top: 2.2rem;
        padding-bottom: 4rem;
    }}

    h1, h2, h3, h4 {{
        color: var(--ink) !important;
    }}

    h1, h2 {{
        font-family: 'Playfair Display', serif !important;
    }}

    h1 {{
        font-size: clamp(2.3rem, 4vw, 3.15rem) !important;
        letter-spacing: -1.3px;
        line-height: 1.12 !important;
    }}

    h2 {{
        font-size: 1.85rem !important;
        letter-spacing: -.5px;
    }}

    h3 {{
        font-size: 1.25rem !important;
    }}

    p, li, label {{
        color: var(--ink);
        line-height: 1.65;
    }}

    .eyebrow {{
        color: var(--red);
        font-size: .70rem;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }}

    .sub {{
        color: var(--muted) !important;
        font-size: .96rem;
        margin-top: -9px;
        margin-bottom: 22px;
    }}

    .kpi {{
        background: var(--card);
        border: 1px solid var(--line);
        border-radius: 10px;
        padding: 20px 21px;
        min-height: 132px;
        height: 100%;
    }}

    .kpi-label {{
        color: var(--muted);
        font-size: .69rem;
        font-weight: 700;
        letter-spacing: 1.15px;
        text-transform: uppercase;
    }}

    .kpi-value {{
        font-family: 'Playfair Display', serif;
        font-size: clamp(1.55rem, 2.2vw, 2.1rem);
        font-weight: 600;
        line-height: 1.2;
        margin-top: 11px;
        color: var(--ink);
        overflow-wrap: anywhere;
    }}

    .kpi-note {{
        color: var(--muted);
        font-size: .77rem;
        margin-top: 8px;
        line-height: 1.4;
    }}

    .insight {{
        background: var(--ink);
        color: var(--paper);
        padding: 25px 28px;
        border-radius: 10px;
        margin: 20px 0 26px;
    }}

    .insight h3 {{
        color: var(--paper) !important;
        font-family: 'Playfair Display', serif;
        font-size: 1.55rem;
        margin: 9px 0 12px;
        line-height: 1.3;
    }}

    .insight p, .insight li {{
        color: #E5E0D6 !important;
        line-height: 1.7;
    }}

    .insight .eyebrow {{
        color: #E0BD78 !important;
    }}

    .section-note {{
        color: var(--muted);
        font-size: .84rem;
        margin-top: -9px;
    }}

    hr {{
        border-color: var(--line);
        margin: 1.6rem 0;
    }}

    div[data-testid="stMetric"] {{
        background: var(--card);
        border: 1px solid var(--line);
        border-radius: 10px;
        padding: 16px;
    }}

    [data-testid="stMetricLabel"] {{
        color: var(--muted) !important;
    }}

    [data-testid="stMetricValue"] {{
        color: var(--ink) !important;
    }}

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {{
        background: var(--card);
        border: 1px solid var(--line);
        border-radius: 9px;
        overflow: hidden;
    }}

    [data-testid="stDataFrame"] *,
    [data-testid="stTable"] * {{
        color: var(--ink);
    }}

    /* Consistent, readable alert styling across every dashboard page */

    /* Force readable contrast on every Streamlit alert type */
    [data-testid="stAlert"] {{
        background: #FAF8F2 !important;
        color: #20231F !important;
        border: 1px solid #D9D3C7 !important;
        border-left: 4px solid #849078 !important;
        border-radius: 9px !important;
    }}

    [data-testid="stAlert"] > div,
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"] > div {{
        background: transparent !important;
        color: #20231F !important;
    }}

    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] li,
    [data-testid="stAlert"] strong,
    [data-testid="stAlert"] label {{
        color: #20231F !important;
    }}

    [data-testid="stAlert"] svg {{
        fill: #53634B !important;
        color: #53634B !important;
    }}

    [data-testid="stPlotlyChart"] {{
        background: transparent;
    }}

    button[kind="secondary"] {{
        border-color: var(--line);
    }}

    @media (max-width: 768px) {{
        .block-container {{
            padding: 1.2rem 1rem 3rem;
        }}
        h1 {{
            font-size: 2.25rem !important;
        }}
        .kpi {{
            min-height: 112px;
            padding: 15px;
        }}
    }}
    </style>
    """, unsafe_allow_html=True)

    with st.sidebar:
        st.markdown(
            "<div style='font-family:Playfair Display,serif;"
            "font-size:2.15rem;font-weight:700;letter-spacing:-1.2px;'>"
            "NIGHTOWL<span style='color:#D65A38'>.</span></div>",
            unsafe_allow_html=True,
        )
        st.caption("ZIPTTO / BUSINESS INTELLIGENCE")
        st.divider()
        st.markdown("**ANALYSIS WINDOW**")
        st.write("28 Sep – 22 Nov 2026")
        st.markdown("**SCOPE**")
        st.write("4 cities · 16 weeks of source data")
        st.markdown("**CURRENCY**")
        st.write("Indian Rupee (₹)")
        st.divider()
        st.caption("INDIA AI OPEN / NIGHT OWL")


@st.cache_data
def data():
    orders = pd.read_csv(DATA / "delivered_orders.csv")
    orders["created_at"] = pd.to_datetime(
        orders["created_at"], errors="coerce"
    )
    orders["order_date"] = pd.to_datetime(
        orders["order_date"], errors="coerce"
    )

    for col in ["is_night", "is_launch_period"]:
        orders[col] = (
            orders[col].astype(str).str.lower().isin(["true", "1", "yes"])
        )

    orders["city"] = orders["city"].astype(str)
    orders["gmv"] = pd.to_numeric(orders["gmv"], errors="coerce")
    orders["delivered_minutes"] = pd.to_numeric(
        orders["delivered_minutes"], errors="coerce"
    )
    orders["promised_minutes"] = pd.to_numeric(
        orders["promised_minutes"], errors="coerce"
    )

    answers = json.loads((REPORTS / "answers.json").read_text())

    city_path = REPORTS / "city_night_contribution.csv"
    city = (
        pd.read_csv(city_path)
        if city_path.exists()
        else pd.DataFrame()
    )

    return orders, answers, city


def q(number):
    return data()[1][str(number)]["answer"]


def money(value, decimals=2):
    return f"₹{value:,.{decimals}f}"


def kpi(label, value, note="", accent=INK):
    st.markdown(f"""
    <div class="kpi">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value" style="color:{accent}">{value}</div>
        <div class="kpi-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


def heading(number, label, title, subtitle=None):
    st.markdown(
        f'<div class="eyebrow">{number} / {label}</div>',
        unsafe_allow_html=True,
    )
    st.title(title)
    if subtitle:
        st.markdown(
            f'<p class="sub">{subtitle}</p>',
            unsafe_allow_html=True,
        )


def chart_theme(fig, height=370):
    fig.update_layout(
        template="plotly_white",
        height=height,
        autosize=True,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="DM Sans, sans-serif",
            size=12,
            color=INK,
        ),
        margin=dict(l=42, r=88, t=52, b=42),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(color=INK, size=12),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor=WHITE,
            bordercolor=LINE,
            font=dict(
                family="DM Sans, sans-serif",
                color=INK,
                size=12,
            ),
        ),
    )

    fig.update_xaxes(
        showgrid=False,
        zerolinecolor=LINE,
        linecolor=LINE,
        tickfont=dict(color=INK, size=11),
        title_font=dict(color=INK, size=12),
        automargin=True,
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor=LINE,
        zerolinecolor=LINE,
        linecolor=LINE,
        tickfont=dict(color=INK, size=11),
        title_font=dict(color=INK, size=12),
        automargin=True,
    )
    fig.update_layout(uniformtext_minsize=10, uniformtext_mode="hide")
    return fig


def plot(fig, height=370):
    """Render Plotly charts with one consistent, uncluttered toolbar config."""
    fig = chart_theme(fig, height)
    st.plotly_chart(
        fig, width="stretch",
        config={"displayModeBar": False, "displaylogo": False, "responsive": True},
    )


def launch_orders():
    orders = data()[0]
    return orders[orders["is_launch_period"]].copy()
