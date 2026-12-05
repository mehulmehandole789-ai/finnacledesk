# Requirements: Module 1 - The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send employee questions to Google's Gemini AI model and return the answer with accurate token counts. This enables FinnacleDesk to answer help desk questions reliably while tracking the cost of each AI call through LangSmith.

## Functional Requirements

### FR1: Send question to Gemini and return answer
The function takes a message (the employee's question) and a system instruction (telling Gemini it's a help desk), calls Gemini's API, and returns the answer text.

**Implementation:** Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client, then call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant "gemini-3.5-flash-lite")
- `contents=message_text` (the question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the help desk persona)

**Test:** `test_it_returns_the_answer` verifies the function returns the reply text. `test_it_sends_the_question_and_the_instruction` verifies correct parameters are sent.

### FR2: Return accurate token counts
The function must read the real token counts from Gemini's response and return them in the format LangSmith expects: `input_tokens`, `output_tokens`, and `total_tokens`. These numbers determine the cost shown to administrators, so they must never be estimated or invented.

**Implementation:** Extract `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, and `usage_metadata.total_token_count` from the response object and map them to the dict keys `input_tokens`, `output_tokens`, and `total_tokens`.

**Test:** `test_it_returns_the_real_token_counts` checks the returned dict has the correct structure with values from the response (12, 5, 17 in the fake).

### FR3: Retry on failure
When Gemini is temporarily unavailable (overloaded, network issue), the function retries the call automatically. It makes at most 3 attempts total, waiting a little longer between each attempt (exponential backoff). After 3 failures, it raises `GeminiAPIError` so the handler can show a friendly message.

**Implementation:** Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. Wrap the API call logic in a helper function with this decorator, catching any exception from `generate_content()` as a retriable failure.

**Test:** `test_a_failure_is_retried` verifies one failure leads to a second attempt. `test_it_gives_up_after_three_attempts` verifies the function stops after 3 attempts and raises `GeminiAPIError`.

### FR4: Report total duration
The function returns how long the entire operation took, including all retry attempts and wait periods, so the help desk can monitor response times.

**Implementation:** Record `time.time()` before starting the first attempt, then calculate `time.time() - start_time` after getting a successful response (or after the final failure). Return this as a float in seconds.

**Test:** `test_it_reports_how_long_the_call_took` checks the duration field exists and is a non-negative number.

### FR5: Handle empty responses
If Gemini returns a response object but with no text content (empty or missing `.text` attribute), the reply field should contain an empty string `""`, not None or an exception.

**Implementation:** Use `getattr(response, "text", "")` or check if `.text` exists, returning `""` if not.

**Test:** Covered implicitly by the structure tests; the docstring specifies this behavior.

## Guardrails

### G1: API key security
The API key must stay in the `.env` file and never appear in code, logs, or any committed file. Exposing it would allow anyone to use our Gemini quota.

**Enforcement:** 
- Read the key only via `os.getenv("GEMINI_API_KEY")`, which is already in place
- Never log the key (logging is configured to show INFO level, which won't include the key)
- At Finish stage, run the key check command on staged files: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`

**Test:** Manual check at Finish. The key check must print nothing (no matches).

### G2: Don't modify given code
The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) and the existing structure of `gemini_client.py` (imports, `MODEL_NAME`, `GeminiAPIError`, `@traceable` line) must not change. This ensures the module integrates correctly with the rest of FinnacleDesk.

**Enforcement:** 
- Only edit the body of `call_gemini()` in `gemini_client.py`
- Keep `@traceable` decorator and all imports unchanged
- Don't modify `pyproject.toml` versions

**Test:** Visual inspection during code review. The execution plan will list only `gemini_client.py` as changing.

### G3: Accurate cost tracking
LangSmith calculates costs from the token counts in the returned dict. Invented or estimated token counts would give false cost data, breaking the desk's budget tracking.

**Enforcement:**
- Always read tokens from `response.usage_metadata`, never compute or estimate them
- Return `""` for empty responses rather than inventing a token count
- The `@traceable` decorator (already given) automatically sends the `usage_metadata` dict to LangSmith

**Test:** `test_it_returns_the_real_token_counts` verifies the exact values from the fake response appear in the return dict.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module1.py` runs 6 tests with a fake Gemini client (no API key needed). All must pass. One test marked `@pytest.mark.live` calls real Gemini and is skipped unless `RUN_LIVE=1`.

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` sends a real question through the handler and prints the reply with token counts. The counts must be positive integers, proving we read them from Gemini's response.

3. **Setup check:** `uv run check.py` validates the environment (Python version, dependencies, .env file). Every line must show PASS.

4. **Manual chat test (at Finish):** After approval, test through the web interface at `http://127.0.0.1:8000/` to verify the full integration.

---

**Word count:** ~850 words

This requirements document defines the five functional requirements (send/return, token counts, retry, duration, empty responses), three guardrails (key security, don't modify given code, accurate cost tracking), and how each will be tested. The implementation uses only the specified libraries and patterns from the module prompt.
