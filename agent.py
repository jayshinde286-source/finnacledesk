"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The state tracked through the agent loop."""
    conversation: list  # list of types.Content objects
    ai_calls: int
    steps: list  # list of step dicts for "What I did"
    input_tokens: int
    output_tokens: int
    total_tokens: int
    last_tool_calls: list  # tool calls from the latest model response
    last_reply: str  # the model's text answer
    tool_results: list  # list of {"name": str, "data": any}


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    async def model_step(state: AgentState) -> dict:
        """Call the AI model with the current conversation and available tools."""
        tools = await list_tools(session)
        result = await call_model(state["conversation"], tools)
        
        # Update conversation with the model's response
        updated_conversation = state["conversation"] + [result["content"]]
        
        # Increment AI call count
        updated_ai_calls = state["ai_calls"] + 1
        
        # Add the AI step to the steps list
        updated_steps = state["steps"] + [ai_step(updated_ai_calls, result)]
        
        # Accumulate token usage
        usage = result["usage_metadata"]
        updated_input_tokens = state["input_tokens"] + usage["input_tokens"]
        updated_output_tokens = state["output_tokens"] + usage["output_tokens"]
        updated_total_tokens = state["total_tokens"] + usage["total_tokens"]
        
        return {
            "conversation": updated_conversation,
            "ai_calls": updated_ai_calls,
            "steps": updated_steps,
            "input_tokens": updated_input_tokens,
            "output_tokens": updated_output_tokens,
            "total_tokens": updated_total_tokens,
            "last_tool_calls": result["tool_calls"],
            "last_reply": result["text"],
        }
    
    async def tool_step_node(state: AgentState) -> dict:
        """Call the tools the model requested and prepare the results for the next model call."""
        calls_and_results = []
        updated_steps = list(state["steps"])
        updated_tool_results = list(state["tool_results"])
        
        for call in state["last_tool_calls"]:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                calls_and_results.append((call, result))
                updated_steps.append(tool_step(call.name, result, time.time() - start))
                updated_tool_results.append({"name": call.name, "data": result})
            except Exception as e:
                calls_and_results.append((call, e))
                updated_steps.append(tool_step(call.name, e, time.time() - start))
                updated_tool_results.append({"name": call.name, "data": e})
        
        # Create the tool reply message for Gemini
        tool_reply_content = tool_reply(calls_and_results)
        updated_conversation = state["conversation"] + [tool_reply_content]
        
        return {
            "conversation": updated_conversation,
            "steps": updated_steps,
            "tool_results": updated_tool_results,
        }
    
    def route_after_model(state: AgentState) -> str:
        """Route to tool_step if there are tools to call and we haven't hit the limit, else END."""
        has_tool_calls = len(state["last_tool_calls"]) > 0
        under_limit = state["ai_calls"] < MAX_AI_CALLS
        
        if has_tool_calls and under_limit:
            return "tool_step"
        return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step_node)
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Add edges
    graph.add_conditional_edges("model_step", route_after_model, {"tool_step": "tool_step", END: END})
    graph.add_edge("tool_step", "model_step")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "last_tool_calls": [],
        "last_reply": "",
        "tool_results": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return structured result
    return {
        "reply": final_state["last_reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
