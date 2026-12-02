# RFC-10-016：Hermes 官方合并与定制插件兼容

## 元数据

| 项 | 值 |
|---|---|
| 状态 | Draft：供主控 RFC/SPEC 门禁；非实现、验收或上线结论 |
| 作者 | YQuant-Principal |
| 创建日期 / 最后更新 | 2026-12-02（Asia/Shanghai） |
| 版本号 | V1.0 |
| 所属模块 | 10_infra |
| 依赖 RFC | 10-013（M3.1 行为）、10-015（多 profile 边界）、10-006（升级工具能力边界） |
| 替代 RFC | 无；不重写历史授权、实测或阶段责任 |
| AI 适配 | Hermes Kanban：Principal RFC/SPEC → Principal Design → Developer Implement → 独立 Reviewer Validate |

配套可测契约：[SPEC-10-016 V1.0](../../spec/10_infra/SPEC-10-016-hermes-upstream-custom-plugin-reconciliation.md)。Design 为下一阶段独立交付，本阶段不创建其正文。

## 1. 执行摘要

在独立候选中 merge 固定官方 core，接受飞书迁出 core 的所有权变化，再在固定官方飞书插件上承接本地 interactive 表格与确定性知识卡桥接，core 仅保留必要 M3.1 Anthropic 分类增量。交付是一套可复现、离线组合验证通过的候选，不是生产升级；部署、PM 选择发布、插件激活及真实链路验收另行受控执行。

## 2. 背景、依据与证明边界

评估依据为 `data/reports/2026-12-02-hermes-local-patch-merge-assessment/report.md`，以 §9 收紧后的顺序和授权边界为准；§5 中生产操作建议不是本链执行指令。其 evidence 下的 `local-net.patch`、`local-patch-inventory.json`、`sdk-thread-impact.json` 和固定插件静态源码是迁移输入，不是合并后验收证据。12 份插件材料不构成完整插件、安装包或依赖环境。

当前本地增量同时包含模型分类、消息整体分片路由、可信点击上下文、profile 构造期快照及 handler 路径限制。不能以“Git 自动合并”或“SDK 方法 AST 相同”替代语义核对；也不能整文件 ours/theirs 或原样重放全部历史提交。

### 2.1 冻结身份

| 对象 | 固定身份 |
|---|---|
| 只读运行 core | `/home/pascal/workspace/hermes-agent` |
| 本地 L | `580394c03c84f8c347a7681150429bd6fb4de4bb` |
| 官方 core U | `2ec6d6b36735b3d67b60c638ec1df351bb88a774` |
| 共同祖先 B | `47676981f55de91231fdeef2f0eec47e7c209e78` |
| 官方插件 P | `NousResearch/hermes-official-plugins`，`5704038b05eb6ff476036b2eef03c02aed6a91c6`，子目录 `feishu/` |
| catalog 声明 | 插件 2.0.0，Hermes >=0.23.4；版本文本不替代 SHA 与实际加载验证 |

本阶段只读 Git 确认运行 HEAD 为 L、U 对象已存在，并读取 U 的 catalog/launcher 源码；未运行官方 bootstrap。后续开始时身份漂移应停止报告，不更新固定目标追随移动 `upstream/main`。

### 2.2 真实消费者静态核查

任务线索 `/home/pascal/.hermes/profiles/yinglong/scripts/jmap_card_action.py` 不存在；实际发现同目录 `jmap_card_action.sh`，内容是 Python 而非 shell：50–61 行在存在时 re-exec 项目 `.venv/bin/python`，再 `runpy` 执行 `/home/pascal/workspace/yq-yinglong/skills/knowledge/scripts/wrapper/jmap_card_action.py`。不能按 `.sh` 后缀用 bash 执行，也不能据文件存在推断当前生产配置指向它；本阶段没有读取 `.env` 或配置值。

下游明确依赖与证据：

- wrapper 71–82、129–151 行显式绑定项目导入路径、Yinglong 状态根及扁平 callback 白名单；actor/chat/message_id 是 transport 元数据，不是业务写入授权凭据。
- wrapper 1911–1976、2975–2995 行已有 placement/save detached worker；同步 callback 返回不代表这些业务完成，不再建立异步服务。
- `wrapper/jmap_placement_bindings.py:207–251` 每次解析 `hermes` launcher，经 `--print-runtime-command --module agent.auxiliary_client` 获取安装所属命令，用单次 `env` 设置 owner `HERMES_HOME`，保留 `import hermes_bootstrap; ` 前缀后调用既有 `call_llm`，没有硬编码 provider/model。U 的 `hermes_cli/_launchers.py:39–84,506–520` 仍提供该机器接口、`-c` 与 bootstrap 标记。这是接口可兼容的静态依据，不是已运行候选消费者。
- wrapper 3265–3270 及独立 receipt helper 有 owner 专属 env loader；其存在证明消费者有自己的 bootstrap 路径，但不证明 inherited OS 环境中的错误 profile 值已被纠正。未读取实际凭据，未证明线上成功或故障。
- wrapper 499–599 支持真实扁平 `knowledge_action/action/card_id` 加可信 transport 字段；也保留其它已有输入路径。桥接不得自行改字段为 synthetic `/card` 命令。

禁止把“subprocess 不继承 contextvars”直接推导为原消费者已故障，或要求全量导出 owner secret scope。候选须用隔离 owner/launcher/model stub 验证本接口和污染环境反例；若证明必须修改外项目消费者，应停止该分支并请求单独范围授权，不暗改该项目。

## 3. 目标与非目标

### 3.1 直接需求（D）

| 编号 | 必须保留 / 交付 |
|---|---|
| D1 | 官方 core 与独立官方飞书插件为主体；固定版本组合；接受旧内置飞书 adapter/迁出测试删除，单一平台注册 |
| D2 | M3.1 Anthropic GA/Flash/Preview、effort 五档、minimal 映射、off 参数省略及旧模型回归；不增加 M3.1 OpenAI route |
| D3 | 表格 schema 2.0 interactive、`width_mode=fill`；regex、send 整体判定、payload、所有分片一致迁移；非表格官方行为保留 |
| D4 | `knowledge_action` 同步确定性入口、可信 actor/chat/message_id、owner 构造期快照、路径边界、token 去重与 card/toast；成功失败均不回落 agent turn |
| D5 | 采用官方鉴权、SDK/contextvars/重连机制；不得带回旧空 allowlist 即放行的弱鉴权，不重写 scope/SDK |
| D6 | 可复现定制插件来源及更新保护、独立离线组合验证；生产不自动部署 |

### 3.2 当前目标必要前提（P）

P1：候选仓库对象、refs、index、HOME、插件搜索路径和测试数据均与运行部署隔离；不是旧版本重构后再 merge，也不是裸官方先上线。

P2：完整插件固定树加有序最小 overlay 与内容哈希可重建；更新时定制差异不得被默默替换成官方 catalog 内容。

P3：真实消费者 bootstrap 与官方授权的输入/输出契约须进入离线测试；fixture 只证明候选边界，不冒充真实业务 E2E。

P4：按仓库 G3，已超 3600 行的上游 adapter 不允许默认继续扩张。Design 选择最小叶模块和不增行接缝，比较固定官方基线行数；不能满足须先申请针对具体文件的 Pascal 豁免。不为过线治理进行无关大拆分。

P5：部署手册写清源码、插件、PM、launcher、profile/state、unit 的恢复边界，不能把现有源码 ZIP/Git rollback 宣称完整恢复。只编写手册，不备份/切换生产。

### 3.3 可选建议（O，非额外准入门禁）

未来向上游提交定制能力、建设跨版本兼容看板或新的移动端/桌面视觉 A/B，均可另议；不是本候选必经阶段。本次按已冻结 interactive 需求做离线结构和分片回归，不要求重做用户历史视觉测试。

### 3.4 非目标

不重写升级器、通用插件平台、scope 内核、SDK 线程或知识业务；不恢复内置 adapter；不新增 gateway/profile/服务/队列；不扩展模型 provider/端点；不升级生产依赖；不重做已独立验收的 PM 修复；不改现有 submodule。

不写运行 checkout 的文件/refs/index，不用该仓库 worktree/shared objects，不改外项目/profile，不读取凭据值、外项目 USER/MEMORY/session，不执行真实 handler/模型或外部消息，不改 DB/schema、交易、cron、unit，不重启、不推送、不删除旧 venv、不放宽工具权限。Dashboard 已有入口修正仅留作后续收尾，不在本链执行。

## 4. 整体方案与业务流程

1. 固定 L/U/B/P，独立复制/clone 到候选（不得使用对象 alternates、shared clone 或链接运行 `.git`）；候选本地分支保持 `main`，保护运行仓库与既有 dirty。
2. 候选中 merge U、逐冲突核对，保留 L/U 历史可追溯；官方新内容为主，接受飞书迁出删除。自动合并文件也复核；不得 reset 丢本地历史。
3. 在官方新基线迁移必要 M3.1 分类，并准备 P 的完整飞书源码，应用表格/知识桥接最小 overlay。core/plugin 开发可交错，但最终作为一套完整候选验收，不把本地业务代码带回旧 core adapter。
4. 隔离注册/工具检查、SDK callback 和消息发送路径用 fake transport，handler 用 owner scripts 内无业务副作用 fixture；消费者关键解析/bootstrap 用源接口核对与替身，无真实模型或生产状态访问。
5. 独立 Reviewer 对确切组合身份和必需矩阵裁定；不合格退回最小修复。通过后仅交付候选与部署/恢复手册；受控生产落地需下一次明确授权。

失败应停在候选，不放宽官方鉴权、不回落 LLM、不直接替换运行文件。handler 超时/异常后仅能报告执行结果未确认，不能承诺无副作用或自动重试。

## 5. 接口、数据与持久化决策

### 5.1 知识桥接

输入保留按钮字典，可信事件覆盖 `actor=operator.open_id`、`chat_id=context.open_chat_id`、`message_id=context.open_message_id`；授权同时向官方 helper 提供事件 user_id/union_id 和真实 chat，用其既有配对/allowlist/DM/group 判定。空 actor/可信上下文不足不得用按钮伪值补齐。保留配置 chat 绑定，owner handler/chat/scripts 根在构造期捕获，回调不再读取 scoped secret/home。

在官方四种专用 action 路由之后、synthetic fallback 之前处理知识动作；失败不得被误当未知普通按钮。同步签名兼容官方 `loop` 关键字。以固定 Python 解释器、无 shell、stdin JSON、stdout 单个 dict JSON、8 秒 timeout 保留旧执行协议。支持 card-only、toast-only、card+toast、仅 ACK dict；ACK 不是业务成功。详细错误与测试见 SPEC §3–6。

### 5.2 模型与消息契约

M3.1 只补 helper 和 adaptive classifier；官方当前 Claude/Kimi 等策略为回归基准，不把 10-013 历史 Claude 行为覆盖到新官方。off 只代表省略控制字段，不代表服务端停止思考。模型名判定规范化不得改写发送字符串。

表格消息一次整体判定，所有分片均为 schema 2.0 interactive，优先于 prefer_post；非表格 Markdown/纯文本及通用发送/重试继续官方规则。具体分片边界由官方 formatter/truncator 决定，不新造渲染框架。

### 5.3 持久化策略

不新增业务数据库、索引、schema 或长期调度。callback token 去重沿用官方 adapter 内存级机制，不承诺跨重启 exactly-once；业务持久化仍由既有消费者负责，不执行或迁移其状态。

候选源码、overlay、来源/测试摘要保留于本项目同主题 evidence，Design 固定精确路径；这不是第二套任务状态源。记录源 SHA、补丁顺序/哈希、完整树/文件哈希、依赖与测试命令、原生 exit、覆盖/未验证项。只保留脱敏 fixtures/错误类别，不复制秘密、原始卡片正文或真实身份。正式契约进 docs，结果性证据不进 docs；不因 `data/` 被 Git 忽略而声称已提交或远程备份。验收前不自动清理有效候选；以后清理/发布另行授权。

## 6. 授权和生产恢复边界

授权矩阵及逐项恢复要求以 SPEC §7 为唯一详细清单：本阶段仅两文档与必要静态证据可写，后续实现须经 Design/卡面范围授权。候选加载只限隔离 loader，不安装到运行 profile，不启动共享 bot，也不调用真实 handler。

既有 `scripts/upgrade/upgrade_hermes_agent.py` 和 `data/hermes_patches.yaml` 只读：前者 patch manifest 仅作可达性核对，非补丁移植/插件安装器；后者仅旧表格补丁记录，不能代表完整部署组合。PM 修复已完成的独立证据只按适用范围复用，不重做实现。

部署手册必须指出：即便 `--no-restart`，运行目录源码变化也可能影响后续 import/子进程/新 CLI；源码 ZIP 排除依赖/秘密且范围仅 repo，Git rollback 不恢复完整插件、PM generation/launcher、profile/state 和 unit。未来部署先形成实际恢复锚点和状态兼容判断，才考虑切换。没有核实的状态迁移不得编造；禁止不经确认覆盖用户新状态。保留旧 PM/venv，不能以候选 PASS 或脚本 exit 0 宣称生产成功。

## 7. 风险与备选方案

| 风险 | 影响 | 最小控制 / 降级 |
|---|---|---|
| 内置飞书残留遮蔽插件 | 注册/收发/工具缺失 | 接受官方删除；真实候选 loader 隔离注册验证；不允许双平台 |
| 官方鉴权收紧暴露旧隐式允许 | 原合法用户点击被拒或未授权被放行 | profile A/B、多 ID、配对/显式允许和拒绝矩阵；缺实际配置证据不猜、不放宽 |
| callback/业务子进程跨 owner | 错脚本、错身份或凭据污染 | 构造期快照、路径 resolve、官方上下文传播、bootstrap 反例；不全量导出 secrets |
| 单改 builder 遗漏整体分片 | 后续分片退回 post/text | regex + send + payload 联动并测真实 send/fake transport |
| SDK AST 相同被冒充业务 E2E | 错误放行 | 分开静态、离线组合、生产 E2E 三类结论 |
| 插件自动迁移/更新覆盖 overlay | 丢定制或双注册 | 可复现来源、差异识别、拒绝无提示覆盖的具体手册与隔离验证 |
| 以源码 rollback 代替全栈恢复 | 新状态/依赖/配置无法恢复 | 分对象锚点和旧版本可读性说明；未备齐不得生产切换 |

不选：裸官方先上线（丢用户必需能力）；旧版先重构（浪费并加冲突）；恢复旧内置目录（违反官方 guard）；整文件 ours/theirs（丢上游或本地语义）；新 scope/SDK/异步平台（无需求来源且扩大风险）。

## 8. 验收与阶段交接

本阶段：RFC/SPEC 两个独立文件、相互引用、身份/保留项/非目标/授权矩阵/测试矩阵完整，无需要人类决定却被隐藏的冲突；限定文档 `git diff --check`。不执行业务测试，不产出 Design，不改模板或历史三件套。T1 完成仅代表文档可供主控门禁，不是独立候选 PASS。

Design 必须落实 SPEC §2–7 的精确候选落点、完整固定插件获取、overlay 文件 allowlist、超长文件不增长接缝、隔离测试入口、更新保护和部署恢复手册；不能将这些工程细化项留给两个 worker 各自决定。主控读回 T1 后释放预建 Design，后续仍须独立 Validate，不复活退役 tester 阶段。

## 9. 开放问题与未验证范围

无待用户裁定的需求分歧。以下是下一阶段必须落实的工程交付，不是已完成事实：完整插件获取与可重建 overlay、具体 loader/更新保护方法、超长 adapter 接缝、隔离 launcher/消费者组合测试和部署恢复手册。若无法在冻结范围满足，应在对应阶段 block，不删验收。

生产 handler 的实际配置路径、合法 actor/chat 的当前配置、PM/插件/profile/unit 完整恢复资产、首次启动状态格式兼容、真实消息视觉与模型服务端效果均未核验；本链禁止相应生产动作，必须明示 `NOT_VERIFIED`，不能反向把它们设成当前候选测试的越权必经操作。

## 10. 参考来源

- [SPEC-10-013](../../spec/10_infra/SPEC-10-013-minimax-m31-hermes-core-adaptive-effort.md)：继承 M3.1 行为，不继承旧运行基线/统计/操作授权。
- [SPEC-10-015](../../spec/10_infra/SPEC-10-015-gateway-multiplex-migration-acceptance.md)：多 profile/真实点击历史，不是当前 fresh PASS 或读取私有状态的许可。
- [SPEC-10-006](../../spec/10_infra/SPEC-10-006-hermes-upgrade-script-v2.md)：升级工具既有职责，不扩成插件平台。
- 本项目 AGENTS G3 与 AI Coding Pipeline；任务冻结决策和评估报告 §9。
- 官方最新指南：<https://hermes-agent.nousresearch.com/docs/user-guide/messaging/feishu>、<https://hermes-agent.nousresearch.com/docs/developer-guide/plugins>（2026-12-02 查阅）；指南支持独立插件/per-profile/自动迁移背景，具体实现仍以 U/P 为准，不据指南移动 pin，也不执行其安装示例。
- 历史 Kanban `t_3285d41c`、`t_348f9518` 仅消费者线索；当前接口以 §2.2 直接源码核查为准。

## 版本记录

| 版本 | 日期 | 更新内容 | 负责人 |
|---|---|---|---|
| V1.0 | 2026-12-02 | 固定候选合并顺序、三项定制保留、消费者 bootstrap 纠正、独立验证及生产/恢复边界 | YQuant-Principal |
