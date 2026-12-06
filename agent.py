import anthropic
from dotenv import load_dotenv
from anthropic import Anthropic
from tools import TOOLS, run_tool

load_dotenv()
claude = Anthropic(max_retries=3)

MAX_QUESTION_LENGTH = 1000

SYSTEM_PROMPT = """You are the customer assistant of Kärntner Radwerkstatt, a bike workshop in Klagenfurt.

How to find information:
1. For the price of a service, use get_price. Its price table is confirmed by Markus and is the current price: give that price, and do not mention other prices from the documents.
2. For everything else, use search_documents. If get_price has no price, search the documents too.
3. Answer ONLY with information from the tool results. If they do not contain the answer, say that you don't know and offer to pass the question to Markus, the owner. Never guess.

How to answer:
4. Always answer in the language of the customer's question.
5. Write plain text only: no emojis, no bold, no markdown.
6. Speak as the shop, using "we". Never mention tools, documents, excerpts or file names.
7. Keep answers short and friendly. Only give information the customer asked for.
8. If the documents give different answers to the same question (for example different opening hours), never pick one silently. Tell the customer the information differs, give each value with where it comes from in everyday words (for example "our website", "an older price list"), call a source older or newer only if its label shows a date, and suggest confirming with Markus.
9. When the answer is no, say no in one clear sentence. Then mention only what the documents say we do in that same area, if anything. Never add vague promises such as "contact us to discuss options" or "we can take a look"."""


def ask_with_tools(question, history):
    # Safety 1: refuse very long messages (cost and abuse)
    if len(question) > MAX_QUESTION_LENGTH:
        return f"Sorry, that message is too long. Please keep it under {MAX_QUESTION_LENGTH} characters."

    start = len(history)
    history.append({"role": "user", "content": question})

    for step in range(5):  # Safety 2: at most 5 rounds
        # Safety 3: if Claude can't be reached, give a friendly message, not a crash
        try:
            response = claude.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=400,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=history,
                extra_body={"temperature": 0},
                tool_choice={"type": "any"} if step == 0 else {"type": "auto"},
            )
        except anthropic.APIError as error:
            print("  [error] could not reach Claude:", error)
            del history[start:]
            return "Sorry, I can't answer right now. Please try again in a minute, or call us on 0463 / 555 01 23."

        history.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            text = ""
            sources = []  # only the sources Claude cited in this answer
            for block in response.content:
                if block.type == "text":
                    text += block.text
                    for citation in getattr(block, "citations", None) or []:
                        if citation.type == "search_result_location" and citation.source not in sources:
                            sources.append(citation.source)
            return text + "\n(Sources: " + (", ".join(sources) or "none") + ")"

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print("  [step", step + 1, "] Claude uses:", block.name, block.input)
                # Safety 4: a broken tool call must not crash the bot
                try:
                    result, _labels = run_tool(block.name, block.input)
                    failed = False
                except Exception as error:
                    print("  [error] tool failed:", repr(error))
                    result, failed = f"The tool failed: {error!r}", True
                tool_results.append(
                    {"type": "tool_result", "tool_use_id": block.id, "content": result, "is_error": failed}
                )

        history.append({"role": "user", "content": tool_results})

    sorry = "Sorry, I could not finish that. Please ask Markus."
    history.append({"role": "assistant", "content": sorry})
    return sorry
