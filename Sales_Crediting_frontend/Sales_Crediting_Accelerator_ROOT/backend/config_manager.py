"""Crediting rules: defaults, current values and saving to the Volume."""

import streamlit as st

from backend.databricks_client import upload_json
from config.settings import CONFIG_PATH

YEARS_HINT = "Enter the fiscal year for this run."
QUARTERS = ["Q1", "Q2", "Q3", "Q4"]
LOGIC = ["AND", "OR"]
LEGACY_RULES = ["AND", "OR", "QTR_START", "QTR_END"]

DEFAULTS = {
    "year": "2026",
    "quarter": "Q4",
    "products": [],
    "territories": [],
    "filter_logic": "AND",
    "territory_rule": "AND",     # kept for the Databricks notebook
    "speciality_check": True,
    "speciality_rule": "AND",    # kept for the Databricks notebook
    "customer_list": False,
    "distribution": True,
    "open_split": 50,
    "closed_split": 50,
}


def get_config() -> dict:
    """Saved rules (session / Volume) on top of the defaults."""
    cfg = dict(DEFAULTS)
    cfg.update(st.session_state.get("config") or {})
    return cfg


def has_saved_config() -> bool:
    return bool(st.session_state.get("config"))


def period_label() -> str:
    cfg = get_config()
    return f"{cfg['quarter']} {cfg['year']}"


def save_config(cfg: dict) -> None:
    """Save to the Volume first; the session copy is updated only if that works."""
    upload_json(CONFIG_PATH, cfg)
    st.session_state["config"] = cfg
