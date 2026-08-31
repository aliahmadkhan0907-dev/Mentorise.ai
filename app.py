import streamlit as st
import os

from components.navigation import show_navigation
from components.footer import show_footer
from components.authentication import (
    is_authenticated,
    show_authentication_page,
    get_current_user_id,
    get_current_user_name,
)

from database.quiz_attempts import (
    get_user_quiz_stats,
)
from database.materials import get_material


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
# GET QUIZ PROGRESS & ACTIVE MATERIAL
# =========================================================

try:
    quiz_stats = get_user_quiz_stats(user_id=user_id)
except Exception:
    quiz_stats = {
        "quizzes_taken": 0,
        "average_score": 0.0,
        "best_score": 0.0,
    }

selected_id = st.session_state.get("selected_material_id")
active_material = None
if selected_id is not None:
    try:
        active_material = get_material(material_id=selected_id, user_id=user_id)
    except Exception:
        active_material = None


# =========================================================
# ASYMMETRIC HERO TOP BANNER
# =========================================================

hero_col1, hero_col2 = st.columns([3, 2], gap="large")

with hero_col1:
    user_name = get_current_user_name() or "Learner"
    st.markdown(
    f"""
    <h1 style="
        font-size: 3rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        line-height: 1.15;
        color: #F8FAFC;
        margin: 0;
    ">
        Welcome back, {user_name}
    </h1>
    """,
    unsafe_allow_html=True
)
    st.markdown(
        "<p style='font-size: 0.92rem; color: #94A3B8; margin-top: 6px;'>"
        "Your personalized AI learning studio. Transform study materials into mastery."
        "</p>",
        unsafe_allow_html=True,
    )

with hero_col2:
    with st.container(border=True):
        st.markdown(
            """<div style='display: flex; align-items: center; justify-content: space-between;'>
                <span style='font-size: 0.72rem; font-weight: 700; color: #60A5FA; letter-spacing: 0.09em; text-transform: uppercase;'>ACTIVE STUDY FOCUS</span>
                <span style='font-size: 0.75rem; color: #64748B;'>READY</span>
            </div>""",
            unsafe_allow_html=True
        )
        if active_material:
            st.markdown(f"<h4 style='margin: 4px 0 2px 0;'>{active_material['name']}</h4>", unsafe_allow_html=True)
            st.caption(f"{active_material.get('pages', 1)} pages • {active_material.get('characters', 0):,} characters")
        else:
            st.markdown("<h4 style='margin: 4px 0 2px 0; color: #94A3B8;'>No material selected</h4>", unsafe_allow_html=True)
            st.caption("Choose a material from your library to unlock AI Tutor & Quizzes.")

st.write("")


# =========================================================
# DASHBOARD CONTENT WRAPPER
# =========================================================

with st.container(key="mentorise_dashboard"):

    # =====================================================
    # YOUR LEARNING TOOLS — BENTO SYSTEM CONTAINER
    # =====================================================

    with st.container(border=True, key="learning_tools_card"):

        st.markdown(
            "<p style='font-size: 0.72rem; font-weight: 700; color: #60A5FA; "
            "letter-spacing: 0.09em; text-transform: uppercase; margin: 0 0 4px 0;'>"
            "THE MENTORISE SYSTEM</p>",
            unsafe_allow_html=True,
        )
        st.markdown(
            """<h3 style="
                font-size: 1.25rem;
                font-weight: 800;
                letter-spacing: -0.02em;
                color: #F8FAFC;
                margin: 0;
            ">Study → Understand → Practice → Master</h3>""",
            unsafe_allow_html=True,
        )

        st.write("")

        # -------------------------------------------------
        # 4 BENTO FEATURE CARDS INSIDE ONE OUTER SECTION
        # -------------------------------------------------

        action1, action2, action3, action4 = st.columns(4, gap="medium")

        with action1:
            with st.container(border=True):
                st.markdown(
                    """<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>
                        <span style="font-weight: 700; font-size: 0.95rem; color: #F8FAFC;">01 / Materials</span>
                    </div>""",
                    unsafe_allow_html=True
                )
                st.markdown(
                    "<p style='font-size: 0.88rem; color: #94A3B8; margin: 2px 0 8px 0;'>"
                    "Upload &amp; organize study PDFs</p>",
                    unsafe_allow_html=True,
                )
                if st.button(
                    "Materials →",
                    key="dashboard_open_materials",
                    use_container_width=True,
                ):
                    st.switch_page("pages/materials.py")

        with action2:
            with st.container(border=True):
                st.markdown(
                    """<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#8B5CF6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"></path><circle cx="12" cy="12" r="4"></circle></svg>
                        <span style="font-weight: 700; font-size: 0.95rem; color: #F8FAFC;">02 / AI Tutor</span>
                    </div>""",
                    unsafe_allow_html=True
                )
                st.markdown(
                    "<p style='font-size: 0.88rem; color: #94A3B8; margin: 2px 0 8px 0;'>"
                    "Chat &amp; ask Gemini RAG questions</p>",
                    unsafe_allow_html=True,
                )
                if st.button(
                    "AI Tutor →",
                    key="dashboard_ai_tutor",
                    use_container_width=True,
                ):
                    st.switch_page("pages/tutor.py")

        with action3:
            with st.container(border=True):
                st.markdown(
                    """<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#10B981" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 11l3 3L22 4"></path><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"></path></svg>
                        <span style="font-weight: 700; font-size: 0.95rem; color: #F8FAFC;">03 / Quizzes</span>
                    </div>""",
                    unsafe_allow_html=True
                )
                st.markdown(
                    "<p style='font-size: 0.88rem; color: #94A3B8; margin: 2px 0 8px 0;'>"
                    "Test understanding with AI quizzes</p>",
                    unsafe_allow_html=True,
                )
                if st.button(
                    "Quizzes →",
                    key="dashboard_quizzes",
                    use_container_width=True,
                ):
                    st.switch_page("pages/quizzes.py")

        with action4:
            with st.container(border=True):
                st.markdown(
                    """<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#F59E0B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="20" height="14" rx="2" ry="2"></rect><path d="M16 3H4a2 2 0 0 0-2 2v10"></path></svg>
                        <span style="font-weight: 700; font-size: 0.95rem; color: #F8FAFC;">04 / Flashcards</span>
                    </div>""",
                    unsafe_allow_html=True
                )
                st.markdown(
                    "<p style='font-size: 0.88rem; color: #94A3B8; margin: 2px 0 8px 0;'>"
                    "Strengthen long-term recall</p>",
                    unsafe_allow_html=True,
                )
                if st.button(
                    "Flashcards →",
                    key="dashboard_flashcards",
                    use_container_width=True,
                ):
                    st.switch_page("pages/flashcards.py")

    st.write("")

    # =====================================================
    # YOUR PROGRESS — SECTION HEADING
    # =====================================================

    st.markdown(
        """<h2 style="
            font-size: 1.75rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            line-height: 1.2;
            color: #F8FAFC;
            margin: 0 0 4px 0;
        ">Your Progress</h2>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='font-size: 0.92rem; color: #94A3B8; margin: 0 0 8px 0;'>"
        "Track your performance and keep improving."
        "</p>",
        unsafe_allow_html=True,
    )

    # =====================================================
    # YOUR PROGRESS — CARD
    # =====================================================

    with st.container(border=True, key="progress_card"):

        st.markdown(
            "<p style='font-size: 0.72rem; font-weight: 700; color: #60A5FA; "
            "letter-spacing: 0.09em; text-transform: uppercase; margin: 0 0 4px 0;'>"
            "MASTERY ANALYTICS</p>",
            unsafe_allow_html=True,
        )
        st.markdown(
            """<h3 style="
                font-size: 1.25rem;
                font-weight: 800;
                letter-spacing: -0.02em;
                color: #F8FAFC;
                margin: 0 0 4px 0;
            ">Your learning progress.</h3>""",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<p style='font-size: 0.88rem; color: #94A3B8; margin: 0 0 4px 0;'>"
            "Track your quiz performance as you learn with Mentorise."
            "</p>",
            unsafe_allow_html=True,
        )

        st.write("")

        # -------------------------------------------------
        # STAT BOXES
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
        # QUIZ BUTTON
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