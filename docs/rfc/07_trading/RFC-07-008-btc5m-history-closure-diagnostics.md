# RFC-07-008：BTC5m 原只读历史闭合失败的最小脱敏诊断

## 元数据

| 项 | 值 |
|---|---|
| 版本 / 日期 | V1.0；2026-12-05，Asia/Shanghai（UTC+08:00） |
| 作者 / 来源 | YQuant Principal；t_5afee5e3。Pascal“同意 继续”批准的 Full Flow 最小诊断差量 |
| 文档定位 | 07-007 的补充契约；仅冻结需求与 I/O，不是实现、发布、账户准入或生产 GO |
| 对应 SPEC | [SPEC-07-008 V1.0](../../spec/07_trading/SPEC-07-008-btc5m-history-closure-diagnostics.md) |
| 后续 Design | 独立文件 `docs/design/07_trading/DESIGN-07-008-btc5m-history-closure-diagnostics.md`，由主控另派 T2；本 RFC 不代写 |
| 工作区 | `/home/pascal/workspace/yquant-investment`；BOT=`skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits` |

## 1. 结论与目标

只在原正式账户只读调用的失败通道增加：**失败订单受控指纹、原分页/账务/Final 三项判定、受限原因分类**。保留 fail-fast、原失败优先级及原 exit/code/step/reason；不产生替代账户成功投影。诊断是当次读取的解释，不是恢复、资金裁定或准入能力。

现状不能确定本次失败订单或根因。工程完成也不承诺下一次一定定位根因、账户通过或生产可用；未知、无快照、旧 reader 无附件都必须显式保留，不能写成 false/零/已排除。
当前账户准入仍为 `NOT_ESTABLISHED`，生产仍为 `NOT_AUTHORIZED/HOLD`；旧拒绝/FAIL 和证据保留，本补充不自动改判。

## 2. 事实基线与真实缺口

来源为 [07-007 RFC](RFC-07-007-btc5m-live-parity-and-operations.md)、[07-007 SPEC](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md)、[07-007 Design](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md)及以下既有报告；07-007 头部 NOT_IMPLEMENTED 等是历史时点，不能覆盖后来已验实现。

| 分类 | 当前事实 / 证据 | 本差量处理 |
|---|---|---|
| 已验离线基线 | t_05199ffd/run4429：PASS_OFFLINE_CURRENT_TAKEOVER；123 passed / 61 deselected，另 2 passed；[validation](../../../data/reports/2026-12-04-btc5m-current-takeover/validation.md)、[独立裁定](../../../data/reports/2026-12-04-btc5m-current-takeover/evidence/validate-session-373a/review.md) | 保留，不重建接管或重跑旧矩阵作为本卡前提 |
| 已验本地落地 | t_a154b15f/run4431：PASS_LOCAL_CURRENT_TAKEOVER_LANDING_ONLY、open 0/0/0；[独立裁定](../../../data/reports/2026-12-04-btc5m-current-takeover/evidence/local-landing-validate/review.md) | 不撤销旧 PASS；旧制品不冒充新诊断制品 |
| 当次真实失败 | [唯一只读报告](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/report.md)、[脱敏回执](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/evidence/read-01/sanitized-receipt.json)：native exit 4，account_snapshot，RECONCILIATION_REQUIRED:HISTORY_NOT_CLOSED，无完整账户投影 | 增加解释能力，不改拒绝或补造账户结果 |
| 真实实施缺口 | BOT `fills.rs:1242–1258` 降级错误为不完整快照，原始 last_reason 留在临时 handle；`account/startup_history.rs:809–822` 合并三项为一个拒因；`btc5m_reconcile.rs::classify` 与 `local_signer.py::_native_envelope/_read_failure` 未传结构化订单诊断 | 沿既有失败链最小传递 typed 附件，不建通用 error/observability 框架 |
| 未确立的真实事实 | 失败订单、三个子条件的当次值、底层原因及账户准入均未确立 | 禁止由历史回执、HashSet 顺序或旧缺陷猜测 |

本卡只读核对 ROOT HEAD `df49560feb696ac50065ed79683ddf080d283be0`、BOT HEAD `9e14197b32433d6143b12a0e0720756ae2326d5f`，与主控基线一致；不据共享 dirty 推定归属、不写 Git index/ref。

原声明集合必须完整保留：[input-sources](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/evidence/read-01/input-sources.json)及[离线关联](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/evidence/offline-diagnosis-02/declared50-evidence-association.json)中的 50 项，历史分类为 40 投影 + 7 成交匹配 + 3 官方取消零成交。**这不证明本次任何一项已排除。** 不新做聚合 hash/分类审计，不重放旧被拒动作。

## 3. 范围与明确不变项

### 3.1 仅新增的能力

1. 从原 `fills → startup_history → btc5m_reconcile → local_signer.reconcile_account` 失败通道输出一个有界、严格版本、无自由文本的可选诊断附件；不增加入口、CLI 参数、认证轮次或网络读取。
2. 受控指纹使用完整 SHA-256、固定域与规范订单 hash，允许操作者在原完整声明中离线唯一关联；不输出原 hash、订单签名、账户身份或原始错误体。算法与碰撞/缺失处理见 SPEC §4。
3. 区分**原 gate 实际值**与**底层观测可用性**：降级快照的 false 只能说明原 gate 拒绝，不能伪称实际分页失败、账错或链上仍可执行。三项未知分别用 null 表示；缺少整个附件不推断任何三项值。
4. 同一订单多个条件同时不满足时全部保留；保留原 fail-fast，只报告首个实际遇到的失败订单，不继续读余单、不声称失败全集。输入或 HashSet 顺序变化不能改变同一订单的指纹，但可改变首先遇到哪个失败订单。

### 3.2 不改变或新增

- 原 K0/2000bps/独立 B、S3/F2/Q1、必要历史、资金归属、未知 STOP、loss latch/发送门、正式双读及 seed 全部继承 07-007；旧 13 完整付款 proof 前置不恢复。
- 原成功 JSON/投影与资格、风险、资金判定字节语义不变；不改错误优先级、分页/重试预算、读取次序、缓存/账务提交或业务短路。
- 不提供 skip/force、任意 hash 查询、端点切换、日志 env 绕路、缩减声明、固定三单桥泛化或全账户诊断重放。
- 不把旧已修 NON_ATOMIC_CASH 当作本次根因。`runtime_claims.rs:773–795` 的 history 拒绝早于 `:935–939` 的 current_takeover::qualify，补 S3 不是该故障的已知解法。
- 不下单、撤单、兑付、转账、广播资金交易或启动实盘；不改生产 DB/schema、Hermes/其它平台、profile/fallback/权限/凭据/调度、依赖或无关代码。

## 4. 公共脱敏与兼容决策

公共 API 仍是**原 reader 自己的一行 JSON stderr 失败信封**，不是任意 stderr/tracing。保留已有 code/step/reason 白名单及包装外层 `LAUNCH_FAILED/reconcile/READ_FAILED`；仅额外接受 SPEC 定义的 `history_closure_diagnostic`。旧三键信封仍有效；未知字段/版本/枚举、重复键、畸形/超长附件、混杂日志一律拒绝该信封，不做宽松修复或捞取尾部 JSON。

新原因必须来自具体分支、typed 错误或有限精确常量映射；任意错误文本只可降为 UNCLASSIFIED。不能以大写形状、正则删敏或字符串前缀认定安全；不透出 body、URL、游标、JWT、令牌、身份签名、凭据、raw Debug/error chain 或 last_reason。诊断串行化/验证失败仍原失败，不得变为成功或触发第二次读取。详细 schema/长度/失败兼容规则以 SPEC §4–6 为唯一权威。

## 5. 实施边界与风险

后续 Design 应复用现有 `ExecutionSnapshot` 的三项 gate、`VenueError`、原 request 分类及严格 JSON 解析，选最小 typed 携带方式；**不要求扩大全局公共 ExecutionSnapshot/VenueError schema**。模块候选、消费者和实测 G3 行数见 SPEC §3。`fills.rs` 为 2455 行架构例外，`account.rs` 为 2532 行只读依赖；T2 须在真实必要扩展处给局部模块边界/迁移顺序/验证，不能借 G3 自动发起大范围拆分。测试 colocate；根 tests 仅跨模块/脚本测试。

| 风险 | 约束与验收依据 |
|---|---|
| 把降级 unknown 当作已证实失败 | 分开 gate_checks / observed_checks；降级不生成猜测根因；SPEC HC-02/03/04 |
| 指纹误配、先失败非确定 | 全长域隔离指纹、完整声明内唯一匹配、保留首失败范围；HC-05，不依赖输入索引 |
| 原始错误泄露或包装过度信任 | 双端 exact schema/枚举/长度/白名单；敏感标记反例和原真实消费者；HC-06/07 |
| 诊断改变原行为 / 膨胀成平台 | 原 exit/失败顺序/投影不变、无新增读取或金融动作；HC-01/08/09 |
| 离线通过冒充账户或生产 GO | 下述分阶段签收；真实未知保留，不承诺定位成功 |

## 6. 验收与后续阶段

本 T1 仅新增两份互链正式文档并执行定向静态核对；不运行网络、认证、业务、构建、旧测试矩阵或 pin 更新。后续按以下界线推进，不合并结论：

1. **T2 Design**：主控核 RFC/SPEC 存在及最小范围后另派，冻结函数接线、真实调用依赖、G3 处理、候选 allowlist 与受影响测试命令；不再重选已冻结 I/O。
2. **候选离线 PASS**：Implement 后独立 Validate，执行 SPEC HC-01..09；不是为每类原因全账户重放，不以 wrapper mock 单测替代原 native 消费者。
3. **主控签收**：核范围、真实来源、回归覆盖和残余未知；不把 task override 当实际模型证明。
4. **对应只读新制品 / pin 落地**：仅诊断相关闭包。T2 必须按真实 reader/包装及 public identity 输入关系确定必要更新；不默认重建主交易 bin、修改 LIVE_BINARY 或重写四 pin 全体，也不为省步骤破坏原身份 pin 契约。须独立核落地消费者，不能复用旧 ELF 冒充新诊断。
5. **一次有界真实账户定位**：沿既有受控认证、完整 50 声明；无金融写动作。具体读取预算/停手边界由主控执行卡固化；新故障不得原样重复，不删除声明求绿。诊断成功不代表账户准入，更不代表生产 GO。

当前需求/接口必需决策已冻结；具体实现位置与制品依赖交 T2。实际失败对象及根因、当次账户准入、正式双读/seed及生产状态仍未知或未运行。不得由本 RFC 提前签通过。

## 7. 版本记录

| 版本 | 日期 | 变更 |
|---|---|---|
| V1.0 | 2026-12-05 | 独立最小补充契约：原失败通道的受控订单指纹、三 gate 与未知分离、有限分类、脱敏与分阶段验收；不改 07-007 历史合同 |
