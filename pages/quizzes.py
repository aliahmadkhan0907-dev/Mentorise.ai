import streamlit as st
from components.navigation import show_navigation
import os
import json
from dotenv import load_dotenv
from google import genai


# =========================================================
# PAGE SETTINGS
# =========================================================

st.set_page_config(
    page_title="Quizzes | Mentorise.ai",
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

st.title("Quiz Generator")
st.caption("Test your understanding with questions generated from your study material.")

st.divider()


# =========================================================
# CHECK MATERIAL
# =========================================================

pdf_text = st.session_state.get("pdf_text")
pdf_name = st.session_state.get("pdf_name", "Study Material")


if not pdf_text:

    st.warning("No study material found. Please upload a PDF first.")

    if st.button("Go to Materials"):
        st.switch_page("pages/materials.py")

    st.stop()


st.subheader("Current Material")
st.write(pdf_name)

st.divider()


# =========================================================
# QUIZ SETTINGS
# =========================================================

st.subheader("Quiz Settings")

col1, col2 = st.columns(2)

with col1:
    number_of_questions = st.selectbox(
        "Number of questions",
        [5, 10, 15]
    )

with col2:
    difficulty = st.selectbox(
        "Difficulty",
        ["Easy", "Medium", "Hard"]
    )


# =========================================================
# GENERATE QUIZ
# =========================================================

if st.button(
    "Generate Quiz",
    type="primary"
):

    with st.spinner("Mentorise is creating your quiz..."):

        prompt = f"""
You are Mentorise.ai, an AI learning assistant.

Create a multiple-choice quiz using ONLY the study material below.

Quiz requirements:

- Number of questions: {number_of_questions}
- Difficulty: {difficulty}
- Each question must have exactly 4 options.
- Only one option should be correct.
- Questions must be based on the uploaded material.
- Avoid duplicate questions.
- Do not invent information.
- Return ONLY valid JSON.
- Do not use markdown code fences.

Use exactly this JSON structure:

[
  {{
    "question": "Question text",
    "options": [
      "Option A",
      "Option B",
      "Option C",
      "Option D"
    ],
    "answer": "The exact correct option"
  }}
]

Study material:

{pdf_text}
"""

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=prompt
            )

            raw_quiz = response.text.strip()

            # Remove accidental markdown fences
            if raw_quiz.startswith("```"):
                raw_quiz = raw_quiz.replace("```json", "")
                raw_quiz = raw_quiz.replace("```", "")
                raw_quiz = raw_quiz.strip()

            quiz = json.loads(raw_quiz)

            st.session_state["quiz"] = quiz
            st.session_state["quiz_submitted"] = False
            st.session_state["quiz_score"] = None

        except json.JSONDecodeError:

            st.error(
                "The AI returned an unexpected quiz format. "
                "Please try generating the quiz again."
            )

        except Exception as e:

            st.error(
                "Something went wrong while generating the quiz."
            )

            st.code(str(e))


# =========================================================
# DISPLAY QUIZ
# =========================================================

if "quiz" in st.session_state:

    quiz = st.session_state["quiz"]

    st.divider()

    st.header("Your Quiz")

    st.write(
        f"{len(quiz)} questions · {difficulty} difficulty"
    )

    st.write("")

    user_answers = []

    for index, question in enumerate(quiz):

        st.subheader(
            f"{index + 1}. {question['question']}"
        )

        answer = st.radio(
            "Choose an answer:",
            question["options"],
            key=f"question_{index}"
        )

        user_answers.append(answer)

        st.write("")


    # =====================================================
    # SUBMIT QUIZ
    # =====================================================

    if st.button(
        "Submit Quiz",
        type="primary"
    ):

        score = 0

        for index, question in enumerate(quiz):

            if user_answers[index] == question["answer"]:
                score += 1

        st.session_state["quiz_score"] = score
        st.session_state["quiz_submitted"] = True


# =========================================================
# RESULTS
# =========================================================

if st.session_state.get("quiz_submitted"):

    score = st.session_state["quiz_score"]
    total = len(st.session_state["quiz"])

    st.divider()

    st.header("Your Result")

    st.metric(
        "Score",
        f"{score} / {total}"
    )

    percentage = (score / total) * 100

    if percentage >= 80:

        st.success(
            "Excellent work. You have a strong understanding of this material."
        )

    elif percentage >= 60:

        st.info(
            "Good job. Review the questions you missed and try again."
        )

    else:

        st.warning(
            "Keep practicing. Review your study material and take the quiz again."
        )

    st.write("")

    st.subheader("Review")

    for index, question in enumerate(
        st.session_state["quiz"]
    ):

        user_answer = st.session_state.get(
            f"question_{index}"
        )

        correct_answer = question["answer"]

        if user_answer == correct_answer:

            st.success(
                f"{index + 1}. Correct"
            )

        else:

            st.error(
                f"{index + 1}. Incorrect"
            )

            st.write(
                f"Correct answer: **{correct_answer}**"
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
        "Back to Dashboard →",
        use_container_width=True
    ):
        st.switch_page("pages/dashboard.py")