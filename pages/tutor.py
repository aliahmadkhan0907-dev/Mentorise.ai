import streamlit as st
import os
from dotenv import load_dotenv
from google import genai
from components.navigation import show_navigation

# =========================================================
# PAGE SETTINGS
# =========================================================

st.set_page_config(
    page_title="AI Tutor | Mentorise.ai",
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

st.title("AI Tutor")
st.caption("Ask questions and learn from your own study material.")

st.divider()


# =========================================================
# CHECK MATERIAL
# =========================================================

pdf_text = st.session_state.get("pdf_text")
pdf_name = st.session_state.get("pdf_name", "Study Material")


if not pdf_text:

    st.warning(
        "No study material found. Upload a PDF first."
    )

    if st.button("Go to Materials"):
        st.switch_page("pages/materials.py")

    st.stop()


# =========================================================
# MATERIAL
# =========================================================

st.subheader("Current Material")

st.write(pdf_name)

st.divider()


# =========================================================
# QUESTION
# =========================================================

question = st.text_area(
    "What would you like to ask?",
    placeholder="Example: Explain the main concept of this chapter in simple words.",
    height=120
)


# =========================================================
# ASK TUTOR
# =========================================================

if st.button(
    "Ask Mentorise",
    type="primary"
):

    if not question.strip():

        st.warning(
            "Please enter a question first."
        )

    else:

        with st.spinner(
            "Mentorise is thinking..."
        ):

            prompt = f"""
You are Mentorise.ai, an AI learning tutor.

Answer the student's question using ONLY the
provided study material.

Rules:

1. Explain the answer clearly.
2. Use simple language when possible.
3. Break complicated concepts into smaller parts.
4. Use examples only when they help explain the material.
5. Do not invent facts that are not supported by the material.
6. If the answer cannot be found in the material, clearly say
   that the uploaded material does not contain enough information.
7. Be helpful and educational, not overly verbose.

Student's question:

{question}

Study material:

{pdf_text}
"""

            try:

                response = client.models.generate_content(
                    model="gemini-3.5-flash",
                    contents=prompt
                )

                answer = response.text

                st.session_state["last_question"] = question
                st.session_state["last_answer"] = answer

            except Exception as e:

                st.error(
                    "Something went wrong while asking the AI Tutor."
                )

                st.code(str(e))


# =========================================================
# ANSWER
# =========================================================

if "last_answer" in st.session_state:

    st.divider()

    st.subheader("Mentorise's Answer")

    st.markdown(
        st.session_state["last_answer"]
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
        "Generate a Quiz →",
        use_container_width=True
    ):
        st.switch_page("pages/quizzes.py")