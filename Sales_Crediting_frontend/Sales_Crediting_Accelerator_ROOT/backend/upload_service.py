import streamlit as st

from backend.upload_manager import (
    save_uploaded_file,
    get_file_metadata
)


def upload_file(file_id, file_config, uploaded_file):
    """
    Save uploaded file and store metadata in session state.
    """

    if uploaded_file is None:
        return

    if "uploaded_files" not in st.session_state:
        st.session_state.uploaded_files = {}

    path = save_uploaded_file(uploaded_file)
    uploaded_file.seek(0)
    meta = get_file_metadata(uploaded_file)
    

    st.session_state.uploaded_files[file_id] = {

        "display_name": file_config["display_name"],

        "filename": uploaded_file.name,

        "rows": meta["rows"],

        "columns": meta["columns"],

        "size": meta["file_size_mb"],

        "path": path,

    }


def remove_file(file_id):

    if (
        "uploaded_files" in st.session_state
        and file_id in st.session_state.uploaded_files
    ):

        del st.session_state.uploaded_files[file_id]


def get_uploaded_file(file_id):

    if "uploaded_files" not in st.session_state:
        return None

    return st.session_state.uploaded_files.get(file_id)


def get_all_uploaded_files():

    if "uploaded_files" not in st.session_state:
        return {}

    return st.session_state.uploaded_files