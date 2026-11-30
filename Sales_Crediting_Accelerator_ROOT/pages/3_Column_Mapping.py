import streamlit as st

st.set_page_config(
    page_title="Column Mapping",
    page_icon="🔗",
    layout="wide",
)

from config.required_columns import REQUIRED_COLUMNS
from config.settings import MAPPING_PATH
from backend.databricks_client import upload_json
from backend.mapping_manager import (
    initialize_mapping,
    get_mapping,
    save_mapping,
    get_all_mappings,
)
from backend.ui import load_css, render_sidebar

# -----------------------------------------------------
# LOAD CSS + SIDEBAR
# -----------------------------------------------------

load_css("mapping.css")  # optional file — silently skipped if missing
render_sidebar()

# -----------------------------------------------------
# INITIALIZE
# -----------------------------------------------------

initialize_mapping()

uploaded_files = st.session_state.get("uploaded_files", {})

st.title("🔗 Column Mapping")
st.caption("Map uploaded file columns to the required business columns.")

if len(uploaded_files) == 0:
    st.warning("Please upload files first.")
    st.page_link("pages/2_Upload_Files.py", label="📂 Go to Upload Files")
    st.stop()

# =====================================================
# FILE SELECTOR
# =====================================================

available_files = [
    file_id
    for file_id in REQUIRED_COLUMNS
    if file_id in uploaded_files
]

selected_file = st.selectbox(
    "Select File",
    available_files,
    format_func=lambda x: REQUIRED_COLUMNS[x]["display_name"],
)

# =====================================================
# FILE DETAILS
# =====================================================

file_id = selected_file

info = uploaded_files[file_id]

required_cols = REQUIRED_COLUMNS[file_id]["required_columns"]

st.markdown(
    f"""
    <div class="file-card">
        <h3>📄 {REQUIRED_COLUMNS[file_id]['display_name']}</h3>
        <hr>
        <b>Uploaded File:</b> {info['filename']}<br>
        <b>Rows:</b> {info['rows']} &nbsp;&nbsp;&nbsp;
        <b>Columns:</b> {info['columns']}
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("### Required Column Mapping")

uploaded_columns = info.get("column_names", [])
mapping = get_mapping(file_id)
new_mapping = mapping.copy()

# =====================================================
# COLUMN MAPPING
# =====================================================

for required_col in required_cols:

    col1, col2 = st.columns([1, 2])

    with col1:
        st.write(f"**{required_col}**")

    with col2:

        default = 0

        if required_col in mapping:
            try:
                default = uploaded_columns.index(mapping[required_col]) + 1
            except ValueError:
                default = 0

        selected = st.selectbox(
            required_col,
            ["-- Select Column --"] + uploaded_columns,
            index=default,
            key=f"{file_id}_{required_col}",
            label_visibility="collapsed",
        )

        if selected != "-- Select Column --":
            new_mapping[required_col] = selected
        else:
            new_mapping.pop(required_col, None)

st.divider()

left, right = st.columns([1, 1])

with left:

    st.info(f"Mapped {len(new_mapping)} of {len(required_cols)} required columns")

with right:

    if st.button(
        "💾 Save Mapping",
        key=f"save_{file_id}",
        use_container_width=True,
    ):

        # Save in session state
        save_mapping(file_id, new_mapping)

        # Save ALL mappings to the Unity Catalog Volume
        try:
            upload_json(MAPPING_PATH, get_all_mappings())
            st.success("✅ Mapping saved successfully.")
        except Exception as e:
            st.error(f"Upload failed: {e}")
