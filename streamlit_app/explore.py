"""Pure helpers for exploring a dataset without the model (no Streamlit imports)."""
from __future__ import annotations

import pandas as pd

MAX_VIEW_ROWS = 1000


def filter_frame(df: pd.DataFrame, columns, query: str) -> pd.DataFrame:
    """Keep only `columns`, and only rows containing `query` (case-insensitive) in any of them."""
    shown = [c for c in columns if c in df.columns]
    view = df[shown]
    text = (query or "").strip()
    if not text or view.empty or not shown:
        return view
    mask = pd.Series(False, index=view.index)
    for column in shown:
        mask |= view[column].astype("string").str.contains(text, case=False, regex=False, na=False)
    return view[mask]
