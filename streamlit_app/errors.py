"""Turn exceptions into short, friendly messages for visitors (no Streamlit imports)."""
from __future__ import annotations

GENERIC = "Something unexpected went wrong while analysing your data. Try again, or rephrase the question."
AUTH = "The AI service rejected the API key. Check the key in the sidebar, or the app's secrets if you run it yourself."


def describe_error(exc) -> dict:
    """Classify an exception: {'kind', 'text' (safe to show), 'retryable'}. Unknown errors never leak details."""
    if type(exc).__name__ != "LLMError":
        return {"kind": "unexpected", "text": GENERIC, "retryable": True}
    message = str(exc)
    low = message.lower()
    if "http 401" in low or "http 403" in low:
        return {"kind": "auth", "text": AUTH, "retryable": False}
    if "quota" in low:
        kind = "quota"
    elif "rate-limited" in low or "rate limit" in low:
        kind = "rate_limit"
    elif "could not reach" in low:
        kind = "network"
    else:
        kind = "service"
    return {"kind": kind, "text": message, "retryable": True}
