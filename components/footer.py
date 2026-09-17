import streamlit as st


def show_footer():

    st.write("")
    st.write("")

    st.markdown(
        """
        <div style="
            border-top: 1px solid #2A2D2A;
            padding: 1.75rem 0 1.25rem 0;
            text-align: center;
        ">
            <span style="
                font-family: 'Manrope', sans-serif;
                color: #92968F;
                font-size: 0.82rem;
                letter-spacing: 0.01em;
            ">
                Mentorise.ai &nbsp;&bull;&nbsp; Meant to Rise. &nbsp;&bull;&nbsp; Built by Ali Ahmad Khan
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )