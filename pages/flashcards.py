import streamlit as st
import json
import os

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
    page_title="Flashcards | Mentorise.ai",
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


# =========================================================
# HEADER
# =========================================================

st.title("Flashcards")

st.caption(
    "Turn your study material into quick, interactive flashcards."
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
# FLASHCARD SETTINGS
# =========================================================

st.subheader(
    "Flashcard Settings"
)

number_of_cards = st.selectbox(
    "Number of flashcards",
    [5, 10, 15, 20]
)

difficulty = st.selectbox(
    "Difficulty",
    [
        "Easy",
        "Medium",
        "Hard"
    ]
)


# =========================================================
# GENERATE FLASHCARDS
# =========================================================

if st.button(
    "Generate Flashcards",
    type="primary"
):

    with st.spinner(
        "Mentorise is creating your flashcards..."
    ):

        prompt = f"""
You are Mentorise.ai, an AI learning assistant.

Create a set of study flashcards using ONLY
the selected study material below.

Requirements:

- Number of flashcards: {number_of_cards}
- Difficulty: {difficulty}
- Each flashcard must contain one clear question
  and one accurate answer.
- Focus on important concepts, definitions,
  facts, formulas, and key ideas.
- Avoid duplicate or nearly identical questions.
- Keep answers concise but useful.
- Do not invent information.
- Return ONLY valid JSON.
- Do not use markdown code fences.

Use exactly this JSON structure:

[
  {{
    "question": "Question text",
    "answer": "Answer text"
  }}
]

SELECTED STUDY MATERIAL:

{selected_material["text"]}
"""

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=prompt
            )

            raw_flashcards = response.text.strip()


            # =================================================
            # REMOVE ACCIDENTAL MARKDOWN FENCES
            # =================================================

            if raw_flashcards.startswith("```"):

                raw_flashcards = raw_flashcards.replace(
                    "```json",
                    ""
                )

                raw_flashcards = raw_flashcards.replace(
                    "```",
                    ""
                )

                raw_flashcards = raw_flashcards.strip()


            # =================================================
            # PARSE FLASHCARDS
            # =================================================

            flashcards = json.loads(
                raw_flashcards
            )


            # =================================================
            # VALIDATE BASIC STRUCTURE
            # =================================================

            if not isinstance(
                flashcards,
                list
            ) or not flashcards:

                raise ValueError(
                    "Invalid flashcard format."
                )


            for card in flashcards:

                if (
                    "question" not in card
                    or "answer" not in card
                ):

                    raise ValueError(
                        "Invalid flashcard structure."
                    )


            # =================================================
            # STORE FLASHCARDS IN SESSION
            # =================================================

            st.session_state[
                "flashcards"
            ] = flashcards

            st.session_state[
                "flashcard_material_id"
            ] = selected_material["id"]

            st.session_state[
                "flashcard_difficulty"
            ] = difficulty

            st.session_state[
                "flashcard_index"
            ] = 0

            st.session_state[
                "flashcard_revealed"
            ] = False


        except json.JSONDecodeError:

            st.error(
                "The AI returned an unexpected flashcard format. "
                "Please try generating the flashcards again."
            )


        except Exception as e:

            st.error(
                "Something went wrong while generating flashcards."
            )

            st.code(
                str(e)
            )


# =========================================================
# DISPLAY FLASHCARDS
# =========================================================

if (
    "flashcards" in st.session_state
    and
    st.session_state.get(
        "flashcard_material_id"
    ) == selected_material["id"]
):

    flashcards = st.session_state[
        "flashcards"
    ]

    index = st.session_state.get(
        "flashcard_index",
        0
    )

    revealed = st.session_state.get(
        "flashcard_revealed",
        False
    )

    st.divider()

    st.header(
        "Your Flashcards"
    )


    # =====================================================
    # PROGRESS
    # =====================================================

    progress = (
        index + 1
    ) / len(flashcards)

    st.progress(
        progress
    )

    st.caption(
        f"Card {index + 1} of {len(flashcards)}"
    )

    st.write("")


    # =====================================================
    # FLASHCARD
    # =====================================================

    card = flashcards[index]


    if not revealed:

        st.subheader(
            "Question"
        )

        st.info(
            card["question"]
        )

        st.write("")

        if st.button(
            "Reveal Answer",
            key="flashcard_reveal",
            type="primary",
            use_container_width=True
        ):

            st.session_state[
                "flashcard_revealed"
            ] = True

            st.rerun()


    else:

        st.subheader(
            "Answer"
        )

        st.success(
            card["answer"]
        )


    # =====================================================
    # CARD NAVIGATION
    # =====================================================

    st.write("")

    col1, col2, col3 = st.columns(
        [1, 2, 1]
    )


    with col1:

        if st.button(
            "← Previous",
            use_container_width=True,
            disabled=index == 0
        ):

            st.session_state[
                "flashcard_index"
            ] -= 1

            st.session_state[
                "flashcard_revealed"
            ] = False

            st.rerun()


    with col2:

        if st.button(
            "Reset Cards",
            key="flashcard_reset",
            use_container_width=True
        ):

            st.session_state[
                "flashcard_index"
            ] = 0

            st.session_state[
                "flashcard_revealed"
            ] = False

            st.rerun()


    with col3:

        if st.button(
            "Next →",
            use_container_width=True,
            disabled=index == len(flashcards) - 1
        ):

            st.session_state[
                "flashcard_index"
            ] += 1

            st.session_state[
                "flashcard_revealed"
            ] = False

            st.rerun()


    # =====================================================
    # COMPLETION
    # =====================================================

    if (
        index == len(flashcards) - 1
        and revealed
    ):

        st.success(
            "🎉 You've reached the end of your flashcards!"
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
        "Generate a Quiz →",
        use_container_width=True
    ):

        st.switch_page(
            "pages/quizzes.py"
        )


# =========================================================
# FOOTER
# =========================================================

show_footer()