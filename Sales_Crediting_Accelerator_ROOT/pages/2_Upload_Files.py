import streamlit as st
import pandas as pd

# =====================================================
# PAGE CONFIG (must be the first Streamlit command)
# =====================================================

st.set_page_config(
    page_title="Upload Files",
    page_icon="📂",
    layout="wide",
)

from config.required_files import REQUIRED_FILES
from config.settings import MANIFEST_PATH
from backend.databricks_client import upload_json
from backend.upload_manager import (
    save_uploaded_file,
    get_file_metadata,
)
from backend.ui import load_css, render_sidebar

# =====================================================
# LOAD CSS + SIDEBAR
# =====================================================

load_css("upload.css", warn_if_missing=True)
render_sidebar()

# =====================================================
# SESSION STATE
# =====================================================

if "uploaded_files" not in st.session_state:
    st.session_state["uploaded_files"] = {}

if "submitted" not in st.session_state:
    st.session_state["submitted"] = False

# Used to reset the file_uploader widget
if "upload_key_version" not in st.session_state:
    st.session_state["upload_key_version"] = {}

uploaded_files = st.session_state["uploaded_files"]

# =====================================================
# HEADER
# =====================================================

st.title("📂 Upload Files")
st.caption("Upload all required input files for the Sales Crediting pipeline.")

selected = len(uploaded_files)
saved = sum(1 for info in uploaded_files.values() if info.get("path"))
total = len(REQUIRED_FILES)

progress = selected / total if total > 0 else 0

st.progress(progress)

st.write(f"### {selected} / {total} Files Selected")
st.caption(f"{saved} of {total} saved to the Volume.")

st.divider()

# =====================================================
# FILE CARDS
# =====================================================

cols = st.columns(3)

for index, cfg in enumerate(REQUIRED_FILES):

    with cols[index % 3]:

        file_id = cfg["id"]

        st.markdown(
            f"""
            <div class="upload-card">
                <h4>📄 {cfg['display_name']}</h4>
                <p>{cfg['description']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        version = st.session_state["upload_key_version"].get(file_id, 0)

        uploaded_file = st.file_uploader(
            label=f"Browse {cfg['display_name']}",
            type=cfg["extensions"],
            key=f"{file_id}_{version}",
            label_visibility="collapsed",
        )

        if uploaded_file is not None:
            previous = uploaded_files.get(file_id)
            upload_id = getattr(uploaded_file, "file_id", None) or (
                f"{uploaded_file.name}:{uploaded_file.size}"
            )

            if previous is not None and previous.get("upload_id") == upload_id:
                # Same file as before: keep its details (and its saved path)
                # instead of reading the whole file again on every rerun.
                previous["uploaded_file"] = uploaded_file

            else:
                try:
                    meta = get_file_metadata(uploaded_file)
                except Exception as e:
                    st.error(f"Could not read {uploaded_file.name}: {e}")
                else:
                    # A new file means the copy in the Volume is out of date.
                    st.session_state["submitted"] = False

                    uploaded_files[file_id] = {
                        "display_name": cfg["display_name"],
                        "uploaded_file": uploaded_file,
                        "upload_id": upload_id,
                        "filename": uploaded_file.name,
                        "rows": meta["rows"],
                        "columns": meta["columns"],
                        "column_names": meta["column_names"],
                        "size": meta["file_size_mb"],
                    }

        # -----------------------------------------
        # DISPLAY CURRENT STATUS (inside the card column)
        # -----------------------------------------

        if file_id in uploaded_files:

            info = uploaded_files[file_id]

            if info.get("path"):
                st.success("✅ Uploaded")
            else:
                st.warning("📎 Selected, not submitted yet")

            st.write(f"**{info['filename']}**")

# =====================================================
# SUMMARY
# =====================================================

st.divider()

left, right = st.columns([2, 1])

# -----------------------------------------------------
# UPLOADED FILES SUMMARY
# -----------------------------------------------------

with left:

    st.subheader("📋 Uploaded Files Summary")

    if len(uploaded_files) > 0:

        summary_data = []

        for info in uploaded_files.values():

            summary_data.append(
                {
                    "File": info["display_name"],
                    "Filename": info["filename"],
                    "Rows": f"{info['rows']:,}",
                    "Columns": info["columns"],
                    "Size (MB)": info["size"],
                    "Status": "Uploaded" if info.get("path") else "Not submitted",
                }
            )

        st.dataframe(
            pd.DataFrame(summary_data),
            use_container_width=True,
            hide_index=True,
        )

    else:

        st.info("No files uploaded yet.")

# -----------------------------------------------------
# ACTIONS
# -----------------------------------------------------

with right:

    st.subheader("⚡ Actions")

    # Message from the previous run (set just before the page refreshed)
    flash = st.session_state.pop("_upload_flash", None)
    if flash:
        st.success(flash)

    if st.button(
        "📤 Submit Uploads",
        use_container_width=True,
        disabled=len(uploaded_files) == 0,
    ):

        manifest = {}

        try:
            with st.spinner("Uploading files to Unity Catalog Volume..."):

                for cfg in REQUIRED_FILES:

                    file_id = cfg["id"]
                    info = uploaded_files.get(file_id)

                    if info is None:
                        continue

                    # Only files that aren't in the Volume yet are uploaded.
                    if not info.get("path"):
                        info["path"] = save_uploaded_file(info["uploaded_file"])

                    # The details are saved too, so a new browser session can
                    # show them again without reading every file.
                    manifest[file_id] = {
                        "display_name": info["display_name"],
                        "filename": info["filename"],
                        "path": info["path"],
                        "rows": info["rows"],
                        "columns": info["columns"],
                        "column_names": info["column_names"],
                        "size": info["size"],
                    }

                upload_json(MANIFEST_PATH, manifest)

        except Exception as e:
            st.session_state["submitted"] = False
            st.error(f"❌ Upload failed: {e}")

        else:
            # Refresh the page so every card and the summary show "Uploaded".
            st.session_state["_upload_flash"] = (
                f"✅ {len(manifest)} file(s) saved to the Volume."
            )
            st.rerun()

    all_saved = all(
        uploaded_files.get(cfg["id"], {}).get("path") for cfg in REQUIRED_FILES
    )
    st.session_state["submitted"] = all_saved

    continue_disabled = not all_saved

    if st.button(
        "➡ Continue to Column Mapping",
        disabled=continue_disabled,
        use_container_width=True,
    ):
        st.switch_page("pages/3_Column_Mapping.py")
