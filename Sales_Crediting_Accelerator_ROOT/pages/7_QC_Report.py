import streamlit as st

st.set_page_config(page_title="QC Report", layout="wide")

from backend.ui import render_sidebar

render_sidebar()

st.title("✔ QC Report")
st.info("This page is coming soon.")
