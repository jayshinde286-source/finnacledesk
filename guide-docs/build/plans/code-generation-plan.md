# Code Generation Plan - Module 3a: Expense Claims Tool

## Steps

### Step 1: Add the input model
- [x] Add an empty Pydantic model `GetMyExpenseClaimsInput(BaseModel)` with no fields (just `pass` in the body)
- [x] Place it after the existing `SearchHandbookInput` model, before the tool functions

**Why:** This enforces that the tool accepts no input parameters. The Pydantic model validates the (empty) arguments the AI model provides.

---

### Step 2: Add the tool function signature and docstring
- [x] Add the `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] Write the docstring describing: what the tool returns (JSON list of expense claims), that it takes no input, and the format of each field (claim_id, employee_id, expense_date as YYYY-MM-DD, vendor, category, amount in rupees as a whole number, status, decided_by, submitted_on as YYYY-MM-DD)

**Why:** The docstring is what the AI model reads to understand the tool. It must be complete and accurate.

---

### Step 3: Read and validate the asker ID
- [x] Use `asker_id = asker_id_from(ctx)` to get the asker from metadata
- [x] Check if `asker_id is None`
- [x] If None, raise `ValueError("No asker ID provided in request metadata")`
- [x] Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** The tool must know who is asking before returning any data. The error message contains "asker" as required by the test.

---

### Step 4: Read the expense claims CSV
- [x] Import `csv` and `Path` at the top of the file
- [x] Open `data/expense_claims.csv` with `csv.DictReader`
- [x] Read all rows into a list

**Why:** The CSV file contains all expense claims. DictReader gives us each row as a dictionary with field names from the header.

---

### Step 5: Filter claims for the asker
- [x] Filter the list to keep only rows where `row["employee_id"] == asker_id`
- [x] Store the filtered claims in a variable

**Why:** This enforces the security requirement: only the asker's claims are returned.

---

### Step 6: Sort claims by expense date descending
- [x] Sort the filtered claims by `row["expense_date"]` in descending order (reverse=True)

**Why:** "Newest first" means the most recent expense_date appears first.

---

### Step 7: Format the output
- [x] Build a list of dictionaries, each with nine fields: claim_id, employee_id, expense_date, vendor, category, amount (converted to int), status, decided_by, submitted_on
- [x] Convert the list to JSON with `json.dumps(..., ensure_ascii=False)`
- [x] Log the result count with `logger.info("Returned %d claims for %s", len(claims), asker_id)`
- [x] Return the JSON string

**Why:** The tool returns JSON. Amounts must be integers. The log helps with debugging.

---

### Step 8: Run the tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it shows EXP-0033 only
- [x] Run `uv run tools_check.py --as E012` and verify it shows EXP-0031 and EXP-0027 in that order
- [x] Run `uv run check.py` and verify all checks pass

**Why:** These commands verify that the implementation meets all requirements.
