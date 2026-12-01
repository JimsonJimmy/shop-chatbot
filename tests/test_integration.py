import pytest
from agent import ask_with_tools


def tools_used(history):
    names = []
    for message in history:
        if message["role"] == "assistant" and isinstance(message["content"], list):
            for block in message["content"]:
                if block.type == "tool_use":
                    names.append(block.name)
    return names


@pytest.mark.integration
def test_price_question_goes_through_the_whole_bot():
    history = []
    answer = ask_with_tools("How much is a basic service?", history)

    assert "69" in answer
    assert "our price table" in answer
    assert "get_price" in tools_used(history)
    assert history[0] == {"role": "user", "content": "How much is a basic service?"}
    assert history[-1]["role"] == "assistant"


@pytest.mark.integration
def test_follow_up_uses_the_memory():
    history = []
    ask_with_tools("How much is a basic service?", history)
    answer = ask_with_tools("And the full one?", history)

    assert "99" in answer
