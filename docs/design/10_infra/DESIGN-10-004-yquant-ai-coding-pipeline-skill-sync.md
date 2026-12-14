# DESIGN-10-004: YQuant AI Coding Pipeline Full/Light 详细设计

## 元数据

| 项 | 值 |
|---|---|
| 状态 | Accepted |
| 作者 | YQuant-Codex-Principal |
| 创建日期 | 2026-06-29 |
| 最后更新 | 2026-12-14 |
| 版本号 | V1.5 |
| 来源 RFC | [RFC-10-004 V1.5 §0](../../rfc/10_infra/RFC-10-004-yquant-ai-coding-pipeline-skill-sync.md) |
| 来源 SPEC | [SPEC-10-004 V1.5 §0](../../spec/10_infra/SPEC-10-004-yquant-ai-coding-pipeline-skill-sync.md) |
| 目标模块 | 10_infra / Hermes Kanban Pipeline |
| 关联 Design | 无；原位修订，§0.5 与 §§1–7 仅存史 |

## 0. V1.5 现行增量设计

只修会改变执行结果的规则。以下为项目工作树的静态比对与后续实施边界，不是技能已更新或已放行的声明。路径相对 `skills/infra/`，行号仅定位修前证据。仅适用于后续新任务；旧卡、作者、依赖和失败证据不自动迁移或改判。

### 0.1 正常路径：先减范围，再定实现（V-A-001–005、012–014）

[主技能](../../../skills/infra/ai-coding-pipeline/SKILL.md) `ai-coding-pipeline/SKILL.md` 是正常编排唯一维护处。开头的 Full/Light、Quick 退役与再分流、三文件两阶段、独立 reviewer（含测试专项）、Kanban 单一状态源均已正确。保留原图、预算、阶段结束的主控文件核验及命令边界，不再复制任务图。

- 将主技能现有的共享规则范围判断（220 起）前移至 Intake：在原需求或 body 说清目标、必要项、非目标、完成条件。去掉某项仍能安全满足用户要求和有效契约，就不做。先复用、局部修改或扩展；确须新增抽象才解释原办法为何不足。小型本地写入（210–218、部署段）只保留一处判据，保留立即读回、结果不明即停及敏感动作授权。
- [P-27](../../../skills/infra/ai-coding-pipeline/SKILL.md#real-parent-ids) 已区分建卡与执行。`ai-coding-pipeline/references/pipeline.md:121` 的 Intake 内建完与之冲突，改引 P-27；阶段表是依赖关系，不是创建时点。普通依赖可取真实返回 ID 预建、读回 parents、防重；明确须先核 T1 或先过独立 Gate 的，放行前不创建受限阶段，不能先建再让 worker 自停。`hermes-kanban-orchestration.md:91–93` 已给出例外，不重写。
- `ai-coding-pipeline/references/spec-from-rfc.md:12,57,100` 将代码归给 Design、要求固定表格和补全内部调用；`ai-coding-pipeline/references/agent-handoff.md:84` 的“发明方案”未分内外。收窄为 RFC 讲取舍，SPEC 固定可验行为，Design 引用基线、给缺口及最小验证；保留决策追溯、公开接口、兼容与反例方法，表格仅为表达选项。授权路径内未冻结的函数组织等由开发者决定；只有需改契约、范围、显式冻结或授权才退回，不越界、不削弱断言。`document-layers.md` 已有分层，不另写手册。

### 0.2 规划方法按需用，不增加阶段（V-A-013、015）

- **事实归基线。** [design-baseline-reconciliation](../../../skills/infra/design-baseline-reconciliation/SKILL.md) §2–3a 已区分已验证、已有但缺证、测试不足、实现缺口与外部/生产缺口。沿入口追至实际消费者：已满足项移出待办；缺证先补证，不重写；真缺口才给路径、缺失行为与能区分错误实现的测试。保留其兼容追链和基线漂移案例，只引用，不派改写。
- **变更影响归 `pipeline-doc-consistency/SKILL.md`。** 主技能阶段决策同步（335–378、P-6）既按失真判断又说任何决定都回补；一致性技能 62–66、377 又将多文档、决策条数变成派卡条件。主技能只保留何时暂停/续接，引用一致性方法：仅修会失真或遗漏的有效层，检查互引、历史与现行同词异义；未改变契约的细节留在下一阶段，管理性指针不触发语义重审。保留明确适用的 T1 只读先核与批准要求，复用 `references/t1-rfc-spec-release-gate.md` 的检查；旧专题复盘只取方法。中断与重派段（141、418 起）转引恢复规则，不按故障名称另定替代链。
- **按需 Design Gate 归 `design-gate-audit/SKILL.md`。** 把 69 的“用户要求最小才查”改为审计时都问：是否必要、现有路径与权限能否实现、哪种错误会被验收抓住？保留 157–175 的计划工作与真实缺陷区分、可达性和副作用检查。31、190、214–223 的一律另卡、固定分审再汇总，与 `references/design-gate-checklist.md:130–135` 的原卡优先不一致；改引恢复规则。`design-gate-audit/references/review-budget-recovery.md` 只保留分面取证方法，不固定拆卡数。`design-gate-audit/references/production-activation-transition.md:7–11` 将旧双阶段父链换为现行独验引用，保留原生产专项的授权、隔离和停止条件，不外推到普通本地写入。

### 0.3 独验与恢复的分界（V-A-006–010、015–016）

**实现验收归[统一 Validate](../../../skills/infra/ai-coding-pipeline/SKILL.md#unified-validate)。** 在此补明：核实际作者而非卡号；对必要项查遗漏，对实际差异查无依据扩张。无需改变交付即可达标的是建议，不阻塞；必需项未验、真实未闭 blocker/major/minor 或契约冲突不得 PASS，不能用摘要覆盖反例。`pipeline.md:97` 只引此判据，不另定“无阻塞缺陷”。实现缺陷回 Implement 最小修复；对修后候选重新独立裁定，既有证据按原适用条件复用，补验受影响部分，旧 PASS 不转移。规划审查、作者自测、主控核对均不替代它。

**中断不等于失败。** [worker-budget-recovery](../../../skills/infra/worker-budget-recovery/SKILL.md#current-rules) `worker-budget-recovery/SKILL.md` 维护中断分诊：以真实 run、在写者、实物、原生回执和剩余缺口为准。只缺登记就补登记；缺验证只续缺项；无新条件不重派或定时解锁。保留候选抽查和有界续批方法，收窄 56 的主控默认复跑。主技能 P-27b/28/30/31 与 Gate 的强制重建配方只作案例，转引此处；无有效裁定不放行。

**确认缺陷才进入修复。** [yquant-kanban-repair-orchestration](../../../skills/infra/yquant-kanban-repair-orchestration/SKILL.md#current-rules) `yquant-kanban-repair-orchestration/SKILL.md` 维护失败证据保全、差量修复、原图能否续用和重派条件。把 350 与一致性技能 94 的同一规则合在这里：同一公开契约连续两轮窄修未闭，第三次前先汇总未闭项、共同根因与最小选项，与用户重新对齐，未确认不派修；不是按超时次数计。两恢复入口的“tester 非默认”、重复归档与拒绝规则改引主技能：tester 已退役，测试专项也归独立 reviewer；旧失败不清零。超时取证转预算入口，拒绝一律回[动作级规则](../../../skills/infra/ai-coding-pipeline/SKILL.md#action-scoped-refusal)，不得借恢复代做。

修复技能 38、232、446、448 起及 779 仍把旧图当操作指引。保留旧名、路径、锚点与案例证据，旧派发指令改为历史说明和现行入口；不整篇搬迁。以下均在 `yquant-kanban-repair-orchestration/references/`，只处理可独立读成新派工命令的段落：

- `replacement-verification-chain.md`、`over-engineered-contract-replacement.md`、`shared-dir-late-completion-and-scope-reconciliation.md`、`real-platform-acceptance-triage.md`：去掉新派 tester 或串行双验，预建回引 P-27；保留原反例、最小信号、范围归属与真实输入核验。
- `fixed-command-micro-verify.md`、`goal-mode-terminal-failure-recovery.md`、`timeout-candidate-reconciliation.md`：不把固定命令数、另建交接或 tester 复跑当恢复条件，保留候选校准、未跟踪文件及过程证据限制。
- `auto-decomposition-contamination.md`、`shared-dir-baseline-loss-and-worker-stop.md`：保留污染隔离、可信基线与依赖检查，替代链不强拆 RFC 与 SPEC 为两卡、不重启 Verify→Review。

### 0.4 交付与反例（V-A-011、SPEC §0.1）

主控核实三文档后，获授权的 `yquantprincipal` 仅改 `ai-coding-pipeline/SKILL.md`（主技能 408）。`yquantdeveloper` 的路径上限为 §0.1 的 pipeline、spec-from-rfc、agent-handoff 三份引用，§0.2 的一致性与 Gate 两份 SKILL.md、Gate 的预算与生产两份引用，以及 §0.3 的两份恢复 SKILL.md 和末尾列出的直接引用。仅改仍冲突或重复的段落，不要求改满。保留各技能 frontmatter name 与原检索入口，只合并适用条件和结论相同的规则。

按各自开工前像核差量，尤其保留已有基线、一致性及其 MongoDB-first、Phase 3 引用修改和 EOF 残余；若同段漂移先核归属。范围外冲突只报主控；不碰模板、角色、profile、缓存、平台、业务或其他项目。回退须获准且只反向撤本次差量，不清共享树。

两部分汇合后，由未参与任一部分写作的 `yquantreviewer` 对最终整体做一次统一 Validate（60m/1）。从主入口与旧名分别追至同一裁定，核三层互引、直接引用和有效条款，区分旧史与现行指令；对授权路径做 diff/status、`git diff --check`，按 Kanban 原规则记录 HEAD＋工作树清单或 hash、命令/exit、行为证据及缺口。以 SPEC §0.1 反例走查：参数写错应在原卡修、定向复验再独验，不生平台或新 Gate；交易配置常量无批准仍停，修后真实 minor 即使旧版全绿也退回。再核普通预建与先核后建、只缺登记与缺实测两对分支。沿用全部冻结与生产授权、阶段完成和受阻规则；不以改动数量验收，不以静态检查声称 worker 或业务 E2E。

### 0.5 V1.4 结构收敛事实记录

<!-- V1.4 FACTS BEGIN -->
本节为 2026-11-14（Asia/Shanghai，UTC+08:00）的结构收敛事实记录，不改变 V1.3 已批准契约；原 §0 语义及三文档历史 details 不重写，不构成独立 Validate 通过声明。

八块历史正文按来源标题定位、原字节迁入 `skills/infra/ai-coding-pipeline/references/history/`：
- [deployment-routing-2026-08-19.md](../../../skills/infra/ai-coding-pipeline/references/history/deployment-routing-2026-08-19.md)：SKILL 部署分流 details。
- [quick-flow-v1.2-rules.md](../../../skills/infra/ai-coding-pipeline/references/history/quick-flow-v1.2-rules.md)：SKILL Quick 编排标题及 V1.2 details。
- [orchestrator-push-sop-2026-06-07.md](../../../skills/infra/ai-coding-pipeline/references/history/orchestrator-push-sop-2026-06-07.md)：SKILL 主动推进 details。
- [quick-flow-p12-breakchain.md](../../../skills/infra/ai-coding-pipeline/references/history/quick-flow-p12-breakchain.md)：SKILL P-12 整节，止于 P-27 前。
- [p5-incident-sop.md](../../../skills/infra/ai-coding-pipeline/references/history/p5-incident-sop.md)：SKILL P-5 历史 details。
- [p27-placeholder-parent.md](../../../skills/infra/ai-coding-pipeline/references/history/p27-placeholder-parent.md)：SKILL P-27 历史 details，保留现行 P-27。
- [quick-flow-5stage-2026-06-29.md](../../../skills/infra/ai-coding-pipeline/references/history/quick-flow-5stage-2026-06-29.md)：SKILL Quick 五阶段历史整节，止于参考资料前。
- [pipeline-quick-flow-legacy.md](../../../skills/infra/ai-coding-pipeline/references/history/pipeline-quick-flow-legacy.md)：references/pipeline.md 的 Quick 历史整节，止于路由规则前。

每块原位置仅留简短历史指针；history 统一退役头说明非当前入口/强制规则、无新任务必读要求，现行链接为 ../../SKILL.md。原块内相对链接和历史章节号只按来源上下文解释，不作为现行链接或指令。

实际 SKILL.md 为 749 行（开工基线 1190 行，目标 ≤750 行），references/pipeline.md 为 126 行；压缩空行布局但不删除事实。对齐范围仅为 canonical SKILL 的实现类 worker/Full-Light 编号解释、现行授权引用和旧链措辞，以及 design-gate-audit、pipeline-doc-consistency 的实现后独立 Validate 口径；规划阶段 Design Gate Review 不改名，不新增 Activation 或其他 mandatory 卡。

Full/Light、reviewer 独立 Validate、tester 仅旧链/必要专项、Full 三文件与 RFC/SPEC→Design 两阶段、Kanban 唯一状态源及安全授权/拒绝即停边界均不变。README 与运行记忆由主控另行同步，不计为本实施卡成果；不迁移旧任务、不改运行配置/模型/认证/调度、业务或模板。

本轮若再发现同契约同类残留，先汇总 [closure ledger](../../../data/reports/2026-11-14-ai-coding-pipeline-optimization/closure-ledger.md) 向用户重锚，不擅开 V1.5 窄修；这只约束本轮同契约收敛，不是所有未来工程的永久禁令。
<!-- V1.4 FACTS END -->

<details>
<summary>历史正文 V1.1–V1.2（§§1–7 全部退役，非当前指令）</summary>

以下原编号、Quick 事实与模板保留；其中 Quick/Q-LINK、自审代 Review、旧角色链、运行态 cache/记忆写入及绕行命令形状均已退役。不得执行历史配方或将其作为新任务授权；旧卡继续原契约，不自动迁移。

## 1. 设计摘要

本设计将 RFC-10-004 §12（Quick Flow 流程模式）与 SPEC-10-004 §13（Quick Flow 可执行契约）落为可执行的实现设计。核心目标：

1. 定义 Quick Flow 在 Intake 阶段一次性预创建 4 个 Kanban task 的精确时序、依赖和 body 模板。
2. 设计 Closeout 自审清单（≥11 项），替代完整流程的 Reviewer 角色。
3. 标注 orchestrator 侧改动点：SKILL.md、references/pipeline.md、MEMORY.md 的具体落点。
4. 标注 P-1~P-11 pitfalls 在 Quick Flow 中的适用性矩阵。

Quick Flow 的核心取舍：去掉独立的 Design task（合并到 T1）和 Review task（以自审替代），保留三层文档独立性和 Verify 客观屏障。预期节省 2 个 Kanban task，总耗时减少约 25-35%。

## 2. 现状分析

### 2.1 相关目录与文件

| 路径 | 角色 | Quick Flow 行为 |
|---|---|---|
| `docs/rfc/10_infra/RFC-10-004-...md` | 需求与决策源 | 已含 §12 Quick Flow；只读 |
| `docs/spec/10_infra/SPEC-10-004-...md` | 可执行契约源 | 已含 §13 Quick Flow；只读 |
| `docs/design/10_infra/DESIGN-10-004-...md` | **本 Design** | 新增 |
| `skills/infra/ai-coding-pipeline/SKILL.md` | 流水线主实现 | T2 阶段修改：增加 Quick Flow 章节 |
| `skills/infra/ai-coding-pipeline/references/pipeline.md` | 阶段门禁参考 | T2 阶段修改：增加 Quick Flow 章节 |
| `~/.hermes/profiles/yquant/memories/MEMORY.md` | orchestrator 决策规则 | T2 阶段修改：增加 Quick Flow 触发决策规则 |
| `skills/infra/ai-coding-pipeline/references/document-layers.md` | 三层文档职责 | 只读，Quick Flow 不改变三层定义 |
| `skills/infra/ai-coding-pipeline/references/agent-handoff.md` | 角色交接内容 | 只读，Quick Flow 不改变角色交接 |

### 2.2 现有完整流程 vs Quick Flow

| 维度 | 完整流程 | Quick Flow |
|---|---|---|
| Kanban task 数 | 6 | 4 |
| RFC/SPEC/Design 分几个 task | 2（T1 RFC/SPEC + T2 Design） | 1（T1 合并产出三份文档） |
| Review 阶段 | 独立 Reviewer task | 无（Closeout 自审替代） |
| 总阶段数 | 7（含 Intake/Closeout） | 5（含 Intake/Closeout） |
| orchestrator 参与 | Intake + Closeout | Intake + Closeout（自审） |

### 2.3 约束与兼容性

- Quick Flow 必须与完整流程共享相同的 profile assignee 路由，不新增 profile。
- P-1~P-11 pitfalls 中的修复策略在 Quick Flow 中继续适用（详见 §3.7 兼容性矩阵）。
- Quick Flow 的 T1 body 必须显式声明流程模式，以避免 worker 误用完整流程的 task body 结构。
- 三层文档的命名规则、目录结构与章节模板与完整流程完全一致。

## 3. 方案设计

### 3.1 流程时序图

```
orchestrator Intake
    │
    │  判定触发 Quick Flow（RFC-10-004 §12.3-§12.4）
    │  t=0 → Intake: kanban_create T1/T2/T3/T4 (4 张全链)
    │
    │    T1: status=ready, parents=[]
    │    T2: status=todo,  parents=[T1]
    │    T3: status=todo,  parents=[T1,T2]（最低 [T2]）
    │    T4: status=todo,  parents=[T1,T2,T3]（最低 [T3]）
    │
    │  后续衔接交给 Kanban DB 状态机：task_links + recompute_ready + dispatch_once
    ▼
┌─────────────────────────────────────────────┐
│ T1: RFC/SPEC/Design (yquantprincipal)        │
│                                              │
│ 输入：user goal + scope + constraints        │
│ 产出：                                      │
│   docs/rfc/{mod}/RFC-{NN}-{XXX}-{name}.md   │
│   docs/spec/{mod}/SPEC-{NN}-{XXX}-{name}.md │
│   docs/design/{mod}/DESIGN-{NN}-{XXX}-{name}.md │
│                                              │
│ 门禁：orchestrator 校验三份文档存在 +        │
│       引用关系正确 + 章节结构完整             │
└─────────────┬───────────────────────────────┘
              │ T1 done → recompute_ready promotes T2
              ▼
┌─────────────────────────────────────────────┐
│ T2: Implement (yquantdeveloper)              │
│                                              │
│ 输入：SPEC + Design + 实现约束               │
│ 产出：代码变更 + 测试                        │
│                                              │
│ 门禁：代码编译/语法通过 + 测试通过           │
└─────────────┬───────────────────────────────┘
              │ T2 done → recompute_ready promotes T3
              ▼
┌─────────────────────────────────────────────┐
│ T3: Verify (yquanttester)                    │
│                                              │
│ 输入：SPEC + 代码变更                        │
│ 产出：测试报告 + 端到端 smoke test 结果      │
│                                              │
│ 门禁：所有验收标准通过                       │
└─────────────┬───────────────────────────────┘
              │ T3 done → recompute_ready promotes T4
              ▼
┌─────────────────────────────────────────────┐
│ T4: Closeout (orchestrator)                  │
│                                              │
│ 输入：所有前期产出                           │
│ 产出：Closeout 自审报告 + 变更总结           │
│                                              │
│ 门禁：自审清单 ≥11 项全部通过                │
└─────────────────────────────────────────────┘
```

设计决策：T2/T3/T4 必须在 t=0 就存在于 Kanban DB 中，以 `todo` + parent links 表示不可运行状态。禁止把“创建下一阶段 task”作为 T1/T2/T3 完成通知的回调动作；通知只能用于汇报和人工观察，不承担状态机职责。

本时序图落实 RFC-10-004 §12.6 的任务链创建时机，并细化 SPEC-10-004 §13.1 / §13.10 的衔接机制契约。

### 3.2 T1 Task Body 模板

```markdown
## 任务目标

本任务走 **Quick Flow**（5 阶段：Intake → RFC/SPEC/Design → Implement → Verify → Closeout）。

[用户目标描述]

## Quick Flow 流程声明

- 流程模式：Quick Flow（5 阶段，去掉独立 Review）
- T1 产出：RFC + SPEC + Design 三份独立文档（本 task）
- 后续阶段：T2 Implement → T3 Verify → T4 Closeout
- 衔接机制：Intake 阶段已一次性预创建 T2/T3/T4；本 task 完成后由 Kanban DB 自动 promote 后续阶段
- 预创建 task id：T2=[task_id]，T3=[task_id]，T4=[task_id]
- 禁止事项：不得要求 orchestrator 在 T1 done 后临时创建 T2

## 允许修改的文件

- [精确路径 1]
- [精确路径 2]

## 禁止修改的文件

- [精确路径 1]
- [精确路径 2]
- 3 个文档模板（RFC-00-000 / SPEC-00-000 / DESIGN-00-000）
- ai-coding-pipeline SKILL.md（T2 阶段修改）
- 其他项目（yinglong 等）的同号文档

## 交付物

- 修改后的 `docs/rfc/{module}/RFC-{NN}-{XXX}-{name}.md`
- 修改后的 `docs/spec/{module}/SPEC-{NN}-{XXX}-{name}.md`
- 新建的 `docs/design/{module}/DESIGN-{NN}-{XXX}-{name}.md`

## 项目约定

- 目标项目绝对路径：/home/pascal/workspace/yquant-investment
- 禁止修改：/home/pascal/workspace/yq-yinglong
- 文档命名：{TYPE}-{NN}-{XXX}-{short-name}.md
- 模块编号：{XX} = 对应模块数字编号
- [数据库/隐私/凭据等工件约定]
- 命令形状约定（`-q` worker 必读）：无人值守下 `execute_code` 工具会被审批层直接 deny，需要 Python 时改用 `terminal` + `python3 -c` 或 heredoc；`/tmp` 临时目录清理用 `python3 -c "import shutil; shutil.rmtree('/tmp/xxx', ignore_errors=True)"`（**路径必须加引号**，否则 `SyntaxError`）；`rm -rf`、`git reset --hard`、`systemctl restart`、`hermes gateway restart` 在无人值守下一律会被拦截且不等待审批，禁止写进任务步骤。

## 验收标准

### RFC
- [ ] 章节结构完整（元数据/执行摘要/背景/目标/设计/风险/验收/参考资料等）
- [ ] Quick Flow 扩展章节（若适用）

### SPEC
- [ ] 章节结构完整（元数据/需求摘要/范围/功能规格/数据契约/配置/测试/验收等）
- [ ] Quick Flow 可执行契约（若适用）

### Design
- [ ] 章节结构完整（元数据/设计摘要/现状/方案/实现计划/测试/风险/交接等）
- [ ] Closeout 自审清单 ≥ 11 项（若为 Quick Flow 场景）

## 输出语言

中文
```

### 3.3 T2 Task Body 模板

```markdown
## 任务目标

按 SPEC 与 Design 实现代码变更。本任务属于 Quick Flow（T2 Implement 阶段）。

## Quick Flow 预创建声明

- 本 task 已在 Intake 阶段预创建，parents=[T1]
- 本 task 由 T1 done 后 Kanban DB 自动 promote+spawn
- 禁止依赖 orchestrator 在 T1 done 后临时创建本 task

## 来源文档

- RFC：[完整路径]
- SPEC：[完整路径]
- Design：[完整路径]

## 允许修改的代码文件

- [精确路径 1]
- [精确路径 2]

## 禁止修改的代码文件

- [精确路径 1]
- [精确路径 2]
- 3 个文档模板（RFC-00-000 / SPEC-00-000 / DESIGN-00-000）
- 其他模块的无关代码
- 其他项目（yinglong 等）的文件

## 实现约束

来自 SPEC §11（若有）：
- [约束 1]
- [约束 2]

来自 Design §7（交接给实现者）：
- [必须遵守]
- [可自行判断]

命令形状约束（`-q` worker 必读）：无人值守下 `execute_code` 工具会被审批层直接 deny，需要 Python 时改用 `terminal` + `python3 -c` 或 heredoc；`/tmp` 临时目录清理用 `python3 -c "import shutil; shutil.rmtree('/tmp/xxx', ignore_errors=True)"`（**路径必须加引号**，否则 `SyntaxError`）；`rm -rf`、`git reset --hard`、`systemctl restart`、`hermes gateway restart` 在无人值守下一律会被拦截且不等待审批，禁止写进实现步骤。

## 验收标准

- [ ] 代码语法/编译通过
- [ ] 所有测试通过：[测试命令]
- [ ] 端到端 smoke test 通过：[具体步骤]
- [ ] 业务合理性 checklist：[具体 checklist]
- [ ] 未修改禁止清单中的文件
- [ ] 文件改动范围在 Design §3.1 预期内

## 输出语言

中文
```

### 3.4 T3 Task Body 模板

````markdown
## 任务目标

独立验证 T2 实现的正确性和一致性。本任务属于 Quick Flow（T3 Verify 阶段）。

## Quick Flow 预创建声明

- 本 task 已在 Intake 阶段预创建，parents=[T1,T2]（最低 parents=[T2]）
- 本 task 由 T2 done 后 Kanban DB 自动 promote+spawn
- 禁止依赖 orchestrator 在 T2 done 后临时创建本 task

## 来源文档

- SPEC：[完整路径]
- Design：[完整路径]

## 验收标准矩阵

| 编号 | 验收项 | 期望 | 实际 |
|---|---|---|---|
| Q-A-001 | ... | ... | 待验证 |
| Q-A-002 | ... | ... | 待验证 |

## 测试命令

```bash
# 单元测试
[命令]

# 集成测试
[命令]

# 端到端 smoke test
[命令]
```

命令形状约束（`-q` worker 必读）：无人值守下 `execute_code` 工具会被审批层直接 deny，需要 Python 时改用 `terminal` + `python3 -c` 或 heredoc；`/tmp` 临时目录清理用 `python3 -c "import shutil; shutil.rmtree('/tmp/xxx', ignore_errors=True)"`（**路径必须加引号**，否则 `SyntaxError`）；`rm -rf`、`git reset --hard`、`systemctl restart`、`hermes gateway restart` 在无人值守下一律会被拦截且不等待审批，禁止写进测试步骤。

## 端到端 smoke test 步骤

1. [步骤 1]
2. [步骤 2]
3. 数据合理性抽样检查：
   - 检查 [具体字段] 是否 [合理范围/条件]
   - 检查 [具体输出] 是否 [合理内容]

## 输出

- 测试报告（通过/失败 + 失败详情）
- 残余风险列表

## 输出语言

中文
````

### 3.5 T4 Closeout 自审清单

T4 Closeout 由 orchestrator 执行。由于 Quick Flow 无独立 Reviewer，orchestrator 必须逐项核查以下清单，每项标注 ✅ 通过 / ❌ 未通过。

| # | 检查项 | 检查方法 |
|---|---|---|
| 1 | Quick Flow T1-T4 在 Intake 阶段一次性预创建 | `kanban_show` / task thread / created_at 复核 |
| 2 | T2/T3/T4 parent links 存在且指向正确上游 | Kanban `parents` / `task_links` 复核 |
| 3 | SPEC 契约与实际实现一致 | 对比 SPEC §3/§4 与 git diff |
| 4 | 文件改动清单符合 Design §3.1 预期 | `git diff --stat` 对比 Design |
| 5 | 验收标准（RFC §9 + SPEC §10）全部通过 | T3 测试报告复核 |
| 6 | 风险应对（RFC §7）已验证或降级可接受 | 逐条复核 RFC §7 风险表 |
| 7 | 代码风格和项目约定遵守 | 抽查 2-3 个变更文件 |
| 8 | 测试覆盖满足 Design §5 要求 | T3 测试报告覆盖率核对 |
| 9 | 无遗漏的边缘情况或异常降级路径 | 抽样检查 edge case |
| 10 | 三方依赖无新增/升级，或已记录 | `git diff` 依赖文件 |
| 11 | 文档引用关系正确（RFC → SPEC → Design → 实现） | 交叉引用 grep |
| 12 | Git diff 范围在产品边界内，不包含无关改动 | `git diff --stat` + 人工复核 |
| 13 | worker 日志无异常（fallback、crash、timeout） | 检查 `~/.hermes/profiles/*/logs/agent.log` |
| 14 | 未修改禁止清单中的文件 | `git diff --name-only` 交叉检查 |
| 15 | 未修改文档模板 | `git diff docs/*/00_*template*` |

若 #1-#15 全部 ✅ → closeout 完成。若发现 Major/High 问题 → 退回 T2，不 closeout。Minor 问题 → orchestrator 直接修，closeout 记录。若 #1/#2 未通过但本次运行已通过人工补救完成，允许 closeout，但必须记录为流程缺陷并禁止作为标准 Quick Flow 样例复用。

### 3.6 Orchestrator 改动点

#### 3.6.1 `skills/infra/ai-coding-pipeline/SKILL.md`

在现有"触发入口"章节后新增"Quick Flow 触发入口"子章节：

- 显式触发词："走 Quick Flow"、"按快捷流程"、"5 阶段快速"。
- 自动触发规则：中风险 + 明确需求 + 改动范围 3-8 文件 + 非核心数据/风控。
- Quick Flow Kanban 创建规则：Intake 阶段一次性创建 4 task 依赖链（RFC/SPEC/Design 合并为 1 task），T1 ready，T2/T3/T4 todo，后续由 dispatcher 自动 promote+spawn。
- Closeout 自审清单引用：指向 DESIGN-10-004 §3.5。

##### Intake 阶段一次性创建 4 task

orchestrator 在判定 Quick Flow 后必须在同一个 Intake 动作中创建：

1. T1 RFC/SPEC/Design：`assignee=yquantprincipal`，无 parents，立即可运行。
2. T2 Implement：`assignee=yquantdeveloper`，`parents=[T1]`。
3. T3 Verify：`assignee=yquanttester`，`parents=[T1,T2]`（最低 `[T2]`）。
4. T4 Closeout：`assignee=<orchestrator>`，`parents=[T1,T2,T3]`（最低 `[T3]`）。

T1 body 必须写入 T2/T3/T4 task id；T2/T3/T4 body 必须声明自己是 Intake 预创建 task。禁止等待 T1/T2/T3 done 通知后再创建下一张 task。

不修改章节：
- 完整流程和轻量流程的定义保持不变。
- 角色路由、assignee profile 映射不变。
- P-1~P-11 pitfalls 章节不变（新增 Quick Flow 适用性标注即可）。

#### 3.6.2 `skills/infra/ai-coding-pipeline/references/pipeline.md`

新增"Quick Flow 阶段门禁"章节：

- T1 门禁：RFC/SPEC/Design 三份文档存在 + 引用关系正确 + 章节结构完整（orchestrator 校验）。
- T2 门禁：代码编译/语法通过 + 测试通过（developer 自检 + tester 验证）。
- T3 门禁：验收标准全部通过 + 端到端 smoke test 通过（tester 报告）。
- T4 门禁：自审清单 ≥11 项全部通过（orchestrator 执行）。

#### 3.6.3 `~/.hermes/profiles/yquant/memories/MEMORY.md`

新增 Quick Flow 触发决策规则记忆项：

```markdown
## Quick Flow 决策规则

- Quick Flow 适用场景：中风险、明确需求、3-8 文件改动、单模块、非核心交易/风控。
- Quick Flow 显式触发词：走 Quick Flow、按快捷流程、5 阶段快速。
- 4 task 链：T1(yquantprincipal) → T2(yquantdeveloper) → T3(yquanttester) → T4(orchestrator)。
- Closeout 必须执行自审清单（DESIGN-10-004 §3.5，≥11 项）。
- 禁止 Quick Flow 场景：MongoDB 写入、交易/风控逻辑、外部消息发送、跨 2+ 模块架构变更。
- Quick Flow 中途发现风险低估 → 可升级为完整流程。
```

### 3.7 P-1~P-11 Pitfalls 兼容性矩阵

| Pitfall | 描述 | Quick Flow 适用？ | 备注 |
|---|---|---|---|
| P-1 | Skill name collision 导致 worker crash | ✅ 完全适用 | worker 启动机制不变 |
| P-2 | dispatcher 透明 fallback | ✅ 完全适用 | T1/T2/T3 均受影响 |
| P-3 | Kanban DB task id 不存在时不能 `parents=[]` | ✅ 完全适用 | 4 task 链依赖 kanban_create |
| P-4 | workspace_path 必须用共享项目目录 | ✅ 完全适用 | 所有 task 都需要 |
| P-5 | worker 完成后不要误 block | ✅ 完全适用 | T1/T2/T3 完成后直接 done |
| P-6 | T1 完成后用户决策变更 | ✅ 完全适用 | Quick Flow T1 是 RFC/SPEC/Design 合并 task |
| P-7 | 编排层越界改模板 | ✅ 完全适用 | orchestrator 禁止直接改模板 |
| P-8 | 跨项目复用前须发现约定 | ✅ 完全适用 | Intake 阶段执行 |
| P-9 | 中途变更骨架/命名规范 | ✅ 完全适用 | orchestrator 负责 comment + 兜底 |
| P-10 | 凭据/环境文件遮蔽 | ✅ 完全适用 | 涉及凭据的实现需真实 smoke test |
| P-11 | 端到端 smoke test 数据合理性 | ✅ 完全适用 | T3 Verify 必须抽查输出业务合理性 |
| P-12 | Quick Flow orchestrator 串行创建风险 | ✅ 已通过预创建消除 | Intake 一次性预创建 T1-T4，避免 watcher/session 断链 |

所有 P-1~P-12 在 Quick Flow 中继续适用，无例外。P-12 的核心含义是：Quick Flow 不得把“下一阶段 task 是否存在”依赖于 orchestrator 主 session、gateway watcher 或进程通知；这些组件只能影响可观测性，不能影响依赖链完整性。

### 3.8 与完整流程的降级/升级路径

#### 降级（完整流程 → Quick Flow）

不允许。完整流程已启动后不能降级为 Quick Flow（因为已经创建了多余的 Kanban task）。

#### 升级（Quick Flow → 完整流程）

在 T1/T2/T3 任意阶段，若 orchestrator 发现以下情况，可升级为完整流程：

- 实际风险超出 Quick Flow 边界（如发现需要修改核心交易逻辑）。
- 用户明确要求走完整流程。
- T3 Verify 发现需要独立 Reviewer 介入的问题。

升级操作：

1. 若 T1 已完成：补开 T_Design 独立 task（assignee=yquantprincipal），parents=[T1]。
2. 在 T3 之后追加 T_Review task（assignee=yquantreviewer），parents=[T3]。
3. 更新后续 task body 的流程模式声明。

## 4. 实现计划

- [ ] 1. 修改 `skills/infra/ai-coding-pipeline/SKILL.md`：新增 Quick Flow 触发入口、Kanban 创建规则、Closeout 自审清单引用（Design §3.6.1）。
- [ ] 2. 修改 `skills/infra/ai-coding-pipeline/references/pipeline.md`：新增 Quick Flow 阶段门禁（Design §3.6.2）。
- [ ] 3. 修改 `~/.hermes/profiles/yquant/memories/MEMORY.md`：新增 Quick Flow 决策规则记忆项（Design §3.6.3）。
- [ ] 4. 将 DESIGN-10-004 同步到 yquant 主 profile runtime cache（如适用）。
- [ ] 5. 运行 smoke 验证：创建一个 Quick Flow 测试 Kanban task，验证 4 task 链正常调度。

## 5. 测试策略

### 5.1 单元测试

N/A（无代码变更，仅文档和 skill 内容修改）。

### 5.2 集成测试

- 从 yquant 主 profile 加载 `yquant-ai-coding-pipeline` skill，确认 Quick Flow 章节可被 Hermes 正常解析。
- 验证 `kanban_create` 能创建 Quick Flow 4 task 链。

### 5.3 手工验证

- 阅读 RFC-10-004 §12、SPEC-10-004 §13、DESIGN-10-004，验证三层文档之间引用关系正确。
- 验证 Quick Flow 5 阶段定义在 3 份文档中完全一致。
- 验证 Closeout 自审清单 ≥ 11 项（实际 13 项）。

### 5.4 回归范围

- 完整流程和轻量流程的定义和行为不应改变。
- 现有 P-1~P-11 pitfalls 修复不受影响。
- 现有 Kanban task 链不受影响。

## 6. 风险、降级与回滚

| 风险 | 应对 | 降级/回滚 |
|---|---|---|
| Quick Flow 自审不充分导致质量问题 | 自审清单 ≥11 项（实际 13 项）强制覆盖 | 发现问题后补开 Review task |
| Quick Flow 误用于高风险场景 | Intake 触发条件硬性检查；升级路径明确 | 升级为完整流程（§3.7） |
| T1 合并产出三层文档质量下降 | SPEC §13.2 明确 T1 body 最低要求 + orchestrator T1 门禁 | 退回 T1 重做 |
| Closeout 自审被 orchestrator 跳过或敷衍 | SPEC §13.5 要求逐项核查并记录结果 | T4 门禁：自审清单未全部完成则不允许 closeout |
| orchestrator SKILL.md 修改引入新 bug | T2 实现后跑完整流程 smoke test | git revert SKILL.md |

## 7. 交接给实现者

### 7.1 必须遵守

- 只修改 `skills/infra/ai-coding-pipeline/SKILL.md`、`references/pipeline.md` 和 `~/.hermes/profiles/yquant/memories/MEMORY.md` 三个文件。
- Quick Flow 章节必须放在 SKILL.md 的"触发入口"章节后，不与完整流程/轻量流程的定义混合。
- MEMORY.md 的 Quick Flow 记忆项必须是紧凑的决策规则，不是完整文档摘要。
- 不修改文档模板（RFC-00-000 / SPEC-00-000 / DESIGN-00-000）。
- 不修改 profile config.yaml 或 Hermes core。
- 修改完成后需验证 yquant 主 profile 加载 skill 无 Ambiguous 报错。

### 7.2 可自行判断

- Quick Flow 在 SKILL.md 中的章节标题格式和具体措辞。
- pipeline.md 门禁描述的详细程度。
- MEMORY.md 记忆项的精确措辞（但必须覆盖所有 6 条规则）。

### 7.3 遇到以下情况退回 Principal

- SPEC §13 的契约与 RFC §12 的设计意图存在矛盾。
- Quick Flow 需要修改的 SKILL.md 区域与现有完整流程定义存在结构性冲突。
- 发现 Quick Flow 的某一设计决策与某个 P-1~P-11 pitfall 不可调和。
- 实现过程中发现现有 SKILL.md 的其他章节也需要修改（超出本 Design 范围）。
- yquant 主 profile 加载 skill 后出现新 Ambiguous 或功能回退。

</details>

## 8. 参考资料

- `docs/rfc/10_infra/RFC-10-004-yquant-ai-coding-pipeline-skill-sync.md`
- `docs/spec/10_infra/SPEC-10-004-yquant-ai-coding-pipeline-skill-sync.md`
- `skills/infra/ai-coding-pipeline/SKILL.md`
- `skills/infra/ai-coding-pipeline/references/pipeline.md`
- `skills/infra/ai-coding-pipeline/references/document-layers.md`
- `skills/infra/ai-coding-pipeline/references/agent-handoff.md`

## 9. 版本修订说明

- 当前版本：V1.5
- 修订日期：2026-12-14
- Changelog V1.5（2026-12-14）：§0 从现有规则定位必要增量，区分普通依赖与先核放行、角色写权限、独立验收和异常恢复；§0.5 与 §§1–7 保留历史。
- 修订摘要：§0 落地 Full/Light、统一 Validate、真实依赖与最小证据；§§1–7 保留为非生效历史，旧 Quick/cache/命令配方不再指导新任务。
- Changelog V1.4（2026-11-14）：新增 §0.5 八块历史迁移、实际行数与跨技能口径对齐的镜像事实记录；沿用 V1.3 契约，不改历史正文。
