# Execution Plan: Module 1 — The Gemini Call

## Overview
Implement the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py`. This is a single cohesive piece: the function makes one Gemini call with retry logic, timing, and token extraction.

## Files to change
- **`gemini_client.py`** (only file changed): Fill the body of `call_gemini()` with retry logic and return dict

## Files NOT changed
- `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` — all given and working
- `tests/test_module1.py` — locked; will not be modified
- `pyproject.toml` — versions locked; will not be modified

## Implementation steps

1. **Create a decorated inner function** with tenacity retry logic
   - Apply `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
   - This inner function will make one call to Gemini and raise exceptions on failure
   - The decorator handles retries automatically

2. **In the inner function, build and call Gemini**
   - Create `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
   - Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
   - Extract the reply text and token counts from the response

3. **In the outer function, measure total time and handle exceptions**
   - Call the inner function and catch `Exception` to convert to `GeminiAPIError`
   - If all retries fail, tenacity raises `RetryError`; wrap it and raise `GeminiAPIError`
   - Measure elapsed time from start to finish (including all retries and waits)
   - Return the dict with reply, usage_metadata, and duration

4. **Return the result dict**
   - Keys: `reply` (str), `usage_metadata` (dict with input_tokens, output_tokens, total_tokens), `duration` (float)

5. **Add logging** (optional, aids debugging)
   - Log each attempt and the result
   - Never log the API key or the full response

## Tests
- **Locked tests** in `tests/test_module1.py` (6 tests):
  - `test_it_returns_the_answer` — reply text is correct
  - `test_it_returns_the_real_token_counts` — counts extracted from response
  - `test_it_sends_the_question_and_the_instruction` — message and instruction sent
  - `test_it_reports_how_long_the_call_took` — duration returned
  - `test_a_failure_is_retried` — one failure, then success
  - `test_it_gives_up_after_three_attempts` — 3 attempts, then GeminiAPIError
  - `test_live_gemini_answers` — marked @live, skipped by default (we won't run this)

- **Test run command:** `uv run pytest tests/test_module1.py`

## What is NOT in scope
- Conversation history / multi-turn chat (Module 1 is single-message only)
- Image handling (Module 1 is text only)
- Streaming responses (Module 1 uses generate_content synchronously)
- Other models or APIs (Module 1 is Gemini only)
- Configuration files or environment variables other than `.env`

## Success criteria (from module prompt)
1. `uv run pytest tests/test_module1.py` passes (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0
3. `uv run check.py` passes every line
