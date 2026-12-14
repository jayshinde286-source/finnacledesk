# Requirement verification questions for Module 5

## Question 1: Token validation order
When `check_token()` finds multiple problems with a token (e.g., expired AND the signature doesn't match), which outcome should it return?

A. Return "invalid" for any signature or format problem, even if the token is also expired (signature check comes first)  
B. Return "expired" if the expiry check fails, even if the signature is also wrong (expiry check comes first)  
C. Check format and signature first; only return "expired" if those pass but the time is past  
D. The order doesn't matter as long as one error is caught  
E. Other (please describe)

**Recommended: C** — Check format and signature first, then expiry. A forged token shouldn't get the courtesy of "expired"; it should be "invalid".

[Answer]:A. Return "invalid" for any signature or format problem, even if the token is also expired (signature check comes first) 

---

## Question 2: Claim ID format validation
Should `check_token()` validate that the claim ID matches the pattern `EXP-\d+` (like EXP-0035)?

A. Yes, reject any token where the claim ID doesn't match the pattern  
B. No, accept any claim ID as long as the signature is valid  
C. Only check that the claim ID is not empty  
D. Other (please describe)

**Recommended: A** — The docstring says "claim IDs look like EXP-0035", and validating the format prevents accepting tokens for claims that could never exist.

[Answer]:Yes, reject any token where the claim ID doesn't match the pattern

---

## Question 3: Expiry boundary condition
The docstring says "now is at or after the expiry" means expired. Should a token with expires_at = 1800000000 be considered expired when now = 1800000000?

A. Yes, expired (now >= expires_at)  
B. No, still valid (now > expires_at, so equality is valid)  
C. Other (please describe)

**Recommended: A** — The docstring says "at or after", which means `>=`. Once the expiry second arrives, the link is expired.

[Answer]:Yes, expired (now >= expires_at)

---

## Question 4: Empty or whitespace decision value
If `record_decision()` is called with an empty string or whitespace for `new_status`, what should happen?

A. Proceed with the UPDATE; the WHERE clause will handle it  
B. Validate that new_status is not empty before running the UPDATE  
C. The calling code (approvals.py) guarantees new_status is valid, so no check is needed  
D. Other (please describe)

**Recommended: C** — `approvals.py` only passes "approved" or "rejected" from the DECISIONS dictionary, so the function doesn't need to validate it.

[Answer]:`approvals.py` only passes "approved" or "rejected" from the DECISIONS dictionary, so the function doesn't need to validate it

---

## Question 5: Database error handling
If the UPDATE in `record_decision()` raises an exception (e.g., database locked, foreign key violation), should the function catch it?

A. No, let the exception propagate; `approvals.py` wraps it in a transaction and will roll back  
B. Yes, catch it and return False  
C. Yes, catch it and re-raise with a more descriptive message  
D. Other (please describe)

**Recommended: A** — The docstring says "approvals.py runs this inside its own transaction", and the code in `approvals.py` has try/except around the transaction block.

[Answer]:The docstring says "approvals.py runs this inside its own transaction", and the code in `approvals.py` has try/except around the transaction block.

---

## Question 6: Token parts with extra dots
If a token has more than three dots (e.g., "EXP-0035.approve.1800000000.extra.abc123..."), should it be rejected?

A. Yes, reject it as invalid (wrong form)  
B. No, as long as the first three parts and signature are correct  
C. Split on dots and check that there are exactly 4 parts  
D. Other (please describe)

**Recommended: C** — The token form is exactly `claim_id.decision.expiry.signature` with three dots. Tokens with extra dots should be invalid.

[Answer]: The token form is exactly `claim_id.decision.expiry.signature` with three dots. Tokens with extra dots should be invalid.


---

## Assumptions

1. **Character encoding**: The payload for HMAC is encoded as UTF-8 (Python's default for string.encode()).

2. **Hexadecimal case**: The signature uses lowercase hexadecimal characters (a-f, not A-F), as shown in the test (`test_the_signature_is_hmac_sha256_in_hex` checks only "0123456789abcdef").

3. **Decision values**: The only valid decision values are "approve" and "reject" (as defined in `approvals.py` DECISIONS dictionary).

4. **Expiry format**: The expiry is a string of 1-12 digits representing seconds since 1970 UTC (unix timestamp), validated by checking it's all digits and can be converted to int.

5. **Signature length**: The signature is exactly 64 hexadecimal characters, no more, no less.

6. **Return value for record_decision**: Returns True if one row was updated (first click), False if zero rows were updated (already decided or not waiting).

7. **No logging or printing**: None of the four functions will log or print anything, keeping them as pure logic functions.
