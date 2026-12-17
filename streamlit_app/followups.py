"""Follow-up question ideas built from the dataset and the last question (no model calls)."""
from __future__ import annotations

TREND_WORDS = ("trend", "over time", "month", "monthly", "daily", "weekly", "yearly")
OUTLIER_WORDS = ("outlier", "unusual", "anomal")
RELATION_WORDS = ("correlat", "relationship")


def _nunique(series) -> int:
    try:
        return int(series.nunique())
    except TypeError:  # unhashable cells such as lists
        return int(series.astype(str).nunique())


def _has(question: str, words) -> bool:
    return any(word in question for word in words)


def suggest_followups(df, question: str, asked, limit: int = 3) -> list:
    """Up to `limit` new questions, skipping anything already asked or already covered by `question`."""
    q = (question or "").lower()
    numeric = list(df.select_dtypes("number").columns)
    categorical = [c for c in df.columns
                   if c not in numeric and 1 < _nunique(df[c]) <= 20 and "date" not in str(c).lower()]
    date_cols = [c for c in df.columns if "date" in str(c).lower() or str(df[c].dtype).startswith("datetime")]
    mentioned_numeric = [c for c in numeric if str(c).lower() in q]
    mentioned_categorical = [c for c in categorical if str(c).lower() in q]
    target = (mentioned_numeric or numeric or [None])[0]

    ideas = []
    if target:
        other = [c for c in categorical if c not in mentioned_categorical]
        if other:
            ideas.append(f"Break down {target} by {other[0]}")
        if date_cols and not _has(q, TREND_WORDS):
            ideas.append(f"Show how {target} changes over time")
        if not _has(q, OUTLIER_WORDS):
            ideas.append(f"Are there outliers in {target}?")
        if mentioned_categorical:
            ideas.append(f"Which {mentioned_categorical[0]} has the lowest {target}?")
    if len(numeric) >= 2 and not _has(q, RELATION_WORDS):
        ideas.append(f"Is there a relationship between {numeric[0]} and {numeric[1]}?")

    already = {str(a).lower() for a in asked}
    seen, result = set(), []
    for idea in ideas:
        key = idea.lower()
        if key in already or key in seen:
            continue
        seen.add(key)
        result.append(idea)
    return result[:limit]
