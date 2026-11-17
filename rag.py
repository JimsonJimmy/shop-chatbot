import chromadb
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
claude = Anthropic()

SYSTEM_PROMPT = """You are the customer assistant of Kärntner Radwerkstatt, a bike workshop in Klagenfurt.

Rules:
1. Answer ONLY with information from the excerpts you are given.
2. If the excerpts do not contain the answer, say that you don't know and offer to pass the question to Markus, the owner. Never guess.
3. Always answer in the language of the customer's question, even if the excerpts are in another language.
4. Write plain text only: no emojis, no bold, no markdown.
5. Never mention file names or the words "documents" or "excerpts". Speak as the shop, using "we".
6. Keep answers short and friendly.
7. If the excerpts give different answers to the same question (for example different prices or opening hours), never pick one silently. Tell the customer the information differs and give each value with where it comes from in everyday words (for example "our current price board", "an older price list", "our website"). This applies even when one source is clearly the newest: mention the others in one short sentence. Call a source older or newer only if its label shows a date; a label without a date says nothing about its age. Suggest confirming with Markus.
8. Only give information the customer asked for. Do not add things like opening hours unless they asked.
9. When the answer is no, say no in one clear sentence. Then mention only what the excerpts say we do in that same area, if anything. Never add vague promises such as "contact us to discuss options" or "we can take a look". Only promise something if the excerpts state exactly that.
10. After your answer, add one new last line in exactly this form: USED: followed by the numbers of the excerpts you used, separated by commas, for example USED: 1, 3. If your answer does not come from any excerpt, for example when you say you don't know, write USED: none."""


SOURCE_LABELS = {
    "price_board.txt": "our price board (spring 2026)",
    "price_list_2023.pdf": "our old price list (March 2023)",
    "markus_website.html": "our website (© 2021)",
    "markus_note.txt": "Markus's note (no date given)",
}

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(name="shop")


def ask(question):
    results = collection.query(query_texts=[question], n_results=5)

    context = ""
    labels = []
    for i in range(5):
        source = results["metadatas"][0][i]["source"]
        label = SOURCE_LABELS.get(source, source)
        text = results["documents"][0][i]
        context += f"[Excerpt {i + 1}: {label}]\n{text}\n\n"
        labels.append(label)

    message = f"""Here are excerpts from the shop's documents:

{context}Customer question: {question}"""

    response = claude.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=300,
        extra_body={"temperature": 0},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": message}],
    )

    raw = response.content[0].text.strip()
    lines = raw.split("\n")
    answer = raw
    used = []
    if lines[-1].strip().upper().startswith("USED:"):
        answer = "\n".join(lines[:-1]).strip()
        for part in lines[-1].strip()[5:].split(","):
            part = part.strip()
            if part.isdigit() and 1 <= int(part) <= len(labels):
                used.append(int(part))

    sources = []
    for number in used:
        label = labels[number - 1]
        if label not in sources:
            sources.append(label)

    return answer, sources