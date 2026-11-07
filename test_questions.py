from rag import ask

questions = [
    "How much is a basic service?",
    "Do you repair e-bike batteries?",
    "Do you sell pizza?",
    "When are you open on Saturday?",
    "Do you sell helmets?",
    "Can I store my bike over the winter, and what does it cost?",
    "Do you repair Bafang e-bikes?",
]

for q in questions:
    answer, sources = ask(q)
    print("Q:", q)
    print("A:", answer)
    print("Sources:", ", ".join(sources) or "none")
    print("-" * 60)