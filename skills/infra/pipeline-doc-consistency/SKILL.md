---
name: pipeline-doc-consistency
description: Use when reconciling RFC, SPEC and Design before coding.
---

# Pipeline Document Consistency

Use this skill when a YQuant / AI Coding Pipeline effort has multiple RFC / SPEC / Design documents and the user asks for a unified review, implementation readiness check, or late-stage correction before Implement.

## When to Use

Load this skill when:

- A feature has RFC + SPEC + Design documents across one or more modules.
- The user changes a design decision after RFC/SPEC were already produced.
- The decision affects persistence, database type, collection naming, schema, API boundary, task sequencing, or module ownership.
- A reviewer returns `PASS_WITH_FIXES` or `REVISE` for document consistency.
- You are about to create an Implement task from completed planning docs.
- You have just merged a layered docs-only remediation and want to close it out.
- An Implement / Validate task (or legacy Verify task) reached `done` or `timed_out` while the shared worktree still carries uncommitted diff.

## Core Principle

Late user decisions that change **how the system is designed** are not implementation details. They must be synchronized back into every affected planning layer before developer work starts.

For new work, post-implementation acceptance is Implement → independent Validate (`yquantreviewer`) → orchestrator Closeout, with no default Closeout worker. Keep planning-stage Design Gate Review distinct. Route new specialist testing to the independent reviewer, not a retired tester. Preserve legacy evidence and outstanding obligations.

Common examples:

- SQLite vs MongoDB.
- Collection prefix naming.
- Production vs test database boundary.
- Read-only adapter vs write path.
- Phase numbering ambiguity, e.g. “Phase 0-7” must be described as 8 numbered phases when Phase 0 is included.
- Adapter phase scope corrections, e.g. if a read-only adapter phase references TA-CN core data, check index/sector collections are not omitted from RFC/SPEC/Design/SKILL.md.
- Which module owns scheduling, data access, or persistence.
- Which documents / phases are authoritative for the first implementation task.

## Workflow

1. **Inventory documents**
   - List all RFC / SPEC / Design files in scope.
   - Group them by module or feature line.
   - Confirm each line has the expected three layers.

2. **Extract hard decisions**
   - Pull user decisions from the current conversation and latest Design Overrides.
   - Classify each decision as architecture, design, stage ordering or implementation detail. When Pascal moves a prerequisite, record which stage no longer waits, where proof is still required, and what happens if the operation actually fails. Moving a check does not satisfy it. Change only the active scheduling clauses and their downstream instructions; preserve runtime refusals, historical evidence and unmodified technical acceptance. Review the stage delta against the new candidate, not the entire settled design.
   - Architecture and design decisions must be reflected in RFC/SPEC/Design, not just task bodies.

3. **Search for stale semantics**
   - Search for old database/storage names, old collection prefixes, old module IDs, deprecated phase descriptions, and old implementation order.
   - Do not rely on a single Design Override if the RFC/SPEC body still says the opposite.
   - **Check old and replacement rules with `search_files` across all three layers** — see Cross-Doc Token-Residual Gate below.

4. **Patch planning docs before Implement**
   - Add a clear “Design 阶段修订说明” or changelog note to earlier layers.
   - Replace stale main-path descriptions in the body.
   - Preserve historical alternatives only in Alternatives / Out of Scope sections and label them as not selected.

5. **Run a consistency review**
   - Compare the decision with current consumers and cross-references. Correct only active layers that would mislead or omit a requirement; distinguish historical uses of the same terms. Leave unfrozen implementation details downstream. Administrative pointers alone do not trigger semantic review.
   - Follow [decision sync](../ai-coding-pipeline/SKILL.md#decision-sync) and any required [T1 read-only release check](references/t1-rfc-spec-release-gate.md). Document count alone does not require a task. For an explicitly required independent gate:
   - Require `PASS` or `REVISE`, with separate open blocker/major/minor counts. Any unresolved finding or contract conflict keeps the gate closed; do not use `PASS_WITH_FIXES` to release Implement.
   - Separate failures of the current contract from historical or inapplicable checker findings. For each reported failure, record the predicate/anchor, file:line, baseline-versus-delta attribution and current consumer impact. A targeted delta check can pass while a generic checker remains red; report both boundaries rather than claiming whole-document ALL CLEAN or widening the task merely to make the checker green.

6. **If independent planning approval is required, release Implement only after a clean PASS**
   - Include precise document paths.
   - Include hard constraints and forbidden writes.
   - Keep Phase 0 small; do not let developer implement multiple phases at once.

## 流程升级不等于范围升级

用户将 Light 改选 Full，或在已有实现/验收后改变业务语义时，按以下顺序处理：

1. **先读现有任务图与实际交付。** 核卡的真实 assignee、阶段、状态、parents 与证据；不能从简称或旧摘要推断它是 Implement 还是 Validate，更不能把一张已完成的轻量卡改称完整流程验收。
2. **按最新明确选择切换流程，不重问已答问题。** 保留原卡和失败/通过边界，只给未完成的新目标建立必要阶段与真实依赖；不要重建已存在的下游，或让新路线依赖已永久阻塞的旧分支。
3. **复用同一功能的现行文档与实现基线。** RFC、SPEC、Design 继续分别独立，在适当阶段更新受影响正文、版本、来源指针及替代关系；不要为 Full 新建平行文档编号、管理镜像或把既有能力列作待重建。RFC/SPEC 阶段尚未改 Design 时，明确其未同步，不声称三层已齐。
4. **把流程完整与工程范围分开。** Full 只恢复所需的契约冻结、Design、最小实现和独立 Validate；不借此恢复已否定的历史重扫、宽测试矩阵、重复 Activation 或新基础设施。旧证据按候选/输入/条件适用性复用，只重验受影响消费者。
5. **让门禁实际控制派发。** 若现行契约要求主控先独立审核上游文件，先核完再放行相应阶段；不能让自动 promote 越过审核，也不能把缺少真实依赖的聊天承诺当门禁。生产授权边界保持不变。

## Design 续修：上游 RFC/SPEC 的“管理性升级”不等于重审

Design 层修正在 Full 流程中最常见的浪费，是把上游文档的指针同步当成一次新的契约变更重新派审查，或反过来让 Design 继续引用已被审计的旧版本号。冻结口径：

1. **先判定语义是否变化，再决定版本动作。** Design 修正只补自己层的执行契约（键集、载体、写前消费者、失败矩阵）时，上游业务语义没变：只做指针级版本升级，并在 changelog 明确写“仅管理性同步、不改变已独审语义”，正文契约条款逐字保留。上游语义确有变化时则相反——必须重走上游阶段与独立审查，不能靠 Design 补丁追认。
2. **已完成的独立审查绑定其被审版本。** 记录被审版本的 SHA，并在续接评论里写明“该 PASS 覆盖 V_x 的业务语义；V_x+1 仅为指针同步”。不要把它写成“三层已重新审计”，也不要为指针同步重派审查卡。
3. **版本链逐层前进且互引一致。** 上游升 V 后，下游 Design 的 source-pointer 同步升到同一版本；只升一端就是 provenance 阻塞（见下节）。关闭时由主控重算三份文档 SHA 并做 scoped `git diff --check`，作者自报的静态计数不能代替这次核对。
4. **续接卡正文冻结候选 SHA。** 每张续接/复审卡的 body 都写明三份文档的当前版本与 SHA 作为唯一输入，避免 worker 拿中间态（上一轮未收口的候选）继续实施。将精确路径与直接计算的完整 SHA 组成映射，再用该映射生成正文、评论及制品清单，避免手工转写多份长摘要产生假漂移；经支持接口写入后，读回 exact task 并逐字段核正文身份与依赖。修前 SHA 只绑定修前候选，不要求合法修订后的文件仍与其相等。
5. **旧候选为未提交工作树字节时，差量隔离用冻结引文取证。** 已审基线未提交进 git 时，HEAD blob 与旧 SHA 不等、旧字节不可复原，独审无法做旧→新全字节 diff；改用三件替代证据：① 新 RFC 的「旧版冻结原文 → 获准替换规则」块逐字引用被审版本的 file:line 原文，主控核对该引文与原 run 交接一致；② 版本记录行位算术——新增行之下各行未动，即其余 diff 属已独审版本，复用其证据；③ 对本次改动的策略 token 做三文件全量分类（历史原句 / 运行拒绝 / 现行开工条件 / 生产门），只允许现行开工条件类被改写，其余原样保留。审查 metadata 记 anchors_now / checks / delta_isolation / findings / unverified，并明写「未做旧→新全字节 diff」。
6. **复审卡复用与前置移位的交接形状。** 指针同步轮次复用既有独审卡：主控核对新候选后，把三份新版本→实测 SHA 表通过 edit 写进该独审卡正文（替换「待主控补表方可执行」占位条款），旧 SHA 明标「历史对照、不得据以放行」，读回正文、parents/status/runs，确认前置已满足且无活动轮次后，按当前状态解除暂停。再查是否已被自动领取；仅仍为 ready 且 `hermes kanban --board BOARD dispatch --dry-run --max 1 --json` 唯一命中目标时，才去掉 `--dry-run` 派发一次并核回实际 run，避免重复启动。把某项开工前置移到上线前核验时，三层须同轮改写各自行位的现行开工条件句并各加一行 changelog；运行拒绝、生产门与另次准启授权保持原位原语义，正文与 changelog 均须写明「仅移除开工前置，非证明前置已解除」。

## Verdict Self-Consistency：一次闭合全部未决项

先用 `kanban_show` 对照同一候选的 verdict、正文、metadata 和实际证据。REVISE、PASS_WITH_FIXES、仍有未闭 blocker/major/minor 或契约冲突均不放行。若 PASS 与证据矛盾，用 `kanban_comment` 记录位置和影响，保留原裁定；无有效裁定的中断按下文 Worker-Crash 分流，不作业务失败。

连续窄修未闭时，遵循[修复技能的用户重新对齐规则](../yquant-kanban-repair-orchestration/SKILL.md#current-rules)，不要靠重复派审消耗预算。

- **先逐条回源核验被引证据**再建修订卡：打开被引的 file:line、报告路径、JSON 字段，确认问题成立、位置准确。审查结论也会错，把一条不成立的 finding 写进修订卡，会让 worker 去改一个没坏的地方。
- **一张修订卡承载全部 open finding**，body 内嵌完整 closure ledger（每条：file:line、期望、实际、最小闭合方式、不得扩大的范围），并显式禁止逐点窄修与“只修一条就交”。逐点派卡会让同一片契约反复开放，每轮都重跑一次门禁预算。
- **修订完成后取得对新候选的 fresh 独立 Gate 裁定**，只复核 ledger 是否闭合、是否引入新冲突；fresh 指对新版本/SHA 产生独立证据；审查者须独立于修订者，不要求为此更换原独立审查者、模型或卡号。原 Gate 已存在、旧 REVISE/run 可保留且已获原卡续接授权时，更新并读回其唯一当前任务书后复用，不重复建审查图；只有原卡不能安全承载修订范围时才建替代 Gate。不得在未修订的旧输入上盲重试，也不以作者自检代替裁定。

## Metadata / Provenance Pointer Gate

A three-layer set is **not implementation-ready** merely because newly added sections agree semantically. Every material RFC/SPEC/Design amendment must also update its document-control metadata and provenance pointers.

Before releasing Implement, independently verify all three files for:

- `版本号` and `最后更新` reflect the actual amendment, not an older release;
- a matching version-history/changelog row names the new decision or section;
- SPEC's source-RFC version matches the amended RFC version;
- Design's source RFC/SPEC versions match the amended upstream versions;
- section-specific references (for example RFC §x, SPEC §y, DESIGN §z) resolve to the same capability and decision boundary.

### Blocking pattern

If RFC/SPEC bodies contain new capability contracts but their metadata still advertises old versions, while Design cites those old versions as its source, classify it as a **Design Gate blocker**. `git diff --check` and a completed Design task do not cure stale provenance.

### Required recovery

1. Immediately hold the existing Implement task as a real dependency; do not let the developer infer the intended version baseline.
2. Confirm the live worktree has no new implementation paths before reporting the hold; preserve any concurrent unrelated diff.
3. Create a Principal docs-only correction card with an allowlist limited to the three concrete RFC/SPEC/Design files. It may update metadata, version history, and version/source pointers, but must not silently alter the capability's business semantics.
4. For a blocking provenance conflict, apply the Verdict Self-Consistency procedure to the corrected candidate. Check pointers and semantic agreement; distinguish administrative pointer updates on already-reviewed semantics as described above.
5. Verify the applicable review is a real parent of the held Implement task. A completed earlier Design cannot gate a later correction retroactively.

A metadata-only fix still requires the same zero-production boundary: no provider/network/Mongo/.env/service/DDL activity and no unrelated code/config changes.

## T1 RFC/SPEC → T2 Design 独立放行门禁

适用：Full Flow 的 T1 仅产出 RFC/SPEC，且涉及数据模型、持久化、外部 Provider、查询路径或生产授权时。

**不得**因 task 显示 `done`、文件存在、worker 自述完成或 `git diff --check` 通过而直接创建/放行 T2。它们只证明产物和基础格式，不证明文档可实现。Orchestrator 必须先做独立只读审计，至少核验：

- 计划态与已实现事实不混写；T1 diff 严格限于文档 allowlist；
- 文档引用的既有 API、注册点、TTL/key 语义、测试路径与实际代码一致；
- schema、`from_dict`、验收与测试中的字段/计数一致，代码式示例语法成立；
- unique/idempotency key 覆盖 market/time/record scope，市场级与标的级数据没有含混模型；
- query 保持只读，Mongo/Cache 物化只能在显式、后续授权的 ETLV/refresh ingest 路径发生；
- 记录级 provenance/quality 与冻结的 QualitySummary 分离；外部 Provider 限制和任何真实生产动作均标为待验证或逐项授权。

发现任一阻断项时，**先向用户报告问题概要和影响**。若为 high/major 语义、数据模型、持久化边界或外部 API Gate 问题，必须在用户看到问题后明确确认“继续修订”，再创建仅文档 allowlist 的 T1.x correction card；笼统的先前开发授权不替代这次知情确认。修订卡优先以实际完成的审计卡为parent，并在修订后由**新的独立 reviewer task**重新审计；文档作者的self-check或旧候选PASS不可放行T2。若缺口由仍blocked的Design发现、没有已完成的独立审计卡，以最近已完成且适用的契约阶段为parent，并引用Design的真实阻塞证据；不要让修订依赖它将要解除的blocked Design，造成死锁。将新独审作为原Design的真实parent，待主控核对后再续接。**不得**先派T2再以task body备注弥补门禁。

共享 worktree 的范围证明必须针对 allowlist 路径执行（如 `git diff --check -- <paths>`、`git diff --name-status -- <paths>`）；无关的全局脏状态只能记录为背景，不能归因于此修订卡或让其作出无法证明的全局 allowlist 声明。无产物的 worker/gateway 中断先按下文 Worker-Crash 分诊；[T1 先核清单](references/t1-rfc-spec-release-gate.md)第 5 项的自包含替代卡仅适用于分诊后确认必须替换的情形。

详细的可复用检查与决策规则见 `references/t1-rfc-spec-release-gate.md`。

## Intra-Document Contradiction Gate

A document set can pass filename, status, version, checkbox, and cross-reference checks yet still be unsafe to implement when a **single Design** gives two incompatible directives. Before creating or releasing an Implement task, inspect the Design summary, risk table, detailed-design sections, acceptance matrix, and final decision table for each material behavior.

Typical contradiction pattern:

- Design summary / risk table says a behavior is “enabled by default”;
- detailed design / final decision says the same constructor parameter is retained only for compatibility and is currently a no-op;
- RFC/SPEC already lock the no-op behavior.

Treat this as a blocking contract failure, not a wording preference. The developer must not choose an interpretation or widen scope to reconcile it (for example by changing a frozen Router just to make a warning injectable).

### Required response when Implement is already ready

1. Record `file:line` evidence on the completed Design task and the queued Implement task.
2. Prevent Implement from starting (block/hold it as a dependency); do not rely on a chat-only warning.
3. Create a narrowly scoped Principal **Design correction** task. Its allowlist should normally contain only the affected concrete Design file, never templates or implementation files.
4. Place the last required approval before the existing Implement task as a real dependency. If independent review is required, use correction → Design Gate → Implement; linking only the author’s task could release implementation before the verdict.
5. Require the correction to reconcile all occurrences in the Design and re-check the same behavior against RFC and SPEC. Historical changelog language may remain only when explicitly marked superseded.
6. Resume Implement only after the corrected Design has a single executable contract and any required independent verdict covers the verified worktree bytes. Use the Replacement Chain Gate below to continue the original card.

This gate applies even if the document metadata says `Final`, its checklist is all checked, and `git diff --check` passes; those are structural checks, not semantic proof.

## Cross-Doc Token-Residual Gate

When a doc-only remediation patches a **specific token or example** in one of the three layer documents (RFC / SPEC / DESIGN), never accept that remediation as closed until the same token has been re-grepped across **all three layer files**. This is the most common way a "PASS" docs task still leaves the contract inconsistent.

Patterns to watch (observed cases):

- `--database=wrong` / `--collection` / `--writer-role` / `--reader-role` appearing as CLI examples or `--verify` exit-code captions in DESIGN after RFC was already simplified to `--apply` / `--verify` only.
- Phase numbering (`Phase 0-7` vs `Phase 1-8`) re-asserted in DESIGN acceptance tables or rollout substeps after RFC normalized the count.
- Old collection prefixes (`UD_*`, `portfolio_*`, `ta_cn_*`) silently re-appearing in tables/captions/metadata blocks even when the main-body text already says "统一为 `YQUANT_UD_AUDIT_*`".

Before closing a docs-only remediation, run `search_files(pattern=<old rule and synonyms>, path=<exact file>)` on each layer. Inspect the matched sections with `read_file`, paginate truncated results, and search for the required replacement too. A failed search is not zero matches. For a moved gate, check both the obsolete prohibition and the retained downstream refusal; a blanket token deletion breaks the latter. See [residual and partial-write checks](references/cross-doc-residual-gate.md).

Classify every residual match in all three layers before deciding closure. A clearly labelled superseded alternative or unchanged historical record is not an active-contract violation; retain it with a concrete applicability explanation. Any residual that still governs a current example, exit-code row, metadata block, pseudocode or consumer remains blocking. A new override at the top does not supersede contradictory active instructions elsewhere. For active residuals, either:

- expand the card's allowlist to also patch the residual layers, or
- file a follow-up `Docs-R<n+1>` card whose body is **explicitly scoped** to the cross-doc residual, with parents pointing at the previous Docs-R card so the chain stays linear, and with the orchestrator comment carrying the file:line evidence.

This rule overrides the "single layer, narrow fix" common practice. Document scope boundaries are not real until they hold in all three layers.

### Minimal Audit Checklist

- All three layer files checked for both the removed rule and the remaining required behavior.
- Path-scoped `git diff --name-status HEAD -- <paths>` and `git status --short --untracked-files=all -- <paths>` match the authorized scope and recorded baseline.
- Path-scoped `git diff --check HEAD -- <paths>` clean.
- The independent reviewer signed off the actual revised candidate, not the author's self-check.
- `kanban_comment` records the `file:line` evidence for any residual the next session will need to find.

## File-Scope and Output-Schema Reconciliation

Run this companion gate before releasing an Implement task after any material Design change. A Design remains non-executable when its own change table, exclusions, prose, or snippets disagree—even if its high-level decision is correct.

1. **File scope:** reconcile the change matrix, explicit “do not modify” list, task allowlist, and test plan. A file cannot be both “modified” and “out of scope”. If a required helper is outside the allowlist, name its concrete file and either add it to the contract or redesign the call site; never defer this choice to the developer.
   **Executable acceptance:** open each affected exact test node, its parameterization and shared assertions; compare the actual expected values with the approved producer/consumer semantics. A frozen assertion that requires the opposite of the approved behavior is a contract blocker even when every path is writable. Record this as a static conflict, not a newly executed test FAIL. Obtain any required assertion-specific exception before release; then synchronize the affected active document clauses and original downstream cards, explicitly superseding only that restriction. Preserve the unchanged flow, parameter cases, history-specific tests and negative controls; require an exact new expectation plus a separate regression for any still-valid old behavior, never a broad OR that accepts either result. An approved exception or a consistent design is not evidence that the revised test has run.
2. **Output schemas:** trace every public or persisted field from producer → attrs/intermediate store → pipeline result → pending/sidecar artifact. A named field (for example `audit_items[]`) must have exactly one schema per location. Do not combine incompatible audit schemas merely to preserve legacy counting; retain the existing channel or use a distinct field.
3. **Pseudocode is contractual:** scan tables, prose, and all snippets for conflicting verbs/tokens such as `combined`, `merge`, `BOTH`, `append`, and “do not modify”. A prose prohibition does not cure contradicting pseudocode.
4. **Independent release evidence:** after a Principal correction card is done, the orchestrator must run path-scoped format checks and targeted residual searches independently. Do not resume Implement based solely on the worker handoff.

If a contradiction survives, hold Implement behind the applicable correction and review dependencies. Follow Verdict Self-Consistency for the whole unresolved set; do not open a separate correction chain per contradiction.

## Version-history-table cells are dangerous patch anchors — re-read first

A version-history-table row in long-lived RFC / SPEC / Design documents is **often** a single cell that holds a 2000–10000 character prose entry describing the entire change set. Three pitfalls repeat:

1. The patch tool's "find unique" logic will match an unintended earlier version of the same row when you only quote the first/last sentence and the cell has multiple historical entries with similar opening clauses. The patch silently applies to a wrong version's row and corrupts the historical record of an earlier release.
2. The patch tool's "all-occurrence match" ambiguity can chain-collapse adjacent rows if the prose is even mildly similar.
3. `read_file` with offset/limit pagination truncates the cell content silently — you write a patch based on a partial read and it fails to match.

**Mandatory procedure before any patch that targets a single long cell** (e.g. a `版本号 | 日期 | 更新内容 | 负责人` row containing the full prose description of a release):

```bash
# Step 1: find the row's exact line range
grep -n '<short-stable-anchor>' path/to/file.md
# e.g. grep -n '| V0.38 | 2026-08-07 |' path/to/file.md

# Step 2: read the FULL cell, including ALL lines it spans, no offset.
# Raise read_file limit past the cell size; don't truncate.
read_file(path="path/to/file.md", offset=<row_start_line>, limit=<rows_to_cover_cell>)
```

3. Quote the entire row exactly in `old_string`, including its leading and trailing pipe characters and any embedded markdown. Do not paraphrase, do not collapse whitespace, do not let `read_file`'s truncation mislead you.
4. If the row is so long it exceeds the default 2000-char limit, raise the limit. Don't try to do the patch in two halves — the tool requires a contiguous match.

**Real session example** (2026-08-07, DESIGN-03-014 V0.37→V0.38 version-history row): the row contained a ~3000-character prose entry describing the entire change set, including embedded V0.35 / V0.34 / V0.33 / V0.32 / V0.31 / V0.37 history markers. A first patch attempt that quoted only the first sentence matched an earlier row in the file (the V0.35 entry had similar opening language) and silently truncated V0.35's content. Required a second patch to restore V0.35's full prose before adding the V0.38 row. The cost was two patch operations and one `read_file` re-scan to confirm restoration.

**After the patch**:

```bash
git diff --check -- <file.md>            # must exit 0
grep -c '<expected-new-version-string>' <file.md>   # confirm new content is present
grep -c '<expected-removed-version-string>' <file.md>  # confirm old content gone (or at least reduced by right count)
```

Before editing a long history row, preserve its exact pre-edit bytes in the current profile scratch. If the patch touches the wrong row, stop and re-read the affected region; use a targeted reverse patch to restore only this task's accidental delta from that snapshot, preserving inherited and concurrent edits. Never restore the whole file from HEAD with checkout/reset/stash/clean in a shared worktree: that can erase valid uncommitted work. If attribution is uncertain, report the conflict rather than guessing a restoration.

## Distinguish "事实归档" from "契约修订" before touching RFC/SPEC/DESIGN version numbers

Phase 3 work repeatedly hits a non-obvious distinction that drives whether a V+1 is needed at all, and whether the entire Design Gate audit must rerun. Get this wrong and you either falsify history (V unchanged for a real contract change) or trigger an unnecessary audit (V+1 for a fact-only entry).

**Three testable criteria for "事实归档" (no contract change, V+1 still OK):**

1. The new section's body contains an explicit non-modification clause: e.g. "本节为已发生事实归档", "不改本节任何冻结契约条款", "保持 R1/R2 历史事实保持准确不改写".
2. The three-doc mirror sync is byte-identical evidence, not paraphrased. Verify with `sha256sum` on the inserted subsection across RFC/SPEC/DESIGN before commit; the relevant diagnostic content (sha256 of artifact, connectivity, exception chain) must hash to the same value in all three documents.
3. No active capability, threshold, status enum, allowed value, or production gate semantics changes. The new section is purely a record of what happened, with explicit "不主张 ... 通过 / 四 Gate 全过 / R1·R2 翻案" disclaimers.

**If any of the three is false → it is a contract revision**. Treat as Full Flow change: full Design Gate audit, independent Review required, version bump is mandatory regardless of how small the change looks. The fact-archive / contract-change distinction does not relax any of the normal gates for contract revisions.

**Real session example** (2026-08-07, Phase 3 R3 freeze, RFC V0.34→V0.35 / SPEC V0.34→V0.35 / DESIGN V0.37→V0.38):

- The §R3.3.bis.1 subsection was added in all three docs with byte-identical sha256 evidence (diagnostic.yaml sha256 `d087fadcf25a8e7ba9ecc8b9c46133be3da2ee4580db98f18de1a169d633f862` 2417B appearing in all three changelog/version-history rows and the consistency table row).
- Body language was uniformly "事实归档" + "不改 §R3.3.bis 冻结契约" + "不扩展 P3-A / name_em / cons_em / OQ-11 / OQ-11B 既有语义" + "不构成 R3 通过 / 四 Gate 全过 / R1·R2 翻案依据".
- Therefore V+1 is the correct version bump (not "V0.34.1" or a sub-version), but no independent design-correction review chain was required beyond the normal `git diff --check` + sha256 cross-doc verification.

**Anti-pattern**: treating a fact-archive as if it didn't change anything and bumping V0 → V0.1 (or worse, leaving version unchanged). Version is supposed to reflect what someone reading the document can rely on; if a section is now present, the version must reflect that. Skipping the version bump on a fact-archive entry is the same falsification as upgrading without contract change.

**Provenance rule** (cross-doc): each layer's source-pointer row in its `最后更新` header MUST be updated in lockstep (RFC → SPEC → DESIGN pointers all bumped to the new V). If you bump RFC but leave DESIGN pointing at the old V, you have stale provenance, which is a Design Gate blocker (this skill §Metadata / Provenance Pointer Gate).

## Read-only / Hygiene Artifact Boundary Gate

对于只允许 Kanban 查询、评论或本地只读检查的 Intake、Hygiene、Board Governance 任务，**报告默认必须留在 `kanban_complete(summary/metadata)` 或 `kanban_comment`，不得在项目树创建 Markdown、CSV 或其他 artifact**，除非任务 body 明确允许具体路径。

### 为什么普通 diff 检查不够

`git diff --check` 不会发现 untracked 文件；worker 的 `changed_files`、`project_files_modified=0` 或 `git_modified=false` 也不是范围合规的独立证据。Closeout 前必须按 task allowlist 独立执行：

```bash
git status --short --untracked-files=all -- <allowlist-paths>
git diff --name-status -- <allowlist-paths>
git diff --check -- <allowlist-paths>
```

共享工作树已有 dirty 只能作为背景记录；不得 reset/stash/clean，也不得把无关路径归因于当前卡。

### 发现越界 untracked artifact 时

1. 保留原任务及其错误完成声明作为审计证据；不要回写或伪造历史结果。
2. 将必要结论转存到原任务的 durable Kanban comment。
3. 新建最小 Light Flow：Developer 仅删除该精确 artifact；独立 Validate（`yquantreviewer`）验证 `test ! -e <path>`、该路径的 `git status --short` 为空、`git diff --check` 通过，由主控 Closeout。
4. 修复卡不得触碰代码、测试、RFC/SPEC/Design、生产资源或其他历史卡状态；用户交付中明确“看板证据已保留、项目树无本卡 artifact”。

## Done-but-Shared-Worktree-Still-Dirty Gate

When a Kanban Implement / Validate task (or legacy Verify task) reaches `done` or `timed_out` while the **shared worktree still has partial uncommitted diff** (`git diff --name-status` non-empty, untracked files exist), the orchestrator must:

1. Run a scope-bound audit against the actual task body — not the worker summary — to confirm which allowlist paths changed and what tokens survived.
2. For each surviving forbidden/legacy token, capture `file:line` evidence into a `kanban_comment` on the offending task.
3. Decide retry vs reject:
   - **Resume partial work** only after checking the operative clauses and counterexamples against the last verified inputs. Headers, reciprocal links and changelog can all agree while the body is still old. Record the checkpoint in `kanban_comment`; for a resumable held card, replace stale live instructions and input hashes with the verified checkpoint, restrict writes to the missing clauses, then read back the body and dependent hold before release. Do not repeat a version bump or treat a comment as a replacement for a conflicting task body.
   - **Reject** when the task was started under a parent that has since been REVISE'd, when its tests/CLI cannot stand on their own, or when it consumed budget on an obsolete contract. Keep the card as audit evidence and create a replacement card with a real satisfiable parent.
4. Never claim a timed-out / partial task is "verified" by quoting its own test counts or self-stated metrics. Real verification is a separate independent run against the final shared worktree.
5. Real production gating (`--apply`, DDL/DML, credentials) is **always** strictly separate from this kind of partial retry — `Pascal` does not lose a single production authorization just because retries happened.

### Minimal Audit Checklist

- `git status --untracked-files=all` taken at the audit moment, not from worker self-reports.
- Each changed file's `grep` of forbidden tokens in the actual diff, not in the final spec.
- Continuation constraints recorded as task comment (so a retry inherits them, not the original body).
- Replacement card (if any) has real, satisfiable `parents` from the Kanban DB, not placeholders.

Use the [checkpoint recipe](references/cross-doc-residual-gate.md#partial-write-recovery) when the workspace contains multiple revisions.

## Residual Check Patterns

For MongoDB-first / no-SQLite-main-path decisions, search at least:

```text
SQLite 优先
SQLite 为默认
SQLite 默认
SQLite 表结构（MVP）
SQLite 文件
MVP 实现 SQLite
MongoDB 后端切换
SQLite → MongoDB
```

For collection-prefix decisions, search both old and new prefixes, and check cross-module references.

For shared-physical-db / internal-first decisions, additionally search for:

```text
adapter / 回灌 / 回写 / 加字段 / 字段扩展 / 衍生字段
fallback / 兜底 / 最后一级 / legacy / 末级
外部 Provider → 本地 / 优先 / fallback 链
DSAdapterProvider / StockDaily / SQLiteAdapter
任务调度（cron / systemd / register / create_job）
```

并显式核对：

- “shared physical db” 是否在 RFC/SPEC/Design 三层都明确出现；
- logical ownership（TA-CN 主集合 vs `03_data_ud_*` vs `10_infra_tc_*`）是否三层一致；
- 读取路径是否已经从 “外部 Provider → 本地” 改为 “内部 → 外部”，是否还有反例残留；
- legacy adapter 是否已从设计和路线图中移除，而不是仅在叙述中弱化。

## YQuant MongoDB-first Pattern

When Pascal confirms MongoDB persistence for a YQuant module:

- Put the selected collection prefix in RFC, SPEC, and Design.
- Mark SQLite only as local test / offline fallback / external legacy source adapter where applicable.
- Prohibit developer tasks from writing production decision collections unless explicitly approved.
- Use isolated MongoDB test databases or mocks for tests.

Known prefix pattern from the 2026-07-12 planning session:

```text
unified_data       -> 03_data_ud_*
task_center        -> 10_infra_tc_*
stock framework    -> 08_research_stock_*
```

## Internal-first 与 Shared Mongo 基线（2026-07-14 Pascal 确认）

类级决策落到 Unified Data × Task Center 的 RFC-03-007 / SPEC-03-007 / DESIGN-03-007 + RFC-10-009 / SPEC-10-009 / DESIGN-10-009 三套文档时，必须额外覆盖以下约束：

1. **物理库边界**：相关模块共用同一份 TA-CN MongoDB / `tradingagents` 物理库；写入仍按模块前缀（`03_data_ud_*` / `10_infra_tc_*`）隔离；禁止跨模块回写既有主集合。
2. **internal-first 权威读路径**：读取顺序固定为“TA-CN 既有内部数据 → Unified Data 物化集合（`03_data_ud_*`）→ 外部 Provider”；legacy / SQLite 不得作为运行时 fallback。
3. **三层语义分离**：业务资产、可追溯物化数据集、短 TTL query cache 必须分别定义，禁止把物化 == 缓存。
4. **Phase 依赖**：Task Center 的最小契约（Task/Job/Execution + 幂等 + 重试 + 审计）必须在 Unified Data 物化写入之前可用；DSA adapter / `StockDaily` 从 roadmap 移除。

> 上述专题仅示范如何追踪受影响的契约，不按决策条数派卡。按本文一致性检查定位遗漏或失真；旧例不授权修改模板或跨项目规则。

## Replacement Chain Gate: Late Document Fixes Must Gate Only Future Work

When a late semantic correction (for example, an error-contract change) must be applied before continuing a pipeline:

1. Inspect the relevant Kanban cards' **current statuses and parent links** before adding dependencies.
2. A parent link added after a child is already `done` is **not retroactive**: it cannot force that completed Validate (or legacy Review/Verify) to re-run against the revised documents.
3. Bind the required independent verdict to the revised bytes, not to a new card number. Reuse a suitable held review when its old evidence can be preserved; create only a missing or demonstrably unusable review node. Keep a planning-stage Design Gate separate from the original final Validate — a document decision cannot sign off unexecuted tests.
4. Distinguish a permanently invalid chain from a valid Design or Implement temporarily blocked on an upstream decision. Replace only the former; for the latter, preserve its saved work, original card and still-valid final Validate. For an explicitly approved, bounded amendment to an already-established three-layer contract, use one scoped Principal correction covering the affected layers and the required independent contract Gate; do not restart the original RFC/SPEC → Design sequence merely to resynchronize an allowlist or artifact closure. Keep initial Full stages separate, and use the upstream semantic-review route when the amendment actually changes business or risk policy. Do not recreate an existing correction/audit graph on a completion notification.
5. Record one delta on the original card with `kanban_comment`: controlling clause and consumer `file:line`, exact approved change, retained obligations, reusable evidence and frozen dependencies. Distinguish an evidence gap from a confirmed product defect. For a test-only exception, match the assent to the immediately preceding proposal: list **writable test paths and fixtures → permitted build targets → permitted executions and inputs → independent checks** separately. A design's source references are not a write allowlist, and permission to rebuild a test target does not authorize release artifacts. Reconcile only clauses that actually conflict; do not add a document round to record an approval already anticipated by the contract. If a required observation would touch a forbidden file, mark that assertion unproven and identify the smallest missing observation. Continue other authorized, demonstrably independent cases unless a wider stop applies; never sign off the missing case.
6. When independent review is required, connect correction → Gate → held original card, preserving its existing parents and final Validate child. If orchestrator inspection must precede review, hold the Gate until the corrected candidate is checked. After `kanban_link`, use `kanban_show` on the child: verify the new parent ID, retained parents, non-dispatchable status and absence of a live run. A `gated:false` response can accompany a successfully added edge on an already parked card; check the stored graph instead of relinking or unblocking to test it.
7. After the independent audit passes, read its actual verdict, open findings, candidate hashes and current task graph; verify the exact files still match. Before unblocking the original Design or Implement, update its continuation instructions with the new authoritative versions/hashes, retained allowlist, reusable work, and precisely superseded old instructions. Carry approved representation/layout or create-once artifact changes into the live instructions, while retaining stops for unapproved business or risk policy; stale frozen-file or old-release instructions can otherwise recreate the resolved blocker. Read back the body/comment, parents and resulting status; ready is not running.
8. Carry an approved scope through the remaining authorized stages without asking Pascal to reconfirm each handoff. On a completion notice, inspect the exact result, current dependencies and active run before acting; resume only the verified missing step on the original chain. If a new decision is necessary, consolidate the unresolved scope changes into one request. Lead progress reports with the furthest verified stage and whether the target tests actually ran. Distinguish document review, implementation, independent acceptance and production authorization.

### Minimal Gate Checklist

- The next affected task depends on the required review of the corrected candidate, not merely on the author finishing.
- No correction waits on the blocked task it is meant to release.
- Only superseded instructions or genuinely replaced nodes are retired; the original final acceptance obligation and applicable evidence remain attached.

## Project-wide Engineering Standard Change Gate

When a user changes a project-wide engineering standard during an active pipeline—such as a file-size limit, lint threshold, naming convention, or supported runtime—the decision must not be treated as a one-off task-body override.

1. **Update the canonical rule first.** Identify the canonical project source (for example `CLAUDE.md`) and search all in-scope RFC/SPEC/Design documents for direct occurrences of the old threshold or rule. Synchronize only direct contractual references; do not rewrite third-party directories, historical blog posts, or unrelated numeric text.
2. **Separate the new global rule from a legacy-file exception.** Put the new general threshold in the canonical rule. If an existing file already exceeds it and the user permits current work to continue, record a bounded exception in the closest feature Design: affected file, current scope, non-transferability to other files/features, and the condition requiring a future split/redesign. A one-file exception must never silently become a blanket policy.
3. **Do not rewrite historical blocked cards.** Preserve the original blocked Validate (or legacy Verify/Review) task as audit evidence. Create a replacement independent Validate task whose body explicitly cites the synchronized rule and exception; do not split acceptance back into default Verify → Review stages.
4. **Gate verification on document completion.** Do not resume testing while old acceptance text conflicts with the new rule. Once documentation is synchronized, require a fresh independent RED/GREEN and regression run; developer self-reported results remain non-independent evidence.
5. **Keep scope discipline.** Do not force an unplanned large refactor merely to make an already oversized legacy file conform immediately. If a split is needed, create RFC/SPEC/Design for it unless the user explicitly authorizes the refactor.

### Minimal Audit Checklist

- Canonical rule updated.
- All in-scope direct contract references updated or explicitly retained as historical context.
- Any exception has file, scope, expiry/revisit condition, and non-transferability stated.
- Old blocked card is preserved; replacement independent Validate uses real returned Kanban IDs.
- Replacement Validate has no ambiguous old threshold in its acceptance criteria.

## Worker-Crash Replacement Gate for Document Verification

文档 worker 中断先按[预算恢复](../worker-budget-recovery/SKILL.md#current-rules)核实证据。以下仅针对独立 Validate（或旧 Verify）崩溃或耗尽重试且无产物、无裁定的情形：这不是文档 PASS/FAIL，不能放行。

1. Inspect the failed Kanban task attempts. Distinguish a documented contract failure from bare process metadata such as `exit 1` with no captured stderr or report.
2. Preserve the failed task as audit evidence. Add an orchestrator comment that no validation result was produced; do not relabel the crash as PASS/FAIL or blindly reopen the same retry loop.
3. 无新条件不重派。条件改变后优先续原卡，只补缺项；确实不可续才替换该节点。替代独验挂最近已完成且适用的规划 parent（通常为 Principal 文档卡），不挂 blocked/crashed 验收卡。
4. Carry forward the frozen acceptance criteria and require path-scoped `git status --untracked-files=all`, `git diff --name-status`, `git diff --check`, plus exact semantic searches. In a shared worktree, attribute scope only within the allowlist rather than treating unrelated global dirtiness as a breach.
5. Preserve independence from the documentation author; new Validate defaults to `yquantreviewer`. Legacy recovery may use a different specialist profile when appropriate (for example Reviewer after Tester retry exhaustion). A replacement Validate may close a documentation-only gate only after it actually runs the evidence checks.
6. Report the failed attempt and missing verdict separately from the current state read back from Kanban. Say replacement review is pending only if a replacement actually exists and is pending; never rewrite the failed run.

### Model Override Integrity (Kanban Runtime Field Is Authoritative)

When a replacement task requires a specific model/provider to restore independence or bypass an exhausted fallback chain:

1. Check the installed `kanban_create` schema and supply the authorized override as separate `provider=...` and `model=...` strings. Prose does not configure routing.
2. Read back both override values with `kanban_show` before dispatch. If absent or mismatched, stop and reconcile the existing card rather than spawning duplicates.
3. Distinguish requested routing from the model actually served: check the bound worker session for provider/model and fallback transitions; report unknown if no execution evidence is available.
4. If availability remains uncertain, use existing runtime evidence first. Only perform a minimal provider probe within explicit network and cost authorization; a probe does not establish what served the task.
5. Do not change profile config, credential pools, fallbacks, or authentication as a workaround without the user’s explicit approval; those are profile-level operational changes. Prefer a per-task model override when already-authorized credentials work.

## Implementation Order Heuristic

For a stack where stock analysis depends on data and task orchestration:

1. Data layer Phase 0 skeleton and core abstractions.
2. Data layer read-only adapters / canonical service.
3. Task center core entities and state machine.
4. Task center MongoDB backend.
5. Stock framework skeleton and entities.
6. Stock profile/model MVP.

Reason: stock framework consumes canonical data; task center schedules work but does not replace the data service. Implementing stock too early creates mocks and later rework.

## References

- `references/mongodb-first-doc-sync-2026-07-12.md` — session-specific details and exact SOP from the 9-document review / MongoDB-first synchronization case.
- `references/internal-first-shared-mongo-2026-07-14.md` — shared TA-CN Mongo + internal-first + Task Center 前置最小化的回检 SOP（comments、决议登记、文档一致性检索清单）。
- `references/cross-doc-residual-gate.md` — classify residuals and resume a partial document edit without rewriting verified sections.
- `references/phase3-contract-gate-pattern.md` — Historical contract-dispute SOP: freeze REVISE, require Principal adjudication, and retain the three-layer status-reporting rule; its old Implement → Verify → Review chain is legacy only. New work uses Implement → independent Validate → orchestrator Closeout.


