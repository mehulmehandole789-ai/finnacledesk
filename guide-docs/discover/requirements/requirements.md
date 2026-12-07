# Module 5: Requirements

## Goal

Implement four functions in `links.py` that create and validate cryptographically signed approval links, and record the manager's decision exactly once even if they click multiple times.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string using the secret key, returning 64 lowercase hexadecimal characters.

**Test:** Call `sign("EXP-0035.approve.1800172800", key)` and verify the result is 64 hex characters. Change one character in the payload or use a different key and verify the signature changes.

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` builds a token in the form `claim_id.decision.expires_at.signature`, where the signature covers the first three parts.

**Test:** Call `make_token("EXP-0035", "approve", 1800172800, key)` and verify the result has 4 dot-separated parts and the signature matches what `sign()` produces for the first three parts.

### FR3: Validate token structure and signature
`check_token(token, key, now)` returns `("ok", claim_id, decision)` if the token is well-formed with a valid signature and not expired. It returns `("invalid", "", "")` if the token has the wrong format (not 4 parts, claim ID doesn't match EXP-\d+, decision isn't approve or reject, expiry isn't digits, signature isn't 64 hex characters) or the signature doesn't match. It returns `("expired", claim_id, decision)` if the token is well-formed with a valid signature but `now >= expires_at`. Signatures are compared with `hmac.compare_digest` to prevent timing attacks.

**Test:** Create a valid token and verify it returns "ok". Change one character anywhere in the token and verify it returns "invalid". Create a token with expiry at or before `now` and verify it returns "expired". Create a token with another key and verify it returns "invalid".

### FR4: Record decisions atomically
`record_decision(conn, claim_id, new_status)` updates the claim's status and sets decided_by to 'manager' only if the claim's current status is 'manager_review'. It returns True if the UPDATE changed a row (this click was first), False if it changed nothing (the claim was already decided or doesn't exist). The function uses one guarded UPDATE with `WHERE claim_id = ? AND status = 'manager_review'` and checks the row count. It doesn't commit; the caller owns the transaction.

**Test:** Insert a claim with status 'manager_review'. Call `record_decision()` and verify it returns True and the status changed. Call it again with a different new_status and verify it returns False and the status didn't change. Update a claim to a different status first, then call `record_decision()` and verify it returns False.

## Guardrails

### G1: No forged or altered links
Every token carries an HMAC-SHA256 signature made with a secret key that only the server holds. Changing any character in the claim ID, decision, expiry or signature makes the token invalid. This is enforced by computing the expected signature from the token's first three parts and comparing it to the provided signature using `hmac.compare_digest`, which prevents timing attacks where the comparison time reveals how much of a forged signature was correct.

### G2: First click wins
Only the first click to approve or reject a claim records a decision. If the manager clicks Approve twice, or Approve then Reject, the second click changes nothing even if both requests arrive at the same moment. This is enforced by a single atomic UPDATE statement whose WHERE clause includes `status = 'manager_review'`. The database row is locked during the UPDATE, so concurrent transactions wait. Only one transaction will find the status still 'manager_review' and update it; all others get a row count of zero.

### G3: Secrets stay secret
The signing key in `data/approval.key` is never printed, logged, or committed to version control. The file is already in `.gitignore`. Code uses it only to call `hmac.new()`. The module's scope is limited to `links.py`; no other files change.
