# DESIGN-07-008：BTC5m 历史闭合失败 typed 诊断与只读制品闭包

## 元数据与结论

| 项 | 值 |
|---|---|
| 版本 / 日期 | V1.2；2026-12-06，Asia/Shanghai（UTC+08:00） |
| 来源 | [RFC-07-008 V1.0](../../rfc/07_trading/RFC-07-008-btc5m-history-closure-diagnostics.md)、[SPEC-07-008 V1.0](../../spec/07_trading/SPEC-07-008-btc5m-history-closure-diagnostics.md)；t_64c425be，parent t_5afee5e3 |
| 继承 | [Design-07-007 V1.52](DESIGN-07-007-btc5m-live-parity-and-operations.md)及其所引现行合同；07-008 仅覆盖原失败解释差量，不改历史合同 |
| 阶段 | T2 文档设计完成待主控三层 / Design Gate；以下全部代码与测试为 planned implementation，不是已执行结果或 Implement GO |
| 工作区 | `/home/pascal/workspace/yquant-investment`；下文 BOT 相对路径均基于 `skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits` |
| 状态 | 实际失败订单、当次三判定及根因未知；账户 `NOT_ESTABLISHED`，生产 `NOT_AUTHORIZED/HOLD` |

**决策：** 不扩展公共 `ExecutionSnapshot` / `VenueError`。将原单订单读取体局部迁入 fills 子叶，以调用栈内的受限 `OrderReadNotes` 保存原分支观察；history 在原拒绝点生成不可变 `DiagnosticV1`，通过保留原 Display/downcast 的 anyhow typed context 沿原失败链传递。reader 只在原两个 account_snapshot 错误出口提取；Python 只接受精确四键变体并核对本调用完整声明。构建对象只有新 `btc5m_reconcile`，原主交易 ELF 与 `LIVE_BINARY/LIVE_BINARY_SHA256` 不变。

## 1. 基线、真实缺口与不变项

当前只读核对 ROOT `main/df49560feb696ac50065ed79683ddf080d283be0`，BOT `main/9e14197b32433d6143b12a0e0720756ae2326d5f`。已验离线与本地落地以 [validation](../../../data/reports/2026-12-04-btc5m-current-takeover/validation.md)、[离线独立裁定](../../../data/reports/2026-12-04-btc5m-current-takeover/evidence/validate-session-373a/review.md)、[落地独立裁定](../../../data/reports/2026-12-04-btc5m-current-takeover/evidence/local-landing-validate/review.md)为准；不从 07-007 旧头部 NOT_IMPLEMENTED 重建已验能力，不重跑旧 123/2 或 release 作为本卡前提。

当次 [真实只读报告](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/report.md)证明原失败为 native `exit=4/code=RECONCILIATION_REQUIRED/step=account_snapshot/reason=RECONCILIATION_REQUIRED:HISTORY_NOT_CLOSED`，外层 `LAUNCH_FAILED/reconcile/READ_FAILED`、`Failure.exit_code=1`，无完整账户投影。它不证明哪个订单、哪个子条件或什么根因。保留 [原 input-sources](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/evidence/read-01/input-sources.json)完整 50 声明；40/7/3 历史分类不提前排除任何项，不重算旧聚合 hash/分类审计。

| 真实接缝（当前行号） | 缺口 | 本设计必要差量 |
|---|---|---|
| `fills.rs:1066–1258` | 返回前 Err、内层降级以及非异常 matched/settled 结果没有可消费分类 | 原体局部迁叶；原读取/错误分支原位记录有限枚举 |
| `account/startup_history.rs:707–822` | 原 per-order 读错缺关联；三 gate 合并成同一拒因 | 只在原失败订单建立附件；三项纯检查取同一原快照 |
| `request.rs:215–230` | `venue.clone().into()` 等会剥去 anyhow context | 原脱敏投影保持，仅重挂同一不可变附件 |
| `btc5m_reconcile.rs:634/637` | prepared 与普通 account_snapshot 两条 map_err 均只 classify | 两者统一调用原 classify 后附加合格诊断的薄函数 |
| `local_signer.py:419–453/555–573` | 旧三键严格解析不接受附件，且未核声明关联 | 只增加四键分流、纯校验和完整声明内唯一关联 |
| `btc5m_control.py::LIVE_PATHS/public_identity` | 新生产叶尚未登记 | 只加本设计两条新生产叶，不改身份公式 / 主交易 pin |

原公共签名 `local_signer.reconcile_account(config, rpc_url, orders, output, *, environment, observation_intent=None)`、固定 argv/路径规则、认证来源、300 秒 timeout、stdout DEVNULL、读取 limit+1、错误优先级、原 HashSet 迭代及 fail-fast 全不变。无新增配置、参数、生产 env 开关、查询入口、网络读取/重试、全局可变旁路或缓存。资格/K0/2000bps/B/S3/F2/Q1/claim/latch/发送门/资金/账务提交及正式双读/seed 不变；不恢复旧 13 完整付款 proof，不填 S3 或清 HOLD。

## 2. 精确 typed 形状与跨 crate 边界

### 2.1 单责模块与可见性

新增 `src/service/predict_fun/account/history_diagnostics.rs` 是必要的受限 DTO 与原错误附件叶，不是通用 error 平台。`predict_fun::account` 当前已是 public module；account.rs 仅新增 `pub mod history_diagnostics;` 及 cfg(test) 测试叶声明，无需修改 `predict_fun.rs` 或 Venue 公共 schema。

- 公开给 reader 的只有不可变 `DiagnosticV1`、`from_error(&anyhow::Error) -> Option<&DiagnosticV1>`、`DiagnosticV1::to_public_value(&[String]) -> Option<serde_json::Value>`。字段私有、无任意 JSON/文本构造器、无公共 Deserialize；reader 可只读提取、验证、序列化，不可借此发起读取。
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

### 3.1 fills 的最小 G3 迁移

新增 `src/service/predict_fun/fills/history_execution.rs`，仅迁移当前 `read_order_execution` 的原体（1066–1258），在同一 `impl PredictFunTrader` 提供 `read_order_execution_observed(hash,bound,&mut OrderReadNotes)`。fills.rs 保留原签名薄包装：栈内新建空 notes、调用 observed、原样返回 snapshot/Err；原 live 调用方丢弃 notes。history 才直接使用 observed。这不是第二读取器，不能复制两份读取体或改变 trait/返回 schema。

迁移先保持 generation 增长、before GET、binding/identity 校验、所有 match 页、after GET、chain_read、settled、closed、finish_fill_read 和降级处理的相对顺序与错误原值，再在已执行点记录枚举：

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

在原 HashSet 的单次迭代中，**原声明 membership 检查和 history_proven 快速复用均保持原位置**。只包住原 707–814 的 per-order 读取/绑定段：创建 notes，在 authed GET 的原 map_err 前记录 typed 来源；本地缺字段/market/金额/expiration 原错误不变；observed 读取后的 Err 也先保留分类再走原 `account_read_error(...,"HISTORY_ORDER")`。

- per-order Err：以同一个已声明且校验有效的 hash、notes 原因生成 UNAVAILABLE，在返回该原错误前挂附件。不要将其替换为 HISTORY_NOT_CLOSED。
- 返回快照后，原拒绝处取三项纯检查；任一 false 时使用原 `anyhow!("RECONCILIATION_REQUIRED:HISTORY_NOT_CLOSED")`，只增加 RETURNED 或 DEGRADED 附件。原 totals 更新/history_proven 写入仍在 guard 之后；不能先提交再报错。
- 单个订单进入前的全局历史分页/未声明错误不附订单指纹；guard 后的其它聚合/总量错误不伪装成该订单三 gate 失败。全 true 不创建附件。
- 只保留第一个实际失败订单；不排 HashSet、不读余单、不把未访问项列为 PASS。诊断计算/序列化失败则不附加，原失败仍返回。

### 3.3 anyhow 与脱敏投影的精确适配

内部私有 `HistoryFailureContext { diagnostic: DiagnosticV1, legacy_display: String }` 仅为 anyhow typed context；`legacy_display` 是**原 error.to_string() 的 Display 保真副本**，不是分类来源、诊断字段或 public JSON。自定义 Display 逐字输出该原 Display；自定义 Debug 不输出此副本或原原因。仅用 `error.context(context)`，不把错误格式化再 `anyhow!(...)`、不替换根错误；anyhow 对 context 和根类型的 downcast 均须保留。内部副本不持久化、不日志输出，不能作为公开降级兜底。

`request.rs::account_read_error` 先借用并 clone 同一个不可变 DiagnosticV1，再执行**原有** typed 投影决策。遇原 VenueError 克隆、ApiError/reqwest/serde 转安全 VenueError 时，旧 raw cause/context 仍剥掉，再以投影后安全错误的原 Display 重挂该附件；无附件路径逐字保持原行为。原 unknown 返回分支若已有 context 则原样返回，不重复挂。原 reasons/status/operation/错误优先级不变；不能从安全化后的 String 反推下层原因。

实测风险点：history 的两处 `map_err(account_read_error)`、`runtime_claims.rs:773–795` 的外层 `account_read_error(error,"ACCOUNT")` 都必须保真；后者只读不改，依赖 request 的窄适配。reader 不能 `error.to_string()` 重造错误或在 classify 前丢附件。测试同时断言原 Display、VenueError.code/step/reason 的 downcast、非诊断错误链原长度，以及诊断投影后 Debug/chain 不含原敏感 body/context。附件有无不能成为新的业务分流条件。

### 3.4 reader 与 Python 原消费者

reader 新增私有 `account_snapshot_failure(error,declared_orders)`：先调用**原 classify**得到同一 Failure，再对 `from_error` 的附件执行严格校验/本调用声明关联，合格才写入新增 `Failure.history_closure_diagnostic: Option<DiagnosticV1>`，默认 None。原 Failure 构造统一在 new 初始化，无外部构造适配。`run` 的 prepared.transpose（634）和 trader.account_snapshot（637）都用它；其它 classify 调用不变。Failure.public_json 选择精确三键或四键，原 code/step/reason/exit/sanitize 与 main 出口不变。

只有 step=account_snapshot、code/reason 属原白名单且附件合格才发布；附件 JSON ≤2048 字节，完整单行 ≤4096 字节（不含可选 LF）。任何 native 附件校验/序列化/关联/限长失败只省略附件，保留原三键与原 exit。原无投影失败仍在 write_projection 前返回。成功与原有合法投影 exit4 分支不得增加附件或改变字节/接受语义，不能把“本次 exit4 无投影”泛化到所有 exit4。

Python `_native_envelope(stderr, declared_orders=())` / `_read_failure(result,stderr,declared_orders=())` 仅为私有适配；reconcile_account 把本次原 orders 显式传入失败解析。旧二参/单参内部测试仍可覆盖三键格式；不得从全局或其它配置取订单集合。解析顺序固定为：

1. 保留原 65536 字节上限、UTF-8、单行、可选单 LF、无 CR、单对象、所有层级重复键/credentials/非有限 JSON 常量拒绝。
2. 分流 exact 三键 / 四键；旧三键继续原未知 reason→UNCLASSIFIED 规则及旧上限，不追溯套新 4096。新四键必须原 reason 已在 NATIVE_REASONS，step=account_snapshot，code 在原 NATIVE_CODES，不能靠 UNCLASSIFIED 兼容映射接纳附件。
3. 新信封实际 UTF-8 行字节 ≤4096；附件的输入 JSON 值原始 span 字节 ≤2048，不能先紧凑重序列化掩盖空白/转义造成的超长。用标准 JSONDecoder.raw_decode 顺序遍历已严格解析的顶层 key/value，取得该值的起止位置；不用正则抓 stderr、不捞第二对象、不对任意文本提取花括号。native 对自身 serde 输出也检相同字节界限。
4. exact keys、版本/scope/hex/state、strict bool-or-null、状态三元组、有限理由集/去重/ASCII 顺序、谓词与 false 的对应关系、READ_DEGRADED 状态约束，以及本调用 distinct H 的唯一关联全部通过，才原样转入 native_error.history_closure_diagnostic。保留原 native_failure_exits/type(int) 检查。
5. 任一新附件无效则拒绝**整个信封**，只返回原 generic 外层失败，不带 native_error；不截断、不捞三字段、不重试、不补读。解析器没有 subprocess/keyring/API-source/资金/签名/dispatch 能力；入口只允许原有那一次固定 reader 及既有认证加载。

## 4. 最终离线 Implement allowlist、局部 G3 与顺序

本卡只新增本文。下表是主控 Gate 后**下一张离线 Implement 卡**可采用的唯一候选上界，不是本卡写代码许可。路径相对 BOT；现行 `wc -l` 已定向核对，新增路径均标“新”。上界是总行数限制不是配额；超界先报告具体必要缺口，不能删测试/注释求数字。只有真实需要的文件才改。

| 路径 | 当前 → 总上界 | 唯一改动 / 真实必要性 | 直接验收 |
|---|---|---|---|
| `src/service/predict_fun/fills.rs` | 2455 → ≤2300 | 迁出原单订单体；原签名薄包装；声明生产叶和 cfg(test) 叶；不扩原测试平台 | HC-03/09；迁移前后原读取轨迹与快照相同 |
| `src/service/predict_fun/fills/history_execution.rs` | 新 → ≤340 | §3.1 原体唯一实现及 notes 记录；父私有 imports 复用，不复制其它算法 | HC-03/04/06；短路/typed 来源 |
| `src/service/predict_fun/account.rs` | 2532 → ≤2537 | 仅生产 diagnostics 与测试叶声明；不改 ChainRead::closed/settled/其它算法 | HC-08/09；实际跨 crate 路径可编译 |
| `src/service/predict_fun/account/history_diagnostics.rs` | 新 → ≤420 | §2 DTO/有限来源/纯指纹/typed context/校验，复用原 SHA helper | HC-02/04/05/06 |
| `src/service/predict_fun/account/startup_history.rs` | 855 → ≤1000 | 原 per-order 作用域、notes、错误附件和三项纯检查；原 cache/提交顺序不变 | HC-02/04/08 |
| `src/service/predict_fun/request.rs` | 264 → ≤310 | §3.3 已有脱敏投影的附件保存；原非诊断投影测试原样保留 | HC-04/06/08/09 |
| `src/bin/btc5m_reconcile.rs` | 1113 → ≤1250 | Option 默认 None、两个 account_snapshot 接缝、public_json、窄 cfg(test) bridge/回归；classify 原算法不改 | HC-01/06/08/09 |
| `tools/predictfun/local_signer.py` | 731 → ≤1050 | 两私有解析函数加声明上下文与严格附件纯校验；此阶段 RECONCILE 两 pin 不动 | HC-05/07/08/09 |
| `tools/predictfun/btc5m_control.py` | 2353 → ≤2355 | 仅 LIVE_PATHS 登记两个新生产叶 history_execution.rs、account/history_diagnostics.rs；既有 dirty 保留 | HC-09；public_identity 精确覆盖 |
| `src/lib.rs` | 12 → ≤15 | 仅 `#[cfg(test)] extern crate self as polymarket_toolkits;`，使 lib 测试可编译实际 reader 源文件，不加生产能力 | HC-08 实际 classifier/public_json 联通，避免 mock 最终信封 |
| `src/service/predict_fun/account/startup_history_tests.rs` | 1177 → ≤1177 | 只把现有 r20_fixture 改为 pub(super) 供同层新测试复用；不向原大测试叶叠用例 | HC-02/03；fixture 原消费者回归 |
| `src/service/predict_fun/account/history_diagnostics_tests.rs` | 新 → ≤1000 | colocated DTO/原 history/reader bridge/probe；不是新的生产入口 | HC-01/02/04/05/06/08/09 |
| `src/service/predict_fun/fills/history_diagnostics_tests.rs` | 新 → ≤700 | colocated raw transport overlay/计数/降级原因测试；必要 cfg(test) factory 只向测试可见 | HC-03/06/08 |
| `tools/predictfun/tests/test_reconcile_failure.py` | 488 → ≤1150 | 原包装入口新旧格式、负例参数化、真实 native probe、只读身份消费者断言；仅 §5.4 授权词表测试口径修正，其余旧矩阵期望不改 | HC-01/05/07/08/09 |

**G3：** fills 架构例外仅处理本次真实扩展所在的单订单读取体，迁移后落入受控 1201–2400 区；不迁其它下单/累计/inline tests。account.rs 2532 行例外只增加最多 5 行模块接线，闭合既有公共跨 crate 路径与 colocated 测试，不迁 closed/settled 或重构 2500 行。reader 若超过 1200，是同一原失败消费者的有限附件与必要测试增长，独立 Validate 必须 Review；总上界 1250，后续第二种诊断或再次扩展前应先把测试迁同名子目录，不在本轮自动拆平台。control.py 仅两行身份登记、不改其它职责；它与 fills 的下一次实质性扩展仍须按 G3 说明职责/增长及拆分触发。新叶常规目标 ≤1200。任何路径 ≥3600 禁止继续扩张，本文不提供豁免。

**默认只读/禁止扩张：** `predict_fun.rs`、`service/venue.rs`、`account/runtime_claims.rs`、manual_restart、current_takeover、startup_settlement、live/risk/claim/发送门、主交易 bin、Cargo.toml/lock、所有其它 fixtures/tests、固定三单旧桥、公配/activation/guard、07-007 三合同、旧报告/ELF，以及 ROOT 两个保护 skill 路径。不得为扩大 allowlist 找“相关文件”。必要构造点已通过保持公共 snapshot/error schema 不变消除；只有 reader 内部统一 new 增 Option 初始化。

顺序：先定义原出口/纯 schema RED → 迁单读取体并对照轨迹 → notes/首失败附件 → request 保真 → reader 两接缝 → Python 严格关联 → LIVE_PATHS 登记 → 最终候选编译与 HC 自测 → 独立 Validate。上述共享接缝用单张串行 Implement，避免两 worker 同改。任何原不可达路径、公共 schema 冲突或必须改范围外算法，停止报告主控；不得以 Design 优先偷改 RFC/SPEC。

## 5. 可执行 HC-01..09：原入口、selector 与隔离

### 5.1 原 native 与 Python 联通，不把 mock 当 E2E

`account/history_diagnostics_tests.rs` 用 `#[path = "../../../bin/btc5m_reconcile.rs"] mod native_reader;` 只在 lib cfg(test) 中导入**实际 reader 文件**；src/lib.rs 的 test-only 自别名让其原 `polymarket_toolkits::...` imports 指向同一 cfg(test) crate。不复制 classify/public_json，不暴露 production SyntheticTransport、不加 Cargo feature 或生产注入 env。reader 内仅 cfg(test) helper 供该模块消费原 account_snapshot_failure/Failure.public_json/exit，并发出与 main 相同单行 stderr；不能由测试传入最终 JSON。

新 ignored tests 的 exact selectors 固定为 `service::predict_fun::account::history_diagnostics_tests::hc08_native_failure_probe_returned` 与 `service::predict_fun::account::history_diagnostics_tests::hc08_native_failure_probe_degraded`。二者均由 synthetic cold trader 原 account_snapshot 发起（实际穿 runtime_claims/account_read_error/history/fills），在已知健康历史夹具上仅替换原 raw transport 的一处失败响应，不替换 account_snapshot/history 返回值。收到实际错误后调用 reader 原薄出口/序列化，stderr 恰一条原四键信封，进程以原 Failure 的 exit（这两个 HISTORY_NOT_CLOSED 用例均恰 4）结束。前者覆盖 RETURNED 拒绝，后者覆盖 DEGRADED 拒绝；不新增生产参数或 env。

Python `test_hc08_native_history_failure` 在原 `reconcile_account` 调用中，仅 monkeypatch subprocess 的**测试派发边界**，核原固定 argv/cwd/stdio 后启动本次 fresh lib-test ELF 的 exact ignored selector，直接把它的真实 stderr 写到原 stderr_file，返回其真实 exit。原 secret/API source 只用原测试 fake，计数断言无新增读取；不调用真实加载器。不得返回手造 CompletedProcess stderr 或 mock 最终 Failure.result。stdout 仍 DEVNULL；保留子进程 argv/exit/候选身份；故障无 projection，外层 Failure.exit_code 恰 1，零新增资金/订单签名/dispatch。

正向 raw history 复用现有 r20_fixture("history_r20")，负向复用 "history_r20_open"；另以现有 historical_trader("history_settled_zero") 经原 account_snapshot 取得完整健康账户（已有 account.rs:2375 与 startup_history_tests:1156–1159 原消费者基线），交 reader 原 project/write_projection/ExitOutcome。HC-08 的 RETURNED 故障仅对该夹具某个已声明 H 的精确 `/orders/{H}` raw 响应把 status 设为 OPEN（不改全局 orders/matches 列表）；DEGRADED 故障仅对该 H 的原带 orderHashes 的 matches 页制造 cursor loop。不得影响更早账户请求而让测试停在原 history guard 之前。

HC-01 另固定两个 ignored selectors `service::predict_fun::account::history_diagnostics_tests::hc01_native_projection_probe_complete` / `hc01_native_projection_probe_incomplete`，由原 raw 健康 account_snapshot 到 reader 原 project/write_projection/ExitOutcome，再用同一 Python 测试派发边界交原 wrapper 加载真实文件。incomplete 用例仅在原 reader 测试层对所得 snapshot 的 completeness/explanation 作原合法 incomplete 分支夹具变体，不伪称对应真实账户现象；保持该分支原 stderr/exit4 行为，不强套无投影失败的单行规则。只冻结时钟/块元数据等原测试输入来逐字对比输出。原合法 incomplete exit4 投影不得新添加诊断字段。这些是离线 synthetic 消费者，不是实际账户 E2E。已有 fixture 设置可能包含 fake 签名/POST，诊断动作计数从 fixture 完成后检查点起取 delta=0，不能把 setup 假称为全进程零动作。

### 5.2 覆盖矩阵与新 selectors

| HC | 新测试 selector / 原消费者 | 必须证据 |
|---|---|---|
| HC-01 | lib `history_diagnostics_tests::hc01_success_compatibility`；Python `test_hc01_projection_compatibility` | 原 raw 健康 account_snapshot、project/write_projection/ExitOutcome 与 wrapper；exit0/合法投影exit4 字节与原基线相同、无附件；读取轨迹和动作 delta 不增 |
| HC-02 | lib `history_diagnostics_tests::hc02_check_combinations` / `hc02_raw_history_controls` | 7 失败组合+全 true；原 accounting_complete 零量例外；三谓词全集精确，raw 正负控分别真正通过/拒绝原 history guard |
| HC-03 | lib `fills::history_diagnostics_tests::hc03_` | raw 分页 cap/loop/duplicate，typed venue/RPC/serde、完整常量、未知错误；matched=false 与 settled=false 走真实分支；断言是否调用 settled/closed、实际读数及降级三 null |
| HC-04 | lib `history_diagnostics_tests::hc04_` | per-order Err 前后投影/外层 ACCOUNT map 保真；UNAVAILABLE null、原类别/Display/exit 不变；单前全局失败与旧 reader 缺附件不填值 |
| HC-05 | lib `history_diagnostics_tests::hc05_`；Python `test_hc05_` | 两 synthetic H/大小写/完整 synthetic D50/重复同 H/非声明/歧义；双端域+LF+full digest 互验；两个失败订单只查实际首个，不固定第 N 个或稳定 HashSet 首单 |
| HC-06 | lib `fills::history_diagnostics_tests::hc06_` / `history_diagnostics_tests::hc06_`；Python `test_hc06_` | synthetic body/context 含敏感标记、URL/query/JWT/签名/任意大写 token，实际错误链至 reader/wrapper 公共输出无这些标记；降级 last_reason 不泄露；保留已知独立分类 |
| HC-07 | Python `test_hc07_` 参数表，经原 reconcile_account；pure `_native_envelope` 辅测 | 所有 SPEC§7 错型/缺多重复键/未知版本枚举/理由乱序重复或状态不一致/未绑定指纹、2048/4096/65536 边界与+1、混杂日志/多对象/非法UTF8/CR/超时/未知exit/伪stdout；拒整个信封为精确 generic failure，零新增动作 |
| HC-08 | Python `test_hc08_native_history_failure` → fresh lib-test 两个 exact ignored probes | 真 raw→history→外层account_read_error→reader stderr→原包装，native4/外层1、原code/step/reason/无projection；实际附件不断链、余单未读 |
| HC-09 | Python `test_hc09_public_identity_closure`；下述原受影响回归 | 新叶都在既有 public_identity.files；当前原文件SHA、两类binary身份区分；旧 pin/成功/合法exit4/原白名单/未知reason兼容不回归；禁止因旧HEAD硬编码陈旧修改无关测试 |

敏感标记注入原 ApiError/reqwest/serde/降级错误的真实来源；不篡改原 classify 优先级去制造“安全通过”。原 native code/step/reason 白名单不为附件下层词汇扩大。测试拒绝必须断言具体 typed/canonical 出口，不以任意非零判通过。

### 5.3 后续定向命令（本卡不执行）

以下 cwd 均为最终候选 BOT；ROOT `.venv/bin/python` 必须实际使用。在既有 bwrap 禁网/PID/clearenv 方法中执行，仅只读挂最终源码、Cargo.lock/缓存/toolchain、必要公开测试输入/项目 venv，私有 HOME/TMP、scratch 可写 target；不挂真实环境文件、keyring/socket/DB/activation 或生产 ELF。`TMPDIR`、`CARGO_TARGET_DIR`、pytest `--basetemp` 全在执行 worker 本人 scratch；清 PYTHONPATH/PYTHONHOME，CARGO_NET_OFFLINE=true。隔离不可建立即停，不退回联网执行；不为本卡重放旧被拒聚合脚本。

```text
/home/pascal/.cargo/bin/cargo test --locked --offline --lib --no-run
/home/pascal/.cargo/bin/cargo test --locked --offline --bin btc5m_reconcile --no-run
/home/pascal/.cargo/bin/cargo test --locked --offline --lib history_diagnostics_tests::hc -- --nocapture
/home/pascal/.cargo/bin/cargo test --locked --offline --bin btc5m_reconcile -- --nocapture
/home/pascal/.cargo/bin/cargo test --locked --offline --lib service::predict_fun::request::tests -- --nocapture
/home/pascal/.cargo/bin/cargo test --locked --offline --lib service::predict_fun::account::startup_history_tests::r20_non_atomic_cash -- --nocapture
/home/pascal/workspace/yquant-investment/.venv/bin/python -B -m pytest tools/predictfun/tests/test_reconcile_failure.py --collect-only -q
/home/pascal/workspace/yquant-investment/.venv/bin/python -B -m pytest tools/predictfun/tests/test_reconcile_failure.py --tb=short -s
```

先 collect/列出 exact selectors，空选择不算 PASS。lib-test ELF 从本次 cargo 编译输出取得真实路径，供 Python test-only fixture 使用（只在测试进程约定，不增加生产 env/CLI）；probe argv 为 `<fresh-lib-test-ELF> --ignored --exact service::predict_fun::account::history_diagnostics_tests::hc08_native_failure_probe_returned --nocapture`，另一项把末尾 selector 改 `_degraded`。其 native4 为被包装子进程预期失败，不当 cargo/pytest 的 PASS exit；外层测试本身必须原生 exit0。

`--lib history_diagnostics_tests::hc` 只运行新 HC 常规用例，不运行 ignored probes；后者只由 Python 原入口测试启动。受影响 request/fills/history/reader 的整体 cfg(test) 必须真实可编译。原 reader 小型测试组全跑；不跑全 lib/旧 123/2/旧全部 Python/R25 runtime 矩阵。原成功快照/读取体迁移不变由上述正控与必要 fills 读取回归证明；新增 HC-03 必对照原 `read_order_execution` 薄包装与 observed 的 snapshot/Err/轨迹，使用独立 fresh fixture，避免 generation/缓存复用掩盖差异。金融算法未变证据仅限原条件适用复用，不冒充新候选测试。

最终自测与独立 Validate 均保存真实 argv/cwd/native exit、selectors、实际断言、候选 ROOT/BOT HEAD+精确差量/source identity、fresh lib-test ELF 来源；不合并重复批次数、不把 cfg(test) 编译当业务或账户证明。不改旧全量身份测试中历史 HEAD/pin 常量求绿。

### 5.4 Pascal 批准的词表测试专属修正（2026-12-06 最终双向口径）

来源：原卡 `t_6232e766` run4435 的 `evidence/implement-4435/verification-results.md` 及 Kanban comment4715 后，Pascal 对“仅修测试口径、不改生产行为、续接原实现和独立验收”的建议明确回复“同意”。本节仅替代 §4 测试文件行和原卡中针对这一词表断言的“不改旧回归期望”限制，不授权修改其它旧断言、生产白名单或生产逻辑。RFC/SPEC V1.0 的公开行为不变，§3.4 的旧三键兼容与新四键拒绝规则不变。

1. 唯一新增编辑范围为原 `tools/predictfun/tests/test_reconcile_failure.py` 内的 `source_reasons()`、对应词表断言及必要行为反例，仍受原 ≤1150 行上限约束。主控维护本节与卡面，developer 不修改正式契约；本轮无需重写 RFC/SPEC、另建任务或增加阶段。
2. 来源提取只计生产源码，排除 `#[cfg(test)]` inline 块及独立测试叶/测试目录，不能以删除任意原因 token 或按 `SYNTHETIC_` 前缀过滤来冒充来源修正。既有测试叶中的 `SYNTHETIC_FAILURE/SYNTHETIC_ARCHIVE` 不得进入生产集合。仅修现有定向提取器，不建立通用 Rust 解析平台。
3. 精确双向集合口径取代 V1.1 的“冻结白名单不得缺失来源”：生产源码集合减冻结 `NATIVE_REASONS` 恰为 `RESTART_APPROVAL_REQUIRED`、`RESTART_APPROVAL_DRIFT`、`RPC_LIMIT_EXCEEDED`、`STARTUP_PROOF_BUDGET`、`STARTUP_PROOF_TIMEOUT` 五项；冻结 `NATIVE_REASONS` 减生产源码集合恰为 `AUTHORIZE_FAULT`、`BALANCE_FAULT` 两项。这两项是冻结表已有、仅在 `account/r16_tests.rs` 中有来源的遗留项，不伪装成生产来源、不从冻结表删除；以精确集合和原测试叶归属锁定，不泛化成任意遗留例外。`RUN_STOPPED` 有现有扫描范围内 `venue.rs` 的 `SendCheckDetail::RunStopped` 生产映射，须由测试提取器识别该实际来源，不硬塞 token 或泛扫其它无关枚举来扩大原因集合。右侧五项不得被吸收进冻结表。不改为宽泛 subset，不允许未知新增项静默忽略；任意其它双向差集须失败并报告。
4. 五项分别经原包装解析路径证明：旧精确三键信封仍映射 `UNCLASSIFIED`；新四键在附件本身及声明关联均合法时仍因 reason 未在冻结表而拒绝整个信封，保持原 generic 外层失败且无 `native_error`。两项遗留白名单原因则在旧三键和其它条件合法的新四键中均按现有规则原样接受，不改 parser 行为。不得使用一个本已畸形的附件制造假反例。纯解析/原 fake 入口的动作预算沿用 §5，不读取真实认证。
5. 此续接不改 Rust/Python 生产源码、任何 pin/ELF、金融算法、错误优先级或读取预算。原 run4434 拒绝与 run4435 红灯按原字节保留，不追认历史 PASS。developer 在原卡修正并实际运行受影响测试，未变 Rust 证据仅按候选/输入适用性复用；原 reviewer 在 `t_023ed3d5` 对最终候选独立验收，开发自测不替代之。

最终重锚来源：run4436 的 `evidence/implement-4436/verification-results.md` 和 comment4719 closure ledger 后，Pascal 明确同意“左侧恰两项遗留例外、右侧仍恰原五项、补 RUN_STOPPED 提取、验证遗留接受行为”的建议。已闭合开发自测为来源污染反例、右侧五项及十个三键/四键行为反例；仍开放项为这两项左侧口径与 RUN_STOPPED 提取。run4436 的145 passed/1 failed 保留为历史，不追认通过、不再无修改重跑。本轮新增编辑范围仍仅原测试文件；原卡及独立 Validate 继续沿既有依赖，不重建图、不豁免验收。

本节是测试口径授权，不是实现完成或独立 PASS。§7 中 T2 时点的 NOT_RUN/待 Gate 为原阶段记录，不覆盖后来 Kanban 事实；账户 `NOT_ESTABLISHED`、生产 `NOT_AUTHORIZED/HOLD` 不变。

## 6. 只读新制品、public_identity 与两 pin 落地闭包

**实际代码依据：** local_signer.py:495–504 在取 key 前检查固定 RECONCILE_BINARY 的非 symlink/可执行/实际 SHA，随后只执行它；不调用主交易 ELF。control.py::public_identity 遍历 `LIVE_PATHS` 计算当前文件 SHA，加入 ROOT/BOT HEAD，live 模式的 `binary/binary_sha256` 是原 LIVE_BINARY tuple；它不验证“当前 Rust 源必须等于主交易 ELF 的编译输入”。因此身份应明确记录“新源码+新只读 reader+旧 live binary”，而不是伪称同一批重建了两 ELF。

1. **候选离线阶段：** 两新生产叶进入原 LIVE_PATHS；原已有 fills/account/startup_history/request/reader/local_signer/control 输入继续覆盖。不添加测试叶到生产 LIVE_PATHS；src/lib.rs 的自别名只有 cfg(test)，另列测试输入。`public_identity` 原函数/候选摘要算法/HEAD 精确语义保持，不删字段或绕过未存在的输入。
2. **独立 PASS、主控签收后构建：** 在只读同一最终候选与 fresh scratch target，唯一普通 release 命令是 `/home/pascal/.cargo/bin/cargo build --locked --offline --release --bin btc5m_reconcile`。不加 `--bin polymarket-toolkits`，不安装依赖；先记录构建 source 输入清单/HEAD/路径→SHA、Cargo.toml/lock、toolchain 身份与原生 exit，构建后核 `.d` depfile 覆盖两新叶和真实 Rust 输入并与最终候选逐项一致。不把 lib-test ELF、旧 ELF 或复制改名当新 release。
3. **新目标固定：** ROOT `data/reports/2026-12-05-btc5m-history-closure-diagnostics/evidence/artifacts/diagnostic-v1/btc5m_reconcile`，同目录 `build.json` 记录实际构建 argv/cwd/exit、source identity、ELF SHA256/BuildID/权限/depfile与对应独立候选结论。目标已存在或复制结果不明即停，不覆盖重试；旧 2026-12-04 artifacts 及旧 PASS 全保留。新 hash 只能由新文件实际计算，不在本文填假值。
4. **落地唯一 pin 更新：** 仅 local_signer.py 的 `RECONCILE_BINARY` / `RECONCILE_SHA256` 两赋值绑定上述新路径/实算 SHA；原控制器 `LIVE_BINARY` / `LIVE_BINARY_SHA256` 两赋值、原主交易 ELF 字节和路径不动。先 reader candidate PASS，再落地；这是后续卡的权限，不混入离线实现或本 T2。
5. **最终身份证明：** Rust 源/锁文件与已验候选及 build manifest 相同；落地后 local_signer 的两赋值差量单独记前后身份，control 只含预先验过的两叶登记。重新用原 public_identity 记录当前源文件集合/实际 SHA 与 HEAD、新 reader path/hash，另外独立核原 LIVE_BINARY 路径/实际 hash 等于未变 pin。不要将 public_identity 的 `binary_sha256` 标签改成 reader 或覆盖历史 candidate_digest。新 public identity 是新的候选身份，不匹配旧批准/activation 不得补写或强行复用。
6. **独立消费者核对：** 禁网、不认证，以落地的原 `local_signer.reconcile_account` 检查真实路径/hash/argv，测试派发边界在到达取 key 前/通过 fake key 后按既有测试隔离；明确没有真实加载器或账户读。另对新普通 reader 做无凭据 `--help/--version` 和实际 reader 单元/边界证据对照，区分普通 ELF/lib-test ELF。核新 pin 能选中新 reader、旧 hash/改字节/符号链接候选被原门拒绝、两新叶为 source identity 成员、旧 live tuple/ELF 未变；不以只看常量或“tool success”宣称已选中。

public_identity 的 live binary tuple 并不授予当前源码 live 发布资格；本轮明确不提供主交易新 source→ELF 一致性结论。若后续真实消费者发现冻结身份合同要求同步主交易 ELF/其它 pin 或范围外配置，STOP 报告主控，不以本设计推断放宽校验、四 pin 全改或擅自双 release。

## 7. 阶段、停止规则与当前交接

阶段顺序只沿已批链：本 Design → 主控三层/Design Gate → 最小离线 Implement → 独立 Validate HC-01..09 → 主控签收 → 对应只读制品/两 pin 落地及独立消费者核对 → 主控卡固化预算/证据/停手后一次有界真实账户定位。本文不新设运行平台、Activation 审批或独立长期服务，不自建下游。后续真实读完整 50 声明、沿原受控认证；无附件/新故障/UNCLASSIFIED 都如实记录，不重试求绿、不删订单或改资格。诊断得出指纹/三判定仍不是正式双读、有效 S3、seed 或账户/生产 GO。

回退是停用未发布候选、保留失败与旧 reader/PASS，不覆盖旧制品、不回滚共享树、不复原他人 dirty、不清 latch/guard 或自动改 pin。原 release/身份不一致、超 allowlist/行数、必要反例失败或公共合同冲突即停止相关分支并报告；文档静态完成不能抵消实现/运行未验证。

授权原样继承：“不改 07-007/旧报告或上述既有 dirty；禁止 Git 写操作、依赖升级/无关重构、Hermes/其它平台/profile/fallback/权限/凭据/调度修改、生产 DB/schema、任何交易/撤单/兑付/转账/实盘启动。不重放旧被拒聚合 hash/分类审计；安全拒绝按动作级停止，不能换工具/执行者绕过。”本 T2 仅写本文；未来明确获派的候选/落地卡才可在各自授权中对保护文件新增上述窄差量，既存 dirty 仍不得归因/清理。

设计必需决策已在 §2–6 收敛；planned implementation 不使用 finding severity。当前文档自查 open blocker/major/minor=0/0/0，待主控独立 Gate；不代表候选已验收。实现、编译/业务测试/HC、制品/pin、账户定位全部 NOT_RUN；旧可选聚合静态断言/计数/自评步骤维持 NOT_EXECUTED/OMITTED，不用其它脚本重放。实际模型按本 worker session 日志 checkpoint 在 Kanban 交接，不把 task override 当全会话模型证明。

## 8. 版本记录

| 版本 | 日期 | 变更 |
|---|---|---|
| V1.0 | 2026-12-05 | 冻结栈内 notes/typed context、原短路与跨 crate 接线、严格四键附件、G3/allowlist/HC 原消费者及 reader-only source/artifact/pin 闭包；不改前置合同或生产状态 |
| V1.1 | 2026-12-05 | Pascal 批准仅修词表测试来源及精确五项差集，并补三键兼容/四键拒绝反例；不改生产白名单、生产行为或 RFC/SPEC，复用原 Implement/Validate 链 |
| V1.2 | 2026-12-06 | 经 closure ledger 和 Pascal 再确认，精确锁定左侧两项冻结遗留、右侧原五项及 RUN_STOPPED 生产来源；补遗留原因原接受行为，不改生产逻辑，替代 V1.1 左侧为空口径 |
