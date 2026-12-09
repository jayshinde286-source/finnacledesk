# Preview Execution Plan: Module 1 — The Gemini Call

## What we're changing

**Only one file changes:**
- `gemini_client.py` — Fill the empty `call_gemini()` function

**Everything else stays the same:**
- `handler.py` — Already works, talks to our new function
- `main.py`, `ask.py`, `check.py`, `ui/` — All untouched
- `tests/test_module1.py` — Locked test file, we don't change it
- `pyproject.toml` — Library versions locked, we don't touch them

---

## What call_gemini() will do (the flow)

```
Input: message_text, system_instruction
  ↓
Create Gemini client (using API key from .env)
  ↓
Call Gemini's generate_content() method
  ↓
If it fails → Wait and try again (up to 3 times)
  ↓
Extract the reply text and token counts
  ↓
Measure how long everything took
  ↓
Return: reply, tokens, duration
```

---

## Why we need retries

**Scenario 1:** Gemini is busy
- Attempt 1: "Server overloaded, try again"
- Wait ~1 second
- Attempt 2: "Still busy"
- Wait ~2 seconds
- Attempt 3: Success! ✓

**Scenario 2:** Gemini is completely down
- Attempt 1: Failed
- Attempt 2: Failed
- Attempt 3: Failed
- Raise GeminiAPIError → handler shows friendly message

---

## Why we extract real token counts

Gemini tells us: "Your answer used 12 input tokens, 5 output tokens"

We read those exact numbers and return them. We never guess. Because:
- LangSmith charges based on these numbers
- The desk needs to know what each answer costs
- Guessing breaks billing accuracy

---

## How we'll test it

**Unit tests** (fake Gemini, no API key needed):
- Call the function 6 different ways
- Each test checks one piece of behavior
- All 6 must pass ✓

**Real test** (optional, with real API key):
- Actually ask Gemini a question
- Get a real answer with real token counts
- Shows the system works end-to-end

---

## Files we won't touch (locked)

- `tests/test_module1.py` — We can read it, but can't change it
  - It has 6 tests we must pass
  - It uses a fake Gemini so tests run instantly
- `pyproject.toml` — Library versions are locked
  - If a version seems wrong, verify on PyPI first
- Given files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`
  - These already work
  - We don't change them

---

## Success criteria

When we're done:
1. ✓ All 6 tests pass
2. ✓ Real question gets real answer (if API key is valid)
3. ✓ Token counts show up (non-zero numbers)
4. ✓ No API key leaked anywhere
5. ✓ @traceable line still there for cost tracking

