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
        return f"{key}: {PRICES[key]} (prices include VAT, parts extra)"
    return f"No price listed for '{service}'. Please ask Markus."



TOOLS = [
    {
        "name": "get_price",
        "description": "Look up the exact price of one service from the shop's confirmed price board. Use this for any question about what a service costs.",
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
    }
]


def run_tool(name, tool_input):
    if name == "get_price":
        return get_price(tool_input["service"])
    return f"Unknown tool: {name}"