"""Shared visual language for every Streamlit page."""
import streamlit as st


def apply_theme():
    """Apply a consistent, accessible visual treatment to the application."""
    st.markdown("""<style>
    .stApp { background: #f6f8f7; }
    [data-testid="stHeader"] { background: rgba(246,248,247,.92); }
    .block-container { max-width: 1400px; padding-top: 2rem; padding-bottom: 3rem; }
    h1, h2, h3 { color: #103c38; letter-spacing: -0.025em; } h1 { font-weight: 750; }
    [data-testid="stSidebar"] { background: #103c38; }
    [data-testid="stSidebar"] * { color: #f4fbf9; }
    [data-testid="stSidebar"] .stMultiSelect span, [data-testid="stSidebar"] [data-baseweb="select"] * { color: #173d39; }
    .hero { background: linear-gradient(120deg, #103c38, #0b655b); color: white; padding: 2.4rem 2.6rem; border-radius: 20px; margin: 0 0 1.5rem; }
    .hero h1 { color: white; margin: 0; font-size: 2.45rem; } .hero p { color: #d9f0e9; margin: .45rem 0 0; font-size: 1.05rem; }
    .eyebrow { color: #71d4bd; font-size: .78rem; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; }
    .metric-card { background: white; border: 1px solid #e3ebe8; border-radius: 16px; padding: 1.05rem 1.15rem; min-height: 110px; box-shadow: 0 5px 16px rgba(16,60,56,.05); }
    .metric-label { color: #59706b; font-size: .84rem; font-weight: 650; } .metric-value { color: #103c38; font-size: 1.8rem; font-weight: 800; margin-top: .35rem; }
    .stButton > button, .stDownloadButton > button { border-radius: 9px; font-weight: 650; }
    .stButton > button[kind="primary"], .stFormSubmitButton > button { background: #0b655b; border-color: #0b655b; color: white; }
    </style>""", unsafe_allow_html=True)


def hero(title: str, subtitle: str, eyebrow: str = "UK Road Safety Intelligence Hub"):
    st.markdown(f'<div class="hero"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def metric_card(column, label: str, value):
    column.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>', unsafe_allow_html=True)


def sidebar_identity():
    st.sidebar.markdown("### 🛣️ Road Safety Hub")
    st.sidebar.caption(f"Signed in as {st.session_state.user['username']}")
    st.sidebar.divider()
