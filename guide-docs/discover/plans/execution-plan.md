# Execution Plan - Module 3a: Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool function.

**Why:** This is the only file that needs to change. The tool is added after the existing `search_handbook` tool, following the same pattern.

**Changes:**
- Add an empty Pydantic model `GetMyExpenseClaimsInput` (no fields) to enforce that the tool takes no input parameters
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` with signature `get_my_expense_claims(ctx: Context) -> str`
- Read `asker_id` from `ctx.request_context.meta` using `getattr()`
- Raise `ValueError` if `asker_id` is `None`, with a message containing "asker"
- Read `data/expense_claims.csv` using Python's `csv` module
- Filter rows where `employee_id` matches the asker
- Sort by `expense_date` descending
- Format as JSON with all nine fields, amounts as integers, dates as strings
- Log to stderr with the asker ID and claim count
- Return the JSON string

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` has all the tests needed:
- `test_the_tool_exists` - tool is registered
- `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
- `test_claims_come_newest_first` - E012's claims are sorted correctly
- `test_each_claim_has_the_described_fields` - all fields present and formatted
- `test_the_tool_takes_no_inputs` - no input schema properties
- `test_a_call_with_no_asker_is_refused` - error when asker missing
- `test_an_unknown_employee_gets_no_claims` - E999 gets empty list

## Verification Commands

After writing the code:
1. `uv run pytest tests/test_module3a.py` - all tests pass
2. `uv run tools_check.py --as E017` - shows EXP-0033 only
3. `uv run tools_check.py --as E012` - shows E012's two claims in correct order
4. `uv run check.py` - all checks pass

## What This Plan Does NOT Include

- Changing any other files (`mcp_runtime.py`, `handler.py`, `main.py`, CSV files, or the test file)
- Adding filtering, aggregation, or write capabilities to the tool
- Caching the CSV data
- Adding a user stories document (not required by the module prompt)

## Unit of Work

This is one unit of work: adding a single tool function to the MCP server. The implementation follows the existing pattern from `search_handbook`, adapted for reading CSV data instead of searching the handbook.
