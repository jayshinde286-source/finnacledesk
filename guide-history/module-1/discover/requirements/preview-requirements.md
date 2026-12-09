# Preview Requirements: Module 1 — The Gemini Call

## At a glance

**What we're building:** A function that talks to Google's Gemini AI model reliably.

**Why it matters:** FinnacleDesk answers employee questions instantly. It needs to:
- Get real answers from Gemini
- Try again if Gemini is busy
- Tell the desk how many tokens (words) each answer cost
- Never expose your API key

---

## The problem

Right now, `call_gemini()` is empty. The chat page works, the desk works, but nothing talks to Gemini yet. We need to fill it in so employees get answers.

---

## What call_gemini() will do

**Input:**
- `message_text`: The employee's question (e.g., "What is my meal limit?")
- `system_instruction`: Instructions for how Gemini should behave (e.g., "Be professional and brief")

**Output:**
- `reply`: Gemini's answer text
- `usage_metadata`: How many tokens the answer used (for cost tracking)
- `duration`: How long it took (including if we had to retry)

---

## How it works (high level)

1. **Call Gemini** with the question and instructions
2. **If it fails:** Wait a moment, then try again (up to 3 times total)
3. **Extract the answer and token counts** from Gemini's response
4. **Return everything** so the handler can show it to the employee

---

## Why retries matter

Sometimes Gemini is busy. Instead of saying "sorry, try again later," we retry automatically — the employee doesn't notice. If Gemini is down completely, we try 3 times then give up and show a friendly message.

---

## Why token counts matter

Each API call costs money. LangSmith (a tool we use) tracks costs by counting tokens. We must read the real numbers from Gemini, never guess them. That's how the desk knows what each answer cost.

---

## Safety guardrails

- **Never print your API key** — it stays in `.env`, never in logs or files
- **Keep the @traceable line** — LangSmith uses it to track costs
- **Don't change library versions** — they're locked in `pyproject.toml`

---

## How we'll test it

**Unit tests** (fake Gemini, no API key needed):
- Does it call Gemini correctly? ✓
- Does it extract real token counts? ✓
- Does it retry on failure? ✓
- Does it give up after 3 tries? ✓
- Does it measure how long it takes? ✓

**Integration tests** (real Gemini):
- Does a real question get answered? ✓
- Do token counts show up? ✓

---

## Success looks like

```
✅ All 6 unit tests pass
✅ ask.py asks a question and gets a real answer with real token counts
✅ check.py says everything is set up correctly
✅ No API key leaked anywhere
```

