from agent import ask_with_tools

history = []
print("Chat with the shop assistant. Type 'quit' to stop.")

while True:
    question = input("You: ")
    if question.strip().lower() == "quit":
        break
    print("Bot:", ask_with_tools(question, history))