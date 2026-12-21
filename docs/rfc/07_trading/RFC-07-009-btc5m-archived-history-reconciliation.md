# RFC-07-009：BTC5m 归档后持久历史证明与增量启动对账

## 元数据

| 项 | 值 |
|---|---|
| 状态 / 版本 | V1.0；需求阶段；实现 NOT_RUN；Design 未写（T2 另派）；独立 Validate 未运行；账户 NOT_ESTABLISHED；实盘 HOLD；生产 NOT_AUTHORIZED |
| 本次决策 | Pascal 2026-12-21 授权原话："修复对账机制：复用之前已经核验通过的历史证据，以后只增量核验新增订单和未决订单，同时实时核对账户资产，不再依赖全部历史订单永久可查。" |
| 作者 / 更新 | YQuant Principal，t_7fe32a05，2026-12-21，Asia/Shanghai（UTC+08:00） |
| 文档定位 | **对 [RFC-07-007](RFC-07-007-btc5m-live-parity-and-operations.md) §R18 与 [SPEC-07-007](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md) §R18 边界的显式修订**；07-007 的补充契约。不是实现、发布、账户准入或生产 GO |
| 对应 SPEC | [SPEC-07-009 V1.0](../../spec/07_trading/SPEC-07-009-btc5m-archived-history-reconciliation.md) |
| 对应 Design | 未写（T2 另派：新建 DESIGN-07-009 + DESIGN-07-007 §R18 指向修订） |
| 继承基线 | RFC-07-007 V1.68、SPEC-07-007 V1.69、DESIGN-07-007 V1.81（含至 E11 补记）；RFC/SPEC/DESIGN-07-008 现行版本（V1.4/V1.5/V1.5）；均只继承现行直接约束 |
| 工作区 / 身份 | ROOT=`/home/pascal/workspace/yquant-investment`（HEAD `8aa395d91d32396ea995ad22636585a13d7d8865`）；BOT=`skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits`（HEAD `3e1f0c956e189a03ceb5a3c9f1c65d147b6013c7`） |

> 本卡只写 RFC/SPEC 两份新文件，并对 07-007 两份文件 §R18 做最小指向修订 + 版本记录追加一行。无代码、无构建、无联网、无凭据、无生产 DB、无真实账户读取、无 activation/guard/controller、无交易或真实/模拟执行。

## 1. 结论与问题定义

**结论：现有启动对账把"启动时对全部历史订单逐单读详情"当成永久可用的前提，而场馆自 2026-12-08 起把超过 14 天的长期未成交订单转入归档、暂不通过 API 返回。两者的契约冲突已经确认，且已使 2026-12-21 两次已授权的 51 项全量对账在同一套声明/Reader/输入下于不同订单、不同时间各自 404 失败、0 投影。本 RFC 冻结一个受限修订方向：只对"已由一次成功的完整启动核验证明为终态（或已证零成交）且无未结经济义务"的旧订单，允许复用其**持久化证明**以豁免逐单详情读取；其余一切当前账户事实、matches 全分页、新订单与未决订单仍每次新鲜核验。复用资格之外的 404 仍走原严格读取与 fail-fast，不得降级。**

必须分开陈述的三类原因（不得混为同一原因）：

| 编号 | 原因类别 | 本项处置 |
|---|---|---|
| C-1 | 场馆 14 天归档规则导致逐单详情不可读 | **本项要解决的对象**：为已证终态旧单提供不依赖逐单详情可读的证明复用路径 |
| C-2 | 逐单接口 404 的逐请求根因未闭合 | **不在本项范围**；不新探测、不推断、不把超时认作 404；保持 07-008 诊断边界 |
| C-3 | 代理/出口与地区准入 | **不在本项范围**；地区资格须场馆另行确认，不因对账修复解决 |

## 2. 事实基线（已核实；引用原件，不重跑、不新探测）

| 编号 | 事实 | 来源 |
|---|---|---|
| B-1 | 2026-12-21 两次已授权 51 项全量账户对账，同一套声明/Reader/输入，仅时间不同：15:00 首报第 5 项（市场 4740024，本地 11-24 09:12 接受，历史 UNPROVEN/ZERO）；20:39 首报第 15 项（市场 4776630，本地 11-26 00:25 接受，历史 FINAL/ZERO）。两次均 `HISTORY_ORDER_READ_UNAVAILABLE_HTTP_404`，未生成账户快照，`projection_written=False`，`wrapper_calls=1`，无重试 | `data/reports/2026-12-21-btc5m-order-retention-rca/report.md` §2；`data/reports/2026-12-21-btc5m-readonly-{145852,203829}/evidence/` |
| B-2 | 固定只读制品 `btc5m_reconcile`：Linux x86-64 Release ELF，6,354,808 字节，SHA256 `8a3fa01fd31bcfd347cb4d2d8e610ef605866eda7610d961b98fcf20d806f9d1`；LIVE 主制品 `76b1e986ba0f6ef1dfa858ba9472d5c34387b942bc4eea161a1642c9aa10a8d9`；成对 pin 见 `tools/predictfun/local_signer.py:29–31`；HC-09 签收 t_3e95bcec / run 4888 / 评论 #5746（B_ACCEPTED / HC-09 PASS offline only） | 同上；`local_signer.py:29–31` |
| B-3 | 07-008 范围固定为只读失败诊断：把原 404 变为可辨识 typed 失败，不写投影（`projection_written` 恒 False），不授予账户资格；HC-01..HC-09 已离线签收 | RFC/SPEC/DESIGN-07-008 现行版 |
| B-4 | 场馆规则（2026-12-04 公告 `x.com/predictdotfun/status/2128746420509511820`）：自 2026-12-08 起前端与 API 保留最近 14 天订单；有撮合或关联链上事件的更早订单保留；挂在簿上的开放订单不受影响；其余长期未成交订单转归档、暂不通过 API 返回。公告未承诺归档一定 HTTP 404，未给逐笔归档时刻或时区；12-08 23:30 时第 15 项尚不足 14 天、第 5 项已超 14 天却仍通过，故不能把 14 天当准点删除 | 同上报告 §1、§2 |
| B-5 | 读取依赖链（BOT `3e1f0c9`）：`src/service/predict_fun/account/startup_history.rs:647,726–761,781–789,875–894`（声明加入 HashSet，冷读逐笔取未被既有证明覆盖的详情，一项出错即返回；声明位置非请求次序）；`:761` `GET /orders/{hash}`（bearer，私人逐单）、`:781` `GET /markets/{market_id}`（x-api-key，公共）；`history_proven` 仅内存复用（`:748–756` 命中、`:926` 写入）、只证明净贡献，不构成官方结算/到账解释；`src/service/predict_fun/account.rs:628–816` 从第一页走完 matches 分页，未知 hash 仍拒绝（实际 `reconcile_account_history` 在 `startup_history.rs:614`，matches 分页 `:652–724`，`UNEXPLAINED_HISTORY` `:726–732,742–747`）；`fills/history_execution.rs:6,18–20,65,195–214`（初读失败直接传播，后段降级为不完整快照）；`request.rs:94–133,215–232`（仅保留操作组与状态码） | 同上报告 §1；源码直读 |
| B-6 | 成交量/金额口径：API amount 已是整数 wei/atoms（`src/service/predict_fun.rs:1073–1076`、`fills.rs:1280`）；全链路禁止浮点、禁止二次换算。12-08 两份 `reconciliation-pass-{1,2}.json` 的 50 项对账当时整体通过（含第 5、15 项）；其 schema 为 `btc5m-reconciliation-read.v2`，字段为账户聚合 + `reconciliation.declared_orders` 有序 50 hash + 结算/到账列出项，**不含逐单终态证明** | 同上报告 §2；`btc5m_reconcile.rs:531–605` |
| B-7 | 51 项本地最后成交量类别：FULL 36、PARTIAL 1、ZERO 13、未知 1（第 51 项）。其中 10 项为排查候选且全部超过 14 天（5、6、13、15、16、22、30、45、46、47）；5、6 为 UNPROVEN/ZERO；第 1、2、17 项本地最后 OPEN/ZERO 但同市场同 token 后出现正库存，足证"本地 ZERO 即可跳过"不成立；ZERO 不等于零成交，无匹配库存也不能排除关联链上事件 | 同上报告 §3 |
| B-8 | 第 51 项：市场 5099909，2026-12-08 23:35:26（Asia/Shanghai）左右跨发送边界；原 `run-log.txt` 记录 POST /orders 返回 403 地区限制，审计状态 MAY_HAVE_SUBMITTED/UNKNOWN；若曾建单未成交且无链上事件，约 2026-12-22 23:35 达 14 天（估算，非已知归档截止时刻）；若未建单则无可归档对象。2026-12-21 授权的同源 matches 逐单证据显示第 50 项有官方成交 3.12 份 = 3120000000000000000 atoms、第 51 项未见成交记录——不等于未建单、无义务或 Final | `data/reports/2026-12-21-btc5m-attempt3-evidence/`、`data/reports/2026-12-21-btc5m-attempt3-matches-2221/`；同上报告 §3、§4 |
| B-9 | 代理/出口：WSL 经 172.25.240.1:7897；两次 404 的逐请求根因未闭合（15:00 窗口有 1 条上游连接超时、20:39 窗口前后无目标报错；无请求级关联，超时不能认作 404） | 同上报告 §2 |
| B-10 | 现行 R18 明文排除本方向：RFC-07-007 §R18.2.2（第 435 行）"仅同run内存有效，跨重启/换run/换account不沿用，重新走原完整启动核验"；§R18.3（第 447 行）"不引入TTL、后台服务、DB、WebSocket或finality平台"；SPEC-07-007 §R18.1（第 1005 行）"基线仅内存…持久化、跨run/账户/进程共享不在范围"；§R18.2.6（第 1016 行）"跨重启/换run/换account/deployment/资产route不恢复资格…无TTL/服务/DB/WebSocket/finality平台" | 详见 §4 逐条引文 |
| B-11 | 既有存储边界：SPEC-07-007 §4.bis（第 1410 行）写明默认业务恢复存储方向 Mongo，但 **BOT 专用 venv 无 pymongo**，且（第 1457 行）**Mongo 连接秘密不传 child/事件**；BOT Rust 依赖见 `Cargo.toml:13–55`，无 MongoDB 驱动、无直接 `sha2` 依赖；`local_signer.reconcile_account` 为只读调用、`btc5m_reconcile.rs:607–622` 以 create-new 语义写投影；ROOT `data/runtime/btc5m-live/` 已是既有 0700 状态目录 | SPEC-07-007 §4.bis；`Cargo.toml`；源码直读 |

## 3. 目标与非目标

### 3.1 必须目标

1. 启动对账在旧订单已归档、逐单详情不可读时，仍能在**不裁剪同一次读内原始声明全集**的前提下完成全量核验并得出账户结论——但**仅**对满足 §6 复用资格的已证旧订单豁免逐单详情与官方 market/category 解释的重复读取。
2. 每次启动/观测仍实际执行全部当前事实读取（余额、gas/allowance、positions、open orders、全量 matches 分页、新执行/费用、待结算、异常活动、receipt/generation、固定块链读），详见 §9。
3. 证明必须**持久**：在同 account/chain/deployment/资产合约 route 下跨重启、换 run、换进程仍可使用；换 scope 不继承。
4. 复用资格不足、证明缺失/损坏/冲突、或复用被禁用时，以 fail-closed 回到原严格读取路径（404 时 fail-fast、0 投影），绝不降级为"命中/跳过/无历史"。
5. 对任一未决/未证订单保持原严格证明与 typed 失败，不因历史可复用而放宽当前账户、风险、发送、结算或接管门。

### 3.2 非目标（明确不做）

1. 不改交易策略、订单逻辑、下单/签名/撤单/兑付/转账路径、资金核算公式（含 R20.1–R20.3 整数权威顺序）、20% 风险参数（K0/2000bps/独立 B）、亏损锁存、签名/钱包、发送前 edge 预检与发送门。
2. 不改 R17（accepted 生命周期等待）、R20、R21.2/R21.3（旧窗闭合历史 + 两次新鲜完整原生只读）、R22、R26.3（严格历史证明与人工新轮分域）、R27（拒绝 232827 自动续跑）的语义；不把"历史可复用"写成"旧窗/232827 可自动恢复"或"实盘准入放宽"。
3. 不裁剪同一次读内的原始声明全集；不缩小声明来让对账通过；不新增"容忍缺项"模式。
4. 不新增定时任务、常驻服务、新账本、新 OMS、MQ、WebSocket、finality 平台或第二套终态定义；不改生产 DB/schema/索引；不改 07-008 的诊断契约与 Reader pin 语义。
5. 不把 07-008 诊断路径变为账户投影来源；诊断仍是只读失败解释。
6. 不重开 R18 已验①（t_a9dea389/run4143）与已签收②（t_3c4556a5/run4146），不解除③在 §R19 的暂停（RFC 第 758、851 行），不冻结④；不把③未实现的共享配额/429 冷却当本项前提或收益。
7. 不解决地区准入（C-3），不新探测 404 根因（C-2），不向场馆发消息或补证；不启动实盘、不读取真实账户、不执行真实/模拟交易。
8. 不恢复 232827，不清除既有 stop/latch/guard/activation，不修改任何历史证据或旧报告。

## 4. 对既有契约的显式修订（本卡核心）

### 4.1 修订性质声明

**RFC/SPEC-07-007 §R18 现行明文排除本方向（见 B-10）。本项不是"R18 已允许"，而是对 §R18 边界的显式修订。** 在 Pascal 对 §4.5 放行项作出明确裁定前，07-007 §R18 原文继续全额有效，本 RFC 只作为修订申请与设计输入，不生效。禁止任何下游（Design/Implement/Validate）把本 RFC 的存在解释为既得许可。

修订只触及四类边界：①同 run 内存限制 → 允许受限的跨重启持久证明；②"不引入 DB/持久化"→ 允许一个受限的本地证明存储（仍禁止后台服务/TTL/WebSocket/finality 平台）；③资格公式的跨 run 作用域；④验收与阶段指针。其余全部条款原文保留。

### 4.2 逐条修订清单

| 编号 | 文件:行 | 现行版本 | 原文引文（完整） | 精确替换/指向文本 | 理由 | 影响范围 |
|---|---|---|---|---|---|---|
| A-01 | `docs/rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md:435` | RFC-07-007 V1.68 | "2. 仅绑定必要的account/run/deployment/chain及资产合约route、market、有序YES/NO token pair、目标token/side、历史订单hash/净贡献及原结算/到账解释。基线只在原启动全部核验成功后生效，不回写旧proof/运行证据；启动失败不得部分激活。**仅同run内存有效，跨重启/换run/换account不沿用，重新走原完整启动核验。**" | 保留原句全部文本；在该段后追加（已应用原文）：`修订指针（t_7fe32a05，2026-12-21）：跨重启保留持久历史证明不属本句既有许可；若经 Pascal 对 [RFC-07-009](RFC-07-009-btc5m-archived-history-reconciliation.md) 的放行，仅按 RFC-07-009 §6/§10 的合取资格在同 account/chain/deployment/资产 route 下跨重启复用，换 account/deployment/资产 route 仍不继承；未获放行前本句原文继续有效。` | 持久证明必然跨重启；必须显式改写而非默许 | RFC-07-007 §R18.2、DESIGN-07-007 §R18.2/§R18.6（T2 同步）；不影响 R18 资格公式其余合取项 |
| A-02 | `RFC-07-007:447` | RFC-07-007 V1.68 | "需求决策已闭合：Pascal批准的启动已核清历史免轮询，取代未实施60秒TTL建议及旧草案的永久不可修订/逐轮全字段修订检测前提；**不引入TTL、后台服务、DB、WebSocket或finality平台。**这里只冻结目标、资格/失效和验收，具体接缝、函数、文件范围及回归方法交原Design阶段。主控核两份文件一致性后解除既有Design卡行政HOLD；本卡done本身不构成实现/Validate/生产许可，也不允许启动后项。" | 保留原句；追加（已应用原文）：`修订指针（t_7fe32a05，2026-12-21）：持久历史证明的载体边界由 [RFC-07-009](RFC-07-009-btc5m-archived-history-reconciliation.md) §7 显式修订；仍不引入 TTL、后台服务、DB/生产数据库写入、WebSocket 或 finality 平台，仅允许其推荐的本地追加式带摘要链证明文件，且须另行授权。` | 原句"DB"若作广义读会连本地证明存储也排除，须明确区分 | RFC-07-007 §R18.3；SPEC §R18.1/§R18.2.6/§R18.5 互引 |
| A-03 | `docs/spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md:1005` | SPEC-07-007 V1.69 | "最小scope覆盖同一冻结run内的连续完整账户观察，策略进入下一BTC5m市场仍复用相同旧历史目标；不同market不得混用。**基线仅内存且成员固定为启动已核清历史，本run新增记录不纳入；持久化、跨run/账户/进程共享不在范围。**一次观察内去重不算完成。" | 保留原句；追加（已应用原文）：`修订指针（t_7fe32a05，2026-12-21）：持久化与跨重启共享的边界修订见 [RFC-07-009](../../rfc/07_trading/RFC-07-009-btc5m-archived-history-reconciliation.md) / [SPEC-07-009](SPEC-07-009-btc5m-archived-history-reconciliation.md)：仅经其资格合取与放行后允许本地持久证明在同 account/chain/deployment/资产 route 内跨 run/重启使用；跨 account/deployment/route 不共享；本 run 新增记录仍不纳入。` | 与 A-01 同源，SPEC 层同步 | SPEC §R18.1 | 
| A-04 | `SPEC-07-007:1016` | SPEC-07-007 V1.69 | "6. **跨重启/换run/换account/deployment/资产route不恢复资格，重新走原启动完整核验；**旧proof/运行证据不改写。本地Closed、声明、空仓、总现金拟合、旧文件、REST终态或等待时长均不能替代资格公式。**无TTL/服务/DB/WebSocket/finality平台，**原fixed deadline、120秒读失败预算、sticky stop、未知提交保护及业务签名/交易阈值不变。" | 保留原句；追加（已应用原文）：`修订指针（t_7fe32a05，2026-12-21）：持久证明的跨重启/换 run 允许条件与拒绝条件见 [RFC-07-009](../../rfc/07_trading/RFC-07-009-btc5m-archived-history-reconciliation.md) §10 与 [SPEC-07-009](SPEC-07-009-btc5m-archived-history-reconciliation.md) §4：在原换 scope 仍不继承的前提下，仅同 account/chain/deployment/资产 route 且满足其资格合取者可复用；仍无 TTL/服务/DB/WebSocket/finality 平台。` | 资格公式作用域的唯一修订点 | SPEC §R18.2 | 
| A-05 | `SPEC-07-007:1039` | SPEC-07-007 V1.69 | "下一阶段只需以本节及RFC §R18为输入，围绕原启动成功账户baseline和历史缺仓解释选择最小接缝、绑定/失效方法、精确allowlist与D18-01–06离线正反例；本节不抢写Design方法。本卡完成不自动解除既有Design行政HOLD，主控须先核两份V1.17独立文件/条款一致性，再放Design；实现、独立Validate及主控Closeout尚未完成，后项②③④继续未冻结/未实现。" | 保留原句；追加（已应用原文）：`修订指针（t_7fe32a05，2026-12-21）：RFC-07-009 的持久证明复用为独立修订链，Design 输入为 [RFC-07-009](../../rfc/07_trading/RFC-07-009-btc5m-archived-history-reconciliation.md)/[SPEC-07-009](SPEC-07-009-btc5m-archived-history-reconciliation.md) 及本次 §R18 指向修订；其 D09-01–12 与原 D18-01–06 并集，不删除、不弱化任一方。` | 阶段指针：R18 Design 已落地为 DESIGN-07-007 §R18（V1.17 起），新增 Design 为 DESIGN-07-009 | SPEC §R18.5；T2 设计清单 |

- 行号说明：表中 `file:line` 为**改前基线**行号（RFC-07-007 改前 SHA256 `5f56fa669928807439b09a6b3a16d8e96b9804547f28905d56197fac9da69cbe`；SPEC-07-007 改前 SHA256 `e40290c40998090c860d834cedb4420fee030e529cc018bc02ffc7eb7304eb8d`）。本次最小指针已在 07-007 原位追加，追加后行号整体后移，审计以引文文本与版本记录行为准。

> 注：按本卡 allowlist，07-007 内只做上述最小指向行追加与"版本记录"追加一行，不改元数据版本行；因此 07-007 元数据版本号与版本记录末行的差异属预期，由主控在 T1 放行审计与 T2 同步时统一。

### 4.3 不变项（逐条声明）

| 契约 | 位置 | 声明 |
|---|---|---|
| 07-008 诊断范围、Reader pin 语义、HC-01..HC-09 | RFC/SPEC/DESIGN-07-008 现行版；`local_signer.py:29–31` | **不变**。本项不改 Reader 制品/pin 语义；诊断路径不产生账户投影（`projection_written` 恒 False 保持）；任何将来的新制品须走原 HC-09 同等的独验绑定流程（另行授权） |
| R21.2 / R21.3 | RFC-07-007:819,827；SPEC-07-007:1691,1705 | **不变**。旧窗接管前仍须闭合历史 + 两次新鲜完整原生只读；持久历史证明不能抵扣这两次新鲜读，也不能替代 R21.2 的旧材料交叉绑定 |
| R26.3 | RFC-07-007:183–192；SPEC-07-007:373 | **不变**。严格历史证明（N/E）与人工新轮分域保持；本项不新增第三类资格或事故凭证，不改人工新轮共同安全材料 |
| R27 | RFC-07-007:34–162；SPEC-07-007:62–339 | **不变**。232827 仍 `HISTORY_REQUIRES_TAKEOVER`，原入口首读前拒绝；历史可复用不使其成为合法前驱 |
| R17 | RFC-07-007:461；SPEC-07-007:1053 | **不变**（accepted 生命周期等待、双时钟、120s 尾查） |
| R20.1–R20.3 | RFC-07-007:768–812；SPEC-07-007:1596–1681 | **不变**（现金整数算法、逐腿 floor 候选与链上权威顺序、闭合谓词）；证明只引用其结果，不改公式 |
| 发送前 edge 预检 | RFC-07-007:449–459；SPEC-07-007:1041–1051 | **不变** |
| 风险门 / 亏损锁存 / 签名 / 发送门 | RFC-07-007 §5.2/§5.3；SPEC-07-007 §4.2/§4.4/§4.9 | **不变**（含 sticky stop、未知提交、loss latch、10s freshness、120s 读失败预算、fixed deadline） |
| 07-007 其它章节（R19、R22、R23、R24、R25、§1–§12、旧版本记录） | 07-007 全文 | **不变**（R19 第③项保持 2026-11-28 起暂停） |

### 4.4 阶段事实（不重开、不解除、不冻结）

1. ①已验：t_a9dea389 / run4143 签收（11 目标 fixture 每观察 24→2）——**不重开**。
2. ②已签收：t_3c4556a5 / run4146（目标路由与 300 秒目录）——**不重开**。
3. ③在 §R19 冻结但自 2026-11-28 暂停（RFC 第 758、851 行）——**不解除暂停**；不把③未实现的共享配额/429 冷却当本项前提或收益。
4. ④后续未冻结——**不冻结**。

### 4.5 需 Pascal 裁定的放行项

本 RFC 作为整体及其 §4.2 五条修订属**需 Pascal 明确放行**的事项（至少含：R18 边界修订本身、bootstrap 来源、持久化载体、是否/何时向场馆补证）。放行前：不改 07-007 语义（除已做的最小指向行）、不派实现、不切换任何运行时行为、不启用任何开关。

## 5. 证明状态语义（四类，不新增公开枚举）

证明记录只使用以下四类状态；它们是对 SPEC-07-007 §R18.1 三种既有行为（允许复用 / 不具资格・不适用 / 已知矛盾）与既有闭合分支的映射，**不是新 finality 协议或第二套终态定义**。

| 状态（记录内取值） | 含义 | 必须由什么产生（最小合取） | 允许复用 | 不满足/例外时 |
|---|---|---|---|---|
| `REUSABLE_TERMINAL` | 已证终态 | 原完整启动核验成功 AND 原 `closed()` 判为 Final（既有合法分支之一，见 SPEC-07-007 §R20.5：FILLED_COMPLETE / SIGNED_EXPIRY / CHAIN_CLOSED / NONCE_INVALID）AND `accounting_complete` AND 原严格官方结果 Confirmed（赢/零/半兑付沿原规则）AND 结算与到账解释已核清 AND 身份/route 无冲突 | 是（仅限豁免逐单详情与官方 market/category 解释） | 任一合取项不成立 → 不得写入该状态；已写入但当前读取出现矛盾 → `CONFLICT` |
| `PROVEN_ZERO_FILL` | 已证零成交 | 同上，且已证累计成交 Q=0（沿原账务零值与闭合门，见 SPEC §R20.5 "完整零成交沿原账务零值与闭合门"），净贡献为 0、无 claim/到账 | 是（同上） | **本地 ZERO 非证明**；仅凭本地最后成交量为 ZERO 或旧聚合快照不得写入此类 |
| `UNRESOLVED` | 未决 | OPEN / PARTIAL / UNPROVEN / UNKNOWN；或证据不足、仅 404、仅空 matches、来源不可信、判据版本不被接受、证明记录缺失/损坏 | 否 | 走原严格读取路径；404 仍 fail-fast；不得 stale-if-error |
| `CONFLICT` | 冲突 | 已观测结果修订，或身份/数量/route/净贡献/摘要链与证明不一致，或同键记录内容不一致，或当前读取与证明矛盾（含"已证零成交"后又出现迟到成交或正库存） | 否 | **沿原硬停**（不得降级为 miss，不得覆盖旧证据或清除风险） |

**非证明规则（硬性）**：

1. HTTP 404 只能产生"不可读/未证"（`UNRESOLVED`），**永不得**产生 `REUSABLE_TERMINAL`、`PROVEN_ZERO_FILL` 或任何"该订单不存在"的结论。
2. 空 matches（同源逐单成交证据为空）只能产生"未观察到"，不得产生"零成交 / 未建单 / 不存在 / 无义务"；无匹配库存同理。
3. 本地 ZERO、本地 Closed、声明存在、空仓、总现金拟合、旧文件存在、等待时长，均不是证明。
4. 单个旧订单若未入证或未命中资格，仍走原严格读取与 typed 失败；未访问订单不是已通过。

## 6. 复用资格（可计算合取式）

沿用 SPEC-07-007 §R18.2（第 1009 行）的资格公式结构，只改写作用域项（A-01/A-04），不新增终态条件：

```
startup_proof_i :=
    produced_by_successful_full_startup_verification_i      # 原双 fresh/完整审计/完整声明逐单读取全部成功的那一次
  AND proof_state_i ∈ {REUSABLE_TERMINAL, PROVEN_ZERO_FILL}
  AND order_final_accounting_complete_i                     # 既有 Final + accounting_complete
  AND strict_official_confirmed_i
  AND settlement_cash_cleared_i
  AND startup_identity_route_bound_i
  AND no_known_conflict_i
  AND source_identity_bound_i                               # 产生时来源版本/制品身份 + 原始证据摘要
  AND criteria_version_accepted_i                           # 产生时判据版本∈当前接受集

reuse_eligible_i :=
    startup_proof_i
  AND same_account_chain_deployment_asset_route_i           # 跨 run/重启允许；换 scope 拒绝
  AND same_market_ordered_pair_side_hash_i                  # market、有序 YES/NO token pair、目标 token/side、order hash、净贡献
  AND proof_record_intact_i                                 # schema/严格键集/摘要链/唯一键校验通过
  AND current_observation_complete_i
  AND current_read_no_contradiction_i
  AND no_known_conflict_i
  AND contribution_counted_once_i                           # 与该订单的净贡献只计一次（证明或当前读，不得双计）
```

**必须绑定的字段**（与 SPEC-07-009 §3 记录字段一一对应）：account（以 scope 摘要表示）、chain_id、deployment/资产合约 route（venue、exchange、collateral/CTF 等部署地址）、market_id、有序 YES/NO token pair、目标 token 与 side、order hash、净贡献（token/side/net_inventory_atoms）、来源版本与原始摘要、产生时间、判据版本号。

**资格结果三分支**（沿用 R18.1 输出语义，非新公开枚举）：允许复用 / 不具资格（走原严格读取，失败仍原 typed 失败）/ 已知矛盾（原硬停）。

**旧成交只计一次**：命中复用时，该订单的净贡献沿证明记录的 `net_inventory_atoms` 计入 `totals` 一次（等价于现 `history_proven` 命中分支 `startup_history.rs:748–756` 的累加语义），**不再**发起逐单详情读；若同一次读的 matches 分页又观测到该 hash 的新经济腿导致净贡献变化，属"当前读取与证明矛盾"→ `CONFLICT` 硬停，不得两处相加。

## 7. 持久化载体：选项、权衡与推荐

### 7.1 比较表

| 维度 | (a) 项目既有 MongoDB | (b) 本地追加式带摘要链的证明文件 | (c) 仅继续只读既有运行目录证据 |
|---|---|---|---|
| 依赖/部署 | 需现有 Mongo 实例 + 新集合；BOT Rust crate 无 Mongo 驱动（`Cargo.toml:13–55`），BOT venv 无 pymongo（SPEC-07-007:1410）→ 必须新增依赖或新增跨进程写者 | 仅用 ROOT 既有 `data/runtime/` 状态目录与现有 Rust 依赖（serde_json/chrono/hex/alloy-primitives）；无新服务、无新进程 | 无新依赖；但证据在 `data/reports/<date>-.../evidence/<run_id>/` 下，按 run 隔离、create-new、不可改写 |
| 权限/凭据 | 需 Mongo 凭据进入原生进程；但 SPEC-07-007:1457 明确 **Mongo 连接秘密不传 child/事件**，且 L3 仅 keyring/内存/匿名 FD → 与既有边界直接冲突；读路径由只读变"带网络凭据" | 无凭据（文件权限 0600、目录 0700）；与现有 L1 本地证据同边界 | 无凭据；只读 |
| 事务/耐久 | 单文档写可配 majority j；但与文件/guard/activation 非同一事务，跨存储原子性无解 | 追加写 + `fsync` + 行级摘要链 + 末行锚点；写后读回验证；写入失败即丢弃本次写入并保持原严格路径（fail-closed），不产生部分命中 | **无写能力**：无法产出新证明；每次启动必须重新逐单读 → 归档后仍 404 |
| 可审计 | 需另建审计口径；集合历史与本地运行证据分离 | 文件即审计：每行含来源摘要、判据版本、时间、前序摘要；离线可复核；与现有 `data/reports` 证据可相互引用 | 可审计但只覆盖历史 run，不覆盖"本次成功核验"产生的证明 |
| 攻击面 | 新增网络出口、凭据生命周期、DB 授权与集合权限；生产 DB 写入需另批 | 本地文件伪造/回滚风险：由绑定（账号摘要、来源制品 SHA、摘要链、判据版本）+ "只信本轮成功启动核验产生的条目" + 冲突即硬停缓解；不宣称密码学不可伪造 | 攻击面最小，但能力不满足目标 |
| 实现成本 | Rust 侧需新增驱动/序列化映射、凭据注入方案、集合/索引与迁移设计；跨语言（Python 包装）是否读取需再定 | 单文件读写 + 摘要链校验，约一个新叶模块；无 schema 迁移（新文件、新版本字符串） | 0 实现，但目标 3.1 无法达成 |
| 失败模式 | DB 不可用/认证失败 → 每次启动对账都失败（新增网络单点）；写入不确定时无法判定 | fail-closed：文件缺失/损坏/摘要链断/条目冲突 → 该订单不具资格 → 原严格读取；不外推、不降级 | 永远停在原 404 fail-fast |
| 新增 Rust 依赖/进程/网络/凭据/schema 迁移 | 依赖：要；进程：可能要（或凭据注入）；网络：要；凭据：要；迁移：要 | 依赖：不新增（若 T2 核实现有直接依赖无法提供稳定密码散列则停报，不擅自加依赖）；进程：0；网络：0；凭据：0；迁移：0（新文件新版本） | 均 0 |
| 结论 | **拒绝** | **推荐** | **拒绝** |

### 7.2 推荐：(b) 本地追加式带摘要链的证明文件

**为何不选 MongoDB（非"简单"理由）**：

1. **凭据与进程边界冲突**：SPEC-07-007 §4.bis（第 1457 行）规定"Mongo 连接秘密不传child/事件"、L3 仅 keyring/内存/匿名 FD。证明的生产者与消费者恰是原生 Rust 只读 reader（`btc5m_reconcile`）与交易 child（`startup_history.rs`）。把它们改为持有 Mongo 凭据，等于改写一条已冻结的安全边界，并把只读制品变成有网络写副作用的组件。
2. **只读语义与生产 DB 授权**：本项证明只能在"一次成功的完整启动核验"发生时产生，而该核验发生在只读对账与启动 seed 路径中；让只读路径直接写生产 Mongo 是新的生产 DB 写入，须另批授权与 schema/索引设计，并破坏`btc5m-reconciliation-read.v2` 的只读契约（`btc5m_reconcile.rs:551` `read_only: true`）。
3. **不可原子**：Mongo 与本地 guard/activation/证据文件无跨存储事务；启动门若依赖 Mongo 写结果，会出现"DB 已写、本地未交接"或反向的部分状态，反而扩大 fail-closed 判定面。
4. **依赖与可用性**：Rust crate 无 Mongo 驱动；新增驱动=依赖升级类变更（需 Pascal 确认）；Mongo 不可用会成为每次启动对账的硬失败单点。
5. 若 Pascal 未来希望集中化存储，应作为**独立**架构事项另行授权；本 RFC 不预埋。

**推荐方案边界**：

- **位置**：ROOT 既有状态目录族 `data/runtime/btc5m-live/` 下新增 `history-proof/`（该目录已存在且为 0700；`data/` 已被 Git 忽略）。文件名按 `account_scope_digest` 分片，不按 run/日期分片（跨 run 共享是目标）。具体路径由 T2 Design 冻结。
- **格式**：单文件 append-only 行式 JSON，首行 store header（`schema_version` 固定 `btc5m-history-proof-store/1`），其后每行一条不可变证明条目，条目含 `prev_entry_digest` 形成摘要链；末行之后追加单调递增 `seq`。任何重写/截断/摘要链断裂在读取时判为损坏 → 相关订单不具资格 → 原严格路径。
- **写入时机**：只在一次**成功**的完整启动核验结束点、且进程已通过原有全部启动门之后，追加本批已证旧订单条目；失败启动不写任何条目（等价 R18 "启动失败不得部分激活"）。写入本身不是账户/交易授权，不改变任何账户 baseline 或风险状态。
- **不可变写**：条目一经追加不得修改/覆盖/删除；同 `proof_key` 同内容重复 = 幂等去重；同 `proof_key` 不同内容 = 永久 `CONFLICT`（硬停），不做"新覆盖旧"。
- **默认关闭**：载体存在不等于启用；启用须按 §12 的禁用/回退条款另行放行。
- **依赖**：不新增 Rust 依赖、不新增进程、不需要网络与凭据。若 T2 验证现有直接依赖集合无法提供稳定密码散列函数或不满足摘要链需要，必须停止并报告缺口，不得自行加依赖。
- **生命周期**：无 TTL、无自动删除/迁移/上传；清理或轮转须另行明确授权并留证（与 SPEC-07-007 §4.bis 第 1457 行一致）。

### 7.3 为何不选 (c)

既有 12-08 两份 `reconciliation-pass-{1,2}.json` 是**聚合**只读投影（`reconciliation.declared_orders` 有序 50 hash + 持仓/结算/到账汇总，`btc5m_reconcile.rs:531–605`），不含逐单终态分支、逐单账务与官方结果的完整绑定，且位于 per-run 目录、create-new 不可改写；它无法作为逐单证明，也不覆盖 12-08 之后的新订单。仅只读旧目录无法满足目标 3.1。

## 8. Bootstrap 与第 51 项路径

### 8.1 Bootstrap 规则

1. 新账户或空证明存储的第一份证明，**只允许**来自一次成功的完整启动核验：原双 fresh / 完整账户观察 / 完整声明逐单读取全部成功、原严格结算与到账解释通过，且该次运行处于正常启动路径（不是诊断路径、不是任意只读探查）。
2. 启动失败（任一必要检查失败）不得部分写入或部分激活证明；不得由旧文件反推补写。
3. 证明存储为空且无成功完整启动核验可用时 → **fail-closed/HOLD**：不做逐单免读、不产生账户投影/资格、不降级。行为等同回到现行严格路径（遇 404 仍 `HISTORY_ORDER_READ_UNAVAILABLE_HTTP_404`，exit 3，0 投影）。

### 8.2 旧窗快照能否作为新窗 bootstrap

12-08 两份 50 项通过快照 + R21.2 绑定（旧窗）**是否可作为新窗 bootstrap，列为需 Pascal 裁定的决策**（D-02），本 RFC 不自行授予。理由必须写明：

- 旧快照是聚合投影，缺逐单终态/账务/官方结果的完整绑定与来源摘要；直接采信等于让历史聚合反推逐单事实；
- R21.2 的绑定是为"旧窗接管前闭合历史"设计的，其对象是特定旧 run 的原件交叉证明，不自动等价于"可作为任意新窗的 bootstrap 源"；
- 若 Pascal 裁定允许，仍须由 T2/T3 设计并离线验证"从旧原件重建逐单证据→生成证明条目"的可审计路径，且需明确旧快照覆盖的第 5、15 项当时通过这一事实**不**自动推导其逐单终态。

### 8.3 第 51 项（市场 5099909）的 2026-12-22 23:35 CST 前后路径

时间点说明：约 2026-12-22 23:35（Asia/Shanghai）只是按本地最后 order 事件估算的 14 天，不是已知归档截止时刻；场馆未承诺归档一定 404。

| 阶段 | 逐单详情可达性（假设） | 可行路径 | 结论 |
|---|---|---|---|
| 2026-12-22 23:35 CST 之前 | 若曾建单，逐单读可能仍可达；若未建单则从未存在可读对象 | 唯一合法路径仍是**原严格读取**：完整声明 51 项逐单核验 → 某订单（可能是第 5/15 项）先 404 即 fail-fast。**不得**因"接近 14 天"提前为第 51 项写证明 | 无 bootstrap → fail-closed；审计状态仍 MAY_HAVE_SUBMITTED/UNKNOWN |
| 之后 | 若曾建单、未成交、无关联链上事件 → 预估进入归档 → 404；若未建单 → 无可归档对象，仍无可证事实 | 仍无证明 → `UNRESOLVED`；`GET /orders/{hash}` 404 只能产生"不可读/未证"；同源 matches 空结果只能产生"未观察到" | fail-closed/HOLD；不写"未建单/无义务/Final"；仍需另获授权的场馆补证或未来一次成功完整启动核验才能闭合 |

## 9. 增量与实时：每次仍必须 fresh 的核验

复用只豁免"已归档旧订单的逐单详情与官方 market/category 解释重复读取"。以下每次启动/观测仍**实际新鲜执行**（清单与消费者路径见 SPEC-07-009 §5，对齐 SPEC-07-007 §R18.1 表与 §R20.2 输入）：

1. 余额（collateral_atoms）、gas（gas_atoms）与 allowance；
2. positions 与 open orders（显式空值要求保持）；
3. **全量 matches 分页每次从第一页走完**（`startup_history.rs:652–724`）；缺页/失败不得解释为"无新历史"，未知 hash 仍 `RECONCILIATION_REQUIRED:UNEXPLAINED_HISTORY`；
4. 新执行/费用（本 run 新增），沿原 `OrderFilled`/转账/费用核对；
5. 待结算 / 未到账 claim（`CASH_PENDING` 沿原状态）；
6. 异常活动与新出现的 token/market/hash；
7. 当前 receipt / generation 绑定与 10s 新鲜度；
8. 固定块链读（库存/抵押）与账户身份；
9. 当前官方结算读取（本轮/新市场）；旧证明不替代本 run 结算与 `revised_result` 检查。

"增量"仅指：对满足 §6 资格且当前读取未见矛盾的已归档旧订单，不再发逐单 `GET /orders/{hash}` 与随之的官方 market/category 解释请求；不是跳过任何当前事实，也不是缩小声明集。

## 10. 跨重启 / 换 run / 换 account / 换 deployment / 换 route 的语义（替换 R18.2.6 "不沿用"）

| 场景 | 语义 | 允许条件 | 拒绝条件 |
|---|---|---|---|
| 同 account + 同 chain + 同 deployment + 同资产合约 route，重启或新一轮 run | **允许复用**已持久证明（这是本修订的核心） | §6 全部合取项成立；当前完整观察成功；无矛盾；贡献只计一次 | 任一合取项失败、证明损坏/缺失、当前读见矛盾 → 原严格读取或硬停 |
| 换 run / 换进程 / 换 strategy 市场 / generation 推进 | **允许复用**（与 R18 现行"同 scope 内跨 tick/市场复用"一致） | 同上 | 同上 |
| 换 account（含 trading_address/signer/account_mode） | **不继承**；须重新完整启动核验 bootstrap | 仅在其自身新 scope 下由一次成功完整启动核验产生新证明 | 跨 account 复用一律拒绝 |
| 换 chain | **不继承** | 同上 | 拒绝 |
| 换 deployment（venue/合约/资产部署） | **不继承** | 同上 | 拒绝 |
| 换资产合约 route（exchange/collateral/CTF 等） | **不继承** | 同上 | 拒绝 |
| 同 account 但 market/有序 YES/NO pair/side/hash/净贡献任一不符 | **该订单不命中** | — | 拒绝复用该订单（走原严格读取）；若已有同 hash 记录但字段冲突 → `CONFLICT` 硬停 |

保留原则：**换 scope 不继承**；本地 Closed/声明/空仓/总现金拟合/旧文件/REST 终态/等待时长均不能替代资格公式；旧 proof/运行证据不改写。

## 11. 失效与冲突

1. **硬冲突（必须硬停，不得降级为 miss）**：
   - 当前读取观测到结果修订、身份/数量/route/净贡献矛盾；
   - 证明记录与当前观测在 market/有序 pair/side/hash/净贡献/结算/到账上不一致；
   - 同 `proof_key` 出现内容不同的两条记录，或摘要链/`seq` 校验失败且存在可用条目；
   - 已证零成交/终态后又出现迟到成交、正库存、待结算或新 claim（参见 B-7 中第 1、2、17 项的历史反例）。
   处置：沿原硬停路径与既有 typed 类别（如身份/route → 原 `ACCOUNT_MISMATCH:*` / `FACT_CONFLICT`；经济数量 → 原 `HISTORICAL_INVENTORY_CONFLICT` / `RECONCILIATION_REQUIRED:UNEXPLAINED_HISTORY`；未闭合 → 原 `RECONCILIATION_REQUIRED:HISTORY_NOT_CLOSED`），保留旧证据、预占、风险与 sticky stop，不覆盖、不重试、不清闩。具体映射由 T2 Design 冻结到既有出口，不新增公开原因枚举。
2. **未读取到的远端修订**：沿用 R18 的已接受不可见边界（SPEC-07-007 §R18.2 第 4 条、§R18.5）——不主动轮询旧历史字段，不宣称检测到未读到的修订；不因"未检测到"制造冲突；一旦当前读取确实观测到矛盾则必须按第 1 条处置。
3. **证明缺失/损坏/不可解析**：不是冲突，而是"不具资格"→ 原严格读取（与 R18 "无资格对象原严格读取失败不得回退旧成功"一致）。

## 12. 回退与禁用

1. 复用能力必须**默认关闭**；启用须另行放行（D-01/D-03）。关闭或未启用时，行为必须与现行 07-007 严格路径**完全一致**：逐单读取、404 fail-fast、0 投影、`wrapper_calls=1`、无重试；不得出现"禁用后仍免读/仍写证明/仍附加诊断第四键"。
2. 禁用形式的最低要求（不新增公共 CLI 参数或环境变量）：关闭时不加载、不校验、不写入证明存储；证明存储的存在不产生任何行为差异。开关的精确形式（候选内置常量或既有受控配置项）由 T2 Design 冻结。
3. 回退：一旦在放行后观察到任何越权/回归/冲突降级，可仅通过关闭该能力回到原严格路径，无需删除或改写已写入的证明文件；已写入文件保持不可变、可供审计。
4. 禁用/回退不改变任何其它门禁，不构成对 R21/R26.3/R27 的放宽。

## 13. 验收方向（不含实现）

### 13.1 四个样本作为离线可行性判定输入

| 样本 | 现状（B-1/B-7） | 目标资格 | 缺项（必须列明，不得改判据求通过） | 判定 |
|---|---|---|---|---|
| #15（市场 4776630，11-26 00:25，FINAL/ZERO） | 20:39 首报 404；12-08 快照 50 项通过含此项 | `REUSABLE_TERMINAL` 或 `PROVEN_ZERO_FILL` | 缺逐单证明记录：无该单 `closed()` 分支依据、逐单 accounting/费用/净贡献、官方 Confirmed 零兑付解释与到账核清的同源绑定及来源摘要；旧聚合快照不能替代 | 当前**不可**授予可复用；fail-closed 收口；若 Pascal 批准旧窗 bootstrap 且补齐可审计逐单重建，方可按新路径评估 |
| #5（市场 4740024，11-24 09:12，UNPROVEN/ZERO） | 15:00 首报 404；UNPROVEN/ZERO | 不可复用的 `UNRESOLVED` | 非终态（UNPROVEN）；本地 ZERO 非证明 | 必须拒绝复用；回原严格读取 |
| #1（OPEN/ZERO 后同市场同 token 正库存） | 本地 ZERO 被后续正库存反驳 | `CONFLICT`（或未决） | 需独立迟到成交/归属核验 | 拒绝复用；不得归零；按硬停/原证明路径 |
| #51（市场 5099909，UNKNOWN） | POST 403，MAY_HAVE_SUBMITTED/UNKNOWN；matches 未见成交 | 不可复用的 `UNRESOLVED` | 无成功完整启动核验；matches 空只是"未观察到" | fail-closed；详见 §8.3 |

### 13.2 反例（至少覆盖）

仅 404；仅本地 ZERO 无证明；伪造/错误来源（制品/版本/摘要不符）；错账户或错 route；迟到成交；未结余量（PARTIAL/OPEN）；漏页（matches 缺页/失败被当"无新历史"）；旧成交重复计两次；冲突降级为 miss；跨 scope 继承；禁用后仍免读/仍写证明；bootstrap 使用未证文件或本地 Closed。可执行编号与断言见 SPEC-07-009 §7（D09-01–D09-12）。

## 14. 风险与未解项 / 需 Pascal 裁定的决策清单

| 编号 | 决策/未解项 | 说明 | 需谁裁定 |
|---|---|---|---|
| D-01 | **R18 边界修订本身**（§4.2 A-01..A-05） | 与现行冻结条款方向相反，必须显式批准；未批准前本 RFC 不生效 | Pascal |
| D-02 | **Bootstrap 来源**：旧窗 12-08 两份 50 项快照 + R21.2 绑定是否可作为新窗 bootstrap | 本 RFC 不自行授予；见 §8.2 | Pascal |
| D-03 | **持久化载体**：推荐 (b) 本地追加式带摘要链证明文件，位置 `data/runtime/btc5m-live/history-proof/` | 与 SPEC-07-007 §4.bis "默认方向 Mongo" 及"不引入 DB"均存在张力，须明确批准或改选 | Pascal |
| D-04 | **是否/何时向场馆补证**（第 51 项及 4740024/4776630 原始记录） | 属外部合规与补证，不由本项自动执行；补证成功与否都不改变 R27/地区准入结论 | Pascal |
| D-05 | 启用开关形式与首批启用时点 | 由 T2 Design 冻结机制；启用本身另行放行 | Pascal / 主控 |
| D-06 | 若 T2 发现现有依赖无法提供所需密码散列或最小闭包需新增依赖 | 停报，不擅自加依赖 | 主控 |
| 未解 | 404 逐请求根因（C-2）与地区准入（C-3） | 本项不解，保持独立，不得互相当证据 | — |

## 15. 阶段边界与 T2 输入

- 本卡只产出 RFC-07-009 / SPEC-07-009 两份新文件 + 07-007 两文件 §R18 最小指向 + 版本记录各一行；无代码/构建/联网/真实账户/生产写入；未创建下游卡。
- T2 Design 必须同步：`DESIGN-07-007` §R18 指向修订（A-01..A-04 对应设计边界）+ **新建 DESIGN-07-009**（记录格式、摘要链与散列函数、存储路径与权限、写入点与读回、开关形式、拒绝映射到既有出口、测试命令与 fixture、身份/pin 闭包）。
- 本项任何实现都需要新候选制品（只读 reader 与交易 binary 同源构建）与 pin 重绑，**另行授权**；本卡不改任何制品/pin。
- 本卡 done 不构成放行；T1 放行由主控独立审计后另派；未获 D-01/D-03 裁定前不派 T2/实现。

## 16. 参考来源

- `data/reports/2026-12-21-btc5m-order-retention-rca/report.md`（§1 场馆规则冲突、§2 两次报错、§3 51 项核对、§4 优先级）
- `data/reports/2026-12-21-btc5m-reconciliation-options/report.md`（§1 保全第 51 项、§2 改现有 Reader 而非新系统、§3 验收与恢复分开）
- `data/reports/2026-12-21-btc5m-readonly-{145852,203829}/evidence/`、`data/reports/2026-12-21-btc5m-attempt3-evidence/`、`data/reports/2026-12-21-btc5m-attempt3-matches-2221/`
- `data/reports/2026-12-08-btc5m-controlled-paper/evidence/launch-attempts/btc5m-live-20261208-232827/reconciliation-pass-{1,2}.json`
- [官方归档公告](https://x.com/predictdotfun/status/2128746420509511820)、[按哈希查订单](https://dev.predict.fun/api/orders/get-order-by-hash)、[成交查询](https://dev.predict.fun/api/orders/get-order-match-events)（均为外部文档引用，本卡未访问）
- BOT `3e1f0c9`：`src/service/predict_fun/account/startup_history.rs`（`9–14,24–40,79–98,480,553,614,623,647,652–756,761,781,864–894,914–948`）、`src/service/predict_fun/account.rs:551,591`、`src/service/predict_fun/fills/history_execution.rs:6`、`src/service/predict_fun/fills.rs:1148,1311`、`src/service/predict_fun/account/runtime_claims.rs:763`、`src/bot/runtime/live.rs:676`、`src/bin/btc5m_reconcile.rs:56,531–622`、`tools/predictfun/local_signer.py:29–31`、`Cargo.toml:13–55`
- 07-007 现行条款：`docs/rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md`（`34,163,183,382,415–447,449,461,699–767,768,813,819,827,839,851`）、`docs/spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md`（`62,373,983–1040,1041,1053,1408–1457,1518–1592,1596–1738`）
- 07-008 现行条款：`docs/rfc/07_trading/RFC-07-008-btc5m-history-closure-diagnostics.md`、`docs/spec/07_trading/SPEC-07-008-btc5m-history-closure-diagnostics.md`

## 版本记录

| 版本 | 日期 | 内容 | 负责人 |
|---|---|---|---|
| V1.0 | 2026-12-21 | 初版：归档后持久历史证明与增量启动对账；四类证明状态、复用资格合取、载体比较与推荐（本地追加式摘要链文件）、bootstrap 与第 51 项路径、跨重启/换 scope 语义、失效/回退、验收方向与决策清单；对 07-007 §R18 提出逐条显式修订 | YQuant Principal（t_7fe32a05） |
