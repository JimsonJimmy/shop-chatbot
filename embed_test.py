from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

embed = DefaultEmbeddingFunction()

texts = [
    "How much is a tune-up?",
    "BASIC SERVICE .............. 69",
    "Opening hours Monday to Friday",
    "A basic bike service costs 69 euros.",
]

vectors = embed(texts)

print("Texts embedded:", len(vectors))
print("Numbers per text:", len(vectors[0]))
print("First 5 numbers of text 1:", vectors[0][:5])


import numpy as np

print("Length of text 1 vector:", round(float(np.linalg.norm(vectors[0])), 3))

question = vectors[0]
for text, vector in zip(texts[1:], vectors[1:]):
    distance = np.linalg.norm(question - vector)
    print(round(float(distance), 3), "|", text)