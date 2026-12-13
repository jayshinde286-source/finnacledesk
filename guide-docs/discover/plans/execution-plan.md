# Execution Plan: Module 4 - Claim Decision

## Files to Change

### `claim_rules.py`
**What:** Replace the `raise NotImplementedError` stub with the complete `decide_claim()` implementation.

**Why:** This is the only file we're allowed to change. The function is currently a stub; we'll fill it in with the three rule checks and the decision logic.

**Changes:**
1. Add a helper function `_normalize_vendor(vendor: str) -> str` that strips whitespace, converts to uppercase, and collapses multiple spaces to one using `" ".join(vendor.split())`.
2. Build the duplicate-detection set at the start: `earlier_pairs = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`.
3. Parse the expense date: `expense_date = date.fromisoformat(claim["expense_date"])`.
4. Create three check dictionaries for FIN-001, FIN-003, and FIN-008, each with `rule_id`, `name`, `checked`, and `passed`.
5. Determine the decision and decided_by based on which checks passed.
6. Return the result dict.

## Tests to Write

**None.** The locked tests in `tests/test_module4.py` cover all requirements. We will not add extra tests for this module.

## Tests to Run

1. `uv run pytest tests/test_module4.py` - must pass all tests
2. `uv run pytest` - must pass all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - must show "Approved automatically (AUTO-001)"
4. `uv run check.py` - must pass all checks

## What We Will Not Do

- Change any other files (`claim_decision.py`, the test files, the data files, etc.)
- Add error handling for malformed inputs (the tests assume inputs are valid)
- Add logging or debug output
- Write additional tests
- Optimize beyond the required set-based duplicate detection
- Add features not in the requirements (such as checking other rule types or handling partial approvals)

## Scope

This is one unit of work: fill in one function in one file. The function is about 40-50 lines including the helper and documentation. We'll write it, run the tests, and confirm it works in the full flow through `ask.py`.
