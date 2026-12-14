# Goal-mode terminal failure recovery

适用：共享 `dir` 工作区的 Implement/Fix worker 已写入候选改动，但因 `kanban_complete` judge 内部失败、或 `Iteration budget exhausted` 结束，卡片没有正常 `done`。

## 原则

- 这不是通过，也不能据此自动重跑同一 Implement。
- 先以当前工作树与真实测试校准候选；禁止 reset/stash/clean。
- 按[中断分诊](../../worker-budget-recovery/SKILL.md#current-rules)核原生回执，不采信自报数字，不因 judge 失败重跑或另建同角色卡造成共享树竞态。

## 固定流程

1. `kanban_show`：记录最后 run、judge/iteration 错误、worker handoff 与已有评论。
2. 只读盘点：`git status --short --untracked-files=all`、allowlist-filtered diff、`git diff --check`。
3. 对照原卡离线测试与反例，按缺口补验，不能只看套件总数。
4. 静态审计输出边界：数据模型字段、serializer、CLI/stdout 和 handoff 是否存在从内部 detail 到外部输出的路径。确认违规转[差量修复](../SKILL.md#current-rules)。
5. 完成条件齐只补登记，保留有效依赖和[统一 Validate](../../ai-coding-pipeline/SKILL.md#unified-validate)；本例验收只读共享树，不重放受限 live gate。

## 常见陷阱

- **误将部分实现视为可用**：即使 `diff --check` 与本地套件 PASS，仍要审计 external projection。典型缺陷：内部集合枚举被直接放到 aggregate DTO 后，测试未覆盖陌生名称泄露。
- **用 transient block 冻结 goal-mode 卡**：goal-mode 可能只接受 `needs_input` / `dependency`；根据工具约束选择允许的 block kind，并写清“避免共享树重复修改”。
- **只测 sanitizer helper**：负向测试必须覆盖实际 serializer/CLI output，而非孤立 helper。
- **意外重放 live gate**：验收只能 mock/synthetic/离线；被保护的一次性 Provider 调用须待独验通过、另获授权后才可独立执行。

## 交接最小字段

- 当前候选文件与 allowlist 归属；
- 真实测试命令及计数；
- 未验证的 external paths / residual risks；
- live I/O、PR/provider budget 是否为零；
- 原卡状态、依赖与尚缺证据；如确需替换，说明原因。
