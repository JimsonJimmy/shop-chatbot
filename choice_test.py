from agent import ask_with_tools

questions = [
    "How much is a basic service?",
    "When are you open on Saturday?",
    "Do you repair Bafang e-bikes?",
    "How much is winter storage?",
    "How much does a helmet cost?",
    "Do you sell pizza?",
]

for q in questions:
    print("Q:", q)
    print("A:", ask_with_tools(q, []))
    print("-" * 60)