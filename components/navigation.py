import streamlit as st
import os

from components.authentication import get_current_user_name, logout_user
from components.theme import apply_theme


USER_SVG_ICON = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 4px;"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>"""


def show_navigation():

    # =========================================================
    # APPLY THEME
    # =========================================================

    apply_theme()

    # =========================================================
    # HEADER LAYOUT
    # =========================================================

    logo_column, navigation_column = st.columns(
        [2.0, 4.0],
        vertical_alignment="center"
    )

    # ---------------------------------------------------------
    # LOGO
    # ---------------------------------------------------------

    with logo_column:
        if os.path.exists("assets/wordmark.png"):
            st.image("assets/wordmark.png", width=160)
        elif os.path.exists("assets/logoo.png"):
            st.image("assets/logoo.png", width=140)
        else:
            st.markdown("### **Mentorise.ai**")

    # ---------------------------------------------------------
    # NAVIGATION LINKS & LOGOUT
    # ---------------------------------------------------------

    with navigation_column:

        with st.container(
            horizontal=True,
            horizontal_alignment="right",
            vertical_alignment="center",
            gap="small"
        ):

            st.page_link(
                "app.py",
                label="Dashboard"
            )

            st.page_link(
                "pages/materials.py",
                label="Materials"
            )

            st.page_link(
                "pages/summary.py",
                label="Summary"
            )

            st.page_link(
                "pages/tutor.py",
                label="AI Tutor"
            )

            st.page_link(
                "pages/quizzes.py",
                label="Quizzes"
            )

            st.page_link(
                "pages/flashcards.py",
                label="Flashcards"
            )

            user_name = get_current_user_name()
            if user_name:
                st.markdown(
                    f"<span style='color: #94A3B8; font-size: 0.85rem; margin-right: 8px;'>{USER_SVG_ICON}{user_name}</span>",
                    unsafe_allow_html=True
                )

            if st.button("Logout", key="navigation_logout"):
                logout_user()
                st.switch_page("app.py")

    st.divider()
