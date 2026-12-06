import chromadb

PRICES = {
    "flat tire front": "18 euros",
    "flat tire rear": "22 euros",
    "flat tire rear (hub gears)": "30 euros",
    "brake pads per wheel": "25 euros + parts",
    "gear adjustment": "18 euros",
    "chain": "18 euros + parts",
    "basic service": "69 euros",
    "full service": "99 euros",
    "kids bike service": "39 euros",
    "e-bike service": "109 euros",
    "winter storage": "45 euros",
}


def get_price(service):
    key = service.lower().strip()
    if key in PRICES:
        if key == "winter storage":
            note = "price includes VAT"
        else:
            note = "prices include VAT, parts extra"
        return f"{key}: {PRICES[key]} ({note})"
    return f"No price listed for '{service}'. Please ask Markus."

SOURCE_LABELS = {
    "price_board.txt": "our price board (spring 2026)",
    "price_list_2023.pdf": "our old price list (March 2023)",
    "markus_website.html": "our website (© 2021)",
    "markus_note.txt": "Markus's note (no date given)",
}

PRICE_TABLE_LABEL = "our price table (confirmed by Markus)"

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(name="shop")


def search_result(label, text):
    # One piece of tool output that Claude can cite. When the answer uses it,
    # the API adds a citation whose "source" is this label.
    return {
        "type": "search_result",
        "source": label,
        "title": label,
        "content": [{"type": "text", "text": text}],
        "citations": {"enabled": True},
    }


def search_documents(query):
    results = collection.query(query_texts=[query], n_results=5)
    blocks = []
    labels = []
    for i in range(5):
        source = results["metadatas"][0][i]["source"]
        label = SOURCE_LABELS.get(source, source)
        blocks.append(search_result(label, results["documents"][0][i]))
        if label not in labels:
            labels.append(label)
    return blocks, labels


TOOLS = [
    {
        "name": "get_price",
        "description": "Look up the exact current price of one service in the price table that Markus confirmed. Use this first for any question about what a service costs.",
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {
                    "type": "string",
                    "description": "The service name, exactly one of: flat tire front, flat tire rear, flat tire rear (hub gears), brake pads per wheel, gear adjustment, chain, basic service, full service, kids bike service, e-bike service, winter storage",
                }
            },
            "required": ["service"],
        },
    },
    {
        "name": "search_documents",
        "description": "Search the shop's documents (Markus's note, the website, the price board and an old price list) for opening hours, services, brands, rules and anything else. Use this for every question that is not only about the price of a listed service, and when get_price has no price.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "A short search phrase, for example: opening hours Saturday",
                }
            },
            "required": ["query"],
        },
    },
]


def run_tool(name, tool_input):
    if name == "get_price":
        price = get_price(tool_input["service"])
        return [search_result(PRICE_TABLE_LABEL, price)], [PRICE_TABLE_LABEL]
    if name == "search_documents":
        return search_documents(tool_input["query"])
    return f"Unknown tool: {name}", []