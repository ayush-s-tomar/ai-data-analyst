"""Save and load an analysis: the questions asked, never any data (no Streamlit imports)."""
from __future__ import annotations

import json

from limits import clean_question
from ui_helpers import ERROR_PREFIX

FORMAT_VERSION = 1
MAX_QUESTIONS = 30
MAX_CHARS = 200_000


def build_analysis(filename, columns, messages, app_version) -> dict:
    """The questions that got a real answer, in order, plus the dataset's name and column names."""
    marker = ERROR_PREFIX.strip()
    questions = []
    for i, message in enumerate(messages):
        if message.get("role") != "user" or i + 1 >= len(messages):
            continue
        reply = messages[i + 1]
        if reply.get("role") != "assistant" or reply.get("content", "").startswith(marker):
            continue
        question = clean_question(message.get("content", ""))
        if question and (not questions or questions[-1] != question):
            questions.append(question)
    return {"format": FORMAT_VERSION, "app_version": str(app_version),
            "dataset": {"filename": str(filename or ""), "columns": [str(c) for c in columns]},
            "questions": questions[:MAX_QUESTIONS]}


def dumps(analysis: dict) -> str:
    return json.dumps(analysis, indent=2, ensure_ascii=False)


def loads(text: str) -> dict:
    """Parse and validate an analysis file. Raises ValueError with a message that is safe to show."""
    if len(text) > MAX_CHARS:
        raise ValueError("the file is too large")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("it is not valid JSON") from exc
    if not isinstance(data, dict) or data.get("format") != FORMAT_VERSION:
        raise ValueError("it is not an analysis file from this app")
    questions = data.get("questions")
    if (not isinstance(questions, list) or not questions or len(questions) > MAX_QUESTIONS
            or not all(isinstance(q, str) and q.strip() for q in questions)):
        raise ValueError("the question list is missing or invalid")
    dataset = data.get("dataset") if isinstance(data.get("dataset"), dict) else {}
    columns = dataset.get("columns", [])
    if not isinstance(columns, list) or not all(isinstance(c, str) for c in columns):
        raise ValueError("the column list is invalid")
    return {"format": FORMAT_VERSION, "app_version": str(data.get("app_version", "")),
            "dataset": {"filename": str(dataset.get("filename", "")), "columns": columns},
            "questions": [clean_question(q) for q in questions]}


def compatibility(analysis: dict, df_columns) -> dict:
    """Columns the saved analysis used that the current data does not have."""
    present = {str(c) for c in df_columns}
    return {"missing": [c for c in analysis["dataset"]["columns"] if c not in present]}
