import streamlit as st
from config.required_files import REQUIRED_FILES


def initialize_state():
    """Initialize application state."""

    if "uploaded_files" not in st.session_state:
        st.session_state.uploaded_files = {}


def get_uploaded_files():
    return st.session_state.uploaded_files


def get_uploaded_count():
    return len(st.session_state.uploaded_files)


def get_total_files():
    return len(REQUIRED_FILES)


def get_progress():
    total = get_total_files()

    if total == 0:
        return 0

    return get_uploaded_count() / total