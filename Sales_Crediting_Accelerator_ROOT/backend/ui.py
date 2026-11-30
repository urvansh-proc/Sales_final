"""
Shared UI helpers used by every page.
"""

import streamlit as st

from config.settings import ASSETS_DIR


def load_css(filename: str, warn_if_missing: bool = False) -> None:
    """Inject a CSS file from /assets using an absolute path."""
    css_path = ASSETS_DIR / filename
    if css_path.exists():
        st.markdown(
            f"<style>{css_path.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )
    elif warn_if_missing:
        st.warning(f"{filename} not found.")


def render_sidebar() -> None:
    """Sidebar navigation (built-in page nav is hidden in .streamlit/config.toml)."""
    with st.sidebar:
        st.markdown("##  Sales Crediting")
        st.caption("Accelerator")
        st.divider()

        st.page_link("app.py", label="🏠 Dashboard")
        st.page_link("pages/2_Upload_Files.py", label="📂 Upload Files")
        st.page_link("pages/3_Column_Mapping.py", label="🔗 Column Mapping")
        st.page_link("pages/4_Configuration.py", label="⚙️ Configuration")
        st.page_link("pages/5_Run_Pipeline.py", label="▶ Run Pipeline")
        st.page_link("pages/6_Results.py", label="📊 Results")
        st.page_link("pages/7_QC_Report.py", label="✔ QC Report")
        st.page_link("pages/8_Downloads.py", label="⬇ Downloads")
        st.page_link("pages/9_Run_History.py", label="🕒 Run History")

        st.divider()
        st.caption("Version 1.0")
        st.caption("Admin")
