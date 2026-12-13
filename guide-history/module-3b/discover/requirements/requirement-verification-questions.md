# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When detecting staff IDs in a message, should the guard look for:
- A. Only the exact pattern E followed by exactly 3 digits (E012)
- B. E followed by 2 or more digits (E12, E012, E0012)
- C. E followed by any number of digits (E1, E12, E012)
- D. Other (please describe)

**Recommended: A** - The tests show E012, e012, E013, E017, all with exactly 3 digits, and that matches the data files.

[Answer]:

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (for example "Compare E012's claims and E013's claims"), should the guard:
- A. Refuse if any of them is not the asker's ID
- B. Refuse only if all of them are different from the asker's ID
- C. Allow if at least one is the asker's ID
- D. Other (please describe)

**Recommended: A** - Any mention of another employee's ID should be refused, because the question is trying to access data the asker shouldn't see.

[Answer]:

## Question 3: Refusal message tone
The refusal's title and reason should be:
- A. Direct and brief: "Access denied" / "You may only view your own claims."
- B. Formal and detailed: explain data privacy and policy
- C. Helpful and educational: explain why and what they can do instead
- D. Other (please describe)

**Recommended: C** - The student is building a help desk, not a security system. The message should teach the employee what they can do.

[Answer]:

## Question 4: LangGraph state structure
The agent's state should track:
- A. Only the conversation (Gemini Contents) and AI call count
- B. Conversation, AI call count, and accumulated steps (for the "What I did" lines)
- C. Conversation, AI call count, steps, and accumulated usage tokens
- D. Other (please describe)

**Recommended: C** - The agent must return reply, steps, ai_calls, and token counts. Accumulating them in state makes the nodes simpler.

[Answer]:

## Question 5: Edge routing logic
After a model step that requests tools, the routing edge should go to the tool step if:
- A. There are tool calls and ai_calls < MAX_AI_CALLS
- B. There are tool calls, regardless of ai_calls count
- C. ai_calls < MAX_AI_CALLS, even if there are no tool calls
- D. Other (please describe)

**Recommended: A** - The agent must stop at 4 AI calls to prevent runaway costs, so the edge checks both conditions.

[Answer]:

## Question 6: Tool results format
The tool_results list in the agent's return value should contain:
- A. Only successful results, skipping any tool that failed
- B. All results, with errors as strings or error objects
- C. All results, with errors marked as None
- D. Other (please describe)

**Recommended: B** - handler.py's _add_citations() checks `isinstance(result["data"], list)`, which means errors should be kept but distinguishable.

[Answer]:

---

## Assumptions

1. The guard's staff ID pattern is case-insensitive (the tests show both E012 and e012).
2. The agent runs all tool calls the model requests in one turn, then goes back to the model with all results at once (not calling the model after each tool).
3. Tool calls that fail (raise an exception) are caught, stored as errors in tool_results, and passed to the model, so it can respond with what succeeded.
4. The LangGraph should use TypedDict for the state, as that is the standard pattern in LangGraph 1.2.16.
5. The agent returns an empty reply if it hits MAX_AI_CALLS without the model giving a text answer.
