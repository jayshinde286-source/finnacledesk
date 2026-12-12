# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Add `_make_gemini_call(message_text: str, system_instruction: str)` helper function above `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Inside helper: create Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

**Why a helper:** The retry decorator needs to wrap just the Gemini API call. We measure total time outside in the main function, so the decorator goes on a helper that does only the network call.

### Step 2: Implement the main function body
- [x] Record start time using `time.time()`
- [x] Wrap the helper call in try/except to catch exceptions after all retries fail
- [x] In the try block: call `response = _make_gemini_call(message_text, system_instruction)`
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Extract reply text: `reply = response.text if hasattr(response, 'text') else ""`
- [x] Extract token counts from `response.usage_metadata`: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Build and return the result dict with three keys: `reply`, `usage_metadata` (with renamed keys: `input_tokens`, `output_tokens`, `total_tokens`), `duration`

**Why this structure:** We measure time around the helper call to include all retries. We safely extract text with a fallback to empty string. The token counts are read directly from Gemini's response metadata and renamed to match what LangSmith expects.

### Step 3: Handle retry exhaustion
- [x] In the except block: catch any exception type (the retry decorator will have already tried 3 times)
- [x] Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

**Why catch all exceptions:** The tenacity decorator will re-raise the last exception if all retries fail. We catch it broadly and convert to our custom error that the handler knows how to process.

### Step 4: Verify the implementation
- [x] Run `uv run pytest tests/test_module1.py` - all 6 non-live tests should pass
- [x] Check that the test summary shows "6 passed, 1 skipped"
- [x] Verify no syntax errors or import issues

### Step 5: Test with real Gemini API
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify the JSON output has a `reply` field with text
- [x] Verify `usage` section shows `input_tokens`, `output_tokens`, `total_tokens` all > 0
- [x] Verify `duration` is present

### Step 6: Run full integration checks
- [x] Run `uv run check.py`
- [x] Verify all 7 checks print "PASS"
- [x] Note any failures and fix before proceeding

## Code Structure

```
gemini_client.py structure:
├── Imports (unchanged)
├── load_dotenv() (unchanged)
├── Logging setup (unchanged)
├── MODEL_NAME constant (unchanged)
├── GeminiAPIError class (unchanged)
├── _make_gemini_call() helper [NEW]
│   └── @retry decorator with stop and wait config
│   └── Create client and call generate_content
├── @traceable decorator (unchanged)
└── call_gemini() function [MODIFIED]
    └── Measure time, call helper, extract data, return dict
```

## Expected Result

The function will:
1. Successfully call Gemini on first attempt when API is available
2. Retry up to 2 more times if the first call fails
3. Wait 1, 2, then 4 seconds between retry attempts (exponential backoff)
4. Return accurate token counts read from Gemini's response
5. Report total time including any retries
6. Raise `GeminiAPIError` with a clear message after 3 failed attempts
7. Keep the API key secure (never logged or printed)
8. Work with LangSmith's tracing to record tokens and cost
