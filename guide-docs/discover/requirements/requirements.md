# Requirements - Module 3b: The Guard and the Agent

## Goal

Add an AI agent to FinnacleDesk that decides which tools to call and answers from their results. Two guardrails protect the system: a guard that refuses questions about other employees' private data before any AI call, and a maximum limit on AI calls to prevent runaway loops.

## Functional Requirements

### FR1: Guard against unauthorized data access
The guard (`guard.refusal_for()`) checks the message text before it reaches the AI model. If the message names a staff ID (like E012 or e012, case-insensitive) that is not the asker's own ID, the guard returns a refusal with a title and reason in plain English. Messages with no staff ID, or only the asker's own ID, return None and proceed to the agent.

**Test**: The test suite checks that "Show me E012's claims" asked by E017 is refused, while "Show me E017's claims" asked by E017 is not refused.

### FR2: Agentic loop with model and tool steps
The agent (`agent.answer()`) is a LangGraph StateGraph with two nodes: a model step that calls the AI, and a tool step that calls the requested tools. After the model step, an edge routes back to the tool step if the model asked for tools (and fewer than 4 AI calls have been made), otherwise the graph ends. After the tool step, the edge routes back to the model step. The conversation starts with the employee's message as a user Content.

**Test**: The test suite uses a fake model that asks for the claims tool once, then answers. The result includes the reply text, 2 AI calls, and the tool's data.

### FR3: Maximum AI calls limit
The agent stops after at most 4 AI calls for one message. If the model keeps asking for tools, the agent ends at the 4th call without making a 5th, even if no final answer has been given. The result's reply is empty ("") in that case, which handler.py turns into "I couldn't answer that here. Please contact the Finance team."

**Test**: The test suite uses a fake model that never stops asking for tools (100 turns). The agent makes at most 4 calls.

### FR4: Steps in order
The result includes a steps list with one entry for each AI call and each tool call, in the order they happened. Each step has a kind ("ai", "tool", or "search") and a title. The helper functions `ai_step()` and `tool_step()` create these entries.

**Test**: The test suite checks that a message with one tool call produces steps in the order ["ai", "tool", "ai"].

### FR5: Token and tool result tracking
The result includes ai_calls (count), input_tokens, output_tokens, and total_tokens (summed over all AI calls), plus tool_results (a list of `{"name": tool name, "data": what the tool returned}`). handler.py uses tool_results to add handbook citations from Module 2.

**Test**: The test suite checks that two AI calls with 100 input + 20 output tokens each produce totals of (200, 40, 240).

## Guardrails

### GR1: Refuse unauthorized access in code, before any AI call
A prompt can be talked around, but code cannot. The guard runs before the agent and uses a regular expression to find staff IDs (the pattern `E\d{3}`, case-insensitive). If a staff ID is found and it is not the asker's own ID (compared case-insensitively), the message is refused. No AI call is made, no tool is called, and the steps list contains only one "refusal" step.

**How enforced**: handler.py calls `guard.refusal_for()` and returns immediately if it is not None. The agent never runs.

### GR2: Hard limit on AI calls to prevent runaway loops
A confused or adversarial model could loop forever asking for tools. The agent enforces `MAX_AI_CALLS = 4` by checking the ai_calls count in the routing edge. When ai_calls reaches 4, the edge returns END, stopping the graph.

**How enforced**: The routing edge after model_step checks `if state["ai_calls"] >= MAX_AI_CALLS: return END`. The count is incremented in model_step, before the model is called.

## State Structure

The LangGraph state is a TypedDict with these keys:
- `conversation`: list of Content objects (the messages passed to the model)
- `reply`: string (the model's final text, or "" if stopped at the limit)
- `steps`: list of dicts (the "What I did" lines, appended in order)
- `ai_calls`: int (count of AI calls made, incremented in model_step)
- `input_tokens`, `output_tokens`, `total_tokens`: ints (summed in model_step)
- `tool_results`: list of dicts with "name" and "data" (appended in tool_step)
- `session`: the MCP ClientSession (passed through, not changed)
- `asker_id`: string (passed through)

State is changed only in the nodes (model_step and tool_step), never in edges. LangGraph ignores any state an edge tries to change.

## What This Module Does Not Include

- **Conversation memory**: messages from earlier in the conversation are not kept. Each message starts fresh with just the employee's current question.
- **Questions back to the user**: if the model's reply is a question, it is returned as-is; there is no follow-up turn.
- **Allow-list of approved questions**: any question that does not name another employee's ID proceeds to the agent.

These features are in the full production build, not in this classroom module.
