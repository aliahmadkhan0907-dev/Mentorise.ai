"""Centralized visual theme & CSS styling for Mentorise.ai — Graphite × Acid Lime design system."""

import streamlit as st


def apply_theme():
    """Inject global CSS: Manrope typography, graphite surfaces, acid-lime accent."""

    st.markdown(
        """
        <style>
        /* =========================================================
           GOOGLE FONTS — MANROPE
           ========================================================= */
        @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@300;400;500;600;700;800&display=swap');


        /* =========================================================
           CANVAS RESET & GLOBAL TOKENS
           ========================================================= */
        html, body, [class*="css"] {
            font-family: 'Manrope', -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
            color: #F5F5F0 !important;
            background-color: #0F1010 !important;
        }

        .stApp {
            background-color: #0F1010 !important;
        }

        /* Hide Streamlit chrome */
        header[data-testid="stHeader"] {
            background-color: transparent !important;
            z-index: 99;
        }

        div[data-testid="stToolbar"] {
            display: none !important;
        }

        /* Main container */
        .main .block-container {
            padding-top: 1.25rem !important;
            padding-bottom: 3.5rem !important;
            max-width: 1240px !important;
        }


        /* =========================================================
           TYPOGRAPHY HIERARCHY — MANROPE
           ========================================================= */
        h1 {
            font-family: 'Manrope', sans-serif !important;
            font-weight: 800 !important;
            letter-spacing: -0.03em !important;
            color: #F5F5F0 !important;
            font-size: 2.75rem !important;
            line-height: 1.15 !important;
        }

        h2 {
            font-family: 'Manrope', sans-serif !important;
            font-weight: 700 !important;
            letter-spacing: -0.025em !important;
            color: #F5F5F0 !important;
            font-size: 1.65rem !important;
            line-height: 1.2 !important;
        }

        h3 {
            font-family: 'Manrope', sans-serif !important;
            font-weight: 700 !important;
            letter-spacing: -0.02em !important;
            color: #F5F5F0 !important;
            font-size: 1.2rem !important;
        }

        h4 {
            font-family: 'Manrope', sans-serif !important;
            font-weight: 600 !important;
            letter-spacing: -0.015em !important;
            color: #F5F5F0 !important;
        }

        p {
            font-family: 'Manrope', sans-serif !important;
            color: #F5F5F0 !important;
            line-height: 1.6 !important;
        }

        /* Captions — readable, not tiny */
        [data-testid="stCaptionContainer"] p,
        .stCaption p {
            font-family: 'Manrope', sans-serif !important;
            color: #92968F !important;
            font-size: 0.92rem !important;
            line-height: 1.55 !important;
        }


        /* =========================================================
           CARDS & ELEVATED SURFACES
           ========================================================= */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #181A19 !important;
            border: 1px solid rgba(200, 243, 29, 0.45) !important;
            border-radius: 12px !important;
            padding: 1.25rem !important;
            transition: all 0.2s ease !important;
            box-shadow: 0 2px 20px rgba(0, 0, 0, 0.45) !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"]:hover {
            border-color: rgba(200, 243, 29, 0.7) !important;
            box-shadow: 0 4px 28px rgba(0, 0, 0, 0.55) !important;
            transform: translateY(-1px) !important;
        }


        /* =========================================================
           STRUCTURAL LIME ACCENTS
           Streamlit container keys are exposed as .st-key-<key>
           ========================================================= */

        /* Learning Tools */
        div[data-testid="stVerticalBlockBorderWrapper"].st-key-learning_tools_card {
            border-color: rgba(200, 243, 29, 0.45) !important;
            border-top: 2px solid #C8F31D !important;
            box-shadow:
                0 2px 20px rgba(200, 243, 29, 0.08),
                0 0 0 1px rgba(200, 243, 29, 0.04) !important;
            position: relative !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"].st-key-learning_tools_card:hover {
            border-color: rgba(200, 243, 29, 0.7) !important;
            border-top-color: #D4FF30 !important;
            box-shadow:
                0 4px 28px rgba(200, 243, 29, 0.12),
                0 0 0 1px rgba(200, 243, 29, 0.06) !important;
        }


        /* Progress Card */
        div[data-testid="stVerticalBlockBorderWrapper"].st-key-progress_card {
            border-color: rgba(200, 243, 29, 0.45) !important;
            border-top: 2px solid #C8F31D !important;
            box-shadow:
                0 2px 20px rgba(200, 243, 29, 0.08),
                0 0 0 1px rgba(200, 243, 29, 0.04) !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"].st-key-progress_card:hover {
            border-color: rgba(200, 243, 29, 0.7) !important;
            border-top-color: #D4FF30 !important;
            box-shadow:
                0 4px 28px rgba(200, 243, 29, 0.12),
                0 0 0 1px rgba(200, 243, 29, 0.06) !important;
        }


        /* =========================================================
           MAIN AUTHENTICATION CARD
           ========================================================= */
        div[data-testid="stVerticalBlockBorderWrapper"].st-key-auth_card {
            border: 2px solid #C8F31D !important;
            border-radius: 12px !important;
            box-shadow:
                0 0 0 1px rgba(200, 243, 29, 0.35),
                0 4px 28px rgba(200, 243, 29, 0.18) !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"].st-key-auth_card:hover {
            border-color: #D4FF30 !important;
            box-shadow:
                0 0 0 1px rgba(200, 243, 29, 0.45),
                0 6px 32px rgba(200, 243, 29, 0.22) !important;
        }


        /* Require Authentication Card */
        div[data-testid="stVerticalBlockBorderWrapper"].st-key-require_auth {
            border-color: rgba(200, 243, 29, 0.45) !important;
            box-shadow:
                0 2px 20px rgba(200, 243, 29, 0.06),
                0 0 0 1px rgba(200, 243, 29, 0.03) !important;
        }


        /* =========================================================
           BUTTONS — GRAPHITE DEFAULT + LIME PRIMARY
           ========================================================= */

        /* Default / secondary buttons */
        .stButton > button {
            font-family: 'Manrope', sans-serif !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            font-size: 0.875rem !important;
            letter-spacing: 0.01em !important;
            padding: 0.55rem 1.25rem !important;
            background-color: #202220 !important;
            color: #F5F5F0 !important;
            border: 1px solid #C8F31D !important;
            transition: all 0.18s ease !important;
        }

        .stButton > button:hover {
            background-color: #252825 !important;
            border-color: #C8F31D !important;
            color: #F5F5F0 !important;
        }

        .stButton > button:active {
            transform: translateY(0) !important;
        }


        /* =========================================================
           PRIMARY BUTTONS — ACID LIME + GRAPHITE TEXT
           ========================================================= */
        .stButton > button[kind="primary"] {
            background-color: #C8F31D !important;
            color: #0F1010 !important;
            border: 1px solid #C8F31D !important;
            font-weight: 700 !important;
            box-shadow: 0 2px 12px rgba(200, 243, 29, 0.18) !important;
        }

        .stButton > button[kind="primary"] *,
        .stButton > button[kind="primary"] p,
        .stButton > button[kind="primary"] span {
            color: #0F1010 !important;
        }

        .stButton > button[kind="primary"]:hover {
            background-color: #B8E010 !important;
            border-color: #B8E010 !important;
            color: #0F1010 !important;
            box-shadow: 0 4px 18px rgba(200, 243, 29, 0.28) !important;
        }

        .stButton > button[kind="primary"]:hover *,
        .stButton > button[kind="primary"]:hover p,
        .stButton > button[kind="primary"]:hover span {
            color: #0F1010 !important;
        }


        /* =========================================================
           FORM SUBMIT BUTTONS — LIME + GRAPHITE TEXT
           ========================================================= */
        .stFormSubmitButton > button {
            font-family: 'Manrope', sans-serif !important;
            border-radius: 8px !important;
            font-weight: 700 !important;
            font-size: 0.875rem !important;
            letter-spacing: 0.01em !important;
            background-color: #C8F31D !important;
            color: #0F1010 !important;
            border: 1px solid #C8F31D !important;
            transition: all 0.18s ease !important;
            box-shadow: 0 2px 12px rgba(200, 243, 29, 0.18) !important;
        }

        .stFormSubmitButton > button *,
        .stFormSubmitButton > button p,
        .stFormSubmitButton > button span {
            color: #0F1010 !important;
        }

        .stFormSubmitButton > button:hover {
            background-color: #B8E010 !important;
            border-color: #B8E010 !important;
            color: #0F1010 !important;
            box-shadow: 0 4px 18px rgba(200, 243, 29, 0.28) !important;
        }

        .stFormSubmitButton > button:hover *,
        .stFormSubmitButton > button:hover p,
        .stFormSubmitButton > button:hover span {
            color: #0F1010 !important;
        }

        .stFormSubmitButton > button[kind="primary"] {
            background-color: #C8F31D !important;
            color: #0F1010 !important;
            border: 1px solid #C8F31D !important;
            font-weight: 700 !important;
        }

        .stFormSubmitButton > button[kind="primary"] *,
        .stFormSubmitButton > button[kind="primary"] p,
        .stFormSubmitButton > button[kind="primary"] span {
            color: #0F1010 !important;
        }

        .stFormSubmitButton > button[kind="primary"]:hover {
            background-color: #B8E010 !important;
            border-color: #B8E010 !important;
            color: #0F1010 !important;
        }

        .stFormSubmitButton > button[kind="primary"]:hover *,
        .stFormSubmitButton > button[kind="primary"]:hover p,
        .stFormSubmitButton > button[kind="primary"]:hover span {
            color: #0F1010 !important;
        }


        /* =========================================================
           PAGE LINKS — NAVIGATION
           ========================================================= */
        div[data-testid="stPageLink"] a {
            font-family: 'Manrope', sans-serif !important;
            border-radius: 0 !important;
            font-weight: 500 !important;
            font-size: 0.875rem !important;
            color: #92968F !important;
            padding: 0.4rem 0.75rem 0.35rem 0.75rem !important;
            background: transparent !important;
            text-decoration: none !important;
            border: none !important;
            border-bottom: 2px solid transparent !important;
            transition: color 0.15s ease, border-color 0.15s ease !important;
            letter-spacing: 0.01em !important;
        }

        div[data-testid="stPageLink"] a:hover {
            color: #F5F5F0 !important;
            background-color: #202220 !important;
            border-radius: 4px 4px 0 0 !important;
        }



        /* =========================================================
           INPUT FIELDS & FORMS
           ========================================================= */
        div[data-baseweb="input"],
        div[data-baseweb="textarea"] {
            background-color: #181A19 !important;
            border: 1px solid #2A2D2A !important;
            border-radius: 8px !important;
            color: #F5F5F0 !important;
        }

        div[data-baseweb="input"]:focus-within,
        div[data-baseweb="textarea"]:focus-within {
            border-color: #C8F31D !important;
            box-shadow: 0 0 0 1px rgba(200, 243, 29, 0.35) !important;
        }

        input,
        textarea {
            font-family: 'Manrope', sans-serif !important;
            color: #F5F5F0 !important;
        }


        /* Select / dropdown */
        div[data-baseweb="select"] {
            background-color: #181A19 !important;
            border-color: #2A2D2A !important;
            border-radius: 8px !important;
        }


        /* =========================================================
           METRICS — SUBTLE LIME ACCENT DETAIL
           ========================================================= */
        div[data-testid="stMetric"] {
            background-color: #181A19 !important;
            padding: 1.25rem 1.35rem !important;
            border-radius: 10px !important;
            border: 1px solid rgba(200, 243, 29, 0.45) !important;
            margin-bottom: 0.5rem !important;
            transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
        }

        div[data-testid="stMetric"]:hover {
            border-color: rgba(200, 243, 29, 0.7) !important;
            box-shadow: 0 2px 16px rgba(0, 0, 0, 0.3) !important;
        }

        div[data-testid="stMetric"]:nth-of-child(3n+3) {
            margin-bottom: 0 !important;
        }

        .metric-lime-accent {
            width: 1px;
            background: linear-gradient(to bottom, #C8F31D, #A8D900) !important;
            height: 2px !important;
            margin: 0.5rem 0 !important;
        }

        div[data-testid="stMetricLabel"] {
            font-family: 'Manrope', sans-serif !important;
            color: #92968F !important;
            font-size: 0.72rem !important;
            font-weight: 700 !important;
            text-transform: uppercase !important;
            letter-spacing: 0.09em !important;
        }

        div[data-testid="stMetricValue"] {
            font-family: 'Manrope', sans-serif !important;
            color: #C8F31D !important;
            font-size: 2rem !important;
            font-weight: 800 !important;
            letter-spacing: -0.03em !important;
            line-height: 1.1 !important;
        }

        div[data-testid="stMetricDelta"] {
            font-family: 'Manrope', sans-serif !important;
        }


        /* =========================================================
           TABS
           ========================================================= */
        button[data-baseweb="tab"] {
            font-family: 'Manrope', sans-serif !important;
            font-weight: 500 !important;
            font-size: 0.9rem !important;
            color: #92968F !important;
            padding: 0.6rem 1.2rem !important;
            letter-spacing: 0.01em !important;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            color: #C8F31D !important;
            font-weight: 600 !important;
        }

        [data-baseweb="tab-highlight"] {
            background-color: #C8F31D !important;
        }

        [data-baseweb="tab-border"] {
            background-color: #2A2D2A !important;
        }


        /* =========================================================
           PROGRESS BAR
           ========================================================= */
        div[data-testid="stProgress"] > div {
            background-color: #2A2D2A !important;
            border-radius: 99px !important;
        }

        div[data-testid="stProgress"] > div > div {
            background-color: #C8F31D !important;
            border-radius: 99px !important;
        }


        /* =========================================================
           CHAT MESSAGES
           ========================================================= */
        div[data-testid="stChatMessage"] {
            background-color: #181A19 !important;
            border: 1px solid rgba(200, 243, 29, 0.45) !important;
            border-radius: 12px !important;
            padding: 1.1rem 1.3rem !important;
            margin-bottom: 0.85rem !important;
        }

        /* Chat input */
        div[data-testid="stChatInputContainer"] {
            background-color: #181A19 !important;
            border: 1px solid rgba(200, 243, 29, 0.45) !important;
            border-radius: 10px !important;
        }


        /* =========================================================
           ALERTS / INFO / WARNING / SUCCESS / ERROR
           ========================================================= */
        div[data-testid="stAlert"] {
            border-radius: 10px !important;
            border-left-width: 3px !important;
        }


        /* =========================================================
           RADIO BUTTONS
           ========================================================= */
        div[data-testid="stRadio"] label {
            font-family: 'Manrope', sans-serif !important;
            color: #F5F5F0 !important;
        }


        /* =========================================================
           SELECTBOX LABELS
           ========================================================= */
        div[data-testid="stSelectbox"] label,
        div[data-testid="stFileUploader"] label {
            font-family: 'Manrope', sans-serif !important;
            font-weight: 600 !important;
            color: #F5F5F0 !important;
        }


        /* =========================================================
           DIVIDERS
           ========================================================= */
        hr {
            border-color: #2A2D2A !important;
            margin: 1.75rem 0 !important;
        }


        /* =========================================================
           SPINNER
           ========================================================= */
        div[data-testid="stSpinner"] {
            color: #92968F !important;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )
 