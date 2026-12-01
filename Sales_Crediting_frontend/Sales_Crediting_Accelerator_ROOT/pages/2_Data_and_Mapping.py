"""Step 2 - Data & mapping: upload the input files, confirm column mapping, run crediting."""

from backend.ui import footer, html, page_title, section, setup_page

setup_page("Data & mapping", step=2)

import re
from html import escape

import streamlit as st

from backend import pipeline_runner as runner
from backend.app_state import reset_run
from backend.config_manager import has_saved_config
from backend.databricks_client import upload_json
from backend.upload_manager import get_file_metadata, save_uploaded_file
from config.required_columns import REQUIRED_COLUMNS
from config.required_files import REQUIRED_FILES
from config.settings import MANIFEST_PATH, MAPPING_PATH

page_title("Data & mapping", "Add the input files and confirm how their columns map to the rules.")

files = st.session_state.setdefault("uploaded_files", {})
mapping_state = st.session_state.setdefault("column_mapping", {})
versions = st.session_state.setdefault("upload_key_version", {})

# ---------------------------------------------------------------- run in progress
run = runner.get_run()
if runner.is_running(run):
    section("03", "Crediting run", "The Databricks job is running. This page updates automatically.")
    box = st.empty()
    runner.follow(run, box)
    box.empty()
    st.rerun()

if run and not run.get("handled"):
    run["handled"] = True
    if run["result"] == "SUCCESS":
        st.switch_page("pages/3_Results.py")
    reason = run["result"] or run["state"]
    st.error(f"❌ The crediting run failed ({reason}). {run['message']}")
    if run.get("url"):
        st.markdown(f"[Open the run in Databricks]({run['url']})")


def _manifest() -> dict:
    keys = ("display_name", "filename", "path", "rows", "columns", "column_names", "size")
    return {fid: {k: info.get(k) for k in keys} for fid, info in files.items() if info.get("path")}


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(text).lower())


# ---------------------------------------------------------------- 01 input files
left, right = st.columns([4, 1])
with left:
    section("01", "Input files", "Upload all seven files. Files are saved to the Volume as soon as they are selected.")
with right:
    st.write("")
    if st.button("Clear files & mapping", use_container_width=True):
        reset_run()
        st.rerun()

cols = st.columns(3, gap="medium")
for index, cfg in enumerate(REQUIRED_FILES):
    fid = cfg["id"]
    with cols[index % 3]:
        html(f'<div class="sc-card"><h4>{escape(cfg["display_name"])}</h4><p>{escape(cfg["description"])}</p></div>')
        picked = st.file_uploader(
            f"Browse {cfg['display_name']}", type=cfg["extensions"],
            key=f"{fid}_{versions.get(fid, 0)}", label_visibility="collapsed",
        )

        if picked is not None:
            upload_id = getattr(picked, "file_id", None) or f"{picked.name}:{picked.size}"
            previous = files.get(fid)
            if previous is None or previous.get("upload_id") != upload_id:
                try:
                    with st.spinner(f"Saving {picked.name} to the Volume…"):
                        meta = get_file_metadata(picked)
                        path = save_uploaded_file(picked)
                        files[fid] = {
                            "display_name": cfg["display_name"], "upload_id": upload_id,
                            "filename": picked.name, "rows": meta["rows"], "columns": meta["columns"],
                            "column_names": meta["column_names"], "size": meta["file_size_mb"], "path": path,
                        }
                        # drop mappings that point at columns the new file doesn't have
                        mapping_state[fid] = {
                            k: v for k, v in mapping_state.get(fid, {}).items() if v in meta["column_names"]
                        }
                        upload_json(MANIFEST_PATH, _manifest())
                except Exception as exc:
                    files.pop(fid, None)
                    st.error(f"❌ Could not save {picked.name}: {exc}")

        info = files.get(fid)
        if info and info.get("path"):
            html(f'<div class="sc-status ok">✓ <b>{escape(str(info["filename"]))}</b> · '
                 f'{int(info["rows"] or 0):,} rows · {info["columns"]} columns · {info["size"]} MB</div>')
        else:
            html('<div class="sc-status">Waiting for file</div>')

uploaded_ids = [f["id"] for f in REQUIRED_FILES if files.get(f["id"], {}).get("path")]
st.progress(len(uploaded_ids) / len(REQUIRED_FILES), text=f"{len(uploaded_ids)} of {len(REQUIRED_FILES)} files uploaded")
html('<hr class="sc-divider">')

# ---------------------------------------------------------------- 02 column mapping
section("02", "Column mapping",
        "Columns with matching names are pre-selected. Check each file and fix anything that is not right.")

if not uploaded_ids:
    html('<div class="sc-card"><p>Upload the files above to see their columns and confirm the mapping.</p></div>')

before = {fid: dict(m) for fid, m in mapping_state.items()}
for fid, spec in REQUIRED_COLUMNS.items():
    info = files.get(fid)
    if not info or not info.get("path"):
        continue

    required = spec["required_columns"]
    names = info.get("column_names") or []
    saved = mapping_state.get(fid, {})
    by_name = {_norm(n): n for n in names}
    suggestion = {c: saved.get(c) or by_name.get(_norm(c)) for c in required}
    done = sum(1 for c in required if suggestion.get(c) in names)

    mark = "✓" if done == len(required) else "⚠"
    with st.expander(f"{mark}  {spec['display_name']} — {done}/{len(required)} mapped", expanded=done < len(required)):
        grid = st.columns(2)
        chosen = {}
        for i, col in enumerate(required):
            options = ["— Select column —"] + names
            current = suggestion.get(col)
            idx = options.index(current) if current in options else 0
            pick = grid[i % 2].selectbox(
                col, options, index=idx, key=f"map_{fid}_{col}_{info.get('upload_id') or info['filename']}",
            )
            if pick != options[0]:
                chosen[col] = pick
        mapping_state[fid] = chosen

if mapping_state != before:
    try:
        upload_json(MAPPING_PATH, mapping_state)
    except Exception as exc:
        st.warning(f"Could not save the mapping to the Volume: {exc}")

mapped_ok = all(
    all(mapping_state.get(fid, {}).get(c) for c in spec["required_columns"])
    for fid, spec in REQUIRED_COLUMNS.items()
)
all_uploaded = len(uploaded_ids) == len(REQUIRED_FILES)
ready = all_uploaded and mapped_ok and has_saved_config() and runner.job_configured()

html('<hr class="sc-divider">')
if not has_saved_config():
    st.warning("Save your rules first: go back to Configure and click “Continue to data”.")
elif not runner.job_configured():
    st.error("JOB_ID is not configured. In Databricks add the job as an App resource with key `job`, then redeploy.")
elif not all_uploaded:
    st.info("Upload all seven files to continue.")
elif not mapped_ok:
    st.info("Map every required column to continue.")

b1, _, b2 = st.columns([1, 2, 1])
if b1.button("← Back to rules", use_container_width=True):
    st.switch_page("app.py")
if b2.button("Run crediting", type="primary", disabled=not ready, use_container_width=True):
    try:
        runner.start_run()
    except Exception as exc:
        st.error(f"❌ Could not start the job: {exc}")
    else:
        st.rerun()

footer()
