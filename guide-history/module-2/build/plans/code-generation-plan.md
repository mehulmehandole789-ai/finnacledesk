# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id from group(1) and title from group(2)
- [x] Calculate text boundaries: from match.end() to the next match's start (or end of text)
- [x] Extract and strip the rule's text content
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content
- [x] Test: Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Test: Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query embedding vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Query collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract ids, distances, and metadatas from query results
- [x] Build list of passage dicts, each containing:
  - rule_id, title, text, source from metadata
  - score calculated as `max(0, min(1, 1 - distance))`
- [x] Return the passages list (already ordered best-first by Chroma)
- [x] Test: Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Test: Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the AI reply
- [x] Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter the found IDs to keep only those present in the valid set
- [x] Remove duplicates while preserving first-appearance order (use `list(dict.fromkeys(filtered))`)
- [x] Return the filtered list of rule IDs
- [x] Test: Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Test: Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

## Step 4: Run full test suite
- [x] Run all Module 2 tests: `uv run pytest tests/test_module2.py -v`
- [x] Verify all non-live tests pass (live test skipped without RUN_LIVE=1)

## Step 5: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"

## Step 6: Test end-to-end with CLI
- [x] Test meal question: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Test hallucination prevention: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 (made-up rule ID)

## Step 7: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass (formatting, linting, type hints)

## Step 8: Final verification
- [x] Review all test outputs match success criteria
- [x] Confirm no changes to locked files (handler.py, tests/test_module2.py, etc.)
- [x] Prepare test report with real output from all verification steps
