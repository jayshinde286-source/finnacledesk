# Execution Plan - Module 1: The Gemini Call

## Files to Change

### `gemini_client.py`
**Change:** Fill the body of `call_gemini(message_text, system_instruction)` function.

**What will be added:**
1. A helper function `_make_gemini_call()` decorated with `@retry` from tenacity, configured for 3 attempts with exponential backoff (multiplier=1, min=1, max=4 seconds)
2. Inside the helper: create Gemini client with API key from environment, call `generate_content()` with the model, message, and system instruction config
3. In `call_gemini()`: record start time, call the helper, measure duration
4. Extract reply text from response (or `""` if missing), read token counts from `usage_metadata`
5. Return dict with `reply`, `usage_metadata` dict (input_tokens, output_tokens, total_tokens), and `duration`
6. Catch any exception after all retries fail and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

**Lines that stay unchanged:**
- All imports at the top
- `MODEL_NAME = "gemini-3.5-flash-lite"`
- `class GeminiAPIError(Exception)` and its docstring
- The `@traceable` decorator line above `call_gemini()`
- The function signature `def call_gemini(message_text: str, system_instruction: str) -> dict:`
- The function's docstring

## Tests to Write

**No new test files will be created.** The locked test file `tests/test_module1.py` already has 7 tests covering all requirements:
1. Returns the answer text
2. Returns real token counts
3. Sends question and instruction correctly
4. Reports call duration
5. Retries on failure
6. Gives up after 3 attempts
7. Live test with real Gemini (skipped by default)

If additional edge cases need testing during development, they can be added in `tests/test_module1_extra.py`.

## What Will NOT Be Done

1. **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` directory, and `tests/test_module1.py` remain exactly as given.

2. **No conversation history handling:** Module 1 sends only the current message. Multi-turn conversations are for a later module.

3. **No image support:** Module 1 handles text only. Image attachments are already rejected by `handler.py`.

4. **No custom error handling for specific Gemini errors:** We retry on any exception. We don't distinguish between rate limits, overload, network errors, etc.

5. **No configuration beyond the given constants:** Model name, retry parameters, and API key source stay as specified. No config files or command-line options.

6. **No additional logging:** The existing logger setup is sufficient. We don't add debug logs for retry attempts or timing.

7. **No dependency changes:** `pyproject.toml` stays as is. All required libraries (google-genai, langsmith, tenacity, python-dotenv) are already listed.

## Work Units

**Unit 1: Implement `call_gemini()` function body**
- Write the helper function with retry decorator
- Implement the main function logic
- Run tests and verify all pass
- Run CLI test and integration checks

This is a single unit of work since the function is small and all parts work together.
