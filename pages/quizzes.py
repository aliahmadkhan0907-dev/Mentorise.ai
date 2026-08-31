import streamlit as st
import json
import os
import logging

from dotenv import load_dotenv
from google import genai

from database.quiz_attempts import create_quiz_attempt
from components.navigation import show_navigation
from components.footer import show_footer
from components.authentication import (
    require_authentication,
    get_current_user_id,
)
from database.quiz_attempts import (
    create_quiz_attempt,
    get_material_quiz_attempts,
)

from database.materials import get_material


# =========================================================
# PAGE SETTINGS
# =========================================================

st.set_page_config(
    page_title="Quizzes | Mentorise.ai",
    page_icon="assets/logoo.png",
    layout="wide"
)

require_authentication()
show_navigation()


# =========================================================
# GEMINI SETUP
# =========================================================

load_dotenv()

api_key = os.getenv(
    "GEMINI_API_KEY"
)

if not api_key:

    st.error(
        "GEMINI_API_KEY was not found in your .env file."
    )

    st.stop()


client = genai.Client(
    api_key=api_key
)

logger = logging.getLogger(__name__)

def validate_quiz(quiz, expected_questions):
    """Validate the structure and content of an AI-generated quiz."""

    if not isinstance(quiz, list):
        return False

    if not quiz:
        return False

    if len(quiz) != expected_questions:
        return False

    for question in quiz:

        if not isinstance(question, dict):
            return False

        required_fields = {
            "question",
            "options",
            "answer",
        }

        if not required_fields.issubset(question.keys()):
            return False

        question_text = question["question"]
        options = question["options"]
        answer = question["answer"]

        # Question must be usable text
        if not isinstance(question_text, str):
            return False

        if not question_text.strip():
            return False

        # Exactly 4 options
        if not isinstance(options, list):
            return False

        if len(options) != 4:
            return False

        # Every option must be non-empty text
        if not all(
            isinstance(option, str)
            and option.strip()
            for option in options
        ):
            return False

        # Options should be unique
        if len(set(options)) != 4:
            return False

        # Correct answer must be one of the options
        if not isinstance(answer, str):
            return False

        if answer not in options:
            return False

    return True

# =========================================================
# HEADER
# =========================================================

col_title, col_history_btn = st.columns([4, 1])

with col_title:
    st.title("Quiz Generator")
    st.caption(
        "Test your understanding with questions generated "
        "from your study material."
    )

with col_history_btn:
    st.write("")  # vertical spacer to align with title
    st.write("")
    if st.button(
        "Quiz History",
        use_container_width=True,
        key="toggle_quiz_history",
    ):
        st.session_state["show_quiz_history"] = not st.session_state.get(
            "show_quiz_history", False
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
# CURRENT MATERIAL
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
# QUIZ SETTINGS
# =========================================================

st.subheader(
    "Quiz Settings"
)

col1, col2 = st.columns(2)


with col1:

    number_of_questions = st.selectbox(
        "Number of questions",
        [5, 10, 15]
    )


with col2:

    difficulty = st.selectbox(
        "Difficulty",
        [
            "Easy",
            "Medium",
            "Hard"
        ]
    )


# =========================================================
# GENERATE QUIZ
# =========================================================

if st.button(
    "Generate Quiz",
    type="primary"
):

    with st.spinner(
        "Mentorise is creating your quiz..."
    ):

        prompt = f"""
You are Mentorise.ai, an AI learning assistant.

Create a multiple-choice quiz using ONLY the
selected study material below.

Quiz requirements:

- Number of questions: {number_of_questions}
- Difficulty: {difficulty}
- Each question must have exactly 4 options.
- Only one option should be correct.
- Questions must be based on the study material.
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

Selected study material:

{selected_material["text"]}
"""

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=prompt
            )

            raw_quiz = response.text.strip()


            # =================================================
            # REMOVE ACCIDENTAL MARKDOWN FENCES
            # =================================================

            if raw_quiz.startswith("```"):

                raw_quiz = raw_quiz.replace(
                    "```json",
                    ""
                )

                raw_quiz = raw_quiz.replace(
                    "```",
                    ""
                )

                raw_quiz = raw_quiz.strip()


            # =================================================
            # PARSE QUIZ
            # =================================================

            quiz = json.loads(
                raw_quiz
            )


            # =================================================
            # BASIC VALIDATION
            # =================================================

            if not validate_quiz(
                quiz,
                number_of_questions,
            ):

                raise ValueError(
                    "The AI returned an invalid quiz structure."
                )

            # =================================================
            # STORE QUIZ IN SESSION
            # =================================================

            st.session_state[
                "quiz"
            ] = quiz

            st.session_state[
                "quiz_material_id"
            ] = selected_material["id"]

            st.session_state[
                "quiz_difficulty"
            ] = difficulty

            st.session_state[
                "quiz_submitted"
            ] = False

            st.session_state[
                "quiz_score"
            ] = None


        except json.JSONDecodeError:

            st.error(
                "The AI returned an unexpected quiz format. "
                "Please try generating the quiz again."
            )


        except Exception:

            logger.exception(
            "Quiz generation failed for material %s",
            selected_material["id"],
            )

            st.error(
            "Something went wrong while generating the quiz. "
            "Please try again."
             )


# =========================================================
# DISPLAY QUIZ
# =========================================================

if (
    "quiz" in st.session_state
    and
    st.session_state.get(
        "quiz_material_id"
    ) == selected_material["id"]
):

    quiz = st.session_state[
        "quiz"
    ]

    quiz_difficulty = st.session_state.get(
        "quiz_difficulty",
        difficulty
    )

    st.divider()

    st.header(
        "Your Quiz"
    )

    st.write(
        f"{len(quiz)} questions · "
        f"{quiz_difficulty} difficulty"
    )

    st.write("")

    user_answers = []


    # =====================================================
    # QUESTIONS
    # =====================================================

    for index, question in enumerate(
        quiz
    ):

        st.subheader(
            f"{index + 1}. "
            f"{question['question']}"
        )

        answer = st.radio(
            "Choose an answer:",
            question["options"],
            key=f"quiz_question_{selected_material['id']}_{index}",
            index=None
        )

        user_answers.append(
            answer
        )

        st.write("")


    # =====================================================
    # SUBMIT QUIZ
    # =====================================================

    if st.button(
        "Submit Quiz",
        type="primary"
    ):

        unanswered = [
            answer
            for answer in user_answers
            if answer is None
        ]

        if unanswered:

            st.warning(
                "Please answer all questions before submitting."
            )

        else:

            score = 0

            for index, question in enumerate(
                quiz
            ):

                if (
                    user_answers[index]
                    == question["answer"]
                ):

                    score += 1


            st.session_state[
                "quiz_score"
            ] = score
            
            create_quiz_attempt(
            user_id=user_id,
            material_id=selected_material["id"],
            score=score,
            total_questions=len(quiz),
            )

            st.session_state[
                "quiz_submitted"
            ] = True

            st.rerun()


# =========================================================
# RESULTS
# =========================================================

if (
    st.session_state.get(
        "quiz_submitted"
    )
    and
    st.session_state.get(
        "quiz_material_id"
    ) == selected_material["id"]
):

    score = st.session_state[
        "quiz_score"
    ]

    quiz = st.session_state[
        "quiz"
    ]

    total = len(
        quiz
    )

    percentage = (
        score / total
    ) * 100


    st.divider()

    st.header(
        "Your Result"
    )

    st.metric(
        "Score",
        f"{score} / {total}"
    )


    # =====================================================
    # FEEDBACK
    # =====================================================

    if percentage >= 80:

        st.success(
            "Excellent work. You have a strong "
            "understanding of this material."
        )

    elif percentage >= 60:

        st.info(
            "Good job. Review the questions you "
            "missed and try again."
        )

    else:

        st.warning(
            "Keep practicing. Review your study "
            "material and take the quiz again."
        )


    st.write("")

    st.subheader(
        "Review"
    )


    # =====================================================
    # REVIEW ANSWERS
    # =====================================================

    for index, question in enumerate(
        quiz
    ):

        user_answer = st.session_state.get(
            f"quiz_question_{selected_material['id']}_{index}"
        )

        correct_answer = question[
            "answer"
        ]


        if user_answer == correct_answer:

            st.success(
                f"{index + 1}. Correct"
            )

        else:

            st.error(
                f"{index + 1}. Incorrect"
            )

            st.write(
                f"Your answer: **{user_answer}**"
            )

            st.write(
                f"Correct answer: **{correct_answer}**"
            )


# =========================================================
# QUIZ HISTORY
# =========================================================

if st.session_state.get("show_quiz_history", False):

    st.divider()

    st.header("Quiz History")

    try:

        quiz_attempts = get_material_quiz_attempts(
            user_id=user_id,
            material_id=selected_material["id"],
        )

        if not quiz_attempts:

            st.info(
                "No previous quiz attempts for this material yet."
            )

        else:

            for attempt_number, attempt in enumerate(
                quiz_attempts,
                start=1
            ):

                percentage = attempt["percentage"]

                st.write(
                    f"**Attempt {attempt_number}**"
                )

                col1, col2, col3 = st.columns(3)

                with col1:

                    st.metric(
                        "Score",
                        f'{attempt["score"]} / '
                        f'{attempt["total_questions"]}'
                    )

                with col2:

                    st.metric(
                        "Percentage",
                        f"{percentage:.1f}%"
                    )

                with col3:

                    st.metric(
                        "Date",
                        attempt["created_at"].strftime(
                            "%d %b %Y"
                        )
                    )

                st.divider()

    except Exception:

        st.error(
            "Unable to load your quiz history right now."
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
        "Generate Flashcards →",
        use_container_width=True
    ):

        st.switch_page(
            "pages/flashcards.py"
        )


show_footer()