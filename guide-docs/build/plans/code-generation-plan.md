# Code Generation Plan - Module 3a

## Steps

### 1. Add the input model for the claims tool
- [x] Create an empty Pydantic model `GetMyExpenseClaimsInput` that inherits from `BaseModel`
- [x] Add a docstring: "The checked input of get_my_expense_claims (empty: no inputs allowed)."
- [x] Ensure the class body has only `pass` (no fields)

### 2. Add the tool function signature and decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] Add the `@mcp.tool()` decorator (with no input annotations, since there are no parameters)
- [x] Add a docstring describing what the tool returns, the JSON structure with all 8 fields, their formats (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input

### 3. Read and validate the asker
- [x] Use `asker_id = asker_id_from(ctx)` to get who is asking (using the existing helper function)
- [x] Check if `asker_id is None`
- [x] If None, raise `ValueError("No asker_id in request meta: cannot return expense claims")`

### 4. Load and filter the CSV data
- [x] Import `csv` module at the top of the file
- [x] Open `data/expense_claims.csv` using `open()` with UTF-8 encoding
- [x] Use `csv.DictReader()` to read the CSV as dictionaries
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Store filtered claims in a list

### 5. Sort claims newest first
- [x] Sort the claims list by `submitted_on` field in descending order using `sorted()` with `reverse=True`

### 6. Convert amount to integer
- [x] For each claim dict, convert `claim["amount"]` from string to `int()`

### 7. Log the call
- [x] Use `logger.info()` to log the asker and the number of claims: `"get_my_expense_claims called by %s, returned %d claims"`

### 8. Return JSON
- [x] Use `json.dumps()` with `ensure_ascii=False` to convert the claims list to JSON
- [x] Return the JSON string

## Technical Notes

- The tool follows the same pattern as `search_handbook`: read asker with the helper, log to stderr, return JSON
- CSV reading is straightforward with DictReader, which gives us dicts with the column names as keys
- The amount field needs explicit conversion because CSV reads everything as strings
- Sorting by submitted_on works with string comparison because dates are in YYYY-MM-DD format
- No error handling needed for missing CSV file or malformed data (the requirements assume trusted data)
