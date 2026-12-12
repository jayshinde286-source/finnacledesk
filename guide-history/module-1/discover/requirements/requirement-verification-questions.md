# Requirements Verification Questions - Module 1

Before writing the requirements document, I need to clarify a few implementation details:

---

## Question 1: Empty response handling
When Gemini returns a response but the text field is empty or missing, should `call_gemini()` return an empty string `""` for the reply field?

**Options:**
- A) Yes, return `""` as the docstring says *(recommended)*
- B) Raise an error instead
- C) Retry the call
- D) Other (please describe)

**Recommendation:** A - The docstring explicitly says `reply: the answer's text ("" if there is none)`, and the handler can deal with empty replies gracefully.

[Answer]: A) Yes, return `""` as the docstring says

---

## Question 2: What exceptions should trigger a retry?
The tests show `RuntimeError("503 The model is overloaded")` being retried. Should we retry on:

**Options:**
- A) Any exception from `generate_content()` *(recommended)*
- B) Only specific network/rate-limit exceptions
- C) Only exceptions with "503" or "429" in their message
- D) Other (please describe)

**Recommendation:** A - Simpler and more robust. If Gemini raises any error, it's worth retrying. The tests use `RuntimeError`, which suggests we should catch broadly.

[Answer]: A) Any exception from `generate_content()`

---

## Question 3: Duration measurement with retries
When a call succeeds after 1 or 2 failures, should `duration` include the time spent on failed attempts and waiting?

**Options:**
- A) Yes, include all retry time *(recommended)*
- B) No, only measure the successful call
- C) Track them separately
- D) Other (please describe)

**Recommendation:** A - The docstring says "the seconds the call took, including any retries." This gives the user the true cost in time.

[Answer]: A) Yes, include all retry time

---

## Question 4: GeminiAPIError message after 3 failures
What should the error message say when all 3 attempts fail?

**Options:**
- A) Something brief like "Gemini API unavailable after 3 attempts" *(recommended)*
- B) Include the last exception's message
- C) Include all exception messages from each attempt
- D) Other (please describe)

**Recommendation:** A - The rules say "raise `GeminiAPIError` with a short message." The handler will turn it into a friendly reply anyway, so keep it simple and informative.

[Answer]: A) Something brief like "Gemini API unavailable after 3 attempts"

---

## Question 5: Tenacity decorator vs manual retry loop
Should the retry logic use:

**Options:**
- A) Tenacity's `@retry` decorator on `call_gemini()` *(recommended)*
- B) Tenacity's `@retry` decorator on a helper function that only does the Gemini call
- C) Manual loop with try/except and time.sleep()
- D) Other (please describe)

**Recommendation:** B - Put the retry on a helper function that does just the Gemini API call. This keeps the timing measurement clean (we can wrap the helper call) and makes the retry behavior explicit. The `@traceable` decorator stays on `call_gemini()` as given.

[Answer]:  B) Tenacity's `@retry` decorator on a helper function that only does the Gemini call

---

## Assumptions I'm making:
1. The `@traceable` decorator will correctly extract token counts from the `usage_metadata` dict we return.
2. The API key in `.env` is valid when tests run with the real API.
3. The response from `generate_content()` always has a `usage_metadata` attribute with the three token count fields.
4. `generate_content()` returns an object with `.text` and `.usage_metadata` attributes.

Please review these assumptions and let me know if any are incorrect.
