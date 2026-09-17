import streamlit as st
import os

from components.authentication import get_current_user_name, logout_user
from components.theme import apply_theme


USER_SVG_ICON = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#92968F" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 4px;"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>"""


NAV_ITEMS = [
    ("app.py", "Dashboard", "app.py", ""),
    ("pages/materials.py", "Materials", "materials.py", "materials"),
    ("pages/summary.py", "Summary", "summary.py", "summary"),
    ("pages/tutor.py", "AI Tutor", "tutor.py", "tutor"),
    ("pages/quizzes.py", "Quizzes", "quizzes.py", "quizzes"),
    ("pages/flashcards.py", "Flashcards", "flashcards.py", "flashcards"),
]


def _detect_active_page_index() -> int:
    """Detect which navigation item is currently active (1-indexed)."""
    filename = ""

    # 1. Streamlit ScriptRunContext
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        ctx = get_script_run_ctx()
        if ctx and ctx.pages_manager:
            pages = ctx.pages_manager.get_pages()
            page_info = pages.get(ctx.page_script_hash)
            if page_info and "script_path" in page_info:
                filename = os.path.basename(page_info["script_path"]).lower()
    except Exception:
        pass

    # 2. Call-stack frame inspection fallback
    if not filename:
        try:
            import sys
            frame = sys._getframe(1)
            while frame:
                base = os.path.basename(frame.f_code.co_filename).lower()
                if base in ("app.py", "materials.py", "summary.py", "tutor.py", "quizzes.py", "flashcards.py"):
                    filename = base
                    break
                frame = frame.f_back
        except Exception:
            pass

    for idx, (path, label, file_key, slug) in enumerate(NAV_ITEMS, start=1):
        if filename == file_key:
            return idx

    return 1  # Default to Dashboard


def show_navigation(active_page: str | None = None):

    # =========================================================
    # APPLY THEME
    # =========================================================

    apply_theme()

    # =========================================================
    # DETECT ACTIVE NAVIGATION ITEM
    # =========================================================

    if active_page:
        normalized = str(active_page).lower().strip()
        active_idx = 1
        for idx, (path, label, file_key, slug) in enumerate(NAV_ITEMS, start=1):
            if normalized in (path.lower(), label.lower(), file_key.lower(), slug.lower()):
                active_idx = idx
                break
    else:
        active_idx = _detect_active_page_index()

    # =========================================================
    # HEADER LAYOUT
    # =========================================================
    # Streamlit 1.61.1 always sets flex wrap=True on horizontal
    # containers and does not accept wrap= on st.container().
    # The active-indicator <style> markdown must stay outside the
    # header flex row: markdown width="auto" becomes a stretch
    # flex item, which wraps Logout onto a second line.
    # Keep the actions group width="stretch" + right-aligned so it
    # uses the remaining row after the logo instead of a nested
    # width="content" box that wraps at the parent's leftover width.
    st.markdown(
        """
        <style>
        .st-key-nav_active div[data-testid="stPageLink"] a {
            color: #C8F31D !important;
            background-color: transparent !important;
            font-weight: 600 !important;
            border: none !important;
            border-bottom: 2px solid #C8F31D !important;
            border-radius: 0 !important;
        }
        .st-key-nav_active div[data-testid="stPageLink"] a:hover {
            color: #C8F31D !important;
            background-color: rgba(200, 243, 29, 0.05) !important;
            border-bottom: 2px solid #C8F31D !important;
        }
        .st-key-header_bar [data-testid="stHorizontalBlock"],
        .st-key-header_actions [data-testid="stHorizontalBlock"] {
            flex-wrap: nowrap !important;
            overflow: visible !important;
        }
        .st-key-header_actions [data-testid="stHorizontalBlock"] > div {
            flex-shrink: 0 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(
        key="header_bar",
        horizontal=True,
        width="stretch",
        horizontal_alignment="distribute",
        vertical_alignment="center",
    ):

        # ---------------------------------------------------------
        # LOGO -- unchanged rendering, now sized to its own content
        # ---------------------------------------------------------

        with st.container(width="content"):
            if os.path.exists("assets/wordmark.png"):
                st.image("assets/wordmark.png", width=300)
            elif os.path.exists("assets/logoo.png"):
                st.image("assets/logoo.png", width=140)
            else:
                st.markdown("### **Mentorise.ai**")

        # ---------------------------------------------------------
        # NAVIGATION LINKS & LOGOUT
        # ---------------------------------------------------------

        with st.container(
            key="header_actions",
            horizontal=True,
            width="stretch",
            horizontal_alignment="right",
            vertical_alignment="center",
            gap="xxsmall",
        ):

            with st.container(
                key="main_navigation",
                horizontal=True,
                width="content",
                horizontal_alignment="right",
                vertical_alignment="center",
                gap="xxsmall"
            ):

                # Every nav item gets the SAME wrapper (a plain st.container()),
                # so all flex children of main_navigation share identical
                # DOM/layout structure. Only the active item's wrapper carries
                # the "nav_active" key -- that key is purely a CSS class hook
                # (see .st-key-nav_active above) and adds no width, margin,
                # padding, or flex behavior of its own, so it cannot shift the
                # spacing of neighboring items no matter which page is active.
                for idx, (path, label, _, _) in enumerate(NAV_ITEMS, start=1):
                    item_key = "nav_active" if idx == active_idx else None
                    with st.container(key=item_key):
                        st.page_link(path, label=label)

            user_name = get_current_user_name()
            if user_name:
                with st.container(width="content"):
                    st.markdown(
                        f"<span style='color: #92968F; font-size: 0.85rem; margin-right: 8px;'>{USER_SVG_ICON}{user_name}</span>",
                        unsafe_allow_html=True
                    )

            if st.button("Logout", key="navigation_logout"):
                logout_user()
                st.switch_page("app.py")

    st.divider()