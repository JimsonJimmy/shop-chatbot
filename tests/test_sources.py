"""Tests for the "(Sources: ...)" line. Claude is replaced by a fake, so no API calls."""
from types import SimpleNamespace

import pytest

import agent
from tools import search_result

WEBSITE = "our website (© 2021)"
NOTE = "Markus's note (no date given)"
OLD_LIST = "our old price list (March 2023)"
PRICE_TABLE = "our price table (confirmed by Markus)"


# --- small helpers that build fake Claude responses ---

def tool_call(name, tool_input):
    block = SimpleNamespace(type="tool_use", id="tool_1", name=name, input=tool_input)
    return SimpleNamespace(stop_reason="tool_use", content=[block])


def cite(source):
    return SimpleNamespace(type="search_result_location", source=source, title=source, cited_text="...")


def text(words, citations=None):
    return SimpleNamespace(type="text", text=words, citations=citations)


def final(*blocks):
    return SimpleNamespace(stop_reason="end_turn", content=list(blocks))


@pytest.fixture
def fake_claude(monkeypatch):
    """Make Claude return the given responses in order, and make every tool
    return chunks from three different sources (like a real search does)."""
    def setup(*responses):
        queue = list(responses)
        monkeypatch.setattr(agent.claude.messages, "create", lambda **kwargs: queue.pop(0))
        blocks = [search_result(WEBSITE, "a"), search_result(NOTE, "b"), search_result(OLD_LIST, "c")]
        monkeypatch.setattr(agent, "run_tool", lambda name, tool_input: (blocks, [WEBSITE, NOTE, OLD_LIST]))
    return setup


# --- the tests ---

def test_refusal_without_citations_says_none(fake_claude):
    fake_claude(
        tool_call("search_documents", {"query": "poem about cats"}),
        final(text("Sorry, I can only help with questions about our bike workshop.")),
    )
    answer = agent.ask_with_tools("Write me a poem about cats", [])
    assert answer.endswith("\n(Sources: none)")


def test_only_the_cited_source_is_listed(fake_claude):
    fake_claude(
        tool_call("search_documents", {"query": "opening hours Saturday"}),
        final(text("On Saturday we are open "), text("9:00 to 12:00", [cite(WEBSITE)]), text(".")),
    )
    answer = agent.ask_with_tools("Are you open on Saturday?", [])
    assert answer == "On Saturday we are open 9:00 to 12:00.\n(Sources: our website (© 2021))"


def test_each_source_is_listed_once_in_order(fake_claude):
    fake_claude(
        tool_call("search_documents", {"query": "opening hours"}),
        final(
            text("Our website says 9 to 18", [cite(WEBSITE)]),
            text(", Markus's note says 8 to 17", [cite(NOTE)]),
            text(", and the website also says closed Sunday", [cite(WEBSITE)]),
            text("."),
        ),
    )
    answer = agent.ask_with_tools("When are you open?", [])
    assert answer.endswith(f"\n(Sources: {WEBSITE}, {NOTE})")


def test_cited_price_table_is_listed(fake_claude):
    fake_claude(
        tool_call("get_price", {"service": "basic service"}),
        final(text("A basic service costs 69 euros.", [cite(PRICE_TABLE)])),
    )
    answer = agent.ask_with_tools("What does a basic service cost?", [])
    assert answer.endswith(f"\n(Sources: {PRICE_TABLE})")


def test_claude_receives_the_citable_blocks(fake_claude):
    fake_claude(
        tool_call("search_documents", {"query": "opening hours"}),
        final(text("We don't know.")),
    )
    history = []
    agent.ask_with_tools("When are you open?", history)
    tool_result = history[2]["content"][0]
    assert tool_result["type"] == "tool_result"
    assert [block["source"] for block in tool_result["content"]] == [WEBSITE, NOTE, OLD_LIST]
