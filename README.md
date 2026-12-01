# Shop chatbot (Kärntner Radwerkstatt, practice customer)

A customer-service chatbot for a small bike workshop. It answers from the shop's own documents (RAG) and looks up exact prices with a tool, shows its sources, and says "I don't know" instead of guessing.

> Work in progress. Architecture, eval results, cost per conversation and a live link are added at the end of Project 1 (A24).

## How to run

```
pip install -r requirements.txt
# create a .env file with: ANTHROPIC_API_KEY=your-key
python build_index.py          # build the document database (once)
streamlit run app.py           # chat in the browser
python -m pytest               # unit tests (free)
python -m pytest -m integration   # tests with the real model (costs a little)
```

## Data and privacy

*A checklist for a small project, not legal advice.*

**Telling people it is an AI.** The chat page says at the top that the user is talking to an AI assistant, that it can make mistakes, and that important answers should be confirmed with the shop owner.

**What data the bot uses.** Only the shop's own documents (a price board, a price list, a note and the website text). All of them are fictional practice data written for this project. No real customer data was used for building or testing.

**What happens to a chat.**
- Each message is sent to the Anthropic API to generate the answer. Anthropic processes it under its own terms; see its privacy and commercial terms for how long API data is kept.
- The conversation is kept only in the open browser tab (Streamlit session state). It is not saved to a file or database, and it is gone when the tab is closed.
- The app prints which tool was used (for example a price lookup) to the server terminal for debugging. These lines are not stored.

**What users are asked not to share.** The page asks users not to type personal details such as an address or bank data.

**Who can see the documents.** The source documents and the generated database (`chroma_db/`) stay on the machine running the app. `chroma_db/`, `.env` and `.venv/` are excluded from Git.

**Before using it with a real business:** get the owner's permission for their documents, check that no customer personal data is inside them, and update this section if chats are ever stored (what, where, for how long, and how to delete them).
