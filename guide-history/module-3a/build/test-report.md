# Test Report - Module 3a

## Test Execution Summary

All tests passed successfully. The `get_my_expense_claims` tool correctly returns an employee's own claims, enforces data privacy, and handles all edge cases.

## 1. Module 3a Tests (`uv run pytest tests/test_module3a.py`)

**Result:** `7 passed in 20.66s`

All 7 locked tests passed:
- The tool exists in the MCP server
- E017 sees only their claim (EXP-0033)
- E012 sees only their claims (EXP-0031, EXP-0027), newest first
- Each claim has all 8 required fields with correct formats
- The tool has no input parameters (empty schema)
- Calls without an asker are refused with an error mentioning "asker"
- Unknown employees (E999) get an empty list

## 2. Manual Verification - E017 (`uv run tools_check.py --as E017`)

**Result:** Returns 1 claim, EXP-0033 only

```json
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Analysis:** E017 has exactly one claim in the CSV (EXP-0033, pending status). The tool returned it with all fields correctly formatted: dates as YYYY-MM-DD, amount as integer 4200 (rupees), and decided_by as empty string (not null) for pending claims. No other employee's claims appear.

## 3. Manual Verification - E012 (`uv run tools_check.py --as E012`)

**Result:** Returns 2 claims (EXP-0031, EXP-0027), newest first

```json
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Analysis:** E012 has two claims. They are sorted by submitted_on descending: EXP-0031 (submitted 2026-12-02) appears before EXP-0027 (submitted 2026-11-21). Both are approved claims with decided_by set to AUTO-001. Only E012's claims appear.

## 4. Full System Check (`uv run check.py`)

**Result:** `8/8 checks passed`

```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
```

**Analysis:** All existing functionality remains intact. The MCP server addition did not break the handbook search, the chat endpoint, or any other module's work.

## Security Verification

The tool's security model is correct:
- **No input parameters:** The input schema has no properties, so the AI model cannot name an employee
- **System-provided identity:** The asker comes from `ctx.request_context.meta.asker_id`, which the desk sets; the model never sees or controls it
- **Validation:** Calls without an asker_id raise ValueError with a clear message
- **Data isolation:** Each employee sees only their own claims; no test found a leak

## Conclusion

All success criteria met. The tool is ready for the student's manual checks.
