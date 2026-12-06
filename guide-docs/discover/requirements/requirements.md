# Requirements: Module 4 - Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review. The function applies three finance rules in pure Python with no AI, database, or file access, making the decision logic testable and impossible to manipulate through prompt injection.

## Functional Requirements

### FR-1: Meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1500, ₹2000, and ₹2500 respectively. If the grade is unknown or not in the rules, the claim goes to manager review (not approved).

**Test:** Claims at the exact limit pass. Claims one rupee over go to manager review. Grade 2 employee with ₹1800 passes; grade 1 with ₹1800 goes to review.

### FR-2: 30-day deadline (FIN-003)
The expense date must be at most 30 calendar days before today. A claim exactly 30 days old passes; 31 days old is refused with `decided_by="FIN-003"`.

**Test:** Expense date 30 days before today passes. 31 days before is refused by FIN-003.

### FR-3: Duplicate detection (FIN-008)
A claim is refused if the employee has an earlier claim with the same vendor and expense date. Vendors are compared ignoring capitals and collapsing multiple spaces to one (e.g., "CAFE AROMA" matches "Cafe  Aroma "). Same vendor on a different date is not a duplicate.

**Test:** Earlier claim with matching normalized vendor and date causes refusal with `decided_by="FIN-008"`. Same vendor on another day passes.

### FR-4: Decision output
Return a dict with:
- `decision`: "approved" (all three rules pass), "refused" (duplicate or deadline), or "manager_review" (over limit, unknown grade, or other unclear cases)
- `decided_by`: "AUTO-001" if approved, "FIN-008" if duplicate, "FIN-003" if past deadline, or "" for manager review
- `checks`: list of three dicts, one per rule, each with `rule_id`, `name`, `checked` (descriptive text of what was compared), and `passed` (boolean)

**Test:** All three checks always appear in order: FIN-001, FIN-003, FIN-008. When multiple rules fail, FIN-008 takes precedence over FIN-003 for `decided_by`.

## Guardrails

### GR-1: Pure function (no side effects)
`decide_claim()` must not call any AI, read any file, access any database, or check the system clock. Everything it needs arrives as arguments. This makes the function:
- **Testable:** Tests run instantly with no external dependencies
- **Tamper-proof:** No way for an AI or user to inject instructions that change the decision
- **Auditable:** The same inputs always produce the same output

**Enforcement:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today`. No imports of database, file, or AI modules. All tests in `test_module4.py` pass with no environment setup.

### GR-2: Fail-safe defaults
Anything not clearly approved goes to manager review, never to automatic approval. This includes:
- Amount over the grade's meal limit
- Grade not found in the meal_limit dictionary
- Any unexpected data format

**Enforcement:** The logic checks `if grade in rules["meal_limit"]` before trusting the limit. Amount comparisons use `<=` for pass, `>` for fail. The final decision logic only returns "approved" if all three checks pass.

### GR-3: Efficient duplicate detection
Build a set of normalized (vendor, date) pairs once from `earlier_claims`, then check the current claim with a single set lookup. This keeps performance constant regardless of how many earlier claims exist.

**Enforcement:** Create the duplicate set at the start of the function. Use a helper to normalize vendor names (lowercase, collapse whitespace). The FIN-008 check is `(normalized_vendor, expense_date) in duplicate_set`.

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module4.py`:** Eleven tests cover all three rules, boundary conditions, tie-breaking, and check structure. All tests pass with no database or API key required.

2. **Integration test with real receipt:** `uv run ask.py --receipt receipts/RC-14.png --as E012` reads a receipt, then `uv run ask.py "Yes, file it" --as E012` decides and stores it. The result is "Approved automatically (AUTO-001)".

3. **Existing tests still pass:** `uv run pytest` runs all tests from earlier modules to ensure nothing broke.

4. **Code quality:** `uv run check.py` verifies formatting, type hints, and no security issues.
