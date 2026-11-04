import chromadb

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(name="shop")

question = "How much is a basic service?"

results = collection.query(query_texts=[question], n_results=5)

context = ""
for i in range(5):
    source = results["metadatas"][0][i]["source"]
    page = results["metadatas"][0][i]["page"]
    text = results["documents"][0][i]
    context += f"[Source: {source}, page {page}]\n{text}\n\n"

message = f"""Here are excerpts from the shop's documents:

{context}Customer question: {question}"""

print(message)