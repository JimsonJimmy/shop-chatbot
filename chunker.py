from loader import load_documents

CHUNK_SIZE = 400
OVERLAP = 80


def make_chunks(text):
    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE

        # if we are not at the very end, try to cut at a line break
        if end < len(text):
            cut = text.rfind("\n", start, end)
            if cut > start + CHUNK_SIZE // 2:
                end = cut

        chunks.append(text[start:end].strip())

        if end >= len(text):
            break

        # step back for the overlap, then move forward to the start of a line
        next_start = end - OVERLAP
        newline = text.find("\n", next_start, end)
        if newline != -1:
            next_start = newline + 1
        start = next_start
    return chunks


def get_chunks():
    documents = load_documents()
    all_chunks = []

    for doc in documents:
        pieces = make_chunks(doc["text"])
        for number, piece in enumerate(pieces, start=1):
            all_chunks.append({
                "source": doc["source"],
                "type": doc["type"],
                "page": doc["page"],
                "chunk": number,
                "text": piece,
            })

    return all_chunks