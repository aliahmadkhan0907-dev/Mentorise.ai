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
    page_title="Quizzes | Mentorise.ai",
    page_icon="assets/logoo.png",
    layout="wide"
)

require_authentication()
show_navigation()


# =========================================================
# STORAGE
# =========================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DATA_DIR = os.path.join(
    BASE_DIR,
    "data"
)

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


# =========================================================
# HEADER
# =========================================================

st.title("Quiz Generator")

st.caption(
    "Test your understanding with questions generated "
    "from your study material."
)

st.divider()


# =========================================================
# GET SELECTED MATERIAL
# =========================================================

materials = load_materials()

selected_id = st.session_state.get(
    "selected_material_id"
)


# Use latest material if nothing is selected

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
# CURRENT MATERIAL
# =========================================================

st.subheader(
    "Current Material"
)

st.write(
    selected_material["name"]
)

st.caption(
    f'{selected_material["pages"]} pages • '
    f'{selected_material["characters"]:,} characters'
)

st.divider()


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


            # Remove accidental markdown fences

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


            quiz = json.loads(
                raw_quiz
            )


            # Basic validation

            if not isinstance(
                quiz,
                list
            ) or not quiz:

                raise ValueError(
                    "Invalid quiz format."
                )


            for question in quiz:

                if not all(
                    key in question
                    for key in [
                        "question",
                        "options",
                        "answer"
                    ]
                ):

                    raise ValueError(
                        "Quiz question is missing required fields."
                    )

                if len(
                    question["options"]
                ) != 4:

                    raise ValueError(
                        "Each question must contain exactly 4 options."
                    )


            # Store quiz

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


        except Exception as e:

            st.error(
                "Something went wrong while generating the quiz."
            )

            st.code(
                str(e)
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
        "Back to Dashboard →",
        use_container_width=True
    ):

        st.switch_page(
            "app.py"
        )

show_footer()        
