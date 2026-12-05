# Execution Plan - Module 2

## Overview
Implement three functions to enable RAG (retrieval-augmented generation) over the Finance handbook. No new files are created; only two existing files are modified to fill in the placeholder functions.

## Files to Modify

### 1. `build_index.py` - Function: `split_into_rules()`
**Location:** Line ~43 (the function marked "Module 2: yours to fill")

**What changes:** Replace the `NotImplementedError` with logic that:
- Uses `RULE_ID_PATTERN.finditer()` to find all rule headings in the handbook text
- For each match, extracts: group(1) as rule_id, group(2) as title
- Determines the rule's text by slicing from the end of the heading to the start of the next heading (or end of text)
- Strips leading/trailing whitespace from the text
- Builds the full_content string as `f"{rule_id} {title}\n\n{text}"`
- Returns a list of dicts with keys: rule_id, title, text, full_content

**Why:** This parses the handbook into separate passages for embedding and indexing.

---

### 2. `handbook_search.py` - Function: `search()`
**Location:** Line ~52 (the function marked "Module 2: fill in search()")

**What changes:** Replace the `NotImplementedError` with logic that:
- Calls `embed_question(question)` to get the query vector
- Calls `open_collection()` to get the ChromaDB collection
- Calls `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to find nearest passages
- Extracts results from the query response (ids, distances, metadatas)
- For each result, builds a passage dict with: rule_id, title, text, source from metadata, and score = max(0, min(1, 1 - distance))
- Returns the list of passages (already in best-first order from Chroma)

**Why:** This finds relevant handbook passages using vector similarity search.

---

### 3. `handbook_search.py` - Function: `found_rule_ids()`
**Location:** Line ~63 (the function marked "Module 2: fill in found_rule_ids()")

**What changes:** Replace the `NotImplementedError` with logic that:
- Extract all rule IDs mentioned in the reply using `RULE_ID.findall(reply)`
- Build a set of rule IDs that exist in passages: `{p["rule_id"] for p in passages}`
- Filter the found IDs to keep only those in the passages set
- Remove duplicates while preserving order (can use dict.fromkeys() trick)
- Return the filtered list

**Why:** This prevents hallucinated rule IDs from appearing as sources.

## Tests to Write

No new tests are required. All tests already exist in `tests/test_module2.py` and are locked.

## What Will NOT Be Done

1. **No changes to given helpers:** `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in build_index.py stay as-is.

2. **No changes to given search helpers:** `open_collection()` and `embed_question()` in handbook_search.py stay as-is.

3. **No changes to handler:** `handler.py` already uses the three functions we're filling; it doesn't need modification.

4. **No changes to dependencies:** `chromadb==1.5.9` and all other versions remain pinned.

5. **No changes to tests:** `tests/test_module2.py` is locked. Any additional tests (optional) would go in a new file.

6. **No UI changes:** The web interface (`ui/`, `main.py`) already displays citations and confidence; no changes needed.

7. **No changes to data files:** `.env`, `handbook/finance-policy.md`, and any existing `chroma_data/` stay as-is.

## Implementation Order

1. **First:** `split_into_rules()` - Must work before we can build the index
2. **Second:** `search()` - Needs an index to query
3. **Third:** `found_rule_ids()` - Works with search results

This order allows incremental testing: build index → test search → test filtering.

## Verification Steps

After implementation, verify with:
1. `uv run pytest tests/test_module2.py` - All tests pass
2. `uv run build_index.py` - Reports "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - Cites FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - No FIN-099 citation
5. `uv run check.py` - All quality checks pass
