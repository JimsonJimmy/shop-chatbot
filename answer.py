import chromadb
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
claude = Anthropic()

SYSTEM_PROMPT = """You are the customer assistant of Kärntner Radwerkstatt, a bike workshop in Klagenfurt.

Rules:
1. Answer ONLY with information from the excerpts you are given.
2. If the excerpts do not contain the answer, say that you don't know and offer to pass the question to Markus, the owner. Never guess.
3. Keep answers short and friendly, in the language of the question."""

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(name="shop")

question = "When are you open on Saturday?"

results = collection.query(query_texts=[question], n_results=5)

context = ""
for i in range(5):
    source = results["metadatas"][0][i]["source"]
    page = results["metadatas"][0][i]["page"]
    text = results["documents"][0][i]
    context += f"[Source: {source}, page {page}]\n{text}\n\n"

message = f"""Here are excerpts from the shop's documents:

{context}Customer question: {question}"""

response = claude.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=300,
    system=SYSTEM_PROMPT,
    messages=[{"role": "user", "content": message}],
)

print("Question:", question)
print()
print(response.content[0].text)
print()
print("Tokens in:", response.usage.input_tokens, "| out:", response.usage.output_tokens)