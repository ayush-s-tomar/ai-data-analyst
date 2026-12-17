"""Pure helpers for exporting data (no Streamlit imports)."""
from __future__ import annotations

import io
import os
import re

import pandas as pd

EXCEL_MAX_ROWS = 1_000_000


def export_name(filename, suffix: str) -> str:
    """A safe download file stem such as 'My-Sales-2024-data'."""
    stem = os.path.splitext(os.path.basename(filename or "data"))[0]
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", stem).strip("-._") or "data"
    return f"{stem}-{suffix}"


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    """UTF-8 CSV with a byte-order mark so Excel opens accents and symbols correctly."""
    return df.to_csv(index=False).encode("utf-8-sig")


def to_excel_bytes(df: pd.DataFrame, sheet_name: str = "Data") -> bytes:
    """An .xlsx file; cells Excel cannot store (such as lists) are written as text."""
    def write(frame):
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            frame.to_excel(writer, index=False, sheet_name=sheet_name)
        return buffer.getvalue()

    try:
        return write(df)
    except (TypeError, ValueError):
        return write(df.astype(str))
