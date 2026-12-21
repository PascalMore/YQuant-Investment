# Hermes Kanban 编排规则

AI Coding Pipeline 在 Hermes 中使用 Kanban profile worker，而不是 OpenClaw `agentId` 或 Hermes `delegate_task`。

## 配置来源

AI Coding Pipeline 的源目录是：

```text
/home/pascal/workspace/yquant-investment/skills/infra/ai-coding-pipeline/
```

Hermes profile 下不得保留本技能副本。`yquant` 和各 worker 通过 YQuant 项目 external skills 目录加载；`yinglong` 的 `skills.external_dirs` 直接引用上述 canonical skill 目录。修改流水线规则时只改这一份源文件。

例外：模型、fallback、toolsets、credential pool 等 profile 运行参数仍以 `~/.hermes/profiles/<profile>/config.yaml` 为准。

历史遗留的 `~/.hermes/profiles/yquant/skills/infra/yquant-delegation-mechanics/` 是迁移排查期间创建的运行态记录，不是项目 source of truth。其有效结论已经合并到本 skill；不要再把该目录作为新的长期规则来源。

## 为什么不用 delegate_task

`delegate_task` 会创建当前 profile 下的临时子 agent：

- 子 agent 默认继承父 profile 的模型、fallback、工具面。
- 单次调用不能指定 `profile=yquantprincipal`。
- prompt 中写“你是 yquantprincipal”只是语义提示，不会切换 profile。
- 适合短推理和并行阅读，不适合 RFC/SPEC、Design、Implement、Validate 这种正式角色化流水线。

## 项目上下文

创建第一个任务前由 orchestrator 固定 `PIPELINE_WORKSPACE`：

- `yquant` → `/home/pascal/workspace/yquant-investment`
- `yinglong` → `/home/pascal/workspace/yq-yinglong`

后续所有任务必须复用同一绝对路径。Worker 使用任务传入的 workspace，不能根据
`yquantprincipal` 等 worker profile 名反推项目。

## 正式委派方式

Orchestrator 优先通过 `kanban_create` 创建任务；工具未暴露必需参数时，可使用受支持的 `hermes kanban create`，按下方[接口缺参流程](#creation-interface-gap)操作。下面为工具调用的字段示例，重试上限仍须在实际创建接口设置：

```python
kanban_create(
    title="RFC/SPEC: <short task name>",
    assignee="yquantprincipal",
    body="<完整任务上下文、交付物、验收标准>",
    max_runtime_seconds=3600,
    workspace_kind="dir",
    workspace_path=PIPELINE_WORKSPACE,
    skills=["yquant-ai-coding-pipeline"],
)
```

如果任务有前置阶段，创建时设置 `parents`：

```python
design = kanban_create(
    title="Design: <short task name>",
    assignee="yquantprincipal",
    body="<基于 RFC/SPEC 输出 DESIGN>",
    max_runtime_seconds=3600,
    parents=[spec_task_id],
    workspace_kind="dir",
    workspace_path=PIPELINE_WORKSPACE,
    skills=["yquant-ai-coding-pipeline"],
)
```

## 标准任务图

完整流程：

```text
T1 RFC/SPEC  -> yquantprincipal
T2 Design    -> yquantprincipal, parents=[T1]
T3 Implement -> yquantdeveloper, parents=[T2]
T4 Validate  -> yquantreviewer, parents=[T3]
```

轻量流程：

```text
T1 Implement -> yquantdeveloper
T2 Validate  -> yquantreviewer, parents=[T1]
```

Intake / Closeout 由主控承担，不另建默认 worker。后续新任务只用 Full / Light：Quick 已退役，原 Quick 请求按契约是否已明确、风险是否可控分流，不按文件数。Full 保留 RFC/SPEC 与 Design 两阶段、三份独立文件；旧任务继续原契约，不自动迁移。

### 真实依赖与创建参数

- 在同一 Intake 内按依赖顺序调用工具：先创建上游、读取返回真实 `task_id`，再创建下游并传该真实 id。创建后 `kanban_show` 读回 exact task 的 parents；禁止占位 parent、幽灵 parent、未定义 id 或靠 worker 自我 block 修链。
- T1/T2 是上图符号，不是可直接传入的 id。普通执行依赖可预建；契约要求先由主控审核或独立 Design Gate 放行时，先满足该前置再创建受约束阶段，不能让 dispatcher 自动 promote 越过审核。完整创建回执、截断响应取 id、防重与 exact-task 读回按 [SKILL P-27](../SKILL.md#real-parent-ids) 执行。
- RFC/SPEC、Design：60m/1；Implement：75m/1；Validate（`yquantreviewer`）：60m/1。2026-11-16 批准退役 tester，不再派发；必要测试专项归独立 reviewer，不增加默认阶段。旧卡保留原契约、依赖、runs 与作者，由主控逐卡核实后迁移或历史归档，不自动取消未完成验收。参数是任务预算，不修改运行 profile 配置。
- `kanban_create` 的墙钟参数使用当前工具 schema 的 `max_runtime_seconds`（60m 对应 3600，75m 对应 4500）；重试上限按实际支持的创建接口设置。工具缺参时先按下方流程核对 CLI；若仍无受支持设置入口，保留实际配置缺口，不得谎称 body 文本已配置调度器。
- 卡面授权与 runtime 许可须同时满足；按[动作级拒绝恢复](../SKILL.md#action-scoped-refusal)停止被拒动作及依赖分支。可选动作记 `NOT_EXECUTED/OMITTED` 后只继续独立已授权工作，不自动整卡停工/主控接管；必需验收、环境或必要授权不足则 block，同卡必需项未齐不 done。不覆盖工具停止/等待、人类拒绝或 hardline/deny，不换工具/路径等价重放，不自行启动 gateway。
- Kanban 是唯一状态源；不强制 state/body 镜像或全文 handoff；小任务 Kanban 结论＋必要日志，复杂任务一份验收报告＋原始证据。

### 建卡前查重：同一课题已有链时不要另起

- 新课题开卡前先按关键词扫现有卡的 title/body，确认没有同范围的在途或已完成链；同时确认目标文档编号在 `docs/` 下尚无同名文件，再决定新编号。
- 大板上 `hermes kanban list --json` 可能有数千行、输出 10MB 级：**不要直接把内联 stdout 交给 `json.loads`**（终端输出会被截断，原始 JSON 还可能带控制字符直接抛 `JSONDecodeError`）。改为重定向到文件再在进程内解析并过滤关键词，或用带过滤参数的 `kanban_list` 工具。

### 创建接口缺参：使用受支持 CLI <a id="creation-interface-gap"></a>

仅用于工具 schema 未暴露必需字段的接口差异，不用于绕过安全拒绝或审批：

1. 先读 `hermes kanban create --help`，确认当前版本支持 `--max-runtime`、`--max-retries`、`--workspace`、`--parent`、`--idempotency-key` 和 `--json`。若某动作已被拒绝，不改用 CLI 等价重放。
2. 将既有阶段参数显式落到创建命令，例如 `hermes kanban create '<title>' --assignee <profile> --workspace 'dir:<absolute-project>' --parent <real-parent-id> --max-runtime 60m --max-retries 1 --idempotency-key <stable-key> --completion-contract local-only --body-file <scratch-body.md> --json`。按实际阶段选预算；正文短可 `--body '<text>'`，多行或含引号/反引号的长正文先写到当前 profile scratch 再 `--body-file <path>`（临时载体，不是任务正文档案，也不建 `data/tasks` 镜像），不要手工拼 shell quoting。重试值 `1` 表示首个失败即熔断，不是允许一次自动重试。
3. 从原生成功回执取得精确 id；核回执中的 `max_runtime_seconds`、`max_retries`、workspace、assignee，再 `kanban_show` 读回该目标的 parents、正文和实际状态。创建回执的 ready 不证明已经运行；只有 claim/spawn/run 证据才报告 running。回执不全先取完整结果，不重复创建。
4. 若流程依赖完成通知，执行 `hermes kanban notify-list <task-id>` 核对现有订阅；有正确订阅则原样复用，不因 CLI 返回未显示 subscription 就再次订阅。缺失时先读 `hermes kanban notify-subscribe --help`，仅在已授权的同一会话通知范围内设置，沿用已核实的 platform/chat/profile/delivery-mode，并再次 `notify-list` 读回；不得默认切换收件人或扩大外部发送范围。`wake` 模式要把通知送回原会话，须先 `notify-list <已订阅旧卡>` 取全参数，并连同 `--chat-type dm` 与逐字复制的 `--user-id-alt` 一起传；只给 platform + chat-id 可能唤醒不到原 DM 会话。

## 评论与通知的命令形态

- 优先用 `kanban_comment` 工具写结论。用 CLI 时正文是位置参数：`hermes kanban comment <task_id> "<text>"`；该子命令没有 `--body`，带它会以 exit 2 打印 usage 且不写入。写完核对返回的 comment id。
- 多段正文放进同一个位置参数，不要拆成多条评论制造碎片记录。
- `kanban_show --json` 的 comments 数组可能不带 id（返回 null），按作者与正文内容确认写入结果，不要以 id 判定成功。

## 任务正文模板

通用模板：

```text
阶段：<RFC/SPEC | Design | Implement | Validate>
模式：<Full | Light>；旧任务按原契约，不自动迁移
预算：<实际 max-runtime / max-retries；若接口未暴露，说明待核实项>
项目：<绝对 workspace；禁止跨项目>
用户目标：<原始目标摘要>
当前上下文：<已确认范围、非目标、风险>
相关路径：
- <path>

输入材料：
- <RFC/SPEC/DESIGN/task id/comment 摘要>

允许修改：
- <paths or none>

禁止事项：
- 不扩大范围
- 不读取或输出密钥
- 不改无关文件

命令边界（按 SKILL #command-boundaries）：
- cwd：<绝对路径>
- 既有测试入口：<精确 argv、覆盖集合；记录测试进程 native exit，不用管道末端 exit 代替>
- 固定用途脚本：<none 或已批准路径、解释器、参数、输入/输出与副作用禁区>
- 优先原生文件工具和单目的命令；脚本非 OS 沙箱/天然只读，扩 allowlist 先确认
- 不泛禁所有脚本，也不开放任意解释器；管道/内联非天然恶意但不自动获准

拒绝与失败（按 SKILL #action-scoped-refusal）：
- 必需验收依赖：<条目及所需动作>；可选步骤：<条目或 none>
- 可选拒绝：NOT_EXECUTED/OMITTED 后省略，无需新询问，仅继续独立已授权工作
- 必需验收受阻：停止并 block 依赖分支，同卡必需项未齐不 done、不删门禁
- 工具等待/不得替代、人类拒绝或 hardline/deny 不可覆盖；不换形态/工具/执行器等价重放，不以主控权限更高代做
- 越权写入、敏感数据/资金风险或未知副作用停相关分支；无法安全分离才整卡暂停
- 普通测试失败/patch 匹配/陈旧写保护按原工具提示在原授权内修复；不削弱验收
- 一般工具规范偏离记录纠正，不自动回收/主控接管；持续等价重试被拒动作、越界/未知副作用或无法安全交付才回收

交付物：
- <文件、diff、必要日志或验收结论；不强制重复 handoff/report>

验收标准：
- <可验证条目>
- Validate 按统一规则独立测试＋消费者/反例审查＋裁定；记录候选身份、命令/exit、覆盖和未验证项，未测不得称 PASS
- 实现自测不替代 Validate；既有独立证据适用时复用，不因整理日志/报告重复跑，主控不第三遍全量跑

输出要求：
- 使用中文
- 满足本阶段验收且有预建下游：kanban_complete(summary=..., metadata=...)
- 仅需同卡 review：kanban_request_review；不与已有下游重复
- 真实缺验收/环境/必要授权：kanban_block(reason=..., kind=...)
- 不因存在下游 block，不定时盲目 unblock
- 预算中断先核对已落盘产物/证据；只缺登记则补登记，不重跑或补写 PASS
```

统一 Validate 的完整规则见 [SKILL 统一 Validate](../SKILL.md#unified-validate)，Full/Light 使用同一份。

## 运行态要求

- 当前 orchestrator（`yquant` 或 `yinglong`）必须启用 `kanban` toolset。
- Hermes gateway 必须运行，dispatcher 才会自动 pick up ready task。
- 目标 profile 必须存在于 `~/.hermes/profiles/`。
- 被分派的 worker 会自动加载 `kanban-worker`；本 pipeline skill 始终从 canonical source 加载，不安装 profile 副本。

## 验证方式

```bash
python3 - <<'PY'
import sqlite3
conn = sqlite3.connect('/home/pascal/.hermes/kanban.db')
for row in conn.execute(
    "select id,title,assignee,status from tasks order by created_at desc limit 10"
):
    print(row)
PY
```

如果没有 task 记录，说明没有发生真实委派。
