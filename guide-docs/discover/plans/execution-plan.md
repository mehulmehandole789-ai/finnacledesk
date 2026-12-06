# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Change type:** Add new tool function

**What will be added:**
- An empty Pydantic model `GetMyExpenseClaimsInput` with no fields (to enforce zero inputs)
- A tool function `get_my_expense_claims()` decorated with `@mcp.tool()`
- Logic to:
  - Read asker_id from `ctx.request_context.meta` using `getattr()`
  - Raise an error if asker_id is None
  - Load `data/expense_claims.csv` using Python's csv module
  - Filter claims where employee_id matches the asker
  - Sort claims by submitted_on descending (newest first)
  - Convert amount field to int
  - Return as JSON
  - Log the call to stderr with asker and claim count

**Why this file:** This is the MCP server where all tools live. The existing `search_handbook` tool is the pattern to follow.

## Files That Will Not Change

- `tests/test_module3a.py` - locked test file
- `mcp_runtime.py` - already handles _meta correctly
- `data/expense_claims.csv` - data file
- `data/employees.csv` - data file
- All other project files

## Tests to Run

1. `uv run pytest tests/test_module3a.py` - all 7 tests in the locked test file must pass
2. `uv run tools_check.py --as E017` - manual verification that E017 sees only EXP-0033
3. `uv run tools_check.py --as E012` - manual verification that E012 sees only their claims
4. `uv run check.py` - all existing checks still pass

## What Will Not Be Done

- No changes to the chat page or handler (Module 3b will add the agent that calls this tool)
- No new CLI commands beyond the existing tools_check.py
- No validation of the CSV data structure (we trust the data files)
- No caching of CSV data (the tool reads fresh each time, which is fine for this small dataset)
- No authentication or authorization beyond checking asker_id exists (the system provides the asker_id securely)

## Work Estimate

This is one small unit of work: add one function to one file. It follows the existing pattern of `search_handbook` closely.
