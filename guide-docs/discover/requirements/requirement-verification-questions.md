# Requirements verification questions — Module 2

Before I write the requirements, I need to clarify a few design choices. Each question has options A to D, and a last option "Other". I've marked my recommended choice and the reason.

## 1. Rule text boundaries
When extracting a rule's text, should it include the heading line itself (e.g., "### FIN-001 Meals")?

A. **Yes, include the heading in the text field (recommended)** — The rule is easier to understand with its ID and title together.  
B. No, text starts right after the heading — The ID and title are already in separate fields.  
C. Include it in full_content only, not in text — Cleaner separation.  
D. Other (please describe)

**Why recommended:** The docstring says `full_content = f"{rule_id} {title}\n\n{text}"`, suggesting the heading is reconstructed, so text should not duplicate it. Option B is clearer.

**[Answer]:**

## 2. Whitespace in rule text
How should we handle leading/trailing whitespace in a rule's text?

A. **Strip leading and trailing whitespace (recommended)** — Clean, consistent passages for embedding.  
B. Keep all whitespace as-is — Preserve the exact markdown structure.  
C. Strip leading only — Keep trailing for readability.  
D. Other (please describe)

**Why recommended:** The module's goal is clean, searchable passages; extra whitespace doesn't help the search.

**[Answer]:**

## 3. Score clamping
Chroma's cosine distance is normally between 0 and 2. Should we clamp the score (1 - distance) to [0, 1]?

A. **Yes, clamp to [0, 1] (recommended)** — The docstring says "score from 0 to 1"; values outside this range mean something went wrong.  
B. No, return 1 - distance even if negative or > 1 — Trust the raw output.  
C. Warn if outside [0, 1] but keep the value — Log unexpected cases.  
D. Other (please describe)

**Why recommended:** The requirement is explicit: "a score from 0 to 1". Clamping handles floating-point edge cases.

**[Answer]:**

## 4. Rule ID extraction in found_rule_ids()
When searching for rule IDs in the reply, should we:

A. **Use the same RULE_ID pattern from handbook_search.py (recommended)** — Consistent with how IDs are defined.  
B. Use a stricter pattern that requires word boundaries — Avoid false matches inside other text.  
C. Use simple string matching for each passage's rule_id — Faster but may miss variations.  
D. Other (please describe)

**Why recommended:** The handbook already defines RULE_ID as `r"\b[A-Z]+-\d{3}\b"` with word boundaries, so it's both consistent and safe.

**[Answer]:**

## 5. Order of rule IDs in found_rule_ids()
"In the order the reply first names them" — if a rule ID appears twice in the reply, should it appear twice in the result?

A. **No, each ID appears once, in the order of first mention (recommended)** — Cleaner list; "first names them" suggests deduplication.  
B. Yes, each mention gets an entry — Preserves the reply's emphasis.  
C. Order by the passages' scores instead — Best matches first.  
D. Other (please describe)

**Why recommended:** The desk shows citations once per rule; duplicates in the list serve no purpose.

**[Answer]:**

## 6. Empty results
If the search finds no passages (unlikely with TOP_K=5), or if the reply cites no rule IDs, what should the functions return?

A. **Empty list [] (recommended)** — Python convention for "no results"; the caller can check length.  
B. None — Signals "not applicable" rather than "zero items".  
C. Raise an exception — Force the caller to handle it explicitly.  
D. Other (please describe)

**Why recommended:** The handler already checks `if passages:` and `if cited:`, so it expects a list (possibly empty).

**[Answer]:**

---

## Assumptions I'm making

1. **The handbook structure is stable:** Each rule starts with `### **RULE-ID Title**` and ends at the next heading or end of file.
2. **Chroma's cosine distance is reliable:** Distance values are in the expected range [0, 2] for normalized embeddings.
3. **Gemini may hallucinate rule IDs:** The reply might name IDs that don't exist, so found_rule_ids() must filter strictly.
4. **TOP_K is sufficient:** 5 passages are enough context for Gemini to answer; we won't need pagination or re-ranking.
5. **The saved handbook matches the live one:** The tests use the saved copy, so my implementation must work for that exact structure.

Please fill in the `[Answer]:` line under each question. If all my recommendations are correct, you can reply "All A" to approve them all at once.
