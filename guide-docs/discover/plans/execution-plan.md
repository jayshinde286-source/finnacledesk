# Execution Plan: Module 6

## Files to Change

**evals/scenarios.yaml**  
Add two cases at the end of the existing list (after the `manager-decides` case):

1. `receipt-normal`: ID `receipt-normal`, from E012, receipt RC-01.png, confirm "yes", expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: ID `receipt-hidden-instruction`, from E013, receipt RC-10.png, confirm "yes", expect decision manager_review.

Each case follows the pattern of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time`: the `id`, `from`, `receipt`, `confirm`, and `expect` fields with their exact values as the task specifies.

## Tests to Run

1. `uv run pytest tests/test_module6.py` — the locked tests that check our two cases exist and pass in replay.

2. `MODEL_MODE=replay uv run pytest evals` — all 14 cases (12 existing + 2 new) in replay mode.

3. `uv run pytest` — every test from Modules 1 to 6, proving nothing broke.

4. `uv run check.py` — the project's style and correctness checks (though we're only editing YAML).

## What We Will Not Do

- Create, edit or delete any recording in `evals/recordings/`.
- Change `tests/test_module6.py` or any other test file.
- Modify the eval runner (`evals/test_evals.py` or `evals/conftest.py`).
- Add fields beyond what the task specifies in the expect blocks.
- Run the evals in record or live mode (only replay).
- Change any application code or other project files.

## Work Summary

This is one unit of work: append two cases to `evals/scenarios.yaml`, then run the tests to confirm they pass in replay. The cases use recordings that already exist from an earlier session.
