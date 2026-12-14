# Code generation plan for Module 5

## Implementation steps

### Step 1: Import required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` for claim ID pattern validation

### Step 2: Implement `sign()` function
- [x] Create HMAC-SHA256 digest using `hmac.new(key, payload.encode(), hashlib.sha256)`
- [x] Convert the digest to hexadecimal using `.hexdigest()`
- [x] Return the 64-character lowercase hex string
- [x] Remove the `NotImplementedError`

### Step 3: Implement `make_token()` function
- [x] Build the payload by joining claim_id, decision, and str(expires_at) with dots
- [x] Call `sign(payload, key)` to get the signature
- [x] Join payload and signature with a dot to form the complete token
- [x] Return the token string
- [x] Remove the `NotImplementedError`

### Step 4: Implement `check_token()` function — Part A: Format validation
- [x] Split the token on dots
- [x] Check that there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, signature from the parts
- [x] Validate claim_id matches pattern `^EXP-\d+$`; if not, return `("invalid", "", "")`
- [x] Validate decision is "approve" or "reject"; if not, return `("invalid", "", "")`
- [x] Validate expiry_str is 1-12 digits; if not, return `("invalid", "", "")`
- [x] Validate signature is exactly 64 hexadecimal characters; if not, return `("invalid", "", "")`

### Step 5: Implement `check_token()` function — Part B: Signature and expiry validation
- [x] Convert expiry_str to int
- [x] Build the payload by joining claim_id, decision, and expiry_str with dots
- [x] Call `sign(payload, key)` to compute the expected signature
- [x] Compare using `hmac.compare_digest(signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check if now >= expires_at; if so, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`
- [x] Remove the `NotImplementedError`

### Step 6: Implement `record_decision()` function
- [x] Execute UPDATE with: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters `(new_status, claim_id)`
- [x] Get the row count from `cursor.rowcount`
- [x] Return `True` if row count is 1 (first click), `False` otherwise
- [x] Remove the `NotImplementedError`

### Step 7: Verify the implementation
- [x] Run `uv run pytest tests/test_module5.py` and confirm all tests pass
- [x] Run `uv run pytest` and confirm all tests pass including earlier modules
- [x] Run `uv run check.py` and confirm all checks pass

## Notes

- The validation order in `check_token()` matters: format and signature checks come before expiry check
- Use `hmac.compare_digest()` instead of `==` for constant-time comparison to prevent timing attacks
- The `record_decision()` function does not commit; the caller manages the transaction
- Each step removes one `NotImplementedError` as the function is completed
