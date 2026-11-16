# ---- BLOCK 1: setup and rules (far left, outside the function) ----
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


# ---- BLOCK 2: the function starts here ----
def ask_with_tools(question):
    messages = [{"role": "user", "content": question}]

    for step in range(5):
        # ---- BLOCK 3: ask Claude, and stop if it is finished ----
        response = claude.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=300,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        if response.stop_reason != "tool_use":
            text = ""
            for block in response.content:
                if block.type == "text":
                    text += block.text
            return text

        # ---- BLOCK 4: add Claude's request to the history ----
        messages.append({"role": "assistant", "content": response.content})

        # ---- BLOCK 5: run the tools and add the results ----
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print("  [step", step + 1, "] Claude asks for:", block.name, block.input)
                result = run_tool(block.name, block.input)
                print("  [step", step + 1, "] our tool returns:", result)
                tool_results.append(
                    {"type": "tool_result", "tool_use_id": block.id, "content": result}
                )

        messages.append({"role": "user", "content": tool_results})

    return "Sorry, I could not finish that. Please ask Markus."