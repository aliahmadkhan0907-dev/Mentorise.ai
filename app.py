import streamlit as st
import os

from components.navigation import show_navigation
from components.footer import show_footer
from components.authentication import (
    is_authenticated,
    show_authentication_page,
    get_current_user_id,
)


# =========================================================
# PAGE SETTINGS
# =========================================================

st.set_page_config(
    page_title="Dashboard | Mentorise.ai",
    page_icon="assets/logoo.png"
    if os.path.exists("assets/logoo.png")
    else "M",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =========================================================
# AUTHENTICATION
# =========================================================

if not is_authenticated():

    show_authentication_page()

    st.stop()


show_navigation()


# =========================================================
# GET CURRENT USER
# =========================================================

user_id = get_current_user_id()

if user_id is None:

    st.error(
        "Your session has expired. Please log in again."
    )

    st.stop()


# =========================================================
# HEADER
# =========================================================

st.write("")

st.title(
    "Your Learning Dashboard"
)

st.caption(
    "Everything you need to learn, understand, and improve."
)

st.write("")


# =========================================================
# WELCOME
# =========================================================

with st.container(border=True):

    st.caption(
        "WELCOME TO MENTORISE"
    )

    st.subheader(
        "Your learning workspace."
    )

    st.write(
        "Upload your study material, learn with AI, "
        "and test your understanding — all in one place."
    )

    st.write("")

    col1, col2, col3 = st.columns(
        3,
        gap="medium"
    )


    # -----------------------------------------------------
    # MATERIALS
    # -----------------------------------------------------

    with col1:

        if st.button(
            "Open Materials →",
            key="dashboard_open_materials",
            use_container_width=True
        ):

            st.switch_page(
                "pages/materials.py"
            )


    # -----------------------------------------------------
    # AI TUTOR
    # -----------------------------------------------------

    with col2:

        if st.button(
            "Ask AI Tutor →",
            key="dashboard_ask_tutor",
            use_container_width=True
        ):

            st.switch_page(
                "pages/tutor.py"
            )


    # -----------------------------------------------------
    # QUIZ
    # -----------------------------------------------------

    with col3:

        if st.button(
            "Take a Quiz →",
            key="dashboard_take_quiz",
            use_container_width=True
        ):

            st.switch_page(
                "pages/quizzes.py"
            )


# =========================================================
# LEARNING SPACE
# =========================================================

st.write("")
st.write("")

st.header(
    "Your Learning Space"
)

st.caption(
    "Everything you've been working on."
)

st.write("")

space1, space2 = st.columns(
    2,
    gap="large"
)


# =========================================================
# CURRENT MATERIAL
# =========================================================

with space1:

    with st.container(
        border=True
    ):

        st.caption(
            "CURRENT MATERIAL"
        )

        st.subheader(
            "Ready to learn?"
        )

        st.write(
            "Upload a PDF to start studying with "
            "Mentorise's AI-powered tools."
        )

        st.write("")
        st.write("")
        st.write("")

        if st.button(
            "Add Study Material →",
            key="dashboard_add_material",
            use_container_width=True
        ):

            st.switch_page(
                "pages/materials.py"
            )


# =========================================================
# YOUR PROGRESS
# =========================================================

with space2:

    with st.container(
        border=True
    ):

        st.caption(
            "YOUR PROGRESS"
        )

        st.subheader(
            "Build your learning streak."
        )

        st.write(
            "Complete a quiz to start tracking your progress "
            "with Mentorise's AI-powered tools."
        )

        st.write("")
        st.write("")

        if st.button(
            "Start a Quiz →",
            key="dashboard_start_quiz",
            use_container_width=True
        ):

            st.switch_page(
                "pages/quizzes.py"
            )


# =========================================================
# GET STARTED
# =========================================================

st.write("")
st.write("")

with st.container(
    border=True
):

    st.caption(
        "GET STARTED"
    )

    st.subheader(
        "Ready when you are."
    )

    st.write(
        "Upload your first study material and let "
        "Mentorise turn it into an interactive learning experience."
    )

    st.write("")

    if st.button(
        "Upload Study Material",
        key="dashboard_upload_material",
        type="primary"
    ):

        st.switch_page(
            "pages/materials.py"
        )


# =========================================================
# FOOTER
# =========================================================

show_footer()