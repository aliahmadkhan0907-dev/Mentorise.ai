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
    page_title="AI Tutor | Mentorise.ai",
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

CONVERSATIONS_DIR = os.path.join(
    DATA_DIR,
    "conversations"
)

os.makedirs(
    CONVERSATIONS_DIR,
    exist_ok=True
)


# =========================================================
# MATERIAL HELPERS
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
# CONVERSATION HELPERS
# =========================================================

def get_conversation_file(material_id):

    return os.path.join(
        CONVERSATIONS_DIR,
        f"{material_id}.json"
    )


def load_conversation(material_id):

    file_path = get_conversation_file(
        material_id
    )

    if not os.path.exists(file_path):
        return []

    try:

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except (json.JSONDecodeError, OSError):

        return []


def save_conversation(
    material_id,
    conversation
):

    file_path = get_conversation_file(
        material_id
    )

    with open(
        file_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            conversation,
            file,
            indent=4,
            ensure_ascii=False
        )


def delete_conversation(
    material_id
):

    file_path = get_conversation_file(
        material_id
    )

    if os.path.exists(file_path):

        os.remove(
            file_path
        )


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
# GET MATERIAL
# =========================================================

materials = load_materials()

selected_id = st.session_state.get(
    "selected_material_id"
)


# If nothing is selected, use the latest material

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
# LOAD CONVERSATION
# =========================================================

chat_key = (
    f"tutor_chat_{selected_material['id']}"
)


if chat_key not in st.session_state:

    st.session_state[chat_key] = load_conversation(
        selected_material["id"]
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
                    selected_material["id"],
                    conversation
                )

            except Exception as e:

                # Remove the unanswered question
                conversation.pop()

                st.error(
                    "Something went wrong while asking the AI Tutor."
                )

                st.code(
                    str(e)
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
            selected_material["id"]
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
