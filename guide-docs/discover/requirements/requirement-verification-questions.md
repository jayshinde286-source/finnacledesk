# Requirement Verification Questions: Module 4

## Question 1: Handling claims with no expense_date
If a claim arrives with an empty or malformed `expense_date`, should we:
- **A. Send to manager_review** (safest: anything unclear goes to a person)
- B. Refuse with FIN-003 (treating missing date as failing the deadline check)
- C. Assume the data is always valid (the tests don't cover this case)
- D. Other (please describe)

**Recommended:** A. This matches the principle "anything not clearly fine goes to manager_review".

[Answer]:

---

## Question 2: Earlier claims list content
The `earlier_claims` list contains this employee's claims already on file. Should we assume:
- **A. It includes only approved or pending claims** (refused duplicates wouldn't block future claims)
- B. It includes all claims regardless of their decision
- C. The function doesn't need to know; just check if (vendor, date) exists in the list
- D. Other (please describe)

**Recommended:** C. The docstring says "claims already on file", and the tests pass in simple dicts with just vendor and expense_date. We check presence, not status.

[Answer]:

---

## Question 3: Date comparison for FIN-003
When checking if a claim is "at most max_age_days old", should we:
- **A. Calculate (today - expense_date).days and pass if ≤ 30**
- B. Pass if expense_date >= (today - 30 days)
- C. Either A or B (they're equivalent)
- D. Other (please describe)

**Recommended:** C. Both are equivalent. I'll use A for clarity: `(today - expense_date).days <= rules["max_age_days"]`.

[Answer]:

---

## Question 4: Vendor normalization details
"Ignoring capitals and extra spaces" means normalizing both the claim's vendor and each earlier claim's vendor before comparing. Should we:
- **A. Strip leading/trailing spaces, convert to uppercase, collapse multiple spaces to one**
- B. Only strip and uppercase, leave internal spaces as-is
- C. Use Python's casefold() for case-insensitive comparison
- D. Other (please describe)

**Recommended:** A. The test shows "Cafe  Aroma " (with trailing space and double space) matching "CAFE AROMA", so we need full normalization: strip, uppercase, collapse internal spaces.

[Answer]:

---

## Question 5: Order of refusal reasons
The docstring says a duplicate is "refused" with decided_by "FIN-008" or "FIN-003" if past deadline. If a claim fails both, which wins?
- **A. FIN-008 (duplicate check comes last in the rule list, so it's the final refusal)**
- B. FIN-003 (deadline comes before duplicate in some sense)
- C. The test `test_a_duplicate_wins_over_the_deadline` shows FIN-008 wins
- D. Other (please describe)

**Recommended:** C. The test explicitly checks this: when a claim is both a duplicate and past the deadline, `decided_by` is "FIN-008". I'll check rules in order but let the last failure's rule_id be the decided_by.

[Answer]:

---

## Question 6: Check structure details
Each check needs `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`. Should "checked" be:
- **A. A human-readable sentence like "₹2,500 against limit of ₹2,500 for grade 3"**
- B. Just the values compared, like "2500 vs 2500"
- C. The test `test_each_check_says_what_was_compared` only requires that "checked" is truthy (non-empty) and "passed" is a bool
- D. Other (please describe)

**Recommended:** C, but I'll make it readable (like A) because the desk may show these checks to users. Example: "₹2,500 against meal limit of ₹2,500 for grade 3".

[Answer]:

---

## Assumptions

1. **Input validity:** The function receives well-formed inputs (claim has all required keys, amounts are numbers, dates in earlier_claims are strings in YYYY-MM-DD format). If this isn't safe, the function would need validation, but the tests suggest inputs are pre-validated.

2. **Date parsing:** The claim's `expense_date` is a string in "YYYY-MM-DD" format and can be parsed with `date.fromisoformat()`.

3. **Empty grade:** A grade of `""` (empty string) means the grade is unknown, so there's no limit to check against, which sends the claim to manager_review.

4. **Rules structure is stable:** The `rules` dict always has `{"meal_limit": {grade: amount, ...}, "max_age_days": int}`.

5. **Checks list order:** The three checks appear in the order FIN-001, FIN-003, FIN-008 in the returned checks list.
