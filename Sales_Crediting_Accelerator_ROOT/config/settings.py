"""
Central settings for the Sales Crediting Accelerator.

All environment-specific values live here. In Databricks Apps they come from
the `env` section of app.yaml (which is filled from App resources), so nothing
environment-specific is hardcoded in the pages.
"""

import os
from pathlib import Path

# ----------------------------------------------------------
# App root (absolute path, so CSS/asset loading never depends
# on the current working directory)
# ----------------------------------------------------------
APP_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = APP_ROOT / "assets"

# ----------------------------------------------------------
# Unity Catalog Volume
# app.yaml -> VOLUME_ROOT (valueFrom: volume)
# Fallback keeps the original path so nothing breaks if the
# env var is missing.
# ----------------------------------------------------------
VOLUME_ROOT = os.getenv(
    "VOLUME_ROOT",
    "/Volumes/ic_implementation/ic_sales_crediting/sales_crediting",
).rstrip("/")

UPLOAD_FOLDER = f"{VOLUME_ROOT}/uploads"
MANIFEST_PATH = f"{VOLUME_ROOT}/config/upload_manifest.json"
CONFIG_PATH = f"{VOLUME_ROOT}/config/configuration.json"
MAPPING_PATH = f"{VOLUME_ROOT}/mapping/column_mapping.json"
OUTPUT_PATH = f"{VOLUME_ROOT}/output/latest"

# ----------------------------------------------------------
# Databricks Job that runs the crediting notebook
# app.yaml -> JOB_ID (valueFrom: job)
# ----------------------------------------------------------
JOB_ID = os.getenv("JOB_ID", "").strip()

# ----------------------------------------------------------
# Time zone used to show dates and times in the app
# (Databricks stores them in UTC). Override with the
# APP_TIMEZONE env var in app.yaml if needed.
# ----------------------------------------------------------
DISPLAY_TIMEZONE = os.getenv("APP_TIMEZONE", "Asia/Kolkata")
