# Requirements - Module 3b: The Guard and the Agent

## Goal
Build a guarded AI agent loop for FinnacleDesk. The guard blocks questions about other employees' data before any AI call. The agent calls the AI model in a loop: the model decides which tools to call, the desk calls them, and the model answers from the results. A hard limit stops runaway costs.

## Functional Requirements

### FR1: Guard blocks other employees' staff IDs
The guard checks the message text before any AI or tool call. If the message names a staff ID (pattern: E followed by exactly 3 digits, case-insensitive) that is not the asker's own ID, the guard returns a refusal with a helpful title and reason. If the message names no staff ID, or only the asker's own, the guard returns None and the message continues to the agent.

**How tested:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" asked by E017 is refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "What is my last claim?" and "Show me E017's claims" asked by E017 pass through. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that the fake model's call count stays at 0 and the steps list contains only "refusal".

### FR2: Agent loops between model and tools
The agent is a LangGraph StateGraph with two nodes: a model step that calls the AI, and a tool step that runs the tools the model requested. The state tracks the conversation (a list of Gemini Content objects), the AI call count, the accumulated steps for the "What I did" display, and the token usage. The model step appends Gemini's reply to the conversation and increments ai_calls. The tool step calls each requested tool, appends the results to the conversation, and adds the tool steps.

**How tested:** `test_the_agent_calls_the_tool_then_answers` checks that the fake model's answer appears in result["reply"], that ai_calls is 2 (one to request the tool, one to answer), and that the tool ran and returned E017's claim EXP-0033. `test_the_steps_are_in_the_order_they_happened` checks the steps list is ["ai", "tool", "ai"].

### FR3: Agent stops after 4 AI calls
A routing edge checks whether the model requested tools and whether ai_calls is less than MAX_AI_CALLS (4). If both are true, the edge routes back to the model step. Otherwise it ends. The agent returns the model's last text answer, or an empty string if it hit the limit without one.

**How tested:** `test_the_agent_stops_after_four_ai_calls` gives the fake model `tool_turns=100` (it never stops requesting tools), and checks that model.calls <= 4 and result["ai_calls"] <= 4.

### FR4: Agent returns structured results
The agent returns a dictionary with: reply (the model's text, or ""), steps (the list of ai_step and tool_step dicts in order), ai_calls (the count), input_tokens, output_tokens, total_tokens (summed over all AI calls), and tool_results (a list of {"name": tool name, "data": result or Exception}).

**How tested:** `test_the_tokens_are_added_up` checks that two AI calls with USAGE = {input: 100, output: 20, total: 120} each result in (200, 40, 240). The other tests check reply, steps, ai_calls, and tool_results indirectly.

## Guardrails

### GR1: No other employee's data leaves the system
The guard enforces data privacy by rejecting any message that names another employee's staff ID, before the message reaches the AI model or any tool. This guardrail is in code, not a prompt, so it cannot be bypassed by prompt injection or social engineering.

**How enforced:** `guard.refusal_for()` uses a regex pattern to find all staff IDs in the message text. If any ID is found that does not match the asker_id (case-insensitive), the function returns a refusal dict. handler.py checks this result before calling the agent.

### GR2: AI costs are bounded per message
A confused or adversarial model must not loop indefinitely and run up costs. The agent's routing edge checks ai_calls < MAX_AI_CALLS and ends the loop after 4 AI calls, even if the model continues asking for tools.

**How enforced:** The state's ai_calls field is incremented in the model step. The routing edge (a function that returns either "tool_step" or END) checks `state["ai_calls"] < MAX_AI_CALLS and len(state.get("last_tool_calls", [])) > 0`. If false, the graph ends.

## Out of Scope
- Conversation memory across messages (the full build shows this)
- Asking the user clarifying questions mid-conversation
- A YAML allow-list of permitted queries
- Detecting rephrased questions about other employees (for example "my colleague's claims")
