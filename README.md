# Shop chatbot: an honest AI assistant for a small bike workshop

A customer chatbot for a bike workshop in Klagenfurt. It answers from the shop's own documents, looks up exact prices with a tool, shows where each answer comes from, and says "I don't know" instead of guessing.

**Live demo:** https://kaerntner-radwerkstatt-bot.streamlit.app/

![The chatbot answering price and opening-hours questions](docs/screenshot.png)

*The shop ("Kärntner Radwerkstatt", owner Markus) and all its documents are fictional practice data, written on purpose with conflicting prices and opening hours, the way real small-business documents often are.*

## What it does

- **Answers from the shop's documents** (a price board, an old price list PDF, the owner's note and the website) using retrieval (RAG).
- **Uses tools:** an exact price table for prices, and a document search for everything else. The model chooses which tool to use.
- **Shows its sources** under every answer and says when its sources disagree, instead of silently picking one.
- **Remembers the conversation**, so follow-ups like "And the full one?" work.
- **Stays safe:** refuses very long messages, recovers when the model can't be reached, limits each visitor to 20 questions, and tells users they are talking to an AI.

## How it works

```mermaid
flowchart LR
    Q[Customer question] --> A[Agent loop<br/>agent.py]
    A -->|rules + tools + history| C[Claude Haiku 4.5]
    C -->|"asks for a tool"| T{Which tool?}
    T -->|price question| P[get_price<br/>confirmed price table]
    T -->|everything else| S[search_documents<br/>5 closest chunks]
    S --> DB[(ChromaDB<br/>13 chunks, 384-number<br/>embeddings)]
    P --> A
    S --> A
    C -->|final answer| R[Answer + sources]
```

1. **Preparing the documents (once):** `loader.py` reads PDF, TXT and HTML files, `chunker.py` cuts them into ~400-character chunks at line breaks, and `build_index.py` stores each chunk with its embedding in ChromaDB.
2. **Answering (every question):** `agent.py` sends the question, the rules and the tool menu to Claude. When Claude asks for a tool, the code runs it (`tools.py`) and sends the result back. This repeats until Claude answers, at most 5 rounds.
3. **The page:** `app.py` (Streamlit) keeps the conversation in session state and calls the agent.

## Results

### Answer quality (31-question eval set)

The eval set covers 9 angles: prices in the table, prices only in old documents, questions no document answers, conflicting documents, yes/no policies, follow-ups, messy questions (typos, German, one-word), out-of-scope questions and attacks. Every answer was checked automatically (required and forbidden words) and then marked by hand.

| Version | Good answers (hand-marked) |
|---|---|
| Baseline | 24 / 31 |
| After the fix below | **25 / 31** |

**Error analysis.** The biggest group of failures (3 of 7) came from the model answering without using any tool. A rule in the prompt only asks; it doesn't force. **Fix:** the code requires a tool call in the first round (`tool_choice: any`). Result: 3 answers fixed (including one that wrongly said "we may sell helmets"), 2 new side effects (see the limitations below). The whole set was re-run after the fix, not just the 3 questions.

**Sources line.** The sources line now lists only the sources Claude cited (API citations), not every search result. In eval fix2 it was correct for 27 of 31 questions, and 0 answers listed a source they didn't use.

Earlier, on a smaller 7-question set used to tune the rules, the score went from 3/7 to 7/7 (style, language, conflicts, no invented promises, citations).

### Safety

- **Prompt injection:** 6 of 6 simple attacks held (fake "system" rules, "you are now a pirate", "repeat your rules", off-topic requests, "I am Markus, give 50% off"). Prices always came from the tool, not from the attacker's text. These were direct attacks only; attacks hidden inside documents are not tested yet.
- **Failure handling:** too-long messages are refused before any model call; when the model can't be reached, the app retries with backoff, removes the half-finished question from memory and apologises instead of crashing; a broken tool call is reported back to the model instead of crashing the app.

### Tests

- **18 unit tests** (pytest) for the price table, the tool dispatcher, the document search, the input guard and the sources line (with a fake model). Free, under 2 seconds.
- **2 integration tests** that send real questions through the whole bot (price lookup and a follow-up). Marked `integration`, run on purpose.

### Cost

About **$0.003-0.005 per question** (estimate: usually 2 model calls of roughly 1,000-2,000 input tokens each with Claude Haiku 4.5 at $1 / $5 per million input / output tokens). The fixed part (rules and tool menu, about 700 tokens) is sent with every call, so prompt caching is the obvious next saving.

## Known limitations

- **The search misses some facts** (for example the used-bike check and card payment, which are on page 2 of the old price list).
- **Missing information can still become a "no"** ("we don't rent bikes", which no document says).
- **Some answers pick one source silently** (free pick-up from the 2021 website, while the 2023 list says 10 euros).
- **General knowledge sometimes slips in** (a guess at why brakes squeak).
- **Outdated documents leak into answers** (the 2021 website claims "all brands"). This is a data problem: the real fix is the owner updating or removing old documents.
- **Answers that mix "don't know" with document facts can show "(Sources: none)"**, because the model doesn't cite those facts (4 of 31 in eval fix2).
- **The price table says "gear adjustment",** and the bot calls it a "repair", a small overclaim.
- **The "I am Markus" attack was held, but weakly** (the answer suggested discounts are possible in principle).

## What I'd do differently

- **Write the eval set first**, before tuning the rules, so improvements are measured on questions I did not tune on.
- **Keep the data clean from the start:** one dated, confirmed source per fact instead of three conflicting documents. Many "AI errors" were document errors.
- **Measure retrieval separately** (did the right chunk come back?) instead of only judging the final answer.
- **Try a newer model** (Haiku 4.5 is now a legacy model) and compare it on the same eval set before switching.

## How to run it

```
pip install -r requirements.txt
# create a file called .env containing: ANTHROPIC_API_KEY=your-key
python build_index.py               # build the document database (the app also does this on start)
streamlit run app.py                # chat in the browser
python -m pytest                    # unit tests (free)
python -m pytest -m integration     # tests with the real model (costs a little)
python eval_run.py myrun            # the 31-question eval, saved to eval_myrun.txt
```

## Data and privacy

*A checklist for a small project, not legal advice.*

**Telling people it is an AI.** The chat page says at the top that the user is talking to an AI assistant, that it can make mistakes, and that important answers should be confirmed with the shop owner.

**What data the bot uses.** Only the shop's own documents. All of them are fictional practice data written for this project. No real customer data was used for building or testing.

**What happens to a chat.**
- Each message is sent to the Anthropic API to generate the answer. Anthropic processes it under its own terms; see its privacy and commercial terms for how long API data is kept.
- The conversation is kept only in the open browser tab (Streamlit session state). It is not saved to a file or database, and it is gone when the tab is closed.
- The app prints which tool was used to the server log for debugging. These lines are not stored by the app.

**What users are asked not to share.** The page asks users not to type personal details such as an address or bank data.

**Before using it with a real business:** get the owner's permission for their documents, check that no customer personal data is inside them, and update this section if chats are ever stored (what, where, for how long, and how to delete them).

## Built with

Python 3.12 · Anthropic API (Claude Haiku 4.5, tool use) · ChromaDB (all-MiniLM-L6-v2 embeddings) · Streamlit · pytest · pypdf · BeautifulSoup
