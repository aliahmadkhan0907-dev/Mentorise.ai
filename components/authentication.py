"""Streamlit authentication UI and session-state helpers."""

from __future__ import annotations

import streamlit as st

from auth.service import (
    AuthenticationServiceError,
    DuplicateEmailError,
    InvalidCredentialsError,
    SignupValidationError,
    authenticate_user,
    create_user,
)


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

    st.title(
        "Sign in required"
    )

    st.info(
        "Please sign in to access your private "
        "Mentorise workspace."
    )

    if st.button(
        "Go to Login",
        type="primary",
    ):

        st.switch_page(
            "app.py"
        )

    st.stop()


def show_authentication_page() -> None:
    """Render simple login and signup forms for unauthenticated visitors."""

    st.title(
        "Welcome to Mentorise.ai"
    )

    st.caption(
        "Sign in to access your private learning workspace."
    )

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

        with st.form(
            "login_form"
        ):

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

        with st.form(
            "signup_form"
        ):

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
 