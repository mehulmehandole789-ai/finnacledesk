# Module 2 Requirements: RAG over the Finance Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook as the source of truth, ensuring the Finance team can verify every answer by showing only real handbook rules as sources.

## Functional Requirements

### FR1: Parse handbook into indexed rules
**What:** `split_into_rules()` must extract all 12 rules from the handbook markdown.

**How:** Each rule starts with a heading matching `### **RULE-ID Title**` (e.g., `### **FIN-001 Meals**`). The rule's text includes all content from the end of its heading until the next `###` heading (or end of file), including paragraphs and nested bullet lists under `>`. Leading and trailing whitespace is stripped.

**Output:** Each rule returns a dict with:
- `rule_id`: the identifier (e.g., "FIN-001")
- `title`: the rule name (e.g., "Meals")
- `text`: the rule's content
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" but not "FIN-003".

---

### FR2: Search handbook by semantic similarity
**What:** `search()` must find the TOP_K (5) most relevant handbook passages for a given question.

**How:** Convert the question to a vector using `embed_question()` (task type RETRIEVAL_QUERY), query the ChromaDB collection using `open_collection()`, and return the closest passages ordered by relevance (best first). The score is calculated as `1 - cosine_distance`, clamped to the range [0, 1] to handle floating-point edge cases.

**Output:** A list of dicts (up to TOP_K=5), each with:
- `rule_id`, `title`, `text`, `source`: from the passage's metadata
- `score`: relevance score from 0 to 1

**Test:** `test_the_closest_rule_comes_first()` verifies the fake embedder points to FIN-003 and it appears first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks descending scores, all fields present, and length ≤ TOP_K.

---

### FR3: Filter rule IDs to prevent hallucinations
**What:** `found_rule_ids()` must return only rule IDs that appear in BOTH the AI's reply AND the search results.

**How:** Scan the reply text for all rule ID patterns (`\b[A-Z]+-\d{3}\b` using the given RULE_ID regex), then filter to keep only IDs present in the passages list. Return them in the order they first appear in the reply, with no duplicates.

**Output:** A list of strings, each a valid rule ID that was found by the search.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 (made-up) is filtered out while FIN-001 (found) is kept. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies the full integration with handler.py citations.

## Guardrails

### G1: No hallucinated sources
**Risk:** The AI might invent plausible-sounding rule IDs (e.g., FIN-099) that don't exist in the handbook.

**Prevention:** `found_rule_ids()` acts as a filter, checking every rule ID the AI mentions against the actual search results. Only IDs present in `passages` are returned.

**Enforcement:** The handler uses only these filtered IDs to build citations. Test `test_a_made_up_rule_is_never_shown_as_a_source()` explicitly verifies FIN-099 is never shown.

---

### G2: Accurate rule boundaries
**Risk:** One rule's text might swallow the next rule's content, mixing information incorrectly.

**Prevention:** `split_into_rules()` stops each rule's text at the next `###` heading, using the heading regex to find boundaries.

**Enforcement:** Test `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 does not contain "FIN-003".

---

### G3: Preserve data privacy
**Risk:** API keys could be exposed in logs or committed to version control.

**Prevention:** Keys remain in `.env` file, which is gitignored. No code reads or prints `.env` contents.

**Enforcement:** Pre-commit key check scans staged files: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

---

### G4: Stable dependencies
**Risk:** A different ChromaDB version might change distance calculations or API behavior.

**Prevention:** Keep `chromadb==1.5.9` as pinned in pyproject.toml. Don't modify dependency versions.

**Enforcement:** Code review and version control - any pyproject.toml change is immediately visible.

## Testing Strategy

1. **Unit tests (no API key needed):** Use the saved handbook copy, a fake embedder, and an ephemeral Chroma collection to test each function in isolation.

2. **Integration test with real index:** `uv run build_index.py` must report "Rules indexed: 12".

3. **End-to-end CLI tests:** 
   - `ask.py "What is my meal limit?"` must cite FIN-001
   - `ask.py "What does rule FIN-099 say?"` must show no citation for FIN-099

4. **Code quality:** `uv run check.py` must pass (linting, formatting, type hints).

5. **Live search test (optional, requires key):** `test_live_the_meal_question_finds_fin_001()` runs only when RUN_LIVE=1 is set.
