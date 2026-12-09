# Requirements: Module 1 — The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a user question to Google's Gemini model, handle failures with retries, and return the answer with accurate token counts so FinnacleDesk can track costs and report how much each response costs.

## Functional Requirements

**FR1: Call Gemini with the right parameters**
- Create a `genai.Client` using the API key from the `.env` file
- Send the user's message text to Gemini's `generate_content()` method
- Pass the model name and system instruction as specified
- Return the model's reply text exactly as received

**Test:** The locked test `test_it_sends_the_question_and_the_instruction` verifies the message and instruction are sent correctly.

---

**FR2: Extract and return accurate token counts**
- Read the actual token counts from Gemini's response (`usage_metadata`)
- Extract three values: `prompt_token_count` (input tokens), `candidates_token_count` (output tokens), `total_token_count` (sum)
- Return them in a dict under the key `usage_metadata` with keys `input_tokens`, `output_tokens`, `total_tokens`
- Never estimate or invent token counts; LangSmith's cost tracking depends on the real numbers

**Test:** `test_it_returns_the_real_token_counts` checks that counts come from the response, not made up.

---

**FR3: Retry on failure with exponential backoff**
- If a call to Gemini fails (any exception), wait and try again
- Try at most 3 times in total
- Wait longer between each retry: use tenacity's `wait_exponential(multiplier=1, min=1, max=4)` so waits grow from ~1s to ~4s
- After 3 failed attempts, raise `GeminiAPIError` with a short message
- `handler.py` will catch this error and show the user a friendly reply

**Test:** `test_a_failure_is_retried` checks one failure is retried successfully; `test_it_gives_up_after_three_attempts` checks we stop after 3 tries.

---

**FR4: Measure and return the total time**
- Record how long the entire call takes, including all retries and waits
- Return this duration in the result dict under key `duration` (in seconds)
- This tells the handler and user how long they waited

**Test:** `test_it_reports_how_long_the_call_took` checks a numeric duration is returned.

---

## Guardrails (What must never happen)

**G1: The API key is never exposed**
- Read the key from `.env` only, via `os.getenv("GEMINI_API_KEY")`
- Never print, log, or write the key to any file
- Code review will check staged files for key patterns

**G2: The @traceable decorator is never removed**
- Keep the given `@traceable` line above `call_gemini()`
- LangSmith uses it to track costs; removing it breaks billing visibility

**G3: Library versions are locked**
- Do not change `pyproject.toml` versions
- If a version seems wrong, verify on PyPI first (memory can be wrong)

---

## How each requirement will be tested

| Requirement | Test method | Test file |
|---|---|---|
| Calls Gemini with right params | Fake Gemini client checks the call | `test_it_sends_the_question_and_the_instruction` |
| Returns real token counts | Fake response has known counts; test checks they're extracted exactly | `test_it_returns_the_real_token_counts` |
| Retries on failure | Fake client raises error once, succeeds on retry | `test_a_failure_is_retried` |
| Gives up after 3 attempts | Fake client raises error 5 times; code tries 3 times then raises `GeminiAPIError` | `test_it_gives_up_after_three_attempts` |
| Measures duration | Test checks `duration` key is a number ≥ 0 | `test_it_reports_how_long_the_call_took` |
| Key not exposed | Manual review of staged files | Finish stage |
| @traceable not removed | Manual review of `gemini_client.py` | Finish stage |

