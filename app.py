import streamlit as st
import os

from components.navigation import show_navigation
from components.footer import show_footer
from components.authentication import (
    is_authenticated,
    show_authentication_page,
    get_current_user_id,
)

from database.quiz_attempts import (
    get_user_quiz_stats,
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
# GET QUIZ PROGRESS
# =========================================================

try:

    quiz_stats = get_user_quiz_stats(
        user_id=user_id,
    )

except Exception:

    quiz_stats = {
        "quizzes_taken": 0,
        "average_score": 0.0,
        "best_score": 0.0,
    }


# =========================================================
# HEADER
# =========================================================
# Native Streamlit elements only — no custom markup/CSS here,
# so this cannot interfere with show_navigation()'s header.

st.title("Your Learning Dashboard")

st.caption("Everything you need to learn, understand, and improve.")


# =========================================================
# DASHBOARD CONTENT WRAPPER
# =========================================================
# Everything below lives inside a single uniquely-keyed container.
# No CSS is used anywhere in this file — layout is achieved purely
# with native st.container(border=True) + st.columns(), so nothing
# here can touch stApp / main / section / sidebar / header / generic
# <div> elements, or show_navigation()/show_footer().

with st.container(key="mentorise_dashboard"):

    # =====================================================
    # YOUR LEARNING TOOLS — SINGLE FULL-WIDTH CARD
    # (no separate heading outside the box)
    # =====================================================

    with st.container(border=True, key="learning_tools_card"):

        st.caption("YOUR LEARNING TOOLS")
        st.subheader(
            "Everything you need to study, understand, and test "
            "your knowledge."
        )

        st.write("")

        # -------------------------------------------------
        # ACTION ROW — 4 equal columns, one unified row
        # -------------------------------------------------

        action1, action2, action3, action4 = st.columns(4, gap="medium")

        with action1:
            if st.button(
                "Materials →",
                key="dashboard_open_materials",
                use_container_width=True,
            ):
                st.switch_page("pages/materials.py")

        with action2:
            if st.button(
                "AI Tutor →",
                key="dashboard_ai_tutor",
                use_container_width=True,
            ):
                st.switch_page("pages/tutor.py")

        with action3:
            if st.button(
                "Quizzes →",
                key="dashboard_quizzes",
                use_container_width=True,
            ):
                st.switch_page("pages/quizzes.py")

        with action4:
            if st.button(
                "Flashcards →",
                key="dashboard_flashcards",
                use_container_width=True,
            ):
                st.switch_page("pages/flashcards.py")

    st.write("")

    # =====================================================
    # YOUR PROGRESS — SECTION HEADING (outside the card)
    # =====================================================

    st.header("Your Progress")
    st.caption("Track your performance and keep improving.")

    # =====================================================
    # YOUR PROGRESS — CARD, UNCHANGED
    # =====================================================

    with st.container(border=True, key="progress_card"):

        st.caption("YOUR PROGRESS")
        st.subheader("Your learning progress.")
        st.caption("Track your quiz performance as you learn with Mentorise.")

        st.write("")

        # -------------------------------------------------
        # STAT BOXES — equal width via st.columns, equal
        # look via matching st.metric() inside bordered boxes
        # -------------------------------------------------

        stat1, stat2, stat3 = st.columns(3, gap="medium")

        with stat1:
            with st.container(border=True, key="stat_box_1"):
                st.metric("Quizzes Taken", quiz_stats["quizzes_taken"])

        with stat2:
            with st.container(border=True, key="stat_box_2"):
                st.metric("Average Score", f"{quiz_stats['average_score']:.0f}%")

        with stat3:
            with st.container(border=True, key="stat_box_3"):
                st.metric("Best Score", f"{quiz_stats['best_score']:.0f}%")

        st.write("")

        # -------------------------------------------------
        # QUIZ BUTTON — centered under the stats
        # -------------------------------------------------

        button_left, button_center, button_right = st.columns([1, 1.2, 1])

        with button_center:

            if st.button(
                "Start a Quiz →",
                key="dashboard_start_quiz",
                use_container_width=True,
                type="primary",
            ):

                st.switch_page("pages/quizzes.py")


# =========================================================
# FOOTER
# =========================================================

show_footer()