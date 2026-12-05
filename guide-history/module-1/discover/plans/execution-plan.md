# Execution Plan: Module 1 - The Gemini Call

## Files to Change

### 1. `gemini_client.py` (modify)
Fill in the body of the `call_gemini(message_text, system_instruction)` function. The function signature, imports, `MODEL_NAME`, `GeminiAPIError` class, and `@traceable` decorator are already in place and will not change.

**Changes:**
- Create a helper function decorated with `@retry` to handle the actual API call with automatic retries
- Measure total elapsed time from start to finish (including all retry attempts)
- Create Gemini client with API key from environment
- Call `generate_content()` with the specified model, contents, and config
- Extract reply text from response (or return empty string if none)
- Extract token counts from `response.usage_metadata` and map to the required dict keys
- Return a dict with `reply`, `usage_metadata`, and `duration` fields
- If all retries fail, raise `GeminiAPIError` with a short message

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` is locked and contains all required tests:
- `test_it_returns_the_answer` - verifies the reply text is returned
- `test_it_returns_the_real_token_counts` - verifies token counts are read from response
- `test_it_sends_the_question_and_the_instruction` - verifies correct parameters sent to API
- `test_it_reports_how_long_the_call_took` - verifies duration field exists
- `test_a_failure_is_retried` - verifies one failure leads to retry
- `test_it_gives_up_after_three_attempts` - verifies 3 attempts max, then raises error
- `test_live_gemini_answers` - calls real Gemini (skipped unless RUN_LIVE=1)

## Tests to Run

After implementation:
1. **Unit tests:** `uv run pytest tests/test_module1.py` - all 6 non-live tests must pass
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - must print reply with token counts
3. **Setup check:** `uv run check.py` - all lines must show PASS
4. **Chat page test:** Start server with `uv run main.py`, send a message via POST to `http://127.0.0.1:8000/api/chat` to verify full integration

## What We Will NOT Do

- **Not changing** any of the given files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`
- **Not changing** the locked test file `tests/test_module1.py`
- **Not changing** `pyproject.toml` or any library versions
- **Not changing** the imports, `MODEL_NAME`, `GeminiAPIError`, or `@traceable` decorator in `gemini_client.py`
- **Not adding** extra error handling beyond what the requirements specify (let exceptions propagate naturally)
- **Not adding** logging beyond what's already configured (the existing logger setup is sufficient)
- **Not validating** the API key or model name (assume environment is correctly configured)
- **Not creating** additional test files (the existing tests cover all requirements)

## Work Units

This is a single unit of work:
1. Implement the `call_gemini()` function body in `gemini_client.py`
2. Run all tests to verify correctness

---

This plan modifies only one file (`gemini_client.py`), uses the existing tests, and delivers exactly what the module prompt requests: a working Gemini API call with retry logic and accurate token reporting.
