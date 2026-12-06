# Code Generation Plan - Module 3b

## Step 1: Fill in guard.refusal_for()
- [x] Import `re` for regular expressions
- [x] Define the staff ID pattern: `E\d{3}` with case-insensitive flag
- [x] Use `re.finditer()` to find all staff IDs in the text
- [x] Extract each ID in uppercase for comparison
- [x] Compare each found ID to the asker's ID (also uppercased)
- [x] If any ID differs from the asker's, return a dict with "title" and "reason"
- [x] Otherwise return None

## Step 2: Import dependencies in agent.py
- [x] Import `TypedDict` from typing
- [x] Import `StateGraph, END` from langgraph.graph
- [x] Import `types` from google.genai
- [x] Import `ClientSession` from mcp
- [x] Import the helper functions from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `time` for timing tool calls

## Step 3: Define the State TypedDict
- [x] Create a class `AgentState(TypedDict)` with fields:
  - `conversation`: list of types.Content
  - `reply`: str
  - `steps`: list of dicts
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list of dicts
  - `session`: ClientSession
  - `asker_id`: str

## Step 4: Write the model_step function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Increment state["ai_calls"] by 1
- [x] Get tools with `await list_tools(state["session"])`
- [x] Call the model with `await call_model(state["conversation"], tools)`
- [x] Append the model's Content to state["conversation"]
- [x] If the result has text, update state["reply"] with it
- [x] Append `ai_step(state["ai_calls"], result)` to state["steps"]
- [x] Add result["usage_metadata"] tokens to state's token counters
- [x] Return the state

## Step 5: Write the tool_step function
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the last message from state["conversation"] (the model's last reply)
- [x] Extract tool_calls from that message's parts
- [x] For each tool call:
  - [x] Record the start time
  - [x] Try to call the tool with `await call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - [x] Store the result or the exception
  - [x] Record the elapsed time
  - [x] Append `tool_step(call.name, result, seconds)` to state["steps"]
  - [x] If successful, append `{"name": call.name, "data": result}` to state["tool_results"]
- [x] Create the tool reply Content with `tool_reply(calls_and_results)`
- [x] Append it to state["conversation"]
- [x] Return the state

## Step 6: Write the routing edge function
- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] Get the last message from state["conversation"]
- [x] Check if it has any function_call parts
- [x] If it has tool calls AND state["ai_calls"] < MAX_AI_CALLS, return "tool_step"
- [x] Otherwise return END

## Step 7: Build the StateGraph
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add the model_step node: `graph.add_node("model_step", model_step)`
- [x] Add the tool_step node: `graph.add_node("tool_step", tool_step)`
- [x] Set the entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", route_after_model)`
- [x] Add edge from tool_step back to model_step: `graph.add_edge("tool_step", "model_step")`
- [x] Compile the graph: `app = graph.compile()`

## Step 8: Write the answer() function body
- [x] Create the initial state dict with:
  - conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - reply: ""
  - steps: []
  - ai_calls: 0
  - input_tokens: 0
  - output_tokens: 0
  - total_tokens: 0
  - tool_results: []
  - session: session
  - asker_id: asker_id
- [x] Invoke the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Step 9: Test with pytest
- [x] Run `uv run pytest tests/test_module3b.py`
- [x] Verify all 7 tests pass
- [x] If any fail, read the error and fix the code

## Step 10: Test with ask.py commands
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify the reply mentions EXP-0033 only
- [x] Run `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify it is refused with no AI call and no tool call in steps

## Step 11: Run check.py
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] If any fail, fix the issues
