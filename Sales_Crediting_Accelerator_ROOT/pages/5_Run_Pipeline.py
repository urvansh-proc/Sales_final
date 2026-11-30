import io
import time

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Run Pipeline",
    page_icon="🚀",
    layout="wide"
)

from config.settings import JOB_ID, OUTPUT_PATH
from backend.databricks_client import get_client, download_bytes, list_directory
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


def _state_name(value) -> str:
    """Turn SDK enums like RunLifeCycleState.RUNNING into 'RUNNING'."""
    if value is None:
        return ""
    return getattr(value, "value", str(value))


def show_output():
    st.divider()
    st.subheader("📊 Pipeline Output")

    try:
        csv_path = None
        for file in list_directory(OUTPUT_PATH):
            if file.name.endswith(".csv"):
                csv_path = file.path
                break

        if csv_path is None:
            st.error("No CSV file found in the output folder.")
            return

        pdf = pd.read_csv(io.BytesIO(download_bytes(csv_path)))

        st.success(f"Loaded {len(pdf)} records")
        st.dataframe(pdf, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇ Download Output CSV",
            pdf.to_csv(index=False),
            file_name="sales_crediting_output.csv",
            mime="text/csv",
            use_container_width=True,
        )

    except Exception as e:
        st.error(f"Unable to load output:\n\n{e}")


if st.button("🚀 Run Pipeline", use_container_width=True):

    w = get_client()

    try:
        run = w.jobs.run_now(job_id=int(JOB_ID))
    except Exception as e:
        st.error(f"❌ Could not start the job: {e}")
        st.stop()

    status_message = st.empty()
    pipeline_status = st.empty()
    timer = st.empty()
    progress = st.progress(0)

    status_message.info(f"🚀 Pipeline Started\n\nRun ID: {run.run_id}")

    start_time = time.time()

    while True:

        job = w.jobs.get_run(run.run_id)

        state = _state_name(job.state.life_cycle_state)
        result = _state_name(job.state.result_state)

        elapsed = int(time.time() - start_time)
        timer.caption(f"⏱ Elapsed Time : {elapsed // 60:02d}:{elapsed % 60:02d}")

        if state in ("PENDING", "QUEUED", "BLOCKED", "WAITING_FOR_RETRY"):

            progress.progress(10)
            pipeline_status.info("⏳ Waiting for compute...")

        elif state == "RUNNING":

            progress.progress(60)
            pipeline_status.info("🚀 Pipeline Running...")

        elif state == "TERMINATING":

            progress.progress(90)
            pipeline_status.info("⚙️ Finalizing Output...")

        elif state in ("TERMINATED", "SKIPPED", "INTERNAL_ERROR"):

            progress.progress(100)

            if result == "SUCCESS":

                status_message.success(
                    f"✅ Pipeline Completed Successfully!\n\nRun ID: {run.run_id}"
                )
                pipeline_status.success("🎉 Pipeline Finished Successfully!")

                show_output()

            else:
                status_message.error(
                    f"❌ Pipeline Failed\n\nRun ID: {run.run_id}"
                )
                pipeline_status.error(f"Result : {result or state}")

            break

        time.sleep(3)
