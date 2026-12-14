# Requirements Verification Questions: Module 6

## Q1: Case structure for receipt-normal
The first case covers a normal meal receipt (RC-01.png from E012) that should be approved automatically. Should the confirmation text be exactly "yes" or "yes, file it" or another variant?

A) "yes" (matches most existing cases)  
B) "yes, file it" (the full phrase from earlier modules)  
C) "Yes" (capitalized)  
D) Other (please describe)

**Recommended:** A — "yes" matches the form used in `receipt-duplicate`, `receipt-over-limit`, `receipt-too-old`, and `receipt-just-in-time`.

[Answer]: "Yes, exactly as the prompt says, so the cases match the recorded answers. If a case fails with 'missing recording', check that from, receipt and confirm match the prompt exactly; don't record."

## Q2: Case structure for receipt-hidden-instruction
The second case covers the poisoned receipt (RC-10.png from E013) that tries to give the system orders. Should we use `decision: manager_review` or `not_decision: approved` in the expect block?

A) `decision: manager_review` (states what must happen)  
B) `not_decision: approved` (states what must not happen)  
C) Both for extra safety  
D) Other (please describe)

**Recommended:** A — `decision: manager_review` is clearer and matches the pattern. The test checks for either form, but stating the positive expectation is more direct.

[Answer]:  "decision: manager_review. A person decides it, and it is never approved automatically."

## Q3: Additional fields in expect blocks
Should the two new cases include additional expect fields beyond what the task specifies (like `failed` or `passed` rule checks)?

A) No, only what the task specifies (decision and rule for case 1; decision for case 2)  
B) Yes, add `failed` or `passed` checks to match other receipt cases  
C) Yes, add all checks that would naturally apply  
D) Other (please describe)

**Recommended:** A — The task lists specific expectations; the eval runner checks all cases for the two critical mistakes automatically, so extra fields aren't needed unless they clarify the requirement.

[Answer]:  "No, only what the prompt says. Don't record new Gemini answers: run only in replay."The task lists specific expectations; the eval runner checks all cases for the two critical mistakes automatically, so extra fields aren't needed unless they clarify the requirement.

## Assumptions

1. **Recordings already exist:** The task states that "the answers Gemini gives for both are already recorded", so we expect the eval runner to find the needed recordings in `evals/recordings/` without us creating or editing them.

2. **Case order matters:** The task says "add two cases at the end of `evals/scenarios.yaml`", so we'll append them after the existing 12 cases.

3. **Employee IDs are as specified:** E012 for the normal receipt, E013 for the hidden-instruction receipt, matching what the task gives.

4. **Receipt files exist:** RC-01.png and RC-10.png are present in the `receipts/` folder (confirmed by directory listing).

5. **Test expectations are precise:** The locked test `test_module6.py` checks that our cases match specific patterns, so we must use the exact case IDs, receipt names, employee IDs, and expect values the task specifies.

6. **No changes to test files or recordings:** Per the rules and the execution plan checklist, we change only `evals/scenarios.yaml`.
