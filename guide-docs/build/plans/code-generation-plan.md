# Code Generation Plan: Module 4

## Steps

- [x] **Step 1:** Add the `_normalize_vendor()` helper function
  - Takes a vendor string
  - Strips leading/trailing whitespace
  - Converts to uppercase
  - Collapses multiple internal spaces to one using `" ".join(vendor.split())`
  - Returns the normalized string

- [x] **Step 2:** Build the duplicate detection set
  - Create a set comprehension from `earlier_claims`
  - Each element is a tuple: `(_normalize_vendor(c["vendor"]), c["expense_date"])`
  - This runs once at the start, so each duplicate check is O(1)

- [x] **Step 3:** Parse the expense date
  - Use `date.fromisoformat(claim["expense_date"])` to convert the string to a date object
  - Store in a variable `expense_date`

- [x] **Step 4:** Create the FIN-001 check (meal limit by grade)
  - Get the employee's grade from `claim["grade"]`
  - Look up the limit: `rules["meal_limit"].get(grade)`
  - If no limit found (None) or grade is empty: `passed = False`
  - Otherwise: `passed = claim["amount"] <= limit`
  - Build check dict with rule_id="FIN-001", name="Meal expense within grade limit", checked="<amount> against <limit> for grade <grade>", passed=<bool>

- [x] **Step 5:** Create the FIN-003 check (30-day deadline)
  - Calculate age: `age_days = (today - expense_date).days`
  - Check: `passed = age_days <= rules["max_age_days"]`
  - Build check dict with rule_id="FIN-003", name="Expense within deadline", checked="<date> is <age> days old, limit is <max_age_days>", passed=<bool>

- [x] **Step 6:** Create the FIN-008 check (duplicate)
  - Normalize the claim's vendor: `normalized = _normalize_vendor(claim["vendor"])`
  - Check if `(normalized, claim["expense_date"])` is in the earlier_pairs set
  - `passed = (normalized, claim["expense_date"]) not in earlier_pairs`
  - Build check dict with rule_id="FIN-008", name="Not a duplicate", checked="<vendor> on <date>", passed=<bool>

- [x] **Step 7:** Determine the decision and decided_by
  - Put the three checks in a list: `checks = [fin001_check, fin003_check, fin008_check]`
  - If all three passed: `decision = "approved"`, `decided_by = "AUTO-001"`
  - Else if FIN-003 or FIN-008 failed (or both): `decision = "refused"`, `decided_by = "FIN-008" if FIN-008 failed else "FIN-003"`
  - Else (FIN-001 failed): `decision = "manager_review"`, `decided_by = ""`

- [x] **Step 8:** Return the result
  - Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`

- [x] **Step 9:** Run the module tests
  - Execute `uv run pytest tests/test_module4.py`
  - Verify all tests pass

- [x] **Step 10:** Run all project tests
  - Execute `uv run pytest`
  - Verify all tests pass, including earlier modules

- [x] **Step 11:** Test through the chat page flow
  - Run `uv run ask.py --receipt receipts/RC-14.png --as E012`
  - Run `uv run ask.py "Yes, file it" --as E012`
  - Verify output shows "Approved automatically (AUTO-001)"

- [x] **Step 12:** Run the style checker
  - Execute `uv run check.py`
  - Verify all checks pass
