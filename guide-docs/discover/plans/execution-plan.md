# Execution Plan: Module 4 - Claim Decision

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (currently raises NotImplementedError)

**Changes:**
- Add a helper function `_normalize_vendor(vendor: str) -> str` to lowercase and collapse whitespace
- Build a set of (normalized_vendor, expense_date) tuples from `earlier_claims` for duplicate checking
- Parse `claim["expense_date"]` from string to `datetime.date` for date arithmetic
- Check FIN-001: Get the meal limit for the claim's grade from `rules["meal_limit"]`; compare amount
- Check FIN-003: Calculate age in days using `(today - expense_date).days`; compare to `rules["max_age_days"]`
- Check FIN-008: Normalize the claim's vendor and check if `(normalized_vendor, expense_date)` is in the duplicate set
- Build the three check dicts with descriptive "checked" text
- Determine the decision and decided_by based on which checks passed, with FIN-008 taking precedence over FIN-003 for refusals
- Return the result dict

**Why this file:** The docstring contract is here, and the module's task is to fill in this one function.

## Tests to Write

No new tests. The locked test file `tests/test_module4.py` has eleven tests that cover:
- All three rules passing → approved with AUTO-001
- Exactly at meal limit → passes
- One rupee over meal limit → manager review
- Meal limit varies by grade
- Unknown grade → manager review  
- 30 days old → passes
- 31 days old → refused by FIN-003
- Duplicate vendor and date → refused by FIN-008
- Same vendor, different date → not a duplicate
- Duplicate takes precedence over deadline when both fail
- Each check records what was compared

## Tests to Run

1. `uv run pytest tests/test_module4.py` - the eleven locked tests
2. `uv run pytest` - all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - integration test expecting AUTO-001 approval
4. `uv run check.py` - code quality checks

## What I Will Not Do

- Change any file other than `claim_rules.py`
- Modify the locked test file `tests/test_module4.py`
- Add calls to AI, database, or file I/O inside `decide_claim()`
- Add validation of the input format (the caller `claim_decision.py` handles that)
- Add extra logic beyond the three rules (the desk's AUTO-001 guardrails are in `claim_decision.py`)
- Build a UI or API endpoint (the chat page already calls this through `claim_decision.decide()`)

## Estimated Size

One function of about 40-50 lines, plus a 3-line helper function. Total implementation: under 60 lines added to `claim_rules.py`.
