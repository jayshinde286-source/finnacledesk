# Requirements Verification Questions: Module 1

## Question 1: Error types and retry logic
When the Gemini API fails, should we retry on all exception types, or only certain ones (like rate limits and timeouts)?

**Options:**
- A. Retry on all exceptions (RuntimeError, timeout, rate limit, etc.)
- B. Retry only on specific exceptions likely to be temporary (e.g., rate limits, server errors)
- C. Retry on any google.genai exception but not on programming errors
- D. Other (please describe)

**Recommended:** A — Retry on all exceptions. The test expects this behavior, and it's simpler. If the problem is transient, retrying helps; if it's permanent, we'll still raise `GeminiAPIError` on the third try.

[Answer]:

---

## Question 2: Timing measurement
Should the `duration` returned include only the successful call, or the total time across all retry attempts (including wait periods)?

**Options:**
- A. Only the successful call time
- B. Total time including all attempts and waits
- C. Total time but report just the final attempt separately
- D. Other (please describe)

**Recommended:** B — Total time including all retries and waits. The handler uses this for analytics, and it's more honest about how long the user waited.

[Answer]:

---

## Question 3: Response text when empty
If Gemini returns a response with no text content (empty reply), should we return an empty string, or raise an error?

**Options:**
- A. Return an empty string ("")
- B. Treat it as an error and raise GeminiAPIError
- C. Return a default message like "(no response)"
- D. Other (please describe)

**Recommended:** A — Return an empty string. The docstring says "the answer's text ("" if there is none)", so empty is valid.

[Answer]:

---

## Question 4: Usage metadata extraction
The response object uses `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, and `usage_metadata.total_token_count`. Should we add validation to check these values are present and numeric?

**Options:**
- A. Yes, validate they exist and are integers > 0
- B. Trust the API and extract them directly
- C. Add logging but don't raise an error if missing
- D. Other (please describe)

**Recommended:** B — Trust the API. The test expects us to extract directly, and production Gemini will always return these.

[Answer]:

---

## Question 5: Logging
How much should `call_gemini()` log?

**Options:**
- A. Log each retry attempt and the final result
- B. Log only errors and final failures
- C. Log nothing (let LangSmith track it via @traceable)
- D. Other (please describe)

**Recommended:** A — Log each retry, so debugging is easier when things go wrong. The logger is already set up in the module.

[Answer]:

---

## Assumptions I'm making:

1. The `.env` file exists and contains `GEMINI_API_KEY` (I'll check this before testing).
2. The `google-genai` and `tenacity` libraries are already installed (they're in `pyproject.toml`).
3. The `@traceable` decorator from LangSmith will automatically capture the returned dict's `usage_metadata` for cost tracking.
4. We only send the user's question text; conversation history is out of scope for Module 1.
5. The retry logic should use tenacity's `@retry` decorator on the `call_gemini` function itself or on an inner function.

**Please answer each question, then I'll write the full requirements document.**
