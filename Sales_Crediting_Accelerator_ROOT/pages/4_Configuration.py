import streamlit as st

st.set_page_config(
    page_title="Configuration",
    page_icon="⚙️",
    layout="wide",
)

from config.settings import CONFIG_PATH
from backend.databricks_client import upload_json
from backend.ui import render_sidebar

render_sidebar()

st.header("⚙️ Configuration")

# Pre-fill with the last saved values (if any)
saved = st.session_state.get("config", {})

YEARS = ["2024", "2025", "2026"]
QUARTERS = ["Q1", "Q2", "Q3", "Q4"]
RULES = ["AND", "OR", "QTR_START", "QTR_END"]


def _index(options, value):
    return options.index(value) if value in options else 0


year = st.selectbox("Year", YEARS, index=_index(YEARS, saved.get("year")))

quarter = st.selectbox("Quarter", QUARTERS, index=_index(QUARTERS, saved.get("quarter")))

territory_rule = st.selectbox(
    "Territory Rule", RULES, index=_index(RULES, saved.get("territory_rule"))
)

speciality_check = st.checkbox(
    "Enable Speciality Check", value=saved.get("speciality_check", False)
)

speciality_rule = st.selectbox(
    "Speciality Rule", RULES, index=_index(RULES, saved.get("speciality_rule"))
)

customer_list = st.checkbox(
    "Enable Customer List", value=saved.get("customer_list", False)
)

distribution = st.checkbox(
    "Enable Distribution", value=saved.get("distribution", False)
)

open_split = st.number_input(
    "Open Split %", 0, 100, int(saved.get("open_split", 50))
)

closed_split = st.number_input(
    "Closed Split %", 0, 100, int(saved.get("closed_split", 50))
)

if st.button("💾 Save Configuration"):

    config = {
        "year": year,
        "quarter": quarter,

        "territory_rule": territory_rule,

        "speciality_check": speciality_check,
        "speciality_rule": speciality_rule,

        "customer_list": customer_list,

        "distribution": distribution,

        "open_split": open_split,
        "closed_split": closed_split,
    }

    # Save in Session State
    st.session_state["config"] = config

    # Save to Unity Catalog Volume
    try:
        upload_json(CONFIG_PATH, config)
        st.success("✅ Configuration Saved Successfully!")
    except Exception as e:
        st.error(f"❌ Could not save configuration to the Volume: {e}")
