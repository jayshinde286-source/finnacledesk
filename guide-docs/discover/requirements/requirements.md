# Requirements — Module 2: RAG over the handbook

## Goal
FinnacleDesk answers Finance questions using the company's handbook instead of Gemini's general knowledge. The desk finds the handbook rules most relevant to each question, gives them to Gemini as context, and shows only those rules the search actually found as sources. This lets the Finance team verify every answer against the real policy.

## Functional requirements

### FR1: Parse the handbook into searchable rules
**What:** `split_into_rules(text)` in build_index.py splits the cleaned handbook into one passage per rule.  
**Input:** The cleaned handbook markdown (after `clean_markdown()`).  
**Output:** A list of dicts, in handbook order, each with:
- `rule_id`: the ID such as FIN-001 (from the heading's first group)
- `title`: the rule's name such as "Meals" (from the heading's second group)
- `text`: the rule's content, from the end of its heading to the start of the next heading (or end of handbook), with leading and trailing whitespace stripped
- `full_content`: the text that will be embedded, in the format `"{rule_id} {title}\n\n{text}"`

**How it's used:** `build_index.py` embeds each rule's `full_content` and stores it in Chroma with the rule's metadata.

### FR2: Search the handbook by meaning
**What:** `search(question)` in handbook_search.py finds the TOP_K (5) rules closest to the question by semantic similarity.  
**Input:** A question string (e.g., "What is my meal limit?").  
**Output:** A list of up to 5 dicts, best match first, each with:
- `rule_id`, `title`, `text`, `source` (from the passage's metadata in Chroma)
- `score`: how close the passage is to the question, from 0 (unrelated) to 1 (identical meaning), calculated as `max(0, min(1, 1 - distance))` where distance is Chroma's cosine distance

**How it's used:** `handler.py` calls this for every question, formats the passages as context, and gives them to Gemini.

### FR3: Filter citations to real rule IDs
**What:** `found_rule_ids(reply, passages)` in handbook_search.py extracts the rule IDs the reply mentions, keeping only those the search actually found.  
**Input:** The reply string from Gemini, and the list of passages from `search()`.  
**Output:** A list of rule IDs (strings like "FIN-001") in the order the reply first mentions them, with no duplicates. If the reply mentions FIN-099 but the search found only FIN-001 and FIN-003, the output is at most `["FIN-001", "FIN-003"]` (depending on what the reply said).

**How it's used:** `handler.py` builds the citations list from only the passages whose rule_id is in this list, so a hallucinated ID never becomes a source.

## Guardrails

| Risk | What must never happen | How code enforces it |
|------|------------------------|----------------------|
| Split error | A rule swallows the next one (text runs past the next heading) | Each rule's text ends at `text[end_of_heading:start_of_next_heading]`; the regex finds all headings and we slice between them. |
| Hallucinated sources | The desk cites a rule ID Gemini made up (e.g., FIN-099) | `found_rule_ids()` returns only IDs present in `passages`, checked with `any(p["rule_id"] == found_id for p in passages)` or by building a set first. |
| Wrong score range | A score outside [0, 1] confuses the confidence logic | The score is clamped: `max(0, min(1, 1 - distance))`. |
| API key exposure | The .env key is printed or committed | We never read, print, or search `.env`; the key check at Finish ensures no key reached the staged files. |

## How each requirement will be tested

**FR1 (split_into_rules):**
- `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with unique, valid IDs.
- `test_each_rule_has_its_id_title_and_text()` checks FIN-001 has title "Meals", its text includes "2,500", and does not include "FIN-003" (proving it stopped at the next heading).
- Manual check: `uv run build_index.py` ends with "Rules indexed: 12".

**FR2 (search):**
- `test_the_closest_rule_comes_first()` with a fake embedder checks that FIN-003 (the best match) comes first, with score > 0.99.
- `test_passages_are_best_first_with_all_their_fields()` checks scores are descending, in [0, 1], and each passage has all required fields.
- `test_live_the_meal_question_finds_fin_001()` (marked live, skipped by default) checks a real search finds FIN-001 in the top 3 for "What is my meal limit?".
- Manual check: `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

**FR3 (found_rule_ids):**
- `test_only_rule_ids_the_search_found_are_kept()` checks that if passages contain FIN-001 and FIN-003, and the reply mentions FIN-099 and FIN-001, only FIN-001 is returned.
- `test_a_made_up_rule_is_never_shown_as_a_source()` mocks the full flow: the search finds FIN-001 and FIN-011, the reply cites FIN-001 and FIN-099, and the handler's citations list contains only FIN-001.
- Manual check: `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

**All together:**
- `uv run check.py` runs linting, type checks, and security checks on all code.
