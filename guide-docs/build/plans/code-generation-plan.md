# Module 5: Code Generation Plan

## Step 1: Import required modules
- [x] Add imports for `hmac`, `hashlib`, and `re` at the top of links.py
- [x] Keep the existing `import sqlite3` that's already there

## Step 2: Implement sign()
- [x] Create HMAC object using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexdigest (automatically lowercase, 64 hex characters)
- [x] Remove the NotImplementedError

## Step 3: Implement make_token()
- [x] Build the payload string as f"{claim_id}.{decision}.{expires_at}"
- [x] Call sign(payload, key) to get the signature
- [x] Return f"{payload}.{signature}"
- [x] Remove the NotImplementedError

## Step 4: Implement check_token() - structure validation
- [x] Split the token by '.' and check it has exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, provided_signature from the parts
- [x] Validate claim_id matches the pattern r'^EXP-\d+$' using re.match()
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str is all digits using str.isdigit()
- [x] Validate provided_signature is exactly 64 characters and all are hex (0-9, a-f)
- [x] If any validation fails, return ("invalid", "", "")

## Step 5: Implement check_token() - signature verification
- [x] Build the payload from the first three parts: f"{claim_id}.{decision}.{expiry_str}"
- [x] Compute the expected signature using sign(payload, key)
- [x] Compare using hmac.compare_digest(provided_signature, expected_signature)
- [x] If signatures don't match, return ("invalid", "", "")

## Step 6: Implement check_token() - expiry check
- [x] Convert expiry_str to int: expires_at = int(expiry_str)
- [x] Check if now >= expires_at
- [x] If expired, return ("expired", claim_id, decision)
- [x] Otherwise return ("ok", claim_id, decision)
- [x] Remove the NotImplementedError

## Step 7: Implement record_decision()
- [x] Execute UPDATE with: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters (new_status, claim_id)
- [x] Get the row count from cursor.rowcount
- [x] Return True if rowcount == 1, False otherwise
- [x] Remove the NotImplementedError

## Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py -v` to test all functions
- [x] Run `uv run pytest` to ensure earlier modules still pass
- [x] Run `uv run approvals.py list` to check integration with real database
- [x] Run `uv run check.py` for code quality
