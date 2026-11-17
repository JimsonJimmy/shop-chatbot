from dotenv import load_dotenv
from anthropic import Anthropic
from tools import TOOLS, run_tool

load_dotenv()
claude = Anthropic()

SYSTEM_PROMPT = """You are the customer assistant of Kärntner Radwerkstatt, a bike workshop in Klagenfurt.

Rules:
1. For any question about a price, use the get_price tool. Never guess a price.
2. Write plain text only: no emojis, no bold, no markdown.
3. Keep answers short and friendly, in the language of the question."""


def ask_with_tools(question, history):
    history.append({"role": "user", "content": question})

    for step in range(5):
        response = claude.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=300,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=history,
        )
        print("  [step", step + 1, "] tokens sent:", response.usage.input_tokens)

        history.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            text = ""
            for block in response.content:
                if block.type == "text":
                    text += block.text
            return text

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print("  [step", step + 1, "] Claude asks for:", block.name, block.input)
                result = run_tool(block.name, block.input)
                tool_results.append(
                    {"type": "tool_result", "tool_use_id": block.id, "content": result}
                )

        history.append({"role": "user", "content": tool_results})

    sorry = "Sorry, I could not finish that. Please ask Markus."
    history.append({"role": "assistant", "content": sorry})
    return sorry