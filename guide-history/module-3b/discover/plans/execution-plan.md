# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the text (pattern `E\d{3}`, case-insensitive)
- Compare each found ID to the asker's ID (case-insensitive)
- If any ID is different from the asker's, return `{"title": "...", "reason": "..."}`
- Otherwise return None

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Define a TypedDict for the graph state with: conversation, reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results, session, asker_id
- Create a StateGraph with this state type
- Add two nodes: `model_step` and `tool_step`
- Add a routing edge after `model_step`: if tool calls and ai_calls < MAX_AI_CALLS, go to `tool_step`; else END
- Add an edge from `tool_step` back to `model_step`
- Set `model_step` as the entry point
- Compile the graph and invoke it with initial state
- Return the final state as a dict with reply, steps, ai_calls, tokens, and tool_results

#### `model_step(state)` node:
- Increment ai_calls
- Get the tools list from the session
- Call the model with the conversation and tools
- Append the model's Content to the conversation
- Extract reply text if present
- Add an ai_step to steps
- Update input_tokens, output_tokens, total_tokens
- Return the updated state fields

#### `tool_step(state)` node:
- Get the tool_calls from the last message in conversation
- For each tool call: call it, record the result, make a tool_step entry
- Create a tool_reply Content from the calls and results
- Append it to conversation
- Append the tool results to tool_results
- Return the updated state fields

#### Routing edge logic:
- Get the last message from conversation
- If it has tool_calls and ai_calls < MAX_AI_CALLS: return "tool_step"
- Else: return END

## Tests to Run

1. `uv run pytest tests/test_module3b.py` — all 7 tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` — should be refused with no AI or tool call
5. `uv run check.py` — all checks must pass

## What We Will Not Do

- **Add conversation memory**: each message starts fresh with only the current question, no history from earlier messages
- **Add questions back to the user**: if the model asks a question, it is returned as the reply; there is no second turn
- **Add an allow-list**: any question that doesn't name another employee's ID proceeds to the agent
- **Change the given files**: mcp_runtime.py, model_tools.py, handler.py, and the locked test file stay as they are
- **Add extra test files**: the existing tests are enough to verify the requirements

## Work Breakdown

This is one unit of work: fill two functions in two files, then test. The guard is about 10 lines (regex and comparison). The agent is about 100 lines (state definition, two steps, routing edge, graph setup). Both are in this module's scope.
