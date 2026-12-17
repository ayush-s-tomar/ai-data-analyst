"""Which dataset columns a piece of generated code refers to (no Streamlit imports)."""
from __future__ import annotations

import ast


def columns_used(code: str, columns) -> list:
    """Column names the code mentions as a string ('region') or as df.region, in order of first use."""
    names = {str(column) for column in columns}
    try:
        tree = ast.parse(code or "")
    except SyntaxError:
        return []
    hits = []
    for node in ast.walk(tree):
        text = None
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            text = node.value
        elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "df":
            text = node.attr
        if text in names:
            hits.append((getattr(node, "lineno", 0), getattr(node, "col_offset", 0), text))
    ordered = []
    for _line, _col, text in sorted(hits):
        if text not in ordered:
            ordered.append(text)
    return ordered
