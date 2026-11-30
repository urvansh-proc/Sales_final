import streamlit as st

st.set_page_config(page_title="Results", page_icon="📊", layout="wide")

from backend.output_manager import clear_output, load_latest_output, render_output
from backend.ui import render_sidebar

render_sidebar()

st.title("📊 Results")
st.caption("Latest output of the Sales Crediting pipeline, read from the Volume.")

CONFIRM_KEY = "confirm_clear_results"

# Message from the previous run of this page (after deleting)
cleared = st.session_state.pop("_results_cleared", None)
if cleared is not None:
    st.success(f"✅ Results deleted ({cleared} file(s) removed from output/latest/).")

try:
    output = load_latest_output()
except Exception as e:
    st.error(f"❌ Could not load results from the Volume: {e}")
    st.stop()

if output is None:
    st.info("No results yet. Run the pipeline to create them.")
    st.page_link("pages/5_Run_Pipeline.py", label="🚀 Go to Run Pipeline")
    st.stop()

# -----------------------------------------------------
# ACTIONS
# -----------------------------------------------------

left, right = st.columns(2)

with left:
    if st.button("🔄 Refresh", use_container_width=True):
        st.rerun()

with right:
    if st.button("🗑 Delete results", use_container_width=True):
        st.session_state[CONFIRM_KEY] = True

if st.session_state.get(CONFIRM_KEY):
    st.warning(
        "Delete the pipeline output from the Volume? This removes the files in "
        "output/latest/ for everyone using the app. Uploaded files, column "
        "mappings and configuration are kept."
    )
    yes, no = st.columns(2)

    if yes.button("Yes, delete results", type="primary", use_container_width=True):
        st.session_state.pop(CONFIRM_KEY, None)
        try:
            st.session_state["_results_cleared"] = clear_output()
        except Exception as e:
            st.error(f"❌ Could not delete the results: {e}")
            st.stop()
        st.rerun()

    if no.button("Cancel", use_container_width=True):
        st.session_state.pop(CONFIRM_KEY, None)
        st.rerun()

st.divider()

render_output(output, key="results_page_download")
