"""Centralized visual theme & CSS styling for Mentorise.ai (Restored Plus Jakarta Sans Typography System)."""

import streamlit as st


def apply_theme():
    """Inject global CSS rules restoring Plus Jakarta Sans typography and original scales."""

    st.markdown(
        """
        <style>
        /* =========================================================
           GOOGLE FONTS & CANVAS RESET
           ========================================================= */
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;1,400&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
            color: #F8FAFC !important;
            background-color: #050811 !important;
        }

        .stApp {
            background-color: #050811 !important;
        }

        /* Hide Streamlit default header bar & toolbar */
        header[data-testid="stHeader"] {
            background-color: transparent !important;
            z-index: 99;
        }
        
        div[data-testid="stToolbar"] {
            display: none !important;
        }

        /* Main container layout & spatial rhythm */
        .main .block-container {
            padding-top: 1.25rem !important;
            padding-bottom: 3.5rem !important;
            max-width: 1240px !important;
        }

        /* =========================================================
           EDITORIAL TYPOGRAPHY HIERARCHY
           ========================================================= */
        h1 {
            font-weight: 800 !important;
            letter-spacing: -0.03em !important;
            color: #F8FAFC !important;
            font-size: 3rem !important;
            line-height: 1.2 !important;
        }

        h2 {
            font-weight: 700 !important;
            letter-spacing: -0.02em !important;
            color: #F8FAFC !important;
            font-size: 1.4rem !important;
        }

        h3, h4 {
            font-weight: 600 !important;
            letter-spacing: -0.015em !important;
            color: #F8FAFC !important;
        }

        .stCaption, p, span {
            color: #94A3B8;
        }

        /* =========================================================
           BENTO CONTAINERS & ELEVATED SURFACES
           ========================================================= */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #0D1322 !important;
            border: 1px solid #1E293B !important;
            border-top: 1px solid rgba(255, 255, 255, 0.08) !important;
            border-radius: 14px !important;
            padding: 1.25rem !important;
            transition: transform 0.22s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.22s ease, box-shadow 0.22s ease !important;
            box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35) !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"]:hover {
            border-color: #334155 !important;
            box-shadow: 0 12px 35px rgba(0, 0, 0, 0.45) !important;
        }

        /* =========================================================
           BUTTONS & ACTIONS (High-Contrast & Restrained Sapphire Accent)
           ========================================================= */
        .stButton > button {
            border-radius: 8px !important;
            font-weight: 600 !important;
            font-size: 0.875rem !important;
            padding: 0.55rem 1.25rem !important;
            background-color: #162032 !important;
            color: #F8FAFC !important;
            border: 1px solid #2A384E !important;
            transition: all 0.18s cubic-bezier(0.16, 1, 0.3, 1) !important;
        }

        .stButton > button:hover {
            background-color: #202D44 !important;
            border-color: #3B82F6 !important;
            color: #FFFFFF !important;
            transform: translateY(-2px);
            box-shadow: 0 4px 14px rgba(59, 130, 246, 0.2) !important;
        }

        .stButton > button:active {
            transform: translateY(0);
        }

        /* Primary CTA buttons - Restrained Royal Cobalt Sapphire */
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
            color: #FFFFFF !important;
            border: 1px solid #3B82F6 !important;
            box-shadow: 0 4px 14px rgba(37, 99, 235, 0.3) !important;
        }

        .stButton > button[kind="primary"]:hover {
            background: linear-gradient(135deg, #1D4ED8 0%, #1E40AF 100%) !important;
            border-color: #60A5FA !important;
            box-shadow: 0 6px 20px rgba(37, 99, 235, 0.45) !important;
        }

        /* =========================================================
           PAGE LINKS (Navigation Header)
           ========================================================= */
        div[data-testid="stPageLink"] a {
            border-radius: 8px !important;
            font-weight: 500 !important;
            font-size: 0.875rem !important;
            color: #94A3B8 !important;
            padding: 0.45rem 0.85rem !important;
            background: transparent !important;
            text-decoration: none !important;
            transition: all 0.15s ease !important;
        }

        div[data-testid="stPageLink"] a:hover {
            color: #F8FAFC !important;
            background-color: #162032 !important;
        }

        div[data-testid="stPageLink"] a[aria-current="page"] {
            color: #60A5FA !important;
            background-color: rgba(37, 99, 235, 0.12) !important;
            font-weight: 600 !important;
            border: 1px solid rgba(59, 130, 246, 0.25) !important;
        }

        /* =========================================================
           INPUT FIELDS & FORM CONTROLS
           ========================================================= */
        div[data-baseweb="input"], div[data-baseweb="textarea"] {
            background-color: #080C11 !important;
            border: 1px solid #1E293B !important;
            border-radius: 8px !important;
            color: #F8FAFC !important;
        }

        div[data-baseweb="input"]:focus-within, div[data-baseweb="textarea"]:focus-within {
            border-color: #2563EB !important;
            box-shadow: 0 0 0 1px #2563EB !important;
        }

        input, textarea {
            color: #F8FAFC !important;
        }

        /* =========================================================
           METRICS CARDS
           ========================================================= */
        div[data-testid="stMetric"] {
            background-color: #080C11 !important;
            padding: 1.1rem 1.25rem !important;
            border-radius: 10px !important;
            border: 1px solid #1E293B !important;
            border-top: 1px solid rgba(255, 255, 255, 0.05) !important;
        }

        div[data-testid="stMetricLabel"] {
            color: #64748B !important;
            font-size: 0.72rem !important;
            font-weight: 700 !important;
            text-transform: uppercase !important;
            letter-spacing: 0.09em !important;
        }

        div[data-testid="stMetricValue"] {
            color: #F8FAFC !important;
            font-size: 1.8rem !important;
            font-weight: 800 !important;
            letter-spacing: -0.025em !important;
        }

        /* =========================================================
           TABS
           ========================================================= */
        button[data-baseweb="tab"] {
            font-weight: 500 !important;
            font-size: 0.9rem !important;
            color: #94A3B8 !important;
            padding: 0.6rem 1.2rem !important;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            color: #60A5FA !important;
            border-bottom-color: #2563EB !important;
            font-weight: 600 !important;
        }

        /* =========================================================
           CHAT BUBBLES
           ========================================================= */
        div[data-testid="stChatMessage"] {
            background-color: #0D1322 !important;
            border: 1px solid #1E293B !important;
            border-radius: 14px !important;
            padding: 1.1rem 1.3rem !important;
            margin-bottom: 0.85rem !important;
        }

        /* =========================================================
           DIVIDERS
           ========================================================= */
        hr {
            border-color: #1E293B !important;
            margin: 1.75rem 0 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
