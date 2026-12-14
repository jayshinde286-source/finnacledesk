# Execution plan for Module 5

## Files to change

### `links.py` (modify)
Fill in the four empty functions:
1. `sign(payload, key)` — Create HMAC-SHA256 signature as hex
2. `make_token(claim_id, decision, expires_at, key)` — Build the four-part token
3. `check_token(token, key, now)` — Validate format, signature, and expiry
4. `record_decision(conn, claim_id, new_status)` — Update with guarded WHERE clause

## Tests to run

### Unit tests
- `uv run pytest tests/test_module5.py` — The locked tests for this module
- `uv run pytest` — All tests including earlier modules

### Integration tests
- `uv run approvals.py list` — Show waiting claims with their links
- `uv run approvals.py decide "<link>"` — Record a decision from a link

### Verification
- `uv run check.py` — All project checks

## What we will not do

- We will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (they are given and already work)
- We will not add logging or printing to the four functions (they are pure logic)
- We will not add input validation beyond what the requirements specify (the calling code guarantees valid inputs)
- We will not create new test files (the locked tests are sufficient)
- We will not change how the secret key is stored or loaded (that's in `approvals.py`)
- We will not add any web endpoints or UI (the manager pages already exist)

## Implementation notes

The four functions are independent but build on each other:
1. `sign()` is the foundation — it creates the HMAC signature
2. `make_token()` uses `sign()` to build a complete token
3. `check_token()` uses `sign()` to verify a token and validate its format
4. `record_decision()` is separate — it handles the database update with no dependency on the other three

We'll use Python's `hmac` module with `hashlib.sha256` for the signature, and `hmac.compare_digest()` for constant-time comparison. The token validation checks format first (using string operations and regex), then signature, then expiry.
