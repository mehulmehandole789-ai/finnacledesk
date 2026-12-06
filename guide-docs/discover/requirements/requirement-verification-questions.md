# Requirements Verification Questions - Module 3a

## Questions

### 1. How should the tool handle an employee ID that doesn't exist in employees.csv?

A. Return an error message  
B. Return an empty list of claims  
C. Return claims anyway (employees.csv might be outdated)  
D. Other (please describe)

**Recommended:** B - Return an empty list of claims, because the employee might be real but have no claims yet, or the employees.csv file might not be complete. The tests expect this behavior.

[Answer]:B

### 2. When a claim has no decided_by value (like EXP-0033), should it be included in the results?

A. Yes, include all claims regardless of status  
B. No, only include approved claims  
C. Only include claims that have been decided  
D. Other (please describe)

**Recommended:** A - Include all claims. An employee should see their pending claims as well as approved ones. The test expects EXP-0033 (which is pending) to be returned.

[Answer]:A

### 3. What fields should each claim have in the JSON output?

A. All fields from expense_claims.csv exactly as they are  
B. All fields, but rename some (e.g., expense_date to date)  
C. Only a subset of fields (e.g., omit decided_by)  
D. Other (please describe)

**Recommended:** A - All fields exactly as they are, because the test checks for specific field names like "expense_date", "submitted_on", "decided_by", etc. Keeping the CSV structure makes the tool predictable.

[Answer]:A

### 4. How should amounts be represented in the JSON?

A. As numbers (integers for rupees)  
B. As strings (e.g., "650", "4200")  
C. As formatted strings with currency (e.g., "₹650")  
D. Other (please describe)

**Recommended:** A - As numbers, because the CSV has them as numbers and that's the standard for financial data in JSON. The description will say "amounts in rupees" so the model knows the currency.

[Answer]:A

### 5. Should the tool log each call to stderr?

A. Yes, log the asker and the number of claims returned  
B. Yes, log the asker only  
C. No, don't log at all  
D. Other (please describe)

**Recommended:** A - Log the asker and the count, following the pattern of search_handbook which logs "search_handbook called by E012". This helps with debugging and security audits.

[Answer]:A

## Assumptions

1. The CSV files (expense_claims.csv and employees.csv) are trusted data and don't contain malicious content.
2. The CSV structure matches what I've read: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.
3. Dates in the CSV are already in YYYY-MM-DD format.
4. The "newest first" order means sorted by submitted_on descending (newest submission first).
5. The tool will be called from the same runtime that calls search_handbook, so the same logging and error-handling patterns apply.
6. Empty string values in the CSV (like decided_by for pending claims) should be preserved as empty strings in JSON, not converted to null.
