"""
Sales Crediting Accelerator
Dashboard

Entry point for the Databricks App (see app.yaml).
Shows what has been set up on the other pages: uploaded files, column
mappings, configuration, and the latest pipeline runs.
"""
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Sales Crediting Accelerator",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

from config.required_files import REQUIRED_FILES
from backend.app_state import (
    initialize_state,
    reset_run,
    get_uploaded_count,
    get_total_files,
    get_mapped_columns,
    get_mapped_file_count,
    get_recent_runs,
)
from backend.ui import format_time, load_css, render_sidebar


initialize_state()

# =========================
# STATE (reloaded from the Volume in a new session)
# =========================
uploaded_files = st.session_state.get("uploaded_files", {})
FILES_UPLOADED = get_uploaded_count()
TOTAL_FILES = get_total_files()
FILES_MAPPED = get_mapped_file_count()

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

# Latest runs of the pipeline job, straight from Databricks
runs_error = None
try:
    recent_runs = get_recent_runs()
except Exception as e:
    recent_runs = []
    runs_error = str(e)

if recent_runs:
    latest = recent_runs[0]
    PIPELINE_STATUS = latest["status"].split(" ", 1)[-1]
    LAST_RUN = format_time(latest["start_ms"], "%d %b, %H:%M")
else:
    PIPELINE_STATUS = "Not run yet"
    LAST_RUN = "Never"

# =========================
# LOAD CSS + SIDEBAR
# =========================
load_css("dashboard.css", warn_if_missing=True)
render_sidebar()

# =========================
# HEADER
# =========================
left, right = st.columns([5, 2])

with left:
    st.markdown("""
    <div class='hero'>
      <h1>Sales Crediting Accelerator</h1>
      <p>Configure rules, upload files, execute pipeline and download outputs.</p>
    </div>
    """, unsafe_allow_html=True)

with right:
    st.metric("Quarter", QUARTER)
    st.metric("Year", YEAR)

c1, c2 = st.columns(2)
if c1.button("🚀 Start New Run", use_container_width=True):
    reset_run()
    st.switch_page("pages/2_Upload_Files.py")
c2.button("📘 Documentation", use_container_width=True)

st.divider()

# =========================
# KPI
# =========================
cols = st.columns(5)
data = [
    (f"{FILES_UPLOADED}/{TOTAL_FILES}", "Files Uploaded"),
    (f"{FILES_MAPPED}/{TOTAL_FILES}", "Files Mapped"),
    ("Saved" if config else "Not Saved", "Configuration"),
    (PIPELINE_STATUS, "Pipeline"),
    (LAST_RUN, "Last Run"),
]
for col, (v, lbl) in zip(cols, data):
    with col:
        st.markdown(f"<div class='metric'><h2>{v}</h2><p>{lbl}</p></div>", unsafe_allow_html=True)

st.divider()

left, right = st.columns([2, 1])

# Display values nicely
SPECIALITY_STATUS = "✔ Enabled" if SPECIALITY_CHECK else "❌ Disabled"
CUSTOMER_STATUS = "✔ Enabled" if CUSTOMER_LIST else "❌ Disabled"
DISTRIBUTION_STATUS = "✔ Enabled" if DISTRIBUTION else "❌ Disabled"

with left:

    # -------------------------
    # INPUT FILES (Upload + Column Mapping pages)
    # -------------------------
    st.subheader("Input Files")

    file_rows = []
    for cfg in REQUIRED_FILES:
        info = uploaded_files.get(cfg["id"])
        mapped, required = get_mapped_columns(cfg["id"])

        if info is None:
            status = "Not uploaded"
        elif not info.get("path"):
            status = "Not submitted"
        else:
            status = "Uploaded"

        file_rows.append({
            "File": cfg["display_name"],
            "Filename": info["filename"] if info else "-",
            "Rows": f"{info['rows']:,}" if info and info.get("rows") is not None else "-",
            "Columns Mapped": f"{mapped}/{required}" if required else "-",
            "Status": status,
        })

    st.dataframe(pd.DataFrame(file_rows), use_container_width=True, hide_index=True)

    # -------------------------
    # RECENT RUNS (from Databricks)
    # -------------------------
    st.subheader("Recent Runs")

    if runs_error:
        st.caption(f"Could not load runs from Databricks: {runs_error}")

    elif recent_runs:
        def _duration(seconds):
            if seconds is None:
                return "-"
            return f"{seconds // 60}m {seconds % 60:02d}s"

        runs_df = pd.DataFrame([
            {
                "Run ID": str(r["run_id"]),
                "Status": r["status"],
                "Started": format_time(r["start_ms"]),
                "Duration": _duration(r["duration_s"]),
                "Details": r["url"],
            }
            for r in recent_runs
        ])
        st.dataframe(
            runs_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Details": st.column_config.LinkColumn("Details", display_text="Open run"),
            },
        )

    else:
        st.info("No runs yet. Start one from the Run Pipeline page.")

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

    if not config:
        st.page_link("pages/4_Configuration.py", label="⚙️ Set up the configuration")


st.divider()
st.caption("Sales Crediting Accelerator v1.0 | Streamlit + PySpark + Databricks")
