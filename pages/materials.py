import streamlit as st
import os
import logging
import psycopg
import hashlib

from google import genai
from datetime import datetime
from pypdf import PdfReader
from pathlib import Path
from pypdf.errors import PdfReadError

from utils.chunking import chunk_text
from database.chunks import create_chunk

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
# LOGGING
# =========================================================

logger = logging.getLogger(__name__)


# =========================================================
# GEMINI CLIENT
# =========================================================

client = genai.Client()


# =========================================================
# PAGE SETTINGS
# =========================================================

st.set_page_config(
    page_title="Study Materials | Mentorise.ai",
    page_icon="assets/logoo.png",
    layout="wide",
)

require_authentication()
show_navigation()


# =========================================================
# STORAGE
# =========================================================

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

    return get_user_materials(
        user_id
    )


def delete_material(
    material_id: int,
):

    user_id = get_current_user_id()

    if user_id is None:
        return

    material = get_material(
        material_id,
        user_id,
    )

    if not material:
        return

    file_path = material.get(
        "file_path"
    )

    if file_path:

        file_path = Path(
            file_path
        )

        if file_path.exists():

            file_path.unlink()

    delete_material_from_db(
        material_id,
        user_id,
    )

    if (
        st.session_state.get(
            "selected_material_id"
        )
        == material_id
    ):

        st.session_state.pop(
            "selected_material_id",
            None,
        )


# =========================================================
# HEADER
# =========================================================

st.title(
    "Study Materials"
)

st.caption(
    "Upload, organize, and access your study material in one place."
)

st.divider()


# =========================================================
# UPLOAD
# =========================================================

st.header(
    "Upload Study Material"
)


pdf = st.file_uploader(
    "Choose a PDF",
    type=["pdf"],
    help=(
        "Upload notes, textbooks, lecture slides, "
        "or other study material."
    ),
)


MAX_PDF_SIZE = 20 * 1024 * 1024  # 20 MB


if pdf:

    # =====================================================
    # CHECK FILE SIZE
    # =====================================================

    if pdf.size > MAX_PDF_SIZE:

        st.error(
            "This PDF is too large. "
            "Please upload a file smaller than 20 MB."
        )

        st.stop()


    # =====================================================
    # GET PDF BYTES
    # =====================================================

    pdf_bytes = pdf.getvalue()


    # =====================================================
    # GENERATE FILE HASH
    # =====================================================

    file_hash = hashlib.sha256(
        pdf_bytes
    ).hexdigest()


    # =====================================================
    # LOAD USER MATERIALS
    # =====================================================

    materials = load_materials()


    # =====================================================
    # CHECK DUPLICATE PDF
    # =====================================================

    existing_material = next(
        (
            item
            for item in materials
            if item.get("file_hash")
            == file_hash
        ),
        None,
    )


    if existing_material:

        st.info(
            "This PDF has already been uploaded."
        )

        st.stop()


    # =====================================================
    # EXTRACT PDF TEXT
    # =====================================================

    try:

        reader = PdfReader(
            pdf
        )

        text = ""

        for page in reader.pages:

            text += (
                page.extract_text()
                or ""
            )


    except PdfReadError:

        st.error(
            "This PDF could not be read. "
            "Please try another PDF file."
        )

        st.stop()


    # =====================================================
    # CHECK EXTRACTED TEXT
    # =====================================================

    if not text.strip():

        st.warning(
            "I couldn't extract readable text from this PDF."
        )

        st.stop()


    # =====================================================
    # PROCESS MATERIAL
    # =====================================================

    material_id = None
    file_path = None
    user_id = get_current_user_id()


    if user_id is None:

        st.error(
            "Your session has expired. "
            "Please log in again."
        )

        st.stop()


    try:

        # =================================================
        # CREATE UNIQUE FILE NAME
        # =================================================

        upload_id = (
            datetime.now()
            .strftime(
                "%Y%m%d%H%M%S%f"
            )
        )

        original_name = Path(
            pdf.name
        ).name

        safe_name = f"{upload_id}.pdf"

        file_path = (
            MATERIALS_DIR
            / safe_name
        )


        # =================================================
        # SAVE PDF
        # =================================================

        with open(
            file_path,
            "wb",
        ) as file:

            file.write(
                pdf_bytes
            )


        # =================================================
        # CREATE MATERIAL DATA
        # =================================================

        material = {

            "name": os.path.splitext(
                original_name
            )[0],

            "original_name": original_name,

            "file_path": str(
                file_path
            ),

            "pages": len(
                reader.pages
            ),

            "characters": len(
                text
            ),

            "text": text,

            "uploaded_at": (
                datetime.now()
                .strftime(
                    "%Y-%m-%d %H:%M"
                )
            ),

            "file_hash": file_hash,
        }


        # =================================================
        # SAVE MATERIAL TO DATABASE
        # =================================================

        material_id = create_material(

            user_id=user_id,

            title=material["name"],

            original_filename=(
                material["original_name"]
            ),

            stored_file_path=(
                material["file_path"]
            ),

            extracted_text=(
                material["text"]
            ),

            page_count=(
                material["pages"]
            ),

            character_count=(
                material["characters"]
            ),

            file_hash=file_hash,
        )


        # =================================================
        # CREATE TEXT CHUNKS
        # =================================================

        chunks = chunk_text(
            material["text"]
        )


        print(
            f"Generated {len(chunks)} chunks "
            f"for material {material_id}"
        )


        # =================================================
        # CREATE EMBEDDINGS
        # =================================================

        for chunk_index, chunk in enumerate(
            chunks
        ):

            embedding_response = (
                client.models.embed_content(

                    model="gemini-embedding-001",

                    contents=chunk,

                    config={
                        "output_dimensionality": 768,
                    },
                )
            )


            embedding = (
                embedding_response
                .embeddings[0]
                .values
            )


            create_chunk(

                material_id=material_id,

                chunk_index=chunk_index,

                content=chunk,

                embedding=embedding,
            )


        print(
            f"Saved {len(chunks)} chunks "
            f"with embeddings "
            f"for material {material_id}"
        )


        # =================================================
        # SUCCESS
        # =================================================

        st.success(
            f"{original_name} saved successfully."
        )


        st.session_state[
            "selected_material_id"
        ] = material_id


    except OSError:

        logger.exception(
            "Unable to save uploaded PDF."
        )

        # Clean up PDF
        if file_path is not None:

            try:

                file_path = Path(
                    file_path
                )

                if file_path.exists():

                    file_path.unlink()

            except Exception:

                logger.exception(
                    "Failed to clean up uploaded PDF."
                )


        st.error(
            "The PDF could not be saved. "
            "Please try again."
        )


    except psycopg.Error:

        logger.exception(
            "Unable to save material to the database."
        )


        # Clean up database material
        if material_id is not None:

            try:

                delete_material_from_db(
                    material_id,
                    user_id,
                )

            except Exception:

                logger.exception(
                    "Failed to clean up material "
                    f"{material_id} after database failure."
                )


        # Clean up PDF
        if file_path is not None:

            try:

                file_path = Path(
                    file_path
                )

                if file_path.exists():

                    file_path.unlink()

            except Exception:

                logger.exception(
                    "Failed to clean up uploaded PDF."
                )


        st.error(
            "The material could not be saved right now. "
            "Please try again."
        )


    except Exception:

        logger.exception(
            "Unexpected error while processing uploaded PDF."
        )


        # =================================================
        # CLEAN UP DATABASE
        # =================================================

        if material_id is not None:

            try:

                delete_material_from_db(
                    material_id,
                    user_id,
                )

            except Exception:

                logger.exception(
                    "Failed to clean up material "
                    f"{material_id} after upload failure."
                )


        # =================================================
        # CLEAN UP PDF
        # =================================================

        if file_path is not None:

            try:

                file_path = Path(
                    file_path
                )

                if file_path.exists():

                    file_path.unlink()

            except Exception:

                logger.exception(
                    "Failed to clean up uploaded PDF."
                )


        # =================================================
        # USER-FACING ERROR
        # =================================================

        st.error(
            "Something went wrong while processing "
            "the PDF. Please try again."
        )


# =========================================================
# MATERIAL LIST
# =========================================================

st.write("")
st.divider()
st.write("")

st.header(
    "My Materials"
)


materials = load_materials()


if not materials:

    st.info(
        "No study materials yet. "
        "Upload a PDF above to get started."
    )


else:

    selected_id = st.session_state.get("selected_material_id")

    for material in reversed(materials):

        is_selected = (material["id"] == selected_id)

        with st.container(border=True):

            col1, col2, col3 = st.columns([4, 1.2, 1.2])

            with col1:
                if is_selected:
                    st.markdown(
                        f"### {material['name']} <span style='background: rgba(37, 99, 235, 0.12); color: #60A5FA; border: 1px solid rgba(59, 130, 246, 0.25); font-weight: 700; font-size: 0.7rem; padding: 2px 10px; border-radius: 12px; margin-left: 8px;'>ACTIVE FOCUS</span>",
                        unsafe_allow_html=True
                    )
                else:
                    st.subheader(material["name"])

                st.caption(
                    f"{material['pages']} pages • {material['uploaded_at']}"
                )

            with col2:
                btn_type = "primary" if is_selected else "secondary"
                btn_label = "Active Material" if is_selected else "Select for Study"
                if st.button(
                    btn_label,
                    key=f"study_{material['id']}",
                    use_container_width=True,
                    type=btn_type,
                ):
                    st.session_state["selected_material_id"] = material["id"]
                    st.rerun()

            with col3:
                if st.button(
                    "Delete",
                    key=f"delete_{material['id']}",
                    use_container_width=True,
                ):
                    delete_material(material["id"])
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
            if item["id"]
            == selected_id
        ),
        None,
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


        col1, col2, col3, col4 = st.columns(
            4
        )


        with col1:

            if st.button(
                "Summarize",
                use_container_width=True,
            ):

                st.switch_page(
                    "pages/summary.py"
                )


        with col2:

            if st.button(
                "Ask AI Tutor",
                use_container_width=True,
            ):

                st.switch_page(
                    "pages/tutor.py"
                )


        with col3:

            if st.button(
                "Generate Quiz",
                use_container_width=True,
            ):

                st.switch_page(
                    "pages/quizzes.py"
                )


        with col4:

            if st.button(
                "Flashcards",
                use_container_width=True,
            ):

                st.switch_page(
                    "pages/flashcards.py"
                )


# =========================================================
# NAVIGATION
# =========================================================

if st.button(
    "← Back to Dashboard"
):

    st.switch_page(
        "app.py"
    )


show_footer()
 