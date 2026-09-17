"""Streamlit authentication UI and session-state helpers (Blank-Canvas Redesign)."""

from __future__ import annotations

import os
import streamlit as st

from auth.service import (
    AuthenticationServiceError,
    DuplicateEmailError,
    InvalidCredentialsError,
    SignupValidationError,
    authenticate_user,
    create_user,
)
from components.theme import apply_theme


AUTH_SESSION_KEYS = ("user_id", "user_display_name")


def is_authenticated() -> bool:
    """Return whether this Streamlit session has a valid user identity."""

    return isinstance(st.session_state.get("user_id"), int)


def get_current_user_id() -> int | None:
    """Return the database user ID for the current session, if signed in."""

    user_id = st.session_state.get("user_id")

    return user_id if isinstance(user_id, int) else None


def get_current_user_name() -> str:
    """Return the display name saved for the current session."""

    return str(
        st.session_state.get(
            "user_display_name",
            "",
        )
    )


def start_authenticated_session(
    user_id: int,
    display_name: str,
) -> None:
    """Save only the minimum account information needed by the UI."""

    st.session_state["user_id"] = user_id

    st.session_state[
        "user_display_name"
    ] = display_name


def logout_user() -> None:
    """Remove authentication data without deleting any database record."""

    for key in AUTH_SESSION_KEYS:

        st.session_state.pop(
            key,
            None,
        )


def require_authentication() -> None:
    """Stop a private page unless the current Streamlit session is signed in."""

    if is_authenticated():
        return

    apply_theme()

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        with st.container(border=True, key="require_auth"):
            st.title("Sign in required")
            st.info("Please sign in to access your private Mentorise workspace.")

            if st.button("Go to Login", type="primary", use_container_width=True):
                st.switch_page("app.py")

    st.stop()


def show_authentication_page() -> None:
    """Render simple login and signup forms for unauthenticated visitors."""

    apply_theme()

    st.write("")
    st.write("")

    col1, col2, col3 = st.columns([1, 2.2, 1])

    with col2:
        with st.container(border=True, key="auth_card"):

            if os.path.exists("assets/wordmark.png"):
                st.markdown("<div style='margin-bottom: 0.75Srem;'>", unsafe_allow_html=True)
                st.image("assets/wordmark.png", width=250)
                st.markdown("</div>", unsafe_allow_html=True)

            st.markdown(
                """
                <div style="text-align: center; margin-bottom: 0.8rem;">
                    <h1 style="
                        font-size: 2.2rem;
                        font-weight: 800;
                        letter-spacing: -0.03em;
                        line-height: 1.15;
                        color: #F8FAFC;
                        margin: 0;
                    ">
                        Mastery Starts Here
                    </h1>
                    <p style="
                        font-size: 0.9rem;
                        font-weight: 700;
                        line-height: 1.5;
                        color: #92968F;
                        margin: 0.65rem auto 0;
                        max-width: 420px;
                    ">
                        Sign in to enter your intelligent study workspace and personalized AI tools.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.write("")
            login_tab, signup_tab = st.tabs(
                [
                    "Login",
                    "Create account",
                ]
            )

            # =====================================================
            # LOGIN
            # =====================================================

            with login_tab:

                with st.form("login_form"):

                    email = st.text_input(
                        "Email",
                        autocomplete="email",
                    )

                    password = st.text_input(
                        "Password",
                        type="password",
                        autocomplete="current-password",
                    )

                    submitted = st.form_submit_button(
                        "Login",
                        type="primary",
                        use_container_width=True,
                    )

                if submitted:

                    try:

                        user = authenticate_user(
                            email,
                            password,
                        )

                    except InvalidCredentialsError:

                        st.error(
                            "Email or password is incorrect."
                        )

                    except AuthenticationServiceError:

                        st.error(
                            "Login is temporarily unavailable. "
                            "Please try again."
                        )

                    else:

                        start_authenticated_session(
                            user.id,
                            user.display_name,
                        )

                        st.rerun()

            # =====================================================
            # SIGNUP
            # =====================================================

            with signup_tab:

                with st.form("signup_form"):

                    display_name = st.text_input(
                        "Name",
                        autocomplete="name",
                    )

                    email = st.text_input(
                        "Email",
                        autocomplete="email",
                    )

                    password = st.text_input(
                        "Password",
                        type="password",
                        autocomplete="new-password",
                        help="Use at least 12 characters.",
                    )

                    password_confirmation = st.text_input(
                        "Confirm password",
                        type="password",
                        autocomplete="new-password",
                    )

                    submitted = st.form_submit_button(
                        "Create account",
                        type="primary",
                        use_container_width=True,
                    )

                if submitted:

                    try:

                        create_user(
                            display_name,
                            email,
                            password,
                            password_confirmation,
                        )

                    except SignupValidationError as error:

                        st.error(
                            str(error)
                        )

                    except DuplicateEmailError:

                        st.error(
                            "An account with this email already exists."
                        )

                    except AuthenticationServiceError:

                        st.error(
                            "The account could not be created right now. "
                            "Please try again."
                        )

                    else:

                        st.success(
                            "Account created. "
                            "You can now sign in from the Login tab."
                        )