# SPEC-07-008：BTC5m 历史闭合失败诊断 I/O 与验收契约

## 元数据

| 项 | 值 |
|---|---|
| 版本 / 日期 | V1.0；2026-12-05，Asia/Shanghai（UTC+08:00） |
| 作者 / 需求来源 | YQuant Principal；t_5afee5e3；[RFC-07-008 V1.0](../../rfc/07_trading/RFC-07-008-btc5m-history-closure-diagnostics.md) |
| 继承 | [SPEC-07-007 V1.41](SPEC-07-007-btc5m-live-parity-and-operations.md)、[RFC-07-007 V1.40](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md)、[Design-07-007 V1.52](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md)；其旧头部实施状态须结合最新独立证据解释 |
| 定位 | 仅本次原只读失败解释的补充契约；不是业务/金融语义变更；T1 不实现、不构建、不认证、不改 pin |
| 后续 Design | 独立路径 `docs/design/07_trading/DESIGN-07-008-btc5m-history-closure-diagnostics.md`；主控核收后另派 T2 |

## 1. 功能与决策映射

| ID | 冻结需求 | 契约 / 验收 |
|---|---|---|
| F-01 | 原 read 失败仍原 exit/code/step/reason，无账户成功投影；成功字节语义不变 | §2、§6；HC-01/08/09 |
| F-02 | 唯一关联失败订单，三判定、未知/无快照/多条件及有界原因 | §4–5；HC-02..05 |
| F-03 | 原 fills→history→reader→受控包装，不透原始错误 | §3、§6；HC-06/07/08 |
| F-04 | 最小候选、真实消费者与 G3，不新增框架或无关测试 | §3、§7；HC-08/09 |
| F-05 | 候选离线 PASS、签收、只读制品/pin、一次真实只读定位分开 | §8–9；HC-09 |

## 2. 输入、配置与不变项

- `local_signer.reconcile_account(config, rpc_url, orders, output, *, environment, observation_intent=None)` 公共签名、原固定 reader/argv/路径/认证来源/超时及 stdout 丢弃行为保持。不新增参数、配置键、env 开关、任意 hash 查询、端点切换或第二执行器。
- 原声明校验与有序输入不变；下一次真实定位完整使用 [原 input-sources](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/evidence/read-01/input-sources.json)的 50 项。历史 40+7+3 分类仅见[关联证据](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/evidence/offline-diagnosis-02/declared50-evidence-association.json)，不是本次排除依据。本卡不重算这些订单的聚合 hash 或分类。
- 07-007 的 K0/2000bps/独立 B、S3/F2/Q1、必要历史/资金归属、未知 STOP、latch/发送门、双读及 seed 不变；不恢复旧 13 完整付款 proof 前置，不强填 S3 或重建已验 current takeover。
- 不改变原 fail-fast、HashSet 遍历、请求/重试/分页预算、网络调用数或原失败优先级；诊断只能使用原调用已得到的内存事实。不能为收集原因继续执行原本短路的网络读取、余单扫描或链上判定。
- 本次特定失败继承 [sanitized-receipt](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/evidence/read-01/sanitized-receipt.json)：native `exit=4, code=RECONCILIATION_REQUIRED, step=account_snapshot, reason=RECONCILIATION_REQUIRED:HISTORY_NOT_CLOSED`；外层 `LAUNCH_FAILED/reconcile/READ_FAILED`、Failure.exit_code=1。不生成 `reconciliation-pass-1.json` 或伪账户投影。
- 其它既有情况保持原行为，包括原 exit 4 **已有合法 read-only 投影**的非本次分支；不将其一概改为“exit 4 永不有投影”。本补充仅约束原本无投影的失败路径，不能借诊断改成功路径的接受语义。

## 3. 真实接缝、候选文件与 G3

以下路径均相对 BOT=`skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits`；只作后续 Design 候选，**不是本 T1 编辑授权或最终 Implement allowlist**。行数为本卡原生 `wc -l`，不是旧 HEAD 估算。ROOT/BOT HEAD 与 RFC §2 一致；既有 dirty 全保留。

| 类型 / 路径 | 当前行数 | 实际消费者 / 真实缺口 | 后续最小处理 |
|---|---:|---|---|
| 修改候选 `src/service/predict_fun/fills.rs` | 2455 | `read_order_execution` 内层错误被降级，具体原因仅存临时 handle.last_reason | 在错误被抹去之前保存受限 typed 分类及快照是否降级；不能解析 last_reason 充当新 API |
| 修改候选 `src/service/predict_fun/account/startup_history.rs` | 855 | `reconcile_account_history` 809–822 在三 gate 处 bail；早期 per-order 读错也缺关联 | 对原首失败携带指纹和当次检查附件；原 bail/code/顺序不变 |
| 修改候选 `src/bin/btc5m_reconcile.rs` | 1113 | `classify/Failure::public_json`，原 `run` 的 account_snapshot 错误出口 | 只在该失败类别携带合格附件；同文件原 cfg(test) 消费者测试 |
| 修改候选 `tools/predictfun/local_signer.py` | 731 | `_native_envelope/_read_failure/reconcile_account`，严格三键旧信封只传白名单 | 最小允许两种精确键集、严格附件校验及原声明内唯一关联；不改凭据/派发能力 |
| 测试候选 `tools/predictfun/tests/test_reconcile_failure.py` | 488 | 原 Python 受控 reconcile 入口及 stderr/失败/成功回归 | 扩展本诊断脚本集成反例，不另放 ROOT/tests |
| 测试候选 `src/service/predict_fun/account/startup_history_tests.rs` | 1177 | 原 history 原始事实/账户消费者 | 可复用 fixture；预计越过 1200 时优先同模块新测试叶，不能机械持续堆叠 |
| 可新增 `src/service/predict_fun/account/history_diagnostics.rs` | 新叶 | 单一受限 DTO/指纹/分类及内存附件，复用原类型 | 是否需要及如何跨 crate 暴露只读附件由 T2 定；不建通用错误平台 |
| 可新增 `src/service/predict_fun/account/history_diagnostics_tests.rs` | 新叶 | history/DTO 的 colocated 测试 | 仅必要单元/原消费者反例 |
| 可新增 `src/service/predict_fun/fills/history_diagnostics_tests.rs` | 新叶 | fills 原降级与分类的 colocated 测试 | 使用原 raw/synthetic transport，不直接伪造全账户成功结果 |
| 默认只读依赖 `src/service/predict_fun/account.rs` | 2532 | `ChainRead::closed/settled`，现有关闭/结算判据 | 不默认修改；若仅靠返回值可说明就不增分支输出；确需最小模块接线由 T2 明确 |
| 默认只读依赖 `src/service/predict_fun/request.rs` | 264 | 原 `account_read_error` typed 脱敏 | 复用，不默认改通用分类或错误优先级 |
| 默认只读依赖 `src/service/venue.rs` | 1098 | `ExecutionSnapshot/Closure/VenueError` 及 accounting_complete（含零成交特例） | 原公共 schema/方法不变，不为诊断给所有实现新增字段 |

G3：fills.rs 已在 2401–3599 架构例外区，T2 必须给局部诊断模块边界、最小迁移顺序/验证及总行数界限，不能无设计继续叠加，也不据此扩大到全 fills 拆分。account.rs 同区但默认不扩展；若确需改动，同样须 Principal Design。reader/tests 若进入 1201–2400，须说明职责/增长原因/拆分触发条件并独立 Review；任一文件达到 3600 不得继续扩张，须先拆分或 Pascal 对具体文件豁免。小型模块声明不成为无关重构理由。

默认不动：`tools/predictfun/btc5m_control.py`（含 LIVE_BINARY）、`src/service/predict_fun/account/runtime_claims.rs`、current_takeover、manual_restart、startup_settlement、主交易 bin、live/risk/claim/发送消费者、Cargo.toml/lock、旧固定三单工具及旧报告/历史合同/保护 skill。若 T2 据真实依赖证明必须增加薄接线，须精确列明而非让实现者扩大范围；公共身份与制品落地规则见 §8。

## 4. 精确输出 schema 与指纹

### 4.1 信封位置和适用性

原 native 单行失败 JSON 保留精确三键 `{code,step,reason}`，或精确四键 `{code,step,reason,history_closure_diagnostic}`。**附件可选但不可为 null**。仅原 `account_snapshot` 错误、确实进入原 history per-order 处理、并已有校验通过且属于本调用声明的订单 hash 时可携带；其它错误/成功不加附件。附件内部不复制 native_exit/code/reason，不嵌套原错误。

包装仍输出原外层失败字典；成功校验附件时，仅将它原样置于原 `native_error.history_closure_diagnostic`，其余 `native_error.{code,step,reason,native_exit}` 保持原规则。无附件的旧 reader 必须兼容；**缺少附件表示诊断不可用，不表示三项均 false 或订单已排除**。

### 4.2 DiagnosticV1 精确键集

| 字段 | 类型 / 精确取值 | 长度及语义 |
|---|---|---|
| `schema_version` | string，固定 `btc5m-history-closure-diagnostic/1` | 不兼容未知版本；不借用账户投影 v2 或 S3 版本 |
| `scope` | string，固定 `FIRST_OBSERVED_HISTORY_ORDER_FAILURE` | 单个原 fail-fast 首失败，不是失败全集/完整账户 |
| `order_fingerprint` | string，64 位小写十六进制 | 完整 SHA-256；不得输出原 signed hash、前缀、订单 id 或输入索引 |
| `snapshot_state` | string，`RETURNED`、`DEGRADED`、`UNAVAILABLE` 三者之一 | 原返回快照、内层错误降级快照、无可用执行快照 |
| `gate_checks` | CheckTriple | 原 history 拒绝处实际用于合取的值，不是账户成功投影 |
| `observed_checks` | CheckTriple | 排除降级默认值后的可报告判定；未知/不可用必须为 null |
| `reasons` | string 数组，非空、至多 14 项 | 仅 §5 枚举，无重复，按 ASCII 字节升序；无自由文本 |

`CheckTriple` 精确三键 `{pages_complete,accounting_complete,closure_final}`；各值只能 JSON bool 或 null，不接受整数 0/1、字符串或省略。closure_final 是原 `matches!(snapshot.closure, Closure::Final {..})`，不是“链上证明仍未关闭”；accounting_complete 必须用原方法（保留零成交例外），不重实现公式。三项均从同一订单同一原读取快照生成。

单个附件 raw UTF-8 序列化 ≤2048 字节，含附件的新 native 完整一行 JSON（不含可选末尾 LF）≤4096 字节；超限不截断。包装原 `NATIVE_STDERR_LIMIT=65536` 及读取 limit+1 不变，不要求扩大缓冲。新附件全是固定 ASCII token/hex/bool/null；对象所有层级 exact keys、无重复/未知键。§6 对无附件旧信封保持现有上限与白名单，不用新 4096 限制追溯改变旧格式。

### 4.3 可计算关联

只为诊断计算，不修改原订单输入、声明大小写/顺序或业务比较：

1. 原输入先满足已有 `0x` 加 64 位 hex 的校验；非法原 token 继续原拒绝，不“修复”后查询。
2. 令 H 为上述已校验订单 hash 的 ASCII 小写文本，**包含 `0x`**。指纹为 SHA-256 对 ASCII 字节 `btc5m-history-order-fingerprint/1` + 单个 LF + H + 单个 LF 的摘要，以完整 64 位小写 hex 输出。无 BOM、空格、NUL、账户、签名或盐；不哈希任意 error/body。
3. 操作者用相同公式在本调用原完整声明集合离线建映射；包装也须校验附件指纹恰好对应其中一个 distinct H。只作为输出来源验证，不增加查询参数或请求。相同 H 的输入重复不凭指纹新判为多个订单，也不改变原业务重复/声明校验。
4. 找不到匹配、多个不同 H 对应同一指纹、已选 hash 无效或关联不可用时不发布该附件；包装对收到的不匹配/不唯一附件按 §6 拒绝信封，不能猜测、截短或追加原 hash 解释。不得承诺密码学绝不碰撞。

### 4.4 三项实际判定、未知及组合

| snapshot_state | gate_checks | observed_checks | 解释 / 限制 |
|---|---|---|---|
| RETURNED | 三项均 bool，读取原快照后独立计算三项纯检查，不因原合取短路漏项 | 三项与 gate_checks 相同 | false 只表示原“完整/Final”判据不满足，不证明账务错误或链上可执行。已知检查未通过不等于已知根因 |
| DEGRADED | 当前原降级代码给出的实际三项均 false | 三项均 null | 这些 false 是 fail-closed gate 的保守结果；真实分页/账务/关闭观测一律 UNKNOWN，不把被替换前局部值宣传成完整判定 |
| UNAVAILABLE | 三项均 null | 三项均 null | 原 per-order 调用在返回快照前 Err；三个 gate 未取得，不能造 false。保留原 error 优先级与类别，不改写成 HISTORY_NOT_CLOSED |

RETURNED 附件须至少一项 false；三项全 true 不是该订单的闭合拒绝，不能附会为失败。DEGRADED/UNAVAILABLE 的 null 不得由包装填值。对 RETURNED 的七种非全 true 组合，要完整保留每个同时 false 的判定/谓词原因；不挑一个“主失败”覆盖其余。对 DEGRADED 的三个 false，只报告真实下层分类与 READ_DEGRADED，不生成暗示已观测失败的三个谓词原因。

多订单同时可能失败仍只报告首个**实际遇到**的失败；不重排 HashSet、不继续读取求全或求稳定首单。输入顺序改变时允许首失败对象改变；同一 hash 的指纹/字段语义必须不变，未访问订单不是已通过。若在单一订单进入前就失败，没有订单附件，原失败照旧。

## 5. 有限原因枚举与归因规则

原因是**观察到的判据或失败类别**，不是支付/资金或根因定论。枚举完整如下，不允许实现者另加字符串或任意上层透传。

| 原因 token | 唯一允许的事实来源 |
|---|---|
| `PAGES_NOT_COMPLETE` | 仅 RETURNED 且 observed_checks.pages_complete=false；该原字段还包含 matched 条件，不等于已证明网络分页缺页 |
| `ACCOUNTING_NOT_COMPLETE` | 仅 RETURNED 且原 accounting_complete()=false；不能宣称现金错误/损失 |
| `CLOSURE_NOT_FINAL` | 仅 RETURNED 且原 Final 判据=false；不等于已证明链上未关闭/仍可执行 |
| `CUMULATIVE_MISMATCH` | 原 q_before、q_after、facts.gross_q_atoms 三者比较已执行且 matched=false，不新增比较读取 |
| `PAGE_CAP_REACHED` | 精确原常量 `READ_UNAVAILABLE:PAGE_CAP` 的产生分支 |
| `PAGINATION_LOOP` | 精确原常量 `READ_UNAVAILABLE:PAGINATION_LOOP` 的产生分支 |
| `MATCH_DUPLICATE` | 精确 `FACT_INCOMPLETE:AMBIGUOUS_MATCH_DUPLICATE` 产生分支 |
| `IDENTITY_CONFLICT` | typed VenueErrorCode::AccountMismatch，或精确原 `ACCOUNT_MISMATCH:MARKET_MISMATCH` / `ACCOUNT_MISMATCH:LEG_IDENTITY_MISMATCH`；不暴露身份 |
| `FACT_INVALID_OR_MISSING` | 原 typed serde_json 解析错误；或精确常量 `FACT_INCOMPLETE:MISSING_CONTRACT_ORDER`、`FACT_INCOMPLETE:MISSING_TOKEN`、`FACT_INCOMPLETE:SIDE`、`FACT_INCOMPLETE:AMOUNT`、`FACT_INCOMPLETE:EXPIRATION`、`FACT_INCOMPLETE:EXECUTED_AT` |
| `SETTLEMENT_UNPROVEN` | 原 matched=true，chain.settled 实际返回 false；不把未调用/Err 或通用 Field::Unknown 文本归为这个原因 |
| `RPC_READ_UNAVAILABLE` | 原 RPC 边界 typed ReadUnavailable、step=rpc，且 reason 精确为 RPC_TRANSPORT / RPC_HTTP / RPC_JSON；不是所有异常通配 |
| `VENUE_READ_UNAVAILABLE` | 原 authed GET 调用边界确认的 typed ApiError 或 reqwest::Error；不能仅凭任意 Display 或字符串“HTTP”判断 |
| `READ_DEGRADED` | 原 fills 内层 error 分支确实执行并返回降级快照；不是所有 reader 错误 |
| `UNCLASSIFIED` | 已发生错误但不属于上述明确分类，或原因信息无法安全取得；不得推测 RPC/链上未闭合 |

映射只读 typed 值或匹配**完整精确常量**，禁止通配前缀/大小写形状认可，更禁止把任意 raw string 加到枚举。原 last_reason 仍可由既有逻辑私有保留，但不作为公共附件字符串字段，也不转存原始体。任意自定义大写敏感 token 同样不能通过。

RETURNED 至少包含与所有 false 对应的三个谓词 token 的相应子集；只能另加本次确实观察到的 CUMULATIVE_MISMATCH/SETTLEMENT_UNPROVEN 等。DEGRADED 必含 READ_DEGRADED，再加实际观察到的有限下层原因；安全分类失败时加 UNCLASSIFIED。UNAVAILABLE 不含 READ_DEGRADED 或三个谓词 token，含安全下层分类或 UNCLASSIFIED。**UNCLASSIFIED 不能用来清除已经确定的三判定或其它独立原因**；单个未知异常与已知另一个条件可并存，数组是去重集合，不按错误文字拼接。

## 6. 原失败链与公共信任边界

1. **fills** 在原错误被降级或返回之前，以最小受限 typed 数据保留分类与降级标志；不能把任意 `stderr/tracing/last_reason` 变成载体，不能只加日志。具体内部错误附件方式留 T2，原成功数据类型/业务 guard 不变。
2. **history** 仅对本调用已校验的声明订单，在原终止处绑定指纹及实际三 gate；允许 native 错误内部有 typed 附件，但原 Display/code/step/reason、原错误优先级不改变。上游没有快照或原因就保留 null/UNCLASSIFIED；不能补读、跳单、批量聚合或把诊断变为成功 history。
3. **native reader** 原 account_snapshot 错误出口识别受限附件，原 classify 与 Failure 字段仍按既有规则分类；附件验证失败则省略整个附件、保留原三键信封和原 exit。不打印 raw 附件/error chain 作兜底。原无投影路径必须在 write_projection 之前终止。其它成功/既有失败输出保持原字节语义。
4. **local_signer** 保留 `_native_envelope` 原单行 UTF-8、可选单 LF、无 CR/混杂日志/第二对象、重复键拒绝、code/step/reason 白名单及 `_read_failure` 原 native failure exits 约束。只额外允许 §4 的四键格式；step 必为 account_snapshot，code/reason 必在原白名单，不能靠未知 reason→UNCLASSIFIED 的旧兼容映射来接受一个新附件。严格校验版本、exact keys、全部类型/枚举、状态一致性、理由集合与原 orders 指纹关联，再放入 native_error；不扩旧原因白名单去接受下层文本。
5. 收到任一畸形/未知/超长/不一致/未绑定附件时，**拒绝整个 native 信封**，返回原 generic 外层 LAUNCH_FAILED/reconcile/READ_FAILED，不带 native_error。此为沿用原“extra field 信封不可信”的规则，不是新业务错误/exit。拒绝不是抛出 raw parser 文本；不降级捞取三字段、截断 JSON 或重试 reader。旧三键信封保持原未知 reason→UNCLASSIFIED 等兼容规则。
6. 两端只输出固定字段；禁止 URL/path/query/游标、原订单 hash/签名、JWT/API key/凭据、原 HTTP/RPC body、自由文本/Debug/trace 进入附件。原 stdout 仍 DEVNULL；不更改 RUST_LOG 等日志 env 来取证。认证只沿原受控入口，失败解析无额外资金/签名/dispatch 动作。

## 7. 可执行离线验收矩阵

以下均为后续 Implement 自测及独立 Validate 必需，不是本 T1 已运行结果。T2 给出最终定向命令/selector、隔离与 candidate 绑定；使用原 raw/synthetic transport 和受影响模块 cfg(test)，不调用网络/真实账户。每项留真实 argv/cwd/native exit、断言及未覆盖边界；不要求为每一原因全账户重放，不要求重跑旧 123/2 或旧 release。

| ID | 输入 / 实际消费者 | 必须断言 |
|---|---|---|
| HC-01 | 原 native 成功账户读取及 reader→local_signer 原成功消费者，含原合法投影 exit0 和既有 exit4/合法投影兼容 fixture | 成功对象/JSON bytes 及业务判定与既有基线相同，无诊断字段；原调用/签名/资金动作计数不增加 |
| HC-02 | 原 history guard：pages/accounting/Final 各单独 false、所有组合（七种），另全 true 正控；accounting 使用原方法，含零成交已知零字段例外 | 每种 gate/observed 三项精确、同时失败不覆盖；原拒因/exit4/无账户投影；全 true 不得生成失败附件。单元可构造执行快照，但至少一正一负需贯穿原 history 的 raw 读取消费者 |
| HC-03 | 原 fills 错误降级路径：page cap、cursor loop、duplicate、typed venue read、typed RPC read、typed/精确字段错误和未分类错误；原 ChainRead::settled 返回 false、matched=false 的非异常路径 | 降级 gate 三 false/observed 三 null、READ_DEGRADED+准确有限分类；未分类不伪称 RPC；非异常谓词与具体观察并存。覆盖可分层，不需每类都跑全账户 |
| HC-04 | 原 per-order 快照前 Err、首个订单前失败、旧三键 reader、缺附件、原因不可用 | UNAVAILABLE 三 gate/observed 均 null（若有合法订单附件）；无订单不输出指纹；缺附件不填 false/零。原错误优先级/code/step/reason/exit 不变，不强改为 HISTORY_NOT_CLOSED |
| HC-05 | 两个不同已声明 synthetic hash、大小写变体、完整 50 声明 fixture（非真实账户），输入顺序变化、两个失败订单/同单多条件；非本声明指纹及歧义映射校验反例 | 固定域/包含0x/LF 的 full SHA256 双端一致；同 H 同指纹、关联唯一，未访问不是通过；不依赖第 N 项定位/稳定首单；不缩声明或新增查询。注入歧义只测试校验器，不伪称真实 SHA256 碰撞 |
| HC-06 | 在下层 error/body/context 注入明确 synthetic 敏感标记、URL/query、令牌/JWT/身份签名、任意大写 token；经原 fills/history/classify/public_json 与 wrapper 失败消费者 | stdout/stderr 公共 JSON、Failure.result、无成功输出文件均无这些标记；只出现有限枚举或 UNCLASSIFIED；原 last_reason 不外溢。不以擦掉标记后的任意串替代 strict schema |
| HC-07 | 真实 reconcile_account 包装入口；附件未知/缺键/多键/重复键/版本/枚举、bool↔int/null/字符串错型、非法指纹、未声明指纹、理由重复/乱序/不一致、2048/4096/65536 边界与超限、混杂日志/多 JSON/非法 UTF-8、超时/未知退出码/伪 stdout | 合法新旧信封精确透传；非法附件拒绝整个信封只留原 generic failure；无截断/捞取/补读。限长按实际 UTF-8 字节检查，bool 不接受 int。负例不增加 subprocess/keyring/API source/签名/资金/dispatch 次数；解析器纯测试这些调用为0，入口测试只允许原有固定一次 reader fake 调用及既有认证加载，不得附加调用 |
| HC-08 | 原 reader account_snapshot 无成功投影的 native 失败→stderr→原 _read_failure/reconcile_account，使用原 raw transport/真实错误传递；不是仅 mock whole-native 成功 | 原 native exit4、code/step/reason、外层 Failure.exit_code=1及无 projection；附加 typed 信息穿过真实接缝，不丢在 account_read_error/classify 中；不触发资金/订单签名/dispatch，不继续余单 |
| HC-09 | 最终候选受影响 fills/history/reader cfg(test)、原 test_reconcile_failure 及必要身份/readonly 回归 | 成功/失败/旧白名单及严格解析无回归；原 current_takeover/风险消费者仅按真实影响定向验证，未变证据限定复用。不得用新 mock 避开原调用链；不重建旧能力或声称账户/生产通过 |

拒绝负例必须断言预期 typed/canonical 出口，不能“任意非零即通过”；未执行不得记 PASS。根 tests 仅跨模块/脚本集成；模块单测 colocate 到 §3 相应叶。受影响 lib cfg(test) 可编译是编译证明，不等于业务全矩阵或真实账户 E2E。

## 8. 制品与一次真实核验的阶段边界

候选离线独立 PASS → 主控签收 → **对应只读诊断新制品/pin** 落地并独立核消费者 → 一次有界真实账户定位，四项结论分别记录，不能相互替代。本卡不执行任何一项。

Design 必须沿真实 `reconcile_account → RECONCILE_BINARY/SHA256 → btc5m_reconcile` 以及原 public_identity 输入绑定确定精确构建/包装/pin 闭包，列清必要的制品与源码身份及未影响项。**仅诊断制品，不默认重建 `polymarket-toolkits`、改 LIVE_BINARY 或四 pin 全体。** 但不允许省略确实受影响的源身份/pin 约束；若最小闭包超出获批只读范围，先报告主控，不静默放宽身份校验。旧 reader 制品和旧 PASS 保留，新制品不得覆盖冒名复用。

真实读取沿原受控认证与完整 50 声明，不调用固定三单旧桥作任意 hash 入口；读取预算、认证步骤、错误即停/不原样重复、证据脱敏由主控执行卡冻结。一次诊断没有命中附件、发现新故障或仍 UNCLASSIFIED 都是真实可接受调查结果，不能重试求绿或承诺定位成功。即使得到指纹/三判定，也不自动完成原正式双读、有效 S3/来源/人工责任、seed 或生产准入；无生产 GO。

## 9. 授权、风险与未完成项

只允许 T1 写本 RFC/SPEC 两文件；后续 Design/Implement/Validate 和落地均由主控按任务图组织，本卡不派下游。不改 07-007/旧报告或上述既有 dirty；禁止 Git 写操作、依赖升级/无关重构、Hermes/其它平台/profile/fallback/权限/凭据/调度修改、生产 DB/schema、任何交易/撤单/兑付/转账/实盘启动。不重放旧被拒聚合 hash/分类审计；安全拒绝按动作级停止，不能换工具/执行者绕过。

T1 未决需求 blocker/major/minor：0/0/0；这仅为本文需求/I/O收敛，不是候选验证。T2 必须解决的实施设计项：受限 typed 附件的具体内部形状与跨 crate 边界、fills G3 局部处理/最终 allowlist、精确受影响测试命令、真实只读制品/pin/public_identity 依赖。实际失败订单/根因、当次真实三判定/账户准入、正式双读/seed及生产均未验证；未知不清零、不承诺准入通过。模型来源在 Kanban 按实际 session checkpoint 交接，task override 不冒充 fallback 全会话证明。
当前账户准入保留 `NOT_ESTABLISHED`，生产保留 `NOT_AUTHORIZED/HOLD`；旧拒绝/FAIL 不删除、不改写为 PASS。本 T1 无新增账户事实，不改变上述状态。

## 10. 版本记录

| 版本 | 日期 | 变更 |
|---|---|---|
| V1.0 | 2026-12-05 | 冻结单一失败附件、域隔离指纹、gate/观测双三元组、有限原因、严格包装与 HC-01..09；保持 07-007 行为及历史证据 |
