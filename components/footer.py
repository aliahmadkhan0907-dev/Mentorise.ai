import streamlit as st


def show_footer():

    st.write("")
    st.write("")
    st.divider()

    st.markdown(
        """
        <div style="text-align: center; color: #64748B; font-size: 0.85rem; padding: 0.5rem 0;">
            Mentorise.ai &nbsp;•&nbsp; Meant to Rise. &nbsp;•&nbsp; Built by Ali Ahmad Khan
        </div>
        """,
        unsafe_allow_html=True
    )