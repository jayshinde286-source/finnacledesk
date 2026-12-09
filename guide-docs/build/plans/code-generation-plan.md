# Code generation plan — Module 2

## Step 1: Implement `split_into_rules()` in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all heading matches
- [x] Convert matches to list to access positions
- [x] Loop through matches with index to slice text between consecutive headings
- [x] For each match: extract `rule_id` (group 1), `title` (group 2)
- [x] Slice rule text from end of current heading to start of next (or end of text)
- [x] Strip whitespace from rule text
- [x] Build `full_content = f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with all four fields to results list
- [x] Return the list

**Why this order:** Regex finds all boundaries first, then we slice between them to avoid overlap.

## Step 2: Implement `search()` in handbook_search.py
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract `ids[0]`, `metadatas[0]`, `distances[0]` from result (Chroma wraps in lists)
- [x] Loop through zip(ids, metadatas, distances) to build passage dicts
- [x] For each: unpack metadata fields, calculate `score = max(0.0, min(1.0, 1.0 - distance))`
- [x] Build dict with rule_id, title, text, source, score
- [x] Return the list

**Why this order:** Get the data from Chroma first, then transform it into the format handler.py expects.

## Step 3: Implement `found_rule_ids()` in handbook_search.py
- [x] Build set of found rule IDs: `found_set = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all IDs mentioned in reply
- [x] Loop through extracted IDs, keeping only those in `found_set`
- [x] Use dict or seen set to deduplicate while preserving order
- [x] Return list of unique IDs in order of first mention

**Why this order:** Build the lookup set first (fast membership test), then filter and deduplicate in one pass.

## Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py` and verify all pass (live test skipped)
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citation for FIN-099
- [x] Run `uv run check.py` and verify all lines PASS

**Why this order:** Unit tests first (fast feedback), then build the real index, then manual checks with the live system, finally code quality.
