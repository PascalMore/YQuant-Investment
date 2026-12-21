# SPEC-07-008：BTC5m 历史闭合失败诊断 I/O 与验收契约

## 元数据

| 项 | 值 |
|---|---|
| 版本 / 日期 | V1.5；2026-12-21，Asia/Shanghai（UTC+08:00） |
| 作者 / 需求来源 | YQuant Principal；t_9f3ec431；[RFC-07-008 V1.4](../../rfc/07_trading/RFC-07-008-btc5m-history-closure-diagnostics.md) §1–6；Pascal 第一步确认，t_6c11871a/run4864、#5708/5709；HC-03 例外见 t_30dd5ef9 #5716–5719；身份校准见 t_8f6705ff #5734、#5735 |
| 继承 | [SPEC-07-007 V1.69](SPEC-07-007-btc5m-live-parity-and-operations.md)、[RFC-07-007 V1.68](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md)、[Design-07-007 V1.81 含至 E11 的补记](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md)；仅继承现行直接约束，不继承历史 HEAD、改 pin 或启动许可 |
| 定位 | 仅本次原只读失败解释的补充契约；不是业务/金融语义变更；T1 不实现、不构建、不认证、不改 pin |
| 对应 Design | [DESIGN-07-008 V1.5](../../design/07_trading/DESIGN-07-008-btc5m-history-closure-diagnostics.md)；本次限域同步待主控复核与契约独审，不代表实施放行 |

## 1. 功能与决策映射

| ID | 冻结需求 | 契约 / 验收 |
|---|---|---|
| F-01 | 无投影失败保持原优先级、exit/code/step 和合法原因；旧成功及合法 exit 4 投影字节语义不变 | §2、§6；HC-01/08/09 |
| F-02 | 唯一关联失败订单，三判定、未知/无快照/多条件及有界原因 | §4–5；HC-02..05 |
| F-03 | 原请求 typed 调用方→reader→包装，精确保留八类请求原因，仅新增一种同次历史附件适用情形 | §3–6；HC-06/07/08 |
| F-04 | 最小候选、真实消费者与 G3，不新增框架或无关测试 | §3、§7；HC-08/09 |
| F-05 | 隔离证据≠正式候选；独验并签收后构建，只读两 pin 与最终身份再独验；不含真实读取 | §7–9；HC-09 |

## 2. 输入、配置与不变项

- `local_signer.reconcile_account(config, rpc_url, orders, output, *, environment, observation_intent=None)` 公共签名、固定 reader 选择机制、argv/路径规则、认证来源、300 秒 timeout、stdout DEVNULL 不变；仅 §8 落地替换 reader 路径和 SHA256。无新参数、配置、env 开关、任意 hash 查询、端点切换或第二执行器。
- 原声明校验与完整有序输入不变，不删单、补单或缩成事故单。保留 [原 input-sources](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/evidence/read-01/input-sources.json)完整 50 项及其[历史分类](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/evidence/offline-diagnosis-02/declared50-evidence-association.json)，不重算、不据此排除任何项，不用历史数目代替当次声明。仅用合成输入测试。
- 07-007 的 K0/2000bps/独立 B、S3/F2/Q1、必要历史/资金归属、未知 STOP、latch/发送门、双读及 seed 不变；不恢复旧 13 完整付款 proof 前置，不强填 S3 或重建已验 current takeover。
- 不改变原 fail-fast、HashSet 遍历、请求/重试/分页预算、网络调用数或原失败优先级；诊断只能使用原调用已得到的内存事实。不能为收集原因继续执行原本短路的网络读取、余单扫描或链上判定。
- 区分父卡记录的 2026-12-18 `READ_UNAVAILABLE/account_snapshot/UNCLASSIFIED`（native 3）与 2026-12-05 [历史回执](../../../data/reports/2026-12-05-btc5m-current-takeover-readonly/evidence/read-01/sanitized-receipt.json) `RECONCILIATION_REQUIRED/account_snapshot/RECONCILIATION_REQUIRED:HISTORY_NOT_CLOSED`（native 4）。二者均无账户投影，包装 `LAUNCH_FAILED/reconcile/READ_FAILED`、`Failure.exit_code=1`。不回填真实 HTTP、订单或原因。
- 232827 仍为故障前驱：原入口首读前拒绝，归档、S3、诊断或组件核清均不能使其获得启动、A4、seed、派发及后继资格（07-007 SPEC 现行 RR27-07/08 替代条款）。不恢复旧专项正控。
- 其它既有情况保持原行为，包括原 exit 4 **已有合法 read-only 投影**的非本次分支；不将其一概改为“exit 4 永不有投影”。本补充仅约束原本无投影的失败路径，不能借诊断改成功路径的接受语义。

## 3. 真实接缝、候选文件与 G3

路径相对 BOT=`skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits`。基线见 RFC §2。隔离候选来源为 `data/reports/2026-12-19-btc5m-read-diagnostic/evidence/` 下 `diagnostic.patch`（SHA256 `ffd6656fd73798a7f2ff8e89ebd977c4f39efdb0de9cc126f05e3c41bc00d31a`）、`implement/checks.md` §四件 SHA256 和 `validate/report.md`（SHA256 `f8fc5d94700dc6981c69624ba105bb51776e265aa27fdeeca9b9658a2d9c489b`）第 20–42 行。下表前四行的前像与隔离补丁均为历史对照；run4870 已写共享候选，未验收。保留原件、四对摘要、逐处差异、偏离理由与新摘要核验，不以补丁 hash 代替实际身份。

| 累计候选路径（非续作写域） | 采纳前 → 隔离补丁 → run4870 / 专项总上限（wc -l） | 原采纳内容或唯一续修项 |
|---|---:|---|
| `src/bin/btc5m_reconcile.rs` | 1184 → 1213 → 1246 / 1250 | `account_snapshot_failure` 校验同次 typed 来源与附件，沿原 `Failure::public_json`，不改全局分类优先级 |
| `tools/predictfun/local_signer.py` | 824 → 843 → 847 / 1050 | 精确分类、`_native_envelope` 和 `_read_failure`；候选不动 pin，§8 落地另限两赋值 |
| `src/service/predict_fun/account/history_diagnostics_tests.rs` | 227 → 357 → 422 / 1000 | HC-06 原断言定点替换、请求投影反例及 HC-08 unavailable 真子进程探针 |
| `tools/predictfun/tests/test_reconcile_failure.py` | 915 → 1090 → 1138 / 1150 | 三/四键、原入口及跨语言增量；本次仅后续 developer 可替换 HC-09 :908–909 两个期望字面量，行数仍为 1138 |
| `src/service/predict_fun/fills/history_diagnostics_tests.rs` | 不属旧补丁；HC-03 修前 202 → 修后 252 行 | §7 健康轨迹比较与最小局部正反控已落入候选，修后冻结，不再开放 |

**至 HC-09 A 结束，第一至三件及第五件按 Design §4 现行摘要逐字冻结。** 第四件 run4870 历史后像与本次修前 SHA256 同为 `318dfb9a77031c5065f01fd5a694d3ae7ece3ee983bc1fb007fe02231c9d05c8`；仅按 §8 替换两个右值，其余字节不动，修后另实算、复核并冻结 SHA256，不能沿用修前值。不重做采纳或历史 RED。沿用全部既有专项上限及项目 G3，不删断言或挤行求达标。`src/service/predict_fun/` 下 `fills/history_execution.rs`、`account/history_diagnostics.rs`、`account/startup_history.rs:757–893`、`request.rs:215–232`、`account/runtime_claims.rs:773–796,986–991` 只读复用，不再迁移、改 DTO 或加故障平台。

其余源码、测试、`src/lib.rs`、Cargo.toml/lock、配置、保护项和旧证据不动。`tools/predictfun/btc5m_control.py` 的 `LIVE_PATHS`（基线 78、121–123）已含 reader 与两生产叶，禁止再登记或加测试叶。`tools/predictfun/btc5m_launch.py:1634,1801,2167,2251,2348` 仍使用原 `public_identity` 比较和包装，不改也不启动。超出当阶段写域、身份漂移或依赖主交易变更即停报。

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

附件 `reasons[]` 是**观察到的判据或失败类别**，不是支付/资金或根因定论。以下 14 项不变；§6 的请求 `reason` 是信封字段，不进入本枚举。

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
| `VENUE_READ_UNAVAILABLE` | 原订单读取请求边界（含 authed GET、缺缓存时原 market GET）已由 notes 观察到 typed ApiError 或 reqwest::Error；不能仅凭 Display、外层分类或字符串“HTTP”判断 |
| `READ_DEGRADED` | 原 fills 内层 error 分支确实执行并返回降级快照；不是所有 reader 错误 |
| `UNCLASSIFIED` | 已发生错误但不属于上述明确分类，或原因信息无法安全取得；不得推测 RPC/链上未闭合 |

映射只读 typed 值或匹配**完整精确常量**，禁止通配前缀/大小写形状认可，更禁止把任意 raw string 加到枚举。原 last_reason 仍可由既有逻辑私有保留，但不作为公共附件字符串字段，也不转存原始体。任意自定义大写敏感 token 同样不能通过。

RETURNED 至少包含与所有 false 对应的三个谓词 token 的相应子集；只能另加本次确实观察到的 CUMULATIVE_MISMATCH/SETTLEMENT_UNPROVEN 等。DEGRADED 必含 READ_DEGRADED，再加实际观察到的有限下层原因；安全分类失败时加 UNCLASSIFIED。UNAVAILABLE 不含 READ_DEGRADED 或三个谓词 token，含安全下层分类或 UNCLASSIFIED。**UNCLASSIFIED 不能用来清除已经确定的三判定或其它独立原因**；单个未知异常与已知另一个条件可并存，数组是去重集合，不按错误文字拼接。

## 6. 原失败链与公共信任边界

### 6.1 唯一新增的信封原因语言

Rust 和 Python 对解码后的完整字符串逐字匹配，大小写敏感、不 trim、不补零、不认前缀。`OP` 只取下表字面量（定位相对 `src/service/`）；`R` 只取 `OP + "_READ_UNAVAILABLE"`，或在此后恰接一次 `"_HTTP_" + S`，S 全匹配 ASCII `[13-5][0-9]{2}`（100–199、300–599）。不得用 Unicode 数字或任意三位数替代。`R` 与原 `NATIVE_REASONS` 分开判定。

| 既有调用位置 | OP 与含义 |
|---|---|
| `predict_fun/account/runtime_claims.rs:792,990` | `ACCOUNT` 是 account 分支；`RUNTIME_ACCOUNT` 是外层投影，不覆盖已有 typed 操作 |
| `predict_fun/account.rs:342,388` | `OPEN_ORDERS`、`POSITIONS` |
| `predict_fun/account/startup_history.rs:668,765,785–788,880` | `MATCHES` 是全局历史页；`HISTORY_ORDER` 是逐单读取，包括原市场补取及 execution 读取错误 |
| `predict_fun.rs:892,915` | `SETTLEMENT_MARKET`、`SETTLEMENT_CATEGORY`；不把辅助读取错误统改为账户或历史订单错误 |

`request.rs::account_read_error` 先保留已存在的 VenueError 和原附件；否则 ApiError 只取其 status，reqwest::Error 只投影无后缀形式，serde/其它沿原路。无状态不等于超时、未发请求或没有响应；OP 不是登录端点、URL 或根因。并发 join 后仍按 positions → open_orders → account/身份 → chain → history 取错，positions 失败不启动 history；只解释原本返回的那个错误。不从失败链文本猜操作或借用另一个分支的状态/附件。

### 6.2 Rust 发布条件

`run` 中 prepared 和普通 snapshot 两出口（基线 693、696）仍在 `write_projection` 前返回。保留 `classify` 优先级。发布 R 必须能从**同一错误** downcast 得 `VenueError(code=ReadUnavailable, step=OP, reason=R)`，原 reason 与投影逐字相同，公开值恰 `code=READ_UNAVAILABLE, step=account_snapshot, exit=3`。仅有相似 Display/context、操作错配、错误类型/码不符、空白修剪后才相等或畸形请求 token 均不得获得新分类或附件。保留原 code/step/exit；不可信候选串降为安全三键 `UNCLASSIFIED`，原本无可分类 token 的 `READ_FAILED` 路径不变。不能把任意大写文本视为安全来源。

- **新增类别**：仅 R 的 OP 为 `HISTORY_ORDER`，且 `from_error` 取到同次首失败原附件、`to_public_value` 通过 §4–5（含 distinct H 恰一匹配）、`snapshot_state=UNAVAILABLE`、两个 triple 六值全 null 且 `reasons` **含** `VENUE_READ_UNAVAILABLE` 时，必须原样发布四键。不是任意 UNAVAILABLE，也不要求所有场景数组都只有一项。不得按 R 反造附件。其它七种、无附件、关联失败、状态/原因不符、校验/序列化失败或超限只发三键，保留已证 R 和原 exit。
- **旧类别**：原 reader `known_reason`（基线 233–239）及其附件判据不扩大，不以 Python 更大的旧集合替代；原合法 `RETURNED/DEGRADED/UNAVAILABLE` 不套新增请求限制。不得借 sanitize 兜底所得 `UNCLASSIFIED` 给伪造请求挂附件；旧合法字面量与降级产物须区分。
- **补丁审查点**：`diagnostic.patch:8–33` 只对部分 `HISTORY_ORDER` 的 sanitize 失真先返回，且 `split_once` 看的是处理后字符串。非历史 typed 伪造串（如 POSITIONS 携带非 ASCII 状态）可先变为 `UNCLASSIFIED`，再落入旧附件分支；基线 `sanitize` 也只检字符形状。正式候选须在该出口封住错配/伪造回落并实测，不以“只断言没有第四键”证明原因安全。不改变其它旧合法分支或通用错误算法。

### 6.3 Python 接收与失败降级

`_read_stderr` 只取 limit+1；整个原流非空、≤65536 字节（含可选单末尾 LF），严格 UTF-8 单行单对象，拒 CR、其它换行、日志、拼包、非法 JSON、非有限常量、任意层重复键及 `credentials` 键。`_native_envelope` 只收 §4.1 两种 exact 键集，前三值须字符串，code/step 各在原 `NATIVE_CODES/NATIVE_STEPS`。四键再核去单 LF 后原行 ≤4096、附件 JSON 值原始 UTF-8 span ≤2048（含内空白与转义，不紧凑重编码）、§4–5 全部结构及本调用 `orders` 唯一匹配。畸形、深嵌套、解码或 span 取值失败（含 RecursionError）整包拒绝，不能抛解析文本。三键沿用 65536，不追加 4096。

`_read_failure` 只在有子进程结果且 `type(returncode) is int`、值在 `{2,3,4,5,64}` 时可能添加 `native_error`，其中 `native_exit` 只取真实退出码，不信 stderr 自报。以下在上述共同门通过后判定；“原样”均指保留解码字段值并附该 exit，不改外层失败：

| 收到的原始 reason / 上下文 | 三键 | 四键 |
|---|---|---|
| 原 `NATIVE_REASONS` 字面量 | 原样 | 仅 `account_snapshot` 且附件合法则原样，否则整包拒绝；原 exit 规则不变 |
| R 且 `READ_UNAVAILABLE/account_snapshot`，exit 3 | 原样，含无附件的历史请求 | 仅 HISTORY_ORDER 且满足 §6.2 新附件全部可见条件时原样，否则整包拒绝 |
| R 且上述 code/step 正确，但 exit 非 3 | 整包拒绝 | 整包拒绝 |
| 未知或畸形字符串，或 R 配其它**已知** code/step | 保留原 code/step、合法 native_exit，reason 仅 `UNCLASSIFIED` | 整包拒绝，不得先兼容映射再接纳 |

整包拒绝、未知 code/step、无结果、超时、信号、非法退出码或捕获失败均只留原 `LAUNCH_FAILED/reconcile/READ_FAILED`、exit 1，不带 `native_error`。不抢救三字段、不捞尾行、不截断或重试。合法投影先走 §2 原分支，不以 stderr 重判。两端禁止原 hash、签名、身份、URL/path/query、游标、JWT、令牌、凭据、HTTP/RPC body、last_reason、自由文本、Debug/trace、错误链进入公共失败输出；不调日志环境取证。

### 6.4 旧词表控制

沿用原 `source_reasons()` 范围与双向**精确**差集：生产提取减 `NATIVE_REASONS` 恰 `RESTART_APPROVAL_REQUIRED`、`RESTART_APPROVAL_DRIFT`、`RPC_LIMIT_EXCEEDED`、`STARTUP_PROOF_BUDGET`、`STARTUP_PROOF_TIMEOUT`；反向恰 `AUTHORIZE_FAULT`、`BALANCE_FAULT`（仅 `account/r16_tests.rs` 遗留）。前五逐项三键降 `UNCLASSIFIED`、其它条件均合法的四键整拒；后两在合法三/四键均原样接受。保留 `SendCheckDetail::RunStopped` 的 `RUN_STOPPED` 生产来源，排除 cfg(test) 与测试叶而非过滤 token 前缀。新语法单独双端验证，不加入旧表、不放宽集合为子集，也不改其它旧断言求绿。

## 7. 可执行离线验收矩阵

以下为 Implement 自测及独立 Validate 必需覆盖，不是本次静查结果。按 #5734、#5735，run4878 未调整正式树的历史证据仅在输入、依赖、条件和断言仍适用时逐项复用，不重跑 221 项；仅待一次 HC-01 新旧对照及受影响的 HC-09 A。定向命令/selector、隔离与候选绑定见 Design §5–6；使用原 raw/synthetic transport 和受影响模块 cfg(test)，不调用网络/真实账户。每项留真实 argv/cwd/native exit、断言及未覆盖边界；不要求为每一原因全账户重放，不要求重跑旧 123/2 或旧 release。

| ID | 输入 / 实际消费者 | 必须断言 |
|---|---|---|
| HC-01 | 原 native 成功账户读取及 reader→local_signer 原成功消费者，含原合法投影 exit0 和既有 exit4/合法投影兼容 fixture | 成功对象/JSON bytes 及业务判定与既有基线相同，无诊断字段；原调用/签名/资金动作计数不增加 |
| HC-02 | 原 history guard：pages/accounting/Final 各单独 false、所有组合（七种），另全 true 正控；accounting 使用原方法，含零成交已知零字段例外 | 每种 gate/observed 三项精确、同时失败不覆盖；原拒因/exit4/无账户投影；全 true 不得生成失败附件。单元可构造执行快照，但至少一正一负需贯穿原 history 的 raw 读取消费者 |
| HC-03 | 原 fills 错误降级路径：page cap、cursor loop、duplicate、typed venue read、typed RPC read、typed/精确字段错误和未分类错误；原 ChainRead::settled 返回 false、matched=false 的非异常路径；双 fresh 健康对照 | 降级 gate 三 false/observed 三 null、READ_DEGRADED+准确有限分类；未分类不伪称 RPC；非异常谓词与具体观察并存。覆盖可分层，不需每类都跑全账户。仅健康轨迹按下述配对规则比较 |
| HC-04 | 原 per-order 快照前 Err、首个订单前失败、旧三键 reader、缺附件、原因不可用 | UNAVAILABLE 三 gate/observed 均 null（若有合法订单附件）；无订单不输出指纹；缺附件不填 false/零。原错误优先级/code/step/reason/exit 不变，不强改为 HISTORY_NOT_CLOSED |
| HC-05 | 两个不同已声明 synthetic hash、大小写变体、完整 50 声明 fixture（非真实账户），输入顺序变化、两个失败订单/同单多条件；非本声明指纹及歧义映射校验反例 | 固定域/包含0x/LF 的 full SHA256 双端一致；同 H 同指纹、关联唯一，未访问不是通过；不依赖第 N 项定位/稳定首单；不缩声明或新增查询。注入歧义只测试校验器，不伪称真实 SHA256 碰撞 |
| HC-06 | 在下层 error/body/context 注入明确 synthetic 敏感标记、URL/query、令牌/JWT/身份签名、任意大写 token；经原 fills/history/classify/public_json 与 wrapper 失败消费者 | stdout/stderr 公共 JSON、Failure.result、无成功输出文件均无这些标记；只出现有限枚举、R 或 UNCLASSIFIED；原 last_reason 不外溢。以真实 `request.rs::account_read_error`/cfg(test) 命中核对八调用方×四后缀逐字保留及伪造 R 退 `UNCLASSIFIED`；合法原词不受新语法影响。不以擦掉标记后的任意串替代 strict schema |
| HC-07 | 真实 reconcile_account 包装入口；附件未知/缺键/多键/重复键/版本/枚举、bool↔int/null/字符串错型、非法指纹、未声明指纹、理由重复/乱序/不一致、2048/4096/65536 边界与超限、混杂日志/多 JSON/非法 UTF-8、超时/未知退出码/伪 stdout | 旧信封按 §6.3–6.4 兼容。未知 code/step 或非法 exit 均整包拒绝。通过 §6.3 共同门后，R 配 `READ_UNAVAILABLE/account_snapshot`：exit 3 时三键原样透传，四键仅 `HISTORY_ORDER` 同次附件满足 §6.2 全部可见条件时原样透传，否则整包拒绝；exit 非 3 时三、四键均整包拒绝。R 配其它已知 code/step（如 `READ_UNAVAILABLE/rpc`、`HISTORY_ORDER_READ_UNAVAILABLE_HTTP_502`、exit 3）或未知/畸形 reason 字符串（含 502X、非 ASCII 状态）：三键保留 code/step 和合法 `native_exit`，reason 仅 `UNCLASSIFIED`；四键整包拒绝。伪造/非法附件、重复键、超限、深嵌套整包拒绝；整拒只留原 generic failure，不抢救三键、不截断/捞取/补读。限长按实际 UTF-8 字节检查，bool 不接受 int。解析器纯测试零调用；入口测试仅原有固定一次 reader fake 调用及既有认证加载，无额外 subprocess/keyring/API source 调用；签名、资金及交易 dispatch 均为零 |
| HC-08 | 原 reader account_snapshot 无成功投影的 native 失败→stderr→原 _read_failure/reconcile_account，使用原 raw transport/真实错误传递；不是仅 mock whole-native 成功 | 原 native exit4、code/step/reason、外层 Failure.exit_code=1及无 projection；附加 typed 信息穿过真实接缝，不丢在 account_read_error/classify 中；不触发资金/订单签名/dispatch，不继续余单。含真实合成 HTTP 502 跨语言必验：native exit 3、一次派发、`HISTORY_ORDER_READ_UNAVAILABLE_HTTP_502`、附件 `UNAVAILABLE`/`[VENUE_READ_UNAVAILABLE]`、唯一指纹与外层一致，无成功输出文件及敏感标记。旧 2026-12-05 exit 4 对照不混同 |
| HC-09 | 构建前：受影响 fills/history/reader cfg(test) 及原 test_reconcile_failure 全量覆盖按上文核；在未调夹具的修后正式候选定向独验 `test_hc09_public_identity_closure` 和 §8 全 P；落地后另验 | 无回归、旧白名单及严格解析不放宽；不得用新 mock 避开原调用链；原 current_takeover/风险消费者仅按真实影响定向验证，未变证据限定复用；不重建旧能力或声称账户/生产通过 |

**HC-03 唯一新增例外**（`hc03_raw_failures_and_migration_parity`，仅 `fault=""`）：

- 保留 `read_order_execution` 与 `read_order_execution_observed` 各自 fresh `read_fixture()`、原快照逐字段相等及各自 setup 后 posts/signs 增量为零。每侧恰 12 次调用；原订单 hash 占位规则不变，第 1–7、12 次仍逐位比较完整轨迹（方法、路径、参数与顺序）。
- 每侧**独立**核第 8–11 次（从 1 起）：令 `T(i)=format!("0x{:064x}", i)`，i 取 1、2。每个 `eth_getTransactionReceipt([T(i)])` 恰一次，后面紧跟 `eth_getBlockByNumber(["0x123",false])`，方法及参数完整精确，且全轨无额外回执。仅允许这两个完整配对在此区间内互换。两次区块请求字节相同，不区分不可观测的归属。
- 用同一比较逻辑确定性接受两种合法排列（含两侧顺序相反），拒绝缺失、重复、异 ID、错区块参数、拆对及其它位置差异；两侧同错也不能靠相等通过配对检查。不得全轨排序、抹除健康回执 ID、改夹具或生产顺序，也不得靠重试求绿。所有非空 fault（含 `settlement` 拒绝）的原轨迹、短路、快照、原因及动作断言不变。

拒绝负例必须断言预期 typed/canonical 出口，不能“任意非零即通过”；未执行不得记 PASS。根 tests 仅跨模块/脚本集成；模块单测 colocate 到 §3 相应叶。受影响 lib cfg(test) 可编译是编译证明，不等于业务全矩阵或真实账户 E2E。

## 8. 制品与 HC-09 身份绑定的阶段边界

候选离线独立 PASS → 主控签收 → **对应只读诊断新制品/pin** 落地并独立核消费者 → 完成后 HC-09 身份绑定独验，各阶段结论分别记录，不能相互替代。本卡不执行任何一项；**一次有界真实账户定位已从本契约撤出，属未授权第二步**，即使 HC-09 完成也不重开认证、单读、正式双读、seed、启动或交易。

HC-09 分构建前与落地后两段，由同一独立 Validate 按先后两部分裁定，不能只完成其一。A 仍为 `REVISE / A_NOT_ACCEPTED`。按 §3 核原四件采纳、第五件 HC-03 修前后及第四件本次唯一差量；三测试叶均在 Design §6.1 集合 P 外逐件单验，不扩 P，不进入普通构建依赖。按 §7 核 HC-01..08 和 HC-09 A 完整覆盖，缺项即停，不以历史 done 或旧 PASS 代签。

- HC-09 A 唯一固定期望：:908 `main_head` = ROOT main `8aa395d91d32396ea995ad22636585a13d7d8865`，:909 `bot_head` = BOT main `3e1f0c956e189a03ceb5a3c9f1c65d147b6013c7`，ROOT HEAD 与索引 gitlink 均须等于该 BOT 值。保留真实 Git、`public_identity`、测试 ELF 与 P 全集逐键逐值双向独验。禁止动态自比、双版本 OR 或伪造引用，再漂移停报。
- HC-01 旧树仅用 `git show 8bac221a0494c254e98d3ab6c2a1f8bad56a3356:<BOT相对路径>` 取 §3 前四件历史前像，非当前 HEAD。按 Design §5.3 先静核正向挂载（宿主根含 RO 禁挂）与装配；快照前核实际 context、按声明顺序的双历史、matches、两回执及 `OrderFilled` topic 绑定。保留脱敏输入摘要和原生退出结果，投影相等不能替代输入或隔离证明。

主控签收后**仅**隔网全新构建普通 release `btc5m_reconcile`（与历史 `recovery-v3` 不同目录，不覆盖、不清理旧物），落地后 B 独验核：实际输入文件与 `.d`、reader ELF 自身 SHA256 与可执行性、两个 reader pin 新值、最终 `public_identity` 文件集与旧 LIVE tuple 不变、原包装真实消费者正负控。构建基线与最终实际身份分开记录；新 hash 以实际产出为准，不编造或挪用；失配即禁用候选，不自动回退或发布；若须重建主交易或放宽历史前驱则停报，不扩权。

Design 必须沿真实 `reconcile_account → RECONCILE_BINARY/SHA256 → btc5m_reconcile` 以及原 public_identity 输入绑定确定精确构建/包装/pin 闭包，列清必要的制品与源码身份及未影响项。**仅诊断制品，不默认重建 `polymarket-toolkits`、改 LIVE_BINARY 或四 pin 全体。** 但不允许省略确实受影响的源身份/pin 约束；若最小闭包超出获批只读范围，先报告主控，不静默放宽身份校验。旧 reader 制品和旧 PASS 保留，新制品不得覆盖冒名复用。

将来若另行授权真实读取，须沿原受控认证与完整 50 声明、不调用固定三单旧桥作任意 hash 入口，并另行冻结读取预算、认证步骤、错误即停与脱敏边界；一次诊断没有命中附件、发现新故障或仍 UNCLASSIFIED 都是真实可接受调查结果，不能重试求绿或承诺定位成功。即使得到指纹/三判定，也不自动完成原正式双读、有效 S3/来源/人工责任、seed 或生产准入；无生产 GO。

## 9. 授权、风险与未完成项

原 T1 仅写 RFC/SPEC；本次仅同步 07-008 三份契约，BOT 全只读。原实施、独验和落地均由主控按任务图组织，本卡不派下游。不改 07-007/旧报告或上述既有 dirty；禁止 Git 写操作、依赖升级/无关重构、Hermes/其它平台/profile/fallback/权限/凭据/调度修改、生产 DB/schema、任何交易/撤单/兑付/转账/实盘启动。不重放旧被拒聚合 hash/分类审计；安全拒绝按动作级停止，不能换工具/执行者绕过。

原 T1 未决需求 blocker/major/minor：0/0/0；仅指当时需求/I/O 收敛，不是本次独审或候选验证。原 T2 设计项见 Design §3–6：两出口新分类的最小接线与测试替换边界、HC-09 新基线常量的冻结形式、精确定向/全量测试命令、真实只读制品/pin/public_identity 依赖。实际失败订单/根因、当次真实三判定/账户准入、正式双读/seed及生产均未验证；未知不清零、不承诺准入通过。模型来源在 Kanban 按实际 session checkpoint 交接，task override 不冒充 fallback 全会话证明。
当前账户准入保留 `NOT_ESTABLISHED`，生产保留 `NOT_AUTHORIZED/HOLD`；旧拒绝/FAIL 不删除、不改写为 PASS。原 T1 与本次同步均无新增账户事实，不改变上述状态。

## 10. 版本记录

| 版本 | 日期 | 变更 |
|---|---|---|
| V1.0 | 2026-12-05 | 冻结单一失败附件、域隔离指纹、gate/观测双三元组、有限原因、严格包装与 HC-01..09；保持 07-007 行为及历史证据 |
| V1.1 | 2026-12-19 | 按 t_9f3ec431/Pascal 第一步采纳及已验隔离差量更新：冻结八调用方请求分类与 §6 三/四键收发矩阵、附件仅 HISTORY_ORDER 扩展；HC-06/07/08 增补跨语言正反例与真实合成 502 必验；HC-09 拆构建前/后身份独验，冻结过期双 HEAD 的等强替代；候选范围收窄为 reader/包装/两测试叶；替代旧固定原因、旧附件限制及后续单读安排。不解除生产 `NOT_AUTHORIZED/HOLD` 与 07-007 `INCOMPLETE_NOT_FOR_RELEASE` |
| V1.2 | 2026-12-19 | 按 t_9f3ec431 #5710/5711 仅校正 HC-07 与 §6.3 的冲突：区分已知上下文错配的三键降级与四键整拒、正确上下文错退出码的整拒；区分 reader fake 与交易调用。§6 不变，Design 待 T2 同步 |
| V1.3 | 2026-12-19 | t_53073693 仅管理性同步 RFC、Design 指针；t_25647f44/run4867 的 T1 审查绑定 RFC V1.1 与前版 SPEC V1.2 SHA256 `af6cd233d5a292039de4cb38ad1caf12154799445e982b652498bd2f94c8fde6`，不改变已审业务语义，不代签 T2 |
| V1.4 | 2026-12-19 | t_6f734712，承接 RFC V1.3、同步 Design V1.4。§3/7/8 仅开放第五件 HC-03 健康配对断言与最小正反控；冻结 run4870 四件，保留 FAIL、故障判据、专项上限和两段独验，不变更业务契约 |
| V1.5 | 2026-12-21 | t_a809cf11，承接 RFC V1.4、同步 Design V1.5。§3/7/8 校准 HC-09 双 HEAD 与唯一两处期望，保留 HC-01 原前像、#5734 待验项及 #5735 复用边界；HC-03 与阶段权限不变 |
