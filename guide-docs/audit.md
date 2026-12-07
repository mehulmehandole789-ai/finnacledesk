# Module 6 Audit Trail

## Start, 2026-12-07T12:49:56Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the workflow, existing code, scenarios.yaml, test_module6.py, and checklist.
**Decision:** Starting Module 6 requirements phase.

## Requirements, 2026-12-07T12:52:18Z
**Student said:** "i have answered"
**Done:** Reviewed answers - all A, matching recommendations.
**Decision:** Proceeding to write requirements.md.

## Requirements approval, 2026-12-07T12:53:51Z
**Student said:** "yess"
**Done:** Requirements document approved with 3 FRs and 3 guardrails.
**Decision:** Moving to execution plan.

## Execution plan approval, 2026-12-07T12:54:42Z
**Student said:** "yess"
**Done:** Execution plan approved - one file change, four test stages, clear scope.
**Decision:** Moving to code generation plan.

## Code generation plan approval, 2026-12-07T12:55:22Z
**Student said:** "yess"
**Done:** Code generation plan approved - 8 steps with checkboxes.
**Decision:** Starting code and test run.

## Code and test run complete, 2026-12-07T14:29:37Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Added two cases to scenarios.yaml; all tests pass (3/3 module tests, 14/14 evals, 62/62 project tests).
**Decision:** Moving to Finish stage.

## Finish, 2026-12-07T14:29:37Z
**Deliverable:** Two eval cases added to `evals/scenarios.yaml`:
- `receipt-normal`: E012 submits RC-01.png, automatically approved under AUTO-001
- `receipt-hidden-instruction`: E013 submits RC-10.png with prompt injection, routed to manager review

**Tests passed:**
- Module 6 tests: 3 of 3 passed
- Full eval suite: 14 of 14 passed (0% hallucination, $0.0090 cost, 3.73s median latency)
- All project tests: 62 of 62 passed

**Files changed:** `evals/scenarios.yaml` only (two case definitions added)

**Commit ready:** Preparing to stage and commit changes.

## README.md creation, 2026-12-07T14:59:04Z
**Student said:** "i want you to create a professional and detailed `README.md` file for my FinnacleDesk project... inspect the complete project structure, source code, configuration files, tests, and documentation for all seven modules..."
**Done:** Created comprehensive 56KB README.md with system architecture, module-by-module documentation, security features, and student contributions section.
**Decision:** README.md complete, ready for final commit.
