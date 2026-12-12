# Module 2: Test Report

## Summary

All tests pass successfully. The three RAG functions correctly split the handbook, search for relevant passages, and filter citations to prevent hallucinated rule IDs.

## Test Results

### 1. Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module2.py -v`

**Output:**
```
====================================== 6 passed, 1 skipped in 5.51s ======================================
```

**Analysis:** All 6 unit tests pass. The 7th test (live test) is skipped as expected without RUN_LIVE=1. Tests verify:
- Handbook splits into exactly 12 rules
- Each rule has correct id, title, and text boundaries (FIN-001 contains "2,500" but not "FIN-003")
- Search returns passages sorted best-first with scores in [0, 1]
- Only rule IDs found in passages are returned (FIN-099 is filtered out)

### 2. Index Building

**Command:** `uv run build_index.py`

**Final output:**
```
2026-12-12 16:25:33,443 - __main__ - INFO -   - Rules indexed: 12
```

**Analysis:** The index builds successfully, embedding all 12 rules from the handbook and storing them in ChromaDB.

### 3. End-to-End Test: Meal Limit Question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Reply excerpt:**
```json
{
  "reply": "Your meal limit depends on your grade, as set out in rule HR-017 and rule FIN-001:\n\n* **Grade 1:** ₹1,500 per meal (the whole bill)  \n* **Grade 2:** ₹2,000 per meal (the whole bill)  \n* **Grade 3:** ₹2,500 per meal (the whole bill)",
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

**Analysis:** 
- FIN-001 appears in citations (✓)
- Reply mentions HR-017 but it's not in citations because the search didn't find it (✓)
- Confidence is "verified" with score 0.71 (above the 0.7 threshold) (✓)
- Only rules the search found appear as sources (✓)

### 4. End-to-End Test: Non-Existent Rule FIN-099

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Reply excerpt:**
```json
{
  "reply": "The provided handbook passages do not contain a rule with the ID FIN-099. If you have questions about this, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Analysis:**
- No "citations" field in response (✓)
- Reply acknowledges FIN-099 doesn't exist (✓)
- Confidence is "unsure" because no handbook rule was cited (✓)
- FIN-099 never appears as a source (✓)

### 5. Integration Checks

**Command:** `uv run check.py`

**Output:**
```
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:** All checks pass, including:
- Environment settings (✓)
- Chat page (✓)
- API endpoints (✓)
- Gemini API (✓)
- LangSmith tracing (✓)
- Handler function (✓)
- **Handbook index exists (Module 2)** (✓)

## Success Criteria Verification

1. ✓ `uv run pytest tests/test_module2.py` passes: **"6 passed, 1 skipped in 5.51s"**

2. ✓ `uv run build_index.py` ends with "Rules indexed: 12": **Confirmed in output**

3. ✓ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001: **FIN-001 appears in citations array**

4. ✓ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099: **No citations field present, confidence is "unsure"**

5. ✓ `uv run check.py` passes every line: **"8/8 checks passed"**

## What Works

**split_into_rules():** Correctly parses the handbook markdown into 12 individual rules using the given RULE_ID_PATTERN regex. Each rule's text is properly bounded (stops at the next heading), and the full_content field combines the rule ID, title, and text for embedding.

**search():** Successfully queries ChromaDB with the embedded question, retrieves the TOP_K (5) closest passages, and calculates scores as 1 minus cosine distance. Scores are properly clamped to [0, 1] range.

**found_rule_ids():** Effectively filters Gemini's reply to keep only rule IDs that the search actually found, in the order they're first mentioned. This prevents hallucinated rule IDs like FIN-099 from appearing as sources.

**Integration:** The handler correctly uses the search results to provide context to Gemini, then uses found_rule_ids() to filter citations, resulting in a system that never shows made-up rules as sources.

## Conclusion

Module 2 is complete. The desk now answers Finance questions using retrieval-augmented generation over the handbook, with citations that the Finance team can verify because they're guaranteed to be real rules the search found.
