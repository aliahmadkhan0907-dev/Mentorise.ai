import streamlit as st
import os
from dotenv import load_dotenv
from google import genai
from components.navigation import show_navigation

# =========================================================
# PAGE SETTINGS
# =========================================================

st.set_page_config(
    page_title="PDF Summary | Mentorise.ai",
    page_icon="assets/logoo.png",
    layout="wide"
)
show_navigation()

# =========================================================
# GEMINI SETUP
# =========================================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("GEMINI_API_KEY was not found in your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)


# =========================================================
# HEADER
# =========================================================

st.title("PDF Summary")
st.caption("Turn your study material into a clear, focused summary.")

st.divider()


# =========================================================
# CHECK PDF
# =========================================================

pdf_text = st.session_state.get("pdf_text")
pdf_name = st.session_state.get("pdf_name", "Study Material")


if not pdf_text:

    st.warning(
        "No study material found. Please upload a PDF first."
    )

    if st.button("Go to Materials"):
        st.switch_page("pages/materials.py")

    st.stop()


# =========================================================
# MATERIAL INFO
# =========================================================

st.subheader(pdf_name)

st.write(
    f"{len(pdf_text):,} characters of study material ready to summarize."
)

st.divider()


# =========================================================
# SUMMARY
# =========================================================

if st.button(
    "Generate Summary",
    type="primary"
):

    with st.spinner("Mentorise is analyzing your study material..."):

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

Study material:

{pdf_text}
"""

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=prompt
            )

            summary = response.text

            st.session_state["summary"] = summary

        except Exception as e:

            st.error(
                "Something went wrong while generating the summary."
            )

            st.code(str(e))


# =========================================================
# DISPLAY SUMMARY
# =========================================================

if "summary" in st.session_state:

    st.divider()

    st.header("Your Summary")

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
        st.switch_page("pages/materials.py")


with col2:

    if st.button(
        "Continue to AI Tutor →",
        use_container_width=True
    ):
        st.switch_page("pages/tutor.py")