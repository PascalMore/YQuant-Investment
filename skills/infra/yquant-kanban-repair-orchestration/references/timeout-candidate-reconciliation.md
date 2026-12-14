# Timeout Candidate Reconciliation

Use when an Implement card times out with no structured handoff but leaves candidate files in a shared `dir` workspace.

## Decision rule

Do **not** replay the original card solely because it is re-queued. First preserve it as timeout evidence and independently calibrate the live tree.

## Minimal recovery sequence

1. Read the latest run: distinguish iteration-budget timeout from a test failure.
2. Follow [interruption triage](../../worker-budget-recovery/SKILL.md#current-rules); check for active writers before attributing changes. Preserve the timeout and actual receipts.
3. Build the allowlist from the approved scope. Audit both tracked diffs **and untracked files**; `git diff --name-only` alone misses new files.
4. Match test, syntax and diff receipts to the candidate. Continue only missing checks; a file alone proves no behavior. T3R was a historical handoff, not a prerequisite.
5. Route only confirmed defects to [bounded repair](../SKILL.md#current-rules).

## Required report facts

- timeout type and old-card status;
- exact allowlist count, including untracked candidate files;
- staged status;
- real command and pass/fail count;
- production side effects explicitly not executed;
- original task ID and any actual replacements.

## Shared-workspace safety

Never reset, stash, restore, or clean shared files during calibration. Other dirty paths are background unless they match the approved allowlist.
