from errors import AUTH, GENERIC, describe_error
from ui_helpers import ERROR_PREFIX, error_message, is_error, user_message


class LLMError(Exception):
    """Stand-in with the same class name as the app's own error."""


def test_unexpected_errors_never_leak_details():
    info = describe_error(ValueError("secret path C:/users/x"))
    assert info == {"kind": "unexpected", "text": GENERIC, "retryable": True}


def test_service_messages_are_passed_through_and_classified():
    quota = describe_error(LLMError("The daily free quota for the AI service is used up. Try again in about 8m."))
    assert quota["kind"] == "quota" and "8m" in quota["text"] and quota["retryable"]
    assert describe_error(LLMError("The AI service is rate-limited right now."))["kind"] == "rate_limit"
    assert describe_error(LLMError("Could not reach the AI service."))["kind"] == "network"
    assert describe_error(LLMError("The AI service returned an error (HTTP 500)."))["kind"] == "service"


def test_rejected_keys_are_not_retryable():
    info = describe_error(LLMError("The AI service returned an error (HTTP 401). Please try again."))
    assert info == {"kind": "auth", "text": AUTH, "retryable": False}


def test_error_messages_carry_the_question_to_retry():
    plain = error_message("boom")
    assert plain["content"] == ERROR_PREFIX + "boom" and "retry" not in plain
    assert error_message("boom", retry="total revenue?")["retry"] == "total revenue?"


def test_is_error_only_matches_assistant_error_notices():
    assert is_error(error_message("boom"))
    assert not is_error(user_message("hello"))
    assert not is_error({"role": "assistant", "content": "All good"})
