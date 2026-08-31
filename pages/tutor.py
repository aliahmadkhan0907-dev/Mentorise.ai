import streamlit as st
import os
import time
import logging
logger = logging.getLogger(__name__)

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
from database.usage import (
    get_tutor_questions_today,
    increment_tutor_questions,
)

from database.search import search_similar_chunks
from utils.rag import build_rag_prompt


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

with st.container(border=True):
    st.caption("CURRENT STUDY MATERIAL")
    st.subheader(selected_material["name"])
    st.caption(
        f'{selected_material["pages"]} pages • '
        f'{selected_material["characters"]:,} characters'
    )

st.write("")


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

    # =====================================================
    # CHECK DAILY TUTOR LIMIT
    # =====================================================

    tutor_questions_today = get_tutor_questions_today(
        user_id=user_id,
    )

    TUTOR_DAILY_LIMIT = 50

    if tutor_questions_today >= TUTOR_DAILY_LIMIT:

        st.warning(
            "You have reached your daily AI Tutor limit "
            "of 50 questions. Please try again tomorrow."
        )

        st.stop()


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

            try:

                # =====================================================
                # CREATE QUESTION EMBEDDING
                # =====================================================

                embedding_response = (
                    client.models.embed_content(
                        model="gemini-embedding-001",
                        contents=question,
                        config={
                            "output_dimensionality": 768,
                        },
                    )
                )

                query_embedding = (
                    embedding_response
                    .embeddings[0]
                    .values
                )


                # =====================================================
                # SEARCH RELEVANT CHUNKS
                # =====================================================

                search_results = search_similar_chunks(
                    user_id=user_id,
                    material_id=selected_material["id"],
                    query_embedding=query_embedding,
                    limit=5,
                )

                # =====================================================
                # BUILD RAG PROMPT
                # =====================================================

                prompt = build_rag_prompt(
                    question=question,
                    search_results=search_results,
                )

                prompt += f"""

PREVIOUS CONVERSATION:

{previous_conversation}

IMPORTANT:

Use previous conversation only to understand
follow-up questions and context.

The retrieved study material is the authoritative
source for factual answers.

Do not use information from previous conversation
as a replacement for information missing from the
study material.
"""


                # =====================================================
                # GENERATE ANSWER WITH RETRY
                # =====================================================

                response = None

                for attempt in range(3):

                    try:

                        response = client.models.generate_content(
                            model="gemini-3.6-flash",
                            contents=prompt,
                        )

                        break

                    except Exception as error:

                        logger.warning(
                            f"Gemini request failed "
                            f"(attempt {attempt + 1}/3): {error}"
                        )

                        if attempt < 2:

                            time.sleep(2)

                        else:

                            raise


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
                increment_tutor_questions(
                user_id=user_id,
                )

                save_conversation(
                    user_id=user_id,
                    material_id=selected_material["id"],
                    messages=conversation,
                )

            except Exception as error:

                logger.exception(
                    "Error while generating AI Tutor response."
                )

                conversation.pop()

                error_message = str(error)

                if "503" in error_message:

                    st.error(
                        "The AI Tutor is temporarily busy. "
                        "Please try again in a moment."
                    )

                else:

                    st.error(
                        "Something went wrong while asking "
                        "the AI Tutor. Please try again."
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
 