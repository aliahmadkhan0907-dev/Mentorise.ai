import streamlit as st
import os
from datetime import datetime
from pypdf import PdfReader

from components.navigation import show_navigation
from components.footer import show_footer
from components.authentication import (
    require_authentication,
    get_current_user_id,
)

from database.materials import (
    create_material,
    get_user_materials,
    get_material,
    delete_material as delete_material_from_db,
)

# =========================================================
# PAGE SETTINGS
# =========================================================

st.set_page_config(
    page_title="Study Materials | Mentorise.ai",
    page_icon="assets/logoo.png",
    layout="wide"
)

require_authentication()
show_navigation()


# =========================================================
# STORAGE
# =========================================================

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
MATERIALS_DIR = DATA_DIR / "materials"

DATA_DIR.mkdir(exist_ok=True)
MATERIALS_DIR.mkdir(exist_ok=True)

# =========================================================
# HELPERS
# =========================================================


def load_materials():

    user_id = get_current_user_id()

    if user_id is None:
        return []

    return get_user_materials(user_id)


def delete_material(material_id):

    user_id = get_current_user_id()

    if user_id is None:
        return

    material = get_material(
        material_id,
        user_id,
    )

    if not material:
        return

    file_path = material.get("file_path")

    if file_path:
        file_path = Path(file_path)

        if file_path.exists():
            file_path.unlink()

    delete_material_from_db(
        material_id,
        user_id,
    )

    if st.session_state.get("selected_material_id") == material_id:

        st.session_state.pop(
            "selected_material_id",
            None
        )

# =========================================================
# HEADER
# =========================================================

st.title("Study Materials")

st.caption(
    "Upload, organize, and access your study material in one place."
)

st.divider()


# =========================================================
# UPLOAD
# =========================================================

st.header("Upload Study Material")

pdf = st.file_uploader(
    "Choose a PDF",
    type=["pdf"],
    help="Upload notes, textbooks, lecture slides, or other study material."
)


if pdf:

    materials = load_materials()

    existing_material = next(
        (
            item
            for item in materials
            if item["original_name"] == pdf.name
        ),
        None
    )

    if existing_material:

        st.info(
            "This material is already saved."
        )

    else:

        try:

            reader = PdfReader(pdf)

            text = ""

            for page in reader.pages:

                text += page.extract_text() or ""

                if not text.strip():

                   st.warning(
                    "I couldn't extract readable text from this PDF."
                )

            else:

                upload_id = (
                    datetime.now()
                    .strftime("%Y%m%d%H%M%S%f")
                )

                safe_name = (
                    f"{upload_id}_{pdf.name}"
                    .replace("/", "_")
                    .replace("\\", "_")
                )

                file_path = MATERIALS_DIR / safe_name

                with open(
                    file_path,
                    "wb"
                ) as file:

                    file.write(
                        pdf.getbuffer()
                    )

                material = {

                    "name": os.path.splitext(
                        pdf.name
                    )[0],

                    "original_name": pdf.name,

                    "file_path": str(file_path),

                    "pages": len(reader.pages),

                    "characters": len(text),

                    "text": text,

                    "uploaded_at": datetime.now().strftime(
                        "%Y-%m-%d %H:%M"
                    )
                }

                user_id = get_current_user_id()

                if user_id is None:

                    st.error(
                        "Your session has expired. Please log in again."
                    )

                    st.stop()

                material_id = create_material(
                    user_id=user_id,
                    title=material["name"],
                    original_filename=material["original_name"],
                    stored_file_path=material["file_path"],
                    extracted_text=material["text"],
                    page_count=material["pages"],
                    character_count=material["characters"],
                )

                st.success(
                    f"{pdf.name} saved successfully."
                )

                st.session_state[
                    "selected_material_id"
                ] = material_id

        except Exception as error:

            st.error(
                f"Something went wrong while processing the PDF: {error}"
            )

# =========================================================
# MATERIAL LIST
# =========================================================

st.write("")
st.divider()
st.write("")

st.header("My Materials")

materials = load_materials()


if not materials:

    st.info(
        "No study materials yet. Upload a PDF above to get started."
    )

else:

    for material in reversed(materials):

        with st.container(border=True):

            col1, col2, col3 = st.columns(
                [4, 1.2, 1.2]
            )

            with col1:

                st.subheader(
                    material["name"]
                )

                st.caption(
                    f'{material["pages"]} pages • '
                    f'{material["uploaded_at"]}'
                )

            with col2:

                if st.button(
                    "Study",
                    key=f"study_{material['id']}",
                    use_container_width=True
                ):

                    st.session_state[
                        "selected_material_id"
                    ] = material["id"]

                    st.rerun()

            with col3:

                if st.button(
                    "Delete",
                    key=f"delete_{material['id']}",
                    use_container_width=True
                ):

                    delete_material(
                        material["id"]
                    )

                    st.rerun()


# =========================================================
# SELECTED MATERIAL
# =========================================================

selected_id = st.session_state.get(
    "selected_material_id"
)


if selected_id:

    selected_material = next(
        (
            item
            for item in materials
            if item["id"] == selected_id
        ),
        None
    )

    if selected_material:

        st.write("")
        st.divider()
        st.write("")

        st.header(
            selected_material["name"]
        )

        st.caption(
            f'{selected_material["pages"]} pages • '
            f'{selected_material["characters"]:,} characters'
        )

        st.write(
            "What would you like to do with this material?"
        )

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            if st.button(
                "Summarize",
                use_container_width=True
            ):

                st.switch_page(
                    "pages/summary.py"
                )

        with col2:

            if st.button(
                "Ask AI Tutor",
                use_container_width=True
            ):

                st.switch_page(
                    "pages/tutor.py"
                )

        with col3:

            if st.button(
                "Generate Quiz",
                use_container_width=True
            ):

                st.switch_page(
                    "pages/quizzes.py"
                )

        with col4:

            if st.button(
                "Flashcards",
                use_container_width=True
            ):

                st.switch_page(
                    "pages/flashcards.py"
                )


if st.button("← Back to Dashboard"):
    st.switch_page("app.py")


show_footer()
