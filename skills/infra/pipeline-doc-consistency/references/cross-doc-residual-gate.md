# Cross-document residual checks

Use the exact active RFC, SPEC and Design, not the newest file by modification time.

## Classify matches by effect

1. Read the current section anchors, cross-references and approved replacement. Search each document for the old term, synonyms and the new term. For a moved dependency use `search_files(pattern='前置|实施.*暂停|不放行实施|上线前|准入|拒绝', path=doc)` plus the dependency name. Read enough context to identify the governing heading and actual consumer.
2. Classify each match by the action it controls:

| Match | Check | Disposition |
|---|---|---|
| Active metadata, phase table or work order | Would an offline worker stop on the retired prerequisite? | Replace the governing instruction, not just a header. |
| Pre-release validation | Is the deferred evidence still required before the relevant external effect? | Specify its new checkpoint; keep unverified facts unknown. |
| Runtime refusal or negative test | Would a required operation failing still prevent the next unsafe effect? | Retain the refusal and its test. Do not remove the error token globally. |
| Removed CLI option or storage prefix | Is it a valid invocation, an intentional invalid-input fixture or a legacy comparison? | Correct active usage, including examples and exit-code captions. Keep negative cases only if their contract still applies. |
| Superseded decision or audit receipt | Is it explicitly historical and no longer consumed as an instruction? | Retain the original evidence and identify its successor. |

3. Record `file:line → controlling phase → old/new predicate → retained consequence`. A correct amendment can still have many literal matches; count unresolved active contradictions, not raw strings.

## Partial-write recovery

1. Use `hermes kanban --board BOARD show TASK --json` to compare task status, latest run, parents and dependent holds. Check that no author is still writing. Preserve a completed verdict against the exact candidate it covered.
2. Run `sha256sum` on the three paths and `git status --short --untracked-files=all -- <paths>`, `git diff --name-status HEAD -- <paths>` and `git diff --check HEAD -- <paths>`. Compare with the last verified worktree hashes. In a shared dirty tree, HEAD describes cumulative change, not this attempt. Check new untracked files separately.
3. Open the exact operative clauses and their acceptance rows before relying on the changelog. Mark each as already correct, still old, conflicting or unverifiable. If only pointers and history landed, preserve those bytes and supply narrow line ranges plus the current path-to-hash map to the original author. Do not ask the worker to reread entire long documents or regenerate the version history.
4. If the original card can resume, keep the child held, read back the amended scope and continue only the missing work. Otherwise preserve the prior result and link the smallest necessary correction. Never retry a completed or currently running author based on a delayed notice.
5. Bind the corrected versions and fresh hashes to independent review. Distinguish unchanged reusable evidence, newly reviewed clauses and tests not yet run. A clean format check cannot prove that a runtime refusal or new positive path works.
