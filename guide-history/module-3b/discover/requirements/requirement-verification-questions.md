# Requirements Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When checking if a message names another employee's staff ID, which pattern should the guard match?

A. Only uppercase format (E012) exactly  
B. Both uppercase (E012) and lowercase (e012), case-insensitive ✓  
C. Any "E" followed by numbers, even partial like "E1" or "E0"  
D. Only when the ID appears as a complete word with spaces around it  
E. Other (please describe)

**Recommendation: B** — The tests show both "E012" and "e012" should be caught, and people naturally type in different cases.

[Answer]:b

## Question 2: When the message contains the asker's own ID
If someone types "Show me E017's claims" and they are E017, should the guard:

A. Refuse it anyway, because it names a staff ID  
B. Let it through, since it's their own ID ✓  
C. Refuse it only if it says "another" or "other"  
D. Let it through but log a warning  
E. Other (please describe)

**Recommendation: B** — People should be allowed to refer to themselves explicitly; the tests check this case.

[Answer]:b

## Question 3: Maximum AI calls enforcement
Where should the agent stop counting AI calls?

A. Stop immediately after the 4th call, even if the model asked for more tools  
B. Stop before making a 5th call, so at most 4 calls are made ✓  
C. Stop after the 4th call completes and tools run, then one final call  
D. Count only calls that return text, not calls that ask for tools  
E. Other (please describe)

**Recommendation: B** — The guardrail is "at most 4 AI calls", so the 5th call must never happen.

[Answer]:b

## Question 4: LangGraph state updates
LangGraph nodes (steps) can change state, but edges cannot. Where should the agent update the reply, tokens and steps?

A. In the edges, after deciding which path to take  
B. In the nodes (model_step and tool_step) only ✓  
C. In both nodes and edges, wherever it's convenient  
D. In a separate "output" node that runs at the end  
E. Other (please describe)

**Recommendation: B** — The rules and tests both say "LangGraph ignores state changed in an edge", so all updates must happen in nodes.

[Answer]:b

## Question 5: Order of steps in the result
The tests check that steps are "in the order they happened": AI call, tool call, AI call. How should this be tracked?

A. Append to the steps list as each step completes ✓  
B. Build the list at the end by looking at which tools were called  
C. Sort the steps by timestamp after the graph finishes  
D. The graph handles this automatically  
E. Other (please describe)

**Recommendation: A** — Appending as we go preserves the natural order: model_step adds an AI step, tool_step adds tool steps, repeat.

[Answer]:a

## Assumptions

1. **Staff ID format**: All staff IDs in the system follow the pattern E + 3 digits (like E012, E017), as shown in employees.csv.

2. **Refusal content**: The guard's title and reason should be plain English that an employee can understand, explaining why their question cannot be answered.

3. **Tool results storage**: The agent needs to keep tool results not just for the AI model's next call, but also to return them in the result (for handler.py's citations logic from Module 2).

4. **State structure**: The LangGraph state will track: conversation (the messages), reply (final text), steps (what happened), ai_calls (count), input_tokens, output_tokens, total_tokens, and tool_results (for citations).

5. **Ending conditions**: The graph ends when the model returns text (not tool calls), or when ai_calls reaches MAX_AI_CALLS, whichever comes first.
