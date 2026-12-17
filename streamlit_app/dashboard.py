"""Pinned answers for the session dashboard (no Streamlit imports)."""
from __future__ import annotations

import base64
import html

MAX_PINS = 12

STYLE = (
    "<style>body{font-family:system-ui,sans-serif;max-width:900px;margin:2rem auto;padding:0 1rem;color:#0f172a}"
    ".card{border:1px solid #cbd5e1;border-radius:8px;padding:1rem;margin:1rem 0}"
    ".summary{white-space:pre-wrap}img{max-width:100%}</style>"
)


def make_pin(question, summary, charts) -> dict:
    return {"question": (question or "").strip() or "Analysis", "summary": (summary or "").strip(),
            "charts": list(charts or [])}


def is_pinned(pins: list, pin: dict) -> bool:
    return any(p["question"] == pin["question"] and p["summary"] == pin["summary"] for p in pins)


def add_pin(pins: list, pin: dict) -> str:
    """Add a pin unless it is a duplicate or the dashboard is full. Returns 'added', 'duplicate' or 'full'."""
    if is_pinned(pins, pin):
        return "duplicate"
    if len(pins) >= MAX_PINS:
        return "full"
    pins.append(pin)
    return "added"


def remove_pin(pins: list, index: int) -> None:
    if 0 <= index < len(pins):
        del pins[index]


def build_dashboard_html(filename, pins: list) -> str:
    """A standalone page with every pinned answer; all text is escaped and charts are embedded."""
    title = html.escape(f"Dashboard: {filename or 'dataset'}")
    parts = ["<!DOCTYPE html>", '<html lang="en"><head><meta charset="utf-8">', f"<title>{title}</title>", STYLE,
             "</head><body>", f"<h1>{title}</h1>"]
    for pin in pins:
        parts.append('<section class="card">')
        parts.append(f"<h2>{html.escape(pin['question'])}</h2>")
        parts.append(f'<p class="summary">{html.escape(pin["summary"])}</p>')
        for chart in pin["charts"]:
            encoded = base64.b64encode(chart).decode("ascii")
            parts.append(f'<img alt="Chart" src="data:image/png;base64,{encoded}">')
        parts.append("</section>")
    parts.append("</body></html>")
    return "\n".join(parts)
