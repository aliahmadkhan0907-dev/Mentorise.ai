import streamlit as st
from components.navigation import show_navigation
from pypdf import PdfReader


# =========================================================
# PAGE SETTINGS
# =========================================================

st.set_page_config(
    page_title="Study Materials | Mentorise.ai",
    page_icon="assets/logoo.png",
    layout="wide"
)
show_navigation()

# =========================================================
# HEADER
# =========================================================

st.title("Study Materials")
st.caption(
    "Upload your material and turn it into an interactive learning resource."
)

st.divider()


# =========================================================
# UPLOAD
# =========================================================

st.header("Upload your study material")

pdf = st.file_uploader(
    "Choose a PDF",
    type=["pdf"],
    help="Upload notes, textbooks, lecture slides, or other study material."
)


# =========================================================
# PDF PROCESSING
# =========================================================

if pdf:

    st.session_state["pdf_name"] = pdf.name

    st.success(f"{pdf.name} uploaded successfully.")

    reader = PdfReader(pdf)

    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

        st.session_state["pdf_text"] = text
    st.session_state["pdf_pages"] = len(reader.pages)

    if text.strip():

        st.success("Your PDF has been processed successfully.")

        st.divider()

        st.header("Your Material")

        st.write(
            f"**Pages:** {len(reader.pages)}"
        )

        st.write(
            f"**Characters extracted:** {len(text):,}"
        )

        st.divider()

        st.subheader("What would you like to do?")

        col1, col2, col3 = st.columns(3)

        with col1:

            if st.button(
                "Summarize",
                use_container_width=True
            ):
                st.switch_page("pages/summary.py")

        with col2:

            if st.button(
                "Ask AI Tutor",
                use_container_width=True
            ):
                st.switch_page("pages/tutor.py")

        with col3:

            if st.button(
                "Generate Quiz",
                use_container_width=True
            ):
                st.switch_page("pages/quizzes.py")

    else:

        st.warning(
            "I couldn't extract readable text from this PDF."
        )

else:

    st.info(
        "Upload a PDF above to get started."
    )


# =========================================================
# BACK TO DASHBOARD
# =========================================================

st.divider()

if st.button("← Back to Dashboard"):
    st.switch_page("pages/dashboard.py")