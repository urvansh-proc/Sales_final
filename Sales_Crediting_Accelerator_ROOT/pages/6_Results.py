import streamlit as st

st.set_page_config(page_title="Results", layout="wide")

from backend.ui import render_sidebar

render_sidebar()

st.title("📊 Results")
st.info("This page is coming soon.")
