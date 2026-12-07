# Module 5: Requirement Verification Questions

## Question 1: Token structure validation
When checking a token, should malformed claim IDs (not matching the pattern EXP-\d+) be rejected as invalid?

**Options:**
A. Yes, reject any claim ID that doesn't match EXP-\d+ (recommended)
B. No, accept any claim ID as long as the signature is valid
C. Only validate the claim ID format in production, not in tests
D. Other (please describe)

**Recommendation:** A. The tests show that tokens have claim IDs like "EXP-0035", and validating this prevents accepting garbage that happens to have a valid signature.

[Answer]:a

## Question 2: Expiry time boundary
When a token's expiry equals the current time (now == expires_at), should it be considered expired?

**Options:**
A. Yes, expired at exactly the expiry time (recommended)
B. No, only expired after the expiry time passes
C. Use a grace period of a few seconds
D. Other (please describe)

**Recommendation:** A. The test `test_an_expired_link_is_refused()` checks that `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, showing that expiry at exactly NOW counts as expired.

[Answer]:a

## Question 3: Database error handling in record_decision
If the UPDATE in record_decision affects 0 rows because the claim_id doesn't exist in the database at all, should this return False (same as "already decided")?

**Options:**
A. Yes, return False for any 0-row-count result (recommended)
B. No, raise an exception if the claim doesn't exist
C. Check whether the claim exists first, then decide
D. Other (please describe)

**Recommendation:** A. The function's contract is "return True if this click was first", so False covers both "already decided" and "claim not found". The calling code in approvals.py handles this by checking the claim status afterward.

[Answer]:a

## Question 4: Signature comparison timing safety
The rules say to use `hmac.compare_digest` to compare signatures. Should this apply only when comparing the full signature, or also when validating the hex format?

**Options:**
A. Use compare_digest only for the final signature comparison (recommended)
B. Use compare_digest for every string comparison in the function
C. Also use compare_digest when checking the token format
D. Other (please describe)

**Recommendation:** A. The timing-safe comparison matters when comparing secrets (the signature). Checking the format (counting dots, checking hex characters) doesn't leak information about the key.

[Answer]:a

## Assumptions

1. **HMAC encoding:** The payload for HMAC-SHA256 will be encoded as UTF-8 bytes, as the docstring says "payload (as UTF-8)".

2. **Token format:** Tokens have exactly 4 parts separated by dots: claim_id.decision.expiry.signature. Any other format is invalid.

3. **Decision values:** Valid decisions are only "approve" and "reject". Any other value makes the token invalid.

4. **Signature format:** The signature is exactly 64 lowercase hexadecimal characters (0-9, a-f). Mixed case or wrong length is invalid.

5. **Database atomicity:** The calling code in approvals.py manages the transaction, so record_decision just executes the UPDATE without beginning or committing.

6. **Return values on invalid tokens:** For invalid tokens, check_token returns empty strings for claim_id and decision, as specified in the docstring and tests.
