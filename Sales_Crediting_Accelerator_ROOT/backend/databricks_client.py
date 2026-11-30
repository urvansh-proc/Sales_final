"""
Single shared Databricks WorkspaceClient + small helpers for Volume files.

Inside Databricks Apps the client authenticates automatically as the app's
service principal (DATABRICKS_HOST / CLIENT_ID / CLIENT_SECRET are injected
by the platform), so no tokens or VS Code profiles are needed.
"""

import io
import json

import streamlit as st
from databricks.sdk import WorkspaceClient


@st.cache_resource(show_spinner=False)
def get_client() -> WorkspaceClient:
    """Create the WorkspaceClient once per app process and reuse it."""
    return WorkspaceClient()


def upload_bytes(path: str, data: bytes, overwrite: bool = True) -> str:
    """Upload raw bytes to a Unity Catalog Volume path."""
    get_client().files.upload(path, io.BytesIO(data), overwrite=overwrite)
    return path


def upload_json(path: str, payload: dict) -> str:
    """Upload a dict as pretty-printed JSON to a Volume path."""
    return upload_bytes(path, json.dumps(payload, indent=4).encode("utf-8"))


def download_bytes(path: str) -> bytes:
    """Download a file from a Volume path."""
    return get_client().files.download(path).contents.read()


def list_directory(path: str):
    """List files in a Volume directory."""
    return list(get_client().files.list_directory_contents(path))
