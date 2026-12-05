# Code Generation Plan: Module 1 - The Gemini Call

## Implementation Steps

### Step 1: Create retry-decorated helper function
- [x] Create inner function `_make_api_call()` that takes `client`, `message_text`, and `system_instruction` as parameters
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Inside this function, call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object from generate_content
- [x] This function will automatically retry on any exception, up to 3 attempts with exponential backoff

### Step 2: Set up timing and client
- [x] At the start of `call_gemini()`, record the start time: `start_time = time.time()`
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`

### Step 3: Call API with retry handling
- [x] Wrap the helper call in a try-except block
- [x] In the try block, call `response = _make_api_call(client, message_text, system_instruction)`
- [x] In the except block (catching any Exception), raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`
- [x] The tenacity decorator will handle the retry logic automatically

### Step 4: Extract response data
- [x] After successful response, extract reply text: `reply = getattr(response, "text", "")`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

### Step 5: Calculate duration and return
- [x] Calculate elapsed time: `duration = time.time() - start_time`
- [x] Build and return the result dict with three keys:
  - `"reply": reply`
  - `"usage_metadata": {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`
  - `"duration": duration`

### Step 6: Remove placeholder
- [x] Remove the `raise NotImplementedError("Module 1: fill in call_gemini()")` line

## Testing Steps

### Step 7: Run unit tests
- [x] Execute `uv run pytest tests/test_module1.py`
- [x] Verify all 6 non-live tests pass (the `@pytest.mark.live` test should be skipped)
- [x] Quote the pytest summary line in the test report

### Step 8: Run CLI test
- [x] Execute `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify it prints a reply from Gemini
- [x] Verify the usage section shows positive token counts (input_tokens, output_tokens, total_tokens all > 0)
- [x] Quote the usage output in the test report

### Step 9: Run setup check
- [x] Execute `uv run check.py`
- [x] Verify every line shows PASS
- [x] Quote the full output in the test report

### Step 10: Test via chat page route
- [x] Start the server with `uv run main.py` (let it run in background)
- [x] Send a POST request to `http://127.0.0.1:8000/api/chat` with JSON body containing a test message
- [x] Verify the response includes a reply and usage data
- [x] Stop the server
- [x] Document the test result

---

**Total steps:** 10 (6 implementation + 4 testing)

Each checkbox will be ticked as I complete that step, keeping you informed of progress throughout the build.
