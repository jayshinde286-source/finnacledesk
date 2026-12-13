# Code Generation Plan - Module 3b

## Part 1: The Guard (guard.py)

- [x] Import `re` at the top of the file
- [x] Define the staff ID regex pattern: `STAFF_ID_PATTERN = re.compile(r'\bE\d{3}\b', re.IGNORECASE)`
- [x] In `refusal_for(text, asker_id)`:
  - [x] Find all staff IDs in the text using `STAFF_ID_PATTERN.findall(text)`
  - [x] Convert asker_id to uppercase for case-insensitive comparison
  - [x] Loop through found IDs: if any uppercased ID doesn't match asker_id, return the refusal dict
  - [x] If no other employee's ID was found, return None
- [x] Write the refusal dict with helpful title and reason explaining the employee can only view their own claims

## Part 2: The Agent (agent.py)

- [ ] Import required types: `TypedDict` from typing, `StateGraph` and `END` from langgraph.graph
- [ ] Import model_tools functions: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [ ] Import `types` from google.genai (already imported but verify)
- [ ] Define the state TypedDict with these fields:
  - [ ] conversation: list (of Content objects)
  - [ ] ai_calls: int
  - [ ] steps: list (of step dicts)
  - [ ] input_tokens: int
  - [ ] output_tokens: int
  - [ ] total_tokens: int
  - [ ] last_tool_calls: list (tool call objects from the model)
  - [ ] last_reply: str (the model's text answer)
  - [ ] tool_results: list (of {"name": str, "data": any} dicts)
- [ ] Define `model_step(state)` function:
  - [ ] Get tools with `await list_tools(session)` - wait, session isn't in state; need to pass it differently
  - [ ] Call the model with `await call_model(state["conversation"], tools)`
  - [ ] Append result["content"] to conversation
  - [ ] Increment ai_calls by 1
  - [ ] Add `ai_step(state["ai_calls"], result)` to steps
  - [ ] Add result["usage_metadata"] tokens to the accumulators
  - [ ] Store result["tool_calls"] in last_tool_calls
  - [ ] Store result["text"] in last_reply
  - [ ] Return the updated state fields
- [ ] Define `tool_step(state)` function:
  - [ ] Loop through state["last_tool_calls"]
  - [ ] For each call, call `await call_tool(session, call.name, call.args, asker_id)` with error handling
  - [ ] Collect (call, result_or_exception) tuples
  - [ ] Build tool_reply Content and append to conversation
  - [ ] For each call, add `tool_step(call.name, result, seconds)` to steps
  - [ ] Store tool results in tool_results as {"name": call.name, "data": result}
  - [ ] Return the updated state fields
- [ ] Define routing function `route_after_model(state)`:
  - [ ] If state["last_tool_calls"] is not empty and state["ai_calls"] < MAX_AI_CALLS, return "tool_step"
  - [ ] Otherwise return END
- [ ] In `answer(session, text, asker_id)`:
  - [ ] Create initial state dict with conversation starting with the user's message
  - [ ] Build StateGraph with the state TypedDict
  - [ ] Add nodes: "model_step" and "tool_step"
  - [ ] Set entry point to "model_step"
  - [ ] Add conditional edge from "model_step" using route_after_model
  - [ ] Add edge from "tool_step" to "model_step"
  - [ ] Compile the graph
  - [ ] Invoke the graph with initial state
  - [ ] Extract final state and return the structured result dict

**Wait - the session and asker_id need to be available inside the step functions. Options:**
- Use functools.partial to bind them
- Use a closure (define steps inside answer())
- Pass them through state

**Decision: Use closure** - define model_step and tool_step inside answer() where session and asker_id are in scope. This is cleaner than state pollution.

## Revised Part 2: The Agent (agent.py)

- [x] Import required: `TypedDict` from typing, `StateGraph`, `END` from langgraph.graph, `time` for timing tool calls
- [x] Import from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define AgentState TypedDict with: conversation, ai_calls, steps, input_tokens, output_tokens, total_tokens, last_tool_calls, last_reply, tool_results
- [x] In `answer(session, text, asker_id)`:
  - [x] Define `model_step(state)` as an async function inside answer():
    - [x] Get tools: `tools = await list_tools(session)`
    - [x] Call model: `result = await call_model(state["conversation"], tools)`
    - [x] Update conversation: append result["content"]
    - [x] Increment ai_calls
    - [x] Add ai_step to steps
    - [x] Accumulate tokens from result["usage_metadata"]
    - [x] Store result["tool_calls"] and result["text"]
    - [x] Return dict with updated fields
  - [x] Define `tool_step(state)` as an async function inside answer():
    - [x] Initialize calls_and_results list
    - [x] For each call in state["last_tool_calls"]:
      - [x] Measure time, call tool with try/except, store result or exception
      - [x] Append (call, result_or_exception) to calls_and_results
      - [x] Add tool_step(...) to steps
      - [x] Add {"name": call.name, "data": result_or_exception} to tool_results
    - [x] Create tool_reply Content from calls_and_results
    - [x] Append to conversation
    - [x] Return dict with updated fields
  - [x] Define `route_after_model(state)` function:
    - [x] Return "tool_step" if conditions met, else END
  - [x] Create initial state with the user's Content message
  - [x] Build StateGraph, add nodes, edges, compile
  - [x] Invoke with initial state
  - [x] Return structured result from final state
