import io
import os

import pandas as pd

from backend.databricks_client import upload_bytes
from config.settings import UPLOAD_FOLDER


# ==========================================================
# Read an uploaded file into a DataFrame
# ==========================================================

def _read_uploaded_file(uploaded_file) -> pd.DataFrame:

    extension = uploaded_file.name.split(".")[-1].lower()

    uploaded_file.seek(0)

    if extension == "csv":
        df = pd.read_csv(uploaded_file)

    elif extension == "xlsx":
        df = pd.read_excel(uploaded_file, engine="openpyxl")

    else:
        raise ValueError(f"Unsupported file type: {extension}")

    uploaded_file.seek(0)

    return df


# ==========================================================
# Upload File to Volume (always stored as CSV)
# ==========================================================

def save_uploaded_file(uploaded_file) -> str:

    filename = os.path.splitext(uploaded_file.name)[0]

    volume_file_path = f"{UPLOAD_FOLDER}/{filename}.csv"

    df = _read_uploaded_file(uploaded_file)

    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)

    upload_bytes(volume_file_path, csv_buffer.getvalue().encode("utf-8"))

    return volume_file_path


# ==========================================================
# Read Metadata
# ==========================================================

def get_file_metadata(uploaded_file) -> dict:

    df = _read_uploaded_file(uploaded_file)

    return {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": [str(c) for c in df.columns],
        "file_size_mb": round(len(uploaded_file.getvalue()) / (1024 * 1024), 2),
    }
