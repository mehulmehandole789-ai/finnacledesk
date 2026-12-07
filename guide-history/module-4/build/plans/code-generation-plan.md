# Code Generation Plan: Module 4

## Steps

### Setup and helpers
- [x] Add import for `datetime.date` at the top of `claim_rules.py` (already imported)
- [x] Add import for `re` module for whitespace normalization
- [x] Write `_normalize_vendor(vendor: str) -> str` helper: lowercase, collapse multiple spaces to one using `re.sub(r"\s+", " ", vendor.strip()).lower()`

### Build the duplicate detection set
- [x] At the start of `decide_claim()`, create an empty set called `duplicate_set`
- [x] Loop through `earlier_claims` and add `(_normalize_vendor(claim["vendor"]), claim["expense_date"])` tuples to the set
- [x] Parse `claim["expense_date"]` from string to `datetime.date` using `datetime.date.fromisoformat()`

### Apply FIN-001: Meal limit by grade
- [x] Get the grade from `claim["grade"]`
- [x] Check if grade exists in `rules["meal_limit"]` dictionary
- [x] If grade exists, get the limit and check if `claim["amount"] <= limit`
- [x] If grade doesn't exist, mark check as failed (will trigger manager_review)
- [x] Create check dict for FIN-001 with descriptive "checked" text showing amount, limit, and grade

### Apply FIN-003: Deadline
- [x] Get `today` parameter (already a date object)
- [x] Calculate age: `(today - expense_date).days`
- [x] Check if age is `<= rules["max_age_days"]` (30)
- [x] Create check dict for FIN-003 with descriptive "checked" text showing the expense date, today, and age in days

### Apply FIN-008: Duplicate detection
- [x] Normalize the claim's vendor: `normalized = _normalize_vendor(claim["vendor"])`
- [x] Check if `(normalized, claim["expense_date"])` is in `duplicate_set`
- [x] Check passes if NOT in the set (not a duplicate)
- [x] Create check dict for FIN-008 with descriptive "checked" text

### Determine decision and decided_by
- [x] Collect all three checks in a list in order: `[fin001_check, fin003_check, fin008_check]`
- [x] Check if FIN-008 failed (is a duplicate): if so, decision="refused", decided_by="FIN-008"
- [x] Else check if FIN-003 failed (past deadline): if so, decision="refused", decided_by="FIN-003"
- [x] Else check if FIN-001 failed (over limit or unknown grade): if so, decision="manager_review", decided_by=""
- [x] Else all three passed: decision="approved", decided_by="AUTO-001"

### Return the result
- [x] Return dict with keys: "decision", "decided_by", "checks"
- [x] Remove the `raise NotImplementedError()` line

## Implementation Notes

**Why this order for decision logic:** The docstring says "refused with decided_by 'FIN-008' if a duplicate, else 'FIN-003' if past the deadline". This means duplicates take precedence. Only FIN-003 and FIN-008 can refuse; FIN-001 failures go to manager_review.

**Date comparison:** We parse the string once and work with date objects. The age calculation `(today - expense_date).days` gives us calendar days as an integer.

**Vendor normalization:** Using `re.sub(r"\s+", " ", ...)` replaces runs of any whitespace (spaces, tabs, newlines) with a single space, then `strip()` removes leading/trailing space, then `lower()` handles capitals.

**Check structure:** Each check dict has four keys: `rule_id` (string like "FIN-001"), `name` (human-readable description), `checked` (what was compared, with values), `passed` (boolean).
