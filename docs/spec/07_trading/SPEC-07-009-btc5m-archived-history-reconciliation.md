# SPEC-07-009：BTC5m 归档后持久历史证明与增量启动对账 I/O 与验收契约

## 元数据

| 项 | 值 |
|---|---|
| 状态 / 版本 | V1.0；需求阶段；实现 NOT_RUN；Design 未写（T2 另派）；独立 Validate 未运行；账户 NOT_ESTABLISHED；实盘 HOLD；生产 NOT_AUTHORIZED |
| 作者 / 来源 | YQuant Principal，t_7fe32a05，2026-12-21，Asia/Shanghai（UTC+08:00）；[RFC-07-009 V1.0](../../rfc/07_trading/RFC-07-009-btc5m-archived-history-reconciliation.md) §1–16 |
| 继承 | [SPEC-07-007 V1.69](SPEC-07-007-btc5m-live-parity-and-operations.md)、[RFC-07-007 V1.68](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md)、[Design-07-007 V1.81](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md)；[RFC/SPEC-07-008 现行版](SPEC-07-008-btc5m-history-closure-diagnostics.md) |
| 定位 | 对 SPEC-07-007 §R18 边界的显式修订派生契约；**不是"R18 已允许"**；不是实现、发布、账户准入或生产 GO |
| 对应 Design | 未写（T2：新建 DESIGN-07-009 + DESIGN-07-007 §R18 指向修订） |
| 生效前提 | RFC-07-009 §4.2 五条修订 + §4.5 放行项取得 Pascal 明确裁定；未放行前本 SPEC 只作设计输入，不改变任何运行时行为 |

## 1. 需求与决策映射

| ID | 冻结需求（RFC 条） | 契约 / 验收 |
|---|---|---|
| F-01 | 归档后启动对账可完成，但仅豁免满足资格的已证旧订单逐单读取（RFC §1、§3.1、§6） | §3、§4、§5；D09-01..D09-04 |
| F-02 | 四类证明状态与"404 只产生未证 / 空 matches 只产生未观察到 / 本地 ZERO 非证明"（RFC §5） | §3.6、§4.2、§4.3；D09-05..D09-07 |
| F-03 | 复用资格为可计算合取式，绑定 account/chain/deployment/资产 route/market/有序 pair/side/hash/净贡献/来源/判据版本（RFC §6） | §4.1、§4.2；D09-03、D09-07、D09-08 |
| F-04 | 持久化载体：本地追加式带摘要链文件（推荐）、不可变写、默认关闭、无新依赖/进程/网络/凭据（RFC §7、§12） | §3、§6、§9；D09-04、D09-11 |
| F-05 | Bootstrap 只来自成功完整启动核验；失败/空存储 fail-closed；第 51 项前后路径（RFC §8） | §4.3、§8；D09-12 |
| F-06 | 每次 fresh 的不可豁免读取清单（RFC §9） | §5；D09-02 |
| F-07 | 跨重启允许、换 scope 不继承；失效与冲突硬停；未读到的远端修订沿用 R18 边界（RFC §10、§11） | §4.4、§4.5；D09-08..D09-10 |
| F-08 | 兼容闭包与 T2 Design 清单；不改既有输出/诊断/制品 pin（RFC §3.2、§15） | §6；— |
| F-09 | 离线测试计划与禁止削弱既有断言（RFC §13） | §7；D09-01..D09-12 |
| F-10 | 上线前另行授权的真实受控对账条款；标注规则（RFC §15、§3.2） | §8、§9、§10 |

## 2. 范围与不变项

### 2.1 In Scope（本 SPEC 只定义契约，不实现）

- 持久历史证明的存储格式、字段、唯一键、摘要链、不可变写与读取校验。
- 复用判定谓词（逐字段可计算）、拒绝矩阵、状态转换与优先级。
- 不可豁免 fresh 读取清单（沿用现行消费者路径）。
- 兼容闭包、T2 Design 清单、离线测试矩阵、标注与授权条款。

### 2.2 Out of Scope / 不改动清单（硬约束）

- 不改交易策略、订单/签名/POST/撤单/兑付/转账逻辑、资金公式（R20.1–R20.3）、风险参数（K0/2000bps/独立 B）、亏损锁存、发送前 edge 预检与发送门。
- 不改 R17、R20、R21.2/R21.3、R22、R26.3、R27 语义；不恢复 232827；不放宽账户资格/实盘。
- 不改 07-008 三件与 Reader pin 语义（`local_signer.py:29–31`）；诊断路径不产生账户投影。
- 不改既有 `btc5m-reconciliation-read.v2` 投影字段/严格键集；不改 `btc5m-history-closure-diagnostic/1` 信封；不改 `btc5m-manual-restart/*`、`btc5m-live-context/1`、`btc5m-live-activation/1`、`btc5m-live-guard/1` 等既有 schema。
- 不改任何代码/配置/测试/制品/pin/schema/数据/报告；不新增服务、定时任务、MQ、WebSocket、新账本、新 OMS；不写生产 DB；不联网/凭据；不启动实盘；不 commit/push。

## 3. 证明记录 Schema（持久载体）

> 载体为 RFC §7.2 推荐的本地追加式带摘要链的证明文件，位置 `data/runtime/btc5m-live/history-proof/`（ROOT 既有 0700 状态目录族，`data/` 已 git 忽略）；目录 0700、文件 0600；精确文件名/分片规则由 T2 Design 冻结，但必须按 `account_scope_digest` 分片且不按 run/日期分片。

### 3.1 文件级结构

| 行 | 内容 | 规则 |
|---|---|---|
| 第 1 行 | store header（§3.2） | 一文件一个 header；create-new 语义首次建立；不覆盖、不改写 |
| 第 2..N 行 | proof entry（§3.3），一行一条 | 仅追加；`seq` 从 1 单调递增；每条含 `prev_entry_digest` |
| 行尾 | 单 `\n`；无空行、无注释、无 CR | UTF-8；严格单 JSON 对象；拒绝重复键与未知键 |

### 3.2 Store Header 字段

| 字段 | 类型 / 取值 | 必填 | 说明 / 隐私 |
|---|---|---|---|
| `schema_version` | 固定 `"btc5m-history-proof-store/1"` | 是 | 未知版本整文件拒绝加载（fail-closed） |
| `store_id` | 64 位小写 hex | 是 | `H("btc5m-history-proof-store-id/1\n" || canonical(account_scope_digest, chain_id, account_mode))`；L1 |
| `account_scope_digest` | 64 位小写 hex | 是 | `H("btc5m-account-scope/1\n" || canonical({"chain_id", "account_mode", "trading_address_lower", "signer_address_lower"}))`；**不存地址明文**；L1 |
| `chain_id` | 整数 | 是 | 与 `AccountIdentity.chain_id` 一致；L1 |
| `account_mode` | `"eoa"` \| `"predict-account"` | 是 | 与 `btc5m_reconcile.rs:523–528` `account_mode_text` 一致；L1 |
| `criteria_version` | 固定 `"btc5m-history-proof-criteria/1"` | 是 | 判据版本号（§4.1 P7） |
| `created_at` | RFC 3339 UTC 字符串 | 是 | 与现有 `utc_text`（`btc5m_reconcile.rs`）同一表示；时钟语义见 §3.5 |
| `header_digest` | 64 位小写 hex | 是 | `H("btc5m-history-proof-header/1\n" || canonical(header 去掉本字段))` |

### 3.3 Proof Entry 字段（每行一个对象）

| 字段 | 类型 / 取值 | 必填 | 说明 / 隐私 |
|---|---|---|---|
| `schema_version` | 固定 `"btc5m-history-proof-entry/1"` | 是 | 未知版本该条不具资格（不外推整文件损坏语义，见 §4.3） |
| `seq` | 整数 ≥1 | 是 | 单调；与上一行 `seq` 差恰 1 |
| `prev_entry_digest` | 64 位小写 hex | 是 | seq=1 时为 `header_digest`；其后为上一条 `entry_digest` |
| `proof_key` | 64 位小写 hex | 是 | 唯一键（§3.4） |
| `binding` | 对象（下表） | 是 | 绑定的完整身份/路由/订单上下文 |
| `proof_state` | `"REUSABLE_TERMINAL"` \| `"PROVEN_ZERO_FILL"` | 是 | **存储只允许写入这两类**；`UNRESOLVED` 不落盘；`CONFLICT` 不覆盖既有条目，只在读取时判定（§4.3） |
| `closure_branch` | `"FILLED_COMPLETE"` \| `"SIGNED_EXPIRY"` \| `"CHAIN_CLOSED"` \| `"NONCE_INVALID"` | 是 | 仅原 `account.rs:551` `closed()` 既有 Final 分支（SPEC-07-007 §R20.5）；不得新造分支 |
| `requested_atoms` | 十进制整数字符串 | 是 | 原 requested（BUY 取 taker，SELL 取 maker）；禁止浮点/科学计数 |
| `executed_q_atoms` | 十进制整数字符串 | 是 | 实际累计份额 Q；`PROVEN_ZERO_FILL` 时必须 `"0"` |
| `gross_cash_atoms` | 十进制整数字符串 | 是 | 沿 SPEC §R20.2 权威顺序的实额（col 原子）；零成交时 `"0"` |
| `fees` | 对象数组，元素 `{"type": string, "amount_atoms": 十进制字符串}`；可空数组 | 是 | 缺 fee 不等于 0；类型/单位沿原语义 |
| `net_contribution` | `{"token": string, "side": "buy"\|"sell", "net_inventory_atoms": 十进制字符串}` | 是 | 只计一次的净贡献；半兑付/±1 atom 拒绝规则不变 |
| `settlement` | 对象（下表） | 是 | 原严格官方结果与到账核清的投影 |
| `source_evidence` | 对象（下表） | 是 | 来源版本与原始摘要 |
| `produced_at` | RFC 3339 UTC 字符串 | 是 | 产生时间（§3.5） |
| `criteria_version` | 固定 `"btc5m-history-proof-criteria/1"` | 是 | 产生时判据版本 |
| `judgment_note` | 固定 `"FULL_STARTUP_VERIFICATION"` | 是 | 声明该条只由成功完整启动核验产生（bootstrap 来源标记）；不得取其它值 |
| `entry_digest` | 64 位小写 hex | 是 | `H("btc5m-history-proof-entry/1\n" || canonical(entry 去掉本字段))` |

`binding` 子字段（覆盖唯一键全部维度）：

| 子字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `account_scope_digest` | 64 hex | 是 | 必须等于 header |
| `chain_id` | 整数 | 是 | 必须等于 header |
| `account_mode` | 枚举 | 是 | 必须等于 header |
| `deployment_binding` | `{"venue": string, "chain_id": int, "addresses": [4×"0x"+40hex lowercase]}` | 是 | 对齐 `HistoryScope.deployment`（`startup_history.rs:29`：`(u64, &'static str, [Address; 4])`）；顺序为既有元组顺序，不重排 |
| `market_id` | 整数 | 是 | |
| `condition_id` | `"0x"+64hex` \| null | 是 | 可空（既有 `MarketBinding.condition: Option<B256>`） |
| `neg_risk` | bool | 是 | 既有 `MarketBinding.neg` |
| `yield_bearing` | bool | 是 | 既有 `MarketBinding.yield_bearing` |
| `yes_token` | string | 是 | 有序 pair 第一位（`outcomes.first()`，见 `startup_history.rs:872–873,902`） |
| `no_token` | string | 是 | 有序 pair 第二位（`outcomes.get(1)`） |
| `token` | string | 是 | 目标 token（属 pair 之一） |
| `side` | `"buy"` \| `"sell"` | 是 | 原 `contract.side` 映射（0→Buy、1→Sell） |
| `order_hash` | `"0x"+64hex`（小写） | 是 | 与 `validate_order_hash` 同形；L1（与 `btc5m-reconciliation-read.v2` 的 `declared_orders` 同边界） |
| `exchange` | `"0x"+40hex`（小写） | 是 | 既有 `MarketBinding.exchange`（按 neg_risk/yield_bearing 路由） |
| `assets` | `{"collateral": "0x"+40hex, "ctf": "0x"+40hex, "wrapped": "0x"+40hex \| null}` | 是 | 既有 `MarketBinding.assets`（`assets(chain_id, neg, yield_bearing)`） |

`settlement` 子字段：`oracle_status`、`trading_status`、`outcome_status`（字符串）、`payout_millionths`（整数）、`zero_payout`（bool）、`inventory_atoms`（十进制字符串）、`claim_atoms`（十进制字符串）、`official_confirmed`（bool，恒 true）、`cash_cleared`（bool，恒 true）。字段对齐 `btc5m_reconcile.rs:560–590` 的 `settled_zero`/`claimed_win` 投影，不新增语义。

`source_evidence` 子字段：`reader_sha256`（产生该证明的 reader 制品 SHA-256）、`output_schema_version`（产生时投影 schema，如 `btc5m-reconciliation-read.v2`）、`source_run_id`、`source_started_at`（UTC）、`raw_digest`（64 hex：对 §3.4 定义的逐单原始事实规范对象取摘要）。`reader_sha256` 是**来源记录**，不要求等于当前 reader（否则每次重建制品即全量失效）；语义由 `criteria_version` 与 `raw_digest` 承担。

### 3.4 唯一键、规范序列化与摘要

- **规范序列化** `canonical(x)`：JSON 对象按键 ASCII 升序、无多余空白、UTF-8；整数字面量只用于 `chain_id`/`seq`/`market_id`/`payout_millionths`，金额一律十进制字符串以避浮点/精度丢失；数组保持既有顺序，不排序。
- **唯一键**：`proof_key = H("btc5m-history-proof-key/1\n" || canonical({"account_scope_digest","chain_id","account_mode","deployment_binding","market_id","condition_id","neg_risk","yield_bearing","yes_token","no_token","token","side","order_hash","exchange","assets"}))`。同一 store 内 `proof_key` 唯一。
- **原始摘要** `raw_digest = H("btc5m-history-order-raw-evidence/1\n" || canonical(逐单已核事实对象))`；逐单已核事实对象由 T2 Design 冻结键集，至少含：`order_hash`、`binding`、`requested_atoms`、`executed_q_atoms`、`gross_cash_atoms`、`fees`、`net_inventory_atoms`、`closure_branch`、`settlement`（去掉时间字段）、以及产生时官方 market/category 读取与 claim/到账核清的摘要输入。禁止把原始响应体、签名、JWT、URL/query、错误文本计入。
- **摘要函数** `H`：由 T2 Design 从**现有直接依赖**中冻结（例如 `alloy-primitives` 已导出的 keccak256，以实际 crate API 为准）。**不新增 Rust 依赖**；若 T2 核实现有直接依赖无法提供稳定密码散列，停止并报告主控（D-06）。域分隔前缀逐字使用，无 BOM/空格/NUL。
- **不可变写规则**：条目一经追加不得修改/删除/覆盖/重排；同 `proof_key` 且 `canonical(entry 去掉 entry_digest)` 完全相同 = 幂等去重（不新增条目）；同 `proof_key` 内容不同 = 读取时判 `CONFLICT`（§4.3），不做"新覆盖旧"，不自动修复文件。`seq` 不连续、`prev_entry_digest` 不匹配、`entry_digest` 不符 = 摘要链损坏。

### 3.5 时钟语义

- `produced_at` / `created_at` / `source_started_at` 一律 RFC 3339 UTC（`Z`），与现有 `utc_text` 同一表示；契约不定义 TTL，"14 天"不进入任何判据。
- 证明有效性**不**依赖墙钟年龄；禁止按当前时间过期判失效（R18 已拒绝 TTL 方向）。
- 时钟只作审计排序与显示；不得以本机时间替代链上块时间或观察 receipt/generation（README 与现有 projection 的 `anchor_semantics` 边界不变）。

### 3.6 脱敏与隐私口径（L1，与现有日志/投影边界一致）

- **禁止**存储：私钥/助记词、JWT/bearer/API key、签名（订单签名、请求签名）、RPC URL/带凭据 URI、原始 HTTP/RPC 响应体、原始错误文本/`last_reason`、完整账户地址明文（仅 `account_scope_digest`）。
- **允许**存储（均在既有 `btc5m-reconciliation-read.v2` 投影或本地 L1 证据既有边界内）：`order_hash`、`market_id`、`condition_id`、token/outcome id、部署/交易所/资产地址（公开链上部署常量）、链上/账户原子整数、状态字符串、`raw_digest`、制品 SHA。
- 文件权限 0600、目录 0700；不写生产路径，不写 `data/reports`，不进入 Git（`data/` 已忽略），不上传/外部发送。

## 4. 复用判定、拒绝矩阵、状态转换与优先级

### 4.1 复用判定谓词（逐字段可计算）

对声明中的旧订单 hash `i`（按原完整声明，不裁剪、不重排、不去重）：

| 谓词 | 计算 | 说明 |
|---|---|---|
| P1 `store_intact` | header 通过 §3.2 校验（含 `schema_version`、`header_digest`、`account_scope_digest` 与当前 scope 计算值相等）且文件可按行解析 | 失败 → 整 store 视为不可用（不具资格） |
| P2 `entry_intact` | 该条 §3.3 严格键集/类型/枚举/版本通过；`entry_digest` 与 `prev_entry_digest` 链校验通过；`seq` 连续 | 失败 → 该条不具资格；同键多版本冲突 → `CONFLICT` |
| P3 `binding_equal` | `binding` 全子字段与当前读/声明一致：`account_scope_digest`、`chain_id`、`account_mode`、`deployment_binding`、`market_id`、`condition_id`、`neg_risk`、`yield_bearing`、`yes_token`、`no_token`、`token`、`side`、`order_hash`、`exchange`、`assets` | 任何不等 → 该订单不得复用；若同 `order_hash` 在 store 内但字段冲突 → `CONFLICT` |
| P4 `state_qualified` | `proof_state ∈ {REUSABLE_TERMINAL, PROVEN_ZERO_FILL}`；`official_confirmed==true`；`cash_cleared==true`；`closure_branch` 属四既有 Final 分支；`PROVEN_ZERO_FILL` 时 `executed_q_atoms=="0"` 且 `gross_cash_atoms=="0"` 且 `claim_atoms=="0"` | 任一不成立 → 不具资格 |
| P5 `source_bound` | `judgment_note=="FULL_STARTUP_VERIFICATION"`；`source_evidence.reader_sha256`、`raw_digest`、`source_run_id`、`source_started_at`、`output_schema_version` 均非空且格式合法 | 缺/畸形 → 不具资格（视为不可信来源） |
| P6 `contribution_once` | 该 hash 的净贡献仅由本证明或本次当前读取之一计入：命中复用则不重复读、不重复累加；同一次读内若 matches 又带来该 hash 的新经济腿且净贡献不等 → `CONFLICT` | 违反 → `CONFLICT` |
| P7 `criteria_accepted` | `criteria_version`（header 与条目）属于当前接受集 `{"btc5m-history-proof-criteria/1"}` | 未知版本 → 不具资格 |
| P8 `scope_allowed` | 当前 scope 与 header 相同 account/chain/account_mode/deployment/资产 route（即 P1+P3 的 header 部分与 deployment 部分成立）；run/window/generation 不同**不**构成拒绝 | 换 scope → 不继承 |
| P9 `no_contradiction` | 当前完整观察（§5）未观测到与证明冲突的结果/身份/数量/route/净贡献/迟到成交/新 claim/正库存 | 观测到 → `CONFLICT` 硬停 |
| P10 `reuse_enabled` | 能力已按 §4.6 启用（默认关闭） | 未启用 → 不进入本路径 |

`reuse_eligible_i = P1 ∧ P2 ∧ P3 ∧ P4 ∧ P5 ∧ P6 ∧ P7 ∧ P8 ∧ P9 ∧ P10`；未知一律不当 true。命中后仅豁免该订单的逐单详情读（`GET /orders/{hash}` `startup_history.rs:761`）与其官方 market/category 解释读取（`:781`）；其余读取全部保留（§5）。

### 4.2 拒绝矩阵（输入 → 结果 / 原 typed 失败类别）

| 输入/情形 | 结果 | 落点（沿用既有类别，不新增公开原因） |
|---|---|---|
| 无 store / store 为空 / 能力未启用 | 原严格读取 | 现行路径；404 → `READ_UNAVAILABLE/account_snapshot/HISTORY_ORDER_READ_UNAVAILABLE_HTTP_404`、exit 3、0 投影（07-008 信封） |
| store header 损坏/未知版本/不属于当前 scope | 整 store 不具资格（非冲突） | 回原严格读取；不写投影 |
| 订单无证明条目（含未 bootstrap） | 该单不具资格 | 原严格读取；失败即原 typed 失败；不得回退旧成功 |
| 条目损坏/`entry_digest` 或链断 | 该条不具资格 | 原严格读取；文件不改写 |
| 同 `proof_key` 两条不同内容 / 同 hash 字段冲突 | `CONFLICT` | **原硬停**（不得 miss）：按冲突字段落到既有类别——身份/route → 原 `ACCOUNT_MISMATCH:*`（如 `MARKET_MISMATCH`/`LEG_IDENTITY_MISMATCH`/`TOKEN_MISMATCH`）或 `FACT_CONFLICT`；经济数量 → `HISTORICAL_INVENTORY_CONFLICT` 或 `RECONCILIATION_REQUIRED:UNEXPLAINED_HISTORY`；未闭合 → `RECONCILIATION_REQUIRED:HISTORY_NOT_CLOSED` |
| 当前读观测到结果修订/迟到成交/正库存/新 claim 与证明不符 | `CONFLICT` | 同上；保留旧证据/风险/sticky stop |
| 当前读出现新未知 hash/token | 原未知历史拒绝 | `RECONCILIATION_REQUIRED:UNEXPLAINED_HISTORY`（`startup_history.rs:726–732,742–747`） |
| matches 缺页/分页失败/`PAGE_CAP`/循环/重复 | 原失败 | `READ_UNAVAILABLE:PAGE_CAP` / `FACT_INCOMPLETE:AMBIGUOUS_MATCH_DUPLICATE` / 原 `MATCHES` 失败；**不得**解释为"无新历史" |
| 声明含非法 hash 形状 | 原拒绝 | 原 `validate_order_hash` 拒绝；不"修复"后查询 |
| R21/R26 recovery 行存在（`recovery.is_some()`） | **禁用复用**，全部声明走原逐单读 | 与现有 `startup_history.rs:748` 的 `filter(|_| recovery.is_none())` 同边界；R21.3 仍需两次新鲜完整原生只读 |
| 证明路径/写入失败 | fail-closed | 本次无证明可用；不产生部分命中、不写投影；后续启动回原严格路径 |

### 4.3 状态转换与优先级

- 状态只在**读取时**由上述谓词判定；存储内只有 `REUSABLE_TERMINAL`/`PROVEN_ZERO_FILL`（写入时由成功完整启动核验保证 P4/P5）。`UNRESOLVED`/`CONFLICT` 不落盘、不覆盖条目。
- 判定顺序（从先到后）：原声明校验 → 原账户/持仓/挂单/身份/链读（沿 `runtime_claims.rs:763` 原并发与取错顺序）→ matches 全分页与 `UNEXPLAINED_HISTORY` → 逐单循环内先 P1/P2/P7/P8（本地、无网络）→ P3/P4/P5/P6（本地）→ P9（已完成的当前观察）→ P10 → 命中才免逐单详情读。**证明判定不得抢占任何更早失败**，不得为取证明发起额外网络调用，不得改变原 `positions → open_orders → account/身份 → chain → history` 取错顺序（07-008 SPEC §6.1、§3）。
- 与既有优先级不冲突：R3（官方结果重试优先）、R16（`CASH_PENDING`）、R17（accepted 生命周期等待）、R22（结算持仓差异限时复核）各自触发/截止/清除规则不变；证明命中**不**清除任何 wait/stop/latch，**不**解除任何硬停，**不**重分类错误；已有硬 stop 永不被命中撤销（SPEC-07-007 §R18.1 第 3 条）。
- 未读到远端修订：不主动轮询、不宣称检测；已观测矛盾按 §4.2 硬停（与 SPEC-07-007 §R18.2 第 4 条一致）。

### 4.4 跨重启/换 scope 判定（可执行）

- 允许：`P1 ∧ P3（binding 与 header 的 account/chain/account_mode/deployment 部分）∧ P8`；run/window/generation/market 轮换不构成拒绝。
- 拒绝：account（`trading_address`/`signer_address`/`account_mode`）、`chain_id`、`deployment_binding`、`exchange`、`assets` 任一不同 → 不继承，必须由该 scope 自己的成功完整启动核验 bootstrap。
- 不变：换 scope 不继承；旧 proof/运行证据不改写；本地 Closed/声明/空仓/总现金拟合/旧文件/REST 终态/等待时长不能替代资格公式。

### 4.5 写入（bootstrap）契约

- 写入只允许在：一次成功的完整启动核验完成点（原双 fresh / 完整账户观察 / 完整声明逐单读取全部成功 / 原严格结算与到账核清 / 原 seed 门通过），且进程处于正常启动路径（非诊断任务、非任意只读探查）；并且 `recovery.is_none()`。
- 写入内容仅限本次核验中满足 P3/P4/P5 且为既有终态或已证零成交的旧订单；失败启动写入 0 条；不得由旧聚合快照或旧文件反推补写（除非 D-02 获 Pascal 裁定并按 T2 冻结的独立可审计重建路径）。
- 写入后读回校验摘要链；写出错/部分写/fync 失败 → 保留原严格行为，不产生命中，不覆盖既有文件（文件截断/损坏即视为不可用）。

### 4.6 开关、禁用与回退

- 能力默认关闭。启用只能通过候选内置常量或既有受控配置项（T2 Design 冻结），**不得**新增公共 CLI 参数或环境变量。
- 关闭/未启用时：不打开、不校验、不写入证明文件；所有读取、错误码、投影字节、`wrapper_calls=1`、0 重试与原路径完全一致；不得出现"禁用后仍免读/仍写文件/仍附加诊断键"。
- 回退：仅关闭能力即回原严格路径；已写文件保持不可变供审计，不删除、不迁移。

## 5. 不可豁免的 fresh 读取清单（逐项消费者路径）

| # | 读取 | 消费者路径（BOT 3e1f0c9） | 与本项边界 |
|---|---|---|---|
| 1 | 账户余额 collateral / gas | `account/runtime_claims.rs:763` `read_runtime_account_observation` → 链读；`btc5m_reconcile.rs:559–561` 投影 | 每次实际读；不从证明生成 |
| 2 | allowance / gas 门 | 原 `seed_predict`（`live.rs:676`）与账户读 | 不变 |
| 3 | positions | `runtime_claims.rs:763`；`btc5m_reconcile.rs:562–564` | 不变；显式空值要求保持 |
| 4 | open orders | 同上；`btc5m_reconcile.rs:565` | 不变 |
| 5 | **全量 matches 分页（每次第一页走完）** | `startup_history.rs:652–724` | 不可豁免；缺页/失败不得当"无新历史" |
| 6 | 未知 hash 拒绝 | `startup_history.rs:726–732,742–747` | 不变 |
| 7 | 本 run 新执行/费用 | 原 `OrderFilled`/转账/费用核对（SPEC §R20.2 权威顺序） | 不变 |
| 8 | 待结算 / `CASH_PENDING` / 未到账 claim | 原 `runtime_claims.rs` bound claim 路径 | 不变；不得以证明认定 cash_complete |
| 9 | 官方结算（本轮与新市场） | `startup_history.rs:480` `explain_positions_mode`、`:553` `official_settlement`；`fills.rs:1148`/`history_execution.rs:6` 路径 | 仅旧已证订单豁免重复读；本轮/新市场仍读 |
| 10 | 固定块链读/库存/锚语义 | `btc5m_reconcile.rs:596–603` `anchor_semantics` | 不变 |
| 11 | receipt / generation / 10s 新鲜度 | 原 guard/发送门 | 不变 |
| 12 | 账户身份与部署/路由 | `AccountIdentity`、`HistoryScope`（`startup_history.rs:24–30`） | 不变 |

## 6. 兼容闭包与 T2 Design 清单

- **既有 schema_version 不变**：`btc5m-reconciliation-read.v2`（`btc5m_reconcile.rs:56,550,651,1176`）、`btc5m-history-closure-diagnostic/1`、`btc5m-live-context/1`、`btc5m-live-activation/1`、`btc5m-live-guard/1`、`btc5m-manual-restart/2|3|4`、`btc5m-stop-output/1`、`btc5m-live` 事件/ended schema。
- **新增版本字符串**：`btc5m-history-proof-store/1`、`btc5m-history-proof-entry/1`、`btc5m-history-proof-criteria/1` 及摘要域前缀（§3.4）。
- **现有消费者清单（受影响需逐项核对）**：`tools/predictfun/local_signer.py::reconcile_account`（读 reader 输出与信封）、`btc5m_launch.py`（启动准备/双读/R21/R26）、`btc5m_control.py`（`LIVE_PATHS` 与 `public_identity`）、`startup_history.rs`（`reconcile_account_history`/`reconcile_recovery_constraints`/`explain_positions_mode`/`official_settlement`）、`fills`（`read_order_execution*`/`cumulative`/`settled`）、`runtime_claims.rs`、`live.rs::seed_predict`、`manual_restart_1d6a/current_takeover.rs`。
- **制品与 pin 影响（本卡不改）**：本契约落地必改只读 reader 与交易 binary（二者共享 crate，需从同一候选源码重建），因此将来必然需要新制品与新 pin 重绑（等价 07-008 HC-09 的构建前/后独验），**另行授权**；本卡零 pin/制品变更。07-008 现有 Reader pin 语义不被改；若将来新 Reader 同时包含 07-008 诊断与 07-009 证明能力，须同时满足两套契约的独验要求。
- **T2 Design 必须同步清单**：
  1. **DESIGN-07-007 §R18 指向修订**（最小）：在 §R18.1/§R18.2/§R18.6 附近标注"跨重启/持久证明边界由 DESIGN-07-009 显式修订；放行前原文继续有效"。
  2. **新建 DESIGN-07-009**：文件格式与精确路径/文件名/权限；摘要函数与规范序列化实现（来自现有依赖）；写入点与读回；开关形式；谓词到代码接缝的映射（`startup_history.rs` 逐单循环的插入点，仅在 `recovery.is_none()` 且 `reuse_enabled` 时）；拒绝矩阵到既有出口的精确映射；精确 allowlist 与 G3；测试命令/selector/fixture；候选身份与两 binary 构建/pin 闭包；回滚步骤。
  3. 不得把本 SPEC 的契约内容复制为第二套终态或新 public reason 枚举。

## 7. 离线测试计划（正例 + 反例矩阵；与 D18/D19/D21 不重复、不删除、不弱化）

与既有断言关系：D18-01..06（SPEC-07-007 §R18.4）、D21-01..07（§R21.5）、D19-01..08（§R19.7）**全部保留**；D09 为新能力的增量矩阵，不替代、不删除、不弱化任一项；涉及同一消费者路径时复用既有 fixture/Scenario 参数化，不新增平行框架。全部为离线（synthetic transport/文件），不联网、不读真实账户/凭据。

| ID | 输入 / 原消费者 | 必须断言 |
|---|---|---|
| D09-01 | 成功完整启动核验后的同 account/chain/deployment/route，存档旧单证明 → 原 `reconcile_account_history` 两次及以上完整观察（含跨重启/换 run/换 market/generation） | 合格旧单逐单详情与官方 market/category 请求为 0；当前 fresh 读取逐项仍实际发生；原声明全集不裁剪；净贡献只计一次且 totals 与基线一致；写入仅发生于成功启动核验之后 |
| D09-02 | 同上，逐项统计 §5 全部读取 | 12 项中无任何一项因命中而省略；matches 仍从第一页走完；余额/positions/open orders/链读/官方本轮结算仍 fresh |
| D09-03 | 证书记录字段逐一扰动：account/chain/account_mode/deployment/exchange/assets/market/pair 顺序/side/hash/净贡献 | 任一不符即不命中；同 hash 字段冲突 → 原硬停类别（§4.2），不得静默 miss |
| D09-04 | 能力关闭（默认）与回退 | 关闭时 0 文件读写、与原路径行为/错误/投影字节一致、无诊断附件；不存在"禁用后仍免读/仍写" |
| D09-05 | 仅 404（无证明） | 仍 `HISTORY_ORDER_READ_UNAVAILABLE_HTTP_404`、exit 3、0 投影、无重试；不得产生可复用判定或"订单不存在"结论 |
| D09-06 | 仅本地 ZERO 无证明（样本 #5、#1） | 不产生 `PROVEN_ZERO_FILL`；#5 走原严格读取；#1 视为冲突/未决，不归零 |
| D09-07 | 伪造来源：reader_sha 伪造/缺失、raw_digest 不符、`judgment_note` 非 `FULL_STARTUP_VERIFICATION`、版本不在接受集 | 不命中（不具资格）；不得因文件存在而放行；不抛解析文本 |
| D09-08 | 迟到成交 / 未结余量（PARTIAL/OPEN）/ 已证零成交后出现正库存或新 claim | `CONFLICT` 原硬停；不覆盖旧证据、不分改为 miss、不清风险 |
| D09-09 | 漏页（matches 缺页/`PAGE_CAP`/循环/重复） | 原失败类别；不得当"无新历史"；不得借证明跳过 |
| D09-10 | 旧成交重复计两次（证明命中 + matches 同 hash 新腿；或两条证明同键） | 净贡献只计一次（`HISTORICAL_INVENTORY_CONFLICT`/`CONFLICT` 硬停）；totals 不双计 |
| D09-11 | 跨 scope：换 account/chain/deployment/资产 route；以及换 run 正控 | 换 scope 不继承、走原路径；换 run 在同 scope 下允许复用（正控） |
| D09-12 | Bootstrap：未证文件/本地 Closed/旧聚合快照（D-02 未批时）；失败启动；空 store | 0 证明写入、0 复用、fail-closed/HOLD；仅成功完整启动核验可写；失败启动不部分写入；R21/R26 recovery 路径不复用（`recovery.is_some()`） |

样本 #15（FINAL/ZERO 候选）与 #51（UNKNOWN）的离线可行性判定输入按 RFC §13.1 与 §8.3 构造：证据不足必须列缺项并 fail-closed 收口，不得为求通过改判据。

## 8. 上线前另行授权的真实受控对账条款

- 属于**上线前**动作，须另行明确授权，本卡与任何离线验收都不构成真实账户授权。
- 形式：**51 项、单次**、fail-fast、**0 重试**、失败即停；不计作启动双读，不产生资格/activation/seed/派发。
- 仍禁止：缩减或重排声明；把 404 改判为"无订单"；把 matches 空结果改判为"零成交"；重发订单；向场馆发消息。
- 授权前必须冻结：输入（完整 51 项声明）、Reader 制品与 pin、预算与停点、脱敏边界、证据目录；结果如实记录，失败/未知保留。

## 9. 标注规则（未验证/未实现）

- 未运行的测试/命令/校验一律 `NOT_RUN`，不得写 PASS；离线通过只能写"离线合成输入通过"，不得写成真实账户通过。
- 真实账户 `/ 实盘 / 生产` 状态固定为：账户 `NOT_ESTABLISHED`、实盘 `HOLD`、生产 `NOT_AUTHORIZED`；232827 仍 `HISTORY_REQUIRES_TAKEOVER`。
- 本 SPEC 引用的源码行号以 BOT `3e1f0c9`、ROOT `8aa395d` 为准；若 T2 时 HEAD 漂移，先核实再引用，不沿用旧报告结论当现行源码事实。

## 10. 开放问题

见 RFC-07-009 §14 的 D-01..D-06 与未解项（C-2、C-3）；本阶段无隐藏的"待 Design"语义决策。T2 只能落实本 SPEC 已冻结语义，不得自行改变状态枚举、资格谓词或载体结论。

## 版本记录

| 版本 | 日期 | 内容 | 负责人 |
|---|---|---|---|
| V1.0 | 2026-12-21 | 初版：证明记录 schema（store/entry/唯一键/摘要链/时钟/脱敏）、复用谓词 P1–P10、拒绝矩阵、状态与优先级、fresh 读取清单、兼容闭包与 T2 Design 清单、D09-01–12 离线测试矩阵、标注规则与受控对账条款；不改既有契约与原断言 | YQuant Principal（t_7fe32a05） |
