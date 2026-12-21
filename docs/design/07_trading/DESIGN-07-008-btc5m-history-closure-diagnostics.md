# DESIGN-07-008：BTC5m 历史闭合失败 typed 诊断与只读制品闭包

## 元数据与结论

| 项 | 值 |
|---|---|
| 版本 / 日期 | V1.5；2026-12-21，Asia/Shanghai（UTC+08:00） |
| 来源 | [RFC-07-008 V1.4](../../rfc/07_trading/RFC-07-008-btc5m-history-closure-diagnostics.md) §1–6、[SPEC-07-008 V1.5](../../spec/07_trading/SPEC-07-008-btc5m-history-closure-diagnostics.md) §1–9；原 T2 t_53073693、主控 #5712，T1 独审 t_25647f44/run4867 仍绑定当时版本及摘要。HC-03 例外据 t_30dd5ef9 #5716–5719；身份校准据 t_8f6705ff #5734、#5735 |
| 继承 | [Design-07-007 V1.81 含至 E11 的补记](DESIGN-07-007-btc5m-live-parity-and-operations.md)及 SPEC §2 现行约束；不改历史，不解除 `INCOMPLETE_NOT_FOR_RELEASE` |
| 阶段 | 本次只同步三份契约，BOT 全只读，待主控复核及契约独审。§2–3 及 §5 原采纳要求仍作验收依据，非重做指令；续作写域仅见 §4，不代表放行 |
| 工作区 | `/home/pascal/workspace/yquant-investment`；下文 BOT 相对路径均基于 `skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits` |
| 状态 | 实际失败订单、当次三判定及根因未知；账户 `NOT_ESTABLISHED`，生产 `NOT_AUTHORIZED/HOLD` |

**决策：** 对已取得 typed 调用方的请求错误，采纳前 reader 能发原因但旧门会丢掉合格的历史附件；Python 旧词表又会把三键新原因降级。只在这两端识别增量语言 R，保留三键；仅历史逐单 R 可新增同次合法第四键。不改读法、不重开迁移。正式候选独验、主控签收后才可构建普通 `btc5m_reconcile` 并更新 reader 两 pin；落地后再独验，绝不重建主交易或自动读账户。

## 1. 基线、真实缺口与不变项

唯一入站及预定构建基线（§5 HC-09 独立期望）：ROOT main `8aa395d91d32396ea995ad22636585a13d7d8865`，BOT main `3e1f0c956e189a03ceb5a3c9f1c65d147b6013c7`；ROOT HEAD 与索引的 BOT gitlink 均须等于该 BOT 提交。HEAD 不是工作树摘要，再漂移即停报。

原 ROOT `454bb1be536fbc28242950522e338d091ef8ad20`、BOT `8bac221a0494c254e98d3ab6c2a1f8bad56a3356` 是历史身份，不再用于 HC-09。原采纳行号仍指当时补丁前；§5.4 行号指本次修前。HC-01 仍取原 BOT 四件前像（§5.3）。旧 current takeover 离线和落地证据见 RFC §2；不重建、不重跑旧 123/2 或旧 release。

2026-12-05 是 native 4 `RECONCILIATION_REQUIRED/account_snapshot/RECONCILIATION_REQUIRED:HISTORY_NOT_CLOSED`，2026-12-18 单读是 native 3 `READ_UNAVAILABLE/account_snapshot/UNCLASSIFIED`，均无投影，外层 `LAUNCH_FAILED/reconcile/READ_FAILED`、exit 1。后者不证明进入 history、具体订单、HTTP 502、超时、认证或 NON_ATOMIC_CASH。保留原完整 50 声明，不按历史 40/7/3 分类删单，不重算旧聚合 hash/分类审计。只用 synthetic，既有单读额度已尽。

隔离证据目录 `data/reports/2026-12-19-btc5m-read-diagnostic/evidence/`：[diagnostic.patch](../../../data/reports/2026-12-19-btc5m-read-diagnostic/evidence/diagnostic.patch) SHA256 `ffd6656fd73798a7f2ff8e89ebd977c4f39efdb0de9cc126f05e3c41bc00d31a`、[四对摘要](../../../data/reports/2026-12-19-btc5m-read-diagnostic/evidence/implement/checks.md) :7–10、[独验](../../../data/reports/2026-12-19-btc5m-read-diagnostic/evidence/validate/report.md) SHA256 `f8fc5d94700dc6981c69624ba105bb51776e265aa27fdeeca9b9658a2d9c489b` :20–42。左列为 T1/T2 共享前像，右列是 t_6c11871a 的 `PASS_OFFLINE_DIAGNOSTIC_ONLY`，未验旧 HC-09、单独 bin 测试或普通制品。报告 :55 对前驱的推论不采纳（§6）；不改原报告。

run4870 共享候选另见 §4。开发自测 `lib history_diagnostics_tests` exit 101（31 passed / 1 failed / 5 ignored / 895 filtered）：HC-03 健康双读快照相同，各 12 次调用仅回执次序 2→1 与 1→2 不同。保留该 FAIL；源码解释为何可能异序，不证明历史基线实跑失败，不得反复运行直至同序，也不得凭本修订改判。

原公共签名 `local_signer.reconcile_account(config, rpc_url, orders, output, *, environment, observation_intent=None)`、固定 argv/路径规则、认证来源、300 秒 timeout、stdout DEVNULL、读取 limit+1、错误优先级、原 HashSet 迭代及 fail-fast 全不变。无新增配置、参数、生产 env 开关、查询入口、网络读取/重试、全局可变旁路或缓存。资格/K0/2000bps/B/S3/F2/Q1/claim/latch/发送门/资金/账务提交及正式双读/seed 不变；不恢复旧 13 完整付款 proof，不填 S3 或清 HOLD。

## 2. 精确 typed 形状与跨 crate 边界

### 2.1 单责模块与可见性

下列均已存在，只读复用 `src/service/predict_fun/account/history_diagnostics.rs:9–194`。不改 `ExecutionSnapshot`、`VenueError`、模块可见性、schema 或依赖。

- reader 通过 `from_error(&anyhow::Error) -> Option<&DiagnosticV1>`、`DiagnosticV1::to_public_value(&[String]) -> Option<serde_json::Value>` 只读提取、验证和序列化；字段私有、无任意 JSON/文本构造器或公共 Deserialize。
- 内部 `CheckTriple { pages_complete: Option<bool>, accounting_complete: Option<bool>, closure_final: Option<bool> }`、`SnapshotState::{Returned,Degraded,Unavailable}`、`DiagnosticReason` 的 14 个固定变体，使用 serde 的精确字段/token；不以 String 表示任意原因。
- `OrderReadNotes { degraded: bool, reasons: BTreeSet<DiagnosticReason> }` 及构造/附加/分类函数仅 `pub(in crate::service::predict_fun)`。集合最多 14 项；序列化显式按 token 的 ASCII 字节排序，不能依赖 enum 声明顺序。
- notes 在一次 per-order 调用栈上新建，经 `&mut` 传入，返回后只用于同一订单。无 raw error/body/hash/账户/URL 字段；不放到 trader、handle、线程局部或全局。旧 `last_reason` 原行为保留，但不读取它来分类、复制或发布。
- 指纹纯计算复用 `account/manual_restart_1d6a.rs::sha256_hex`（现有 `pub(in account)` 的纯 SHA-256）；诊断叶处于其可见边界内，不改该文件、不复制算法、不加依赖。该复用不调用 restart/付款/资格逻辑。

### 2.2 wire 合同逐字绑定 SPEC

信封只允许 `{code,step,reason}` 或 `{code,step,reason,history_closure_diagnostic}` 两个 exact key set；附件可缺但不可 null。附件 exact keys 为 `{schema_version,scope,order_fingerprint,snapshot_state,gate_checks,observed_checks,reasons}`；两个 triple 各为精确 `{pages_complete,accounting_complete,closure_final}`。所有层级拒重复/未知/缺键；bool 不接受整数、字符串或缺省值。

固定版本 `btc5m-history-closure-diagnostic/1`、scope `FIRST_OBSERVED_HISTORY_ORDER_FAILURE`；状态只取 `RETURNED/DEGRADED/UNAVAILABLE`。原因只取 SPEC §5 的完整 14 项：`ACCOUNTING_NOT_COMPLETE`、`CLOSURE_NOT_FINAL`、`CUMULATIVE_MISMATCH`、`FACT_INVALID_OR_MISSING`、`IDENTITY_CONFLICT`、`MATCH_DUPLICATE`、`PAGES_NOT_COMPLETE`、`PAGE_CAP_REACHED`、`PAGINATION_LOOP`、`READ_DEGRADED`、`RPC_READ_UNAVAILABLE`、`SETTLEMENT_UNPROVEN`、`UNCLASSIFIED`、`VENUE_READ_UNAVAILABLE`。非空、去重、ASCII 升序、至多 14 项，无自由文本。

只为诊断对已经通过原 `0x[0-9a-fA-F]{64}` 校验的 H 取 ASCII 小写（保留 `0x`）；完整指纹为 `SHA256(ASCII("btc5m-history-order-fingerprint/1") + LF + ASCII(H) + LF)` 的 64 位小写 hex。无 BOM/空格/NUL/盐/账户。hash 不规范不发布附件，绝不修复原输入后查询。原业务大小写比较、顺序、重复声明规则不变。

native 和 wrapper 都用本调用完整声明内 distinct H 核对恰好一个关联；重复同 H 不构造第二订单，两个不同 H 的同指纹关联视为不可用。碰撞反例通过校验器依赖注入测试，不伪造真实 SHA-256 碰撞；注入仅 cfg(test)/Python monkeypatch，不是生产查询能力。

| 状态 | gate_checks | observed_checks | reasons 一致性 |
|---|---|---|---|
| RETURNED | 原 snapshot.pages_complete、原 snapshot.accounting_complete()、原 Final matches，均 bool | 完全相同；必须至少一个 false | 恰含每个 false 对应的谓词 token，不含 true 对应谓词或 READ_DEGRADED；其它原因只可来自本调用已执行分支 |
| DEGRADED | 原降级快照的三 false；仍实际计算原方法，不硬造账户结果 | 三 null，不发布降级前局部值为完整判定 | 必含 READ_DEGRADED 与安全下层原因；不可含三个谓词 token；无法安全分类加 UNCLASSIFIED，已知独立原因不丢 |
| UNAVAILABLE | 三 null | 三 null | 原 per-order Err 类别不变；安全下层原因或 UNCLASSIFIED；不含 READ_DEGRADED 或三个谓词 token |

RETURNED 的七种失败组合独立计算全部纯检查，保留零成交已知零字段但 VWAP unknown 的原 accounting_complete() 特例；不自行重写公式。DEGRADED/UNAVAILABLE 不推论真实分页缺页、现金错误或链上可执行。缺整个附件表示诊断不可用，三项都不可推断。

## 3. 原接线、短路与错误保真

### 3.1 fills 现状（不改）

`fills.rs:1148` 已是 `read_order_execution` 薄包装；`fills/history_execution.rs:10–214` 是唯一 `read_order_execution_observed(hash,bound,&mut OrderReadNotes)` 主体。history 直接传入同单 notes；其它调用方丢弃 notes。

保持 generation、before GET、binding/identity、所有 match 页、after GET、chain_read、settled、closed、finish_fill_read 和降级处理的原顺序；以下均为已执行点的观察，不新增求值：

| 原分支 / 实际来源 | 记录规则与必须保持的短路 |
|---|---|
| 原 `q_before == q_after && q_after == facts.gross_q_atoms` 比较 | matched=false 原位记 CUMULATIVE_MISMATCH；**仍执行原位置的 chain_read**，不能因为 mismatch 新跳过它；settled/closed 仍被原布尔条件短路 |
| 原 matched/settled 的 OR 短路表达式 | 只对 matched=true 且 settled 实际 Ok(false) 记 SETTLEMENT_UNPROVEN；未调用或 Err 不记。可用局部变量/等价 if 保持相同 await 序列；随后原 closed 仍按原条件执行，不因 settled=false 新跳过 |
| page cap、cursor loop、duplicate、MARKET/LEG conflict、EXECUTED_AT 等原本地产生点 | 原位赋对应枚举后继续返回**原错误**；精确常量对应 SPEC §5，不新造错误码 |
| 原 authed GET 的返回边界 | 在 `?`/account_read_error 擦除前，只凭 typed ApiError/reqwest::Error 记 VENUE_READ_UNAVAILABLE；typed serde_json::Error 记 FACT_INVALID_OR_MISSING；不得从 HTTP/body/Display 前缀归类 |
| 原 RPC 返回 Err | 只接受 typed ReadUnavailable、step=rpc、reason 精确 RPC_TRANSPORT/RPC_HTTP/RPC_JSON 为 RPC_READ_UNAVAILABLE；其它 RPC-like 文本为 UNCLASSIFIED |
| bound/本地解析/own_legs 等 | typed AccountMismatch 或 SPEC 完整精确本地常量映射；本地常量只在对应本地调用返回边界认可，不扫描任意外部 context/body；未覆盖类型/常量为 UNCLASSIFIED |
| 原内层 `if let Err(error)` | typed AccountMismatch 仍立即 Err，不降级；其它错误仍原样降级，notes.degraded=true，保留此前已记录独立原因并补安全分类；不续读 closed/余页/其它订单求原因 |

matched=false 的 RETURNED 可能同时带三谓词与 CUMULATIVE_MISMATCH；若之后原 chain_read Err，必须是 DEGRADED+READ_DEGRADED+CUMULATIVE_MISMATCH+实际 RPC/UNCLASSIFIED，而非宣传先前局部判定。settled=false 后 closed 仍可能给 Final，因此不得把 SETTLEMENT_UNPROVEN 一律改写为 closure_final=false。identity 早退则 UNAVAILABLE，原错误类别优先。

### 3.2 history 绑定与附件生命周期

`account/startup_history.rs:746–895` 已在原 HashSet 单次迭代、声明 membership 与 history_proven 复用之后创建 notes；逐单 GET、缺缓存市场 GET 和 observed Err 分别在 :765、785–788、880 投影 `HISTORY_ORDER`，在此之前记录 typed 来源；本地缺字段/market/金额/expiration 原错误不变。

- per-order Err：以同一个已声明且校验有效的 hash、notes 原因生成 UNAVAILABLE，在返回该原错误前挂附件。不要将其替换为 HISTORY_NOT_CLOSED。
- 返回快照后，原拒绝处取三项纯检查；任一 false 时使用原 `anyhow!("RECONCILIATION_REQUIRED:HISTORY_NOT_CLOSED")`，只增加 RETURNED 或 DEGRADED 附件。原 totals 更新/history_proven 写入仍在 guard 之后；不能先提交再报错。
- 单个订单进入前的全局历史分页/未声明错误不附订单指纹；guard 后的其它聚合/总量错误不伪装成该订单三 gate 失败。全 true 不创建附件。
- 只保留第一个实际失败订单；不排 HashSet、不读余单、不把未访问项列为 PASS。诊断计算/序列化失败则不附加，原失败仍返回。

### 3.3 anyhow 与脱敏投影的精确适配

内部私有 `HistoryFailureContext { diagnostic: DiagnosticV1, legacy_display: String }` 仅为 anyhow typed context；`legacy_display` 是**原 error.to_string() 的 Display 保真副本**，不是分类来源、诊断字段或 public JSON。自定义 Display 逐字输出该原 Display；自定义 Debug 不输出此副本或原原因。仅用 `error.context(context)`，不把错误格式化再 `anyhow!(...)`、不替换根错误；anyhow 对 context 和根类型的 downcast 均须保留。内部副本不持久化、不日志输出，不能作为公开降级兜底。

`request.rs::account_read_error` 先借用并 clone 同一个不可变 DiagnosticV1，再执行**原有** typed 投影决策。遇原 VenueError 克隆、ApiError/reqwest/serde 转安全 VenueError 时，旧 raw cause/context 仍剥掉，再以投影后安全错误的原 Display 重挂该附件；无附件路径逐字保持原行为。原 unknown 返回分支若已有 context 则原样返回，不重复挂。原 reasons/status/operation/错误优先级不变；不能从安全化后的 String 反推下层原因。

`request.rs:215–232` 已先保留 VenueError；否则 ApiError 只投影整数 status，reqwest::Error 只给无状态原因，serde 仍是原 FactIncomplete，未知原返。OP 对应 `account.rs:342,388` OPEN_ORDERS、POSITIONS；`account/startup_history.rs:668` MATCHES（全局页）、§3.2 HISTORY_ORDER；`predict_fun.rs:892,915` SETTLEMENT_MARKET、SETTLEMENT_CATEGORY；`account/runtime_claims.rs:792,990` ACCOUNT、RUNTIME_ACCOUNT。不是端点枚举；无状态不能推出超时。保留 `CashObservationPending/PositionLag` 原例外。核投影前 Display/downcast、投影后 typed 字段与附件、无附件原链长、已剥离的 body/context 不在 Debug/chain 复现。

`runtime_claims.rs:773–796` join 仍是 positions 成功才读 history，与 open_orders、account、chain 并行；取错严格 positions → open_orders → account/身份 → chain → history，非完成先后。ACCOUNT 只处理 account 腿，外层 RUNTIME_ACCOUNT 不覆盖内层 typed 错误。不借并发失败的状态、附件或指纹；只解释原本被返回的错误。

### 3.4 reader：原分类与发布资格分开（SPEC §6.1–6.2）

`run:689–704` 的 prepared（`observation.rs:163–189` 的 observe/read_for_reconcile）与普通 account_snapshot 两处 map_err 已共用 `account_snapshot_failure(&error,&args.reconciled_orders)`，失败在 after head、verify、write_projection 之前返回。`main:709–750` 仍按原 exit 写失败单行 stderr；不动成功与合法 incomplete 投影（后者可有多行 stderr）。不改其它 classify 出口。

**双端同一语言 R**：§3.3 八个 OP 之一逐字接 `_READ_UNAVAILABLE`，到此结束或再接一次 `_HTTP_` 与恰三字节 ASCII `[13-5][0-9]{2}`（100–199、300–599）。Rust 对原串分解后全量匹配 OP 和余串字节，Python `_account_read_operation` 用 `re.fullmatch` 和 `[0-9]`；不 trim、折大小写、补零、用 Unicode 数字、子串或任意大写形状放行。R 不并入旧词表或附件 reasons。

**顺序不可交换。** `Failure::new:109` 已 sanitize（:171–183 会 trim，非法或超 96 字节变 `UNCLASSIFIED`）。不能照搬 patch:8–33 的 HISTORY_ORDER 特判再对清洗后串 split：如 POSITIONS 携带全角状态和真附件会误入旧 `UNCLASSIFIED`。在 :229–247 按下列互斥分流，初始附件 None：

1. 先借同一 `error.downcast_ref::<VenueError>()` 的原 code/step/reason（`src/service/venue.rs:741–749` 构造未清洗）；仍以原 `classify(error,"account_snapshot")` 一次确定优先级、公开 code/step/exit，不从链另找更好看的错。只有原 reason 全匹配 R，typed code=ReadUnavailable、step=所解 OP、原串逐字等于 failure.reason、公开 `READ_UNAVAILABLE/account_snapshot/3` 全成立才认 R。此分支直接结束，不再走旧门；其它七 OP 必三键。
2. 对已证 HISTORY_ORDER R，只用同一 `from_error(error)` 的首失败附件，经 `to_public_value(declared)`（:142–165，含 §2 全部条件、唯一指纹与 2048 限长），状态 `UNAVAILABLE`、六值 null、reasons **包含** `VENUE_READ_UNAVAILABLE` 才必须原样带出。不能要求恒为单项，不能按 R 生成或跨次缓存。缺失、状态错、缺该原因、未声明或歧义只省附件，已证 R 不降级。
3. **伪串先终止，不能转旧门。** typed 原串与投影不等（含 trim 成合法词或 sanitize 回落）、R 任一绑定错，或未命中合法旧来源的候选串：仅设 `failure.reason=UNCLASSIFIED` 并立即返回三键，保留原 code/step/exit。无 typed 时，Display/context 即使逐字为 R 也不授权。沿 :205–225 原循环携带局部来源位（原词逐字相等、固定映射、无 token 兜底、疑似请求被跳过）；仅 account_snapshot 出口消费，原 classify 其它调用只取原 Failure，不重扫链或留存原文。sanitize 跳过含 `_READ_UNAVAILABLE` 的畸形 context 时标记拒挂（只作否决，不据此认 OP）；若原选择为下层精确旧词，仍保留该原因，不接借来的附件；若全链原本无可分类 token，保持原 `READ_FAILED`，也不借伪串挂附件。普通无 token 兜底同旧路。
4. **旧路**：精确旧常量和原固定映射保留三键语义；按原生产点有限常量核对，除 :233–239 外如原 RPC/账户/分页/声明/拒绝常量、`Refusal::code()`、typed serde 的八个精确 `OP_FACT_INCOMPLETE`（FactIncomplete、step 同 OP）等只走原路径，不把任意大写文本、任意 OP 后缀或新 R 当作旧词。`CONTROLLED_MODE`、`PUBLIC_CONFIG` 仍只保留原固定投影。旧附件资格仍仅原 :233–239 `known_reason` 精确成员和原合法附件，保留合法字面量 `UNCLASSIFIED` 与原无请求伪串的 `READ_FAILED` 分支；绝不用更大的 Python 集合作附件门。旧三状态不套第 2 条。旧合法来源无法无损区分即停报，不改通用 sanitize 或错误算法。
5. `Failure::public_json:148–157` 仍只发 §2 两种键集。复用已校验值（私有 Option 可直接承接 `to_public_value` 的 Value，:100/110/150/243 为局部接点，不加公共字段），避免二次序列化 unwrap；序列化失败或全行 UTF-8 超 4096（不计末 LF）回原三键，绝不截断、panic、改 exit 或补读。

### 3.5 Python：先判整包，再决定是否附 native_error（SPEC §6.3–6.4）

`reconcile_account:608–620` 先按原 exit 0/4 和合法 `read_only` 文件返回；走失败分支才传**本次完整 orders** 给 `_read_failure(result,_read_stderr(stderr_file),orders)`。外层恒 `Failure("LAUNCH_FAILED","reconcile","READ_FAILED")`、exit 1。以下“整拒”就是仅此外层三字段，不带 native_error；“保留”仅增加 `native_error={原解码字段及真实 native_exit}`。无结果、超时、信号、捕获异常、非 `type(exit) is int`（含 bool）或不在 `{2,3,4,5,64}` 均整拒。

`_read_stderr:633` 仍读 limit+1；`_native_envelope:503` 先核非空 bytes、≤65536（含可选单末 LF）、严格 UTF-8 单行无 CR、单一 JSON 对象、无日志/拼包、任意层无重复键/credentials/非有限常量；§2 exact 键集，前三值 string，code/step 在原 `NATIVE_CODES/NATIVE_STEPS`，否则整拒。四键另核去单 LF 原行 ≤4096、`_diagnostic_span_bytes:479` 按 raw_decode 的原值 UTF-8 span **1..2048**（含内部空白与转义，不重编码为紧凑 JSON，0 不是成功）、`_history_diagnostic:427` 的全 schema/状态/本次关联。json.loads 和 span 取值两处均就地处理解码、类型、索引及 RecursionError，失败整拒；不透异常。三键不套 4096。

| 通过共同门后的原值 | 三键 | 四键（附件共同校验通过） |
|---|---|---|
| 原 `NATIVE_REASONS` 字面量 | 保留 | 仅 step=account_snapshot 保留，否则整拒；沿原合法退出码 |
| R，READ_UNAVAILABLE/account_snapshot，exit 3 | 保留，含缺附件的历史请求 | 仅 HISTORY_ORDER 且满足 §3.4 第 2 条全部可见条件才保留，否则整拒 |
| R，同一正确 code/step，合法 exit 非 3 | 整拒 | 整拒 |
| R 配其它已知 code/step，或未知/畸形字符串 | 保留 code、step、合法 native_exit；仅 reason 降 `UNCLASSIFIED` | 整拒 |

实现按 patch:52–107：仅在正确 code/step 识别 operation，四键在映射前判原值；`_read_failure:662–665` 仅对仍保留 R 的结果要求 exit 3，避免把已知错配三键也整拒。Python 不能独立证明 Rust 的 typed 来源，故两端都验。整拒不捞尾行、抢救三字段、改信 stdout 或追加调用。两端均禁止原 hash、签名、身份、URL/path/query、游标、JWT、令牌、凭据、HTTP/RPC body、last_reason、自由文本、Debug/trace 或错误链进入公开失败输出。

## 4. 最终离线 Implement allowlist、局部 G3 与顺序

下表为原四件采纳范围（BOT 相对路径），数字为采纳前 → 隔离补丁 / 最终 `wc -l` 总上限，含测试和落地差量，不是配额。实际共享行数见 SPEC §3。**run4870 后像保留为历史；至 HC-09 A 结束，前三件仍按表中摘要冻结，第四件仅有下述两个字面量例外。** 既有专项上限和 G3 不变，不挤行、删断言、改无关格式求绿。

| 真实判定点 | 行数 | 原采纳要求 | 验收 | run4870 后像 SHA256 |
|---|---|---|---|---|
| `src/bin/btc5m_reconcile.rs` :148–157,189–247 | 1184 → 1213 / 1250 | 原 gate 只有旧词；采纳 patch :3–45 的请求分类，按 §3.4 改用原值互斥门和来源标记，复用原两出口和测试桥 | HC-01/04/06/08/09 | `a0a33a35e303d6a199423cb259e4353a0cf8a94afa2513ec89935a746e0cb2bc` |
| `tools/predictfun/local_signer.py` :479–546,662–665 | 824 → 843 / 1050 | 原三键丢 R、四键拒 R；按 §3.5 仅补精确解析、递归/取 span 失败关闭及 exit 门；此时不改 pin | HC-01/05/06/07/08/09 | `f91e30c464f03cdf58ad80f5ecde0161433e9afcdb1f3b7283565d34b98f0232` |
| `src/service/predict_fun/account/history_diagnostics_tests.rs` :154–168,192–210 | 227 → 357 / 1000 | 只替换 unavailable 旧负断言；吸收 patch :111–253，补来源、附件独立反例及新真子进程，不动原两失败探针 | HC-06/08 | `042c214585801c3ee804b0f4ee50b66112a9af3d0726e2cb45d12e1e32159944` |
| `tools/predictfun/tests/test_reconcile_failure.py` :829–915 | 915 → 1090 / 1150 | 复用原派发，吸收 patch 增量，参数化补齐 §3.5 矩阵；当时替换的双 HEAD 已过期，右列也是本次修前值，非修后值 | HC-06/07/08/09 | `318dfb9a77031c5065f01fd5a694d3ae7ece3ee983bc1fb007fe02231c9d05c8` |

保留 §1 基线、隔离补丁四对 SHA、hunk 归属、HC-06/07/08 历史 RED、HC-09 前提替换及 §3.4–3.5 采纳差异、逐件偏离理由和前后摘要/行数供核验，不重做四件或历史 RED。相同补丁或相同 HEAD 不代表相同候选。

第五件 `src/service/predict_fun/fills/history_diagnostics_tests.rs` 的 §5.2 HC-03 例外已实施：历史修前 202 行，SHA256 `d56f89be3d84e043cfa51ac5faa0e6dcc4744df6dc778fef0a7d0d2061cdd1c6`；现按修后 252 行、`707d48a211189ac6b1fba472db6716c0d94cbc3ed163bdf855f25819f303018d` 冻结，不重开。

**正式候选后续唯一写域**：developer 核五件修前身份后，仅按 §5.4 替换第四件 :908–909 的两个期望字面量，保留其余全部字节。记录精确差量和修后实算 SHA256（待重算，仍为 1138 行），自检后交独验。以修前原件仅施加该两处替换比对修后全文；不得沿用历史摘要作修后期望。另四件逐字不变。

其余文件零差量，包括 §2–3.3 的生产者、`src/lib.rs`、startup_history_tests、Cargo.toml/lock、control/launch、配置、固定三单旧桥和全部历史前驱。只读不等于授权读取秘密、生产 guard/activation 或私有数据。后续落地仅 §6 指定制品、构建证据和 reader 两赋值；越界先停。

## 5. 可执行 HC-01..09：原入口、selector 与隔离

### 5.1 原 native 与 Python 联通，不把 mock 当 E2E

`account/history_diagnostics_tests.rs:9` 和 `src/lib.rs` 既有 cfg(test) 自别名将**实际 reader 源**编入 lib-test。`native_reader::hc_failure` 调原 `account_snapshot_failure`、`public_json` 和 exit，probe 用该值 eprintln、按实际 exit 退出。没有生产注入参数、复制分类器、手写信封或 mock 最终结果；不是执行普通 main、prepared 认证或完整现场。两处 map_err 做源码核对，另跑独立 bin 测试组。

以下为五个 exact ignored selector，统一前缀 `service::predict_fun::account::history_diagnostics_tests::`。前三个失败探针均从 `fills/history_diagnostics_tests.rs:32–92` 的 `raw::history_fault` 走 `historical_trader("history_settled_zero")`、实际 `trader.account_snapshot()`、原并发与 history。目标是夹具的取消零成交 `hashes[1]`，不是 HashSet 的第二次访问；不改全局 matches 或账户响应。

| selector 后缀 | Python node / 注入点 | 必验结果 |
|---|---|---|
| `hc08_native_failure_probe_returned` | `test_hc08_native_history_failure[returned]`，精确订单 GET status=OPEN | 原 4、HISTORY_NOT_CLOSED、RETURNED |
| `hc08_native_failure_probe_degraded` | 同函数 `[degraded]`，该单 filtered matches cursor loop | 原 4、HISTORY_NOT_CLOSED、DEGRADED；不把内层降级转成 R |
| `hc08_native_failure_probe_unavailable`（新增） | `test_hc08_native_history_unavailable`；仅精确订单 GET 抛 ApiError BAD_GATEWAY 和 SENTINEL，先于 execution，非 filtered `venue` | 原 3、`READ_UNAVAILABLE/account_snapshot/HISTORY_ORDER_READ_UNAVAILABLE_HTTP_502`，UNAVAILABLE，六 null，reasons 恰 `[VENUE_READ_UNAVAILABLE]` |
| `hc01_native_projection_probe_complete` | `test_hc01_projection_compatibility[False]`，未注错健康快照 | exit 0，合法 complete 投影 |
| `hc01_native_projection_probe_incomplete` | 同函数 `[True]`，仅置所得 snapshot.positions_explained=false | exit 4，合法 incomplete 投影；不走失败解析 |

原 `reader()` 固定测试文件与假 key、合成公开配置和 API 输入，`hc_call → reconcile_account`，仅 `hc_dispatch:839–858` 在 spawn 边界检查原 argv 前七项、cwd、stdout DEVNULL、假 key、timeout=300、check=False 后转发给真实 fresh lib-test（probe timeout=60，无认证环境）。`HC_PROJECTION_OUTPUT` 仅测试传文件路径。真实 stderr 直入同一文件；仅用真实进程退出码。每例 `len(records)==1`，记录 selector、ELF SHA、cwd 和 exit。setup 可有合成 POST/签名（fills.rs:1814–19），诊断前取 `raw::actions` 检查点，此后 posts/signs 增量均零，零交易派发，不能把一次 reader 派发说成零或把 setup 说成真实交易。

三项 HC-08 均须原生单行四键、外层 `LAUNCH_FAILED/reconcile/READ_FAILED` exit 1、无成功文件；两个 4 的完整三字段见 §1 第一例。Rust 用真实夹具两声明，Python 按原 :867 和 patch :415 传 `0x` 加 64 个 d、再接 1..49 各补齐 64 hex 的 50 声明，分别在**各自完整集合**唯一关联同一目标，逐值核指纹及原附件，非 Rust 处理了 50 单。新增 502 核 `overlay.trace` 中目标 GET 恰一次、之后无后续逐单读取（不限制并行腿），对照 HC-05 双故障；检查原 wire 和包装完整对象无敏感标记或原 hash。HC-01 从 `hc_projection` 走原 project/write_projection/ExitOutcome，实际读文件核字节及业务对象；probe 非 main，不以其 stderr 行数证明普通 incomplete 输出，stdout 丢弃不等于实测内容为空。

### 5.2 复用矩阵、原采纳断言与 HC-03 续修例外

| HC | selector / 原消费者 | 必须证据 |
|---|---|---|
| HC-01 | lib `history_diagnostics_tests::hc01_success_compatibility`；Python `test_hc01_projection_compatibility` | 原 raw 健康 account_snapshot、project/write_projection/ExitOutcome 与 wrapper；exit0/合法投影exit4 字节与原基线相同、无附件；读取轨迹和动作 delta 不增 |
| HC-02 | lib `history_diagnostics_tests::hc02_check_combinations` / `hc02_raw_history_controls` | 7 失败组合+全 true；原 accounting_complete 零量例外；三谓词全集精确，raw 正负控分别真正通过/拒绝原 history guard |
| HC-03 | lib `fills::history_diagnostics_tests::hc03_` | raw 分页 cap/loop/duplicate，typed venue/RPC/serde、完整常量、未知错误；matched=false 与 settled=false 走真实分支；断言是否调用 settled/closed、实际读数及降级三 null；健康双读及局部正反控见下 |
| HC-04 | lib `history_diagnostics_tests::hc04_` | per-order Err 前后投影/外层 ACCOUNT map 保真；UNAVAILABLE null、原类别/Display/exit 不变；单前全局失败与旧 reader 缺附件不填值 |
| HC-05 | lib `history_diagnostics_tests::hc05_`；Python `test_hc05_` | 两 synthetic H/大小写/完整 synthetic D50/重复同 H/非声明/歧义；双端域+LF+full digest 互验；两个失败订单只查实际首个，不固定第 N 个或稳定 HashSet 首单 |
| HC-06 | lib `fills::history_diagnostics_tests::hc06_` / `history_diagnostics_tests::hc06_`；Python `test_hc06_` | synthetic body/context 含敏感标记、URL/query/JWT/签名/任意大写 token，实际错误链至 reader/wrapper 公共输出无这些标记；降级 last_reason 不泄露；保留已知独立分类 |
| HC-07 | Python `test_hc07_` 参数表，经原 reconcile_account；pure `_native_envelope` 辅测 | 所有 SPEC§7 错型/缺多重复键/未知版本枚举/理由乱序重复或状态不一致/未绑定指纹、2048/4096/65536 边界与+1、混杂日志/多对象/非法UTF8/CR/超时/未知exit/伪stdout；拒整个信封为精确 generic failure，零新增动作 |
| HC-08 | §5.1 三个真实失败子进程 | native 4/4/3 分别核对，不以异常、任意非零或 fake 绿灯代替 |
| HC-09 | `test_hc09_public_identity_closure` 和 §6 | 旧双 HEAD 的等强固定替换、候选独验与落地后真实绑定分裁 |

**HC-03（仅第五件，修前 :95–149）**：`hc03_raw_failures_and_migration_parity` 每侧分别取 `account/history_diagnostics_tests.rs:12–16` 的 `read_fixture()` → `account/startup_history_tests.rs:13–61` 的 `r20_fixture("history_r20")`。这是有两笔成交的同一合成订单，不是 §5.1 零成交单。`fills.rs:1809–1849,1695–1735` 保留两页；`account.rs:1460–1475,1584,1770–1778` 给出完整交易 ID 和块号，`fills.rs:1508–1552` 调整日志而不改变这两个值。`account.rs:625–654` 对 HashSet 逐笔先查回执、成功再查块。

1. 仅 `fault=""` 改 :148 的轨迹等价条件。保留 :103–116 两套 fresh trader/overlay、thin wrapper 和 observed 原入口、各自动作检查点及完整 `value` 相等。按 :21–33 记录项，每侧长度恰 12；前 7 项（订单、两页 matches、订单、chainId、latest 块、registry）及末项（getOrderStatus）按 :142–143 原订单 hash 占位后逐位全串相等，不移动、删减或放宽参数。
2. 每侧分别检查原连续切片 `trace[7..11]`。`R(i)` 是 `rpc:eth_getTransactionReceipt:["<T(i)>"]`（占位处代入 SPEC §7 的完整 `0x` 加 64 位补零小写 hex，不比尾数）；`B` 是 `rpc:eth_getBlockByNumber:["0x123",false]`。只收 `[R(1),B,R(2),B]` 或 `[R(2),B,R(1),B]`，全轨仅这两次回执。不能由另一侧推期望；两个 B 完全相同，互换 B 本身不构成可观测反例。
3. 在本叶用同一健康比较逻辑对轨迹副本做确定性正反控：两种合法顺序均收，同序、异序均可；缺回执、重复、异 ID（可保留同尾数）、错块号或布尔参数、两回执相邻拆对、区间外任一位置差异均拒。配对错误即使两侧一致也拒。不得全轨排序、消去健康 ID、改夹具或生产顺序。所有非空 fault 保留原整对比较和 :117–145 判据，尤其 `settlement` 首张失败短路及其原拒绝回执占位不变，不能套健康双配对。

**HC-06**：`hc06_original_account_to_reader_safe_output:154–168` 仅 :162 的 `fault != "unavailable"` 对该值改为必有附件并锁 §5.1 的 502 完整结果与 `fingerprint(hashes[1])`；保留原 loop/serde/unknown 必有附件、原退出范围、actions 及六标记排除；不改 HC-04（其中 :83 是额外保真单测，不是生产 history 经 ACCOUNT 腿）、原全局无附件与旧兼容。HC-02 正负分别 `r20_fixture("history_r20")`、`history_r20_open`。

- `hc06_request_errors_keep_caller_and_status_without_body` + `test_account_read_all_callers`：八 OP × 401/429/503 ApiError 和无状态 reqwest 构造错，穿原 request 投影，保留 code/step/3/R；即使附同一合法测试 DTO，其余七种仍恰三键。另核 100、199、300、599 边界。此为投影测试，不是访问这些端点。
- `hc06_account_read_projection_publishes_only_the_history_order_attachment` 扩展 patch :214–252：以同一有效声明和可挂 DTO 作控制，逐例**分别**断言精确 reason、键集及附件、code/step/exit。POSITIONS 原 step 加全角 `５０２`，任意 OP 加前后空白、超 96、099/200/299/600/5020/502X/重复后缀，LOGIN、大小写变体、CUSTOM_UPPER_TOKEN、无 typed 的逐字 R、HISTORY_ORDER step 配 POSITIONS R 及反向，均 `UNCLASSIFIED` 三键；原 ReadUnavailable 仍 3；错码 FactIncomplete/AccountMismatch/ReconciliationRequired 逐个保原码和 4。另测非 typed 畸形串独自被跳过且无 token → `READ_FAILED` 不挂；精确旧 typed `UNCLASSIFIED` 和正常 `READ_FAILED` 携合格旧附件仍四键。
- 真历史 R 缺附件、错 H、RETURNED/DEGRADED 或仅含 UNCLASSIFIED 的 UNAVAILABLE（复用 HC-04 :93–108 构造）必须仍原 R/3 三键；加独立原因且含 VENUE_READ_UNAVAILABLE 的合法值为原四键。歧义仅注入 §2 校验器。保留原敏感标记、RPC、分页、`history_undeclared`、旧闭合对照。

**HC-07**：保留 `test_hc07_strict_whole_envelope`、`test_hc07_raw_byte_bounds`、`test_hc07_old_envelope_keeps_old_limit`、`test_account_read_legacy_controls`。参数化 `test_account_read_projection_needs_its_own_context`、`test_account_read_projection_needs_its_own_exit` 及 `test_account_read_rejects_forged_attachments` 对照 §3.5，补 `test_hc07_request_matrix` 经原入口逐行断言整个 result、exit 1、无文件和原完整 orders。正确上下文 2/4/5/64 三四键全拒；改已知 code 或 step=rpc 在 3 和 4 均三键降级、四键整拒；同测 502X/全角、合法多理由、七类带附件、未知 code/step、bool exit、深嵌套、重复键与越界。纯解析保持 :817–826 三处零调用。正常到达派发的入口：`_api_source` 对同一合成环境检查两次（`local_signer.py:561` 预检、:599→415 组装环境，均非联网），假 `_read_owned` 一次（:598）、reader 一次（:608）；前置失败按原停点零派发，不因解析失败再取、再派。真实 keyring、外部 API 和交易均零。

### 5.3 后续定向命令（本卡不执行）

自测与独验各用本人 fresh scratch；§6 也沿用。bwrap `--unshare-net --unshare-pid --clearenv`，私有 HOME、TMPDIR、CARGO_HOME、CARGO_TARGET_DIR，禁用户插件/代理/凭据/日志注入，`CARGO_NET_OFFLINE=true`。只读系统运行库、工具链、无凭据离线依赖缓存、ROOT `.venv` 及逐件准入输入，锁文件/临时输出仅私有 scratch。隔离内 cwd 保持 §1 完整绝对 BOT 路径（空目录骨架上挂**清单副本**，非宿主整树；保留 `BOT.parents[4]` 与 `CARGO_MANIFEST_DIR`，见 `controlled_live.rs:457,501`）。

- 先按相对路径列出且核准正向清单和 SHA256：Cargo.toml/lock、受控的 tracked Rust 模块闭包（lib、reader、cfg(test) 及 `source_reasons` 扫描范围），编译实际 include 的公开 fixture（含测试所需、已核公版的 `config.json`、`btc5m-controlled-paper.json` 与结算 JSON），测试叶和必要 Python imports，另并入 §6 的身份全集。旧 148 项只是历史子集证据，不是本轮全集。按文件逐件只读绑定或 `rsync --files-from=inputs.list --relative --no-recursive --no-links --no-devices --no-specials` 到独占空目录；核逐级非链接、普通文件、无目录逃逸、无重复、双向集合相等及逐件摘要，运行前后复核。不得先复制后删；禁止整树复制或挂载宿主根、真实项目/家目录、旧 scratch、`.env`、socket、keyring、DB、生产 guard/activation 状态或旧报告树。身份表内受控 `.py` 源文件只作公开字节，不得因此接触运行状态。
- 先静核完整正向挂载表与装配差量。禁止挂宿主根（含只读 RO；再遮盖 `/home`、`/tmp` 也不合规）。身份测试另只读按原位置挂**真实** ROOT `.git/HEAD`、`refs/heads/main`，BOT `.git` gitdir 指针和 ROOT `.git/modules/<BOT相对路径>/` 下相应 HEAD 与 main ref；保留 Git 识别需要的 refs/objects 目录结构（仅空目录骨架，无对象内容或 config），不复制或生成引用、不设 Git 重定向。外部只读核两个 main、双 HEAD 和 ROOT HEAD / 索引两处 gitlink；内部先分别 `/usr/bin/git -C <ROOT或BOT> rev-parse HEAD` 对 §1 现行固定值。不可取得真引用、隔离不足、输入不明确或缺项即停，不放宽挂载或绕开测试。此段不挂生产 ELF；落地仅 §6 单件例外。

**#5734、#5735 本次只静查，不执行补验。** 下列命令块保留原全套覆盖依据，不是重跑指令。后续独验仅按下文定向使用 lib `--list` 和两条 pytest 模板（将文件参数换为对应完整 nodeid，每树独立空 basetemp），不重跑 221 项或其它未受影响组。

```text
cargo test --locked --offline --lib -- --list
cargo test --locked --offline --bin btc5m_reconcile -- --list
cargo test --locked --offline --lib history_diagnostics_tests -- --nocapture
cargo test --locked --offline --bin btc5m_reconcile -- --nocapture
cargo test --locked --offline --lib service::predict_fun::request::tests -- --nocapture
cargo test --locked --offline --lib service::predict_fun::account::startup_history_tests::r20_non_atomic_cash -- --nocapture
/home/pascal/workspace/yquant-investment/.venv/bin/python -B -m pytest -p no:cacheprovider -q tools/predictfun/tests/test_reconcile_failure.py --collect-only
/home/pascal/workspace/yquant-investment/.venv/bin/python -B -m pytest -p no:cacheprovider -qs tools/predictfun/tests/test_reconcile_failure.py --tb=short --basetemp="$TMPDIR/pytest-hc"
```

`cargo` 为已核 `/home/pascal/.cargo/bin/cargo`。先列再跑，`hc_native_elf:829–836` 要求 `$CARGO_TARGET_DIR/debug/deps/polymarket_toolkits-*` 唯一可执行 ELF，核对本次 cargo 输出和 SHA。实际 probe argv 为 `<该ELF> --ignored --exact service::predict_fun::account::history_diagnostics_tests::<§5.1逐项后缀> --nocapture`。五项 ignored 仅在常规 lib 组排除，须有 pytest 逐项实跑证据（未受影响项按 §6.1 复用）；不允许旧 `-k` 排除 HC-09、空选、改 skip/xfail、伪造 HEAD 或用旧通过数代签。

必含 `hc03_raw_failures_and_migration_parity` 的 fresh 双夹具轨迹（§5.2 健康等强比较、确定性正反控及全部原故障）、`account_projection_uses_only_fixed_labels_types_and_integer_status`、`r20_non_atomic_cash_original_consumers` 和 `r20_non_atomic_cash_mismatch_stays_unproven`、bin 全组含 `source_has_no_venue_write_or_database_path`、`rr27_production_attach_preserves_projection_and_absent_preparation`。未变的风险、接管及读前拒绝仅定向核真实调用点和适用原证据，不跑旧启动/交易矩阵。

逐项记录 argv/cwd、隔离清单、输入/工具链摘要、测试原生 exit（外层命令均须 0）、命中 nodeid/参数、ignored/filtered、断言和边界。lib 内嵌 reader 与独立 bin 不能累加当新覆盖；HC-01 用相同固定时钟/块与健康输入比补丁前后文件字节（原 projection probe、各自隔离 target，不依赖旧 HC-09），不以输出自序列化单独充当前版对照。

**待补 HC-01 一次新旧对照**（t_8f6705ff 原装配边界与 #5734）：

1. 从修后正式候选派生全新独立副本；仅旧树在隔离装配前由宿主逐件 `git -C <BOT> show 8bac221a0494c254e98d3ab6c2a1f8bad56a3356:<BOT相对路径>` 取 §4 表内四件，核 §1 四对摘要的前像及 SPEC §3 采纳前行数。两树仅差该四件，第五件同为冻结后像。当前 HEAD 已含候选，严禁当旧版；不 checkout，不访问旧 scratch。
2. 收集前静核两树相同的临时 `cfg(test)` 装配及完整输入取值链，仅 `fills.rs::historical_trader(history_settled_zero)` 与必要的 `account.rs::SyntheticRpc` 内存辅助。沿原约束于历史派生前统一实际合成存单，不改 sign、时钟、RNG、既有返回或五件，不加 RPC。快照前从实际 `trader.run_context`（含 `reconciled_orders`）按声明顺序核两项完整历史与原单（首单、取消零成交单），不得按 key 排序；核两组 matches、两张实际同源回执及 `OrderFilled` topic 与交易、订单的绑定。全量确定性输入只在内存核，旁件仅留摘要，禁以手列期望或输出反填代替。
3. 旧、新各独立列 lib-test、收集并执行一次 `tools/predictfun/tests/test_reconcile_failure.py::test_hc01_projection_compatibility` 原两参数，共四个 probe，分别走 §5.1 原 snapshot、reader 及包装，不共享状态、缓存或 target。核每侧 native 0/4、无诊断、各派发一次、动作不增；四份输入摘要全等后，分别 `cmp` 两组未处理的 `reconciliation-pass-1.json` 完整字节并核 SHA。保留脱敏原生命令、退出结果及装配差量，不以报告自述代替。调整树不得用于 HC-09 或制品；首个异常即停，不边试边改。

### 5.4 词表回归与 HC-09 构建前的固定前提

历史 t_6232e766/run4434–4436、#4715/#4719 与 t_023ed3d5 按当时记录保留，旧拒绝与红灯不追认、不续旧授权。现行 `source_reasons` 和 :450–683 的 `test_the_native_reason_vocabulary_matches_the_pinned_sources` 等沿用不改：仅原生产范围，剔除 cfg(test) 与测试叶，不按 token 前缀过滤，`RUN_STOPPED` 取 `SendCheckDetail::RunStopped`。生产减 `NATIVE_REASONS` 恰 `RESTART_APPROVAL_REQUIRED`、`RESTART_APPROVAL_DRIFT`、`RPC_LIMIT_EXCEEDED`、`STARTUP_PROOF_BUDGET`、`STARTUP_PROOF_TIMEOUT`，逐个三键降级、合法附件四键整拒；反向恰 `AUTHORIZE_FAULT`、`BALANCE_FAULT`（r16_tests），合法三四键原样。保留两组行为、来源污染与独立精确差集断言，R 另测。

`test_hc09_public_identity_closure:898–915` 的唯一修订：:908 `identity['main_head']` 右值固定为 `8aa395d91d32396ea995ad22636585a13d7d8865`，:909 `identity['bot_head']` 右值固定为 `3e1f0c956e189a03ceb5a3c9f1c65d147b6013c7`，取自 §1/主控冻结基线而非运行时反查；不得双版本 OR。保留 :902–907 原 tuple 快照和仅测试 LIVE 路径/摘要注入 fresh lib-test ELF、真实 `control.public_identity({},live=True)`、:910–915 两生产叶成员及逐件实算 SHA、reader tuple 未改、两原路径均异于 test ELF、完整身份输出。禁止 mock Git/身份、伪造引用、动态自比、删测、跳过或把测试 LIVE 当实物。另按 §6.1 独立核全文件集；这只签构建前，不能代替落地后真 LIVE 校验。

## 6. 只读新制品、public_identity 与两 pin 落地闭包

### 6.1 HC-09 A：正式候选独验，未构建普通制品

**#5734 退回仍有效：`REVISE / A_NOT_ACCEPTED`。** run4879 done 与原报告保留；宿主根只读挂载违规、历史按 key 排列且缺回执与 topic 绑定证明、原生退出日志缺失，停用该环境，不推断生产回归或泄露。原报告的 `-b` 属 run4877。run4878 未调整正式树的 177 项清单、221 passed、测试 ELF 与 P=112 仅作历史证据；逐项确认输入、依赖、运行条件及断言仍适用后复用未受影响覆盖，不改写成新基线整套通过。

独立 Validate 重核 §1、§4 及 HC-01..08 覆盖；除 §5.3 一次对照外，仅在**修后正式候选（无对照装配）**按 §5.3 独立装入清单、定向收集并执行 `tools/predictfun/tests/test_reconcile_failure.py::test_hc09_public_identity_closure`。核同次唯一 `HC09_SOURCE_IDENTITY` 的双 HEAD、`binary_sha256` 与本次测试 ELF 实物及 `files`。以未动的 `tools/predictfun/btc5m_control.py`（SHA256 `7de648c96273d1c25330b3371e8f4b2c350a2d621426d45c5919a60d1938c66a`）:638–652 的基础 paths 与 :58–124 `LIVE_PATHS` 的去重并集为固定集合 P，按原相对路径独立算原始字节 SHA256，与 :669–671 的 `files` 逐键逐值双向比，不只核两叶或数量。包括已有 `fills/history_execution.rs`、`account/history_diagnostics.rs`、reader 源、local_signer、control、launch、Cargo.toml/lock 和所列测试、文档等。采纳前 → 正式候选的 P 差集仅 reader 源及 wrapper **内容**；run4870 → 本次续修后 P 的路径与内容均不变。清单缺项、额外项、字节漂移即失败，即使函数自身仍能返回身份。

§4 的 `account/history_diagnostics_tests.rs`、`test_reconcile_failure.py` 和 `fills/history_diagnostics_tests.rs` 三件测试叶均在 P 外，逐件单验路径、摘要及覆盖：第一件对冻结后像，第二件核历史后像、本次修前、§5.4 精确差量及独立重算的修后摘要，第三件核 §5.2 原差量与已冻结修后摘要。不得扩 `LIVE_PATHS` 或 P。`account.rs:25–26`、`fills.rs:1162–1163` 均为 `cfg(test)`，不为测试新增生产依赖。

旧目录 D（ROOT 相对）=`data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/artifacts/recovery-v3`。A 段核 `local_signer.py:29–31` 仍为 `D/btc5m_reconcile`、`c24466b1370f31484f3ed11fad38192912dd14bc798fdc083653649bf5d1f822`，`btc5m_control.py:55–57` 仍为 `D/polymarket-toolkits`、`76b1e986ba0f6ef1dfa858ba9472d5c34387b942bc4eea161a1642c9aa10a8d9`。仅此时的两个常量对，不把 §5.4 输出中测试 `binary_sha256` 当 LIVE。独验提交构建前文件表、双 HEAD、ROOT HEAD 与索引 gitlink、各测试身份、脱敏原生退出结果、复用范围和裁定；再漂移即停，缺项不 PASS，**主控签收该确切候选后**方可进入 §6.2。

### 6.2 只构建普通 reader，落地只换两个赋值

1. 再核签收输入、受验工作树字节和旧两对常量。沿 §5.3 正向隔离，构建仅装 Cargo.toml/lock、普通 reader 及 lib 所需公开编译输入、锁定缓存和工具链；不挂任何部署制品。记录 cwd、宿主/target、`cargo -V`、`rustc -Vv`、锁定依赖、有效 flags/features（原默认，无注入）、release profile（opt-level 3、thin LTO、codegen-units 1、strip=true）、路径→SHA 和双 HEAD/gitlink。全新空 target，唯一普通构建 `/home/pascal/.cargo/bin/cargo build --locked --offline --release --bin btc5m_reconcile`，须原生 exit 0。禁止旧 target、cfg(test)、其它 bin、依赖下载升级或第二套编译选项。
2. 取本次 `$CARGO_TARGET_DIR/release/btc5m_reconcile` 和同目标 `btc5m_reconcile.d`。保存原 depfile 字节与摘要，解析目标和实际依赖（处理转义、续行及空规则），归一到 BOT 相对路径，逐项回核构建前、签收件与构建后字节。与独立从普通模块声明/实际 include 得到的项目输入集合双向核对；须有 reader、lib、request、startup_history、runtime_claims、两生产叶；不能混入另一个 target、测试叶（含 §4 三件测试叶）、Python 或主交易 main。依赖包、工具链、清单/锁文件分别核，不假称 `.d` 自含这些身份。未知路径或生成项无法溯源即停。用 `file`、`readelf -h -n`、`test -x`、`sha256sum` 核普通可执行 ELF、平台、Build ID（无则如实记）、字节数和实际摘要，不拿源码或测试 ELF 摘要代替。
3. 新独占目录 N（ROOT 相对）=`data/reports/2026-12-19-btc5m-read-diagnostic-landing/evidence/artifacts/reader-v1`，不可回写 §1 证据目录。逐级核安全父路径；N 必须新建且独占，禁止软链、硬链冒用、覆盖或不明结果重试。仅落 `btc5m_reconcile`（保持构建产物可执行位，独立普通文件）、`btc5m_reconcile.d`、`build.json`（签收依据、构建身份、命令/exit、输入和上述实际结果）。核回目标 ELF 与构建输出摘要一致、可执行，与旧物不同身份；旧 recovery-v3 原样保留。未取得真实产物前无新摘要。
4. 在落地隔离核验环境，**只读单件**引入原 LIVE ELF 供读字节和 X_OK（绝不运行），新 reader 供本节及 §6.3；不挂 D 整目录。用原函数、原 LIVE tuple 取换 pin 前身份 I0，P 逐项等于 A，双 HEAD 等 §1。仅改 `local_signer.py` 的 `RECONCILE_BINARY` 为 `REPORT_ROOT` 下 N 去掉 `data/reports/` 后接 `btc5m_reconcile`，`RECONCILE_SHA256` 为该新文件实算小写 SHA256；同一变更成对提交给文件工具，不做 Git 提交。不得让 signer 从 manifest 动态自取期望值。单独记录前后 signer 文件 SHA 和精确 diff，不反写构建基线。

### 6.3 HC-09 B：同一独立 Validate 对落地最终字节重新裁定

- 从实际落点重核 §6.2 输入、`.d`、ELF 与两个 pin。按 §5.3 在全新进程用 ROOT `.venv/bin/python -B`、BOT cwd，仅引入公开 `tools/predictfun` 模块，执行原 `btc5m_control.public_identity({},live=True)`，无 tuple、Git 或文件函数替换。记录 I1 精确键 `{main_head,bot_head,binary_sha256,files}` 和单列的 LIVE/reader 路径、摘要、可执行性。I0 与 I1 的双 HEAD 和原 LIVE SHA 均相同，实际 LIVE 路径/字节等于 D 固定值；`files` 均恰 P，I0 → I1 仅 signer 摘要变，且与两行赋值职责相符。独立按签收稿施加预定两赋值比最终全文，不能仅看 diff 行数。缺 P 文件或 LIVE 错字节的负控用隔离副本，应 `Refused(CONTROLLED_MODE,identity,CANDIDATE_IDENTITY)`；P 内容改一字节须被独立映射比对拒绝，不能声称函数会自行拒绝。历史身份不能复用作新批准。
- **真路径正控**：另用新进程及独立 scratch 取 `test_reconcile_failure.py::public_config()` 的合成值，放在沙箱 `REPORT_ROOT` 临时子目录 `public-config.json`，输出同目录未存在的 `reconciliation-pass-1.json`，只用 §5.1 的 502 例 50 声明（首项 d，不能用首项 a 的 `hc_orders()`）、合成 RPC、无 intent。不要用会替换 pin 的 `reader()`。用原 `hc_call → local_signer.reconcile_account:560–629` 通过真实配置检查和 :588–590 原门；按 §5.2 计数，只给 `_read_owned` 假值、合成 API 来源。先装 `hc_dispatch`，再在它外层记录并转交唯一一次 spawn：首项确为 N 新路径，核全部 `--config/--rpc-url/--output` 及重复 `--predict-reconciled-order` 顺序、cwd、shell=False、close_fds=True、stdin/stdout DEVNULL、stderr 临时文件、300 秒及 check=False。返回后核子环境原引用已清空，不记录环境值。内层只转发 unavailable 真子进程，重核完整 502 结果；所需 lib-test 用已验同源件或隔离重建测试目标。此为固定路径选择和原包装证明，不允许以业务参数运行普通 ELF。
- **普通 ELF 独立证据**：在无凭据、隔网下直接执行 `N/btc5m_reconcile --help`、`N/btc5m_reconcile --version`（ROOT 相对路径展开为绝对路径），分别 exit 0 且 stdout 为原 usage、包版本；无参执行应 exit 64、stderr 精确三键 `INVALID_INPUT/arguments/CONFIG_REQUIRED`、无投影（:334–335,709–726，在 run 前停止）。用该实际 exit/stderr 交原 `_read_failure` 核 `native_exit=64` 和外层 1。此层不宣称普通 ELF 走到账户故障、认证或过了启动门。
- **包装负控**：保持同一合法输入，每次只在隔离测试视图变一件：新文件配旧摘要、旧 reader 字节配新摘要、改一个字节、缺件、非可执行副本或同内容 symlink。旧字节只可从已核 D 的原 reader 单件只读取样，不运行、不改原件或共享 pin。均命中 :588–593，精确 `INVALID_INPUT/args/RECONCILIATION_INPUT`、exit 2；仅 :561 合成 `_api_source` 预检一次，假 key、组装子环境、spawn 各零，无输出文件。错路径但同字节另以固定路径比对挡住，不误称原门校验了独立路径常量。所有负控只在 scratch，保存脱敏参数、断言与 exit，校验器不能改被测函数求绿。

`btc5m_launch.py:1634,1801,2167,2251,2348` 仍比较当前身份并沿原包装消费，只读复核，不启动。`manual_restart_1d6a/current_takeover.rs:227–242,687–709` 的 `verify_recovery_producer` 校验**历史** `started.candidate_identity`；:702 是前驱 reader **源码** SHA，不是当前 pin，也不改历史 release 表。普通主交易不编入本次 reader bin 或诊断测试叶；P 包含 reader 源不等于主交易编译依赖，`binary_sha256` 始终是 live 模式所选主程序字节，绝不是 reader。若发现主交易实际受影响、需改其 pin/ELF、前驱、其它源或配置，立即停报；不宣称新源与旧交易 ELF 同批构建。

## 7. 阶段、停止规则与当前交接

本次同步 → 主控复核三层及契约独审 → 主控放行 developer 仅续修 §4 第四件两个期望并自检 → 独立 Validate 按 §5.3、§6.1 补验与复用 → 主控签收 → §6.2 只读落地 → §6.3 真实消费者与最终身份独验，方可闭合 HC-09。各段分开登记，不自派下游。**第二步真实账户读取未授权，不是后继阶段**。即使独验通过也不得认证、单读、正式双读、seed、启动或交易。未来另批须再冻结原受控认证、完整 50 声明、预算、错误即停和脱敏，不走固定三单桥，不重试求绿。232827 仍须原入口首读前拒绝，归档、S3、组件核清或指纹均不赋予 A4、seed、派发或后继资格。R27 未放行。

任何必需证据缺失、身份/路径/权限不符、超界、拒绝或结果不明即停相关分支、禁用该候选并报主控。写 pin 前保持旧值；写后保留现场和失败证据，绝不自动发布、重试、清 latch、改 pin 或回滚共享树。另获明确回退授权且当前字节仍精确匹配该次落地时，最多成对恢复已核旧 reader 路径及摘要、再核身份和消费者；不删新旧物、不改他人差异，不以回退恢复旧 PASS 的适用性。

授权原样继承：“不改 07-007/旧报告或上述既有 dirty；禁止 Git 写操作、依赖升级/无关重构、Hermes/其它平台/profile/fallback/权限/凭据/调度修改、生产 DB/schema、任何交易/撤单/兑付/转账/实盘启动。不重放旧被拒聚合 hash/分类审计；安全拒绝按动作级停止，不能换工具/执行者绕过。”原 T2 仅修本文和 RFC/SPEC 管理指针；本次仅原位同步三层 HC-09 身份及直接相关引用，保留上游差异。可选被拒动作记 NOT_EXECUTED/OMITTED；必需缺口阻塞。

原 T2 与本次静态同步均未实施、编译、测试、构建、换 pin、执行 HC 两段独验或账户定位；run4870 自测另见 §1。实际订单、原因、当次三判定仍未知；账户 `NOT_ESTABLISHED`，生产 `NOT_AUTHORIZED/HOLD`。不得用旧报告、设计静查或合成故障改变这些结论。

## 8. 版本记录

| 版本 | 日期 | 变更 |
|---|---|---|
| V1.0 | 2026-12-05 | 冻结栈内 notes/typed context、原短路与跨 crate 接线、严格四键附件、G3/allowlist/HC 原消费者及 reader-only source/artifact/pin 闭包；不改前置合同或生产状态 |
| V1.1 | 2026-12-05 | Pascal 批准仅修词表测试来源及精确五项差集，并补三键兼容/四键拒绝反例；不改生产白名单、生产行为或 RFC/SPEC，复用原 Implement/Validate 链 |
| V1.2 | 2026-12-06 | 经 closure ledger 和 Pascal 再确认，精确锁定左侧两项冻结遗留、右侧原五项及 RUN_STOPPED 生产来源；补遗留原因原接受行为，不改生产逻辑，替代 V1.1 左侧为空口径 |
| V1.3 | 2026-12-19 | t_53073693，承接 t_25647f44/run4867 与 #5712。同步 RFC V1.2 / SPEC V1.3；替代初次迁叶、旧发布门、过期双 HEAD 和单读安排。冻结四件差量、原值防回落、三四键兼容、502 探针、隔离构建与 HC-09 两段独验。仅设计，未授予真实读取或生产资格 |
| V1.4 | 2026-12-19 | t_6f734712，同步 RFC V1.3 / SPEC V1.4。仅取代 HC-03 健康配对固定顺序和相应测试叶禁写部分；冻结 run4870 四件、保留旧 FAIL，三测试叶 P 外单验。原故障与动作判据、专项上限、HC-09 A/B 及生产边界不变 |
| V1.5 | 2026-12-21 | t_a809cf11，同步 RFC V1.4 / SPEC V1.5。按 #5734、#5735 更新双仓与 gitlink 固定期望，限定 Python 测试叶两处替换，保留 HC-01 原提交前像、一次对照与 HC-09 A 待验项；不改 HC-03、隔离强度或阶段权限 |
