# Requirement Verification Questions for Module 1

Please answer each question by writing your choice (A, B, C, D, or Other) on the `[Answer]:` line.

---

## Question 1: Retry behavior on transient errors
When Gemini returns a temporary failure (like 503 overloaded), the function should retry. Which errors should trigger a retry?

**Options:**
- A. Retry on any exception from the generate_content call
- B. Retry only on network/connection errors (like timeouts, connection refused)
- C. Retry on RuntimeError and Exception types (the test uses RuntimeError)
- D. Retry on specific HTTP status codes if available (429, 500, 503)

**Recommended:** A
**Why:** The tests show RuntimeError being raised for "503 The model is overloaded," suggesting we should catch broad exceptions. The tenacity retry decorator can handle any exception from the generate_content call.

[Answer]:

---

## Question 2: What should the duration field measure?
The function returns a "duration" field showing how long the call took.

**Options:**
- A. Only the successful API call time (not including failed retry attempts)
- B. Total elapsed time including all retry attempts and wait periods
- C. Only the network request time (excluding response processing)
- D. The time to process the response (not the API call)

**Recommended:** B
**Why:** This gives an accurate picture of how long the user waited, which is important for a help desk. If retries happen, the user experiences the full wait.

[Answer]:

---

## Question 3: Empty response handling
If Gemini returns a response but with no text content, what should the reply field contain?

**Options:**
- A. Return None
- B. Return an empty string "" (as the docstring says)
- C. Raise an exception
- D. Return a default message like "No response"

**Recommended:** B
**Why:** The docstring explicitly says `reply: the answer's text ("" if there is none)`, so we should return an empty string and let the handler decide how to present it.

[Answer]:

---

## Question 4: Timing precision
The duration should be measured in seconds. What precision do we need?

**Options:**
- A. Integer seconds (round to nearest second)
- B. Float with full precision (like 1.2847563 seconds)
- C. Float rounded to 2 decimal places (like 1.28 seconds)
- D. Milliseconds as an integer

**Recommended:** B
**Why:** Python's time measurements give float precision naturally, and handler.py rounds it to 2 decimals when displaying (`round(duration, 2)`). We should return full precision and let the display layer round as needed.

[Answer]:

---

## Question 5: Error message in GeminiAPIError
After 3 failed attempts, we raise GeminiAPIError. What message should it contain?

**Options:**
- A. The full stack trace of the last error
- B. A short message like "Gemini API unavailable after 3 attempts"
- C. The original error message from Gemini
- D. Just "API Error" with no details

**Recommended:** B
**Why:** The rules say "raise GeminiAPIError with a short message," and handler.py shows this to employees as "having trouble connecting right now," so a brief, clear message is appropriate.

[Answer]:

---

## Assumptions

Based on the code I've read, I'm making these assumptions:

1. **API key validation**: The code assumes `GEMINI_API_KEY` exists in .env. We won't add validation for a missing key since tests provide "test-key-not-real" and the real environment should have it configured.

2. **Response structure**: I assume the Gemini response object has:
   - `.text` attribute for the reply text
   - `.usage_metadata` with `.prompt_token_count`, `.candidates_token_count`, and `.total_token_count`
   This matches what the fake client in tests provides.

3. **Thread safety**: Since this is a web service, I assume each request gets its own call_gemini() invocation. We don't need locks or shared state.

4. **Model availability**: The hardcoded MODEL_NAME "gemini-3.5-flash-lite" is assumed to be valid and available. We won't validate the model name.

5. **Config object construction**: The test checks for `GenerateContentConfig(system_instruction=...)`, so I'll construct the config exactly that way.

6. **Tenacity decorator usage**: Since tenacity is imported and the rules specify its parameters, I'll use the `@retry` decorator on the actual API call logic, not on the outer function (which needs to measure total duration).

---

Do these assumptions work for you? Please fill in your answers above and let me know if anything needs clarification.
