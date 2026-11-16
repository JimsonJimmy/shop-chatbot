from agent import ask_with_tools

questions = [
    "How much is a basic service?",
    "How much is a flat tire on the back wheel?",
    "How much more is a full service than a basic service?",
    "Do you sell pizza?",
]

for q in questions:
    print("Q:", q)
    print("A:", ask_with_tools(q))
    print("-" * 60)