# Module 5: Execution Plan

## Files to change

1. **links.py** - Implement the four functions:
   - `sign()` - Create HMAC-SHA256 signatures
   - `make_token()` - Build tokens with signatures
   - `check_token()` - Validate tokens
   - `record_decision()` - Record decisions atomically

## Tests to run

1. **tests/test_module5.py** - The locked test suite for this module (12 test functions covering all four functions)
2. **Full test suite** - `uv run pytest` to ensure earlier modules still pass
3. **Terminal commands** - `uv run approvals.py list` and `uv run approvals.py decide "<link>"` to test the integration
4. **Code quality** - `uv run check.py` for linting and style checks

## What we will not do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Create new files besides updating `links.py`
- Add extra test files (the locked tests cover everything needed)
- Touch the secret key file `data/approval.key`
- Add logging or debugging output to the functions
- Handle edge cases beyond what the requirements and tests specify

## Implementation order

1. Implement `sign()` first - it's used by `make_token()` and `check_token()`
2. Implement `make_token()` - straightforward once `sign()` works
3. Implement `check_token()` - the most complex function with validation and comparison
4. Implement `record_decision()` - database operation, independent of the token functions
5. Run tests after each function to verify it works before moving on
