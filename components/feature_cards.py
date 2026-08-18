import streamlit as st


def show_feature_cards():

    # =========================================================
    # SECTION HEADING
    # =========================================================

    st.write("")
    st.write("")
    st.write("")

    left, center, right = st.columns(
        [1, 2, 1]
    )

    with center:

        st.caption("HOW IT WORKS")

        st.markdown(
            "## Everything starts with your material."
        )

        st.write(
            "Upload what you're studying and let Mentorise "
            "transform it into a clearer, more interactive "
            "learning experience."
        )

    st.write("")
    st.write("")

    # =========================================================
    # FEATURE CARDS
    # =========================================================

    card1, card2, card3 = st.columns(
        3,
        gap="large"
    )

    with card1:

        with st.container(border=True):

            st.caption("01")

            st.subheader("Upload")

            st.write(
                "Bring your study material into Mentorise "
                "and keep everything in one place."
            )

    with card2:

        with st.container(border=True):

            st.caption("02")

            st.subheader("Understand")

            st.write(
                "Turn complex material into clear summaries "
                "and explanations with AI."
            )

    with card3:

        with st.container(border=True):

            st.caption("03")

            st.subheader("Master")

            st.write(
                "Test what you've learned and strengthen "
                "your understanding through practice."
            )

    st.write("")
    st.write("")

