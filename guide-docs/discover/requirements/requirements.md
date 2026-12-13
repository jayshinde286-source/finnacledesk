# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a secure tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims. The tool enforces data privacy: an employee sees only their own claims, never another employee's data.

## Functional Requirements

### FR1: Tool declaration and interface
The tool is declared with FastMCP's `@mcp.tool()` decorator in `finnacle_mcp_server/server.py`. It accepts **no input parameters** (enforced by an empty Pydantic model), so the AI model has no way to specify an employee ID in the tool call.

**Test:** `test_the_tool_takes_no_inputs` checks that `inputSchema` has no properties.

### FR2: Caller identification
The tool reads the asker's employee ID from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta object is set by `mcp_runtime.py` and is never controlled by the AI model.

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without meta and expects an error containing the word "asker".

### FR3: Data filtering
The tool reads `data/expense_claims.csv` and returns only the rows where `employee_id` matches the asker's ID. If the asker is not in the claims file (or the file has no matching claims), the tool returns an empty list.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_an_unknown_employee_gets_no_claims` verifies E999 gets an empty list.

### FR4: Sorting
Claims are sorted by `expense_date` descending (newest expense first).

**Test:** `test_claims_come_newest_first` checks that E012's claims are returned as EXP-0031 (expense_date 2026-12-02) before EXP-0027 (expense_date 2026-11-20).

### FR5: Output format
The tool returns a JSON array of claim objects. Each claim has nine fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are formatted as YYYY-MM-DD strings. Amounts are whole numbers (integers) with no currency symbol.

**Test:** `test_each_claim_has_the_described_fields` checks that the eight required fields are present and that `expense_date` is formatted as "2026-12-07".

### FR6: Tool description
The tool's docstring describes what it returns, the format of each field (dates as YYYY-MM-DD, amounts in rupees), and explicitly states that it takes no input.

**Test:** Manual review of the docstring, and `test_the_tool_takes_no_inputs` indirectly confirms no inputs are accepted.

### FR7: Logging
The tool logs each call to standard error with the asker ID and the number of claims returned, following the pattern of `search_handbook`. No output goes to standard output (which would break the MCP protocol).

**Test:** Manual inspection of logs during test runs.

## Guardrails

### G1: No cross-employee data access
The tool **never** returns claims belonging to a different employee, regardless of how the tool is called or what arguments the AI model provides. The asker ID comes exclusively from the system-controlled request metadata.

**Enforcement:** The tool has no input parameters. The employee ID is read from `ctx.request_context.meta.asker_id`, which is set by `mcp_runtime.py` and cannot be influenced by the AI model's tool call arguments.

**Test:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` both verify that only the asker's claims are returned.

### G2: Missing asker is an error
If `asker_id` is not present in the request metadata, the tool raises an error immediately. It never returns claims without knowing who is asking.

**Enforcement:** Check `asker_id` at the start of the tool. If `None`, raise a `ValueError` with a message containing "asker".

**Test:** `test_a_call_with_no_asker_is_refused` verifies the error.

### G3: MCP protocol integrity
The tool writes no data to standard output (which would corrupt the JSON-RPC messages between the desk and the MCP server). All logs go to standard error.

**Enforcement:** Use `logger.info()` for logging, never `print()`.

**Test:** If standard output is corrupted, all MCP tests fail immediately with a protocol error.

## Out of Scope
- Filtering by status, date range, or category (the tool returns all of an employee's claims).
- Aggregating or summarizing claims (the tool returns raw claim data).
- Writing or updating claims (this is a read-only tool).
- Caching (the CSV is read fresh on every call).
