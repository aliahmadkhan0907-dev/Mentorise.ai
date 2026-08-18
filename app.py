import streamlit as st
import os

from components.navigation import show_navigation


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

show_navigation()


# =========================================================
# MAIN HEADER
# =========================================================

st.write("")
st.write("")

st.title("Your Learning Dashboard")

st.write(
    "Everything you need to learn, understand, and improve."
)

st.write("")
st.divider()
st.write("")


# =========================================================
# WELCOME
# =========================================================

st.header("Welcome to Mentorise.")

st.write(
    "Choose how you want to continue your learning journey."
)

st.write("")
st.write("")


# =========================================================
# MAIN FEATURES
# =========================================================

col1, col2, col3 = st.columns(
    3,
    gap="large"
)


with col1:

    with st.container(border=True):

        st.caption("01")

        st.subheader("Study Materials")

        st.write(
            "Upload your notes, textbooks, and PDFs "
            "to start learning with Mentorise."
        )

        st.write("")

        if st.button(
            "Open Materials",
            use_container_width=True
        ):
            st.switch_page("pages/materials.py")


with col2:

    with st.container(border=True):

        st.caption("02")

        st.subheader("AI Tutor")

        st.write(
            "Ask questions about your study material "
            "and get personalized explanations."
        )

        st.write("")

        if st.button(
            "Open AI Tutor",
            use_container_width=True
        ):
            st.switch_page("pages/tutor.py")


with col3:

    with st.container(border=True):

        st.caption("03")

        st.subheader("Quizzes")

        st.write(
            "Test your understanding with AI-generated "
            "questions based on your material."
        )

        st.write("")

        if st.button(
            "Open Quizzes",
            use_container_width=True
        ):
            st.switch_page("pages/quizzes.py")


# =========================================================
# LEARNING SPACE
# =========================================================

st.write("")
st.write("")
st.divider()
st.write("")
st.write("")

st.header("Your Learning Space")

st.write(
    "Keep track of what you're studying and how you're progressing."
)

st.write("")


space1, space2 = st.columns(
    2,
    gap="large"
)


with space1:

    with st.container(border=True):

        st.subheader("Current Material")

        st.write(
            "No study material uploaded yet."
        )

        st.write("")

        if st.button(
            "Add Material",
            use_container_width=True
        ):
            st.switch_page("pages/materials.py")


with space2:

    with st.container(border=True):

        st.subheader("Your Progress")

        st.write(
            "Complete your first quiz to start "
            "tracking your learning progress."
        )

        st.write("")

        if st.button(
            "Take a Quiz",
            use_container_width=True
        ):
            st.switch_page("pages/quizzes.py")


# =========================================================
# QUICK START
# =========================================================

st.write("")
st.write("")
st.divider()
st.write("")
st.write("")

st.header("Quick Start")

st.write(
    "New to Mentorise? Start by uploading your study material."
)

st.write("")

if st.button(
    "Upload Study Material",
    type="primary"
):
    st.switch_page("pages/materials.py")


# =========================================================
# FOOTER
# =========================================================

st.write("")
st.write("")
st.divider()

st.caption(
    "MENTORISE.ai  •  Meant to Rise."
)
 