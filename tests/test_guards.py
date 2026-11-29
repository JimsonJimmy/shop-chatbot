from agent import ask_with_tools, MAX_QUESTION_LENGTH


def test_too_long_message_is_refused_without_calling_claude():
    history = []
    answer = ask_with_tools("a" * (MAX_QUESTION_LENGTH + 1), history)
    assert "too long" in answer
    assert history == []
