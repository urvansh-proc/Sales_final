"""
Sales Crediting Accelerator
Dashboard (Enterprise V1 Skeleton)

Entry point for the Databricks App (see app.yaml).
"""
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Sales Crediting Accelerator",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

from backend.app_state import (
    initialize_state,
    get_uploaded_count,
    get_total_files
)
from backend.ui import load_css, render_sidebar


initialize_state()
# PLACEHOLDER STATE
# =========================
uploaded_files = st.session_state.get("uploaded_files", {})
FILES_UPLOADED = get_uploaded_count()
TOTAL_FILES = get_total_files()
PIPELINE_STATUS = "Ready"
LAST_RUN = "Never"

config = st.session_state.get("config", {})
YEAR = config.get("year", "--")
QUARTER = config.get("quarter", "--")
TERRITORY_RULE = config.get("territory_rule", "--")
SPECIALITY_CHECK = config.get("speciality_check", False)
SPECIALITY_RULE = config.get("speciality_rule", "--")

CUSTOMER_LIST = config.get("customer_list", False)

DISTRIBUTION = config.get("distribution", False)

OPEN_SPLIT = config.get("open_split", 0)

CLOSED_SPLIT = config.get("closed_split", 0)

# =========================
# LOAD CSS + SIDEBAR
# =========================
load_css("dashboard.css", warn_if_missing=True)
render_sidebar()

# =========================
# HEADER
# =========================
left,right = st.columns([5,2])

with left:
    st.markdown(f"""
    <div class='hero'>
      <h1>Sales Crediting Accelerator</h1>
      <p>Configure rules, upload files, execute pipeline and download outputs.</p>
    </div>
    """, unsafe_allow_html=True)

with right:
    st.metric("Quarter", QUARTER)
    st.metric("Year", YEAR)

c1,c2 = st.columns(2)
c1.button("🚀 Start New Run", use_container_width=True)
c2.button("📘 Documentation", use_container_width=True)

st.divider()

# KPI
cols = st.columns(4)
data = [
    (f"{FILES_UPLOADED}/{TOTAL_FILES}", "Files Uploaded"),
    ("Configured" if config else "Not Configured", "Configuration"),
    (PIPELINE_STATUS, "Pipeline"),
    (LAST_RUN, "Last Run")
]
for col,(v,lbl) in zip(cols,data):
    with col:
        st.markdown(f"<div class='metric'><h2>{v}</h2><p>{lbl}</p></div>", unsafe_allow_html=True)


st.divider()

left,right = st.columns([2,1])
# Display values nicely
SPECIALITY_STATUS = "✔ Enabled" if SPECIALITY_CHECK else "❌ Disabled"
CUSTOMER_STATUS = "✔ Enabled" if CUSTOMER_LIST else "❌ Disabled"
DISTRIBUTION_STATUS = "✔ Enabled" if DISTRIBUTION else "❌ Disabled"
with left:
    st.subheader("Recent Runs")
    df = pd.DataFrame(columns=["Run ID","Quarter","Status","Date"])
    st.dataframe(df, use_container_width=True, hide_index=True)

with right:

    st.markdown(f"""
        
        <div class="card">

        <h4 style="margin-top:0;color:#0f172a;">
        ⚙️ Current Configuration
        </h4>

        <hr>

        <table style="width:100%;font-size:15px;border-collapse:collapse;">

        <tr>
            <td><b>📅 Year</b></td>
            <td style="text-align:right;">{YEAR}</td>
        </tr>

        <tr>
            <td><b>📆 Quarter</b></td>
            <td style="text-align:right;">
                <span style="
                background:#DBEAFE;
                color:#1D4ED8;
                padding:4px 10px;
                border-radius:8px;
                font-weight:600;">
                {QUARTER}
                </span>
            </td>
        </tr>

        <tr>
            <td><b>🗺 Territory Rule</b></td>
            <td style="text-align:right;">
                <span style="
                background:#DCFCE7;
                color:#15803D;
                padding:4px 10px;
                border-radius:8px;
                font-weight:600;">
                {TERRITORY_RULE}
                </span>
            </td>
        </tr>

        <tr>
            <td><b>🩺 Speciality</b></td>
            <td style="text-align:right;">
                {SPECIALITY_STATUS}
            </td>
        </tr>

        <tr>
            <td><b>Rule</b></td>
            <td style="text-align:right;">
                <span style="
                background:#F3E8FF;
                color:#7E22CE;
                padding:4px 10px;
                border-radius:8px;
                font-weight:600;">
                {SPECIALITY_RULE}
                </span>
            </td>
        </tr>

        <tr>
            <td><b>👤 Customer List</b></td>
            <td style="text-align:right;">
                <span style="color:#16A34A;font-weight:600;">
                {CUSTOMER_STATUS}
                </span>
            </td>
        </tr>

        <tr>
            <td><b>🚚 Distribution</b></td>
            <td style="text-align:right;">
                <span style="color:#16A34A;font-weight:600;">
                {DISTRIBUTION_STATUS}
                </span>
            </td>
        </tr>

        <tr>
            <td><b>⚖ Open Split</b></td>
            <td style="text-align:right;">
              {OPEN_SPLIT}%
            </td>
        </tr>

        <tr>
            <td><b>⚖ Closed Split</b></td>
            <td style="text-align:right;">
                {CLOSED_SPLIT}%
            </td>
        </tr>

        </table>

        </div>
        """,
        unsafe_allow_html=True,
    )


st.divider()
st.caption("Sales Crediting Accelerator v1.0 | Streamlit + PySpark + Databricks")
