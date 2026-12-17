"""Pure helpers for the Streamlit UI (no Streamlit imports, so they can be unit-tested)."""
from __future__ import annotations

import re

import pandas as pd

FORMAT_CHIPS = ["CSV", "Excel", "JSON", "PDF", "Parquet", "XML", "SQLite", "ODS", "Feather", "TSV"]

STEPS = (
    ("1. Upload", "Drop a CSV, Excel, JSON, PDF and more, or start with the built-in sample data."),
    ("2. Ask", "Type a question the way you would ask a colleague."),
    ("3. Get answers", "The AI writes code, runs it in a sandbox and explains the real output."),
)

TRUST_POINTS = (
    ":material/shield: Generated code runs in a restricted sandbox",
    ":material/visibility_off: Mask sensitive columns before anything is sent",
    ":material/fact_check: Explanations come from the real printed output",
    ":material/download: Export the report and the code",
)

ERROR_PREFIX = "\u26a0\ufe0f "


def suggest_questions(df: pd.DataFrame) -> list:
    """Build starter questions from the uploaded file's own columns."""
    numeric = list(df.select_dtypes("number").columns)
    categorical = [c for c in df.columns
                   if c not in numeric and 1 < df[c].nunique() <= 20 and "date" not in str(c).lower()]
    date_cols = [c for c in df.columns
                 if "date" in str(c).lower() or str(df[c].dtype).startswith("datetime")]
    ideas = []
    if numeric and categorical:
        ideas.append(f"Show a bar chart of total {numeric[0]} by {categorical[0]}")
    if numeric and date_cols:
        ideas.append(f"Show the monthly trend of {numeric[0]} as a line chart")
    if numeric:
        ideas.append(f"Show the top 5 rows by {numeric[0]}")
    if len(numeric) >= 2:
        ideas.append(f"Is there a relationship between {numeric[0]} and {numeric[1]}?")
    ideas.append("Summarise this dataset and flag anything unusual")
    return ideas[:5]


def human_dtype(series: pd.Series) -> str:
    """A plain-English type label for a column."""
    if pd.api.types.is_bool_dtype(series):
        return "yes/no"
    if pd.api.types.is_numeric_dtype(series):
        return "number"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "date"
    return "text"


def _safe_nunique(series: pd.Series) -> int:
    try:
        return int(series.nunique())
    except TypeError:  # unhashable cells such as lists
        return int(series.astype(str).nunique())


def column_summary(df: pd.DataFrame) -> pd.DataFrame:
    """One row per column: name, plain-English type, distinct values, missing values."""
    return pd.DataFrame({
        "Column": [str(c) for c in df.columns],
        "Type": [human_dtype(df[c]) for c in df.columns],
        "Unique": [_safe_nunique(df[c]) for c in df.columns],
        "Missing": [int(df[c].isna().sum()) for c in df.columns],
    })


def dataset_card(df: pd.DataFrame, filename: str, filetype: str) -> dict:
    """Headline numbers for the dataset header."""
    total = int(df.shape[0] * df.shape[1])
    missing = int(df.isna().sum().sum())
    kinds = [human_dtype(df[c]) for c in df.columns]
    return {
        "filename": filename,
        "filetype": filetype,
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "missing_cells": missing,
        "missing_pct": round(100 * missing / total, 1) if total else 0.0,
        "numeric_columns": kinds.count("number"),
        "text_columns": kinds.count("text"),
        "date_columns": kinds.count("date"),
    }


def _message(role: str, content: str, **extra) -> dict:
    base = {"role": role, "content": content, "charts": [], "code_output": "", "code_error": None, "has_code": False}
    base.update(extra)
    return base


def initial_message(text: str) -> dict:
    return _message("assistant", text, is_initial=True)


def user_message(text: str) -> dict:
    return _message("user", text)


def assistant_message(result: dict) -> dict:
    return _message("assistant", result["content"], charts=result["charts"], code_output=result["code_output"],
                    code_error=result["code_error"], has_code=result["has_code"], is_initial=False)


def error_message(exc, retry=None) -> dict:
    """A chat notice for a failed answer; `retry` holds the question when trying again makes sense."""
    extra = {"retry": retry} if retry else {}
    return _message("assistant", f"{ERROR_PREFIX}{exc}", **extra)


def is_error(message: dict) -> bool:
    return message.get("role") == "assistant" and message.get("content", "").startswith(ERROR_PREFIX.strip())


def api_history(messages: list) -> list:
    """Messages to send back to the model: no summary card, no error notices."""
    marker = ERROR_PREFIX.strip()
    return [
        {"role": m["role"], "content": m["content"]}
        for m in messages
        if not m.get("is_initial") and m["role"] in ("user", "assistant") and not m["content"].startswith(marker)
    ]


_ANALYSIS = re.compile(r"\*\*Analysis:\*\*\s*(.*?)\n\s*\n```", re.DOTALL)
_CODE = re.compile(r"```(?:python|py)?[ \t]*\r?\n(.*?)```", re.DOTALL)
_INTERPRETATION = re.compile(r"\*\*Interpretation:\*\*\s*(.*)\Z", re.DOTALL)


def _first_group(pattern, text):
    match = pattern.search(text or "")
    return match.group(1).strip() if match else ""


def split_answer(content):
    """Split an assistant answer into approach, code and interpretation (summary falls back to the whole text)."""
    interpretation = _first_group(_INTERPRETATION, content)
    summary = interpretation or _CODE.sub("", content or "").strip() or (content or "")
    return {
        "analysis": _first_group(_ANALYSIS, content),
        "code": _first_group(_CODE, content),
        "interpretation": interpretation,
        "summary": summary,
    }


def last_exchange(messages):
    """The latest (question, answer message) pair when the chat ends with a normal answer, else None."""
    if len(messages) < 3:
        return None
    question, answer = messages[-2], messages[-1]
    if question["role"] != "user" or answer["role"] != "assistant" or answer.get("is_initial"):
        return None
    if answer["content"].startswith(ERROR_PREFIX.strip()):
        return None
    return question["content"], answer


def clear_conversation(messages):
    """Keep only the dataset summary card; drop every question and answer."""
    return [m for m in messages if m.get("is_initial")]


ANALYSIS_STEPS = (
    "Write code for your question",
    "Run it in the sandbox",
    "Explain the real output",
)

APP_CSS = (
    ".block-container { padding-top: 2rem; }"
    "@media (max-width: 640px) { .block-container { padding: 1rem 0.75rem 6rem; } }"
    ".stButton > button, .stDownloadButton > button { white-space: normal; height: auto; min-height: 2.5rem; }"
    "button:focus-visible, [role='tab']:focus-visible { outline: 3px solid #2563eb; outline-offset: 2px; }"
)
