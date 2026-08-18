import streamlit as st
import base64


def show_navigation():

    # Load logo
    with open("assets/logoo.png", "rb") as f:
        logo_base64 = base64.b64encode(f.read()).decode()

    logo_col, dashboard_col, materials_col, summary_col, tutor_col, quiz_col = st.columns(
        [0.8, 1.2, 1.1, 0.9, 1, 0.9]
    )

    # Logo → Dashboard
    with logo_col:

        st.markdown(
            f"""
            <a href="/" target="_self" style="text-decoration: none;">
                <img
                    src="data:image/png;base64,{logo_base64}"
                    width="42"
                    style="
                        cursor: pointer;
                        transition: transform 0.2s ease;
                    "
                    onmouseover="this.style.transform='scale(1.08)'"
                    onmouseout="this.style.transform='scale(1)'"
                >
            </a>
            """,
            unsafe_allow_html=True
        )

    # Dashboard
    with dashboard_col:
        st.page_link(
            "app.py",
            label="Dashboard",
            use_container_width=True
        )

    # Materials
    with materials_col:
        st.page_link(
            "pages/materials.py",
            label="Materials",
            use_container_width=True
        )

    # Summary
    with summary_col:
        st.page_link(
            "pages/summary.py",
            label="Summary",
            use_container_width=True
        )

    # AI Tutor
    with tutor_col:
        st.page_link(
            "pages/tutor.py",
            label="AI Tutor",
            use_container_width=True
        )

    # Quizzes
    with quiz_col:
        st.page_link(
            "pages/quizzes.py",
            label="Quizzes",
            use_container_width=True
        )

    st.divider()