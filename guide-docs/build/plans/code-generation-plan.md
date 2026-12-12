# Module 2: Code Generation Plan

## Step 1: Implement split_into_rules() in build_index.py
- [x] Import required modules (re is already imported)
- [x] Use `RULE_ID_PATTERN.finditer()` to find all heading matches in the text
- [x] Store match positions (start, end) and extract rule_id and title from each match
- [x] For each rule, calculate text slice boundaries: from end of current heading to start of next heading (or end of document for last rule)
- [x] Extract and strip whitespace from each rule's text
- [x] Build full_content string as `f"{rule_id} {title}\n\n{text}"`
- [x] Create dict for each rule with rule_id, title, text, full_content
- [x] Return list of rule dicts in handbook order

## Step 2: Implement search() in handbook_search.py
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Call `collection.query()` with query_embeddings=[embedding], n_results=TOP_K, include=["metadatas", "distances"]
- [x] Extract the results from the query response (handle nested list structure)
- [x] For each result, extract metadata fields (rule_id, title, text, source) and distance
- [x] Calculate score as `max(0, min(1, 1 - distance))` to clamp to [0, 1]
- [x] Build dict for each passage with all fields including score
- [x] Return list of passages (already sorted best-first by Chroma)

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Build a set of valid rule IDs from the passages list for O(1) lookup
- [x] Use `RULE_ID.findall(reply)` to find all rule ID matches in the reply text
- [x] Create an empty list to track unique IDs in order
- [x] Iterate through found IDs, adding to list only if: (a) it exists in valid set, and (b) not already in list
- [x] Return the filtered, ordered list of rule IDs

## Step 4: Run pytest on test_module2.py
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass (live test skipped)
- [x] Check output for any warnings or issues

## Step 5: Build the handbook index
- [x] Execute `uv run build_index.py`
- [x] Verify it completes successfully
- [x] Confirm final output shows "Rules indexed: 12"

## Step 6: Test with ask.py (meal limit question)
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response includes citations
- [x] Confirm FIN-001 is in the citations list
- [x] Verify only rules mentioned in the reply appear as citations

## Step 7: Test with ask.py (non-existent rule FIN-099)
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify the response has no citation for FIN-099
- [x] Confirm the reply acknowledges the rule doesn't exist or asks for clarification

## Step 8: Run check.py integration tests
- [x] Execute `uv run check.py`
- [x] Verify all 8 checks pass
- [x] Confirm "Handbook Index (Module 2)" check passes

## Step 9: Write test report
- [x] Document test results with actual output quotes
- [x] Summarize what works and any issues found
- [x] Confirm all success criteria are met
