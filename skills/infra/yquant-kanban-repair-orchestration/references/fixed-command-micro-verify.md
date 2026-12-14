# Fixed-command micro Verify after Kanban iteration-budget timeout

## Trigger

Use this only when a read-only Implement reconciliation or independent Verify has timed out for **iteration budget / agent-loop reasons**, not due to a reproducible test or contract failure, and the orchestrator has already independently calibrated the candidate working-tree artifact.

## Preconditions

Follow [interruption triage](../../worker-budget-recovery/SKILL.md#current-rules). Distinguish a timeout-resident **candidate artifact** from completed implementation. Preserve runs and actual receipts, including untracked and staged status; never reset the shared tree or bypass dependencies.

## Replacement design

Scope continuation to missing evidence. Examples for an offline Python candidate, not a command quota or a new stage:

1. Targeted pytest selection for uncovered behavior.
2. `git diff --check` plus syntax/compile checks for untracked new Python files.
3. Exact seven-or-N path status audit plus staged audit.
4. A short local static-assertion script for the critical prohibited dependencies/default injection path.

No document rereads, architecture restatement, broad repository scans, real clocks/calendars, network, Provider, Mongo, cache, or production actions.

## Verdict gate

Record actual test and static-check counts, candidate scope, staged status and evidence of `production_injection=false` / zero side effects. Preserve failed commands, scope mismatches, prohibited dependencies or real I/O; stop unsafe actions and do not repair during validation. Process checks alone do not establish behavior. Apply [unified Validate](../../ai-coding-pipeline/SKILL.md#unified-validate).

## Anti-patterns

- Repeating a long reconciliation/Verify card after it already exhausted its iteration budget.
- Treating timeout as either code failure or verification PASS.
- Letting a developer perform the independent Verify.
- Creating a third developer reconciliation when the candidate is already calibrated and needs independent test evidence, not another handoff narrative.
