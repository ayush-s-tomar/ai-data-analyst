"""Pure helpers for exploring a dataset without the model (no Streamlit imports)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from ui_helpers import human_dtype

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


def format_number(value: float) -> str:
    """Readable number: thousands separators for big values, 4 significant digits for small ones."""
    if abs(value) >= 1000:
        return f"{value:,.0f}"
    return f"{value:.4g}"


def _distinct(series: pd.Series) -> int:
    try:
        return int(series.nunique())
    except TypeError:  # unhashable cells such as lists
        return int(series.astype(str).nunique())


def numeric_histogram(series: pd.Series, bins: int = 20) -> pd.DataFrame:
    """Row counts per bin, indexed by the bin midpoint so charts keep the numeric order."""
    values = pd.to_numeric(series, errors="coerce").dropna()
    if values.empty:
        return pd.DataFrame({"Rows": []})
    counts, edges = np.histogram(values, bins=bins)
    midpoints = (edges[:-1] + edges[1:]) / 2
    frame = pd.DataFrame({"Rows": counts}, index=pd.Index(midpoints, name="value"))
    return frame


def top_values(series: pd.Series, top: int = 10) -> pd.DataFrame:
    """The most common values with their row counts and share of all rows (missing shown as its own value)."""
    counts = series.astype("string").fillna("(missing)").value_counts().head(top)
    total = len(series) or 1
    shares = np.round(counts.to_numpy(dtype=float) / total * 100, 1)
    return pd.DataFrame({"Value": [str(v) for v in counts.index],
                         "Rows": counts.to_numpy(dtype=int), "Share": shares})


def column_stats(series: pd.Series) -> dict:
    """Type, size and a headline figure for one column."""
    kind = human_dtype(series)
    stats = {"type": kind, "rows": int(len(series)), "missing": int(series.isna().sum()), "unique": _distinct(series)}
    if kind == "number":
        values = pd.to_numeric(series, errors="coerce").dropna()
        if len(values):
            stats.update(minimum=float(values.min()), maximum=float(values.max()), mean=float(values.mean()),
                         median=float(values.median()), std=float(values.std()) if len(values) > 1 else 0.0)
            stats["headline"] = ("Mean", format_number(stats["mean"]))
    elif kind == "date":
        values = series.dropna()
        if len(values):
            stats["headline"] = ("Latest", str(values.max())[:10])
    else:
        top = top_values(series, 1)
        if len(top):
            stats["headline"] = ("Most common", str(top["Value"].iloc[0]))
    stats.setdefault("headline", ("Most common", "n/a"))
    return stats


def stats_table(stats: dict) -> pd.DataFrame:
    """Summary statistics as a two-column table (numeric columns only, otherwise empty)."""
    if "mean" not in stats:
        return pd.DataFrame({"Statistic": [], "Value": []})
    rows = [("Minimum", stats["minimum"]), ("Maximum", stats["maximum"]), ("Mean", stats["mean"]),
            ("Median", stats["median"]), ("Std deviation", stats["std"])]
    return pd.DataFrame({"Statistic": [r[0] for r in rows], "Value": [format_number(r[1]) for r in rows]})


def missing_by_column(df: pd.DataFrame) -> pd.DataFrame:
    """Columns that have missing values, worst first."""
    counts = df.isna().sum()
    counts = counts[counts > 0].sort_values(ascending=False)
    total = len(df) or 1
    return pd.DataFrame({"Column": [str(c) for c in counts.index], "Missing": counts.to_numpy(dtype=int),
                         "Percent": np.round(counts.to_numpy(dtype=float) / total * 100, 1)})


def correlation_matrix(df: pd.DataFrame, max_columns: int = 12) -> pd.DataFrame:
    """Pairwise correlations of the numeric columns that vary (empty when fewer than two qualify)."""
    numeric = df.select_dtypes("number")
    numeric = numeric.loc[:, numeric.nunique() > 1].iloc[:, :max_columns]
    if numeric.shape[1] < 2:
        return pd.DataFrame()
    return numeric.corr().round(2)


def describe_correlation(r: float) -> str:
    """Plain-English strength and direction of a correlation coefficient."""
    size = abs(r)
    strength = ("very weak" if size < 0.2 else "weak" if size < 0.4 else "moderate" if size < 0.6
                else "strong" if size < 0.8 else "very strong")
    direction = "positive" if r > 0 else "negative" if r < 0 else ""
    return f"{strength} {direction}".strip()


def top_correlations(corr: pd.DataFrame, n: int = 5) -> list:
    """The strongest column pairs as readable sentences."""
    names = list(corr.columns)
    pairs = []
    for i, first in enumerate(names):
        for second in names[i + 1:]:
            r = float(corr.loc[first, second])
            pairs.append((abs(r), first, second, r))
    pairs.sort(key=lambda p: -p[0])
    return [f"{a} and {b}: {r:+.2f} ({describe_correlation(r)})" for _size, a, b, r in pairs[:n]]
