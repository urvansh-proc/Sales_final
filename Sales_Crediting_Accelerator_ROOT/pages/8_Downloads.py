import streamlit as st

st.set_page_config(page_title="Downloads", layout="wide")

from backend.ui import render_sidebar

render_sidebar()

st.title("⬇ Downloads")
st.info("This page is coming soon.")
