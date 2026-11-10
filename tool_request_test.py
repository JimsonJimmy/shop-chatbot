from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
claude = Anthropic()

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

questions = [
    "How much is a basic service?",
    "Do you sell pizza?",
    "How much is a flat tire on the back wheel?",
]

for q in questions:
    response = claude.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=300,
        tools=TOOLS,
        messages=[{"role": "user", "content": q}],
    )
    print("Q:", q)
    print("stop_reason:", response.stop_reason)
    for block in response.content:
        print("  block type:", block.type)
        if block.type == "text":
            print("    text:", block.text)
        if block.type == "tool_use":
            print("    tool name:", block.name)
            print("    input:", block.input)
            print("    id:", block.id)
    print("-" * 60)