# Requirements: Module 4 - Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate an expense claim based on three financial rules, using only the data passed as arguments (no AI, no files, no database, no clock). This keeps the decision logic testable and impossible to fool with crafted receipt text.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)
The claim amount must be at or below the meal limit for the employee's grade. The limits come from `rules["meal_limit"]` (a dict mapping grade strings like "1", "2", "3" to rupee amounts). A claim for ₹2,500 by a grade-3 employee passes if the limit is ₹2,500; ₹2,501 fails. If the employee's grade is empty or not in the limit table, the function cannot confirm the claim is fine, so it goes to manager review.

**Test:** Compare `claim["amount"]` against `rules["meal_limit"][claim["grade"]]`. Record the check with what was compared (the amount, the limit, the grade) and whether it passed.

### FR2: Check the 30-day deadline (FIN-003)
The expense date must be at most `rules["max_age_days"]` days old, counting from `today`. An expense exactly 30 days old passes; 31 days old is refused. Dates are compared as `datetime.date` objects, never as strings, so the comparison is accurate across month and year boundaries.

**Test:** Parse `claim["expense_date"]` with `date.fromisoformat()`, compute `(today - expense_date).days`, and pass if `<= rules["max_age_days"]`. Record the check with the expense date, today's date, the age in days, and pass/fail.

### FR3: Check for duplicates (FIN-008)
The claim is a duplicate if `earlier_claims` contains a claim with the same vendor name and expense date. Vendor names match ignoring case and extra spaces: "Cafe  Aroma " (with double space and trailing space) matches "CAFE AROMA". Build a set of normalized `(vendor, date)` pairs once at the start from `earlier_claims`, then check the current claim's pair with a single set lookup.

**Test:** Normalize each vendor by stripping whitespace, converting to uppercase, and collapsing multiple spaces to one. Build `{(normalized_vendor, expense_date) for each in earlier_claims}`. Check if `(normalized_claim_vendor, claim["expense_date"])` is in the set. Record the check with the vendor, date, and pass/fail.

### FR4: Decide the outcome
The three checks run in order (FIN-001, FIN-003, FIN-008). The decision logic:
- If all three checks pass, the decision is `"approved"` with `decided_by: "AUTO-001"`.
- If FIN-003 or FIN-008 fails, the decision is `"refused"`. If both fail, `decided_by` is `"FIN-008"` (the duplicate check wins, as shown in the test).
- If FIN-001 fails (over the limit or no limit known), the decision is `"manager_review"` with `decided_by: ""` (an empty string). Anything not clearly fine goes to a person, never to automatic approval.

**Test:** Return `{"decision": ..., "decided_by": ..., "checks": [...]}` where each check is `{"rule_id": ..., "name": ..., "checked": "...", "passed": bool}`.

## Guardrails

**G1: No side effects.** The function is pure: it reads only its arguments and returns a result. No AI call, no file read, no database query, no system clock. This makes it fast, testable with simple unit tests, and impossible to trick with external data.

**G2: Duplicates found in constant time per check.** Build the duplicate-detection set once, so each claim's duplicate check is O(1). With thousands of earlier claims, checking each one in a loop would be slow; a set lookup is instant.

**G3: Dates compared as dates, not strings.** `date.fromisoformat()` parses "2026-11-08" into a `date` object. Subtracting two dates gives a `timedelta`, and `.days` is the count. String comparison would fail across month boundaries ("2026-11-30" vs "2026-12-01").

**G4: Anything unclear goes to manager review.** If the grade has no limit, or the employee's grade is unknown (empty string), the function cannot confirm the claim is within policy, so it escalates to `"manager_review"`. This is safer than guessing or refusing outright.

**G5: Code enforces the decision priority.** When multiple rules fail, the function returns the correct `decided_by` as specified: FIN-008 wins over FIN-003. This is enforced in code by checking which refusal rules failed and choosing the last one.

## How Each Requirement Will Be Tested

- **Unit tests in `tests/test_module4.py`** (locked, cannot be changed): These cover all three rules, edge cases (exactly at the limit, 30 vs 31 days, vendor name normalization), unknown grades, and the decision priority when multiple rules fail.

- **Integration test via `ask.py`**: File receipt RC-14.png as employee E012, confirm it, and verify it's approved with AUTO-001. This proves the function works in the full flow with real rule data, employee grades, and the claims database.

- **Style and format check with `uv run check.py`**: Ensures the code follows the project's Python style.

- **All earlier module tests still pass**: The change is isolated to `claim_rules.py`, so earlier tests confirm we haven't broken anything.
