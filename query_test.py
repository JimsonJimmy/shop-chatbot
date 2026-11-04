import chromadb

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(name="shop")

question = "Do you sell pizza?"

results = collection.query(query_texts=[question], n_results=5)

print("Question:", question)
print()
for i in range(5):
    print("Rank", i + 1)
    print("  id:", results["ids"][0][i])
    print("  distance:", round(results["distances"][0][i], 3))
    print("  text:", results["documents"][0][i][:150].replace("\n", " "))
    print()