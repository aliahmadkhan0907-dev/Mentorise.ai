import streamlit as st
import os
import logging

from dotenv import load_dotenv
from google import genai

from components.navigation import show_navigation
from components.footer import show_footer
from components.authentication import (
    require_authentication,
    get_current_user_id,
)
from database.materials import get_material


# =========================================================
# PAGE SETTINGS
# =========================================================

st.set_page_config(
    page_title="PDF Summary | Mentorise.ai",
    page_icon="assets/logoo.png",
    layout="wide"
)

require_authentication()
show_navigation()


# =========================================================
# GEMINI SETUP
# =========================================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:

    st.error(
        "GEMINI_API_KEY was not found in your .env file."
    )

    st.stop()


client = genai.Client(
    api_key=api_key
)

logger = logging.getLogger(__name__)

def validate_summary(summary: str) -> bool:
    """Validate that the generated summary is usable."""

    if not isinstance(summary, str):
        return False

    summary = summary.strip()

    if not summary:
        return False

    if len(summary) < 100:
        return False

    if len(summary) > 50000:
        return False

    return True


# =========================================================
# HEADER
# =========================================================

st.title("PDF Summary")

st.caption(
    "Turn your study material into a clear, focused summary."
)

st.divider()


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
# GET SELECTED MATERIAL
# =========================================================

selected_id = st.session_state.get(
    "selected_material_id"
)

selected_material = None

if selected_id is not None:

    selected_material = get_material(
        material_id=selected_id,
        user_id=user_id,
    )


# =========================================================
# CHECK MATERIAL
# =========================================================

if not selected_material:

    st.warning(
        "No study material is currently selected."
    )

    st.write(
        "Go to Materials and choose a study material first."
    )

    if st.button(
        "Go to Materials",
        type="primary"
    ):

        st.switch_page(
            "pages/materials.py"
        )

    show_footer()

    st.stop()


# =========================================================
# MATERIAL INFO
# =========================================================

with st.container(border=True):
    st.caption("CURRENT STUDY MATERIAL")
    st.subheader(selected_material["name"])
    st.caption(
        f'{selected_material["pages"]} pages • '
        f'{selected_material["characters"]:,} characters'
    )

st.write("")


# =========================================================
# SUMMARY
# =========================================================

if st.button(
    "Generate Summary",
    type="primary"
):

    with st.spinner(
        "Mentorise is analyzing your study material..."
    ):

        prompt = f"""
You are Mentorise.ai, an AI learning companion.

Create a clear and useful study summary from the material below.

Requirements:

1. Identify the main concepts.
2. Explain important ideas clearly.
3. Keep important definitions and facts.
4. Use headings and bullet points.
5. Remove unnecessary repetition.
6. Make the summary useful for a student preparing for an exam.
7. Do not add information that is not supported by the material.
8. Keep the explanation organized and easy to revise.

Study material:

{selected_material["text"]}
"""

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=prompt
            )

            summary = response.text if response.text else ""

            if not validate_summary(summary):

                logger.warning(
                    "Gemini returned an invalid summary for material %s",
                    selected_material["id"],
                )

                st.error(
                    "Mentorise could not generate a valid summary. "
                    "Please try again."
                )

            else:

                st.session_state[
                    "summary"
                ] = summary.strip()

                st.session_state[
                    "summary_material_id"
                ] = selected_material["id"]

        except Exception:

                logger.exception(
                "Summary generation failed for material %s",
                selected_material["id"],
                )

                st.error(
        "Something went wrong while generating the summary."
    )


# =========================================================
# DISPLAY SUMMARY
# =========================================================

if (
    "summary" in st.session_state
    and
    st.session_state.get("summary_material_id")
    == selected_material["id"]
):

    st.divider()

    st.header(
        "Your Summary"
    )

    st.markdown(
        st.session_state["summary"]
    )


# =========================================================
# NAVIGATION
# =========================================================

st.divider()

col1, col2 = st.columns(2)


with col1:

    if st.button(
        "← Back to Materials",
        use_container_width=True
    ):

        st.switch_page(
            "pages/materials.py"
        )


with col2:

    if st.button(
        "Continue to AI Tutor →",
        use_container_width=True
    ):

        st.switch_page(
            "pages/tutor.py"
        )


show_footer()