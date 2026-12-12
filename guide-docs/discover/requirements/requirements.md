# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send user questions to Gemini and return the reply with accurate token counts. The function must handle temporary failures by retrying and report the true cost in time and tokens.

## Functional Requirements

### FR1: Send question to Gemini and return reply
`call_gemini()` creates a Gemini client using the API key from the environment, sends the message text with the system instruction, and returns the reply text. If the response has no text, return an empty string `""`.

**Test:** `test_it_returns_the_answer()` calls `call_gemini("What is my meal limit?", "Be brief.")` and verifies the reply is returned.

### FR2: Return real token counts from Gemini
The function reads three token counts from the response's `usage_metadata` (prompt_token_count, candidates_token_count, total_token_count) and returns them in a dict as `input_tokens`, `output_tokens`, `total_tokens`. Never estimate or invent these numbers: LangSmith calculates cost from them.

**Test:** `test_it_returns_the_real_token_counts()` verifies the returned `usage_metadata` dict has `input_tokens: 12`, `output_tokens: 5`, `total_tokens: 17` from the fake response.

### FR3: Pass message and system instruction correctly
The function calls `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`.

**Test:** `test_it_sends_the_question_and_the_instruction()` checks that the sent request contains the model name, the question text in contents, and the system instruction in the config.

### FR4: Measure call duration including retries
The function measures elapsed time from start to finish, including any failed attempts and wait times, and returns it as `duration` in seconds.

**Test:** `test_it_reports_how_long_the_call_took()` verifies duration is a number >= 0.

### FR5: Retry on failure, up to 3 attempts
If the Gemini call raises any exception, retry it with exponential backoff. Use tenacity on a helper function: `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`. Allow 3 attempts total (1 initial + 2 retries). If all 3 fail, raise `GeminiAPIError` with the message "Gemini API unavailable after 3 attempts".

**Test:** `test_a_failure_is_retried()` plans one failure then one success, and verifies the call succeeds with 2 attempts. `test_it_gives_up_after_three_attempts()` plans 5 failures, verifies `GeminiAPIError` is raised after exactly 3 attempts.

## Guardrails

### G1: API key security
The API key is read from `os.getenv("GEMINI_API_KEY")` only. Never log, print, or write the key to any file.

**Enforcement:** Code reads the key once inside the helper function and passes it to `genai.Client()`. No logging statements include the key. The finish checklist includes a key check on staged files.

### G2: Preserve tracing setup
The `@traceable` decorator above `call_gemini()` must stay unchanged. LangSmith reads the `usage_metadata` dict from the return value to record tokens and calculate cost.

**Enforcement:** Code changes only the function body. The decorator line is not touched. The return dict includes the exact structure `usage_metadata: {"input_tokens", "output_tokens", "total_tokens"}` that LangSmith expects.

### G3: Don't modify locked files
The locked test file `tests/test_module1.py` and the given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) are not changed.

**Enforcement:** Only `gemini_client.py` is modified. Any additional tests go in a new file. The execution plan explicitly lists the single file being changed.

## How Requirements Will Be Tested

**Unit tests:** `uv run pytest tests/test_module1.py` runs 6 tests with a fake Gemini client (no API key needed). They verify return structure, token counts, retry behavior, and failure handling. The 7th test is marked `@pytest.mark.live` and is skipped unless `RUN_LIVE=1`.

**CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` sends a real question to Gemini and prints JSON output including the reply and usage with token counts > 0.

**Integration check:** `uv run check.py` runs 7 checks including calling `call_gemini()` with a test question and verifying it returns a reply.

**Success criteria:** All three commands pass and print real output showing the implementation works.
