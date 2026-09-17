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
    <div style="margin-bottom: 4px;">
        <span style="
            font-family: 'Manrope', sans-serif;
            font-size: 0.7rem;
            font-weight: 700;
            color: #C8F31D;
            letter-spacing: 0.1em;
            text-transform: uppercase;
        ">DASHBOARD</span>
    </div>
    <h1 style="
        font-family: 'Manrope', sans-serif;
        font-size: 2.8rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        line-height: 1.1;
        color: #F5F5F0;
        margin: 0 0 10px 0;
    ">
        Welcome back, {user_name}
    </h1>
    """,
    unsafe_allow_html=True
)
    st.markdown(
        "<p style='font-family: Manrope, sans-serif; font-size: 1rem; color: #92968F; margin-top: 0; line-height: 1.6; max-width: 480px;'>"
        "Your personalized AI learning studio. Transform study materials into mastery."
        "</p>",
        unsafe_allow_html=True,
    )

with hero_col2:
    with st.container(border=True):
        st.markdown(
            """<div style='display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;'>
                <span style='font-family: Manrope, sans-serif; font-size: 0.65rem; font-weight: 700; color: #C8F31D; letter-spacing: 0.12em; text-transform: uppercase;'>ACTIVE STUDY FOCUS</span>
                <span style='font-family: Manrope, sans-serif; font-size: 0.7rem; color: #92968F; letter-spacing: 0.04em; padding: 2px 8px; background: rgba(200, 243, 29, 0.08); border-radius: 4px;'>READY</span>
            </div>""",
            unsafe_allow_html=True
        )
        if active_material:
            st.markdown(f"<h4 style='font-family: Manrope, sans-serif; font-weight: 700; margin: 0 0 4px 0; color: #F5F5F0; font-size: 1.05rem;'>{active_material['name']}</h4>", unsafe_allow_html=True)
            st.caption(f"{active_material.get('pages', 1)} pages • {active_material.get('characters', 0):,} characters")
        else:
            st.markdown("<h4 style='font-family: Manrope, sans-serif; font-weight: 600; margin: 0 0 4px 0; color: #92968F; font-size: 1.05rem;'>No material selected</h4>", unsafe_allow_html=True)
            st.caption("Choose a material from your library to unlock AI Tutor & Quizzes.")

st.write("")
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
            "<p style='font-family: Manrope, sans-serif; font-size: 0.65rem; font-weight: 700; color: #C8F31D; "
            "letter-spacing: 0.12em; text-transform: uppercase; margin: 0 0 6px 0;'>"
            "THE MENTORISE SYSTEM</p>",
            unsafe_allow_html=True,
        )
        st.markdown(
            """<h3 style="
                font-family: 'Manrope', sans-serif;
                font-size: 1.15rem;
                font-weight: 700;
                letter-spacing: -0.02em;
                color: #F5F5F0;
                margin: 0 0 4px 0;
            ">Study → Understand → Practice → Master</h3>""",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<p style='font-family: Manrope, sans-serif; font-size: 0.85rem; color: #92968F; margin: 0 0 12px 0; line-height: 1.5;'>"
            "Four integrated tools. One seamless workflow.</p>",
            unsafe_allow_html=True,
        )

        # -------------------------------------------------
        # 4 BENTO FEATURE CARDS INSIDE ONE OUTER SECTION
        # -------------------------------------------------

        action1, action2, action3, action4 = st.columns(4, gap="medium")

        with action1:
            with st.container(border=True):
                st.markdown(
                    """<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <div style="width: 32px; height: 32px; border-radius: 8px; background: rgba(200, 243, 29, 0.08); display: flex; align-items: center; justify-content: center;">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#C8F31D" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>
                        </div>
                        <div>
                            <span style="font-family: Manrope, sans-serif; font-weight: 700; font-size: 0.9rem; color: #F5F5F0;">Materials</span>
                        </div>
                    </div>""",
                    unsafe_allow_html=True
                )
                st.markdown(
                    "<p style='font-family: Manrope, sans-serif; font-size: 0.82rem; color: #92968F; margin: 0 0 12px 0; line-height: 1.5;'>"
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
                    """<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <div style="width: 32px; height: 32px; border-radius: 8px; background: rgba(200, 243, 29, 0.08); display: flex; align-items: center; justify-content: center;">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#C8F31D" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"></path><circle cx="12" cy="12" r="4"></circle></svg>
                        </div>
                        <div>
                            <span style="font-family: Manrope, sans-serif; font-weight: 700; font-size: 0.9rem; color: #F5F5F0;">AI Tutor</span>
                        </div>
                    </div>""",
                    unsafe_allow_html=True
                )
                st.markdown(
                "<p style='font-family: Manrope, sans-serif; font-size: 0.82rem; color: #92968F; margin: 0 0 12px 0; line-height: 1.5;'>"
                "Ask Mentorise AI </p>",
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
                    """<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <div style="width: 32px; height: 32px; border-radius: 8px; background: rgba(200, 243, 29, 0.08); display: flex; align-items: center; justify-content: center;">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#C8F31D" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 11l3 3L22 4"></path><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"></path></svg>
                        </div>
                        <div>
                            <span style="font-family: Manrope, sans-serif; font-weight: 700; font-size: 0.9rem; color: #F5F5F0;">Quizzes</span>
                        </div>
                    </div>""",
                    unsafe_allow_html=True
                )
                st.markdown(
                    "<p style='font-family: Manrope, sans-serif; font-size: 0.82rem; color: #92968F; margin: 0 0 12px 0; line-height: 1.5;'>"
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
                    """<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <div style="width: 32px; height: 32px; border-radius: 8px; background: rgba(200, 243, 29, 0.08); display: flex; align-items: center; justify-content: center;">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#C8F31D" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="20" height="14" rx="2" ry="2"></rect><path d="M16 3H4a2 2 0 0 0-2 2v10"></path></svg>
                        </div>
                        <div>
                            <span style="font-family: Manrope, sans-serif; font-weight: 700; font-size: 0.9rem; color: #F5F5F0;">Flashcards</span>
                        </div>
                    </div>""",
                    unsafe_allow_html=True
                )
                st.markdown(
                    "<p style='font-family: Manrope, sans-serif; font-size: 0.82rem; color: #92968F; margin: 0 0 12px 0; line-height: 1.5;'>"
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
            font-family: 'Manrope', sans-serif;
            font-size: 1.55rem;
            font-weight: 700;
            letter-spacing: -0.025em;
            line-height: 1.2;
            color: #F5F5F0;
            margin: 0 0 4px 0;
        ">Your Progress</h2>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='font-family: Manrope, sans-serif; font-size: 0.92rem; color: #92968F; margin: 0 0 14px 0;'>"
        "Track your performance and keep improving."
        "</p>",
        unsafe_allow_html=True,
    )

    # =====================================================
    # YOUR PROGRESS — CARD
    # =====================================================

    with st.container(border=True, key="progress_card"):

        st.markdown(
            "<p style='font-family: Manrope, sans-serif; font-size: 0.65rem; font-weight: 700; color: #C8F31D; "
            "letter-spacing: 0.12em; text-transform: uppercase; margin: 0 0 6px 0;'>"
            "MASTERY ANALYTICS</p>",
            unsafe_allow_html=True,
        )
        st.markdown(
            """<h3 style="
                font-family: 'Manrope', sans-serif;
                font-size: 1.15rem;
                font-weight: 700;
                letter-spacing: -0.02em;
                color: #F5F5F0;
                margin: 0 0 4px 0;
            ">Your learning progress.</h3>""",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<p style='font-family: Manrope, sans-serif; font-size: 0.85rem; color: #92968F; margin: 0 0 16px 0; line-height: 1.5;'>"
            "Track your quiz performance as you learn with Mentorise."
            "</p>",
            unsafe_allow_html=True,
        )

        # -------------------------------------------------
        # STAT BOXES — custom HTML for better control
        # -------------------------------------------------

        stat1, stat2, stat3 = st.columns(3, gap="medium")

        with stat1:
            st.markdown(f"""
            <div style="
                background-color: #181A19;
                border: 1px solid rgba(200, 243, 29, 0.45);
                border-radius: 10px;
                padding: 1.25rem 1.35rem;
                transition: border-color 0.2s ease;
            ">
                <div style="
                    font-family: 'Manrope', sans-serif;
                    font-size: 0.68rem;
                    font-weight: 700;
                    color: #92968F;
                    text-transform: uppercase;
                    letter-spacing: 0.1em;
                    margin-bottom: 8px;
                ">QUIZZES TAKEN</div>
                <div style="
                    font-family: 'Manrope', sans-serif;
                    font-size: 2rem;
                    font-weight: 800;
                    color: #C8F31D;
                    letter-spacing: -0.03em;
                    line-height: 1.1;
                ">{quiz_stats["quizzes_taken"]}</div>
            </div>
            """, unsafe_allow_html=True)

        with stat2:
            st.markdown(f"""
            <div style="
                background-color: #181A19;
                border: 1px solid rgba(200, 243, 29, 0.45);
                border-radius: 10px;
                padding: 1.25rem 1.35rem;
                transition: border-color 0.2s ease;
            ">
                <div style="
                    font-family: 'Manrope', sans-serif;
                    font-size: 0.68rem;
                    font-weight: 700;
                    color: #92968F;
                    text-transform: uppercase;
                    letter-spacing: 0.1em;
                    margin-bottom: 8px;
                ">AVERAGE SCORE</div>
                <div style="
                    font-family: 'Manrope', sans-serif;
                    font-size: 2rem;
                    font-weight: 800;
                    color: #C8F31D;
                    letter-spacing: -0.03em;
                    line-height: 1.1;
                ">{quiz_stats['average_score']:.0f}%</div>
            </div>
            """, unsafe_allow_html=True)

        with stat3:
            st.markdown(f"""
            <div style="
                background-color: #181A19;
                border: 1px solid rgba(200, 243, 29, 0.45);
                border-radius: 10px;
                padding: 1.25rem 1.35rem;
                transition: border-color 0.2s ease;
            ">
                <div style="
                    font-family: 'Manrope', sans-serif;
                    font-size: 0.68rem;
                    font-weight: 700;
                    color: #92968F;
                    text-transform: uppercase;
                    letter-spacing: 0.1em;
                    margin-bottom: 8px;
                ">BEST SCORE</div>
                <div style="
                    font-family: 'Manrope', sans-serif;
                    font-size: 2rem;
                    font-weight: 800;
                    color: #C8F31D;
                    letter-spacing: -0.03em;
                    line-height: 1.1;
                ">{quiz_stats['best_score']:.0f}%</div>
            </div>
            """, unsafe_allow_html=True)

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