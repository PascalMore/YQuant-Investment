# Replacement Verification Chain

## Select the smallest repair path

1. Read the failed Verify, its latest run, pending descendants and exact candidate artifacts before routing work. Preserve the failed run and its reports, handoff and reproduction cases; never overwrite FAIL with PASS.
2. State the smallest remaining delta with failing inputs, expected results and exact code/test paths. If these paths exceed the latest stage allowlist, obtain the necessary scope decision first. A user-approved path-only addition for an existing behavior is not automatically a new architecture phase: update only the affected Design scope, preserve prior stage ownership, and propagate the new document identity. Escalate to contract reconciliation only if public semantics or cross-layer authority changes.
3. Apply [repair and reuse criteria](../SKILL.md#current-rules) before creating tasks. Keep R1 evidence separate. Fresh evidence does not require a fresh card ID.
4. After the bounded fix, cover the unchanged original reproductions and affected acceptance matrix in [unified Validate](../../ai-coding-pipeline/SKILL.md#unified-validate). Passing developer regressions alone cannot close independently demonstrated failures. Separate Verify and Review below refer only to legacy dependencies.

## Same-card independent revalidation recipe

1. Read the exact implementation and validation cards, latest runs and artifact paths. Preserve the failed report and reproduction cases; use a new evidence directory for the next run and append to the existing final report. Do not create task-body mirrors or a second state ledger.
2. Prefer the existing implementation card for the approved bounded repair. Reopen it only through a supported operation, inspect descendant gating, and keep the validation card blocked. Create a scoped Fix only if the original implementation cannot safely carry the delta; never make its blocked validator the hard parent of its own repair.
3. Keep the existing implementation → validation edge when it already represents the repair. Only a new Fix requires an added `hermes kanban link <fix-id> <validate-id>` edge. Update the validation body with the final candidate, raw result paths, finding-by-finding checks and affected selectors; explicitly supersede stale waiting instructions without rewriting old FAIL or REVISE evidence.
4. Before unblocking, inspect actual file identities, path-filtered changes and native test receipts. Read back the exact submitted body and necessary parents. Keep administrative calibration distinct from independent acceptance; unchanged prior evidence may be reused only after checking its inputs and execution prerequisites.
5. Use the [same-card recovery procedure](../SKILL.md#same-card-validation) for the validator's actual status. A confirmed running run proves worker startup, not execution of the target test; check the native receipt separately.
6. Let the independent reviewer compile and execute affected cases using its own scratch artifacts, not the developer binary. Reuse still-applicable prior independent results without calling them newly executed. Preserve separate fixture branches and overlapping batch results rather than combining them into an unproved lifecycle or inflated coverage count.
7. Update any never-run downstream card only if the original workflow requires it; point it at the new candidate and evidence without adding a default second gate. Report implementation delivery, independent validation state and production authorization separately.

## Reopen a completed author without releasing its validator <a id="reopen-completed-author"></a>

1. On the explicit board, inspect both cards and their latest runs, comments, claims, parents and children. Separate the independent verdict from the block-loop event: a passing native suite can coexist with a static REVISE. If the only gap is a missing authorized input, keep the hold; do not reopen the author. Stop if another worker or repair already owns the delta.
2. While Validate stays blocked or in triage, edit its body first. Require a newly completed parent delivery after the rejected candidate, exact per-path digests from that delivery, and any existing approval. Retain prior findings as history and distinguish live reproductions from static reasoning. Then edit Implement with the rejected candidate as the starting baseline, open counterexamples and controls that must stay green. Use `hermes kanban --board <board> edit <id> --body <body>` where supported. Read back each body, worker-visible instructions, execution fields, old runs and edges before proceeding. Editing text is not a state transition.
3. For an authorized reopen, check the installed Dashboard `plugins.kanban.dashboard.plugin_api.update_task`, `UpdateTaskBody` and descendant invalidation behavior first. If supported, recheck the same bodies, no claims, satisfied parents and expected holds immediately before `update_task(author_id, UpdateTaskBody(status='ready'), board=board_slug)`. Change only status. Do not call a triage transition on a done author, mutate SQL, or substitute an API for a refused action.
4. Read back both targets: the author is ready or already claimed by a new run, and the validator retains the same parent, hold, historical verdict and no new run. A gateway claim is already a dispatch. Resume the validator only after the new completed handoff is independently matched to the candidate, using its actual current status.

## Reuse a pending Review without a dispatch race

Legacy edge-swap example only: for a never-run, in-scope dependent, bind the valid new parent before retiring a failed one. Preserve unrelated dependencies and existing evidence. Read back the exact parents and body, including candidate and evidence pointers, and confirm the dependent stays gated. Do not add a second acceptance stage.

An operator-completed activation is not a reason to replay service mutations. Preserve its approved-call evidence and narrow remaining workers to independent read-back before resuming them.

## Failed Review after a valid Verify: replace the gate, not the production plan

1. Keep previously proved findings CLOSED and retain the Verify PASS for its exact candidate and tested scope. Record newly reproduced defects in one closed/open ledger; revoke overall release, not historical facts. A passing suite and a new independent counterexample can both be valid because the suite may omit that lifecycle boundary.
2. After the user approves the complete remaining delta, freeze the bounded candidate's source and test bytes plus a path/hash manifest before editing. Hashes alone cannot reconstruct an uncommitted test baseline for later diff or reverse controls. Keep copies outside collected test roots and never roll back the shared tree to perform a comparison.
3. Do not make a blocked validator the hard parent of its own repair. Follow [P-27](../../ai-coding-pipeline/SKILL.md#real-parent-ids) for creation timing and dependency checks.
4. For a reusable pending node, link the valid new dependency and read back both edges before retiring the obsolete edge. Verify the final parents and candidate pointers without broadening production scope.
5. Preserve any explicit operator HOLD while changing dependencies. An upstream APPROVE does not supply missing production-window facts or authorize execution automatically. Confirm the card remains blocked, later production edges remain unchanged, and the failed Review retains its evidence and no-rerun note.

## Reuse full Verify evidence without weakening independent Review

1. Bind original counterexamples, lifecycle controls and affected regressions to exact selectors, native exits, log hashes and source/test/contract identities.
2. Compare the candidate and execution prerequisites against authorized native receipts. Check the read boundary before opening any artifact: if raw logs or mixed outputs are sealed, use only permitted independent attestations that prove the required fields. Never reopen sealed material to filter or hash it. Mark unsupported claims unproven; keep overlapping batches and expected-failure controls separate.
3. The independent reviewer covers gaps and uncovered boundaries, identifying actual execution owners. A collection/import error is not a behavioral RED; preserve it, correct only the invocation or fixture preparation, then obtain a real assertion result.
4. If same-basename evidence modules collide during pytest collection, run the relevant evidence selection with `--import-mode=importlib` and a new log/basetemp. Do not edit old reproduction files, remove caches or change production behavior to fix test-module identity.
5. A new counterexample revokes overall release, not already proved facts. Consolidate the remaining closed/open ledger and repair only the approved delta; do not reimplement closed findings or repeat a full suite without a relevant change.

## Repeated reads: bind each delivery to its own authority <a id="repeated-read-binding"></a>

1. Trace each independent read from the producer through the verified source facts to the delivered projection and its first consumer. Check both obligations: `delivery[i] == project(verified_facts[i])` for each read, and stability across reads where required. Comparing the two deliveries and the two sources separately misses identical corruption in both deliveries.
2. Trace the native fixture → raw facts → projection before designing mutations. Check whether the fixture can supply the required distinct keys in the same read and which records survive projection. A positive settlement can coexist with zero remaining inventory: an empty holdings projection neither disproves the settlement nor exercises nonempty reordering. For a reorder control, require at least two distinguishable records at the layer being permuted and verify that the permutation changes their sequence. For an equal-total substitution, keep the amount fixed and change the contract identity. Compare key uniqueness and the multiset of shared fields separately; a set or last-write-wins map can hide duplicates. Preserve canonical source order, signed bytes and digest rules; permute only the layer declared unordered.
3. In an authorized isolated test, keep the original captures intact and vary only the delivery before its first publication. Choose cases by the obligation:

| Case | Change | What to verify |
|---|---|---|
| Persistent corruption | Omit the same record on both deliveries, then separately duplicate one on both | The first affected read rejects before the next protected write. If it stops there, do not force a second read. |
| Later drift | Keep the first delivery valid; change only the next one | Identify the actual first guard and any already-persisted state. A cross-read mismatch alone does not prove per-read binding. |
| Whole replay | Supply the untouched first envelope at the second delivery boundary; retain the genuine second capture separately | Distinguish freshness, phase/schema and identity checks. Relabeling the envelope changes the experiment. |
| Allowed reordering | Permute only the permitted projection while preserving every record | Verify acceptance, not just the absence of a particular error. |

4. Keep injected transport status, real child exit and public consumer result separate. If the requested nonempty state cannot be produced under the current contract, leave that assertion open; a different lifecycle state with the same amount is not an equivalent control.

## Stateful data-pipeline boundary checklist

Use this checklist when the repair concerns ingestion, mutable official facts or research availability; do not turn it into a new platform or a mandatory stage for unrelated tasks.

1. **Exercise normal lifecycle transitions before widening probes.** Test initial ingestion → first due selection without manually editing the database → partial nonterminal field fill → final settlement → reconstructed components → replay of the original enumeration → read-only verification. Require incomplete states to remain incomplete. Checking only the initial and terminal states misses legal intermediate records.
2. **Bind each state to the evidence actually available then.** Verify enumeration identity separately from later detail/settlement facts. Require final evidence for final facts, but do not require nonexistent final evidence for a legal pending fill. Reject missing/corrupt referenced raw, identity mismatch and contradictory accepted terminal facts; never repair replay by blindly skipping a different hash.
3. **Test exact normalization through persistence, not only a formatter.** Use distinct low-order values representable by Decimal128, equal trailing-zero forms, negative zero and several Decimal context precisions. Run the real loader and reader digest path: distinct accepted facts must conflict or change the digest, not collapse into idempotent success. Avoid context-rounding normalization and float tolerances.
4. **Verify invariants at the public write entry.** On a fresh fake database, run explicit apply through real orchestration, read back required natural-key indexes, reject duplicate natural keys, repeat apply and reject incompatible index definitions without dropping them. Separately prove import/plan/verify do no DDL; a helper definition or direct helper test does not prove the public path invokes it.
5. **Use mixed scheduling states across repeated bounded calls.** Combine future-due pending, due pending, permanently unavailable dates and unseen dates under both small and normal day budgets. Assert actual progress for unseen dates while the contiguous watermark stays behind gaps; testing one planned batch misses permanent starvation.
6. **Cross batch boundaries deliberately.** Put reversed, repeated or out-of-day rows on opposite sides of a chunk boundary in an archive with valid checksum/CRC. Check the expected member name and full-file ordering/day membership before invalid rows reach writes; valid per-chunk rows do not imply a valid day.
7. **Trace producer-to-reader type failures before changing strict consumers.** When real ingestion writes a derived statistic that later breaks a precise manifest, inspect the stored type and frozen field contract. Fix an allowed producer's representation when appropriate and assert exact database read-back; do not broadly allow floats in financial canonicalization or bypass the reader to make the integration test green.

## Engineering approval to an already-authorized production action

1. Close out the engineering milestone against the approved candidate, then reuse the existing production card and its unchanged authorization. Do not invent a new activation chain or request the same migration scope again.
2. Within the existing authorized scope, perform any permitted read-only plan and effective-resource/action check using the reviewed entry and original connection. Report current source/target counts and sanitized missing actions; do not print credentials or infer privileges from a role name.
3. Distinguish read-only production access from no production activity. After a live read-only plan, report that database reads occurred while DDL/DML, migration, backfill and scheduling have not; an undifferentiated `production NOT_RUN` would hide actual access.
4. If the frozen action requires an operator window fact, ask only for that missing fact. Record the known writer inventory and the limited process/timer observation without claiming all writers are absent. Never manufacture the operator's no-concurrent-submission confirmation or infer it from an engineering APPROVE.
5. Keep the existing production HOLD until the required fact arrives, then execute the reviewed plan/apply/exact-readback sequence in that same card. Read-only preparation and an empty target do not authorize writes; no additional token, signature or global-writer proof is implied.

## Prove a one-line candidate delta

- Record the complete old candidate hash and exact allowed line replacement.
- Verify the installed file contains the expected new condition once. In a read-only in-memory copy, replace it with the old line and require the resulting SHA256 to equal the old candidate hash.
- Independently test the new condition against the regression input. If using a logical model, bind it to the installed guard; a hard-coded old model remains a RED control, not evidence of fixed behavior.
- Report byte identity, structural checks, model behavior, native parsing and production execution as different evidence levels.

## Regression fixture example: isolate same-code rows

When a correction can affect other records sharing a target code, use one mixed DataFrame:

| row | input | required final status | routing requirement |
|---|---|---|---|
| 0 | source code + known OCR name | `auto_corrected` | accepted after exact correction |
| 1 | already-correct target code + correct name | `matched` | accepted without correction |
| 2 | same target code + incompatible name | `pending_review` | excluded by `split_review_rows()` |

Assert the complete vector, not only the intended corrected row:

```python
["auto_corrected", "matched", "pending_review"]
```

This catches target-code-wide writeback that contaminates unrelated rows.

## Closeout wording

Separate:

1. **Delivered**: the exact code/rule/configuration delta now exists.
2. **Evidence**: developer checks and the independent Validate verdict for that candidate, with actual authors.
3. **Production status**: which real OCR, database, service or rollout actions were executed, with read-back; what remains untested.

Aggregate positive assertions, links and expected-failure controls separately. Do not call a failed RED assertion a positive PASS or double-count reruns as new coverage. Offline gates do not imply production activation or a cold-boot test.
