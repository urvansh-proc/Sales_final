import streamlit as st

st.set_page_config(page_title="Results", page_icon="📊", layout="wide")

from backend.output_manager import load_latest_output, render_output
from backend.ui import render_sidebar

render_sidebar()

st.title("📊 Results")
st.caption("Latest output of the Sales Crediting pipeline, read from the Volume.")

try:
    output = load_latest_output()
except Exception as e:
    st.error(f"❌ Could not load results from the Volume: {e}")
    st.stop()

if output is None:
    st.info("No results yet. Run the pipeline to create them.")
    st.page_link("pages/5_Run_Pipeline.py", label="🚀 Go to Run Pipeline")
    st.stop()

if st.button("🔄 Refresh"):
    st.rerun()

render_output(output, key="results_page_download")
