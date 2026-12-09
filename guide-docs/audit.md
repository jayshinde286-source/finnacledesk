# Module 2 audit trail

## Start, 2026-12-09T10:41:29Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read Module 1's existing code (handler.py, build_index.py, handbook_search.py), the saved handbook (12 rules), and the test file. Created guide-docs structure.
**Decision:** Starting at Requirements stage.

## Requirements (Discover), 2026-12-09T10:44:34Z
**Student said:** "approved and continue"
**Done:** Student approved all recommendations (options A for all six questions).
**Decision:** Writing requirements.md now.

## Requirements (Discover), 2026-12-09T10:46:09Z
**Student said:** "all a"
**Done:** Requirements document written and checked against checklist (all 3 Must items PASS).
**Decision:** Approved. Moving to Execution plan stage.

## Execution plan (Discover), 2026-12-09T10:55:22Z
**Student said:** "approvde and contine"
**Done:** Execution plan written and checked against checklist (both Must items PASS).
**Decision:** Approved. Moving to Code generation plan stage.

## Code generation plan (Build), 2026-12-09T10:57:24Z
**Student said:** "approve"
**Done:** Code generation plan written with 4 steps (27 checkboxes total), checked against checklist (all 3 Must items PASS).
**Decision:** Approved. Starting code implementation.

## Code and test run (Build), 2026-12-09T11:03:13Z
**Student said:** "approve"
**Done:** Implemented three functions (split_into_rules, search, found_rule_ids), ran all tests successfully. Checklist: all 4 Must items PASS.
**Decision:** Approved. Moving to Finish stage.

## Finish (Deploy), 2026-12-09T11:03:38Z
**Module 2 complete:** RAG over the handbook

**What was built:**
- `split_into_rules()` in build_index.py: Parses the handbook into 12 searchable rules using RULE_ID_PATTERN regex, slicing text between consecutive headings.
- `search()` in handbook_search.py: Embeds questions, queries Chroma for the 5 closest passages by cosine similarity, returns them with scores (1 - distance, clamped to [0, 1]).
- `found_rule_ids()` in handbook_search.py: Filters the reply's cited rule IDs to only those the search actually found, preventing hallucinated sources.

**Tests passed:**
- Unit tests: 6 passed, 1 skipped (live test)
- Build index: 12 rules indexed
- Meal limit query: Correctly cites FIN-001 (verified confidence, score 0.72)
- FIN-099 query: No citations for non-existent rule (unsure confidence)
- Code quality: 8/8 checks passed

**Files changed:**
- build_index.py (split_into_rules implementation)
- handbook_search.py (search and found_rule_ids implementations)
- guide-docs/ (requirements, plans, audit trail)

**How RAG works:**
The desk converts questions and handbook rules into vectors (embeddings) that capture meaning. When you ask a question, it finds the 5 rules with the most similar vectors (smallest angle in vector space = closest meaning). Those rules become context for Gemini. The found_rule_ids() filter ensures only real rule IDs become sources, blocking any IDs Gemini invents.

**What's out of scope (possible future work):**
Re-ranking the search results, caching embeddings, or adding a UI for browsing the index.
