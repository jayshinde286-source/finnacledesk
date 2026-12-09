# Execution plan — Module 2

## Files to change

### 1. `build_index.py` — Implement `split_into_rules()`
**Why:** Parse the handbook into 12 searchable passages, one per rule.  
**What changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all headings with their positions.
- For each match, extract `rule_id` (group 1) and `title` (group 2).
- Slice `text` from the end of one heading to the start of the next (or end of string), strip whitespace.
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`.
- Return the list of dicts.

**What stays the same:** Download, cleaning, embedding, and Chroma storage logic.

### 2. `handbook_search.py` — Implement `search()`
**Why:** Find the 5 rules closest to the question by semantic similarity.  
**What changes:**
- Call `embed_question(question)` to get the question's vector.
- Call `open_collection()` to get the Chroma collection.
- Query the collection with `query(query_embeddings=[embedding], n_results=TOP_K)`.
- Extract `ids`, `metadatas`, and `distances` from the result.
- Build a list of dicts: for each passage, unpack metadata fields and calculate `score = max(0, min(1, 1 - distance))`.
- Return the list (already best-first from Chroma).

**What stays the same:** `open_collection()` and `embed_question()` helpers.

### 3. `handbook_search.py` — Implement `found_rule_ids()`
**Why:** Filter the reply's citations to only IDs the search found.  
**What changes:**
- Build a set of rule IDs from `passages` for fast lookup: `found = {p["rule_id"] for p in passages}`.
- Use `RULE_ID.findall(reply)` to extract all IDs the reply mentions.
- Keep only IDs in `found`, preserving order and removing duplicates (use a dict or list+set trick).
- Return the filtered list.

**What stays the same:** No AI call; pure Python filtering.

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module2.py` — all tests pass (live test skipped).
2. **Build the index:** `uv run build_index.py` — ends with "Rules indexed: 12".
3. **Real question:** `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001.
4. **Hallucination check:** `uv run ask.py "What does rule FIN-099 say?" --as E012` — no citation for FIN-099.
5. **Code quality:** `uv run check.py` — all lines PASS.

## What I will not do

- Change the given helpers (`open_collection()`, `embed_question()`, `clean_markdown()`, embedding logic, `handler.py`).
- Modify the locked test file `tests/test_module2.py`.
- Add re-ranking, caching, or pagination (out of scope; TOP_K=5 is sufficient).
- Build a UI for browsing the index (Module 1's UI already works with the new search).

## Estimated scope

**One unit of work:** Three functions, about 50 lines of code total. All three are independent and can be written in one pass, then tested together.
