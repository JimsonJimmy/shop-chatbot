# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A RAG + tool-use customer chatbot for a fictional bike workshop ("Kärntner Radwerkstatt", owner Markus) in Klagenfurt. It runs as a Streamlit app, which is deployed to Streamlit Cloud. The documents in `documents/` are fictional practice data. They contradict each other **on purpose** (prices, opening hours, pick-up fees). Don't "fix" those conflicts. The bot is built to surface them.

## Commands

Run everything from the repo root: `tools.py` and `build_index.py` open `chroma_db/` by relative path. `ANTHROPIC_API_KEY` is read from `.env` through python-dotenv.

```
pip install -r requirements.txt
python build_index.py                     # (re)build chroma_db/ from documents/ (gitignored; app.py also runs this on import)
streamlit run app.py                      # the app
python chat.py                            # quick terminal chat through the same agent
python -m pytest                          # unit tests only (pytest.ini adds -m "not integration")
python -m pytest tests/test_tools.py::test_known_price   # a single test
python -m pytest -m integration           # real Claude API calls (costs money)
python eval_run.py <label>                # 31-question eval -> eval_<label>.txt (real API calls)
```

`tests/test_tools.py` queries the real ChromaDB, so run `build_index.py` first on a fresh checkout. There is no linter configured.

## Architecture

The live code path is small:

- **Ingest:** `loader.py` reads PDF (one record per page), TXT and HTML (strips script, style and nav) from `documents/`. `chunker.py` splits the text into ~400-character chunks with an 80-character overlap, cutting at line breaks. `build_index.py` upserts them into the Chroma collection `shop` with IDs `<source>-p<page>-c<chunk>`. Chroma's default embedding is all-MiniLM-L6-v2.
- **Agent:** `agent.ask_with_tools(question, history)` holds the system prompt and the tool loop (Claude Haiku 4.5, temperature 0, at most 5 rounds). The first round uses `tool_choice: any`, which forces a tool call. This was the main eval fix, so don't remove it casually. The function **mutates `history` in place**. On an API error it rolls back the messages this turn added. It appends `"\n(Sources: ...)"` to every answer, and `app.py` and `eval_run.py` both parse that marker.
- **Tools (`tools.py`):** `get_price` reads the hard-coded `PRICES` dict, which is the authoritative price source and overrides the documents. `search_documents` returns the 5 nearest chunks, labelled through `SOURCE_LABELS` (customer-facing names such as "our website (© 2021)"). `run_tool` returns `(result_text, source_labels)`. A new document needs a `SOURCE_LABELS` entry. A new price needs to go in both `PRICES` and the enum text in the `get_price` tool description.
- **App (`app.py`):** On Linux (Streamlit Cloud) it swaps `pysqlite3` in for `sqlite3`, because Chroma needs it. It imports `build_index`, which indexes the documents as a side effect, and caps each session at 20 questions.

## Legacy files

Many root-level scripts are earlier learning steps and aren't used by the app: `rag.py`, `answer.py`, `build_prompt.py`, `load_documents.py`, `chunk_documents.py`, `ingest_pdf.py`, and the `*_test.py` / `test_*.py` files in the root. pytest only collects `tests/`. The `results_*.txt` and `eval_*.txt` files are saved outputs from past runs. `eval_set.py` holds the eval questions with `must` / `must_not` keyword checks, and each answer was also marked by hand.

## Changing behaviour

Prompt or tool changes affect the eval results. After such a change, re-run the full eval (`eval_run.py`), not just the questions that failed. Compare against `eval_baseline.txt` / `eval_fix1.txt` (24 → 25 of 31 good answers when marked by hand). The README lists the known failure modes.

## Rules

- Never commit to main. Work on a branch; I review and merge through a pull request.
- Before you say a task is done, run `python -m pytest` and tell me the result.
- Never open, print or commit `.env`. Never commit `chroma_db/` or `.venv/`.
- Don't run anything that calls the Anthropic API without asking me first, because it costs money. That includes `python -m pytest -m integration`, `eval_run.py`, `test_questions.py`, `user_sim.py`, `chat.py` and `app.py`.
- Don't change SYSTEM_PROMPT in agent.py or the questions in eval_set.py without asking. They are fixed so results stay comparable.
- Keep each change small. After changing something, explain what you changed and why in plain, simple English. I'm learning.
- If a change affects results, tests or how to run the project, update README.md too.
