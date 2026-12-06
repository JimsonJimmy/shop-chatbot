import pytest
from tools import get_price, run_tool, search_documents, SOURCE_LABELS


# --- get_price: the price table ---

def test_known_price():
    assert "69 euros" in get_price("basic service")


def test_input_is_cleaned():
    assert get_price("  Basic Service ") == get_price("basic service")


@pytest.mark.parametrize("service, price", [
    ("flat tire rear", "22 euros"),
    ("full service", "99 euros"),
    ("kids bike service", "39 euros"),
    ("winter storage", "45 euros"),
])
def test_prices_match_the_board(service, price):
    assert price in get_price(service)


def test_unknown_service_is_not_guessed():
    result = get_price("helmet")
    assert "No price listed" in result
    assert "Markus" in result


# --- run_tool: the dispatcher ---

def test_run_tool_returns_result_and_source():
    result, labels = run_tool("get_price", {"service": "basic service"})
    # The result is a list of search_result blocks, so Claude can cite it.
    assert len(result) == 1
    block = result[0]
    assert block["type"] == "search_result"
    assert block["source"] == "our price table (confirmed by Markus)"
    assert "69 euros" in block["content"][0]["text"]
    assert labels == ["our price table (confirmed by Markus)"]


def test_unknown_tool_is_refused():
    result, labels = run_tool("delete_everything", {})
    assert "Unknown tool" in result
    assert labels == []


def test_missing_input_raises_an_error():
    # This crash is why Guard 4 in agent.py exists.
    with pytest.raises(KeyError):
        run_tool("get_price", {})


# --- search_documents: the document search ---

def test_search_returns_text_and_known_labels():
    blocks, labels = search_documents("opening hours Saturday")
    text = " ".join(block["content"][0]["text"] for block in blocks)
    assert "Saturday" in text
    assert len(labels) >= 1
    for label in labels:
        assert label in SOURCE_LABELS.values()
    # Every chunk is a citable block labelled with its customer-facing source.
    for block in blocks:
        assert block["type"] == "search_result"
        assert block["source"] in SOURCE_LABELS.values()
        assert block["citations"] == {"enabled": True}


def test_winter_storage_has_no_parts_note():
    assert "parts" not in get_price("winter storage")