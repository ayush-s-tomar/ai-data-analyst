"""Check that figures quoted in an explanation also appear in the printed output (no Streamlit imports).

This is a safety net, not a proof: it looks for each number, allowing for rounding, percentages (0.25 vs 25%),
K/M/B suffixes and scientific notation. Small integers, years, list numbers and numbers from the question,
the code or the dataset size are ignored.
"""
from __future__ import annotations

import re

_SCIENTIFIC = re.compile(r"(?<![\w.])\d+(?:\.\d+)?[eE][+-]?\d+(?![\w])")
_PLAIN = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(%|[kKmMbB]\b)?(?![\w])")
_LIST_MARKER = re.compile(r"(?m)^\s*(?:[-*]\s+)?\d+[.)]\s+")
_MULTIPLIERS = {"k": 1e3, "m": 1e6, "b": 1e9}


def _numbers(text: str) -> list:
    """(value, unit, is_percent, text) for each number. `unit` is the size of the last written digit."""
    text = text or ""
    found = []
    for match in _SCIENTIFIC.finditer(text):
        found.append((float(match.group(0)), 0.0, False, match.group(0)))
    text = _SCIENTIFIC.sub(" ", text)
    for match in _PLAIN.finditer(text):
        whole, fraction, suffix = match.group(1), match.group(2) or "", match.group(3) or ""
        multiplier = 1.0 if suffix in ("", "%") else _MULTIPLIERS[suffix.lower()]
        decimals = len(fraction) - 1 if fraction else 0
        value = float(whole.replace(",", "") + fraction) * multiplier
        found.append((value, (10.0 ** -decimals) * multiplier, suffix == "%", match.group(0)))
    return found


def _matches(value: float, unit: float, percent: bool, candidates) -> bool:
    tolerance = unit / 2 * 1.0001 + 1e-9
    scales = (1.0, 100.0) if percent else (1.0,)
    return any(abs(value - abs(c) * scale) <= tolerance for c in candidates for scale in scales)


def _trivial(value: float, unit: float, percent: bool) -> bool:
    if percent or unit != 1:
        return False
    return 0 <= value <= 10 or 1900 <= value <= 2100


def check_figures(explanation: str, output: str, question: str = "", code: str = "", facts=()) -> dict:
    """{'checked', 'total', 'unverified'}: how many distinct figures were quoted and which are not in the output."""
    quoted = _numbers(_LIST_MARKER.sub("", explanation or ""))
    seen, unverified = set(), []
    if not (output or "").strip():
        return {"checked": False, "total": 0, "unverified": []}
    in_output = [value for value, _u, _p, _t in _numbers(output)]
    allowed = [value for value, _u, _p, _t in _numbers(question)] + [v for v, _u, _p, _t in _numbers(code)]
    allowed += [float(f) for f in facts]
    for value, unit, percent, text in quoted:
        if _trivial(value, unit, percent) or text in seen:
            continue
        seen.add(text)
        if not (_matches(value, unit, percent, in_output) or _matches(value, unit, percent, allowed)):
            unverified.append(text)
    return {"checked": bool(seen), "total": len(seen), "unverified": unverified}
