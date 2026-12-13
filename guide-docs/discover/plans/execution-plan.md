# Execution Plan - Module 3b

## Files to Change

### 1. guard.py
**What:** Fill in `refusal_for(text, asker_id)`.

**Why:** This function enforces the first guardrail: no message about another employee's data reaches the AI model.

**How:** Use a regex pattern `r'\bE\d{3}\b'` with `re.IGNORECASE` to find all staff IDs in the text. Compare each found ID (uppercased) to asker_id (uppercased). If any ID doesn't match the asker's, return `{"title": "...", "reason": "..."}` with a helpful explanation. Otherwise return None.

**Order:** First, because the guard must work before testing the agent.

### 2. agent.py
**What:** Fill in `answer(session, text, asker_id)`.

**Why:** This function is the agent loop: model decides, desk calls tools, model answers.

**How:** 
- Define a TypedDict state with: conversation (list of Content objects), ai_calls (int), steps (list of dicts), input_tokens, output_tokens, total_tokens (all int), last_tool_calls (list), and tool_results (list).
- Create a StateGraph with two nodes: `model_step` and `tool_step`.
- `model_step`: calls `list_tools()` and `call_model()`, appends the result's content to conversation, increments ai_calls, adds an ai_step, accumulates tokens, and stores the tool_calls list.
- `tool_step`: for each tool call, calls `call_tool()`, collects results (catching exceptions), appends a tool_reply Content to conversation, adds tool_step entries, and stores tool_results.
- Add a conditional edge from `model_step`: goes to `tool_step` if there are tool calls and ai_calls < MAX_AI_CALLS, otherwise END.
- Add an edge from `tool_step` back to `model_step`.
- Compile and invoke the graph, return the structured result.

**Order:** Second, after the guard works.

## Tests to Run

1. `uv run pytest tests/test_module3b.py -v` - all 8 tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI or tool call
5. `uv run check.py` - all checks must pass

## What We Will Not Do

- Build conversation memory (storing history across messages)
- Add a question-back mechanism (asking the user to clarify)
- Create a YAML allow-list of permitted query patterns
- Handle variations like "my colleague" that don't use staff IDs
- Add more sophisticated guard logic (the regex pattern is sufficient for this module)
