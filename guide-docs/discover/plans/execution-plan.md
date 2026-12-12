# Module 2: Execution Plan

## Files to Change

### 1. `build_index.py` - Add split_into_rules() implementation
**What:** Fill in the `split_into_rules(text)` function (currently raises NotImplementedError)

**Why:** This function parses the cleaned handbook markdown into individual rule passages that can be embedded and stored in ChromaDB

**How:**
- Use the given `RULE_ID_PATTERN` regex to find all headings: `### **FIN-001 Meals**`
- Extract rule_id (group 1) and title (group 2) from each match
- Slice text from the end of one heading to the start of the next
- Strip whitespace from each rule's text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts in handbook order

**Lines affected:** Approximately 15-20 lines to replace the NotImplementedError

### 2. `handbook_search.py` - Add search() implementation
**What:** Fill in the `search(question)` function (currently raises NotImplementedError)

**Why:** This function performs vector similarity search to find the most relevant handbook passages for a question

**How:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Use collection.query() with the query_embeddings and n_results=TOP_K
- Extract metadata and distances from the results
- Calculate score as `max(0, min(1, 1 - distance))` for each result
- Build a list of dicts with rule_id, title, text, source, and score
- Return sorted by score descending (best first)

**Lines affected:** Approximately 20-25 lines to replace the NotImplementedError

### 3. `handbook_search.py` - Add found_rule_ids() implementation
**What:** Fill in the `found_rule_ids(reply, passages)` function (currently raises NotImplementedError)

**Why:** This function filters Gemini's reply to keep only rule IDs that the search actually found, preventing hallucinated citations

**How:**
- Build a set of valid rule IDs from passages for fast lookup
- Use the RULE_ID regex pattern to find all rule IDs in the reply text
- Keep only IDs that exist in the valid set
- Maintain order of first mention (no duplicates)
- Return as a list

**Lines affected:** Approximately 10-15 lines to replace the NotImplementedError

## Tests to Run

### Unit tests (automated)
```bash
uv run pytest tests/test_module2.py
```
Expected: All tests pass (the live test will be skipped without RUN_LIVE=1)

### Build the index
```bash
uv run build_index.py
```
Expected: Output ends with "Rules indexed: 12"

### End-to-end query tests
```bash
uv run ask.py "What is my meal limit?" --as E012
```
Expected: Reply cites FIN-001, citations list includes FIN-001

```bash
uv run ask.py "What does rule FIN-099 say?" --as E012
```
Expected: No citation for FIN-099 (since it doesn't exist in the handbook)

### Integration check
```bash
uv run check.py
```
Expected: All 8 checks pass, including "Handbook Index (Module 2)"

## What We Will NOT Do

- Change the given helpers: `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in `build_index.py`
- Change `open_collection()` or `embed_question()` in `handbook_search.py`
- Modify `handler.py`, which already uses our functions correctly
- Change `tests/test_module2.py` (it's locked)
- Modify `main.py` or the UI (they already work with Module 1)
- Change the pinned ChromaDB version (1.5.9)
- Add any dependencies beyond what's already in the project
- Add configuration files or change environment variables
- Build any features beyond the three required functions

## Order of Work

1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`  
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run all tests to verify correctness

This order makes sense because:
- We need to split rules before we can search them
- We need search working before we can filter citations
- Each function can be tested independently
