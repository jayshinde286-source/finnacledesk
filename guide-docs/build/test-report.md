# Test Report - Module 3b

## Test Results

### 1. Module Tests
**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:** All 12 tests passed in 25.62s

```
========================================== test session starts ===========================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\kvsva\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 0 items                                                                                        collected 12 items                                                                                        
tests\test_module3b.py ............                                                                 [100%]
========================================== 12 passed in 25.62s ===========================================
```

### 2. Meal Limit Question (Handbook Search)
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ Cites FIN-001

```json
{
  "reply": "According to rule FIN-001, your meal limit depends on your grade (set out in HR-017):\n\n* **Grade 1:** ₹1,500\n* **Grade 2:** ₹2,000\n* **Grade 3:** ₹2,500",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

### 3. Claim Status Question (Tool Call)
**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** ✓ Mentions EXP-0033 only (E017's claim)

```json
{
  "reply": "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) is currently **pending**.",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 1)"
    },
    {
      "kind": "tool",
      "title": "Called get_my_expense_claims",
      "detail": "1 result"
    },
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 2)"
    }
  ]
}
```

### 4. Refused Request (Guard)
**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** ✓ Refused with no AI call and no tool call

```
2026-12-13 12:27:55,607 - handler - INFO - Refused before any AI call: Can only access your own data
```

```json
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Can only access your own data",
      "detail": "You asked about E012, but you can only view your own claims and information. Try asking about your own claims instead."
    }
  ],
  "refusal": {
    "title": "Can only access your own data",
    "reason": "You asked about E012, but you can only view your own claims and information. Try asking about your own claims instead."
  }
}
```

### 5. System Checks
**Command:** `uv run check.py`

**Result:** ✓ All 8/8 checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

## Summary

All success criteria met:
- ✓ All 12 tests in test_module3b.py passed
- ✓ Handbook search works (cites FIN-001)
- ✓ Claims tool works (returns only asker's claims, EXP-0033)
- ✓ Guard blocks other employees' IDs before any AI call
- ✓ All system checks pass
