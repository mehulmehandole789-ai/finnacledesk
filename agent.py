"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply
from model_tools import tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The state tracked through the agent's graph."""
    conversation: list[types.Content]
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    session: ClientSession
    asker_id: str


async def model_step(state: AgentState) -> dict:
    """Call the AI model with the conversation and tools. Update state with the reply and tokens."""
    # Increment the AI call count
    ai_calls = state["ai_calls"] + 1
    
    # Get the available tools from the MCP server
    tools = await list_tools(state["session"])
    
    # Call the model
    result = await call_model(state["conversation"], tools)
    
    # Append the model's Content to the conversation (must be kept for Gemini 3)
    conversation = state["conversation"] + [result["content"]]
    
    # Extract the reply text if present
    reply = result["text"] if result["text"] else state["reply"]
    
    # Add this AI call to the steps
    steps = state["steps"] + [ai_step(ai_calls, result)]
    
    # Update token counters
    usage = result["usage_metadata"]
    input_tokens = state["input_tokens"] + usage["input_tokens"]
    output_tokens = state["output_tokens"] + usage["output_tokens"]
    total_tokens = state["total_tokens"] + usage["total_tokens"]
    
    return {
        "conversation": conversation,
        "reply": reply,
        "steps": steps,
        "ai_calls": ai_calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
    }


async def tool_step(state: AgentState) -> dict:
    """Call the tools the model requested. Update state with the results."""
    # Get the last message (the model's reply with tool calls)
    last_message = state["conversation"][-1]
    
    # Extract tool calls from the message
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    # Call each tool and collect results
    calls_and_results = []
    new_steps = []
    new_tool_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
            calls_and_results.append((call, result))
            new_tool_results.append({"name": call.name, "data": result})
        except Exception as e:
            calls_and_results.append((call, e))
            result = e
        
        seconds = round(time.time() - start, 2)
        new_steps.append(make_tool_step(call.name, result, seconds))
    
    # Create the tool reply message for the model
    tool_reply_content = tool_reply(calls_and_results)
    conversation = state["conversation"] + [tool_reply_content]
    
    return {
        "conversation": conversation,
        "steps": state["steps"] + new_steps,
        "tool_results": state["tool_results"] + new_tool_results,
    }


def route_after_model(state: AgentState) -> str:
    """Decide where to go after the model step: to tools, or end."""
    # Get the last message from the conversation
    last_message = state["conversation"][-1]
    
    # Check if it has tool calls
    has_tool_calls = any(part.function_call for part in last_message.parts)
    
    # Route to tool_step if there are tool calls and we haven't hit the limit
    if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tool_step"
    
    # Otherwise, end the graph
    return END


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
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Add edges
    graph.add_conditional_edges("model_step", route_after_model)
    graph.add_edge("tool_step", "model_step")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the format handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
