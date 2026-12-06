# Requirements Verification Questions: Module 4

## Questions

### 1. Date comparison boundary
When comparing the claim date to `today` for the 30-day deadline, should a claim with `expense_date` exactly 30 days before `today` pass or fail?

**Options:**
- A. Pass (30 days old is acceptable, 31 fails)
- B. Fail (only 29 days or less passes)
- C. Other (please describe)

**Recommended:** A. Pass (the test `test_thirty_days_old_passes` with expense_date "2026-11-09" and today "2026-12-09" expects approval, confirming 30 days is the limit, not 29)

[Answer]:a

---

### 2. Vendor normalization details
For duplicate detection, vendors are compared "ignoring capitals and extra spaces". Should we also handle other variations like punctuation or accents?

**Options:**
- A. Only lowercase and collapse whitespace (simple, matches the docstring)
- B. Also strip punctuation like periods and commas
- C. Also normalize accents (e.g., "Café" becomes "Cafe")
- D. Other (please describe)

**Recommended:** A. The docstring says "ignoring capitals and extra spaces" only. The test shows "CAFE AROMA" matching "Cafe  Aroma ", which is capitals + spaces. Keep it simple.

[Answer]: Aa

---

### 3. Grade not in meal_limit dictionary
If a claim has a grade that's not in the `meal_limit` dictionary (e.g., grade "4" or an empty grade ""), what should happen?

**Options:**
- A. Manager review with no specific error message
- B. Refused with a specific "unknown grade" error
- C. Treat it as unlimited (no limit check)
- D. Other (please describe)

**Recommended:** A. The docstring says "anything not clearly fine goes to manager_review". The test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this.

[Answer]: Ab

---

### 4. Check structure for "checked" field
Each check must record what was compared. How detailed should the "checked" field be?

**Options:**
- A. Brief: just the values (e.g., "2500 against 2500")
- B. Descriptive: include context (e.g., "amount ₹2500 against limit ₹2500 for grade 3")
- C. Minimal: just indicate the comparison happened
- D. Other (please describe)

**Recommended:** B. The test `test_each_check_says_what_was_compared` requires `check["checked"]` to be truthy. Looking at `claim_decision.py`, the guardrail checks are descriptive (e.g., "category read from the receipt: meal"). Match that style for consistency.

[Answer]: Bb

---

### 5. Order of rule application vs. order of checks
The docstring says rules apply "in this order: FIN-001, FIN-003, FIN-008". Should all three checks always run and appear in the checks list, or should we stop checking after the first failure?

**Options:**
- A. Run all three checks every time, report all three in the checks list
- B. Stop at the first failure (e.g., if over limit, don't check deadline or duplicates)
- C. Other (please describe)

**Recommended:** A. The test `test_a_claim_that_passes_all_three_rules_is_approved` expects `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`. All three checks must always appear. This gives visibility: you can see that a claim was both late and a duplicate.

[Answer]: Aa

---

### 6. Tie-breaking when multiple rules fail
If a claim fails multiple rules (e.g., over the limit and also a duplicate), which `decided_by` value should we return?

**Options:**
- A. The first failed rule in order (FIN-001, then FIN-003, then FIN-008)
- B. The last failed rule
- C. Duplicates (FIN-008) always win, then deadline (FIN-003), then meal limit (FIN-001)
- D. Other (please describe)

**Recommended:** C. The test `test_a_duplicate_wins_over_the_deadline` expects `decided_by == "FIN-008"` when both duplicate and deadline fail. The docstring says "refused with decided_by 'FIN-008' if a duplicate, else 'FIN-003' if past the deadline", confirming FIN-008 takes precedence.

[Answer]: Cc

---

## Assumptions

1. **Date format:** The `expense_date` in the claim dict is a string in "YYYY-MM-DD" format, which we parse to `datetime.date` for comparison.

2. **Amount is numeric:** The `amount` field in the claim dict is already a number (int or float), not a string.

3. **Vendor field exists:** Every claim in `earlier_claims` has a "vendor" field (may be empty string, but the key exists).

4. **Earlier claims structure:** Each dict in `earlier_claims` has at least "vendor" and "expense_date" keys, as shown in the tests.

5. **Rules dict structure:** The `rules` parameter always has the structure `{"meal_limit": {grade: amount}, "max_age_days": int}` as shown in the tests.

6. **Empty vendor handling:** An empty vendor string is a valid vendor for duplicate checking (two claims with empty vendor and same date are duplicates).
