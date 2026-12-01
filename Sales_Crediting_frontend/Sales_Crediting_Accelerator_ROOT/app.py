"""Step 1 - Configure: crediting period, sales scope, eligibility checks, allocation."""

from html import escape

from backend.ui import footer, html, page_title, section, setup_page

setup_page("Configure", step=1)

import streamlit as st

from backend.config_manager import (
    DEFAULTS, LEGACY_RULES, LOGIC, QUARTERS, get_config, save_config,
)

page_title("Configure", "Set the earning period, sales scope, eligibility checks and credit allocation.")

# ---- widget state: seeded once per session from the saved rules ----------------
KEYS = {
    "year": "cfg_year", "quarter": "cfg_quarter", "filter_logic": "cfg_logic",
    "speciality_check": "cfg_spec", "customer_list": "cfg_cust", "distribution": "cfg_dist",
    "open_split": "cfg_open", "closed_split": "cfg_closed",
    "territory_rule": "cfg_terr_rule", "speciality_rule": "cfg_spec_rule",
}


def _seed(values: dict) -> None:
    for field, key in KEYS.items():
        st.session_state[key] = values[field]
    st.session_state["cfg_products"] = ", ".join(values["products"])
    st.session_state["cfg_territories"] = ", ".join(values["territories"])


if "cfg_seeded" not in st.session_state:
    _seed(get_config())
    st.session_state["cfg_seeded"] = True


def _reset_rules() -> None:
    _seed(DEFAULTS)


def _split(text: str) -> list:
    return [p.strip() for p in text.split(",") if p.strip()]


main, side = st.columns([3.1, 1.1], gap="large")

with main:
    # 01 period
    section("01", "Crediting period", "Choose the fiscal quarter included in this run.")
    c1, c2 = st.columns(2)
    year = c1.text_input("Fiscal year", key="cfg_year", help="Enter the fiscal year for this run.")
    quarter = c2.selectbox("Quarter", QUARTERS, key="cfg_quarter")
    html('<hr class="sc-divider">')

    # 02 sales scope
    section("02", "Sales scope", "Narrow the sales population. Leave a field blank to include all values.")
    c1, c2 = st.columns(2)
    products = c1.text_input("Products", key="cfg_products", placeholder="All products",
                             help="Separate multiple product names with commas.")
    territories = c2.text_input("Territories", key="cfg_territories", placeholder="All territories",
                                help="Separate multiple territory names with commas.")
    c1, c2 = st.columns([1, 2])
    logic = c1.selectbox("When both filters are set", LOGIC, key="cfg_logic")
    c2.caption("AND requires both; OR includes either match.")
    html('<hr class="sc-divider">')

    # 03 eligibility
    section("03", "Eligibility checks",
            "Turn on the checks that apply to this incentive plan. Enabled checks use the matching input files.")
    spec = st.toggle("Specialty qualification", key="cfg_spec",
                     help="Credit only approved specialties (from the App Speciality file).")
    cust = st.toggle("Customer list", key="cfg_cust",
                     help="Restrict credits using the Exclusion List file.")
    dist = st.toggle("Distribution eligibility", key="cfg_dist",
                     help="Exclude sales flagged as unavailable or outside distribution.")
    with st.expander("Advanced rule options"):
        a1, a2 = st.columns(2)
        terr_rule = a1.selectbox("Territory rule", LEGACY_RULES, key="cfg_terr_rule")
        spec_rule = a2.selectbox("Speciality rule", LEGACY_RULES, key="cfg_spec_rule")
    html('<hr class="sc-divider">')

    # 04 allocation
    section("04", "Credit allocation", "Define how eligible sales are apportioned between open and closed credit.")
    c1, c2 = st.columns(2)
    open_split = c1.number_input("Open credit (%)", 0, 100, step=1, key="cfg_open")
    closed_split = c2.number_input("Closed credit (%)", 0, 100, step=1, key="cfg_closed")
    total = int(open_split) + int(closed_split)
    (st.success if total == 100 else st.error)(f"Total allocation: {total}%" + ("" if total == 100 else " — must equal 100%"))

    year_ok = year.strip().isdigit() and len(year.strip()) == 4
    if not year_ok:
        st.error("Fiscal year must be a 4-digit year, e.g. 2026.")

    html('<hr class="sc-divider">')
    b1, b2 = st.columns([1, 1])
    b1.button("↺ Reset rules", on_click=_reset_rules)
    go = b2.button("Continue to data →", type="primary", disabled=not (year_ok and total == 100),
                   use_container_width=True)

with side:
    html(
        '<div class="sc-snap"><h5>Rule snapshot</h5>'
        f'<div class="big">{quarter} {escape(year.strip()) or "—"}</div>'
        f'<div class="row"><span>Product scope</span><span>{escape(", ".join(_split(products))) or "All products"}</span></div>'
        f'<div class="row"><span>Territory scope</span><span>{escape(", ".join(_split(territories))) or "All territories"}</span></div>'
        f'<div class="row"><span>Specialty check</span><span>{"Enabled" if spec else "Off"}</span></div>'
        f'<div class="row"><span>Customer list</span><span>{"Enabled" if cust else "Off"}</span></div>'
        f'<div class="row"><span>Distribution</span><span>{"Enabled" if dist else "Off"}</span></div>'
        '<hr><div class="row"><span>Credit split</span><span></span></div>'
        f'<div class="row"><span><b>{open_split}%</b> open</span><span><b>{closed_split}%</b> closed</span></div>'
        '<hr><div class="note">Verify plan-specific policy and source-field definitions with your '
        'incentive governance team before operational use.</div></div>'
    )

if go:
    cfg = {
        "year": year.strip(), "quarter": quarter,
        "products": _split(products), "territories": _split(territories), "filter_logic": logic,
        "territory_rule": terr_rule, "speciality_check": spec, "speciality_rule": spec_rule,
        "customer_list": cust, "distribution": dist,
        "open_split": int(open_split), "closed_split": int(closed_split),
    }
    try:
        save_config(cfg)
    except Exception as exc:
        st.error(f"❌ Could not save the rules to the Volume: {exc}")
    else:
        st.switch_page("pages/2_Data_and_Mapping.py")

footer()
