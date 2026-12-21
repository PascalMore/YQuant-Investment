# RFC-07-008：BTC5m 原只读历史闭合失败的最小脱敏诊断

## 元数据

| 项 | 值 |
|---|---|
| 版本 / 日期 | V1.4；2026-12-21，Asia/Shanghai（UTC+08:00） |
| 作者 / 来源 | YQuant Principal；t_9f3ec431；Pascal 确认第一步：采纳诊断修复、更新 HC-06/07/08、重建只读 reader 并完成 HC-09 绑定和独验。见 t_6c11871a/run4864 及主控 #5708、#5709 |
| 文档定位 | 07-007 的补充契约；仅冻结需求与 I/O，不是实现、发布、账户准入或生产 GO |
| 对应 SPEC | [SPEC-07-008 V1.5](../../spec/07_trading/SPEC-07-008-btc5m-history-closure-diagnostics.md) |
| 对应 Design | [DESIGN-07-008 V1.5](../../design/07_trading/DESIGN-07-008-btc5m-history-closure-diagnostics.md)；据 t_8f6705ff #5734、#5735 校准 HC-09 身份，不代表实施放行或 A 签收 |
| 工作区 | `/home/pascal/workspace/yquant-investment`；BOT=`skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits` |

## 1. 结论与目标

**恢复同一次只读失败中已有的调用方、可用的 HTTP 状态和合格的历史订单附件。** 不修复或推测上次 HTTP 原因。沿原失败链传递，不增加业务读取、派发或重试；保留 fail-fast、失败优先级、原 exit/code/step 和既有合法 reason，只有精确命中的请求分类不再被包装抹成 `UNCLASSIFIED`。不产生替代账户投影。诊断不是恢复、资金裁定或准入能力。

现状不能确定本次失败订单或根因。工程完成也不承诺下一次一定定位根因、账户通过或生产可用；未知、无快照、旧 reader 无附件都必须显式保留，不能写成 false/零/已排除。
当前账户准入仍为 `NOT_ESTABLISHED`，生产仍为 `NOT_AUTHORIZED/HOLD`；旧拒绝/FAIL 和证据保留，本补充不自动改判。

## 2. 事实基线与真实缺口

继承 [07-007 RFC V1.68](RFC-07-007-btc5m-live-parity-and-operations.md)、[SPEC V1.69](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md)、[Design V1.81 含至 E11 的补记](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md)的现行约束。旧正控、旧 HEAD 及历次许可仅属当时阶段；本修订不解除 07-007 的 `INCOMPLETE_NOT_FOR_RELEASE`。

| 分类 | 当前事实 / 证据 | 本差量处理 |
|---|---|---|
| 已验离线基线 | t_05199ffd/run4429：PASS_OFFLINE_CURRENT_TAKEOVER；123 passed / 61 deselected，另 2 passed；[validation](../../../data/reports/2026-12-04-btc5m-current-takeover/validation.md)、[独立裁定](../../../data/reports/2026-12-04-btc5m-current-takeover/evidence/validate-session-373a/review.md) | 保留，不重建接管或重跑旧矩阵作为本卡前提 |
| 已验本地落地 | t_a154b15f/run4431：PASS_LOCAL_CURRENT_TAKEOVER_LANDING_ONLY、open 0/0/0；[独立裁定](../../../data/reports/2026-12-04-btc5m-current-takeover/evidence/local-landing-validate/review.md) | 不撤销旧 PASS；旧制品不冒充新诊断制品 |
| 历史失败 | 2026-12-05 [只读报告](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/report.md)、[脱敏回执](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/evidence/read-01/sanitized-receipt.json)：native exit 4，account_snapshot，RECONCILIATION_REQUIRED:HISTORY_NOT_CLOSED，无完整账户投影 | 保留原闭合拒绝，不与本轮 exit 3 混同 |
| 最近失败（父卡所记 2026-12-18 单读，额度已用尽） | native exit 3，`READ_UNAVAILABLE/account_snapshot/UNCLASSIFIED`，无账户投影 | 不能反推订单、调用方、状态码、登录失败或超时；离线 502 是合成输入 |
| T1/T2 共享源码（采纳前） | 单次 notes、三 gate、DiagnosticV1、声明内指纹、typed 重挂、旧三/四键及生产叶登记均已存在。`request.rs:215–232` 已投影固定调用方；`btc5m_reconcile.rs:229–247` 旧集合不附该类诊断，`local_signer.py:538–546` 丢失三键分类或拒绝新四键 | 只补两端精确识别、相关回归和 reader 身份；不重写历史读取或推断上次确曾进入历史分支 |
| 已验隔离差量 | [开发自测](../../../data/reports/2026-12-19-btc5m-read-diagnostic/evidence/implement/checks.md)、[四件补丁](../../../data/reports/2026-12-19-btc5m-read-diagnostic/evidence/diagnostic.patch)、[独验](../../../data/reports/2026-12-19-btc5m-read-diagnostic/evidence/validate/report.md)：`PASS_OFFLINE_DIAGNOSTIC_ONLY`，旧 HC-09 未跑 | 当时补丁未入共享源码，不是正式候选 PASS 或普通制品证明。报告第 4 条的历史前驱解释以 #5708 和源码为准，不改旧报告 |
| T3 共享候选（t_30dd5ef9 #5716–5719） | run4870 已采纳四件，开发自测 `lib history_diagnostics_tests` exit 101，HC-03 健康场景快照相同、各 12 次调用仅回执先后不同；`account.rs:625–654` 用 HashSet，遍历无固定顺序 | 保留 FAIL，不推断历史基线已实跑失败，不靠重试求绿。候选未验收，文档修订不改判 |
| 未确立的真实事实 | 失败订单、三个子条件的当次值、底层原因及账户准入均未确立 | 禁止由历史回执、HashSet 顺序或旧缺陷猜测 |

本轮唯一固定基线：ROOT main `8aa395d91d32396ea995ad22636585a13d7d8865`，BOT main 与 ROOT HEAD、索引中的 BOT gitlink 均为 `3e1f0c956e189a03ceb5a3c9f1c65d147b6013c7`。HEAD 不能替代受验工作树字节；最终实际身份按 SPEC §8 另核，再漂移即停报。

原 ROOT `454bb1be536fbc28242950522e338d091ef8ad20`、BOT `8bac221a0494c254e98d3ab6c2a1f8bad56a3356` 仅为历史身份。HC-01 旧树四件前像仍逐件从该原 BOT 提交用 `git show` 取得，不能用已含候选的当前 HEAD。旧 t_5afee5e3 的 HEAD、初次建叶和落地安排不再作为当前指令。

原声明必须按调用完整保留。[input-sources](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/evidence/read-01/input-sources.json)及[离线关联](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/evidence/offline-diagnosis-02/declared50-evidence-association.json)中的 50 项（40 投影 + 7 成交匹配 + 3 官方取消零成交）是当时的历史范围，不是新调用的固定名单或排除依据。离线用合成声明，不重算旧聚合 hash/分类审计，不重放旧被拒动作。

## 3. 范围与明确不变项

### 3.1 本轮增量与沿用能力

1. 新增 §4 请求分类的保真传递。复用 `fills → startup_history → btc5m_reconcile → local_signer.reconcile_account` 的可选诊断附件；不增加字段、入口、CLI 参数、认证轮次或网络读取。
2. 受控指纹使用完整 SHA-256、固定域与规范订单 hash，允许操作者在原完整声明中离线唯一关联；不输出原 hash、订单签名、账户身份或原始错误体。算法与碰撞/缺失处理见 SPEC §4。
3. 区分**原 gate 实际值**与**底层观测可用性**：降级快照的 false 只能说明原 gate 拒绝，不能伪称实际分页失败、账错或链上仍可执行。三项未知分别用 null 表示；缺少整个附件不推断任何三项值。
4. 同一订单多个条件同时不满足时全部保留；保留原 fail-fast，只报告首个实际遇到的失败订单，不继续读余单、不声称失败全集。输入或 HashSet 顺序变化不能改变同一订单的指纹，但可改变首先遇到哪个失败订单。

### 3.2 不改变或新增

- 原 K0/2000bps/独立 B、S3/F2/Q1、必要历史、资金归属、未知 STOP、loss latch/发送门、正式双读及 seed 全部继承 07-007；旧 13 完整付款 proof 前置不恢复。
- 原成功 JSON/投影与资格、风险、资金判定字节语义不变；不改错误优先级、分页/重试预算、读取次序、缓存/账务提交或业务短路。
- 不提供 skip/force、任意 hash 查询、端点切换、日志 env 绕路、缩减声明、固定三单桥泛化或全账户诊断重放。
- `runtime_claims.rs:773–796` 仍按原并发、短路和取错顺序执行；history 不能抢占更早失败。不把旧 NON_ATOMIC_CASH 当作本次根因，不以补 S3 求通过。232827 原入口仍须首读前拒绝，完整归档或 S3 也不使其成为合法前驱，不能据诊断生成批准、seed、派发或后继。
- 不下单、撤单、兑付、转账、广播资金交易或启动实盘；不改生产 DB/schema、Hermes/其它平台、profile/fallback/权限/凭据/调度、依赖或无关代码。

## 4. 公共脱敏与兼容决策

公共 API 仍是**原 reader 自己的一行 JSON stderr 失败信封**。保留旧词表及双向差集，不给 `NATIVE_REASONS` 加通配项。仅在 `READ_UNAVAILABLE/account_snapshot/exit 3` 增认同一 typed `VenueError` 的 `<OP>_READ_UNAVAILABLE` 或其后接 `_HTTP_` 与三位 ASCII 100–199、300–599。OP 恰为 `ACCOUNT`、`RUNTIME_ACCOUNT`、`OPEN_ORDERS`、`POSITIONS`、`MATCHES`、`HISTORY_ORDER`、`SETTLEMENT_MARKET`、`SETTLEMENT_CATEGORY`。它标识调用方，不标识实际失败端点；无状态只表示没有该 HTTP 投影，不代表超时。不得从文本、链或其它请求补值。

三键可保留新合法原因；旧未知字符串按原兼容规则归 `UNCLASSIFIED`。新增类别中**仅 HISTORY_ORDER** 在同次首失败已有合法 `UNAVAILABLE`、含 `VENUE_READ_UNAVAILABLE`、声明内指纹唯一时必须带原第四键；其余新类只发三键。旧合法四键不受该新增条件限制。native 附件不合格则省略；包装收到不可信四键、含混流或已识别新类错退出码则整包拒绝，只留 `LAUNCH_FAILED/reconcile/READ_FAILED`，外层 exit 1。不得从坏包抢救三键。

新原因必须来自具体分支、typed 错误或有限精确常量映射；任意错误文本只可降为 UNCLASSIFIED。不能以大写形状、正则删敏或字符串前缀认定安全；不透出 body、URL、游标、JWT、令牌、身份签名、凭据、raw Debug/error chain 或 last_reason。诊断串行化/验证失败仍原失败，不得变为成功或触发第二次读取。详细 schema/长度/失败兼容规则以 SPEC §4–6 为唯一权威。

## 5. 实施边界与风险

复用现有 `ExecutionSnapshot`、`VenueError`、`OrderReadNotes` 与 `DiagnosticV1`，不改 schema 或闭合算法。至 HC-09 A 结束，正式五件唯一后续写入例外是 developer 按 SPEC §3 仅替换 `tools/predictfun/tests/test_reconcile_failure.py:908–909` 的两个期望字面量为 §2 现行双 HEAD。其余字节和另四件（含已修 HC-03 测试叶）冻结，专项上限不变。真实 Git、`public_identity` 及 P 全量独验不变，不得动态自比、兼收旧值或伪造引用。

Pascal 已批准的 HC-03 健康比较规则不变：两次独立读取分别核对两张回执的完整 ID，每张恰查一次，随后立即查对应区块，参数必须精确。仅两个完整配对可在原连续区间互换。快照、其余调用的位置/次数/参数、动作增量和全部故障（含 settlement 拒绝）沿用原判据。不改夹具、生产遍历或读取顺序，不全轨排序或抹除健康回执 ID。

构建后只换包装的 reader 两 pin。`btc5m_control.py` 已登记两生产叶，不重登或扩展 `LIVE_PATHS`；测试不进入生产依赖。`manual_restart_1d6a/current_takeover.rs:227–242,687–709` 核旧运行 `started.candidate_identity` 和来源，不是当前 reader pin；前驱白名单绝不更新。

| 风险 | 约束与验收依据 |
|---|---|
| 把降级 unknown 当作已证实失败 | 分开 gate_checks / observed_checks；降级不生成猜测根因；SPEC HC-02/03/04 |
| 指纹误配、先失败非确定 | 全长域隔离指纹、完整声明内唯一匹配、保留首失败范围；HC-05，不依赖输入索引 |
| 原始错误泄露或包装过度信任 | 双端 exact schema/枚举/长度/白名单；敏感标记反例和原真实消费者；HC-06/07 |
| 诊断改变原行为 / 膨胀成平台 | 原 exit/失败顺序/投影不变、无新增读取或金融动作；HC-01/08/09 |
| 离线通过冒充账户或生产 GO | 下述分阶段签收；真实未知保留，不承诺定位成功 |

## 6. 验收与后续阶段

原 T1 仅修 RFC/SPEC，T2 已同步 Design。本次仅原位同步三份契约，BOT 全只读。第一步仍按以下顺序分开签收：

1. **契约**：保留 T1/T2 原结论；主控复核本次三层修订，独审 §5 例外后再由主控决定续作。
2. **正式候选**：#5734 的 `REVISE / A_NOT_ACCEPTED` 仍有效，run4879 done 不代签。按 #5735 仅续修 §5 两个期望并自检；独立 Validate 按 SPEC §7–8 复用 run4878 未受影响且能证明适用的覆盖，不重跑 221 项。先静核正向挂载（宿主根即使只读也禁挂）与完整输入绑定，再仅补一次 HC-01 新旧对照及受影响的 HC-09 A，保留脱敏原生退出证据。缺项即停，不重做采纳或历史 RED。
3. **主控签收后**：仅隔网全新构建普通 release `btc5m_reconcile`；新独占路径、实际输入与 `.d`、ELF、两个 reader pin、最终 `public_identity` 及原包装正负控另行独验，完成 HC-09。旧 recovery-v3、LIVE tuple 和历史证据不动；若必须重建主交易或放宽前驱则停报。失配即禁用该候选，不自动回退或发布。

**第二步真实账户读取未授权，不是自动下阶段。** 即使 HC-09 完成也不重开单读、认证、正式双读、seed、启动或交易；真实原因及账户事实仍未知。任何将来读取均需另获明确授权并冻结完整输入、预算、停点与脱敏边界。

## 7. 版本记录

| 版本 | 日期 | 变更 |
|---|---|---|
| V1.0 | 2026-12-05 | 独立最小补充契约：原失败通道的受控订单指纹、三 gate 与未知分离、有限分类、脱敏与分阶段验收；不改 07-007 历史合同 |
| V1.1 | 2026-12-19 | 替代旧“只认原固定原因/该 unavailable 无附件”、初建范围及后续单读安排；冻结八调用方诊断、同次附件和仅 reader 身份重绑。旧证据、拒绝与独验范围不改判 |
| V1.2 | 2026-12-19 | t_53073693 仅管理性同步 SPEC、Design 指针；t_25647f44/run4867 的 T1 审查绑定前版 RFC V1.1 SHA256 `d2ed9cfa161e76f47690dd47cfbc0241862acea3c391cff5869a5fa1b4e03961` 与 SPEC V1.2，不改变已审业务语义，不代签 T2 |
| V1.3 | 2026-12-19 | t_6f734712，按 t_30dd5ef9 #5716–5719 同步 SPEC / Design V1.4。仅以 §5 健康配对比较取代 HC-03 对该区间的固定顺序要求及对应写域限制；四件冻结，旧 FAIL、产品语义和验收门禁保留 |
| V1.4 | 2026-12-21 | t_a809cf11，同步 SPEC / Design V1.5。按 #5734、#5735 更新 HC-09 固定身份与两字面量写域，区分 HC-01 历史前像；不变更 HC-03、业务、独验或阶段权限 |
