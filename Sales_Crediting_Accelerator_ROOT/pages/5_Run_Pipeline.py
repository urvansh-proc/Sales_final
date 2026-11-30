import time

import streamlit as st

st.set_page_config(
    page_title="Run Pipeline",
    page_icon="🚀",
    layout="wide",
)

from config.settings import JOB_ID
from backend.databricks_client import get_client
from backend.output_manager import load_latest_output, render_output
from backend.ui import render_sidebar

render_sidebar()

st.title("🚀 Run Sales Crediting Pipeline")

# -----------------------------------------------------
# JOB ID comes from app.yaml -> valueFrom: job
# -----------------------------------------------------

if not JOB_ID.isdigit():
    st.error(
        "JOB_ID is not configured.\n\n"
        "In Databricks: **Compute → Apps → this app → Edit → App resources → "
        "+ Add resource → Job**, pick the Sales Crediting job, permission "
        "**Can manage run**, resource key **job**. Then click **Deploy** again."
    )
    st.stop()

# A run is finished once it reaches one of these states.
FINISHED_STATES = {"TERMINATED", "SKIPPED", "INTERNAL_ERROR"}
WAITING_STATES = {"PENDING", "QUEUED", "BLOCKED", "WAITING_FOR_RETRY"}

# The current run lives in session state, so its status and output stay on
# screen after reruns (download clicks, reconnects, switching pages).
# Shape: {"run_id", "state", "result", "message", "url", "started", "finished"}
RUN_KEY = "pipeline_run"


def _state_name(value) -> str:
    """Turn SDK enums like RunLifeCycleState.RUNNING into 'RUNNING'."""
    if value is None:
        return ""
    return getattr(value, "value", str(value))


def _elapsed(info: dict) -> str:
    seconds = int((info.get("finished") or time.time()) - info["started"])
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def _is_running(info) -> bool:
    return bool(info) and info["state"] not in FINISHED_STATES


def _show_status(box, info: dict) -> None:
    with box.container():
        if _is_running(info):
            if info["state"] in WAITING_STATES:
                label, pct = "Waiting for compute…", 10
            elif info["state"] == "TERMINATING":
                label, pct = "Finalizing output…", 90
            else:
                label, pct = "Pipeline running…", 60
            st.info(f"⏳ {label}\n\nRun ID: {info['run_id']}  |  Elapsed: {_elapsed(info)}")
            st.progress(pct)

        elif info["result"] == "SUCCESS":
            st.success(
                f"✅ Pipeline finished successfully in {_elapsed(info)}.\n\n"
                f"Run ID: {info['run_id']}"
            )

        else:
            reason = info["result"] or info["state"]
            detail = f"\n\n{info['message']}" if info["message"] else ""
            st.error(f"❌ Pipeline failed ({reason}).{detail}\n\nRun ID: {info['run_id']}")

        if info.get("url"):
            st.markdown(f"[Open this run in Databricks]({info['url']})")


run_info = st.session_state.get(RUN_KEY)

# -----------------------------------------------------
# START A RUN
# -----------------------------------------------------

if st.button("🚀 Run Pipeline", use_container_width=True, disabled=_is_running(run_info)):
    try:
        run = get_client().jobs.run_now(job_id=int(JOB_ID))
    except Exception as e:
        st.error(f"❌ Could not start the job: {e}")
        st.stop()

    run_info = {
        "run_id": run.run_id,
        "state": "PENDING",
        "result": "",
        "message": "",
        "url": None,
        "started": time.time(),
        "finished": None,
    }
    st.session_state[RUN_KEY] = run_info

status_box = st.empty()

# -----------------------------------------------------
# FOLLOW THE RUN (also resumes after a reconnect or page switch)
# -----------------------------------------------------

if _is_running(run_info):
    w = get_client()

    while True:
        try:
            job = w.jobs.get_run(run_info["run_id"])
        except Exception as e:
            status_box.error(f"❌ Could not check the job status: {e}")
            st.stop()

        run_info["state"] = _state_name(job.state.life_cycle_state)
        run_info["result"] = _state_name(job.state.result_state)
        run_info["message"] = job.state.state_message or ""
        run_info["url"] = job.run_page_url
        if job.start_time:
            run_info["started"] = job.start_time / 1000

        if not _is_running(run_info):
            run_info["finished"] = job.end_time / 1000 if job.end_time else time.time()
            break

        _show_status(status_box, run_info)
        time.sleep(3)

# -----------------------------------------------------
# STATUS + OUTPUT (redrawn on every rerun from session state)
# -----------------------------------------------------

if run_info:
    _show_status(status_box, run_info)

    if run_info["result"] == "SUCCESS":
        st.divider()
        st.subheader("📊 Pipeline Output")
        try:
            output = load_latest_output()
        except Exception as e:
            st.error(f"❌ Could not load the output from the Volume: {e}")
        else:
            if output is None:
                st.warning(
                    "The run finished, but no CSV file was found in output/latest/ "
                    "in the Volume. Check that the notebook writes its result there."
                )
            else:
                render_output(output, key="run_page_download")
                st.page_link("pages/6_Results.py", label="📊 Open the Results page")
else:
    st.caption("The latest output from earlier runs is on the Results page.")
    st.page_link("pages/6_Results.py", label="📊 Open the Results page")
