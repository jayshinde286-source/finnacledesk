# Module 2: RAG over the Handbook - Requirements

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must cite only rules that the search actually found, never made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into searchable passages

The handbook markdown must be parsed into 12 individual rule passages, each containing:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule's title (e.g., "Meals")
- `text`: The rule's content, from the end of its heading to the start of the next heading, with leading/trailing whitespace removed
- `full_content`: Formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**How it works:** The function `split_into_rules()` uses the given regex pattern to find headings like `### **FIN-001 Meals**`, extracts the rule ID and title, then captures all text until the next heading begins. Each rule becomes one searchable passage.

**Test:** The handbook splits into exactly 12 rules. Rule FIN-001's text contains "2,500" (the meal limit) but not "FIN-003" (which is a different rule).

### FR2: Search for relevant passages by meaning

Given a question, find the TOP_K (5) most relevant handbook passages using vector similarity search:
- Embed the question using Gemini's embedding model (task type: RETRIEVAL_QUERY)
- Query the ChromaDB collection (which uses cosine distance)
- Return passages sorted best-match-first
- Each passage includes its metadata (rule_id, title, text, source) plus a score from 0 to 1

**How it works:** The `search()` function calls `embed_question()` to convert the question to a vector, then queries the Chroma collection. The score is calculated as `1 - distance`, clamped to [0, 1] to handle any floating-point edge cases. A score near 1 means very similar; near 0 means unrelated.

**Test:** When the fake embedder points to FIN-003, that rule comes first with a score above 0.99. All returned passages have scores in [0, 1], sorted descending.

### FR3: Filter citations to real rule IDs only

Extract rule IDs from Gemini's reply that actually appear in the search results:
- Find all rule IDs in the reply text (using pattern `\b[A-Z]+-\d{3}\b`)
- Keep only those IDs that exist in the passages the search returned
- Return them in the order the reply first mentions each one (no duplicates)

**How it works:** The `found_rule_ids()` function scans the reply for rule ID patterns, checks each against the list of passage rule_ids, and returns matches in first-mention order. This is pure Python string processing, no AI call.

**Test:** If the reply says "Per FIN-099 and FIN-001, meals are covered", and the search found only FIN-001 and FIN-003, the function returns `["FIN-001"]`. FIN-099 never appears because the search didn't find it.

## Guardrails

### G1: No hallucinated citations
**What must never happen:** A made-up rule ID (like FIN-099) must never appear as a source citation.

**How code enforces it:** The `found_rule_ids()` function acts as a filter. It only returns rule IDs that exist in the `passages` list. Even if Gemini invents FIN-099 in its reply, that ID won't match any passage, so it's excluded from citations.

**Test:** When Gemini's reply mentions FIN-099 but the search found only FIN-001 and FIN-011, the citations list contains only FIN-001 (if mentioned) and FIN-011 (if mentioned), never FIN-099.

### G2: Rule text boundaries are correct
**What must never happen:** One rule's text must not include the next rule's content.

**How code enforces it:** The `split_into_rules()` function finds each heading's position using the regex, then slices text from the end of one heading to the start of the next. Text is trimmed so each rule contains only its own content.

**Test:** FIN-001's text includes "2,500" but not "FIN-003", proving it stops before the next rule begins.

### G3: Score range is always valid
**What must never happen:** Search scores outside [0, 1] would confuse the confidence calculation.

**How code enforces it:** The `search()` function clamps each score using `max(0, min(1, 1 - distance))`, ensuring it's always between 0 and 1 regardless of Chroma's returned distance.

**Test:** All returned passages have scores where `0.0 <= score <= 1.0`, verified by the test assertion.

## Testing Strategy

- **Unit tests (locked):** `tests/test_module2.py` validates all three functions using a fake embedder and throwaway index, no API key needed
- **Index build test:** `uv run build_index.py` must report "Rules indexed: 12"
- **End-to-end test:** `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001 and only rules Gemini actually mentions
- **Hallucination test:** `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no citation for FIN-099
- **Integration check:** `uv run check.py` must pass all checks, including handbook index existence
