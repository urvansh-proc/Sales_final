import streamlit as st

st.set_page_config(page_title="Run History", layout="wide")

from backend.ui import render_sidebar

render_sidebar()

st.title("🕒 Run History")
st.info("This page is coming soon.")
