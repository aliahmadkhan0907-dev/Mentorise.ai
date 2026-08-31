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

with st.container(border=True):
    st.caption("CURRENT STUDY MATERIAL")
    st.subheader(selected_material["name"])
    st.caption(
        f'{selected_material["pages"]} pages • '
        f'{selected_material["characters"]:,} characters'
    )

st.write("")


# =========================================================
# FLASHCARD SETTINGS
# =========================================================

st.subheader(
    "Flashcard Settings"
)

col1, col2 = st.columns(2)


with col1:

    number_of_cards = st.selectbox(
        "Number of flashcards",
        [5, 10, 15, 20]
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
# FLASHCARD VALIDATION
# =========================================================

def validate_flashcards(
    flashcards,
    expected_count
):

    if not isinstance(
        flashcards,
        list
    ):

        raise ValueError(
            "Flashcards must be returned as a list."
        )


    if len(flashcards) != expected_count:

        raise ValueError(
            f"Expected {expected_count} flashcards, "
            f"but received {len(flashcards)}."
        )


    for index, card in enumerate(
        flashcards
    ):

        if not isinstance(
            card,
            dict
        ):

            raise ValueError(
                f"Flashcard {index + 1} is not a valid object."
            )


        required_fields = [
            "question",
            "answer"
        ]


        if not all(
            field in card
            for field in required_fields
        ):

            raise ValueError(
                f"Flashcard {index + 1} is missing "
                "required fields."
            )


        if not isinstance(
            card["question"],
            str
        ) or not card["question"].strip():

            raise ValueError(
                f"Flashcard {index + 1} has an invalid question."
            )


        if not isinstance(
            card["answer"],
            str
        ) or not card["answer"].strip():

            raise ValueError(
                f"Flashcard {index + 1} has an invalid answer."
            )


        if set(card.keys()) != {
            "question",
            "answer"
        }:

            raise ValueError(
                f"Flashcard {index + 1} contains unexpected fields."
            )


    questions = [
        card["question"].strip().casefold()
        for card in flashcards
    ]


    if len(questions) != len(set(questions)):

        raise ValueError(
            "Duplicate flashcard questions were detected."
        )


    return True


# =========================================================
# GENERATE FLASHCARDS
# =========================================================

if st.button(
    "Generate Flashcards",
    type="primary"
):

    prompt = f"""
You are Mentorise.ai, an AI learning assistant.

Create a set of study flashcards using ONLY
the selected study material below.

Requirements:

- Number of flashcards: {number_of_cards}
- Difficulty: {difficulty}
- Each flashcard must contain exactly one question
  and one accurate answer.
- Focus on important concepts, definitions,
  facts, formulas, and key ideas.
- Avoid duplicate or nearly identical questions.
- Keep answers concise but useful.
- Do not invent information.
- Return ONLY valid JSON.
- Do not use markdown code fences.
- Return EXACTLY {number_of_cards} flashcards.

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


    flashcards = None

    max_attempts = 2


    for attempt in range(
        max_attempts
    ):

        with st.spinner(
            "Mentorise is creating your flashcards..."
            if attempt == 0
            else "The AI response was invalid. Retrying..."
        ):

            try:

                response = client.models.generate_content(
                    model="gemini-3.5-flash",
                    contents=prompt
                )


                raw_flashcards = (
                    response.text.strip()
                    if response.text
                    else ""
                )


                # =================================================
                # REMOVE MARKDOWN FENCES
                # =================================================

                if raw_flashcards.startswith(
                    "```"
                ):

                    raw_flashcards = (
                        raw_flashcards
                        .replace(
                            "```json",
                            ""
                        )
                        .replace(
                            "```",
                            ""
                        )
                        .strip()
                    )


                # =================================================
                # PARSE JSON
                # =================================================

                parsed_flashcards = json.loads(
                    raw_flashcards
                )


                # =================================================
                # VALIDATE
                # =================================================

                validate_flashcards(
                    parsed_flashcards,
                    number_of_cards
                )


                flashcards = parsed_flashcards

                break


            except (
                json.JSONDecodeError,
                ValueError
            ) as error:

                if attempt == max_attempts - 1:

                    st.error(
                        "Mentorise could not generate a valid "
                        "flashcard set. Please try again."
                    )


            except Exception:

                if attempt == max_attempts - 1:

                    st.error(
                        "Something went wrong while generating "
                        "flashcards. Please try again."
                    )


    # =========================================================
    # STORE VALID FLASHCARDS
    # =========================================================

    if flashcards is not None:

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


    # =========================================================
    # SAFETY CHECK
    # =========================================================

    if not flashcards:

        st.warning(
            "No flashcards are available."
        )

        st.stop()


    if index >= len(flashcards):

        index = 0

        st.session_state[
            "flashcard_index"
        ] = 0

        st.session_state[
            "flashcard_revealed"
        ] = False

        revealed = False


    st.divider()

    st.header(
        "Your Flashcards"
    )


    # =========================================================
    # PROGRESS
    # =========================================================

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


    # =========================================================
    # CURRENT CARD
    # =========================================================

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


    # =========================================================
    # CARD NAVIGATION
    # =========================================================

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


    # =========================================================
    # COMPLETION
    # =========================================================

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
        "Back to Dashboard →",
        use_container_width=True
    ):

        st.switch_page(
             "app.py"
        )


# =========================================================
# FOOTER
# =========================================================

show_footer()
 