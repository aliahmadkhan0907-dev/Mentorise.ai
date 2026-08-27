import streamlit as st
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
from database.conversations import (
    get_conversation,
    save_conversation,
    delete_conversation,
)


# =========================================================
# PAGE SETTINGS
# =========================================================

st.set_page_config(
    page_title="AI Tutor | Mentorise.ai",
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

st.title("AI Tutor")

st.caption(
    "Ask questions and learn from your own study material."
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
# LOAD CONVERSATION
# =========================================================

chat_key = (
    f"tutor_chat_{selected_material['id']}"
)

if chat_key not in st.session_state:

    st.session_state[chat_key] = get_conversation(
        user_id=user_id,
        material_id=selected_material["id"],
    )


# =========================================================
# DISPLAY CONVERSATION
# =========================================================

for message in st.session_state[chat_key]:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )


# =========================================================
# QUESTION
# =========================================================

question = st.chat_input(
    "Ask something about your study material..."
)


# =========================================================
# ASK TUTOR
# =========================================================

if question:

    conversation = st.session_state[
        chat_key
    ]

    conversation.append(
        {
            "role": "user",
            "content": question
        }
    )

    with st.chat_message(
        "user"
    ):

        st.markdown(
            question
        )

    with st.chat_message(
        "assistant"
    ):

        with st.spinner(
            "Mentorise is thinking..."
        ):

            previous_conversation = ""

            for message in conversation[:-1]:

                previous_conversation += (
                    f'{message["role"].upper()}: '
                    f'{message["content"]}\n\n'
                )


            prompt = f"""
You are Mentorise.ai, an AI learning tutor.

Your job is to help the student understand the
selected study material.

IMPORTANT:

Use the provided study material as your primary
and authoritative source.

Rules:

1. Answer the student's question clearly.
2. Use simple language when possible.
3. Break complicated concepts into smaller parts.
4. Give examples when they genuinely help explain
   the concept.
5. Do not invent information that is not supported
   by the study material.
6. If the answer cannot be determined from the
   study material, clearly say that the material
   does not contain enough information.
7. Consider previous conversation when answering
   follow-up questions.
8. Be helpful and educational without being
   unnecessarily verbose.

SELECTED STUDY MATERIAL:

{selected_material["text"]}

PREVIOUS CONVERSATION:

{previous_conversation}

STUDENT'S NEW QUESTION:

{question}
"""

            try:

                response = client.models.generate_content(
                    model="gemini-3.5-flash",
                    contents=prompt
                )

                answer = response.text

                st.markdown(
                    answer
                )

                conversation.append(
                    {
                        "role": "assistant",
                        "content": answer
                    }
                )

                save_conversation(
                    user_id=user_id,
                    material_id=selected_material["id"],
                    messages=conversation,
                )

            except Exception:

                conversation.pop()

                st.error(
                    "Something went wrong while asking the AI Tutor."
                )


# =========================================================
# CLEAR CONVERSATION
# =========================================================

if st.session_state[chat_key]:

    st.divider()

    if st.button(
        "Clear Conversation"
    ):

        st.session_state[chat_key] = []

        delete_conversation(
            user_id=user_id,
            material_id=selected_material["id"],
        )

        st.rerun()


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


show_footer()