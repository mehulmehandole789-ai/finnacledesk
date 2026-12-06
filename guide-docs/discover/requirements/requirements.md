# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a secure tool to the MCP server that returns an employee's own expense claims. The tool enforces data privacy: an employee can never see another person's claims, no matter how the question is phrased.

## Functional Requirements

### FR1: Return the asker's claims only
The tool returns all expense claims where the employee_id matches the asker, in JSON format, ordered newest first by submitted_on date.

**Test:** Call the tool as E017; it returns only EXP-0033. Call it as E012; it returns only EXP-0027 and EXP-0031 (newest first).

### FR2: Take no input from the model
The tool has zero input parameters. A Pydantic model with no fields validates the (empty) input.

**Test:** Check the tool's input schema through MCP list_tools; the properties dict is empty.

### FR3: Read the asker from the system, not the model
The tool reads who is asking with `getattr(ctx.request_context.meta, "asker_id", None)`. The desk puts this in the request's `_meta`; the AI model never sees it and cannot set it.

**Test:** The code uses `ctx.request_context.meta` to get asker_id; it is not a parameter.

### FR4: Return all claim fields
Each claim includes all fields from expense_claims.csv: claim_id, employee_id, expense_date, vendor, category, amount (as a number in rupees), status, decided_by, and submitted_on (dates in YYYY-MM-DD format).

**Test:** Call the tool as E017; check that the returned claim has all eight fields with correct names and formats.

### FR5: Handle unknown employees
If the asker's employee_id has no claims in the CSV, return an empty list.

**Test:** Call the tool as E999 (not in the data); it returns `[]`.

## Guardrails

### G1: No asker means no data
If `ctx.request_context.meta` has no asker_id, the tool raises an error that says the asker is missing. The tool never runs with an unknown caller.

**Enforced by:** Check `asker_id` at the start of the function; raise an error if it is None.

**Test:** Call the tool without setting `_meta.asker_id`; it fails with an error message containing "asker".

### G2: No way to override the asker
The tool has no parameters, so the AI model cannot pass an employee ID. The only source of identity is the system-provided `_meta.asker_id`.

**Enforced by:** A Pydantic input model with no fields.

**Test:** The input schema has no properties; a call with arguments would fail validation.

### G3: No secrets in output or logs
The tool writes output to the MCP protocol (standard output) and logs to standard error only. It does not print, log, or return sensitive data like API keys.

**Enforced by:** Use `logger.info()` for logging, never `print()`. Return only claim data, which is not secret.

**Test:** Code review confirms `logger` is used, not `print()`. The CSV data is synthetic test data.

## Test Summary

| Requirement | Test |
|-------------|------|
| FR1 | `uv run tools_check.py --as E017` returns EXP-0033 only |
| FR1 | `uv run tools_check.py --as E012` returns EXP-0027 and EXP-0031, newest first |
| FR2 | Tool's inputSchema has no properties |
| FR3 | Code reads `ctx.request_context.meta.asker_id` |
| FR4 | Returned claim has all eight fields with correct formats |
| FR5 | `uv run tools_check.py --as E999` returns empty list |
| G1 | Call without asker_id fails with error mentioning "asker" |
| G2 | Tool input schema has no properties |
| G3 | Code uses `logger`, not `print` |

All tests are in `tests/test_module3a.py` or run via `tools_check.py`.
