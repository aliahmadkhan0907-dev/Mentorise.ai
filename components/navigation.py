import streamlit as st
import base64

from components.authentication import get_current_user_name, logout_user


def show_navigation():

    # =========================================================
    # LOAD LOGO
    # =========================================================

    with open("assets/wordmark.png", "rb") as file:
        logo = base64.b64encode(file.read()).decode()


    # =========================================================
    # HEADER STYLE
    # =========================================================

    st.markdown(
        """
        <style>

        .mentorise-logo img {
            display: block;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


    # =========================================================
    # HEADER
    # =========================================================

    logo_column, navigation_column = st.columns(
        [2.25, 3.75],
        vertical_alignment="center"
    )

        # -----------------------------------------------------
        # LOGO
        # -----------------------------------------------------

    with logo_column:

        st.markdown(
            f"""
            <div class="mentorise-logo">
                <img
                    src="data:image/png;base64,{logo}"
                    width="155"
                >
            </div>
            """,
            unsafe_allow_html=True
        )


        # -----------------------------------------------------
        # NAVIGATION
        # -----------------------------------------------------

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

            if st.button("Logout", key="navigation_logout"):
                logout_user()
                st.switch_page("app.py")

    st.divider()
