import chromadb
from chunker import get_chunks

chunks = get_chunks()

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(name="shop")

ids = []
documents = []
metadatas = []

for c in chunks:
    ids.append(f"{c['source']}-p{c['page']}-c{c['chunk']}")
    documents.append(c["text"])
    metadatas.append({
        "source": c["source"],
        "type": c["type"],
        "page": c["page"],
        "chunk": c["chunk"],
    })

collection.upsert(ids=ids, documents=documents, metadatas=metadatas)

print("Chunks in the database:", collection.count())

row = collection.get(
    ids=["price_board.txt-p1-c2"],
    include=["documents", "metadatas", "embeddings"],
)
print(row["ids"])
print(row["metadatas"])
print("Numbers stored:", len(row["embeddings"][0]))