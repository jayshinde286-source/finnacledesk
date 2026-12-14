# Requirements for Module 5: Signed links and "first click wins"

## Goal
Enable the manager to approve or reject claims through secure, signed links that cannot be forged or altered, where only the first decision is recorded even if the manager clicks multiple times.

## Functional requirements

### FR1: Generate secure signatures
The `sign()` function creates an HMAC-SHA256 signature of a payload string using a secret key. The signature is returned as 64 lowercase hexadecimal characters. This ensures that any change to the payload (claim ID, decision, or expiry) produces a completely different signature.

**Test:** Call `sign("EXP-0035.approve.1800172800", KEY)` and verify it returns the expected 64-character hex string. Verify that changing any input character produces a different signature.

### FR2: Create signed tokens
The `make_token()` function creates a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (hex) of the first three parts joined by dots. The token uniquely identifies which claim, which decision (approve or reject), when the link expires, and proves it came from the desk.

**Test:** Call `make_token("EXP-0035", "approve", LATER, KEY)` and verify the token has exactly four dot-separated parts and starts with "EXP-0035.approve."

### FR3: Validate tokens strictly
The `check_token()` function validates a token's format and signature, returning `(outcome, claim_id, decision)`. It checks in this order:
1. Format: exactly 4 parts separated by dots
2. Claim ID: matches pattern EXP-\d+
3. Decision: is "approve" or "reject"
4. Expiry: is 1-12 digits
5. Signature: is exactly 64 hexadecimal characters
6. Signature match: computed signature matches the token's signature (using `hmac.compare_digest`)
7. Expiry check: now < expires_at (token is not expired)

If any format or signature check fails, return `("invalid", "", "")`. If all checks pass but now >= expires_at, return `("expired", claim_id, decision)`. If all checks pass, return `("ok", claim_id, decision)`.

**Test:** Verify that a good token returns "ok". Verify that changing any character (in claim ID, decision, expiry, or signature) returns "invalid". Verify that a token at or past its expiry returns "expired". Verify that a badly-formed token returns "invalid".

### FR4: Record decision atomically
The `record_decision()` function updates the claims table only if the claim is still waiting for the manager, using one SQL UPDATE with a WHERE clause that includes `status = 'manager_review'`. It returns True if one row was updated (this was the first click), or False if zero rows were updated (someone already decided, or the claim is not waiting). The function does not commit; the caller manages the transaction.

**Test:** In a test database with a claim in manager_review status, verify that the first call returns True and updates the status and decided_by. Verify that a second call returns False and changes nothing. Verify that a claim not in manager_review status is never changed.

## Guardrails

### G1: Signatures prevent forgery
Every token includes an HMAC-SHA256 signature created with a secret key that only the desk holds. Changing any part of the token (claim ID, decision, expiry) invalidates the signature. The signature check uses `hmac.compare_digest()` instead of `==`, so the time taken to compare does not reveal how many characters matched (this prevents timing attacks where an attacker tries millions of guesses and measures response times to gradually discover the correct signature).

**Enforced by:** The `check_token()` function rejects any token whose recomputed signature doesn't match, using `hmac.compare_digest()` for constant-time comparison.

### G2: First click wins
Once a decision is recorded, no second click can change it. Even if the manager clicks Approve twice, or Approve and then Reject, or two people open links at the exact same moment, only the first click's decision is stored. This is enforced with a single UPDATE statement whose WHERE clause requires `status = 'manager_review'`. After the first decision, the status changes to "approved" or "rejected", so the WHERE clause fails and the UPDATE affects zero rows.

**Enforced by:** The `record_decision()` function uses `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'` and returns True only if the row count is 1. No separate read-then-write, which would allow a race condition.

### G3: Expired links are refused
Every link has an expiry time (48 hours from when it was created). After that time, the link cannot be used, even if the signature is valid. This limits the window in which a link could be misused if someone else saw it.

**Enforced by:** The `check_token()` function compares the current timestamp (`now`) against the token's expiry. If now >= expires_at, it returns "expired" and the calling code refuses the decision.

### G4: The secret key never leaks
The secret key (stored in `data/approval.key`) is never printed, logged, or committed to version control. It is loaded only inside `approvals.py` and passed to the functions in `links.py` as a parameter. The functions in `links.py` receive it, use it, and discard it without storing or printing it.

**Enforced by:** None of the four functions in `links.py` log or print anything. The key file is in `.gitignore`. The Finish checklist includes a grep for key patterns in staged files.

## Testing approach

- **Unit tests**: `tests/test_module5.py` (locked) tests each function directly with known inputs and outputs.
- **Integration test**: `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the full flow from listing claims to recording a decision.
- **Verification**: `uv run check.py` runs all project checks. `uv run pytest` runs all tests including earlier modules.
