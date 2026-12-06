# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When parsing rules from the handbook, should the rule's text include:
- A) Only the paragraph(s) under its heading, stopping at the next `###` heading
- B) The paragraph(s) plus any nested content (like bullet lists under `>`)
- C) Everything including sub-sections until the next same-level heading
- **D) The paragraphs and nested lists, stopping at the next `###` heading (RECOMMENDED)**

**Why D:** The test expects "2,500" to be in FIN-001's text (which is in the nested list), and it must stop before FIN-003's heading. This matches how handbook rules naturally include their bullet points as part of the rule.

[Answer]:

---

## Question 2: Handling whitespace in rule text
When extracting rule text, should I:
- A) Keep all whitespace exactly as it appears
- **B) Strip leading/trailing whitespace, but preserve internal formatting (RECOMMENDED)**
- C) Normalize all whitespace to single spaces
- D) Remove all extra whitespace completely

**Why B:** This is standard practice for text processing - trim the edges but keep the internal structure for readability and embedding quality.

[Answer]:

---

## Question 3: Score calculation edge cases
If Chroma returns a cosine distance outside the expected range (e.g., negative or > 1 due to floating-point errors), should I:
- A) Return the raw value (1 - distance)
- **B) Clamp the score to [0, 1] range using max(0, min(1, score)) (RECOMMENDED)**
- C) Raise an error
- D) Return 0 as a safe default

**Why B:** The spec says "kept between 0 and 1". Clamping handles floating-point edge cases gracefully without crashing, which is defensive programming.

[Answer]:

---

## Question 4: Rule ID extraction in found_rule_ids()
When scanning the AI reply for rule IDs, should I:
- **A) Find all matches of the pattern `\b[A-Z]+-\d{3}\b` and filter to only those in passages (RECOMMENDED)**
- B) Only look for IDs that are explicitly cited with phrases like "per" or "see"
- C) Use natural language processing to understand context
- D) Extract IDs only from parentheses like (FIN-001)

**Why A:** The regex pattern is already given in `handbook_search.py` as `RULE_ID`. This is simple, reliable, and matches the test cases which show IDs appearing in various contexts.

[Answer]:

---

## Question 5: Duplicate rule IDs in reply
If the AI mentions the same rule ID multiple times (e.g., "FIN-001 says X. Also FIN-001 covers Y"), should found_rule_ids() return:
- **A) Each ID only once, in order of first appearance (RECOMMENDED)**
- B) The ID multiple times, once per mention
- C) Only the most frequently mentioned ID
- D) IDs sorted alphabetically

**Why A:** The spec says "in the order the reply first names them", implying uniqueness and chronological order. This matches typical citation behavior where you list each source once.

[Answer]:

---

## Question 6: Empty search results
If the handbook search returns zero passages (edge case, shouldn't happen with real data), should found_rule_ids():
- **A) Return an empty list (RECOMMENDED)**
- B) Return None
- C) Raise an exception
- D) Return all rule IDs mentioned in the reply

**Why A:** Empty passages means nothing was found, so no IDs can be validated. An empty list is the natural result and matches the return type `List[str]`.

[Answer]:

---

## Assumptions

1. **The handbook format is stable:** All rules follow the pattern `### **RULE-ID Title**` with the given RULE_ID_PATTERN.

2. **Chroma distance metric:** The collection uses cosine distance (as set in build_index.py with `"hnsw:space": "cosine"`).

3. **Embeddings are consistent:** The same model (gemini-embedding-2) with appropriate task types (RETRIEVAL_DOCUMENT for indexing, RETRIEVAL_QUERY for searching) is used throughout.

4. **TOP_K is sufficient:** Returning 5 passages provides enough context for Gemini without overwhelming it.

5. **Case sensitivity:** Rule IDs are always uppercase (the pattern requires it), so case-sensitive matching is correct.

6. **No partial matching:** A rule ID like "FIN-01" or "FIN-0001" is not considered a match for FIN-001.
