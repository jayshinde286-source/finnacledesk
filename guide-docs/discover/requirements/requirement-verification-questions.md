# Module 2: Requirement Verification Questions

## Question 1: Rule text boundaries
When extracting a rule's text, should it include the heading line itself (e.g., "### FIN-001 Meals"), or only the text that follows the heading until the next heading starts?

**A.** Include the heading line in the rule's text field  
**B.** Exclude the heading line from text; use only the content that follows (Recommended)  
**C.** Include heading in text but remove the markdown markers  
**D.** Other (please describe)

**Why B is recommended:** The docstring says "A rule's text runs from the end of its heading to the start of the next heading." The `full_content` field already contains "{rule_id} {title}\n\n{text}", so the heading information is preserved separately.

[Answer]:*B.** Exclude the heading line from text; use only the content that follows (Recommended) 

---

## Question 2: Score calculation edge cases
The score should be "1 minus the cosine distance, kept between 0 and 1." What should happen if Chroma returns a negative distance (which shouldn't happen with cosine, but could due to floating point errors)?

**A.** Clamp the score to [0, 1] range using max(0, min(1, score)) (Recommended)  
**B.** Raise an error if score goes outside [0, 1]  
**C.** Return the score as-is without clamping  
**D.** Other (please describe)

**Why A is recommended:** Defensive programming against floating-point edge cases ensures we always return valid scores. The tests expect scores in [0, 1].

[Answer]:**A.** Clamp the score to [0, 1] range using max(0, min(1, score))

---

## Question 3: Rule ID matching in found_rule_ids()
When searching for rule IDs in the reply text, should the search be case-sensitive?

**A.** Case-sensitive: match only "FIN-001", not "fin-001" (Recommended)  
**B.** Case-insensitive: match both "FIN-001" and "fin-001"  
**C.** Normalize the reply text to uppercase before matching  
**D.** Other (please describe)

**Why A is recommended:** The handbook's RULE_ID_PATTERN expects uppercase letters, and Gemini is instructed to cite rule IDs (e.g., FIN-001). The pattern is `\b[A-Z]+-\d{3}\b`.

[Answer]:**A.** Case-sensitive: match only "FIN-001", not "fin-001" (Recommended) 

---

## Question 4: Multiple mentions of the same rule ID
If the reply mentions the same rule ID multiple times (e.g., "FIN-001 says... and FIN-001 also covers..."), should that ID appear once or multiple times in the returned list?

**A.** Return each rule ID only once, in order of first mention (Recommended)  
**B.** Return the rule ID every time it appears  
**C.** Return rule IDs sorted by how many times they appear  
**D.** Other (please describe)

**Why A is recommended:** The docstring says "in the order the reply first names them", implying a list of unique IDs ordered by their first occurrence. This matches how citations are typically displayed.

[Answer]:**A.** Return each rule ID only once, in order of first mention

---

## Question 5: Empty or whitespace-only text in rules
If a rule heading is followed immediately by another heading (no text between them), should we include that rule with empty text?

**A.** Include the rule with empty string as text (Recommended)  
**B.** Skip rules with empty or whitespace-only text  
**C.** Raise an error if a rule has no text  
**D.** Other (please describe)

**Why A is recommended:** The handbook should be well-formed, but defensive code handles edge cases. Including empty rules (if any) allows the index-building to continue and surfaces the issue in the rule count.

[Answer]:**A.** Include the rule with empty string as text

---

## Question 6: Whitespace handling in extracted text
Should the extracted rule text have leading/trailing whitespace removed?

**A.** Strip leading and trailing whitespace from each rule's text (Recommended)  
**B.** Keep all whitespace as-is  
**C.** Normalize all whitespace (collapse multiple spaces to one)  
**D.** Other (please describe)

**Why A is recommended:** The docstring says "with spaces trimmed." Clean text makes for better embeddings and display.

[Answer]:**A.** Strip leading and trailing whitespace from each rule's text

---

## Assumptions

Based on the task requirements and existing code, I'm making these assumptions unless you tell me otherwise:

1. **Chroma distance is always non-negative:** Cosine distance in Chroma's implementation is in [0, 2], so score = 1 - distance will naturally be in [-1, 1], but we clamp it to [0, 1].

2. **TOP_K is respected even if fewer results exist:** If the handbook has fewer than TOP_K rules, we return all of them.

3. **The given RULE_ID_PATTERN is correct:** We'll use it as-is without modification: `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'`.

4. **Passages list is never empty when calling found_rule_ids():** The handler only calls it when passages exist, but we'll handle empty passages gracefully by returning an empty list.

5. **ChromaDB query returns results sorted by distance:** We trust Chroma's query() to return results in order of increasing distance (best matches first).

6. **No pre-filtering of results:** We return all TOP_K results from Chroma, even if their scores are very low.
