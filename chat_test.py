from agent import ask_with_tools

conversation = [
    "How much is a basic service?",
    "And the full one?",
    "What is the difference between the two?",
]

print("===== WITHOUT memory (a new history for every question) =====")
for q in conversation:
    print("Q:", q)
    print("A:", ask_with_tools(q, []))
    print("-" * 60)

print()
print("===== WITH memory (one history for the whole conversation) =====")
history = []
for q in conversation:
    print("Q:", q)
    print("A:", ask_with_tools(q, history))
    print("-" * 60)

print("Messages kept in history:", len(history))