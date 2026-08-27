import streamlit as st
import os
import json

from dotenv import load_dotenv
from google import genai
from components.navigation import show_navigation
from components.footer import show_footer
from components.authentication import require_authentication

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
# STORAGE
# =========================================================

DATA_DIR = "data"
MATERIALS_FILE = os.path.join(
    DATA_DIR,
    "materials.json"
)


# =========================================================
# LOAD MATERIALS
# =========================================================

def load_materials():

    if not os.path.exists(MATERIALS_FILE):
        return []

    try:

        with open(
            MATERIALS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except (json.JSONDecodeError, OSError):

        return []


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


# =========================================================
# HEADER
# =========================================================

st.title("PDF Summary")

st.caption(
    "Turn your study material into a clear, focused summary."
)

st.divider()


# =========================================================
# GET SELECTED MATERIAL
# =========================================================

materials = load_materials()

selected_id = st.session_state.get(
    "selected_material_id"
)

if not selected_id and materials:
    selected_id = materials[-1]["id"]

    st.session_state[
        "selected_material_id"
    ] = selected_id

selected_material = next(
    (
        material
        for material in materials
        if material["id"] == selected_id
    ),
    None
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

st.subheader(
    selected_material["name"]
)

st.write(
    f'{selected_material["pages"]} pages • '
    f'{selected_material["characters"]:,} characters'
)

st.divider()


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

            summary = response.text

            st.session_state[
                "summary"
            ] = summary

            st.session_state[
                "summary_material_id"
            ] = selected_material["id"]

        except Exception as e:

            st.error(
                "Something went wrong while generating the summary."
            )

            st.code(
                str(e)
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
