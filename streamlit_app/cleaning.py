"""Pure dataset-cleaning actions (no Streamlit imports).

Each action returns (new_dataframe, number_of_changes) and never modifies its input.
"""
from __future__ import annotations

import pandas as pd

from ui_helpers import human_dtype

HISTORY_LIMIT = 5
NUMBER_STRATEGIES = ("Median", "Mean", "Zero")


def count_duplicates(df: pd.DataFrame) -> int:
    try:
        return int(df.duplicated().sum())
    except TypeError:  # unhashable cells such as lists
        return int(df.astype(str).duplicated().sum())


def drop_duplicate_rows(df: pd.DataFrame):
    try:
        mask = df.duplicated()
    except TypeError:
        mask = df.astype(str).duplicated()
    return df[~mask].reset_index(drop=True), int(mask.sum())


def drop_missing_rows(df: pd.DataFrame, column):
    mask = df[column].isna()
    return df[~mask].reset_index(drop=True), int(mask.sum())


def fill_options(series: pd.Series) -> list:
    kind = human_dtype(series)
    if kind == "number":
        return list(NUMBER_STRATEGIES)
    if kind == "text":
        return ["Most common", "Unknown"]
    return ["Most common"]


def _fill_value(series: pd.Series, strategy: str):
    if strategy in NUMBER_STRATEGIES:
        numbers = pd.to_numeric(series, errors="coerce")
        value = {"Median": numbers.median(), "Mean": numbers.mean(), "Zero": 0}[strategy]
        return None if pd.isna(value) else value
    if strategy == "Unknown":
        return "Unknown"
    try:
        modes = series.dropna().mode()
    except TypeError:  # unhashable cells
        return None
    return modes.iloc[0] if len(modes) else None


def fill_missing(df: pd.DataFrame, column, strategy: str):
    series = df[column]
    missing = int(series.isna().sum())
    value = _fill_value(series, strategy) if missing else None
    if value is None:
        return df.copy(), 0
    out = df.copy()
    out[column] = series.fillna(value)
    return out, missing - int(out[column].isna().sum())


def trim_text(df: pd.DataFrame):
    """Strip leading and trailing spaces from text cells."""
    out = df.copy()
    changed = 0
    for column in out.columns:
        if human_dtype(out[column]) != "text":
            continue
        series = out[column]
        trimmed = series.map(lambda v: v.strip() if isinstance(v, str) else v)
        changed += sum(1 for before, after in zip(series, trimmed) if isinstance(before, str) and before != after)
        out[column] = trimmed
    return out, changed


class CleaningHistory:
    """Undo stack of (description, dataframe-before-the-change), plus the untouched original."""

    def __init__(self, limit: int = HISTORY_LIMIT):
        self.limit = limit
        self.original = None
        self._stack = []

    def push(self, description: str, df_before: pd.DataFrame) -> None:
        if self.original is None:
            self.original = df_before
        self._stack.append((description, df_before))
        del self._stack[:-self.limit]

    def undo(self):
        return self._stack.pop() if self._stack else None

    @property
    def can_undo(self) -> bool:
        return bool(self._stack)

    @property
    def last_description(self) -> str:
        return self._stack[-1][0] if self._stack else ""

    def clear(self) -> None:
        self.original = None
        self._stack.clear()

    def __len__(self) -> int:
        return len(self._stack)
