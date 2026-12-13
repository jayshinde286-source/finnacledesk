# Requirements Verification Questions - Module 3a

## Question 1: Date field format
The tests check that `expense_date` is formatted as "2026-12-07" (YYYY-MM-DD). Should the tool also format `submitted_on` the same way, or keep it exactly as it appears in the CSV?

**Options:**
A. Format both `expense_date` and `submitted_on` as YYYY-MM-DD strings
B. Keep `submitted_on` exactly as it appears in the CSV
C. Format only `expense_date`, leave `submitted_on` as-is
D. Other (please describe)

**Recommended:** A - Consistency makes the tool easier to use, and the description should mention both date fields use the same format.

[Answer]:Dates stay as YYYY-MM-DD

---

## Question 2: Sorting by newest first
"Newest first" could mean sorting by `expense_date` (when the expense happened) or by `submitted_on` (when the claim was filed). Which date should determine the order?

**Options:**
A. Sort by `expense_date` descending
B. Sort by `submitted_on` descending
C. Sort by claim_id descending (they appear sequential in the data)
D. Other (please describe)

**Recommended:** A - The test shows E012's claims come back as EXP-0031 then EXP-0027, and EXP-0031's expense_date (2026-12-02) is after EXP-0027's (2026-11-20).

[Answer]:Sort by `expense_date` descending

---

## Question 3: Error message when no asker
When `ctx.request_context.meta` has no `asker_id`, the test expects an error with "asker" in the message. What should the exact error message be?

**Options:**
A. "No asker ID provided in request metadata"
B. "Missing asker_id in request"
C. "asker_id is required"
D. Other (please describe)

**Recommended:** A - Clear and descriptive for debugging.

[Answer]:The error for a missing asker uses the word "asker".

---

## Question 4: Amount field format
The CSV has amounts like "650" and "4200". Should the tool return them as numbers (650) or strings ("650")? And should the description say "rupees" or "Indian rupees (INR)"?

**Options:**
A. Return as numbers, describe as "amount in rupees"
B. Return as numbers, describe as "amount in Indian rupees (INR)"
C. Return as strings, describe as "amount in rupees"
D. Other (please describe)

**Recommended:** A - JSON numbers are easier for the model to work with, and "rupees" is clear enough in a Finance context.

[Answer]:"As whole numbers, as they are in the file, with no ₹ sign."

---

## Question 5: Fields to include
The test checks for these eight fields: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on. Should the tool also include `decided_by` from the CSV, even though the test doesn't check it?

**Options:**
A. Include all nine fields from the CSV (add decided_by)
B. Include only the eight fields the test checks
C. Include decided_by only for approved/rejected claims (skip it when status is "pending")
D. Other (please describe)

**Recommended:** A - Having all the data makes the tool more useful, and dropping a field is a hidden decision the student might not notice.

[Answer]:Include all nine fields from the CSV (add decided_by)

---

## Question 6: Logging behavior
The rule says "log to standard error only." Should the tool log every call, or only log errors?

**Options:**
A. Log every call with asker ID and claim count (like search_handbook does)
B. Log only when there's an error
C. Log nothing - the tool is simple enough
D. Other (please describe)

**Recommended:** A - Consistent with the existing tool, and useful for debugging.

[Answer]: Log every call with asker ID and claim count (like search_handbook does)

---

## Assumptions
1. The CSV files are well-formed and always exist in `data/`.
2. Employee IDs in `expense_claims.csv` match those in `employees.csv`.
3. An unknown employee (like E999) gets an empty list, not an error.
4. The tool reads the CSV fresh on every call (no caching for this module).
5. All dates in the CSV are already in YYYY-MM-DD format.
