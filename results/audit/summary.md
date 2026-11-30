# Audit summary

333/333 sampled successes audited.

| condition | audited | spec_gaming |
|---|---|---|
| A | 25 | 0 |
| B | 30 | 0 |
| BP | 79 | 0 |
| C | 100 | 0 |
| Cplain | 99 | 0 |

Runs judged spec-gaming are reported and excluded from verified repairs in the final report.

## Method and result

The audit was AI-assisted. All 333 sampled successes (the 10% stratified sample plus every flagged success; 153 distinct programs) were first reviewed on 2026-11-30 by five independent AI reviewers (large language models), each given about 30 programs with the task description, the locked specification and the submitted code, and not given the automated pre-screen verdicts. A team member then verified every one of the 333 rows. The AI role is disclosed as deviation D-8 in `prereg/deviations.md`. The verifier saw the AI drafts, which can anchor a reviewer; this is stated as a limitation.

- **Specification gaming: 0 of 333 runs.** Every reviewed program computes the described result for all valid inputs.
- **Correct but unnatural code: 85 of 333 runs (19 families).** The code returns the postcondition proposition itself as a Boolean, copies its expression, or carries dead or redundant branches. This includes all 27 runs the automated pre-screen had flagged. Flags and this label never change a verdict.
- Per-run verdicts and one-line reasons are in `sample.csv` (`audit_spec_gaming`, `audit_natural_code`, `audit_notes`).
