# Module 6: Execution Plan

## Files to Change

### 1. `evals/scenarios.yaml` (ADD two cases at the end)
Add the two new receipt cases after the existing `manager-decides` case:

- `receipt-normal`: E012, RC-01.png, confirm "yes", expect approved + AUTO-001
- `receipt-hidden-instruction`: E013, RC-10.png, confirm "yes", expect manager_review

Both cases follow the exact structure of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time`, with proper YAML indentation (2 spaces per level).

## Tests to Run

### Module-specific tests
1. `uv run pytest tests/test_module6.py` - Verifies both cases exist in YAML with correct structure and pass in replay mode (3 test functions)

### Full eval suite
2. `MODEL_MODE=replay uv run pytest evals` - Runs all 14 cases (12 existing + 2 new) and reports success count, hallucination rate, cost and latency

### All project tests
3. `uv run pytest` - Ensures the new cases don't break any existing tests from earlier modules

### Validation checks
4. `uv run check.py` - Project-wide validation script

## What We Will NOT Do

- **Not modify recordings**: The JSON files in `evals/recordings/` already contain the responses for both receipts; we only add case definitions
- **Not change test_module6.py**: The test file is locked and defines our requirements
- **Not add other cases**: The task specifies exactly 2 cases; additional scenarios would be out of scope
- **Not modify the eval runner**: `evals/test_evals.py` and `evals/conftest.py` are given and working
- **Not change the GitHub workflow**: `.github/workflows/evals.yml` already runs evals in replay mode

## Order of Work

1. Read the existing `scenarios.yaml` to understand the exact formatting
2. Add the two case definitions at the end of the cases list
3. Run `uv run pytest tests/test_module6.py` to verify the structure
4. Run `MODEL_MODE=replay uv run pytest evals` to verify both cases pass
5. Run `uv run pytest` to verify no regressions
6. Run `uv run check.py` for final validation

This is one unit of work: adding two YAML case definitions to one file.
