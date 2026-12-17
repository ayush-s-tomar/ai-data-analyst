from cache import AnswerCache
from limits import FREE_QUESTIONS_PER_SESSION, questions_left
from ui_helpers import assistant_message, clear_conversation, initial_message, user_message

ANSWER = {"content": "x", "charts": [], "code_output": "", "code_error": None, "has_code": False}


def test_questions_left_counts_down_and_never_goes_negative():
    assert questions_left(0, False) == FREE_QUESTIONS_PER_SESSION
    assert questions_left(5, False) == FREE_QUESTIONS_PER_SESSION - 5
    assert questions_left(FREE_QUESTIONS_PER_SESSION + 3, False) == 0


def test_own_key_has_no_limit():
    assert questions_left(1000, True) is None


def test_cache_discard_removes_one_entry_and_ignores_unknown_keys():
    cache = AnswerCache()
    cache.put("a", 1)
    cache.put("b", 2)
    cache.discard("a")
    cache.discard("missing")
    assert cache.get("a") is None and cache.get("b") == 2


def test_clear_conversation_keeps_only_the_summary_card():
    msgs = [initial_message("summary"), user_message("q"), assistant_message(ANSWER)]
    cleared = clear_conversation(msgs)
    assert len(cleared) == 1 and cleared[0]["is_initial"] is True
    assert len(msgs) == 3
