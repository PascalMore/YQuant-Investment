# SPEC-07-007: BTC5m live 一致性、实际账务与值守运行契约

## 元数据

| 项 | 值 |
|---|---|
| 状态 / 版本 | V1.86；[普通末检](#ordinary-checks)候审未生效；#5787 仅 232827 离线研发，交易资格待上线前核验；已有局部实现，未贯通、未验收；工程 INCOMPLETE_NOT_FOR_RELEASE；账户 NOT_ESTABLISHED；生产 NOT_AUTHORIZED / HOLD |
| 本次决策 | 仅同步 07-010 V1.4；上轮 Pascal #6131：R28.1–2、5 按实际消费区分旧事实与新窗实测；沿用 #5778 单案、#5818 与 #6101，不删验收项。 |
| 作者 / 更新 | YQuant Principal，t_256f8a3b，2026-12-28；上轮 t_161aa582，2026-12-27，Asia/Shanghai；#5100 原记录见 R27.4f。 |
| 来源 RFC | [RFC V1.85 普通差量](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#ordinary-delta)；[R28 决策与替换清单](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r28-decision)，[R28.4 验收分工](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r28-evidence) |
| 对应 Design | [Design V1.92，保留 R28.D1–4](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md#r28-reachability)，[R28-T15](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md#r28-t15) 与 T14 合读；R28.6 待同步仅述修前基线；待主控核对和独立静审。 |
| 历史 | run4489 PASS_OFFLINE_MANUAL_RESTART仅其候选；305 fresh+181适用旧结果不是486全跑，不覆盖R27。旧planned/REVISE保留各时点，既有人工/3实现不重建；N/E、旧/2与legacy、历史FAIL/NO-GO及风险边界不变 |

<a id="r28-contract"></a>
## R28：232827 单次有人接管与新窗准入（2026-12-24）

以下是待贯通和验收的合同，仅限 `btc5m-live-20261208-232827` 为唯一直接前驱的一次有人值守接管。取消本例所有后继 N/E 继承及多代要求。普通 E/N、旧 1d6a 特批、原严格证明、运行内 R18、旧 /2、legacy、R27.2 防重复发送及既有保护各守原义。①②原离线签收不重开，③需求冻结仍暂停、④未冻结；07-009 仍暂停。字母仅表示判断域，不是开关、授权或 wire 字段。

### R28.1 先按直接前驱判取证资格，换窗不换前驱

- `launch.main → _main` 在首读配置、账户读及新 attempt 前，先在同一账户独占锁内按原 majority guard 和 activation 原字节锁定唯一直接前驱。旧 run/window/auth/candidate/activation SHA、账户及部署、旧来源、新 INTENT/批准范围及有效期、全候选、新 run/window/auth/attempt、完整有序声明 D 必须逐源相合；不受理重放 FINAL。原件依原 owner、常规单链接文件、无符号链接、同一对象前后属性和原字节摘要、来源联合去重及资源上限核验。不得仅信 caller 路径、标签或自报摘要。
- 原 `MANUAL_RESTART` 默认严格 E/N。专项只经原受信批准流程交付：锁内在首检选路前核有权者原指令、责任主体、取证权限、有效期、唯一引用、R28.2 已核绑定、独立 B、模式及期限；启动器不得自批。run/window/auth/attempt 均须全新且与该次批准唯一绑定。普通前驱未选专项按原路判 E/N；锁定 232827 的 INTENT 缺专项资格即拒，不转普通。缺证、混用、过期或任一路失败均拒绝，不捕错转轨。仅对本次直接事故替代普通资格判定，不把 OUTPUT_INVALID 加入正常 reason。#5778、旧核销、普通 S3、同形、文件属主、报告或自算摘要均非授权。
- **取证不授启动权。** 首检不要求尚未知的 K0、由其派生的 R、当轮读结果或 FINAL。首检通过只可在批准范围内取证；首读成功也只是机器观测。机器首读整批通过后完成 R28.3 一次人工确认，另验明确覆盖该尝试的启动授权，才可按 R28.4 物化唯一 FINAL。三者独立，不自动提权。原 S3 责任、资金归属、无并发及已知保护要求保留；不预签未来读数、不虚称 A 已获终态，不拿原 S3 的 scope 或布尔值代签。无新 launcher。
- 原 started/public/context/ended/events 五件、stop-output、旧批准/activation、受核生产者与消费者版本、完整前缀及保护须相互印证。按 R27.2、R27.3 同形谓词复核：本例 87 accepted，末条 SEND_PERMIT/NONE 与紧接被拒的 88 POST/SUBMISSION_UNKNOWN 同一 attempt、签单、UNKNOWN 及经济约束；仅允许原规则恢复唯一脱敏公开字段作隔离比较。ended/退出因果与 OUTPUT_INVALID、三 complete=false、takeover_required、无 final_accounting 一致，不能补帧。由已接受 PREPARED/SEND_PERMIT 和原公配重建 D 及全部未决，唯一待核项精确对应本事故 #51。序号、运行名、同形或余额单独均无资格。
- 进程未确认结束、并发占用、来源不全、其它故障或未决、实际 LOSS_LATCH、冲突、已知账差、外来风险或任一独立保护未知，直接拒绝。只有该已定位的未知经济义务可带入核验；此时不判安全、不清 guard。首读输入与原 attempt 各按原阶段排他创建；预存后段材料、标识已用、并发复投或消费状态不明均停。失败不续跑、不重派；换标识、换批准或换窗也不得凭本条再次接管。

### R28.2 旧批独验一次，直接资格原件仍须实读

**分工。** 下述旧批来源及贡献由独立 Validate 对同一候选和同一批原件一次核清；只给出历史结论，不授取证或启动权。原受信批准须逐项绑定该结论及本次范围。R18 等处所称重验历史前缀仅指本次这一分工，不恢复旧缓存、不发通用凭证、不建证明库。R28.1 直接前驱、guard、activation 和真实保护始终另验，不得一并外包给历史结论。

**基准来源。** 只从同一旧窗实际成功的原生 observe、verify 原件及其批准、attempt、reconciliation、启动上下文和受核制品确定历史前缀 H。按旧版本严格解码，回验首读原字节摘要与当时批准/attempt 的绑定、次读与批准业务值及规范化 reconciliation 的对应、两读各自观察区间与当时有效期、次序、原只读身份、完整分页/历史/账务及仓位解释成功、无挂单和活动持仓、现金/gas 及规范化结算事实一致。交叉核对独立留存的当时摘要和启动记录；重算一组自洽新文件不构成来源。旧批次失败、部分结果或已知未闭合项不能混入 H。

同一账户模式、交易与签名身份、chain、部署和资产/合约 route 必须与本轮相同。核旧双读的生产者、当时受核实物及输入清单、协议与整批成功语义的可信绑定；当前候选独立验身份且能无歧义解释旧版本。HEAD、文件名、新解码成功均不足。旧双读与原批准绑定的完整声明同序同值、无重复，`H = D[0:len(H)]` 逐项成立。长度取成功整批，不按序号、交集、最长相似段或可读性截取。变序、插删、歧义、摘要/版本/范围漂移即拒。普通严格读无需这组材料。

**本例证据边界。** `data/reports/2026-12-22-btc5m-snapshot-feasibility/report.md:7–23`、`evidence/coverage.json:1–126` 仅为本地离线核对索引。2026-12-08 两个时段为 23:28:29.295–23:30:02.080、23:30:02.747–23:31:21.810（Asia/Shanghai），不是同一固定块；旧 HEAD 简称 `618b99d` 不等于当时实物输入，后续 `1dc3383` 的对应清单才匹配。仅前 50 为候选，D 保留全部 51，#51 在旧覆盖之后。第 82 帧核账早于 87；所查范围未见其后完整投影。旧读不满足本轮时效，不补逐单回执、请求数、成交腿或费用底稿。40 个正库存解释中 13 已领取、27 零赔付；另 10 无正库存不证明零成交，本地 ZERO 的 1、2、17 亦有同键正库存。不得据库存单独归单、补零或把零赔付当零成交。

**独验交付与运行核对。** 独验还须核旧屏障、轮换、派发与实际消费链；按原 Q1 逐 token 核市场、condition、有序 token、净贡献与已领或零赔付解释，保留无正库存项的声明。经原受信渠道将旧身份和程序、适用账户路线、双读和各来源角色及原字节 SHA、同序 H、规范化贡献与结算摘要、完整 D 及唯一 A 约束绑定到本次批准及候选。首检、复核和原生三槽以该批准为准核身份、范围、来源摘要，按实际输入重算声明与贡献摘要并比对；运行核同窗冻结绑定及当期反证。不可只回显摘要或信调用者提供的值和期望值；无可信对应、必要输入缺失、替换、漂移或反证即拒。不在各槽重新解读整包历史原件或复跑旧读。

**分区与消费。** 在任何详情请求前，按独立重建的完整 D 与已核 H 逐项比对，保留原序和每行身份。A 仅由 R28.1 唯一已接受约束与核销事项同一性确定，不得改归 H 或 T。本次必须恰为同批前 50 加唯一 A 共 51 项，严格余项 T 空。数量、序号或运行名不能选路。增删、重复、换序、混入其它事故均拒，不能在 403/404 后分流。T 空也须完整核当次账户；其它订单无豁免，本 run 新单仍按原运行规则。

1. **信任粒度是整批。** 仅复用 H 已核范围的历史贡献及逐 token 结算解释一次。无需重建旧逐单事件链、订单参数、逐腿费用、交易关联或披露水位，不要求把每条旧腿分回某次旧读。不能把旧批次聚合当成逐腿相等证明，更不能据此丢弃已知反证。A 保留原已接受约束，独立按 R28.3 核对，绝不并入旧库存或结算。
2. 仅 T 按原 `BoundOrder` 构造、执行前后详情、全页、固定块 settled/closed、`CheckTriple`、`Closure::Final` 全部核，缺一仍拒绝。H 与 A 不构造伪订单，不请求其构造或执行前后详情，不注入 `history_proven` 冒充逐单 FINAL。各冷槽实测 T 详情唯一键恰为 T、重数按真实路径；H/A 详情尝试均为零，分别记录实际继承覆盖、事故核对范围和原严格覆盖，合并恰为 D；逻辑覆盖不等于 GET 数。任一分区缺必要事实均不提交部分成功。
3. 各槽和运行中完整账户观察从第一页取完可得 matches，保留原限额、游标终止、去重、本人及对手腿分辨、未知签单/外来腿拒绝。首槽按身份、声明、市场及 token、方向、数量、价格、费用及币种/份额、交易关联和执行时间核实际返回事实，形成**本轮可见集**。相容的 H 旧成交仅作对照，不入新账。对照不到旧逐腿底稿本身不是差异；已知新增或修订、越界执行、已知贡献回退、A 成交、无法归属或可能影响当前却解释不清则停。时间切片、净额相等或简单命中 H 均不足以消除反证。
4. verify、seed 独立重取并按规范化经济内容与首槽比较，保留重数、不依赖页序；提交后按本窗已核可见集及已证增量比较。覆盖包括原无库存或空腿声明；H/A 可见腿新增、消失或变更即按反证停，不自动重设基准。本窗冷读、缓存失效、运行账户/claim 均不能隐式恢复 H/A 详情全扫。重启丢弃内存状态，下次不得沿用本专项。

**分段对照，不滚算旧账（#5818）。** 逐源保留观察区间、实测值、已知事件和实际覆盖，不构造统一的历史截止。前两段随历史批次绑定来源及已核事实；本次各端依上文分工核绑定和反证，不重开整包。

- **旧双读。** 两次各自按当时口径验成批成功及相互一致，封存 H 和 Q1；只认原件实际证明的现金、份额、结算和已知水位。读完时间不是逐腿披露水位；不反推完整旧现金流水、每笔旧费或计入标记。
- **旧读后至停机。** 按 accepted 次序核后续已知操作和保护。第 82 帧只约束其时点实际投影的账务；逐项与旧双读及前后事件核可比事实。不能以 82 扩大 H、填补两读间空白或证明 87 以后无履行；保留至 87 的已知约束与 A，88 只核失败因果。不把本地预占当链上扣款。
- **当前首读。** 对照前两段、停机期已知事实与当次实测。按实际可比的账户、资产、时点、单位和经济口径，核相同事实及相邻可比实测值之间的变化；不得跳过中间反证只比首尾。可见 H 腿须与声明、执行期、已知时间界限、逐 token 贡献和退休事实相容；不能将已知发生在封存覆盖之后的执行塞回 H。仅因首次看见相容旧腿、原件没有逐腿明细或没有连续旧现金序列，不作新增或账差；也不能将不可比的投影补零。不能分清是否有当期影响、相抵掩盖异常或实测差异无据解释，首槽即拒，不等待人工补账。
- **首读以后。** 首读固定可见集、现况及已核变化；verify、seed 依 R28.4 核相同稳定事实，不接受新变化再解释开账。seed 成功后只对本窗已证增量按原等式严格记账；迟到旧履行不归本窗，按 R28.4 整批拒绝。

**来源分工与上限（Design D2 位号）。** 只保留直接事故上限：首检至多 20 件、完整至多 22 件。#5772 事故七原件 01–07 既供旧批独验又供直接资格实读。原启动五件 09–13、监控及双制品清单 14–15、原派发与轮换四件 16–19 只在旧批独验开原件；批准与运行仍核其清单及绑定，不是可删行。锁内首检和复核、observe、verify、seed 各核 01–08 与 20 实物；事故代 08 不取上一代 18，guard 由启动端锁内独核。首读通过后才可加一次确认 21 和独立启动许可 22，按阶段实核。热读承接同窗已提交分区及可见集，不能用缓存代冷读。按全部实际引用作同一并集，不重复计、不另给额度；查重与保护不省。

同一 reports 根下按规范相对路径去重；同路径同 SHA 取最严限，异 SHA 拒，同内容异路径分别计。每件至多 1 MiB、总计至多 4 MiB，保留更严单限。原资格子集、独立 S3、普通联合各仍 ≤16，审批容器、机器自产槽结果、锁屏障各守原限，作来源则计入。不扩帧、公配、制品或时限；缺件、混用、超限即停，不拆批。D28-01/05/06/08 按适用集合验边界及超一件/一字节、异路径副本和同路径异摘要。

### R28.3 本次历史处置与当前义务判据

**处置已完成。** 对应 `data/reports/2026-12-22-btc5m-51-balance-once/report.md:5–23` 及 Pascal 2026-12-22 决定：#51 历史废单，无需重复确认、客服回执或逐单终态。结束进程的 0.9983 USDT 预占只留在历史审计，不迁入当前占款、损失、信用或可用资金，不做第二次释放或盈亏冲销。处置按原件绑定到本次唯一事项，不按第几个序号自动认定。不改 UNKNOWN、不推定未建单、零成交或 FINAL。以后若出现相反成交、扣费、冻结或迟到履行，保留原处置记录并拒绝自动接管，不能抵销、覆盖或继续下单。

**先核机器事实，再一次确认。** 首读机器整批通过只到待确认，输出实测、未证范围及依据，不依赖未来签认。专项准入须同时满足每槽机器必核项、当窗声明与有限承接、原共同保护。通过只表示在可核范围未见阻断且已明确承接所列风险，不表示 A 已证终态、现金全数可用或账户无债。人和机器都不必证明隐藏义务穷尽或未来迟到截止。T 的逐单证明与普通路径不变。

| 每槽机器必核项 | 来源、覆盖和拒绝边界 |
|---|---|
| 身份与执行边界 | 当前认证账户、签名身份、链、部署、资产路线与批准及原件一致。A 取原已接受 G/C/M、expiry、removal 和已知水位，不倒填；须已过可核执行边界，null 不补值。仍可执行、边界不清、待撤、已知在途提交或结算未决均停。到期不证明历史零成交。 |
| 资金与挂单 | 固定块精确读取 collateral、Gas 及适用路线的 allowance，核授权主体、对象、额度和原资金门；全页 OPEN。适用读面提供的可用、冻结、划转、待结算等逐项实读，按同账户、资产、单位、时点和实际口径核对。即使无直读分项，也要核已知订单、实际占用、适用状态与回执。开窗须无挂单；已知冻结、未决、在途、不明占用、无法解释的资金差异或与机器事实冲突均拒。总额、allowance、页面数字和下单检查策略均不代可交易额。 |
| 持仓与库存 | 全页 positions，覆盖默认排除的隐藏及输方等项；用声明、官方结果、market/condition、有序 token 与链库存核覆盖。无持仓不推出无义务，空列表不证明被排除项。开窗无活动或外来仓、待领取、待收付或未决结算。仅依原 Current 规则退休已领或零兑付历史，不要求链库存机械等于历史库存。 |
| 成交与变化 | 按 R28.2 核可取全页及适用回执。对影响本次的已知变化（含收付、划转、费用、领取及在途线索）逐项核来源、交易归属、时间、方向、数量、费用、结算及实际是否已反映，按原 atoms 精度解释对应现金和份额差异；已反映的不再加减。逐项和合计都须相符；迟到旧履行、无法核清、待决、重复计入风险或仅靠净额相抵均停。不将相容旧事实逐笔重算至 K0，不补扫无关流水。 |

**有限读面（本案“原生不可见”的唯一口径）。** 先按目标 category、账户模式、链/部署、资产及路线明确适用的公开官方协议、版本和相关接口。逐项标明定义依据、对象、单位、时点语义、范围及排除项，每槽和运行相关读均核实际适用性与覆盖，不按调用成功与否选择读面。

- **应读。** 上表必核事实、适用定义提供的分项及能实核的已知订单、占用、在途和回执均须核。用实际交易关联核对象、状态和经济结果；撮合记录不能替代应核的结算回执，核当前影响不等于为相容 H 补造逐腿收据或重取 H/A 详情。适用性或必要覆盖不明、reader 未接、权限不足、403/404、超时、应有字段缺失、缺页、游标循环、解码或其它读取错误、超限均在首个依赖点拒绝；不得用人、图、空值或换协议补读。
- **范围内未知。** 仅当上述适用定义不直接提供账户资金分项，或存在不可穷尽的隐性、迟到尾险，按项留未知及其范围、依据和影响，不填数、不假定可支用。无需证明不存在其它或未公开接口；不能仅凭单个响应缺字段、页面不显或当前代码未接作此判断。任何已知反证或可核事项不能转入未知。该分支不免一次确认，也不能因这些未知一律拒绝干净首读。范围、依据、实测与未知的区分随首读绑定；槽间漂移或运行时承接不再覆盖即失效。

据主控 2026-12-23 官方文档核对，公开样本 `btc-updown-5m-1797986100` 为 LEGACY，不外推到目标；`/v1/orders/matches` 可按 `signerAddress` 查 legacy 成交，未知 `orderHashes` 可被忽略，同交易可能含其他腿。须按适用范围取全页、区分本人和对手；未命中不证未建单、零成交或无当前义务，接口可查不代表覆盖已验或有交易资格。

主控 2026-12-24 解析 [Predict.fun REST v1](https://dev.predict.fun/openapi/rest.json)（info 1.0.0，51 paths / 200 schemas）：`AccountData` 仅 name、address、imageUrl、referral、points；该版未见账户可用、冻结、划转、待结算金额直读，`reservedBalancePolicy` 不是读数。`/orders/matches` 的 `transactionHash`、`executedAt` 和逐腿 `fee.amount`（wei）、`fee.type` 按适用定义实核；认证 `/account/activity` 限 Legacy。`/positions` 的 `includeLost` 默认关，`includeHidden` 只扩 Predict neg-risk 隐藏项，不能凭两开关认定全覆盖。同站 `/legacy/trading/order-lifecycle` 的撮合不等于结算，`/concepts/order-book` 的 `settlementsPending` 非账户读数，`/websocket/how-tos/follow-your-orders` 断线不回放。以上只作相应版本范围依据，不证目标适用、账户事实或权限，不外推其它协议。

**页面只作参考。** 不要求看图、留截图、官方分项、显示值与链上精确相等或官方历史连续证明。未展示、仅两位或仅因展示舍入不能区分微差，本身不拒；不设金额容差，不把同显、显示零、空页或片段动态解释为全额可用、无冻结或无操作。已知异常提示、实质矛盾或无法解释的差异不能归咎于舍入；机器账差即使只有 1 atom 也不放过。未观察值保持未知，人工金额不入账。

**一次确认，两部分分别可审计。** 机器首读整批通过后、唯一 FINAL 前，由本轮责任人本人一次明确确认下列两部分。留存同一可核来源、主体、R28.1 新旧身份与账户、候选、封存批次、D 和 H/A/T、首读原件摘要及实际事实、K0、独立 B、原风险约束、本次尝试和窗口、覆盖范围、确认时间与明确截止（UTC）。缺任一部分或不能界定即 HOLD，不是两次签认。

1. **已知事实声明。** 从封存基准至确认时（含停机期），本人如实列示全部已知交易、充提、转账、领取和其它操作，无则明确写无。逐项列时间、方向、金额等适用信息，与首读及可得机器事实核对；声明无已知异常冻结、未决、在途或其它义务。不要求提供完整操作史或证明不可见事实。遗漏已知项、待处理、来源冲突或已知变化不能核清即停，不能事后解释首槽账差。原不并发约束全程有效，确认后至窗末有新的并行人工操作即失效。
2. **有限风险承接。** 对照首读列明的范围与依据，明列该账户与历史批次中，适用读面不可观察的可用额差异、未展示冻结/待结算及 H/A 迟到成交、费用或结算的适用范围与影响。明确只限本窗承担，无法穷尽，损失可能非零，出现反证停新增转人工。原预占与止损均不保证损失上限。不能为未知对象、已知未决、不明占用或读失败兜底。

> 示例（占位，非真实签认）：「针对〈本次账户、批次、首读和窗口〉，我已核对封存以来已知的交易、充提、转账、领取及其它操作：〈逐项列明或明确无〉。据我所知，没有异常冻结、未决、在途或其它义务。仅本窗〈有效期〉，我承担〈首读逐项列明的范围与依据〉内不可观察的可用额差异、冻结或待结算，以及 H/A 成交、费用或结算迟到的风险。这些风险无法穷尽，可能造成损失；有反证就停止新增，转人工处理。」

**时效与失效。** 按实际先后核首读通过、确认、FINAL；准入按 `not_before ≤ 首读完成 ≤ 确认 ≤ 使用时点 < expires_at` 及原更严新鲜度核验。确认从确认时生效，每次使用均须在其有效区间内（含起不含止），FINAL 冻结后还须未到本窗 deadline；不把准入有效期当作运行期限。只限同一批准的一窗一次派发。逐门复核同一确认的两部分、原件绑定、未撤回、未过期、无并发及无反证，不再索签。预签、倒签、换件、错窗、撤回、失效或有效性不可核即停，不得续用、替换重试或跨窗重放。

**当前缺口。** `data/reports/2026-12-22-btc5m-current-read-scope/report.md:9–17` 的三次 legacy 只读首错关联 5、15、45，均无完整账户结果，不能推断其余项、归档原因或接管已执行。`restart-minimal-scope/report.md:7–32` 的旧观察和逐单建议、`51-balance-once/report.md:3–21` 的单次总额及持仓观察不满足本轮核对。适用接口原生能力、持仓排除项、可取成交范围和已知在途覆盖须实核，不能从页面反推。有限 `cash_census` 不作全段证明，不扩 96 块、不改出口。缺必要项时报告具体字段、来源、时点、范围、失败阶段与未证部分，拒绝依赖它的准入；不预判场馆能力。

### R28.4 三槽、写前与风险保护

1. `observe 通过 → 一次确认 → 另次明确启动许可 → 唯一 FINAL 批准 → verify → 原交接 → child seed_predict`。复用 recovery 两次新鲜冷读与同 broker 独立 seed，不加第三次 launcher 读。每槽独立核机器事实与 R28.2 绑定，按阶段核人工材料。跨槽精确比较共同输入（本端必要原件、版本、身份、范围、旧约束、全 D 与分区）及稳定事实（历史解释、可见集、实际经济值、原 Current/Q1 事实）。启动许可须另由有权者绑定同次批准、首读与确认摘要，限该尝试和窗口；均从形成起核验，不倒填首读。各槽各核观察区间、块锚、来源、水位、请求和完成次序、时效及文件原始 SHA，不要求新鲜回执同 SHA。
2. 首槽仅在机器整批通过后出观察结果；按 R27.3c 原规范化与 raw SHA 分域，沿首读文件、一次性 attempt、verified_evidence、FINAL、次读、child 与 seed 逐端绑定。区分 H 批次、A 历史核销及 UNKNOWN、T 严格结果、机器读数、已知事实声明及承接的未证风险；不能让原全 D proven 计数、未决逐项固定块 FINAL 或清讫常量替代专项覆盖。各槽失败不留部分成功、待提交历史或新基线。不迁移公共协议；优先复用原严格对象，仅在表达不足处由 T2 确认最小可辨绑定和对应生产/解码/拒绝端，不给旧版本塞键、不改 Q1 含义。混版、降级、缺结果、只回显摘要、超原容量/页数/时限均拒绝。
3. 继续 R27.3e 逐阶段副作用表：首检拒绝 reader/attempt/新 run/发布/CAS/派发均零。首槽失败只可已有原本地输入或诊断；首读后、物化前同锁复核原选路、来源、保护、时效、首读字节、一次确认和独立启动许可，缺项仅留已准本地证据，不物化、不建新 launch-attempt、不次读。次槽失败可已有 create-once attempt，均不发布。自物化起每道写紧前（含 attempt、保存前像、写 pending、发布、guard CAS、派发记录）、verify 前后、发布及 CAS 读回时和实际 dispatch 紧前，均在锁内核同一资格、批准与确认、候选、原件、保护、已有槽结果、时效及阶段预期字节。发布前核旧 activation 和旧 guard，发布读回后核新字节及旧 guard；只 CAS 同一记录且恰一条，读回缺席才可派发一次。漂移即停，不刷新基准。部分写或结果未知保留原屏障语义、必要读回及审计，不重试、不倒报零写。
4. 按 R25/R26 原精确算法：K0 仅取本轮首读机器实测正现金，verify、seed 差 1 atom 即拒。K0 是开账基准，不是可交易额；B 仍是独立批准的限额，不随确认增加，不增设比例。每笔仍须过原现金、预占与剩余预算门，不能用承接填入可用数或覆盖不足。20%（2000 bps）止损、触线含等号、sticky LOSS_LATCH、时长/到期、失败预算、交易与幂等门不变。旧未知损益不填零，旧款不开窗再计。真实锁存后价格恢复、核销、确认、换窗或换 K0 均不清锁、不增 B、不重授、不进新 seed；重启或失败不重新授额。按原次序拒绝，入口拒重授与保护读取按 D28-10 同源分证。成功核账仍不授启动或交易资格。
5. seed 同 broker 整体通过才独立开账，`P=0`、`opening_claim_cash=0`。运行中用同一分区、封存解释、开窗事实和本轮已证增量，沿原完整账户/claim 读取、归属、官方结果、库存及现金等式和 generation fence 核对。空仓、零挂单、同 K0 是开窗条件，运行期允许原规则可解释的本轮交易和严格 claim，重复只记一次。每次读均复核确认有效、无并发、无反证；原生提供项仍须读，必要现况不能由当次读数与已证变化核清即停。声明与页面均非持续读数，不续时、不补读失败。
6. 确认失效或撤回、H/A 反证、迟到旧款、异常冻结、未解释的待结算、不明资金进出或费用、未知库存/成交、保护冲突，即便净额相抵或与合法 claim 同读，也要在成功 `account_read`、信用入账及锚点推进前拒绝整批，保留已提交账及审计，撤掉新增资格转人工。不得部分记合法款、自动归因/抵亏、抬高额度、刷新基准或自动复开。读失败不得使用失效结果，原失败预算和硬停不放宽。新增预占、签名、FINAL_SEND 的 permit 与首次 poll 前分别验同窗确认仍有效且未撤回、最新合格账户读及原全部锁存、时效、策略、订单、额度和幂等门；失效不得新增预占、签名或发送，不撤销已发生事实，不阻原必要尾查。
7. **交接与停止次序。** 首检至 controller 接管须连续持有同一账户独占权，不能先释放再重取。接管者核锁、同一批准、新 activation、guard 预期状态，重设屏障前及读回、拉起 child 前分别复核。控制未接通或独占中断不准 seed。沿现有停止控制传递同次撤回与失联，确认、授权及期限按各自适用阶段取严，到期等号即失效。seed 读取前及整批安装前、运行账户/claim 读前及提交前、上述各新增门均须验同代有效性；失效锁存、废弃未用 permit，不能以 ACK、已发停止通知或异步监听尚未处理作为仍有效的证明。
8. 撤回与提交、发送须有可验证先后：末次授权判定与该次提交或首次 poll 不得留可插队间隙。先撤回、控制已断、到期或次序不可核则不提交、不发送；seed 失败不装 baseline、不新增预占/签名/POST。已进入首次 poll 才停则保留可能在途、UNKNOWN、预占及尾查，不重发、不再新增。确认或许可失效不得靠换件恢复。

### R28.5 离线验收矩阵（#6101、#6131，待补证和独立 Validate）

按原消费者界定隔离正控的完整来源：01 核旧批实际消费，04 核当次直接前驱，两者不互代；专项 02/03/07 共用首读，08/05 承接首读，09 依赖合法同源事故 seed；这是事实依赖，不要求先签完另一整项才可验可分子段。06 按普通或原特批各验各的前驱；10 按下述实际路由分证，不把新锁窗改作事故。仅验无事故依赖的计算不强加事故包，也不抵上述实测。缺真实可核来源映射的夹具只验条件逻辑，真实路径仍 HOLD；禁注入成功布尔、手写回执或用 helper 代签。逐项记录首个实际谓词、公开原因、原生退出、读写与派发次数、未到达段；所有用例均零生产副作用。

**D28-02/03/07 共用可达正链。** 从真实原生读取入口消费隔离的协议响应和固定块证据：适用范围明确，必读齐全，A 已严格过界、无当前反证，H 相容但无旧逐腿底稿，资金分项按适用定义不直供。须实际产出仅待确认的首读回执，证明未物化 FINAL、未授信或启动；再接 D28-08 的一次本人声明及承接、另次准启与 D28-05 的 verify、seed，核独立开账。反例每次只改变一个条件，保持到达该门所需的其它输入合法；全拒、正控缺回执或反例提前撞无关拒绝均不算覆盖。

| 编号 | 各自来源下的正控与单变反例 | 须由原消费者实证的差异（缺证不前推） |
|---|---|---|
| D28-01 | 旧双读同业务不同区间及 SHA、原序 H+A、T 空；独验时换次读、制品输入、独立留存、轮换或派发证据；交付后换批准、候选、账户路线、来源摘要、token 贡献或 A，交换、删增、重复、拼窗、自报并重算 | 独验一次核原件至实际消费；各端实核可信绑定而非重跑旧批。分阶段拒绝篡改；只靠同形、数量、报告或开关不通过。旧读当新读仍 stale。 |
| D28-02 | 全 51 项、全页相容旧腿再现、同交易含对手腿、已领与零赔付、无正库存；无逐笔旧费计入表，保留可见费用。单变旧双读矛盾、82 可比投影冲突、以 82 掩盖读后新增执行、额外成交、漏页、费用差、未知 token、假 RecoveryOrder 或伪 FINAL | 三槽及运行账户/claim 的 H/A 构造及前后详情零尝试，matches 不省。H 只作一次历史解释、无重复收益，A 不构造贡献项；不造终态。逐项在独验或首次可见处拒，不因净额相同放过，失败无部分提交。 |
| D28-03 | 无页面分项或仅两位舍入，无截图、官方连续历史、穷尽证明或未来迟到截止；另配已证且已反映的停机期划转使实测现金异于旧值。单变为仅同余额、空列表、仍可执行或到期等号、冻结、待撤、在途、迟到成交、待结算、不明占用、无法解释的 1 atom 账差、相抵中一项无据或实际锁存 | 有据差异只核不重加，K0 取实测，不推定全额可用、无债或可启动；反例即使有承接也 HOLD，首槽账差不等人签。均保留 UNKNOWN、原预占及不完整审计，不重签核销、不再释放、不授额。 |
| D28-04 | 当轮专项取证批准及同形原件，无预置 K0；对照仅 S3、错祖先、0942、其它 OUTPUT_INVALID、缺帧、进程未退、并发、第二未决、保护锁存 | 正控只到取证，无启动权不得 FINAL/发布/派发；其余首检早拒且旧字节不变。不授 N/E，不复活旧归档成功断言。 |
| D28-05 | 无变化、已反映划转各以完整授权经原 launcher 两次 native 读、连续独占交接、同 broker seed，0 < B < K0 作区分；单变错槽、来源/可见集漂移、±1 atom、写前换件、CAS 错数/读回不符或未知、锁中断/被抢、seed 失败 | 各证原链行为及下述正式离线双域实收。只验本次 H+A 的正链，跨窗或追加声明套用专项均拒；普通回归仍按 D28-06。成功仅一次派发、独立 K0、旧款不重记。反例在对应阶段止步，交接失败不进 seed，seed 失败不装账、不发单。 |
| D28-06 | 无专项材料的原 E→N2→N3、普通三槽 GET 全覆盖、严格项缺详情或缺终态、九个早拒、晚拒、旧 1d6a 专用绑定与错用、R18 冷热、原 UNKNOWN/到期、止损和发送反控 | 正链仍可达，旧拒因与副作用不放宽；必须以合法前置抵达晚门，不以早拒冒充后段覆盖。 |
| D28-07 | 适用定义提供且实读（如逐腿费用）、范围有据而不直供（如该版账户冻结金额）分别配本次完整确认；后者不要求排除未公开接口。单变适用性不明、仅凭单响应判缺项、漏核已知订单/占用/回执、reader 未接、403/404、超时、缺字段或页、解码失败、游标循环、持仓排除未核、Gas 或适用 allowance 缺读、实质资金矛盾、页面同显但机器差 1 atom | 两正控区分实测与未知，后者不记零、不填全额可用；如适用定义直供资金分项亦须实读，不虚构目标接口。原 observe 逐案核请求前缀、响应、首错与止点，另核公开映射、实收和原生退出。不得用图、确认、总额或舍入补失败、掩盖冲突或放大 B。 |
| D28-08 | 首读通过后一次确认两部分，明确无操作或逐项核合；仅图、政策同意、旧观察、预签、漏项、错主体/批次/首读、缺范围或损失提示、无另次许可、并发复投、旧 FINAL 或换窗重放。verify、各写前、派发交接、seed 读前和安装前、运行提交、预占、签名、permit、首次 poll 分别注入撤回、到期等号或失联 | 复核不重签，缺证不物化 FINAL，后发失效在该门拒绝，不倒报零写。阻滞监听，残留 ACK 下已断控或 permit 后末检前撤回均零首次 poll；已入首次 poll 再停只允许该次，保留尾查。读中失效不得提交或安装。 |
| D28-09 | 合法同源 seed 后本轮严格成交及 claim，同读可新增 official 且 fresh 非空、相同证据再现；单变为确认撤回、原空腿出现成交、A 迟到成交或扣费、H 可见腿增删改、迟到旧款、异常冻结或旧待结算、未知出入或费用，分别单独、与合法 claim 同读；可相抵的再配净额相抵 | 先证真提交、安装、入账一次及重见幂等；反例在首笔官方提交入口、成功账户读、信用及锚点推进前整批拒绝，已记账不变，停新增转人工、零新 POST，不能抬额、清锁存或自动恢复。 |
| D28-10 | 本窗按 R25/R26 整数规则算 2000 bps 阈值 R，累计净亏损分别为 R−1、R、R+1 atom，再验价格恢复；独立改变 B、实测现金或剩余额度，各配足额与差 1 atom；另验同次真实锁存的入口及保护读取 | 低于仅通过止损这一项，等于和超过即停新增且锁存。足侧实达原隔离发送，短侧首拒资金不足且零新增；R28.4 第 4 项效果不变。入口实证最早拒绝，保护函数另拒 LOSS_LATCH；事故身份错代另验。 |

**#6131 适用性与 #6101 判定方法（与上表合取，不另设流程）。** 依 RFC R28.4，保持当前余额、空仓及空挂单投影，分别改变前缀归属、已计入状态、在途旧义务或旧锁存；能改变拒因、记账或发送等效果，或不能排除影响，相关证据必须保留。仅复现经过不证明资格，#5818 已免旧账滚算不重复计；本次无可独立移出项。只复用同候选、同输入、依赖和运行条件仍适用的独立证据，逐案绑定实际消费者及到达段；缺来源、可达对照、效果或次序即止于该缺口。没有历史材料不等于材料灭失，不重开第 51 笔核销，A 仍 UNKNOWN；不得手填 proof、拼接成功或后移至实盘。旧失败不自动解除。

- **10**：三对各固定同一预占需求与其余门，足侧见编号、预占、签名、许可、首次 poll 和 POST，短侧均不新增。另从同一次完整投影触发的真实事件与账分两项必验：① 原支持入口未锁前驱能过目标门，已锁前驱按实读先后核最早谓词、原公开拒因及读写、派发、seed 和额度；② 原保护读取同源材料明确首拒 `LOSS_LATCH`，未锁可过、损坏或错配另拒。两端对候选、账户、前驱 run/窗、事件序时、账、退出及原始来源，重放须可核同次原件与各端合法前置。只替代“启动入口须直达指定码”的解释；声明拒绝、错代、无关恒拒或单独组件均不够。无合法同源构造则未证，不越门。保留既成写、在途、预占、审计和尾查。
- **05**：两案各核 R28.4 第 1–3、7–8 项，划转仅解释已变现金，不再加回。正式离线同一最终候选须同时核前置批准绑定的实际 Reader 两读、唯一 FINAL 形成后完整公配与实际 child 映像实收，沿同一尝试核发布、CAS 恰一及查空、一次派发、独占不断、重设屏障读回和同 broker seed。换件或身份变化不转签；桥、摘要或分段回执不替代。
- **07**：区分无历史依赖的协议子段、绑定事故来源的共用正链与正式入口。首读无 `first_changes` 且余额变化，左界取右端块号减 96；相邻两锚仅证普查。`delta` 普查可成功，须另见上层余差拒绝；不得以同码、未达或测试进程退出代替。首读拒不产成功回执、不部分安装、不进确认或后续。
- **09**：先证同 broker 同读真实非空计划，不能预装、手填或以等待代提交；先付迟报再双零仅为条件轨迹。再验上表各组；早拒只签实读前缀，晚撤须到非空批末次提交门。逐案核首笔入口零调用、零新增安装/转正/授信/推锚及预占、签名、首次 poll、POST，未用许可失效；同 broker 依 R28.4 第 8 项分清已在途。末态不变不证先后，不可观测留缺。

### R28.6 现有能力与待设计的最小差量

**#5818 修前静态基线。** ROOT `add0b0a3be2ef9b20f8086395ba55e6122b8a82c`、BOT `07c39b2d6f6f6989c8fd9877d5082fd2f4344125`。`account/startup_history.rs:147–241` 已有费用、可见腿与贡献核对，`account/manual_restart_1d6a/current_takeover.rs:277–288` 分别绑定旧读完成与 82，`account.rs:384` 已传两个持仓开关；都不等于完整准入。`account/runtime_claims.rs:778–807` 局部核验后仍无条件拒绝 `R28_SLOT_MATCHES_FEES_ASOF_COVERAGE_UNKNOWN`，`account/runtime_claims/current_takeover/tests.rs:1871–1874` 正断言拒绝且无回执。#5817 自测 43/43 不是 I2 成功。须以 R28.2–3 实际判据区分可达正控和真实缺口，保留缺证拒绝，不直接删门或接受两种结果。Design V1.88 的旧账滚算、能力边界与相关消费及反例待同步；下列原 T1 定位仅属当时基线，不据此重建已有能力。

T1 修前 ROOT `e716e93f39ceb3acb7f9482aaa6bdb173c7f4f58`、BOT `af786cc91f7f75a5e8de86f2b3530161764dcc2a`。沿 #5776 静态缺口；下列相对 BOT 的位置是消费锚点而非修改清单，`account/`、`fills/` 相对 `src/service/predict_fun/`，Python 同目录文件沿前项路径。主控归档探针已核 87 事件、旧生产者、公开身份、有序 50 加唯一 A、截尾 LiveInvalid，只支持原材料可消费，非新分支准入。旧结果不自动适用于新候选。

- `tools/predictfun/btc5m_launch.py:1432–1448,2213–2241` 先判 E/N；`:1743–1816` 有保护、同形和复核，但后置提取到不了，复核仍调普通资格。`:1830–1875` 从首读现金物化 FINAL；`btc5m_startup_equity.py:402–425` 的 S3 确认不是专项授权。须贯通预选、首读通过后一次确认、独立启动许可、最终批准及同源写前复核，不能删资格门或让同一布尔兼任。
- `src/service/predict_fun/account/startup_history.rs:164,266–330,638–761,838–947` 有全页、合并、逐单及整批校验；`fills/history_execution.rs:19,152,178` 另有前后读与闭合。需贯通来源分区、历史贡献及运行中冲突比较，不只改首次 GET，不改共享终态算法。`account/runtime_claims.rs:771–799,937–954` 和 `account/runtime_claims/current_takeover.rs:187–248` 复用当前账户、官方解释和链库存核验，不把它们当冻结或迟到完整性证明。
- `account/startup_history.rs:614–650,864–947` 仍合入完整声明并要求恢复 proven 数覆盖全 D；`account/manual_restart_1d6a/current_takeover.rs:575–576,873–935` 仍逐未决验并投影固定块 FINAL，`tools/predictfun/btc5m_startup_equity.py:700–713` 严格核恢复摘要。需按分区核覆盖并贯穿 `src/bin/btc5m_reconcile.rs:751–766`、批准及 `src/bot/runtime/live.rs:705–805` 的 seed；不改普通严格结果。复用 `live.rs:1031–1101` 的等式、提交围栏及记信用顺序，补核旧项变化与承接有效性到 `src/bot/runtime/live_control.rs:1097–1167` 的 permit 与首次 poll 保护。
- 对照 `tools/predictfun/tests/test_btc5m_reusable_restart.py:35–52,1969,2048,2115–2149` 的旧归档、普通正链和早晚拒；`test_btc5m_rr27_restart_refusals.py:47,590,682,737,990` 的三槽与漂移；`account/startup_history_tests.rs:396–430`、`account/runtime_claims/current_takeover/tests.rs:734–751` 及 `src/bot/runtime/live_control/tests/startup_history/startup_equity/current_takeover.rs:90–124` 的冷热、查无拒绝、seed ±1 atom。专项另验分区、承接与 N25-04 同读反例至发送门；原严格 case 不改为二选一通过。

- `btc5m_launch.py:2322–2327` 派发先释放锁，按 #5776 `btc5m_control.py:2169` 重取，并非连续交接。`src/bot/runtime/live_control/channel.rs:344–385` 异步处理 EOF，不能单凭通知证明撤回先于 seed、运行提交或首次 poll。T2 需说明同一锁与停止控制如何贯穿各门，及如何实测竞争先后。

Design V1.85 旧后继、逐槽重验历史全包、相应格式与估算不沿用。T2 仅对齐单次受信绑定、三槽及运行消费者、撤回与锁交接和必要反例；Reader、主程序实物及其绑定须随最终候选独验。接口确实不能满足必要核验、必须换协议或新建平台即停，不动策略或订单。依 #5787，仅对 232827，历史 403、根因未明及特定环境/API 交易资格未实测均不阻塞离线实施、构建、自测和独立离线验收。这不是修复 403；实际合规接入及 API 交易权限仍须上线前核验，不试单、不规避。运行中 403/404、缺页、未接仍拒绝，不得归为原生不可见；账户 NOT_ESTABLISHED，生产 NOT_AUTHORIZED / HOLD。真实签认、当次核验、独验、发布身份与另次启动授权均未由本修订完成。

<a id="r27-5100-acceptance"></a>
## R27.4f — #5100：离线证据的验收单位（不新增业务门禁）

**S1 同窗同次。** 一次 `test_rr27_rotation_legal_public_chain` 复用原公开正链。普通 E 只验真实发送前止点；N2、N3 分开按候选、直接前驱、run/attempt、risk_window_id、authorization_ref 配对。每窗只认实际成功 observe → verify → 派发后原 child 的一次 `live::seed_predict` → 同 broker 安装；须由请求/完成、发布/轮换、调度、子进程及原件证明因果，不从标签生成序号。无观测、重入、多次、错窗、失败、漏槽、复用前槽或先装 baseline 均不成立。测试旁观不进入 `RECEIPT`，不改变原相位、时钟、控制流或生产协议。

**S2 三类比较，不互相替代。**

| 对象 | 每窗必须同时成立 |
|---|---|
| 已核输入 | 本窗原 S3、直接旧目标、账户、候选、批准、时限、K0 与独立 B 逐源绑定。D 为完整有序声明；从批准、两读请求、派发到 child 实装上下文及核验时逐项同序同值、不重不漏。核原 writer 的首读文件 SHA、attempt 原字节与 FINAL 的 verified_evidence_sha256、次读原件与实际 reconciliation 绑定；不要求两窗相等。 |
| 稳定 Q1 | 两读各自 `restart_preparation` 和成功 SEED 在原核验通过处取得的 `btc5m-current-takeover-facts/1` 全对象逐字段同型同值，按原 canonical JSON + LF 各自重算 SHA256，核各槽实测摘要、本窗批准及 attempt 对应摘要；不拿期望值填实测。含 binding、old_target、safety_facts_sha256、account_facts（现金、gas、仓位与解释、挂单、settled_zero、retired_history_claims），原 Q1 数组顺序参与摘要。普通路径不得夹 recovery。 |
| 原始消费和投影 | 对照实际历史及链读，逐唯一 token 验 market_id、condition_id、yes_token/no_token、inventory_atoms、chain_inventory_atoms、状态、payout 及适用 claim；不要求链库存恒等历史库存。与原 baseline 的 settled_zero 仅按 token 无重复配对六个共有字段（token、market_id、oracle_status、trading_status、outcome_status、payout_millionths），多重集含重数相同，非按数组下标；本正例两项、无 claimed_win/退休索赔。核身份、complete、positions_explained、无持仓挂单、实测抵押及会计现金等于批准 K0、无重复入账、开窗 claim credit 为零。 |
| 各槽观测 | 各自新实例、实际 REST/RPC 与成功历史 GET 次数、逻辑订单数、缓存前态与命中、请求与完成序、独立时效/来源/文件摘要分别绑定。GET 按真实路径重数核，普通链唯一历史键精确覆盖 D，跳过与复用均为零；专项按 R28.2 分区实测；HashSet 顺序不是声明或槽序。不可用 D 长度、手填零、旧冷读统计或第二余额源替代。只输出汇总和集合核对结果，不加逐单 trace。 |

**I 唯一身份。** 在 R27.4d 原组之外仅预固定 `data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/artifacts-recovery-expiry-v6c.json` 及同主题 `evidence/artifacts/recovery-expiry-v6c/` 的双 ordinary 与对应两 `.d`。必须 fresh、只创建一次；相对 v6b 两份各 83 项输入仅 `src/service/predict_fun/account/runtime_claims/current_takeover.rs` 的测试旁观改变 raw SHA。两 ELF 分别与原对比较，均同仍须独立登记；任一异先停核因，未获针对实测对的明确批准不得登记或续跑。仅 live 键，reader 随同一清单；同 live 键只允许原两份加这一预定单项，异 live 键须未占用且只配该单项；两情形互斥。所有入选均须实际 path、双 ELF、两 `.d` 与各自完整 raw 映射含 Cargo、清单原字节和来源同时唯一成立。未知、零/多、单目标、跨组、缺失、超限、漂移或额外登记按原 `HISTORY_IDENTITY` / `HISTORY_REQUIRES_TAKEOVER` 拒；不扫目录、不动态学习、不改默认生产 pin。

**G6 与结余。** 对照 g5056 `g6-seven-propositions.json` 与 g5096 `development-delta.md`（路径见 D6g）：stderr 要真受损流经原采集器；old-canonical-probe-reason 要当前 producer 单变绑定拒绝；exit-type、dispatch-extra、proof-order 仅保适用的类型、向量、槽序局部证据；seed-budget 要 writer 后实际 B 偏一原子；history-set 要原生少、多、重复消费反例。逐项记录合法对照、单变异、首门、实际拒因、已发生与未发生效果；未到目标只记该层，不以日志、假 receipt、旧固定资格或其它反例代签。g5091 RED/NOT_RUN 不变，g5096 十反例与一正控只按调用闭包复用。开发只补差量与 CL1–5 核心，同因首败停；606 是最终独验逐完整 nodeid 索引。G0–G7、M2、原声明勘误及全部资金、风控、锁、审计、发送义务不减。

<a id="r27-5008-coverage-map"></a>
## R27.4e — #5008：36 原 node 的可执行分层映射（非 PASS）

**只读基线**：ROOT `data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/expiry-v6b-checkpoint-g5004/` 内 `g-ledger.json`、`cl5-delta.json`、`receipts.json`。原完整 node 路径前缀均为 BOT `tools/predictfun/tests/test_btc5m_reusable_restart.py::`；下表 H=`test_rr27_current_handoff_stage_effects`，C=`test_rr27_current_native_cold_safety`，P=`test_rr27_a4_e_normal_direct_successor`。花括号各值独立展开，不按错误名合并。源断言：原测试 rr27_handoff_injection :266–412 / H :453起、C :534–564、P :474–529；真实公开正链 test_rr27_public_e_n2_n3 :1904 起。后续行号可漂移，以符号为准。

| 原 node / 数量 | 去向（入口 / 真实组件 / 等强复用 / 历史或未证） | 必留独有断言与替代依据 |
|---|---|---|
| H[lock], H[guard], H[activation] / 3 | 保留入口；可按最终候选适用性复用 #5004 三份 PASS | 分别真实锁异常、旧 guard 缺失、activation 不同意；均 0 冷读/未发布/0 CAS/controller0，但不同入口门，不互替。 |
| H[host-drift], H[activation-drift], H[armed-drift] / 3 | 各保入口，未证 | 两读后分别 host、activation、armed 输入漂移，未发布/0 CAS；原字段与拒因逐项不减。 |
| H[pending-readback] / 1 | 保入口，未证 | pending 专用读回真实不符，未发布/0 CAS，不能以别的 drift 代替。 |
| H[replace] / 1 | 保入口，当前 FAIL；诊断① | 精确 RR27_INJECTED_REPLACE；两读、未发布、0 CAS、旧 guard 留存、controller0；真实零运行副作用，不伪造 reusable_slot。 |
| H[fsync] / 1 | 保入口，当前 FAIL；验证① | 精确 RR27_INJECTED_FSYNC；已 replace 发布、0 CAS、旧 guard 留存；和 replace 持久状态不同。 |
| H[activation-readback], H[before-cas] / 2 | 各保入口，未证 | 均已发布/0 CAS，但分别 activation 读回异常、CAS 前禁止；保各自实际止点和旧 guard。 |
| H[cas-miss] / 1 | 保入口，未证 | CAS 真尝试1、deleted_count=0、旧 guard仍在、无删除/派发，不混作异常或成功删除。 |
| H[cas-unknown] / 1 | 保入口，当前 FAIL；验证② | 精确 RR27_INJECTED_CAS_UNKNOWN；原 collection.delete_one 已执行后抛错，CAS1、guard实际已删；控制器仍0，不能写零副作用。 |
| H[cas-readback-present], H[cas-readback-error] / 2 | 各保入口，未证 | CAS均真实删除，但present注入又恢复collection.record，最终guard在；error实际guard仍absent且读回I/O异常。分别保 BARRIER_ROTATION / RR27_INJECTED_READBACK、实际状态及逐次读回序列。 |
| H[rotation-evidence], H[dispatch-evidence] / 2 | 各保入口，未证 | CAS1/实际guard已删；分别写barrier-rotation.json失败、该文件已写后写launch-dispatch.json失败；两者launch-dispatch都不存在，失败目标与原effects序列不同。 |
| C[identity-{observe,verify,seed}] / 3 | 各保入口，verify 当前 FAIL；诊断② | 原 RESTART_APPROVAL_DRIFT，observe另保 InvalidInput at run_context: 前缀；保冷读次数、原 NATIVE_REFUSED 和全部副作用；panic/EOF不是拒绝。 |
| C[{expired,replay,latch}-{observe,verify,seed}] / 9 | 九项各保入口，未证；不因同名错误降层 | 三阶段原细因分别 RESTART_APPROVAL_EXPIRED / RESTART_APPROVAL_REPLAYED / RESTART_OCCUPANCY_UNKNOWN；保各自到期/重放/old_loss_latched输入和逐阶段读序、持久保护，不能用相同入口外壳互替。 |
| C[source_shape-{observe,verify,seed}] / 3 | 有条件降至对应阶段真实组件；现未证，不删原node/断言 | 沿 n25_mutate_native_input 只改 safety.source_evidence_sha256[0].path 为 ../outside；原实际消费者及精确 RESTART_APPROVAL_DRIFT/字段谓词各阶段仍要实测。与同阶段 identity 入口的同拒绝分支/副作用证据合取，不以组件冒完整入口。 |
| C[declaration-{observe,verify,seed}] / 3 | observe 原义务不变；仅 verify/seed 的入口前声明失配按首个真实绑定门验收（2026-12-12 勘误） | 沿原 helper 把 safety.declared_orders 改成单个 0x＋64个9 的 hash，保留实际有序声明，不与 source_shape 合并。observe 仍须原 read_for_reconcile。verify/seed 各以合法输入为对照：须因 `for_live → for_native → check_declaration` 的有序声明不等精确拒绝 `NATIVE_REFUSED:RESTART_APPROVAL_DRIFT`，不得安装该请求上下文；verify 未进 `read_for_reconcile`，seed 未建 broker、未进 `live::seed_predict`。保留 verify 前一次及 seed 前两次成功读的回执、顺序和已有 attempt；verify 未发布/轮换，seed 已有的发布、轮换/CAS、arm 及 seed 请求按原入口实记，不倒写为零。失败槽无成功输出、无新增 baseline、预占、签名或 POST；同阶段入口效果仍须配对，不能只凭错误串。仅此两项原晚拒因该变异不可达、经批准替代，不记 PASS；其它反控和合法正控仍须到原消费者。 |
| P / 1 | 退役旧 archived-positive / 打印器正控；R27.4f 外层调用一次 test_rr27_public_e_n2_n3，非另跑 | 保 E/N2/N3 直接前驱、新run/attempt、两次独立新批准/两轮各双读/各自时间与预算、完整seed、两次CAS读回及每轮单派发；原 count/ordinals/seed 实测按 S1/S2，缺项不以已有 PASS 代签。 |

**数量与执行口径**：从 cl5-delta 精确去重 36=17H+18C+1P；计划为 30 入口义务=17H+12C+1 共用正链，另 6 组件义务（字段断言不减）。只有同阶段同消费者、相同真实拒因/副作用且组件独有断言全部实证，才能少跑这 6 次完整入口；缺项每项回到原入口，故实际节省现为 0，入口上界仍可回到 36。三份早拒 PASS 若最终接线未触其调用/事实/副作用路径且有差量证据，可复用，届时待 fresh 入口义务 27＋组件6；否则每失效一项加回1。这是义务数，不是声称实际进程启动数或耗时；两诊断/两验证就是清单内的四项，成功回执可直接入账，不再为汇报重复跑。

**等强条件与未覆盖**：组件用同一合法 public-origin 的真实输入和原阶段消费者，成功对照后仅改目标字段；输出原拒因、原测量、到达阶段与seed/baseline/签名/POST/预占事实，和同阶段 identity 入口副作用断言逐列对照。原 C :541–561 保精确细因、已完成receipts数量/operation序、calls、activation/guard是否改变、未写失败槽reconciliation/seed文件、真实零sign/POST/reserve；seed拒绝前已有rotate/arm/seed调用，不写成零发布/CAS。若组件无法观察某列且入口代表不等强，该项保 OPEN/恢复入口，不为满足计划数量弱化。原 H tuple 中冷读数/发布/CAS尝试/真实delete及最终guard状态、错误、证据文件/child均逐项保留；已发布不写成未发布。

**结余不偷换**：#5004 的 3 PASS/4 FAIL 只属当时同源，6 组件全部未证；旧归档/旧reader/打印器不支持现行成功路径，其历史材料不删。606 只是 CL5 原完整 node 索引，旧 PASS 提升0；除本36之外的义务不因此消失。开发只核最终候选具体受影响的 CL5 差量，以同消费者/阶段/断言/输入与源码调用闭包给复用依据；变更输入身份不自动等于606全重跑，也不能自动继承。完整seed其余反控、G0–G7其它未闭项、M2/CL5及原独验仍按现成ledger保留 OPEN/PARTIAL，不新增指标。已闭 Unknown、28/9不作进度重跑，除非具体调用/断言变化使旧证据不适用；Unknown完整finish允许权威核实后释放，不能据此改成正常前驱。

<a id="r27-unknown-takeover"></a>
## R27：重复UNKNOWN事件及直接续跑

<a id="r27-planned-expiry"></a>
### R27 计划到期 N：两个判定时点

**截止时点**：本窗已通过原批准及 seed；使用该窗冻结的身份、起点、绝对期限及对应单调时钟截止值。UTC 或 elapsed 任一达到原截止即禁止新通过，仅容普通末检本步残余；不能等第二个时钟、下一 tick 或收尾成功才关发送门。只有在首次停新增时由原生核实为计划到期才留作正常候选；提前 D、时钟失败/矛盾、未知来源、手动停止、保护停均不得在稍后跨过期限时补证。先前故障、到期同时或随后至封存前的故障具有否决权。停止本身不宣告无需接管。

**封存时点**：下列各行必须同时成立。缺项、超时、冲突或不确定即保留接管/不完整；没有可信 FINAL 或未耐久落盘也不是 N。保持原字段及拒因，不新设批准、终态枚举或 reader 例外。

| 必需事实 | 核清条件（不能用摘要、单一余额或退出码代替） |
|---|---|
| 停止来源与收尾 | 本窗原计划到期是唯一可免责的停因；原 cleanup 成功，必要 tail 成功，无 timeout、父失联、控制/读写失败、强制结束或风险锁。只观察已存在的义务，绝不重新开放发送。 |
| 风险与执行 | 原账本和本窗账户基线存在；逐 attempt 身份、执行水位及终结可证，无未知/未决单、挂单、未解释持仓或资金占用；风险敞口可算且剩余成本与预占为零，`unresolved=[]`、`reserved="0"`、`loss_latched=false`。空本地集合不能代替权威读取。 |
| 账务与现金 | 原末次对账完整、身份一致、读数在原双钟新鲜度及世代范围，账本与账户一致；估值 `COMPLETE/NONE` 且现金单独完整。已结持仓只按原严格零赔或已核实到账的 claim 处理，待付权益不是现金，无未结清或解释不明差额。 |
| 审计与资格 | 原流连续、接受且耐久；FINAL 原生 `stop_reason=DEADLINE`、execution/cash/audit 均 complete 且 `takeover_required=false`；ended 与 FINAL、末次对账及 exit-facts 一致，子/launcher exit 0、无 signal/forced/incomplete。必须由原严格判定得到 `HEALTHY`→`NORMAL_COMPLETE`，不能由调用者指定。 |

**离线验收**（按证据适用性补差量）：在冻结截止前、恰到截止和之后观测新增预占/签名/POST 增量，末检恰到或晚于截止均为零，另计此前通过后被抢占的本步残余和原在途；真到期且全清的原生完整 finish 经原 writer、supervisor、collector 和严格 reader 得 N。由真实 `launch.main` 各带新批准依次产生普通 E、N2、N3，逐窗查直接绑定、20%/实测 K0、预算/期限、双冷读、写前复核、R27.4f S1/S2 完整 seed（E 按发送前止点）及单 dispatch。无新批准、重放旧批准或已有接管标记的历史不能启动，不得创建新 run/attempt 或先读账户。先验明合法起点，再在同一普通 E 独立副本做[九项反控](#r27-direct-only)；G0–G7、M2 与 CL5 独立义务不减。

分别注入提前 Deadline 后才到期、无 stop 的 finish、未知订单、待付现金、损失锁、到期前后反序的父失联/通道错误，以及 cleanup/tail 超时或输出失败。逐例记录实际到达的层级：原生无健康终态，或严格消费拒绝；不是把所有故障都要求为同一个 reason。保留 0942、232827、run4554 原拒及 run4554 九项未达合法起点的记录；起点失败时下游写 `NOT_PROVEN` / 未运行，不能计作早拒通过。

<a id="r27-direct-only"></a>
### R27 直接续跑：现行准入和验收

`launch.main → _main` 以锁内实际 guard 及 activation 原字节确定唯一直接前驱；在第一次 `reconcile_account`、首读配置写入及本次 launch-attempt 创建之前，核本次批准材料的旧五元组、账户、部署、时效、来源和有序声明；冻结本次 INTENT、新 run/window/auth/attempt 与完整候选。原严格资格返回的前驱五元组、来源和 orders 必须与本次绑定一致（资格源与批准源各验自己的集合，共有路径不得异 SHA）。普通续跑只认原普通发送前 `PRE_NATIVE_CONTROL_CHANNEL_EXIT` 或完整 `NORMAL_COMPLETE`；不接受其它成功对象、空来源、未知或冲突。不用 ended 标签选路，不以 FINAL 或调用参数倒证批准。二次读、每道写前及 seed 仍各守原门。R28 专项须在首检前独立选定；首检失败不试人工、不重试；晚期漂移按实际阶段停止，不回滚或假报此前零写。

**九项必需的原入口反控。** 同一未经变异的普通 E 必须能续跑。每个 case 独立隔离，保存 `main` 的实际公开 reason、原生 exit=1 和触发的谓词，不以“任意异常”签收。公开状态为 `REFUSED_NO_RETRY` 或原错误映射的 `STOPPED_NO_RETRY`。每行都要求新账户冷读 **0**（计到调用，不只数成功回执）、activation 发布/轮换 CAS 尝试/controller/child **各 0**，原 guard 与 activation bytes 不变，**新 run、launch-attempt 均不存在**。锁内 guard 读取不是账户冷读；已有输入目录中的 S3 不是新 attempt。

| run4551 参数 | 必须拒绝的事实 |
|---|---|
| `source` | 普通 ELF 真实 `.d` 中 `src/main.rs` 实测摘要与认证 manifest/因果来源不一致 |
| `truncated` | `run-log.txt` 比严格 E 原流少末字节 |
| `extra_log` | 原日志尾多出字节，不能只比较前缀 |
| `signal` | `child_signal=15` 不是该 E 的无信号退出 |
| `forced` | `forced_cleanup=true` 不是该 E 的正常采集结束 |
| `symlink` | 原日志路径为符号链接，即使目标字节正确也拒绝 |
| `hardlink` | 日志 fd 的 `st_nlink!=1`，即使路径和摘要符合也拒绝 |
| `dispatch-extra` | 存档 controller argv 多一对参数，不等于从原材料重建的完整向量 |
| `dispatch-duplicate` | 重复标量 `--run-id`，值相同也不是同一原向量 |

**旧条款 → 当前验收口径**（约束以下 R27.3–5、Design D3–D7 以及引用的 R26 条款；原条款留作旧版本证据）。

| 旧条款 / 正控 | 现行入口或组件要求 |
|---|---|
| RR26-04/09/13/14；`test_rr26_manual_0942_shape_original_consumers` 的 ARMED、diagnostic-HOLD、takeover-required；`test_rr26_manual_two_successors_same_code` | 0942 缺严格证据时，三个标签及旧双后继的第一跳一律在原入口首读前拒绝，无第二跳。保留旧结果；新批准、新 K0、只认直接前驱、防祖先/FINAL 重放及两轮各一次 dispatch 在合法 E→N2→N3 上另证。 |
| RR27-07/08，D6.1–2 原 232827 OUTPUT_INVALID、87 accepted、事故单 hash、零成交/全成交/可证部分成交 → I/F3/P1/A4/seed 及 B→后继 | 归档及完整 S3 即使原样正确也不能使故障前驱可启动；无 R28 专项资格仍为原入口负控，首读前拒绝。不得再要求该入口成功提取 I、出三槽回执、生成 A4、派发或由其生成后继。旧的逐订单核清、来源识别、稳定摘要及格式兼容只在真实消费者分项验证；不得冒充恢复。 |
| RR27-09/10/11/12、CL2：错祖先/绑定/声明/源/时效/锁，保护与各写前漂移；旧事故 fixture 原可达 verify、activation、rotate、dispatch、seed | 入口仍测归档拒绝及原早期绑定反控；因资格门先拒的 late 参数不能计为覆盖后段。将通用漂移、机器保护、晚拒副作用及完整 seed 的测试前提换成合法 E/N，核实际触发目标；仅依赖事故 I/S/R 的字段/原子清理/跨语言检查归组件。旧 L1 派生 A4-E 的启动方法退役；不得让拒绝的祖先成功以制造正控。 |
| RR27-01..06、L2、CL3 | UNKNOWN/保留 reserve/无二次 POST 的原 producer→store 证据不变。L2 多未决、一项 Unknown 全拒、原子性、摘要与 seed 消费止点，以及 retry 选项仍按原消费者验，不证明入口、来源权限、CAS、dispatch 或完整 seed。 |
| CL1 的 G0–G7 / ordinary | G0 原入口正链；G1/G2 早拒，G3/G4 合法前驱上的两冷槽及现金/历史漂移，G5 写前及故障实际止点，G7 原入口跨窗拒绝均保留。G6 原纯函数、G7 额外 known_window、B 共用双读段和 ordinary 制品验证分别属组件；G6 对应的当前 dispatch 等语义仍需入口反控。原逐参数映射不减。 |
| CL4/M2：正常 origin→cash-target；`history_for_window` 合法 CASH_PENDING、S/A 合并及三混故障 | 保留合法 N 启动目标、原两发送到唯一 FINAL/ACK、原估值与未付现金分域。`history_for_window` 的正确 D 不授权以该 CASH_PENDING 为前驱再启动：另在原入口早拒。保留 S 前缀、D 恰 4、独立合法 S/A 交叠和重复 ACCEPTED 保序不多计、非法重复 seed/缺多声明/错身份拒绝及旧合法估值分支；收款未证、外来/未结义务不当现金。 |
| CL5/6：manual269、旧事故正控、工程完成条件 | 按完整 nodeid、候选、输入、依赖、消费者及阶段区分历史不再支持、现行入口、组件及未测。不得批量 skip/补绿或将各轮相加为一次全绿。受影响项 fresh，原独立 Validate 保留；历史失败/局部通过及生产 HOLD 不变。 |

### R27.1 适用、来源与不可外推事实

本节原来源为T1 RFC V1.50；原T1.x派生自[RFC V1.52 R27.3a](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r27-unknown-takeover)，只补B的旧约束→当前native核验→写前绑定及兼容，不改A事件wire或重做A设计，不新增恢复平台、CLI、DB或事故资格。恢复专用请求/结果的必要严格表示差量见R27.3d，并非全链换代。原T1.x时Design V1.60未同步合同；修前Design V1.63已冻结精确键/版本/接缝及Pascal批准的L1/L2测试边界并获run4500静态Gate。Design V1.64的R27.4a范围已获t_48e8d374/run4513静态Gate；当前Design V1.75承接R27.4c已批公开单条断言例外、双ordinary fresh实例及原A/B/C分层，文档同步不代表动态通过；V1.67/D5.4已获旧Gate、hook/v3已落盘只读，新候选仍须独立静态Gate和主控签收后续原Implement，不以旧Gate当当前delta或业务通过。R25/R26现行资金、人工/3与严格N/E分域、完整声明、锁/屏障/CAS、双读/FINAL/seed/发送许可全部保留，旧/2与legacy不随之放宽。

事实来源：[事故报告及原件索引](../../../data/reports/2026-12-08-btc5m-controlled-paper/live-stop-232827.md)、[固定源码离线重放](../../../data/reports/2026-12-08-btc5m-controlled-paper/evidence/btc5m-live-20261208-232827-takeover/offline-stop-replay.json)、[run源码SHA复核](../../../data/reports/2026-12-08-btc5m-controlled-paper/evidence/232827-root-cause-reviewed-source-pins.json)和[旧保护拒绝](../../../data/reports/2026-12-08-btc5m-controlled-paper/evidence/predecessor-gate-check-20261208T223248574145Z.json)。ROOT HEAD=`0be0ff62b303b5b7884e0d10139cc0d1fb379b3d`、BOT HEAD=`1dc3383c48d718dceb300f433abd8fea7c321970`；定向producer/consumer相对`618b99d74540dc2f4f219eb58137d055c4f8d701`无差分。静态源码现有能力不等于本轮实测通过。

| 范围 | 冻结事实 / 状态 |
|---|---|
| 旧流 | run=`btc5m-live-20261208-232827`，accepted=87；seq88 schema PASS、relations REFUSED/OUTPUT_INVALID；三complete=false、takeover_required=true、final_accounting=null。旧原件不补帧、不改ended、不造FINAL |
| 已知风险 | attempt3/hash=`0x45c5c72b98369eed7e392d60a99ff5685b04eab5d13c825038cb187d3bf20ddf`；reserve=`998300000000000000` atoms=0.9983 USDT，不是亏损/已成交。旧attempt1/2为NOT_SUBMITTED/CLOSED，不代替attempt3闭合 |
| 证据局限 | stop-output公开token已脱敏，replay从同attempt/hash已接受seq87恢复唯一公开值。只证明固定输入下同一拒绝，不是原始未脱敏流封存、完整审计或机器当前终态；新正控必须用原producer完整新流 |
| 外部问题 | POST /orders实际HTTP403 jurisdiction；认证GET 200不证明POST scope/JWT/交易资格；历史实际出口未证。不得认定缺key，不切proxy/VPN/账户/key/endpoint规避，不用再次下单测403 |
| 当前未知 | 停后订单接受/成交/晚到执行、现金/持仓/挂单/盈亏、当前guard/资格均未由本T1查询；最后完整对账早于跨发送边界，不能推零成交/空仓/账户安全 |

假设仅为所引原件/源码pin与本卡输入适用；独立Gate须核最终文档身份。A事件防复发、B当前旧风险承接、C发布/启动各有单独结论，任一通过不自动推导其余通过。

### R27.2 A：只放行一个严格的UNKNOWN诊断观测对

**决策与接口不变。** 当前Rust `LiveCandidateGuard::with_send_permit`投影首次SEND_PERMIT，POST失败后`emit_order_result`经`prepare_order`再投影实际handle；`LiveRelations._apply`当前只允许MAY_HAVE_SUBMITTED→SUBMITTED/CLOSED。保留producer两条不同诊断和既有一次性发送许可；不按phase丢弃POST诊断、不增加producer缓存、不直接给transitions加无条件自循环。仅consumer增加下列合取，仍经`validate_live_event`、`LiveRelations.stage`、原store耐久读回提交及supervisor/reader，不允许test-only替代关系层。

| 条件 | 精确谓词 / 拒绝边界 |
|---|---|
| 顺序与资格 | 前一条该attempt的order已接受且为MAY_HAVE_SUBMITTED/UNKNOWN、reason=NONE、diagnostic.stage=SEND_PERMIT/detail=NONE；已由原PREPARED耐久ACK及FINAL_SEND eligible链建立资格。后条为MAY_HAVE_SUBMITTED/UNKNOWN、reason=FACT_INCOMPLETE、stage=POST/detail=SUBMISSION_UNKNOWN。每attempt只允许这一对一次；第三次同phase、反序、无diagnostic或任意其它stage/detail均不获此例外 |
| 身份绑定 | envelope run_id/risk_window_id/market_id/token及payload candidate_id/attempt_id/signed_hash完全相同；hash非空，venue_order_id两条均null。旧hash不能绑定第二attempt，不能换market/token/account/路由。账户/chain/side沿原冻结context及candidate/签名约束核验，不凭事件缺失字段假造绑定 |
| 经济绑定 | request_gross_atoms/max_cash_atoms/min_net_shares_atoms/expires_at/removal_locked_until完全相同；保留原bound、reservation worst上界和ACK检查。相同phase不能补缺失约束、改1 atom、延长expiry或解除removal lock |
| 单调与无副作用 | 两条accounting对象逐字段相同（含mark_time、status、reserved及null未知），既有attempt remaining、execution/applied/watermark不变，send_observed保持true，phase/submission不降级。仅诊断观测与seq前进；不再次ACK/签名/POST/reserve/release，不创造execution/现金/PnL/完整性 |
| 时钟与流 | 原schema/大小/严格JSON、seq连续、run/window、非FINAL门不变；后条event_time/diagnostic.checked_at及checked_elapsed_ms不早于前条，tick_started_elapsed_ms相同，其余age字段仍经原schema核验，不自行推新时钟含义。按该attempt最近order比，不要求两帧在全流紧邻，但期间不得有execution、reserve/release、stop/latch或账务变更 |
| stop优先 | 只有未stop、未loss_latched、未FINAL且尚未观察该attempt execution时可接第二条。stop后UNKNOWN同态帧仍拒绝；已有用于清算/终态的合法execution/FINAL路径保持原规则，不以本节阻断原有尾查。拒绝必须原子：无staged index提交、无事件耐久append或经济变化 |

**可观察结果：** 合法第二条被保存为新增诊断，非“重复经济操作”；UNKNOWN不因HTTP403/timeout改为NOT_SUBMITTED/REJECTED_FINAL、本运行未知时reserve不释放；已结束事故的历史预占按 R28.3 处置。真实producer随后按原有界停止/尾查路径返回，supervisor不能因该合法帧误报OUTPUT_INVALID；如仍无机器终态，ended必须保持相应complete=false、takeover_required=true、final_accounting不得伪造。非本观测对继续走原关系校验，字段/绑定冲突仍为原失败码。本条不授予未知订单重发或运行继续新增风险。

### R27.3 B：原人工/3路径的最小机器证据

适用域：本节至 R27.4 的故障接管顺序是旧合同，不自行开放入口。R28.1 单独判资格；R27.3a–e 中对每项构造、前后读、存在订单终态和相应摘要的要求只用于 R28 的 T。H、A 分别按 R28.2、R28.3 取证并按 R28.4 交接，不执行原逐单证明或伪造其结果；共同的来源、旧风险约束、原子性、保护与逐道副作用限制继续适用。

当前`btc5m_launch.py::_read_predecessor_protection`独立读取直接前驱五原件，`OUTPUT_INVALID`不在允许reason内，保存实测为RESTART_OCCUPANCY_UNKNOWN；`_read_startup_safety`/`_recheck_manual_inputs`及native双读/seed已有，但不能越过此停点。R27不把OUTPUT_INVALID加进allowlist，不改S3布尔事实源；只允许**已识别同形事件缺陷的原人工/3受限分支先做锁内只读核清，仍无production activation/guard轮换/dispatch或发送资格**。读取产生的本地证据与attempt时点见R27.3e，不泛称全阶段零写。其它OUTPUT_INVALID、未决身份或真正硬停保持原拒绝。

**同形识别的必要合取：** 直接前驱身份/原件摘要及事故producer/consumer来源可核；旧ended/stop-output均归因OUTPUT_INVALID；保存前缀按其schema/原关系完整接受且无其它损坏，最后已接受order与紧接被拒seq的stop-output仅构成R27.2全部谓词的SEND_PERMIT→POST对，而非任意Unknown或任意OUTPUT_INVALID。仅允许上述已记录的唯一公开token从同attempt/hash末条恢复作诊断比较，任何其它缺字段/恢复/冲突均拒绝，不拼改原件或将恢复帧写入事件索引。若当前投影不能完成该合取，列为B识别能力缺口并HOLD，不以人工勾选或schema PASS顶替。该分类只证明可只读取证，不证明完整审计、订单闭合或账户安全；具体原字段消费接缝由T2核定，不硬编码232827/run号或87/88。

| 最小证据 | 来源及必须成立的内容 |
|---|---|
| 有限旧风险清单 | 原started/public/context/ended/events五原件及本次stop-output，保持owner/regular/no-symlink/size/不可变快照和原总预算；直接前驱run/window/authorization/candidate/deployment/account、accepted seq87/hash及约束绑定，声明包含所有已知未决hash，不能只挑有利一单。stop-output只作同形诊断因果佐证，脱敏恢复局限显式保留，不能充当已接受第88帧或终态 |
| 真实保护反证 | 原件扫描和当前机器事实独立于S3；LOSS_LATCH、CONFLICT/FACT_CONFLICT、账差、外来/其它未决风险一票拒绝。严格项须下行机器终态；专项按 R28 核机器事实及一次确认中的已知操作声明与有限风险承接，保留 A 的 UNKNOWN，不能用人工false消去 |
| 精确订单终态 | 原native `startup_history::reconcile_account_history`对完整声明中的精确hash（R28 专项仅限原严格分区）构造BoundOrder并调用`read_order_execution_observed`；既有hash/账户/market/token/side/amount/expiry校验保留，新增与旧accepted约束的比较见R27.3a–b。前后累计Q与全分页matches、现金/费用/份额逐atoms相符，原固定块settled/closed、Closure::Final及CheckTriple完整，不接受空列表或read exit0代替 |
| 当前义务与现金 | 原账户快照对挂单/在途、持仓、待取消/claim/现金义务完整解释；必要事实不明或有待履行义务不准入，专项原生不可见资金风险和历史迟到仅按 R28.3。已结算零兑付/已兑付历史只按既有Current规则证明可退休。当前collateral/gas、K0/B/亏损率与完整声明经原双读/FINAL/seed，现金差1 atom、尾读漂移、未说明资金变化均原门拒绝 |
| 本次承接绑定 | 既有S3/F2/A3/Q1来源/有效期/操作者有限确认、此次新身份与attempt、首读/次读/seed、原activation/guard快照和CAS一致；记录此次机器观察时间/来源和原件摘要。原人工确认仅补历史归属/承接；专项增量见 R28.3–4，不决定成交、入账现金或机器安全 |

**仅原严格 not-found 分支，不是 H/A 前置。** 原reader从`GET /orders/{hash}`获得合约订单后建BoundOrder，再按原前后读/全分页/固定块判定终态；目前所读路径没有“订单not-found即未提交”的合法分支。若403订单未建档或接口不可读，**HOLD / 能力缺口**：最小所缺是能在同账户/原hash/签名约束下权威证明不再可成交、无晚到执行且所有经济义务已结清的事实来源及原reader可消费映射，不是全链扫描或新凭证系统。本T1不宣称已存在该能力、不新增未证NOT_SUBMITTED规则；Design不能把未证分支包装为仅补测试。缺此证只阻塞该not-found B分支及依赖它的生产准入，不反复冻结R27.3a–e已明确的存在订单正路径合同，也不妨碍A离线防复发修复。

### R27.3a 必要输入：旧已接受约束，不是重建完整签名订单

下表路径均相对BOT；existing只表示已静态核到，R27业务均unverified。旧约束来源为完整关系接受的PREPARED及SEND_PERMIT，不从被拒POST帧、当前REST值或人工新表倒填。同hash的旧字段必须前后一致；账务水位/已知执行也冻结。本受核controlled BUY的G/C/M/expiry应有原非空合法值，缺失HOLD；metadata原允许的removal null另见表。恢复范围是由原前缀得到的**全部已知未决hash集合**，须非空、无重复、恰被恢复输入覆盖，且为完整declared_orders的子集；声明其余hash仍走原完整历史核验。遗漏一单、凭空添加风险绑定、删声明、错attempt或重用hash均拒绝。该集合不是新增容量来源，仍服从原D、来源/字节/页数/时间上限。

| 必要事实 / 原符号来源 | 可精确核与只能按原约束核的区别 | 实际消费点 / 拒绝条件 / 分类 |
|---|---|---|
| 前驱与来源：`_read_predecessor_protection`五原件、stop-output、旧activation/guard；`LiveRelations.stage/_apply`接受前缀 | run/window/authorization/candidate/deployment/accepted seq、原件字节SHA、attempt/hash精确绑定；同形识别不等于终态 | launcher首检/各写前复核；native恢复输入绑定同前驱、新run/attempt/candidate及完整声明。错来源/漂移/其它OUTPUT_INVALID拒绝；保护读取existing，恢复提取/输入delta |
| hash/market/token：原order envelope及payload `signed_hash`、`candidate_id/attempt_id`；`live_events::prepare_order`与`live_control::with_send_permit` | 这些原字段逐项精确相等；condition/market pair/route只在原冻结context/公开候选或官方market及部署绑定可证时比较，事件无condition字段不能假称有 | `startup_history`构建BoundOrder时核旧输入；原`fills.rs::BoundOrder::validate:979–1020`继续核REST前后。错hash/market/token/可证route/condition拒绝；已有核验+旧输入比较delta |
| account/chain/side：原started/context账户、asset/deployment、受核producer `LiveCandidateGuard::check_locked`（`live_control.rs:658–678`） | account/chain精确同冻结身份；受控proven BUY的side来源为原producer约束，不是order wire含side。REST maker/signer沿现有trading_address检查，另核context signer身份；不发明wire的account/chain/side/签名字节 | 原native identity/Current `check_identity`及旧绑定比较；旧producer不支持该推导、来源不符或身份变化拒绝。现有hash校验不是“不验证身份”；恢复来源绑定delta |
| 数量现金：order `request_gross_atoms/max_cash_atoms`；`controlled::prove_buy_bound/to_venue_bound` | 受核controlled BUY的G=request_gross等于原signed taker数量，C=max_cash等于其signed maker现金（share-fee BUY原`controlled_buy_max_cash`恒等）；不是其它side的通用映射。REST requested/maker须等于G/C，当前累计Q只须0≤Q≤G；实际gross_cash/fee/net_cash必须已知、逐atoms核且不得越原C现金上界 | 原startup边界对BoundOrder和ExecutionSnapshot核，不改共享成交算法。错1 atom、缺值/溢出/超界拒绝；非本原producer语义不推导；旧约束输入/比较delta |
| 净份额：order `min_net_shares_atoms`，原`minimum_net_shares`/`prove_buy_bound` | M是原全量G的净份额下限，不是实际成交量，也不含可唯一反解的签名费率。保留原费用/份额规则，不能要求零成交或部分成交也收到全量M，不能把净份额一律等于M；全成交Q=G须net_inventory≥M。部分成交只在原已证对应数量/费用约束足够时判定，不从当前market费率补写旧feeRateBps | native核旧M与实际累计Q/已证费用及net_inventory；原约束不能支持所需判定则该分支HOLD，不改通用终态。至少真实存在订单的零成交闭合（Q/现金/费用/净份额均0）和全量闭合可按原事实执行正控；并非本事故已满足。约束核验delta |
| expiry/removal：order `expires_at/removal_locked_until`，原bound expiration及metadata | expires_at非空则按原UTC/秒精度精确核REST expiration，不延长/以已过期代闭合；removal是可空的场馆移除锁事实，不是signed salt/nonce。原SEND_PERMIT为null就保留null，不能补成0、expired或“无义务”；若旧已知非空，须由原可核metadata/终态证据核其无冲突及无待履行义务，缺证HOLD | startup限定比较及原closure；removal null不阻止有充分终态证明的存在订单，但不提供独立闭合能力。既有expiry核验+旧值绑定delta，不能核的非空metadata是局部分支能力缺口 |
| 当前执行：`history_execution::read_order_execution_observed`、`CheckTriple`、`HistoryRead{totals,legs}` | 前后Q、全分页、固定块回执settled/closed及已知gross_cash/collateral_fee/share_fee/net_cash/net_inventory真实核；EconomicLeg仍保留，不声称所有事实消失。当前REST重建bound的自洽不等于已核旧风险约束 | 原startup/Current资格边界；缓存命中也必须证明同一旧约束已核，不可只凭history_proven的token/side/net_inventory跳过。算法existing/unverified，恢复绑定/缓存隔离delta |

未记录的salt/nonce/完整签名字节/签名feeRateBps不列为已有输入，也不以人工申报补足。hash仍是原身份锚，旧风险约束仍须机器显式比较，两者不互相替代。更细原签名字段只有原不可变来源确实存在且原合同需要时才消费，不把完整签名订单重建变成正常路径新前置。

### R27.3b native判定：原终态算法之上的有限恢复断言

仅对R27.3同形分类且原人工/3共同首检成立的请求，在原startup/Current边界执行：核输入真实来源及集合完整性→对每hash复用原BoundOrder/`read_order_execution_observed`→R27.3a旧精确值/边界比较→`CheckTriple::complete`→原账户完整历史/持仓/挂单、无未决/待取消/待claim/现金义务及Current退休规则。任何一步不成立不发恢复成功结果；不能先发“核验中/部分成功”供写端消费。旧前缀若已有已知累计执行水位，当前终态不得低于该水位，已知费用/现金腿必须能由原完整记录逐atoms解释；Unknown仍是未知，不补0。零成交也必须有存在订单及原FINAL/settled/closed证明；不将“没查到”转成零成交。一个hash闭合不能覆盖另一个Unknown。

共享`fills/history_execution.rs`同时用于live/history，本轮优先不修改其判定语义；不得为恢复把Unproven、未完整页或无权威闭合提升FINAL。原BoundOrder验证及market/receipt的身份检查继续；新增只是旧输入比较与在startup限定范围形成结果。OBSERVE/FINAL/seed必须各在原冷读范围重新核验，不能把旧进程cache、人工结果或首槽复制当独立读取。成功的必要内容是全部旧风险约束已核、原精确hash终态已证、当前账户义务合格及同一次业务范围绑定，而不是某个check=true来自输入。

### R27.3c 最小成功绑定与摘要覆盖（不是全snapshot传输合同）

**内部核清与外部传输分开。** native内部须对每hash保有可用于比较及摘要的实际bound/终态/经济事实；向launcher/FINAL/seed交接可以只有严格版本化结果、被核输入摘要及已证业务事实摘要，无需每层重复完整ExecutionSnapshot、matches/回执。摘要只能在R27.3b全部完成后由机器产生；人工bool、人工预填摘要、只hash声明/source list、旧Q1摘要均不能替代。

摘要沿原canonical LF与SHA-256语义：严格JSON、UTF-8规范序列化加单个LF、atoms保留原十进制字符串及null/布尔类型，不容重复键/额外键或非规范别名。T2须冻结新域的精确canonical对象、顺序和读写端测试，不能把原public_config/candidate/guard摘要（其既有不含LF规则）改义；旧candidate唯一为SHA256(canonical_no_LF({candidate_identity,public_config_identity}))，旧guard同无LF，新I/S/E/R的H(X)只对规范对象加一个LF再hash一次，raw文件SHA保持原bytes。双域跨语言向量覆盖Unicode/非BMP转义、null/布尔/atoms及重复键/NaN/双LF/重复hash拒绝；新业务域需包含其版本以免跨域误认。

1. **被核输入域**至少覆盖：严格表示/判定语义版本、旧直接前驱及原件/来源SHA、接受边界与全部未决hash→attempt/旧身份/经济约束的确定映射、冻结context身份/部署、完整声明exact顺序及本次新run/window/authorization/attempt/candidate、有限人工确认/S3来源与有效期。输入字节必须由native实际取得并验证同摘要；仅带无法读取的路径/hash即缺输入。可复用原S3来源/哈希，不要求另建材料平台或重复所有旧原件。
2. **已证业务事实域**至少覆盖每hash实际核到的身份/BoundOrder精确值、旧约束比较所用值、最终Q/前后Q及accounting覆盖、pages_complete/accounting_complete/Closure::Final、已知现金/费用/净份额atoms、终态与义务核验结果，以及原Current账户事实/Q1摘要。事实必须源于此次机器读取，不允许只hash一串“全通过”。所有hash集合与输入exact一致，缺一/多一/重复拒绝；规范化排序不得掩盖重复或改变声明exact顺序。可用一个有界聚合摘要承诺这些规范化事实，外传明细不是门禁。
3. **观测证据与稳定业务值分域。** 首/次/seed各自真实块、观察时间、来源及读代数沿原projection/证据文件SHA保留并绑定相应结果；不得伪造成三槽相同。双槽/seed应相等的是同输入和稳定业务事实摘要（含同一最终Q/经济结论/Q1），不是含fresh时间的整个文件SHA。若把块/时间纳入额外观测摘要，不能拿它直接作跨槽全等；既有时限/新鲜度/固定块区间检查原样保留，不能为凑全等冻结旧时间。
4. **传递闭合。** 恢复结果须绑定同输入域、业务事实域、原Q1及所在观测回执；首读结果沿首读文件SHA/attempt的verified_evidence_sha256及唯一FINAL批准绑定。次槽/seed实际复核同恢复输入及预期业务事实，不仅回显首槽SHA；Python完整verify后才可比较、物化或进入后续门。读端不能把无恢复结果的旧聚合成功误当新恢复成功，写端不能只消费人工safe或裸read exit0。
5. **上限不扩。** 使用原单份/合计来源、frame/公配/Current facts、页数/声明容量及时间预算；新有界结果若装不下即原资源拒绝，不提高上限、不截断未决集合/摘要域、不另开无界侧车。原本地证据足够保存实际观测事实即可，不要求旧事件补帧、旧FINAL重算或全层存相同快照。

### R27.3d 最小表示与旧/新端兼容（T2冻结布局，不预设全链版本）

静态依据：Rust `observation.rs::from_frame:41–45`限定kind/intent_sha256/safety_facts_sha256/safety_facts/binding五键；`manual_restart_1d6a/current_takeover.rs::bind`严格S3及binding；`btc5m_startup_equity.py::_keys/_validate_current_facts/_verify_current_preparation:430–491`严格Q1与preparation；A3来自BASE/CURRENT_NEW_KEYS严格集合。`btc5m_reconcile.rs::project:468–542`及`runtime_claims/current_takeover.rs:77–98`只投影原聚合成功，不含旧约束核验保证。故现有摘要仅可复用作链的一部分，**没有恢复专用输入和严格可判的机器结果时不充分**；但不充分不意味着必须逐hash全明细贯穿每层。

本次语义决定为：仅在同形恢复分支加入必要的有界**显式版本化请求、成功结果及FINAL承接表示**，直接消费者共同识别；具体schema名称/版本数字/键布局及哪些已有对象需要新分支交T2冻结。优先原S3来源机制传旧约束，原Q1保持既有字段/业务语义，以恢复结果绑定Q1摘要；不预设S3/F2/A3/Q1及总v2一律升级。若T2证明某严格载体不可避，逐项给最小键差量/版本与直接读写端；不得在原版本加optional键或改Q1既有hash含义，更不能把新增恢复输入当所有人工/3的必需材料。

| 直接边界 / 分类 | 必须的最小承诺 | 兼容/拒绝要求 |
|---|---|---|
| launcher提取→`bind_observation`/native `RestartObservation::from_frame` / delta | 恢复输入实际可达native且绑定旧来源/新尝试；原F2无此输入，需严格可区分恢复请求 | 旧native遇新请求非零拒绝；新请求缺旧输入或少hash拒绝。不准发旧请求然后靠新launcher解释为恢复成功 |
| startup/Current→`capture`/`btc5m_reconcile`→Python `verify_preparation` / delta | 机器完成核清后给R27.3c结果/摘要；保留原Q1核验，优先不改Q1 | 旧消费端拒未知结果形状；新恢复消费端拒旧成功、未核输入/错版本/额外键/错摘要；不得捕获失败改走旧/3或legacy |
| `materialize_final/validate_final`→Rust percent/Current/OpeningCash与seed / delta | 唯一FINAL必须带或严格绑定同一恢复输入和预期业务结果；native seed能实际取得输入并冷核，不只验证launcher签收 | 旧端拒新恢复FINAL；新端明确选择旧合法FINAL时维持原政策，新恢复FINAL缺任何恢复绑定即拒绝。不得无版本给旧A3塞字段 |
| launcher `_restart_fresh/preflight/_recheck_manual_inputs`、`activate/rotate/dispatch`、`btc5m_control.py::parameters`→`btc5m_startup_equity.py::bind_controller`及后继Current历史解码 / 直接消费 | 全路径消费同输入/首读/FINAL/次读/预期结果绑定；后继只承接直接前驱正常记录，不索祖先事故材料 | 若形状/摘要变化触及这些端，只更新必要分支；不能跳过原声明/批准/保护/路径/锁与CAS检查。旧合法历史按原版本只读，旧未知不补绿 |
| 正常新轮、原已支持人工/3、严格N/E、旧/2/legacy / existing | 无R27同形恢复请求时走原显式路由，原支持正例仍可达、原拒绝保持 | 不强索事故专用材料，不把旧拒绝转成新恢复、不因新解析失败自动回退。无完整新请求的OUTPUT_INVALID照旧拒绝 |
| shared history_execution / existing/unverified | 复用原live/history完整核验，恢复比较放startup/Current限定层 | 不扩通用FINAL、not-found或错误降级政策；共享原正反例回归 |
| 制品/pin / 未来直接影响 | native生产输入若实际改变，reader及共享非test live ELF按真实依赖重建/独验，`local_signer.RECONCILE_BINARY/RECONCILE_SHA256`及直接live pin/候选身份同步核定 | A仅consumer/test不预设生产ELF变化；B不能改native却沿旧制品签新保证。本T1.x不构建/不改pin，无全量制品升级授权 |

### R27.3e 原消费时点与可观察副作用

R28 复用下表的时点和副作用上限，不复用 H/A 的逐单断言：首槽只核机器范围，首读通过后、物化前须完成一次确认并另验启动授权，次槽至 seed 按 R28.4 核完整分区与稳定事实。下表“全部hash终态”及下文 not-found 证明仅限原严格读；专项根本不请求 H/A 详情，任何实际必读故障仍拒绝。

| 原边界 / 实际符号 | 写前必须消费的最小断言与绑定 | 此时可能已有 / 失败后禁止 |
|---|---|---|
| 锁内首检 `_main/_read_startup_safety/_read_predecessor_protection` | 同形R27.2全合取、共同材料/候选/前驱、完整未决集合及原件不可变；真实保护优先 | 本地锁元数据可有；本次launch-attempt尚无。反证/分类失败则reader0、attempt0、activation/rotate/dispatch/发送0 |
| 首槽OBSERVE `_prepare_startup_equity/_restart_fresh/verify_preparation` | native实际核R27.3a–b及恢复输入/结果版本、Q1/回执摘要、完整声明和当前义务；首读后重核原件/保护 | 输入takeover目录已有材料；首读config/projection可落本地。失败不物化唯一FINAL、不落新launch-attempt、不activation/rotate/dispatch；并非零文件写 |
| 首读成功 `materialize_final`→attempt→次槽FINAL | 首读已证结果/输入和K0物化唯一批准并绑定verified_evidence；次槽独立核同旧约束/当前终态与业务事实/Q1，原现金及时间检查全留 | FINAL先内存生成，其后attempt-reserved/首读副本/FINAL公配可create-once落盘；次槽失败保留失败attempt，不删记录，不activation/rotate/dispatch |
| activation发布前 `activate` | 双槽恢复结果已完整verify，输入/业务事实/Q1/批准与首读record同源；重核原件/保护、锁、预期旧activation/guard、候选/时效/新鲜度 | 两读及attempt本地证据可有；此处失败activation/rotate/dispatch0。原发布结果不明沿屏障STOP，不回滚掩记录 |
| guard轮换前 `rotate/recheck_written` | 仍核同已验证结果及冻结输入、原件/保护/批准/候选/账户事实的新鲜度与无漂移；预期已发布的新activation及旧guard/CAS范围 | activation可已发布；失败rotate/dispatch0。CAS未知/部分写如实记，不声称此前零写或重试 |
| dispatch前 `dispatch/recheck_written` | 同一锁及已核恢复链仍有效，预期新activation/轮换结果，批准未过期、无新保护/漂移；不增加第三reconcile | activation/guard可已改变；失败dispatch0，保留此前事实。成功才按原方式交同锁给controller |
| native seed/OpeningCash→第一笔FINAL_SEND | 真实Current冷读重核同旧输入/全部hash终态/业务结果及Q1、K0/B/R/模式期限；原context/批准/候选/发送许可门均成立 | dispatch可已1；seed失败不得提交baseline/新增reserve/签名/POST。FINAL_SEND仍原门，不用恢复结果代替发送安全校验、不重发旧Unknown |

上述“账户事实无漂移”消费原两读/seed事实及原写前时效/本地绑定，不要求每个写门新做账户查询；发现新事实/过期/冲突立即原门拒绝，不刷新基准自比。机器结果不能由本地重hash修补，读取与失败attempt证据只用于审计，不授生产写/发送。not-found/403/404、空matches/挂单/仓位、余额或仅expiry全部Unknown/HOLD；外部权威否定来源未建，不添加人工申报余额方案或NOT_SUBMITTED。存在订单合同可实施不表示232827当前可恢复，地区403独立，不换proxy/VPN/key/endpoint/账户规避、不实盘再试。

### R27.4 B/C：旧故障接管顺序（现行 R27 不开放步骤 1–2 的故障首读；直接续跑仍保留各写前门）

1. 原账户独占锁、guard majority读、activation/候选/新身份/批准/路径及独立共同安全检查先行。可识别的同形审计缺陷只授予本次原native双读取证入口；不授N/E、不创建“事故合格”状态，不先清guard、不写保护false。
2. 若因该缺陷不能立即得出occupancy_known_clear，保留待证hash清单与旧OUTPUT_INVALID/三complete=false。仅进入原只读机器链；任何其它真实硬停先拒绝，不为采样吞掉反证。两槽必须对同声明/账户独立取得R27.3全部当前事实，保留原时限/失败/漂移判据。
3. B证据不全、查无订单/权限/网络失败、机器冲突或S3/F2/A3/Q1/恢复专用输入及结果过期/变更，拒绝为原Unknown/事实不足语义；attempt副作用按R27.3e原入口时点保留真实失败记录。每个边界拒绝后禁止该边界及后续写，不把rotate/dispatch前失败说成此前activation必为0，不声称全阶段零写；Design落实逐边界副作用。
4. B两槽/原FINAL、资金物化和批准均成立后，仍在原activation发布、guard CAS轮换和dispatch各写前重核独立保护/原件摘要/锁/批准/候选/账户事实；seed与第一笔FINAL_SEND沿原同源绑定，不清真实LOSS_LATCH，不放松未知POST或现金门。部分写/结果未知沿原屏障停机，不换身份重试。
5. 旧审计缺陷不改名为正常N/E，旧events仍87/OUTPUT_INVALID，新观察只是当前承接证明；直接后继按R26现有记录消费，不递归要求所有祖先取得N/E。新run的PnL从本次实测K0独立起算，旧reserve不能作为新亏损或可用额度抵销。
6. C另需最终候选独立Validate、发布源码/普通ELF/reader pin与候选一致、当前账户合格和Pascal另次明确启动确认。资格与历史实际出口独立待核；官方地区限制未解决即HOLD，不以换出口/身份或真实再下单试探。本卡不发布、不查询、不启动。

### R27.4a 失败原子性及有限release保留合同（历史实施范围；当前完成路径R27.4c）

本节承接RFC R27.4a与Pascal comment4867；源事实为resumed10两`missing_row`整次拒绝却留`history_proven`，以及当前普通ELF产E后被固定旧release拒绝。原RED/native101与旧Gate PASS的修前范围不改，以下为未来实施/独验要求，本卡动态NOT_RUN。

- **原子性后置条件：** 恢复冷槽入口先将传入约束与原F3/A4恢复绑定exact比较，继续核完整D；局部history成功不等于Current/账户槽成功。所有恢复槽Err（含来源复核、chain/余额/解释、资格、后续settlement/stage及取消）退出后，成功receipt/P1和本槽partial `history_proven`/pending cleared history均不得残留，runtime order/baseline不建立；不能只补missing_row早拒就宣称所有晚失败闭合。Design D3b.1在既有允许源码内限定清理owner/生存期，保留全部原五断言与历史正常/R18 cache，不搬join/stage/commit、不改共享history_execution，不清既有已commit正常runtime状态。
- **有限选择：** 前驱started的`candidate_identity.binary_sha256`是查表键，表项同时固定manifest相对路径及其raw SHA；未知/缺失/冲突直接fail-closed，不能从operator/S3/CLI接受路径或摘要。旧binary `660e28a8d3ad83d6dbc60092f96fdf931ad05921f6a4e4a283a736dd936455db`对应旧manifest及`d37bcc7890cf362becd47b45bf11685ce802a3afce96e77a9515b6d0e963ef5d`原登记保留；既有recovery-v2登记原样保留；当前只可追加最终recovery-v3普通live实测SHA，键冲突不得覆盖旧项。launcher与recovery重复消费者均重选/重验同项，不信调用方“已核”bool。
- **原身份/因果不减：** 固定路径、安全stat/owner/nlink、mode=0500、rawSHA、实际depfile全输入/Cargo/producer摘要、child argv/退出回执/stdio/attempt/activation及唯一CONTROL_CHANNEL早退因果继续。重复资格已在原接缝显式复用既有A3/A4严格FINAL/历史record校验（当前recovery:472–477），本阶段仅按最终身份回归，不再修改该算法；不能只加版本集合跳过恢复绑定。合法旧release在原材料/身份前提满足时仍按原分支可达；安装源/producer已漂移、缺材料的旧例仍拒绝，不能因“兼容”删原核验或填造旧材料。N/E、无恢复、人工/3、旧/2/legacy及A4显式直接后继各按原合同，不把新release登记当通用历史成功。
- **闭包：** 当前唯一规划新ELF及真实`.d`目录=`data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/artifacts/recovery-v3/`；manifest=`data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/artifacts-recovery-v3.json`，精确五路径及无环冻结顺序见Design D5.1。原V1.56的recovery-v2仅历史身份，v2/v1、旧manifest/旧`.d`及所有失败证据只读不覆盖；reader/live按最终源码字节真实构建，双pin/source/public-config/attempt/A4一体核，不用旧ELF或测试常量求绿。
- **范围与不豁免：** 原Design D5精确24路径保留历史归属，不重新开放；D5.4五源码/D5.1五制品现已落盘只读，本卡仅三文档；后续最小接缝/测试申请见R27.4c/Design D6.5，不默认代码授权。G3阈值/职责不变，触2401先报具体拆分/范围差异，不削断言挤行。D6.4的RR27-09/11/12与RR26 E→N/后继、L1完整_main负控和同Q1/S漂移raw专项仍必需。

resumed9 Current14/L1九参数与resumed10 L2正控仅逐项适用复用；1013=904 PASS/107 FAIL/2 NOT_RUN为多轮合并账本，不是当前独验。兼容fixture/规范路径前提与C最终闭包仍实质未完成，新release正控不自动消除95项依赖失败。敏感loader唯一FROZEN_NOT_RUN，原legacy `test_m123_rotation_client_explicitly_disables_driver_retries`仍NOT_RUN；原精确必跑条件由R27.4c/Design D6.5.3同生产消费者逐断言替代，retry命题仍必需且未测不通过；已拒动作不重放。文档修订完成≠实现/独验/账户/生产完成；当前原Implement保持triage，Gate保持blocked，待M1/M2闭合后的新候选独立Gate及主控核对；最终Validate保持todo，不替换。

### R27.4b 历史阶段：单次hook与固定recovery-v3的局部执行合同

来源RFC V1.56 R27.4b及Pascal comment4888；只关闭接缝/制品身份A–E设计ledger，不新增公共schema/API/模式。resumed13报告382–419行的19 passed/native0仅3项完整runtime取消/None/committed/scope及16项同叶回归开发自测，桥接`rr27_l2_python_consumers_probe`本轮NOT_EXECUTED，receipt后stage拒绝/取消NOT_COVERED；resumed12 calendar/控制器前提及manual269/native0保留，不重做或改判为独验。

1. **接缝前后置条件。** 只在完整`read_runtime_account_observation(None)`的`closed.is_none()`原stage前执行`cfg(test)`调用；test-only task-local hook取出一次后释放借用/锁，再检查真实history/RECEIPT并注入冲突或暂停。接口返回unit，不能用hook返回Err/Ok替代原stage、资格、capture；未安装hook即无操作。真实history→Current qualify/同步RECEIPT→settlement→stage→guard disarm/后续commit顺序不变；无settlements请求在原`runtime_claims/startup_settlement.rs:543–561`直接返回，无原可控raw await。生产编译不含hook调用/注册/暂停、无新环境开关/运行参数，原错误和清理逻辑不改。Design D5.4给出可实施私有接口、Rust隐私边界内真实冲突构造及零行为差量核对。
2. **精确写范围。** 未来BOT相对5源码路径：`src/service/predict_fun/account/runtime_claims.rs`（仅cfg(test)调用）、`src/service/predict_fun/account/runtime_claims/current_takeover/tests.rs`（hook及新增晚阶段测试）、`tools/predictfun/btc5m_control.py`（live path/SHA常量；LIVE_PATHS仅补`src/service/predict_fun/account/runtime_claims/current_takeover.rs`及同目录`current_takeover/tests.rs`两精确身份项，public_identity算法不改）、`tools/predictfun/local_signer.py`（reader path/SHA常量）、`tools/predictfun/btc5m_pre_send_exit_recovery.py`（仅原双有限映射追加v3实测项）。launcher已有双端selector/认证历史argv路径，无需修改；其它源码/Python测试、Cargo.toml/Cargo.lock/依赖只读。旧24路径、D5.2两测试、D5.3单叶阶段均仅历史归属，不累加；若需第6源码路径停相关分支报具体事实，不借原allowlist扩权。
3. **普通身份闭包。** cfg(test)不排除整文件raw SHA；`runtime_claims.rs`属于双普通v2实际`.d`输入，故未来最终源码必须真实`--locked --offline`构建reader/live、保存真实`.d`并逐项量全输入/Cargo raw SHA。固定五制品路径为原主题`evidence/artifacts/recovery-v3/{btc5m_reconcile,polymarket-toolkits,btc5m_reconcile.d,polymarket-toolkits.d}`及`evidence/artifacts-recovery-v3.json`（Design D5.1完整展开）；不创建/填假SHA，不用lib-test替代，不删depfile项或沿用过时manifest。v2/v1、旧manifest/旧`.d`/失败原件只读；任一v3目标已存在或有限表同binary键需不同manifest即STOP，不覆盖、不自增v4。
4. **无环顺序与适用性。** Rust→普通ELF/真实`.d`→manifest→Python双pin/有限项→source identity→公配/attempt/A4。只实测，不给SHA固定点；Python若真实进入构建depfile则STOP报告依赖，不忽略输入。旧v2及最早旧release登记原值保留，launcher/recovery各自选择同manifest并重验path/mode/owner/nlink/raw SHA/depfile/Cargo/producer/唯一E因果。源或producer漂移仍拒绝，旧合法正控只在原前提齐时成立；旧A4/公配/attempt未自动迁移或认证。

| 映射 | 最小待补 / 复用界限 | 必须观察（未来执行，当前NOT_RUN） |
|---|---|---|
| RR27-11 / late-stage | 同叶新增完整runtime真实receipt后原stage拒绝；不手写stage错误，不换scope掩盖清理 | hook入口见真实RECEIPT、非空proof及完整D generation，原stage/check_history_scope自己拒绝；同一owned未commit scope的proven/pending/receipt清空，capture无P1，无runtime order/baseline；不手动discard求绿 |
| RR27-11 / post-receipt cancel | 同叶新增单次暂停，reached通知后保持future Pending并drop；另有release后成功对照 | 原外层guard Drop清同槽proof/pending/receipt；前次真实pending不可再commit；无P1/order/baseline。原三项receipt前raw-wait/None/committed/other-scope测试保留，不能改名顶替 |
| RR27-12 / non-test与C | 比较修前/修后剔除仅新增cfg(test)调用的源码字节；普通双制品真实构建与depfile核对，lib-test身份分列 | 非test控制流/错误/清理逐字不变不等于raw SHA不变，也不要求新旧ELF SHA相同；v3双pin、source、候选、公配/attempt/A4全等式及两端有限release实证 |
| RR27及受影响RR26 | 同叶完整selector与专用桥接harness分列；原E→N/直接后继、A3/A4兼容及拒绝按最终身份复核 | 记录--list命中、完整nodeid/argv/cwd/native exit/候选；不把旧v2 PASS或resumed12/13合并成新候选一次全绿，不借此重写Python测试 |

本卡仅三文档/静态检查，HOOK_DOCS_READY_FOR_INDEPENDENT_GATE；fresh独立静态Gate与主控签收后沿原Implement续接，不建卡/解锁、不替换最终Validate。旧R3两个严格身份正控FAIL、run018四参数缺无认证且绑定原run完整声明、敏感loader FROZEN_NOT_RUN及`test_m123_rotation_client_explicitly_disables_driver_retries`必需NOT_RUN、当前旧A4/公配/attempt/历史适用性及最终独立Validate仍开放；必需未齐原Implement不能complete。L1/L2/来源/写前CAS/dispatch/完整seed不能交叉外推。20%/K0/预算/期限/锁/majority/CAS、账户NOT_ESTABLISHED、生产NOT_AUTHORIZED/HOLD及not-found/403/历史出口/另次启动授权不变。

### R27.4c 当前完成义务、等强度覆盖及三类结论

版本记录：本V1.64配RFC V1.63/Design V1.75，以RFC V1.62/SPEC V1.63/Design V1.74为本轮基线，仅同步Pascal已批M2公开单条断言例外及双ordinary fresh规则实例；run4539 REVISE/open0/1/0及comment4944不改判，新三SHA待主控绑定原Gate；旧分层/结果与通用安全义务保留。run4537是墙钟超时（`elapsed 4548s > limit 4500s`），final-source开发子集41PASS/1FAIL（36 Current＋5归档回归通过、M2 None失败）不是一次全套绿或独验；原M2 native exit1、child0/launcher1/OUTPUT_INVALID/38events/33discarded不改判，E→N2→N3正链不替代尚未齐的全反控。CASH_PENDING准确schema分三域：①FINAL accounting与ended.final_accounting必须精确相等；完整可信官方估值可为COMPLETE/NONE且pending_claim_value为正atoms字符串，不强制改为INCOMPLETE；原合法INCOMPLETE/FACT_INCOMPLETE分支仍保留。②现金未付仍cash_complete=false、takeover_required=true、reserved='0'、unresolved=[]、loss_latched=false，不能把pending并入cash或把COMPLETE当HEALTHY。③stop_reason=CASH_PENDING/stop_detail=None，ended.incomplete_reason=FACT_INCOMPLETE/incomplete_detail=None，audit_complete=true、真实launcher/child双exit0、无signal/forced_cleanup。全部由原locked-ledger finalizer/finish_live_evidence产生，不手填缺数/现金/FINAL。仅live_events.rs共用持仓投影和launcher `_stopped_window_kind`窄资格可改；原会计、严格reader及其FINAL等于末次对账不放松。本轮两旧v3真实.d均含live_events.rs，两ordinary均受影响，须最终源码分别fresh `--locked --offline`真实构建/真实.d；按Design D6.5.4原recovery-m2-v1/create-new manifest/source union/公配/attempt/seed/A4重绑，不复用旧reader冒新候选、不覆盖v3、不填未构建SHA；旧v3/resumed18及以前证据只读且只按适用性复用，不以旧Gate/开发日志代独验。本卡只写三文档，原独立Gate→Implement→Validate仍各自执行原义务。

| ledger / 原义务 | 当前可执行完成条件与替代关系 | 未闭时结论 |
|---|---|---|
| CL1 / M1 pre-send117 setup ERROR＋1 call FAIL | A固定RUN/bytes/release/因果成功UNPROVEN且本次不支持，严格资格/拒绝不变；B原wrapper真实调用提取的同一双读安全段，以公开raw正反控测共用段；C原_main→真实E producer/collector/verifier→N→直接后继，E保持PRE_NATIVE_CONTROL_CHANNEL_EXIT。G0–G7逐原node/参数/断言映射真实consumer/输入/正反控/止点；ordinary原node仅tmp_path，不依赖frozen/native_main；保双ELF0500副本真实bytes相等、各真实.d全部BOT输入/Cargo、≤128/≤4194304及manifest≤131072、scratch xb create-once/再次bytes相等/三项输出摘要。ELF magic/reader0755/reader SHA与manifest版本/helper读回/max_bytes=1等新增检查另列。G5按原HANDOFF的reason/reads/published/CAS尝试/实际结果/真实读回/guard_state/证据/attempt/事件顺序，不混四元：lock/guard/activation reads0，fsync与activation-readback已发布、前者未读回而后者原读回已发生，dispatch-evidence失败时children/dispatch/controller_calls全0。G6纯_qualify_bound两次调用无重算EXTRA/入口计数；G7保原main复制其它run/错guard的早拒，新增known_window正反控不代原入口。每轮新批准/身份/K0/B/期限/当前风险/账户/来源/锁CAS/双读/seed/写前/发送门均为核心 | B组件不代C，C不代A；旧ERROR/FAIL不改判，不伪造旧basis/C0，不读敏感原件/跑frozen/重放拒绝探针。B/C既有开发证据仅按输入/候选适用性复用，必需反控未齐仍OPEN；缺映射/输入/接线仍阻Gate |
| CL2 普通 E→N2→N3 | 用合法前驱产生 E；原 main、当前公配/attempt、native run_context、来源/身份、双读、写前与完整 seed 均实际执行。缺源、错 SHA、候选/账户/代际漂移及各写前反控保留；事故专属 A4 消费只作组件验证。旧 RESTART_APPROVAL_DRIFT 及 resumed18 证据保留 | 核心离线必需；新候选正控未通过不得交接，七负控/组件成功不能替代 |
| CL3 retry消费者 | 精确原`test_m123_rotation_client_explicitly_disables_driver_retries`保留NOT_RUN；D6.5.3真实生产构造段最小提取及新`test_m123_rotation_client_options_without_loader`（planned）执行原单client、retryWrites=False、connect=False、三超时、majority全部断言，静态核原_barrier_collection直接接线/原loader与URI校验不变。原依赖禁止不解除 | 替代只覆盖原client选项命题，不覆盖冻结loader/真实配置/生产连通；接缝未授权/实现/独验则该离线必需未证，不宣称全功能完成 |
| CL4 / M2 旧R3两正控、run018四参数 | 原历史FAIL/NOT_RUN及旧bytes能力UNPROVEN不改。选定raw零赔历史S两项，经原账户reader/生产writer产生有限origin正常N（不冒称origin原_main）；目标run原_main/原writer/真实seed→原broker原两路由先完成A两新增，再官方结算/原finalizer→原control supervisor真实ACK/store/read_live_run/LiveRelations/history_for_window。独立raw/sign/POST账册期望原序去重D恰4，非自比返回D、非4新单；共同raw运输保原history-only sign/GET哨兵、同账户/共同现金锚；仅在已准capacity_tests新叶实现cfg(test) `PredictFunTrader::rr27_public_cash_fixture().await` 无参关联方法，返回原trader、同源`Arc<r16_fixture::Facts>`、`Arc<ControlledSyntheticTrace>`及有序`Vec<String>` S（顺序与完整具体类型/导入见D6.5.4）。bot两selector从既有可达PredictFunTrader调用，每冷槽全新、单run一次构造且全程同facts/trace；不经受限祖先模块函数、不增重导/生产可见性/未来路径。完整准确CASH_PENDING分域投影：唯一公开node `tools/predictfun/tests/test_btc5m_launch.py::test_rr27_public_cash_pending_current_entry`（None/mixed_reason/forced_cleanup/missing_accounting）四case各自在故障注入前核同一真实原流，Pascal已批仅原1716行改为精确 `accounting['status']=='COMPLETE' and accounting['reason']=='NONE'`，不以宽泛or接受不确定估值；其余expected不改、不删/放宽/skip断言。独立保留/新增旧合法INCOMPLETE/FACT_INCOMPLETE分支回归，run018历史四case/旧失败不改；S有序seed前缀/完整D恰4/两sign与POST独立账册/三原反控及现金/pending/ended/审计/双exit/无signal/无forced_cleanup/风险断言全部保留。该公开原流的accounting必须为可信COMPLETE/NONE而cash_complete仍false、takeover仍true、ended仍FACT_INCOMPLETE；仅两生产Python及live_events.rs投影有差量权限，会计和严格reader只读。None正控/三原反控和缺多重复错来源/身份/绑定反控必需 | 已有开发M2失败不改判；按D6.5.4两个已锚定冲突最小修复，Gate核十二路径/原writer/ACK/raw与新普通候选依赖闭包，有实际未定义即REVISE。不得手填seed/receipt/FINAL/exit、终止步骤代全链或挪生产HOLD；动态核心完成后才交独验，本卡不实施 |
| CL5 证据复用 | RR27-01..12、RR26 按页首逐项替代表验：L1 故障入口早拒、独立组件保留、通用写前/完整 seed 在合法起点验证；L2 既定止点不变。manual269/公配/attempt 按完整 nodeid 核候选、输入、依赖和运行条件；独验者构建必要 test binary，核 selector 并实跑 | 开发者自测不代签；旧候选不适用项补差量，不累计成一次全绿 |
| CL6 三类结论与退出 | 文档候选待原独立Gate/主控；签收精确未来范围后续原Implement，离线核心CL1–5全部真实完成才交独验；最终fresh通过才称离线工程验收。A/旧R3/018精确历史成功逐能力UNPROVEN/不支持；现实账户/生产继续独立HOLD | 必需consumer/公开输入/绑定未定义仍阻Gate，不用WITH_OPEN_DECISIONS放行；不自行解锁/改角色模型预算父边。本卡完成仅交三SHA，原Gate保持blocked待主控核文件后单独绑定/解锁；Implement待Gate、最终Validate仍待原父边；不新建卡或平行ledger |

上述现行分层仅撤除固定历史成功回放本次支持要求及“必须运行冻结loader原node”的不可执行条件，不删除其严格入口/拒绝代码或retry/通用安全义务。不得给旧node补PASS/skip当覆盖，不删旧FAIL/ERROR/NOT_RUN，不读/hash/AST/import/mount/shape/fake冻结loader或改其bytes/权限；其余核心必须最终候选执行。详细consumer/file:line、公开producer/selector、输入/正反控/止点与精确未来白名单见唯一Design D6.5.1–6，当前本卡不实施。20%不是最终亏损上限保证；每轮新批准、实测K0、独立B/期限、旧风险与真实LOSS_LATCH、身份/来源、锁/majority/CAS/双读/seed/发送门不变；not-found、现实事故终态、403/历史出口及另次启动批准不能由fixture/文档代签。

<a id="r27-v6pair-manifest-and-unknown-injection"></a>
### R27.4d 两项限域决定的可执行判定

本节保留 [RFC R27.4d](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r27-limited-decisions-2026-12-11) 原组回归与 Unknown 判定；[Design 双manifest选择与注入叶](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md#r27-dual-manifest-and-unknown-injection) 仅记录当时写范围。#5100 仅按 R27.4f、D6g；不放宽资格、身份、锁、CAS、双读、seed、发送或验收门。

**（一）v6 同 ELF 原组（历史双清单，仍作回归；跨组按 R27.4f I）。** 适用键恰为 live `44d077d714afe171a2b55890eec021019ee8b9a3de853560d8ab15aaea919d97`；reader `c3f46d6f2bd522e436e4187aaeb27b50a4ac034d4a1fbd395e785d29898564f5` 经同一 manifest 的 `btc5m_reconcile` 目标绑定，不在 selector 另立键。原组内恰为两份预固定原件，均不可覆盖：

| 候选 | 固定路径（相对 ROOT） | raw SHA256 | depfile_inputs |
|---|---|---|---|
| 旧 v6 原件 | `data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/artifacts-recovery-expiry-v6.json` | `daec096ad82fff03393ef3dd242017e5ae344232f03aab3a841a1cf935106058` | 修前字节实测（`controlled.rs` 为旧摘要） |
| v6b 原件 | `data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/artifacts-recovery-expiry-v6b.json` | `5583827ac33a490837f4bd4f2f14bceceb2227f1ff703df2c5a608f1b8cdf33f` | `controlled.rs` 修后、旁观修前 |

原组选择：对两目标各取该对原件 `.d`（`evidence/artifacts/recovery-expiry-v6/` 下 `polymarket-toolkits.d` 与 `btc5m_reconcile.d`）的输入路径集（BOT 相对化；出现越界/绝对残留/超 128 项即拒），并按当前 BOT 树实测各输入 raw SHA（含 `Cargo.toml`/`Cargo.lock`，字节数上限同原契约）。候选匹配当且仅当两目标同时成立：`.d` 路径集与候选记录键集相同，且实测 SHA 映射与候选 `depfile_inputs` 完全相等。恰有一个候选对两目标同时匹配才放行；零匹配、多于一个、仅单目标匹配、源漂移、输入缺失/超限、原组内第三项或 R27.4f I 之外的新组，均按原拒绝词表（`HISTORY_IDENTITY`/`HISTORY_REQUIRES_TAKEOVER`）拒绝，不新增错误码。选择放行后其余检查逐项不变：manifest raw SHA 核对、二进制 path/ELF SHA/0500/nlink/owner、producer 摘要、因果源、child argv、唯一 E 因果、严格 A3/A4 FINAL 与完整声明。禁止按调用者指定路径/摘要、历史自称或目录扫描选取；默认生产 pin 不改；原 Design D5.4 同键冲突 STOP 对其它一切情况继续有效。

**（二）指定 case 的真实 Unknown 注入与到期必拒。** 仅离线 cfg(test) 叶 `capacity_tests/rr27_cash_pending.rs` 的 `PublicCashTransport::rest` 与同叶必要装配（env 白名单恰扩一值、新测试 node）：指定 case 的受控 POST 先真实委派 synthetic transport（原 sign/POST 账册照实记录），委派成功后丢弃回应并返回 Err；原 adapter 据此经真实错误路径形成 `Submission::Unknown`。禁止手填 Unknown 帧、改生产 transport/HTTP/wire 或联网。随后必须实证：预占不释放、无重试 POST；测试钟 UTC 与 elapsed 均推进到该窗已批准截止后，原 `observe_budget`/`stop_entries` 真实判 DEADLINE，执行原完整 finish（cleanup/sync/settle/tail/末次权威读回），`prepare_final` 因该 attempt 存在 Unknown 而维持接管/未闭合——最终不得被判 `NORMAL_COMPLETE`，该窗不能成为正常前驱；断言绑定严格 reader/launcher 的真实分类，不以布尔或入口提前拒绝代证。其余 fault 值与非指定 case 行为逐字节不变；capacity_tests 不属两 ordinary 真实 `.d` 输入，实现前须实测复核该前提（若复核不成立即停并报告，不重建普通制品）。原 fault/到期/finish/既有真实结果与生产 HOLD 保留。

### R27.5 原验收矩阵（RR27-07..12 的入口/组件适用性逐项按页首现行表，不执行已退役的 L1 成功链）

正控必须驱动既有真实Rust broker/adapter/permit producer的HTTP403形状或timeout故障，使用离线隔离transport而非真实账户；保存未拼改的新完整原流、native exit及候选SHA，再经Python原supervise/store/耐久读回/LiveRelations。只跑`validate_live_event`、手写两条JSON或把第二条丢弃均不满足A。既有`test_native_adapter_rejection_details_are_strict_valid_projections`当前只schema校验，Rust timeout用例只有signs/posts/Unknown/reserve断言，均不能替代本矩阵。

**本轮用户批准测试合同（RFC R27.3b；Design D6.1–3为唯一详细构造）。** 撤除“同一232827归档导出多个未决并走完整入口正控”，不是等价覆盖、不是producer最多一项的普遍结论。L1固定原87 accepted的事故单hash，I.sources=7份只读归档＋1份TEST_FIXTURE 232827 activation；0942祖先activation仅历史对照。原helper内联构造/原验证器处理guard/activation及新S3有限operator确认，不由reader计算真实确认、不改旧时间/原件SHA。H取已核原公配历史数组，A取完整accepted首次非空hash序列，完整D为H原序＋A首次未出现项（非法/重复/冲突输入先拒绝、保留hash字节）；生产入口与native重导并exact比，保留H全量历史核验、事故hash及所有U，不能只查一单或凭空加项。7语义path冻结digest/blob双核，2包装器只登记、3测试path仅合法digest存在性记录；source_pins布尔不证明，缺失/冲突/未识别fail-closed。

L2允许明确测试用未验证原始约束及raw synthetic外部响应，经同一生产核验/集合/Current/capture与跨语言摘要消费者测多未决；不预填成功I/P1、不mock history_execution/Current成功。L2止于真实组件判定/验证与seed摘要消费者，不覆盖_main/归档producer/来源权威/真实activation/各写前/CAS/dispatch或完整seed；逐项缺多重复、一项Unknown整次拒绝、跨槽/摘要断言均保留，L1入口负控不能全下沉。资源上限/锁/majority/owner-stat/完整声明/机器Unknown-latch-账差拒绝及A/兼容风险政策不改；全部动态NOT_RUN、synthetic不是现实事实或授权。

| 编号 | 最小输入 / 路径 | 必须观察的判定 |
|---|---|---|
| RR27-01 | 原producer分别注入HTTP403 jurisdiction形状、timeout，各产生SEND_PERMIT→POST原流，完整送原supervisor/store/reader | 合法观测对可消费；signs=1、posts=1、ACK/reserve各一次、无重试/释放/PnL；Unknown与reserve保持，不能以该帧触发OUTPUT_INVALID或宣称账户安全 |
| RR27-02 | 在同原流逐项只改hash、attempt、candidate、run/window、market/token或复用hash到另一attempt | 关系/身份拒绝；无后条耐久提交或经济副作用；不是单schema断言 |
| RR27-03 | 逐项改gross/max_cash/min_net、expiry、removal lock、venue_order_id、accounting任一atom/null/status/mark_time | 严格拒绝；已接受约束与水位不变；不能因同phase忽略经济差异 |
| RR27-04 | 复制RESERVE、第三次同phase、反序/缺diagnostic/错stage/detail、seq重复/跳号、时钟倒退或换tick | 各原门拒绝；不能形成额外reserve/ACK/release或无界幂等例外 |
| RR27-05 | 第二观测前插stop或loss_latch、execution/经济变化；以及FINAL后再帧 | 本窄例外拒绝；首个硬停黏性，原合法尾查/FINAL回归不变 |
| RR27-06 | 403/timeout之后伪造NOT_SUBMITTED/CLOSED或释放reserve、零PnL/complete FINAL | 原关系/执行闭合/账务门拒绝，真实Unknown不被降级；只许原证据足够的终态路径 |
| RR27-07 | L1保存87前缀/脱敏stop-output，7归档原SHA＋1隔离232827 activation/guard/新S3与完整D；0942仅历史对照；原_main分类产I | 旧事实仍87/OUTPUT_INVALID/三false；I由实际消费者提取事故唯一U，恢复公开字段重建局限标明，被拒帧不写accepted；fixture SHA非历史实证，原件不改/不造FINAL、不称完整原始流封存；A新流仍不得因此OUTPUT_INVALID |
| RR27-08 | L1原_main→分类I→F3→原startup/history_execution/Current→capture P1→A4→独立复读/FINAL/各写前→完整seed及直接后继；单事故U、D全量历史核验，存在订单零成交/全成交/可证部分成交分case。L2按Design D6.3两条原始约束/响应走实际共用核验、集合/Current/capture与Python/Rust消费者 | L1成功才各写前/CAS/dispatch/seed可达，三槽冷读D及source/cache0；旧G/C/expiry精确及M原边界、现金/费用/已知腿核。L2全部多未决成功才产结果/摘要，明确来源入口及写前/完整seed未覆盖，不称等价或多hash归档全入口；不mock成功、不以历史多声明冒充多U，旧Unknown不改、非现实账户PASS |
| RR27-09 | L1真实入口保留误0942 activation/旧S3、漏事故hash/额外无来源hash/重复/错来源/旧candidate加LF/producer摘要及source_pins错误；L1 native及L2实际消费者逐项换hash/attempt/account/chain/route/market/token/side/G/C/M/expiry/removal、缺多重复/一项Unknown/缺声明终态/旧cache，not-found/403/404/空列表/余额/仅expiry/缺页/Q漂移/closure未证 | 入口负控实际生产来源等式拒绝、不靠helper预筛。逐值/集合/原终态核验整次拒绝，不产部分成功；S3有限确认/旧Q1/人工摘要不能救绿。早拒reader/后续写0，晚拒按R27.3e如实记录此前副作用，不能统称全程activation/rotate/dispatch0；L2不补称来源覆盖 |
| RR27-10 | 保持S3为安全，再由原件/机器注入LOSS_LATCH、CONFLICT/账差1 atom、其它未决/foreign风险 | 当前真实硬停胜过同形分类，不可求证后清闩；旧R26真实保护反证仍覆盖 |
| RR27-11 | 首读/次读/seed分别只改旧输入/已证经济事实/Q1/恢复摘要；原件/批准/候选/activation/guard/锁在各写前漂移、过期或CAS未知；另给真实不同观察时间/块但相同稳定业务事实正控 | 错摘要/少hash/回显未核即原边界拒绝；不拿volatile时间/整文件SHA作跨槽全等或冻结旧时间。按R27.3e实记reader/attempt/activation/rotate/dispatch各计数与此前副作用，该边界以后写0，不回滚掩记录、不增加第三reconcile |
| RR27-12 | 新恢复请求→旧native、旧成功→新恢复consumer、新恢复FINAL→旧Rust、缺多键/错版/双域canonical摘要反控；旧candidate/guard无LF、新I/S/E/R单LF/raw文件独立向量；正常无I/人工3/严格N-E/旧2/legacy及共享终态回归；制品/授权不符及OUTPUT_INVALID旁路 | exact/fail-closed无回退；L1实产I/P1，L2请求decode不是来源成功。bin同生产attach/run调用、真实native capture、原v2 writer-reader、严格帧四层分列，网络run NOT_RUN不冒充；正常/后继/原拒绝不改。20%/K0/独立B/mode/duration/锁CAS/容量/新鲜度/发送门不改；305+181仅逐项适用、受影响fresh独验，静态作者自检非Gate |

本T1不运行矩阵或业务回归/构建/launcher/账户/网络；只做静态文档门禁。未来每行的多个输入必须逐项记录，不以一条合成case覆盖整行；独立Validate按最终候选和真实消费者验收，不把离线测试写成真实生产操作。

### R27.6 待Design逐文件核定的候选、实际缺口与不改清单

以下均为BOT相对路径，**不是本T1允许修改的实现文件清单**；T2须按实际源码收缩/确认、给出精确最终allowlist和G3边界。新增文件默认0；若既有投影不足，只补直接承载最小事实的既有接缝并先完成三层契约核定，不建立通用恢复层。

| 文件 / 当前符号 | 分类与最小候选 / 必须确认的缺口 |
|---|---|
| `tools/predictfun/btc5m_live_events.py` / `LiveRelations.stage/_apply` | A真实缺口：同phase表当前拒绝，缺R27.2的原观测状态/有序合取。候选仅窄分支，原schema/store/reader保留；不是给transitions无条件加元素 |
| `tools/predictfun/btc5m_launch.py` / `_read_predecessor_protection`、`_read_startup_safety`、`_recheck_manual_inputs`、`_prepare_startup_equity` | B真实缺口：旧reason在当前取证前拒绝，缺“锁内可只读取证→两槽机器清单闭合→各写前合取”的受限接线。五原件/真实保护/独占/CAS及R26已实现能力不重写；当前2211行属受控扩张，T2须说明职责/增长/拆分触发并独立Review |
| `tools/predictfun/tests/test_btc5m_r16_integrated.py` | A真实测试缺口：原POST分支测试仅validate_live_event；候选将真实producer全流送原supervisor/关系/耐久reader，落实RR27-01–07，而不是造schema PASS |
| `tools/predictfun/tests/test_btc5m_reusable_restart.py` | B/C最小测试候选：复用已有隔离原入口及真实保护/分阶段故障夹具，增RR27-08–12；不重建旧R26矩阵，不将305+181追认为全跑 |
| `src/bot/runtime/live_control/tests/r16_diagnostics.rs`、`src/bot/runtime/live_control/tests.rs` | 原timeout用例已有一次sign/POST、Unknown/reserve；仅前者候选补403形状/原流及所需断言，后者优先只复用原fixture。T2逐文件判定是否真的缺测试能力，不预授权两个都改 |
| `src/bot/runtime/live_control.rs`、`src/bot/runtime/live_events.rs`、`src/bot/runtime/live/order_wait.rs` | 已有producer/原有界尾查，R27未完整验证；A选择不改生产Rust语义，只用于真实producer测试。若测试证明另有缺陷，需先明确最小契约变化，不顺手重构 |
| `src/service/predict_fun/account/startup_history.rs`、`src/service/predict_fun/account/runtime_claims/current_takeover.rs`；`src/service/predict_fun/fills/history_execution.rs`优先只读 | 原精确hash/全分页/固定块终态、EconomicLeg及Current资格existing/unverified。真实delta是在限定startup边界核旧accepted输入并形成R27.3c机器结果，避免cache漏核；共享history_execution优先不改语义。not-found仍外部能力缺口，不当成存在订单合同无法收敛 |
| `src/service/predict_fun/account/manual_restart_1d6a/observation.rs`、同目录`current_takeover.rs`、`src/bin/btc5m_reconcile.rs`、`tools/predictfun/btc5m_startup_equity.py`；原`src/service/predict_fun/account/manual_restart_1d6a.rs::OpeningCash`及其`percent.rs`直接读者 | R27.3d确有严格键集/成功保证差量，T2冻结仅恢复分支请求/结果/FINAL的最小表示及实际消费闭包，优先Q1不动、无全snapshot贯穿义务。此为定向阅读/候选清单不是全部必改；准确文件allowlist/键布局/版本/制品闭包交T2，不授权本卡改任何代码 |
| `tools/predictfun/local_signer.py`、`tools/predictfun/btc5m_control.py` | 原固定reader/脱敏/继承环境、supervise/finish_live_evidence与pin是复用接缝；仅consumer变动时不预列生产修改。若T2证实B必须改native reader，才明确pin/制品和最小投影差量，不把旧pin当新制品PASS |

分类结论：**已验证离线基线**为run4489原候选的人工/3、以及既有容量/脱敏/参数化；**未验证既有代码**为R27原流消费、原订单终态读链对本事故的可达性及当前事实消费；**真实实施缺口**是上表A/B接缝和受影响测试；**生产缺口**是停后真实核清、场馆资格/实际出口证据、最终制品身份与另次启动批准。前三类不互换，B能力阻塞不能用A修复冒充解除。

现行契约必需与当前目标直接必要仅为R27.2–R27.5所列闭环；通用事故协议/registry/runtime、新DB/schema、自动网络切换、全历史扫描、长期监控仅属未选增强，不进入门禁。T1 Design V1.59历史输入SHA=`155f0402ff26af9bd281a414d33cef781b006c63c0fe7193d05190e9e08a6eba`保留；T2 t_29b1af2a/run4491 RFC V1.51/SPEC V1.52/Design V1.60及真实B-PROJECTION-01阻塞不改判。原T1.x仅RFC V1.52/SPEC V1.53，Design V1.60 SHA=`43d3e7e1d898279560602d7f7188e4a8a334fe9b184cd311b8e483f7fd920de3`当时只读未同步；经仅文档独审及主控签收，本次T2已局部承接于Design V1.61，不重做A。旧事故原件、根规则/模板、代码/配置/测试/制品/pin/依赖/凭据/activation/guard/attempt、生产DB/schema及调度不改。本次DESIGN_READY_FOR_INDEPENDENT_GATE仅工程设计，作者静态不替代独立Gate/业务验收，业务NOT_RUN；not-found及事故B/生产仍HOLD，本卡不建下游、不直接Implement。

<a id="r26-reusable-restart"></a>
## R26：可复用显式重启的资格、身份与消费者合同（2026-12-08）

本节“不要求 N/E”的人工正控仅属 R26 历史；R27 对这些输入的现行拒绝和仍适用的底层测试见页首逐项替代表。

### R26.1 适用、优先级与事实状态

以下 R26 入口解耦、缺旧退出回执与故障正控仅记原版本，现行普通入口按 R27 直接 E/N；R28 不免退出确证。R26.3–7 的共同保护、身份、时效、容量、资金与拒绝继续适用，H/A 的核验强度及当轮人工增量仅按 R28，不用旧 S3 代签。

来源为[RFC V1.50 R26（原T1 V1.47分域不变）](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r26-reusable-restart)、[最新收敛评估§0](../../../data/reports/2026-12-08-btc5m-incident-takeover-assessment/report.md)及Pascal已批准的研发要求。适用原入口显式`startup_equity_percent_v1`且严格`btc5m-manual-restart/3`的人工新轮：复用S3/F2/A3/Q1有限接管，解除旧审计完整、完整child argv/退出捕获、旧路径追溯合规、Q+N/E的统一历史前置，不改成第三类事故资格。N/E保留原严格历史证明意义；不对任意INCOMPLETE自动放行，不将人工材料默认为安全，也不向旧严格`/2`或legacy降级。下文旧固定`1d6a`/`4d0577`和只接一次仅为历史范围，人工路径优先本节。其余严格JSON/版本/大小、声明容量、资金、期限、身份/路由、账户锁/屏障与未知STOP保持。

事故原件及[17:34历史预检](../../../data/reports/2026-12-08-btc5m-reusable-restart/release-precheck-173416.md)只读：0942在activation/guard写后LIVE_CONTEXT_PATH失败，ended仍PROCESS_FAILED/AUDIT_UNAVAILABLE、三complete=false、takeover_required=true、PnL未知且无完整child退出回执；它不取得N/E。本卡不重读账户或guard，不把历史快照当当前事实。t_88df1a7f/run4479只证明旧N/E范围；其后t_bf1366d7/run4489 PASS_OFFLINE_MANUAL_RESTART已验其候选人工首检/attempt/激活前复核及后继解耦，305 fresh+181适用旧结果不等于486全跑。上述能力与容量/脱敏/参数化/动态身份/新轮路径不再列待重建；R27新接缝仍NOT_RUN。232827停后账户NOT_ESTABLISHED，本T1无启动；原件不改、不移、不复制冒充规范路径，旧FAIL/NO-GO保留。

### R26.2 规范启动路径必须在durable写前成立

1. **四层唯一命名，代码根不等于证据根。** 下表为规范绝对位置；BOT=`<PROJECT_ROOT>/skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits`仅标识源码目录，本文BOT相对的生产/测试清单不改变运行路径：

| 层 | 唯一含义/值 |
|---|---|
| `PROJECT_ROOT` | `/home/pascal/workspace/yquant-investment`；Python `ROOT=BOT.parents[4]`，native由BOT既定祖先`ancestors().nth(5)`取得同一主项目根 |
| `report_root` | `<PROJECT_ROOT>/data/reports/{date}-btc5m-controlled-paper`；是报告主题目录，不是CLI evidence-root |
| CLI `evidence_root` | `<report_root>/evidence`；`--evidence-root`省略时的唯一规范默认值，显式等价输入也只指此层（必须含`/evidence`） |
| native `context` | `<evidence_root>/{run_id}/live-context.json`；同一规范绝对路径必须成为真实交易child的`--controlled-live-manifest`值 |

2. **默认/显式及真实调用同源。** 显式`--evidence-root`仅在原相对路径/无符号链接安全规则下可解析为同一规范evidence_root时等价接受；下传的是规范绝对位置，不把相对输入原始文本直接交给native路径比较。report_root本身（少`/evidence`）、BOT下的`data/reports/...`、scratch/custom、额外一层`evidence`或其它位置均拒绝；符号链接即使解析到同处也不豁免原禁用规则。launcher的`root`应为evidence_root，经原`control.run(command, ..., evidence_root=root)`传给controller；controller按`directory=evidence_root/run_id`构造context，并把同一绝对路径放入实际child argv的`--controlled-live-manifest`。它不是launcher→controller command已有的一个manifest参数，也不新增虚构CLI。controller/native的run、最终started_at/deadline_at与context元数据，以及原deployment/候选绑定必须同源，不只验证一个未用于派发的路径字符串。

3. **日期只由最终冻结T决定。** `T=started_at`在原首读后最终物化点冻结，`date=T`转Asia/Shanghai（UTC+08:00）所得`YYYY-MM-DD`，仍按原毫秒截断和`D=T+duration`；不取入口now、第二读完成时刻或controller交接时钟。入口到T跨日时默认根必须随最终T取正确日期；T后到交接跨日时根不换日。显式日期与最终T不符即拒绝，不改T/D、不重新物化/补满期限、不搬/复制历史证据适配。

   仅路径静态示例（非真实run、调用或批准）：入口`2026-12-08T15:59:59.999Z`、最终T=`2026-12-08T16:00:00.000Z`时，date=`2026-12-09`，report_root=`<PROJECT_ROOT>/data/reports/2026-12-09-btc5m-controlled-paper`，CLI默认/显式等价evidence_root=`<report_root>/evidence`，child manifest=`<evidence_root>/<run_id>/live-context.json`；若最终T仍为`2026-12-08T15:59:59.999Z`而交接在`16:00:00.000Z`之后，date仍为`2026-12-08`。前例显式传`.../2026-12-08-btc5m-controlled-paper/evidence`必须拒绝，传`.../2026-12-09-btc5m-controlled-paper`也因少`/evidence`拒绝。

4. **先可判定拒绝，后冻结终核，全部先于业务durable写。** 已知非法形状/层级/位置在首个可判定点拒绝，不应先为它获取账户读或启动child。T尚未冻结时只作当时可判定的形状/位置检查，不把入口日期冒充最终日期；冻结后、任何activation发布、guard轮换/CAS、attempt预留等业务durable写前，必须完成日期及实际controller evidence_root/child argv/context终核。已存在的原子创建/不覆盖、相对路径/符号链接安全约束照旧，不另建任意root兼容分支；本节只冻结合同，不实现新的路径算法。T前必要的原只读准备不等于路径已最终接受，更不授权先落attempt再等native拒绝。

5. **拒绝与终检。** 不兼容路径非零退出，明确为`LIVE_CONTEXT_PATH`类启动路径错误；activation、guard、attempt及既有证据字节不变，controller dispatch=0、交易child/交易调用=0。已知非法值在早期拒绝时账户读/reader child也为0；仅在T冻结后方可判定的日期冲突不能谎报此前必要只读首槽未执行。controller/native仍独立终检，尤其`controlled_live.rs::live_manifest_path/read_live_context`的固定路径精确比较及`for_native`准入保持，不能改Rust检查器接受scratch/custom或用预检替代终检。

**基线与作用域：** 新轮四层路径/最终T/真实argv及写前拒绝已属run4479旧范围离线基线，不再按旧T1行号和“默认入口日期/任意root待修”重建。此合同只约束本次将启动的新轮，不要求旧前驱根追溯符合它；不得为人工/3读取0942旧历史而重新以LIVE_CONTEXT_PATH统一挡住。新轮自身非法路径仍按本节拒绝，原native终检/不覆盖/符号链接限制不变。

### R26.3 严格历史证明与人工当前接管：不得混为统一资格

**历史证明共同条件Q（仅N/E域）：** 原launcher/audit绑定的前驱started/public-config/candidate/activation/ended及原始事件/退出输出可追溯且摘要相符；前驱进程确已结束、无signal/forced_cleanup等未知退出；屏障/activation、无真实保护停机及占用等原历史谓词合取。Q不是人工/3的统一材料清单，不能把旧完整退出证明的缺失等同当次并发/发送Unknown。N/E证据不足仍不得给出N/E，不改变旧失败。

**正常完成N：** Q且原`_stopped_window`完整回放/`check_ended`/终态/会计一致性与原正常接管谓词全部成立（包括原可接受reason、无unresolved/硬停、原资金门）；不得把任何exit0、`audit_complete=true`单字段或任意STOPPED扩大为正常完成。原允许的历史例外仍限旧边界，不借R26泛化。

**交易前早退E：** Q且下列证据同时成立，不能以一个人工布尔值替代：

- 原started、public-config、candidate binary/source身份、activation摘要及真实child argv/context定位绑定同一run/attempt；已知原始退出输出完整未截断，实际exit/stop_reason与该阶段拒绝一致，无矛盾的事件、seed/发送事实或后续继续执行迹象。
- 对**该已绑定候选**的真实调用图与分支作可复核因果证明。本轮唯一族=`CONTROL_CHANNEL_BEFORE_NATIVE_CONTEXT_READ`，投影kind=`PRE_NATIVE_CONTROL_CHANNEL_EXIT`：`main.rs:212–215`→`controlled_live.rs:496–500`先通过live/canonical manifest门→`require_control_pipe:466–474`检查`/proc/self/fd/0`。原producer完整flags、同已核argv和真实stdin PIPE不保证procfs可访问；隔离进程环境不挂载`/proc`时metadata失败并经`?`原生退出，早于`:501–504` activation/context读取、main后续公配/credential/run入口及任何策略循环/签名/下单/撤单/兑付。识别的是该受核函数的直接终止，不声称仅凭输出分辨ENOENT/EACCES或非FIFO细因；不接受晚期同名文本或泛化所有失败。原`LIVE_CONTEXT_PATH`仍是写前/终检拒绝，但不属于本轮E资格，不能再以错manifest正控。
- 0事件、缺audit、任意stderr、operator口头声明各自及其简单组合均非E；缺候选/argv/完整退出证据、输出截断、信号/强清理、先有发送/风险事件、调用顺序不能证明时拒绝。新实现也须通过原入口/原消费者的离线反例证明此边界，不靠只测一个新helper。
- 0942在N/E域仍为`EVIDENCE_INSUFFICIENT / HISTORY_REQUIRES_TAKEOVER`：缺真实child argv及完整未截断退出捕获，且LIVE_CONTEXT_PATH不属E。人工/3不以该历史判定单独拒绝，也不将它改成N/E；不补造/回填回执、常量白名单或静默扩本族，旧三complete=false/PnL未知不改。其它run的严格E用同一规则，人工新轮用下述既有有限信任而非事故特例。

**E载体、界限与信任边界（单一合同，Design D4给逐接缝实现）：** 原controller的`run/child-exit-evidence.json`，create-once、canonical+LF、≤65536字节，严格顶层键为`schema_version/run_id/attempt_id/candidate_identity/child_argv/context_sha256/public_config_file_sha256/stdout/stderr/exit_facts`，版本`btc5m-child-exit-evidence/1`、run_id=attempt_id；candidate为原完整公开身份，argv来自真实popen同一列表的审计副本、仅RPC值`[REDACTED]`，与受核producer/dispatch/元数据重构结果一致。每stream严格四键`bytes/sha256/eof/overflow`；在原supervise每次os.read、任何丢弃/裁剪/脱敏前逐块计数/hash及记录真实EOF，任流>64KiB、无EOF、读取/计量或落盘异常均不合格。不保存敏感流原文，不以安全bool/人工回执或单独stderr代替真实producer。回执只能在原finish_live_evidence成功保存ended后，由run_live有界读回ended的五键exit_facts并核原生return/signal/cleanup后排他落盘；stop_reason取原函数规范化后的PROCESS_FAILED，不从含elapsed_secs等附加键的supervisor raw facts复制，不在ended失败前发回执。exit_facts沿原五键，与ended一致：launcher_exit=1、child_returncode=1、child_signal=null、forced_cleanup=false、stop_reason=PROCESS_FAILED；events为0字节，final_event_seq/final_accounting=null、incomplete_reason=AUDIT_UNAVAILABLE、incomplete_detail=null、三complete=false、takeover_required=true。stdout恰0字节（SHA256=`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`）；stderr恰40字节`Error: CONTROLLED_MODE: CONTROL_CHANNEL\n`（SHA256=`d35cce7ddc631ae3164b823d1b59046b56ebed41650c51f9ecef06922a2619ad`）；两流EOF=true/overflow=false，run-log须为原append/redact对这一行的完整投影，额外输出均拒绝。这些是严格E断言，旧范围正控已由run4479独验；本卡未重跑，不作为新人工差量通过证据。

metadata/公配各≤原1MiB，context/dispatch/attempt/回执各≤64KiB，run-log≤64KiB；release artifacts manifest每份≤128KiB、≤128输入、源总≤4MiB。实际固定普通ELF/源/producer的SHA由独立Gate接受的release manifest和候选清单锚定，与started/dispatch/回执一致，不由S3自声明或当前dirty HEAD背书。N/E资格`{kind,predecessor,source_sha256}`是可选历史投影（≤16证据定位、来源总≤4MiB），不是新native许可；其存在时保持原严格核验及绑定。人工新attempt无N/E时不写空对象、伪造kind或事故凭证，仍以实际canonical attempt字节的verified SHA→FINAL→第二读/seed绑定；后继接受该真实记录不以缺资格字段为拒绝。原预算和旧/2/legacy隔离不变。原store.finish/close不把CONTROL_CHANNEL退出自动变成LOSS_LATCH，真实保护仍拒绝；procfs失败正控已属旧离线能力，不承诺生产环境恢复或下次必启动。

**人工/3共同安全条件（原解耦已属run4489候选基线，复用R25.2e）：**

1. 用既有S3的有效有限确认承担资金归属、已知入口不并发，绑定当次新身份/候选、直接前驱五元组、旧activation、同账户/chain/asset/deployment、完整有序声明与有来源的确认时间/有效期；不能以研发批准替代这次最终批准。旧审计缺失、缺退出捕获或旧路径错误本身不阻断，也不声称旧账已完整。
2. 机器仍沿原首读、独立第二读、实际seed核现金/Gas、完整挂单/持仓、必要分页及已知订单归属/终态/链份额、已知未决/在途义务；Current要求的空仓/空挂单、声明覆盖和Q1仍成立。具体Unknown、账差、缺页、未决发送、仍活跃旧入口或真实保护反证均拒绝，不让operator bool覆盖。人工不负责证明全局无隐藏writer，不加全链重扫或旧完整付款proof。
3. ARMED只标原互斥记录；诊断HOLD是报告结论，历史takeover_required是旧不完整标记，均不是LOSS_LATCH的同义词。不能只因前三标签拒绝或先清guard重来；若存在实际亏损锁存/保护HOLD/other_hard_stop或其具体状态不能核清，仍STOP，不能只填old_loss_latched=false绕过。
4. `_read_startup_safety`式共同校验在锁内首检和激活前各执行，独立于`predecessor_qualification`存在：严格版本/canonical+LF/owner/路径、来源文件实际字节及hash、原≤16唯一来源/单份≤1MiB/合计≤4MiB、确认/批准身份时效/声明、旧activation及屏障读回均复核；漂移/过期/读回未知在激活写前拒绝。人工/3以完整当前材料显式选择有限接管，不先强制取N/E再吞掉异常；只有明确作N/E结论时才另核严格投影，失败只否定该历史结论。不得捕获并忽略共同安全、身份、当前Unknown或保护错误，也不以缺资格字段跳过复核。
5. 新attempt、verified SHA、F2/A3/Q1与`_current_history_record`按同一人工来源记录一致消费；不新建事故schema或“safe”凭证。B正常结束后，C校验B的真实历史A3/Q1/attempt/dispatch/旧绑定一致性，只取直接B，不要求祖先A取得N/E。来源摘要不可任意替换，但无需回填祖先审计或重放祖先准入。

### R26.4 每轮身份、批准与防重放

复用原字段、严格schema及已有动态前驱机制；人工/3的直接前驱由**锁内真实guard/旧activation及当次共同安全材料**绑定，不再统一由Q+N/E建立，不允许任意配置字符串充当可信前驱。Python准备/FINAL/control和Rust intent/final/main/seed/Current必须一致消费；旧/2、legacy仍按原路由拒绝或验证，不混形降级。Design V1.59的原attempt可选历史投影及相关消费者接线已属run4489候选基线，不列R27待重建，不新增事故版本/资格字段。

| 绑定域 | 必须一致/不可复用规则 |
|---|---|
| 前驱 | `old_run_id/old_risk_window_id/old_authorization_ref/old_candidate_digest/old_activation_sha256`等于锁内真实直接前驱及guard/activation读回；共同安全来源摘要不可替换，可选N/E存在时另按原严格绑定。第二次只指向B，不得把祖先A或其资格作为当前前驱 |
| 账户/发布 | 原account_identity（venue、mode、chain、trading/signer地址）、asset、deployment_id全链一致；新candidate_identity的binary_sha256与公配身份/candidate_digest按原算法绑定真实候选，旧摘要保留为旧身份，不要求新旧候选相同 |
| 新轮 | 每轮全新`run_id/risk_window_id/authorization_ref`，分别不同于前驱且不得复用已用身份；`attempt_id=run_id`。每次操作者明确批准该轮/候选/范围，不把上轮授权当长期许可 |
| 批准内容 | 继续绑定完整有序去重`declared_orders`、当前事实及人工来源摘要、K0/R/B/bps、mode/duration、started_at/deadline_at、公配排除批准对象摘要及最终全文件身份；两种公配摘要不得混用。可选N/E不生成第三类许可。意图不得预填K0/占位批准；FINAL严格形状不可降级重采样 |
| 有效期 | 原`not_before≤now<expires_at`；等号过期拒绝。确认时点、原freshness和冻结T/D/双时钟期限不变；旧批准过期、换候选/新ID后沿用、过期后重填时间、已预留尝试重放均拒绝，不自动换ID重试 |
| 原屏障 | 沿原账户锁、`07_trading_btc5m_live_guard`、activation读回、旧→新精确CAS及attempt一次性预留完成互斥/防重放，不新增集合或schema。资格预检不消费批准；一旦durable接受/预留不能再次提交同一attempt。竞争、读回不一致、持久化结果未知维持STOP，不回滚/删除原事实强开 |

人工新轮使用当前事实不等于补齐旧审计；不得把诊断HOLD当真实保护，也不能把真实保护HOLD包装成“换ID即可清除”。原未解决义务、实际LOSS_LATCH/other_hard_stop仍有效，N/E或人工确认均无清闩能力。

### R26.5 新旧风险窗、资金与既有机制复用

新轮仍走原完整声明和新鲜原生首读→FINAL→第二独立读→controller seed核对，不使用事故保存cash/guard替代当前事实，也不要求新增全链全历史证明。完整声明须覆盖该账户既有已知订单及承接义务，不因直接前驱0事件就伪造空声明、丢掉更早已知义务。当前挂单/持仓/待结算/可兑付风险、身份/路由、终态和资金归属沿原Current准入；未知/缺证/不一致拒绝。仅 R28 专项的 H/A 及原生不可见风险按 R28.2–4 判，首读通过后、FINAL 前一次确认，不代替必读或启动许可。

K0=`cash_atoms`是本次首读实测正现金，第二读/seed必须按原精确相等与freshness校验；不是用户申报、上次K0或旧末余额。`R=floor(K0_atoms × max_loss_bps / 10000 / 10^12) × 10^12`沿R25 checked整数算法（USDT 18 decimals，R向下到6位小数），R>0及原金额上限/镜像校验保持。B独立；当前bps=2000，B默认配置字符串`"66.872000000000000002"`，不从K0/R改B、不强加R≤B、不取min(R,B)，沿原现金与剩余额度双门。mode/duration/bps/B只用已有配置机制与每轮批准，时长/上限不扩大、无热改/续期。

新轮净损益自新K0起算，不继承旧U剩余额度，也不把旧U填0。旧轮账务完整度/未知PnL仍按原件保留；旧claim、迟到现金沿既有Current/现金一致性消费，不重复计入新收益/额度，不热调K0或自动恢复。2000bps沿原累计净损益触线、等号停止及sticky发送门，不是最终损失20%硬封顶，行情/在途义务可能越限。不重取基准、自动授额或复位真实LOSS_LATCH/保护停机；N/E与人工接管均不是清闩许可。

### R26.6 现有入口的受支持操作与拒绝结果

稳定主入口保持BOT `tools/predictfun/btc5m_launch.py`，复用现有`--config`、`--auto-prepare`、`--run-id`、`--deployment-id`、`--risk-window-id`、`--authorization-ref`、重复`--declared-order`及`--old-run/--old-risk-window/--old-authorization-ref/--old-digest/--takeover-ref`；新轮`--evidence-root`省略/显式等价均为R26.2第三层，S3沿原`evidence_root/takeover_ref/attempt-reserved.json`输入，不把report_root当root。候选沿原`public_identity(..., live=True)`固定制品机制绑定，不新增`--binary`、`--confirm-live`、`--restart-safety-facts`或事故协议入口。每轮准备新身份/候选/参数/完整声明及另批材料→已知非法新路径尽早拒绝→原账户锁内读真实guard/旧activation、共同安全首检及保护核验（可选N/E另判，不作人工统一门）→原native首读及唯一FINAL冻结T→最终T路径/真实argv终核（所有业务durable写前）→原第二独立读和完整preflight→独立共同材料/时效/来源/屏障及activation激活前复核→原activation发布/读回、guard CAS受控交接→原controller/native终检及实际seed。沿原create-once attempt/verified SHA顺序，不新建第三读或改T/D；具体最早接线和argv由Design V1.59承接并在run4489原候选范围离线签收，不列R27待重建；未完成前序不得发布activation。

同一实现人工A→B，B正常结束后再原入口B→C；每次新身份/批准/attempt/K0，C只认B，不改源码/旧常量，不重放祖先批准。不得修改历史ended、清guard/latch、搬证据或跳过双读/seed。分别输出工程验收结论、当次账户准入、实际启动；前两者不能冒充后一项，人工获准不等于旧N/E或旧账务完整。拒绝非零且无自动重试，沿原结构化reason/RPC脱敏区分新路径无效、当前机器事实Unknown/并发/真实保护、批准漂移/过期/重放、屏障/写结果未知和严格N/E不足；最后一项只否定N/E结论，不单独否决已满足共同条件的人工/3。Design V1.59原reason族/stage映射已属run4489候选离线范围；不以此覆盖R27新Gate，不降级legacy，不新增解除流程。

### R26.7 最小消费者验收（RR26）

以下为**R26原离线Implement及独立Validate**合同，非本T1实跑结果。人工RR26-04/13/14当时必须fresh取证，run4479不可顶替；后续run4489仅在其候选范围签收，本轮按最终候选/夹具/条件逐项适用性复用并补受影响回归，不机械全跑。可用假时钟/隔离规范树/假guard及受控离线账户I/O，业务资格、批准/身份验证、Python/Rust消费者与seed必须实际执行，不接真实DB/RPC/venue/账户，不执行交易。每条记录命中nodeid/native selector、实际exit及关键副作用计数；零命中/skip/早期拒绝不是正控。离线工程PASS、当次账户准入、实际启动独立报告。

| ID | 输入与原消费者范围 | 必须断言 |
|---|---|---|
| RR26-01 | 原CLI/launch→真实controller→Rust native context：四层位置；默认及显式等价evidence_root；少/多/evidence、BOT误根、custom/符号链接；入口→最终T及T→交接两种跨UTC+08日界 | 以R26.2唯一层级和最终T日期为准；默认/显式等价向下游传同一绝对evidence_root，实际child `--controlled-live-manifest`恰为其run下context。错误在activation/guard/attempt durable写前非零拒绝，三者及旧证据字节不变、controller dispatch/交易child/交易调用0；已知非法早拒还须账户读/reader child0。不挪T/续D/搬证据或放宽Rust检查，保留不覆盖/符号链接安全；不能用仅helper正例替代真实argv消费者 |
| RR26-02 | 严格N历史证明回归：原launcher正常完成前驱→新轮，Python准备/FINAL及Rust批准/Current/main/seed | 只有原Q/N合取成立才给N；当次资金/身份/终态另核通过才可准入到seed。动态前驱非历史常量仍通；不把本N用例变成人工/3统一前置，旧审计保留 |
| RR26-03 | 原launcher→control.run_live→同受核普通ELF→原supervise/collector产生CONTROL_CHANNEL族E，再经原资格消费者→新轮三槽；0942只读反例 | 禁网/无凭据隔离树保留编译期canonical绝对路径、源/制品与公开配置/activation/context，仅不挂载/proc；原PIPE及已核argv不变，真实固定输出/exit/EOF回执合格。随后在正常procfs隔离环境读原件、另批新身份走真实首读/FINAL/第二读/seed。不得直接调用supervise喂错manifest、mock资格/身份或加native旁路。0942仍缺证且非本族、三complete=false/PnL未知 |
| RR26-04 | 同一未修改实现，先用RR26-13人工A→B到seed；B由原producer正常结束，再原入口B→C，每步另批/双读 | B/C两个后继均到实际Python/Rust seed；每轮新身份/批准/attempt/实测K0，第二次只绑定B；B无祖先N/E也不堵C。不得mock正常终态、资格或改源码/fixture常量；旧批准/已用attempt重放不再交接/启动 |
| RR26-05 | Python和Rust分别错账户/chain/mode/地址/deployment、前驱activation/candidate、公配、新候选或声明 | 同类拒绝；不能Python通过而Rust默认旧run或忽略漂移；声明不能用0事件变空 |
| RR26-06 | 批准过期/有效期等号、换ID复用批准、旧祖先批准、同attempt再次提交 | 原过期/重放/漂移拒绝；不自动续期、换ID、重新首读掩盖，失败不清保护状态 |
| RR26-07 | 复用RR26-03真实生成的完整E正控，经原资格消费者逐项破坏有限副本 | stderr+0事件、假printer/错ELF/源码/release/argv、缺回执、截断/溢出/无EOF、额外字节、signal/forced cleanup及未知分支各单项坏时拒绝；正控须先确实E并可走新轮，不得用任意PROCESS_FAILED或人工“safe”充数 |
| RR26-08 | 当前Unknown/账差、未决或在途发送、未解释挂单/持仓/义务、身份不明、分页不完整或已知旧入口并发 | 即使有限人工确认或E声明存在也拒绝；N/E域有发送/风险事件或历史LIVE_CONTEXT_PATH仍不得取得E。人工不因旧LIVE_CONTEXT_PATH本身失败，也不能拿空事件覆盖当前native反证 |
| RR26-09 | 正常exit0但原终态不合格；ARMED、诊断HOLD、历史takeover_required分别与真实LOSS_LATCH/保护HOLD/other_hard_stop对照 | 不合格终态不得取得N；前三标签本身不否决合格人工/3，真实保护或具体状态不明则人工与N/E均拒绝，新ID/K0不清闩 |
| RR26-10 | 原账户锁/CAS竞争、前驱读回漂移、写确认/读回未知 | 最多一个新轮被接受，其他非零STOP；无覆盖/自动回滚/重复启动；生产durability仍未实测 |
| RR26-11 | 各轮不同首读K0，第二读/seed金额或身份不一致；合法/非法bps/B/mode/duration及期限 | 新轮沿原R截断/独立B/资金双门；漂移/过期仍拒绝，不补满期限；容量及参数化只做受影响回归 |
| RR26-12 | 原控制器/native拒绝输出和历史证据保存边界 | 沿既有RPC脱敏，不泄露认证URL；早退后旧ended/events/证据不变、没有补造零PnL/complete；稳定入口不依赖scratch主脚本 |
| RR26-13 | 独立合成0942同形前驱：旧非规范路径、PROCESS_FAILED/AUDIT_UNAVAILABLE、三complete=false/PnL未知、缺真实child argv/退出回执，N/E明确不满足；另给合格当次S3有限确认、机器事实、新批准与规范新轮路径 | 必须穿原CLI/launcher、实际Python准备/FINAL/control、Rust outer/Current/Q1及原seed，不mock资格/批准/身份或补旧证据求绿；首读/第二读/seed回执实存，激活前共同复核实际执行。原件0942只读引用，合成不是当前账户；若仍仅因旧路径/历史缺证/N/E门拒绝，则FAIL、目标未闭合 |
| RR26-14 | 复用RR26-13无N/E正控，在首检后、激活前逐项改有限副本：S3来源字节/hash/确认/有效期、声明、旧activation/屏障/直接前驱/候选；并测无资格字段attempt被B→C消费及祖先/重放/并发 | 无资格也必须完成共同首检及激活前复核；任一漂移/过期/当前Unknown均在激活写前拒绝，activation发布/guard轮转/controller dispatch为0，保留已发生只读及本地attempt证据；无漂移可到seed。B后继不回索A的N/E；无N/E不得用空对象/事故kind凑摘要，CAS/写结果未知仍STOP |

### R26.8 变更ledger、源码接缝与阶段交接

| 处置 / 来源 | 精确合同 | 验收 |
|---|---|---|
| 沿用，R25.2e及run4479旧范围 | S3/F2/A3/Q1、动态直接前驱、现有参数化/容量/新轮路径与发送门已属离线基线，不重建 | RR26-01/02/03/05/11/12受影响回归；旧结论不升格 |
| 解除，RFC V1.47 R26及已批准评估§0 | 仅人工/3不再统一依赖Q+N/E、旧审计/完整child退出/旧规范路径 | RR26-13必须原入口到seed，不补旧事实 |
| 保留，旧严格N/E和/2/legacy契约 | 严格历史证明和旧版本路由不放宽；0942仍不取得N/E | RR26-03/07；不给无证N/E、不混形降级 |
| 必须保留，原Current与本次C/E/F | 独立共同安全首检/激活前复核、attempt摘要与后继Current一致、账户锁/真实五元组/批准/CAS、当前反证STOP | RR26-04/05/06/08/09/10/13/14，C只认B |

**R26历史源码接缝（原行号，非当前待办）：** 原`btc5m_launch.py::_main:1921–1926`强制N/E、原`_prepare_startup_equity:1583–1597`强写predecessor_qualification、原`activate:1972–1979`把共同复核挂在资格分支；三处解耦已属run4489候选基线。当前`_read_predecessor_protection`/`_recheck_manual_inputs`保留独立共同复核，`_current_history_record`验证直接前驱A3/Q1/首读/dispatch/guard/activation摘要，不新加祖先资格前置。`btc5m_startup_equity.py::_scope/validate_final`、Rust `manual_restart_1d6a/{current_takeover,percent}.rs`已有动态Current及严格分流；`runtime_claims.rs::read_runtime_account_observation`→`runtime_claims/current_takeover.rs::qualify`及`startup_history.rs::reconcile_account_history`仍负责机器各腿、分页/声明/终态/份额。`btc5m_control.py::public_identity(...,live=True)`仍实际测候选/源制品，不用旧HEAD或S3自报身份替代；R27真实缺口仅见R27.6。

**R26原交付与非目标：** Design V1.59原producer→consumer/测试/制品闭包已由run4489在其候选范围验收；不成为R27待实施清单，不凭函数名断言Python-only，不机械沿用旧7生产+7测试+4制品或旧行数/工时；旧5文件、170–310行、8–14小时仅历史估算。不得为压行取消共同复核、seed或反控。不建第三类事故资格模块/凭证、runtime/恢复平台、registry/新DB/schema、全链重扫或无隐藏writer证明，不改平台/凭据/调度，不自动重试/清闩/交易。

T1 t_7fc0d9be/run4480、T2 t_492c3e40及t_d48add72 Design V1.59是R26历史来源；run4482 REVISE和后续run4489候选PASS各守原归属，RR26-01..14业务不改写。R26人工差量不再列本次待建。T2 RFC V1.51/SPEC V1.52/Design V1.60的B能力阻塞历史保留；本T1.x RFC V1.52/SPEC V1.53只收敛存在订单的旧约束/最小成功绑定合同，旧Design V1.60未同步。仍非全范围Implement就绪，须独立文档审查、主控决定T2局部续接及独立Design Gate，不直接Implement。旧FAIL/NO-GO与run4479旧范围PASS保留，账户NOT_ESTABLISHED、生产NOT_AUTHORIZED / HOLD；业务/构建/账户reader/启动器NOT_RUN，生产事实未改。

<a id="startup-equity-percent-r25"></a>
## R25：新轮实测资金百分比止损与配置合同（2026-12-03）

> 历史与现行复用边界：本节资金/期限/严格形状继续复用；人工/3按R26解除统一N/E历史前置和固定旧run/只接一次范围，保留逐轮批准/当前机器核验。下文当时待建描述只作历史，不据此重建已验能力，不改变旧验收结论。

**原T1版本与源码基线补充（历史来源，不代表run4379）：** BOT main为 `e27dd72d116bfc1d7bc3c424025773ebbcdf2d42`；本 run 实际模型 provenance 见本次 Kanban 交接，主模型 `gpt-6.1-sol`/`openai-codex` 传输中断后经 `zai/glm-5.3-flash`（429）转 `deepseek-flash`/`deepseek`。

### R25.1 来源、scope与优先级

原R25需求来源为 [RFC V1.40 R25.3c](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r25-current-terminal-takeover)及Pascal在t_dbf0157b确认的收敛：正式首读实测K0、2000bps、值守/期限可配，取消已结束旧13完整付款证明启动前置。不重选政策，不继承旧20 USDT总阈值，不填U=0/净额抵销或改旧账/原FAIL。原“仅1d6a到一次另批后继”是历史范围，现人工/3按R26可重复逐轮另批，不再统一要求旧N/E；每轮仍独立批准、双读/seed和真实直接前驱，不自动扩窗。

R25对显式新政策取代R24固定B准入、旧U剩余额度和首读前已知K/R；本轮R25.2e进一步取代R25.2a/2d中旧完整付款三读及相应批准/facts/seed硬绑定。旧R23全链/检查点/权限全集不恢复。保留正确现金baseline、旧claim不重计、B/K分离、原双读与seed、必要声明/归属/终态、当前待结算/可兑付风险/身份/路由、原锁/guard/activation读回/CAS/单次交接及未知STOP。其它路径/严格证明器不放宽；本次拒绝不得改走legacy。

当前ROOT main `cd95fc943ee5d6a4633ed10683757e7cab7903e3`、BOT main `56b44f883a9796f151f305b5e4fbbeff9a2cdcad`、gitlink一致。[t_790f0866/run4410](../../../data/reports/2026-12-04-btc5m-direct-local-landing/validation.md)已独立PASS_LOCAL_DIRECT_CTF_LANDING_ONLY/0open；direct/helper/四pin与离线receipt成果保留，不再列direct待实现。[t_ad1b2b65/run4411](../../../data/reports/2026-12-04-btc5m-real-cash-readonly/report.md)只是有界调查终结：完整proof0、PARTIAL1、CAPABILITY_BLOCKED12；当前native挂单/持仓/分页NOT_OBSERVED、余额不是正式K0。新差量是本轮有限接管及延迟旧款原消费链，非重做13调查；HTTP200空batch不作完整能力。历史FAIL与SUPERSEDED/DO NOT DISPATCH卡不改判/重派。

### R25.2 输入schema、派生字段及单一权威

配置仍为原单一公开JSON，不新增配置平台/外部服务。沿原strict JSON拒重复键及未知字段；新字段仅在下表路径允许，不准同义别名、静默忽略或环境变量覆盖。新策略意图、最终物化配置与旧配置通过字段组合判别，不用可自由切换的skip-check布尔值。

**本轮版本边界：** 下列政策/金额/模式/时间及身份绑定继续有效；凡标作旧v2的形状只描述既有严格付款分支，不是R25.2e新接管可直接提交的schema。新接管必须以原对象内同源、严格可区分的版本/形状承载R25.2e语义；具体精确键/版本已由T2按现树核定于R25.2e.2，旧T1未冻结状态只保留历史。不准把旧v2两proof键改optional、默认空集合、未知版本回退或复用旧成功摘要来开新分支。

| 精确路径/值 | 类型、单位、合法范围 | 权威/缺省/边界 |
|---|---|---|
| `controlled_run.loss_policy` | JSON string，唯一新值 `startup_equity_percent_v1` | 新政策显式opt-in，无默认。它与下行同时存在；其他字符串/null/仅一个字段拒绝 |
| `controlled_run.max_loss_bps` | JSON整数token，1..10000，含两端；1bps=0.01%，2000=20% | 拒bool、浮点token（包括2000.0）、指数、字符串、负数、0、越界/溢出；不把20解释成20%。本次请求2000，合法范围不等于全部比例已获生产批准 |
| `controlled_run.budget_usdt` | 已有正金额：JSON数值≤6位小数，或纯十进制字符串≤18位；≤1,000,000,000 USDT | 独立B，缺失拒绝；本次保留默认值为字符串 `"66.872000000000000002"`，即66872000000000000002 atoms。进入最终配置必须显式存在，不在读取后自动从K0填入。改B须另有明确批准 |
| `controlled_run.operations_mode` | string，`supervised`或`unattended` | 已有字段，必填无新默认；前者有人负责，后者无人值守，不新增值守监测服务。本轮DRAFT选supervised |
| `controlled_run.duration_seconds` | JSON整数秒，supervised 1..21600；unattended 1..86400 | 已有字段，拒bool/小数/字符串/负值/0/越界；端点可用，21601在supervised拒绝。DRAFT为21600秒/6h，无72h/自动续期 |
| `strategies.limits.max_loss_usd` | 最终派生JSON数值，正、≤6位USDT小数、≤1,000,000,000 USDT；atoms须精确等于R | 新意图中**必须缺键**，不是null、0或占位金额；首读后由整数R格式化生成，只读校验镜像，不是第二可调输入。最终缺失/不等/改写拒绝。旧绝对路径仍按原规则输入此键 |
| `strategies.btc_arb.order_usd`及`strategies.limits.{max_order_usd,max_market_usd,max_total_usd}` | 复用原类型/精度和`target≤order≤market≤total≤B` | 本次值及准入不变，不随K0或R调大；原dust floor、allowance/签名/fees/策略值保持 |
| `manual_restart_1d6a` | 原配置中唯一一次性批准对象；旧严格分支为下述v2，本轮按R25.2e.2已冻结v3严格形状 | 新意图不得伪造/放占位批准；最终必有。首槽缺数值批准不是通用live准入，controller/main/第二槽不得缺省 |

**阶段形状：** 旧controlled_run保持原3键，新政策仍5键，budget不得漏。意图无max_loss_usd/最终批准，仅原launcher准备段及原native首槽可读；无activation/CAS/交易准入。最终有派生loss及同源严格批准后才进入第二槽/preflight/controller/main/seed。旧v2按旧schema严格解析；本轮按R25.2e，不混形、不将不完整final退成意图重采样、不将意图喂通用live。首槽限同次原锁/固定目标，不加“跳过批准”CLI；T2落实内部typed接缝。

**既有严格付款v2批准的精确增量（本轮旧proof绑定已被R25.2e取代，其余语义复用）：** 复用一个对象、不新增manifest。以R24完整键集为基础删除old_risk_atoms（不准null/0）；下表描述旧分支，T2须按R25.2e同步新接管形状，不能原样携带旧proof必填条件阻断合法新例。

| 批准内键 | 类型/精确值或约束 | 绑定意义 |
|---|---|---|
| `schema_version` | string `btc5m-manual-restart/2` | 无此键的R24对象只可旧路径消费；未知版本拒绝 |
| `loss_policy` | string `startup_equity_percent_v1` | 等于同配置controlled_run.loss_policy，不能调用旧L−U分支 |
| `max_loss_bps` | 与公配相同的合法JSON整数 | 同值，不从R/K0反推比率 |
| `budget_atoms` | ASCII十进制整数字符串，无符号/空白/指数；0<B<2^256 | 等于既有budget_usdt精确解析结果，不用K0覆盖 |
| `operations_mode` | string，等于controlled_run.operations_mode | 同argv/activation/options读回 |
| `duration_seconds` | 合法JSON整数，等于controlled_run.duration_seconds | 固定一次窗口，不延长 |
| `started_at` / `deadline_at` | RFC3339 UTC（`Z`），精确到毫秒且checked表示 | `deadline_at=started_at+duration_seconds`；同controller/activation，不按第二读后now重算 |
| `startup_settlement_evidence` | 旧严格付款v2必填R25.2a对象；本轮不再是启动必需输入 | 本轮由R25.2e当前事实/人工确认绑定取代，不以伪空entries兼容；旧严格分支仍逐canonical同源解析 |
| `startup_settlement_facts_sha256` | 旧v2的真实付款facts摘要；本轮不再以此证明启动资格 | 旧严格分支保持重算；本轮仍绑定首读及当前核清事实，不沿用/伪造旧paid摘要，T2同步所有消费者 |

旧必填键集在v2中为：`old_run_id,old_risk_window_id,old_authorization_ref,old_candidate_digest,old_activation_sha256,account_identity,deployment_id,asset,candidate_identity,public_config_sha256,declared_orders,run_id,risk_window_id,authorization_ref,attempt_id,not_before,expires_at,known_entrances_not_concurrent,old_loss_latched,other_hard_stop,occupancy_known_clear,verified_evidence_sha256,cash_atoms,remaining_loss_atoms`。含其原严格嵌套schema：asset=`{collateral_symbol:"USDT",collateral_decimals:18,chain_id:56}`；candidate_identity仅binary_sha256；account_identity沿原PREDICT_FUN/56/predict-account及地址绑定。原短ID/64位小写hex摘要/有序不重复声明格式保持；新ID不得等于旧ID，attempt_id=run_id，绑定同一尝试。

`cash_atoms`就是K0（不另增k0同义键），`remaining_loss_atoms`沿原传递槽但在v2**只表示新轮R**，不再表示旧20−U。二者为ASCII十进制U256整数字符串；K0>0、R>0，checked范围内。`verified_evidence_sha256`绑定本次首读原回执及当前人工安全核对证据，不是旧snapshot/probe的签认。`public_config_sha256`仍采用原canonical公开JSON**仅排除此顶层批准对象**的摘要，包含派生max_loss_usd和5键controlled_run，避免自hash循环；最终全文件摘要仍按原public_config_identity.sha256绑定到candidate_digest/activation。不得从两摘要中任选一个跳过另一个，也不得因首槽配置摘要不同而把第二槽事实漂移忽略。

批准中的 `not_before/expires_at`仍为本次准入有效期，所有准入检查均须`not_before≤now<expires_at`；到expires_at等号拒绝。`started_at`在首读核清后、物化最终配置时冻结，并须在该有效期内；deadline按本次duration精确加出。第二读、启动、实际发送仍受原双时钟deadline；准备消耗计入已冻结期限，不因晚派发补满6h/24h。有效期不是可续的运行期限，真实上线单必须给定这两类时限，不能由配置模板自行放大。已开始运行不靠反复读取批准续期，原deadline及stop优先。

`known_entrances_not_concurrent=true、occupancy_known_clear=true、old_loss_latched=false、other_hard_stop=false`只是经当前事实及明确操作者核对后的输入断言，不是程序可自填安全事实；未知/矛盾拒绝。本轮不需旧U或已结束13笔完整付款proof，但R25.2e必要归属/终态、当前待结算/可兑付/占用与资金归属必须核清；不是删除U或proof字段就豁免。

**唯一权威与兼容矩阵：**

| 配置/入口组合 | 结果 |
|---|---|
| 无loss_policy且无max_loss_bps，非本次新政策 | legacy绝对loss原行为，不注入20%、不重写旧文件/事件；旧R24批准仍按原U及固定B，不因本节通过 |
| 仅一个新字段、非法/未知policy或rate；legacy对象夹v2字段 | 早拒绝，不fallback、不从金额反推率 |
| 新意图夹带可调max_loss_usd、K0或占位/旧批准 | 早拒绝；不先读后挑更有利值 |
| 新最终的max_loss_usd、remaining_loss_atoms、native params.loss任一不等派生R | 拒绝；不是取min/max或接受更小人为数 |
| 旧v2用于legacy，或本轮/旧严格分支缺各自最终批准却走controller/main/seed或第二槽 | 拒绝；仅限定首槽可缺数值批准，本轮严格形状须同R25.2e |
| CLI mode/deadline显式传入 | 必须与公配及最终批准相同；未传mode由公配生成，不让argparse默认unattended视作显式覆盖。缺mode/duration的公配仍拒绝 |
| 最终配置/二进制/来源版本/声明/身份/时间变化，或批准过期/重放 | 原严格拒绝；不得重新计算K0/R掩盖漂移或换ID自动重试 |

新政策分支不再把launcher旧`MAX_LOSS_ATOMS=20USDT`当绝对上限；其有效loss唯一为本节R及原公开金额可表达边界。旧路径保留该限制。允许配置比例并不授权任意B/比例/期限，实际批准与最终配置必须一致。

<a id="r25-cold-payment-evidence"></a>
### R25.2a 历史冷付款准入及保留证明功能：有限输入、读取和三读合同

**历史准入与保留证明功能的效力。** 本轮R25.2e已取代本节旧完整付款输入、三个冷消费者重验及批准/seed成功绑定，以下不再是本轮启动硬前置或待补证任务。原严格证明功能若被调用，其完整性/付款标准、精确schema/预算/拒绝均不放宽；本轮不以空集合伪满足，不把人工确认改名为VerifiedStartupSettlements。以下三读/付款facts是历史路径，不得与R25.2e同时强制生效；原当前账户核对、必要历史、commit/去重/未知拒绝仍保留。

**producer和信任。** 未来操作者从原兑付操作记录/场馆领取交易详情取得确切付款tx，保存该tx的公开链交易/收据导出于原受控evidence目录；producer固定为`OPERATOR_REDEMPTION_RECORD`，表示人工汇编定位而非native已证。不得从买入成交tx、`claimed_win`、余额差或零余额猜付款tx。来源缺失/不明即拒绝；本阶段不生成真实tx/block。Python在原owner/no-symlink/受限相对路径边界读源文件并核SHA；native不信导出中的付款结论，不打开这些路径或访问浏览器，而按下列定位通过原RPC重新核真实收据。人工资金归属签认仍不构成付款豁免，不防恶意可信本地owner，也不主张全局writer证明。

**跨模块精确schema（无别名/额外键/重复键）。** 原安全事实输入升为`btc5m-restart-safety-facts/2`，保留原全部必填键和严格嵌套（Design R25.3列举），仅新增必填`startup_settlement_evidence`；v1不得被R25新分支静默接受。最终批准仍`btc5m-manual-restart/2`，在R25.2的精确增量上新增同名必填对象，legacy不接受它。该对象精确键集：

| 对象/键 | 类型/约束及事实权威 |
|---|---|
| 顶层 | `{schema_version,chain_id,account_identity,deployment_id,collateral_contract,ctf_contract,sources,entries}`；schema_version=`btc5m-startup-settlements/1`，chain_id整数56，account_identity沿原严格对象；部署/账户与外层安全事实或批准及真实trader逐项一致；合约为原部署direct USDT/CTF地址，不能自由选route |
| `sources[]` | 0..16条，精确`{producer,path,sha256}`；producer如上；path为原evidence目录内≤240 UTF-8字节相对路径，无绝对/父路径/链接/重复；sha256为64小写hex。每条必须被entries引用；空entries时sources也为空。来源只供追溯，不作为到账事实 |
| `entries[]` | 0..16条正兑付token，精确`{market_id,condition_id,yes_token,no_token,token,inventory_atoms,payout_millionths,payout_atoms,payment}`；按token数值升序，token/condition各唯一；必须exact等于本声明Final完整净量中经原官方Confirmed解释得出的全部正兑付token，不得省/多/重复，无正兑付才允许空 |
| 市场/数量/官方结果 | market_id为正u64整数token；condition_id非零`0x`+64小写hex；YES/NO有序且不同、token属其中；token/份额/金额均原U256十进制整数字符串；inventory_atoms>0为原Final历史买卖净量，不能取requested/毛量。payout_millionths为500000或1000000整数，payout_atoms>0等于原`claimed_win`精确向下乘积；这些只是期望值，须native重新绑定market/category、condition/ordered pair/结果/净量，不等于收据 |
| `payment` | 精确`{source_index,tx_hash,block_number,block_hash,transaction_index,cash_log_index}`；source_index为sources有效非负整数下标，tx_hash/block_hash为非零`0x`+64小写hex；block_number为1..u64::MAX整数；transaction_index/cash_log_index为非负u64整数。是付款收款腿的定位，不是成交腿；同(tx_hash,cash_log_index)不得被重复分配；同一块/tx可含不同且可唯一归属的token |

非负整数一律原JSON `[0-9]+` token、checked解析，拒bool/小数/指数/字符串；U256字符串为`0`或非零开头数字串，禁止符号/空白/前导零/溢出。原账户/地址格式保持；合约地址比较按原native Address精确值，不进行隐式换链/route。固定集合仅涉及本声明所需净历史，最多32个非零净token（包括零兑付）；净量为0的已清成交不制造兑付条目，但原逐单核验不省。零兑付沿原Confirmed结果核验，没有payment或收入条目：须额外核REST缺失token的固定块链余额为0或恰为该净量（原无价值库存规则）；后者标作无价值残留，不能称burn/链上空库存。正兑付token当前固定块余额必须为0；0只证明无持币，不证明burn或到账。所有原REST空positions/open_orders及未知占用拒绝保持。

**有界读取。** 按payment.block_number分组；一个付款块b仅查`(b−1,b]`，左右为b−1和b的真实header/timestamp/USDT balanceOf(owner)，由native读取并检查parent/canonical/chain/账户/route。不得让人工填写左右现金；b必须不晚于该消费者原固定当前块且timestamp不倒退。左hash由b.parentHash取得并与独立左header匹配，右hash须等于locator。balanceOf用原`ChainRead::call`在明确历史块号执行，缺archive状态/不支持该路由拒绝，不用latest代替。原`prove_cash`用这两个锚点、由原历史/官方绑定的CashTarget和同块其它指定targets核验；`other=[]`，不接受人工“其它流”配平，未归属owner USDT流即拒。每组原主target的payout及全部claims必须实际Some且与各locator的tx/block/index/金额完全相同；不能将该算法允许的“无payout但delta=0”当成功。保留原helper USDT/CTF→代理→owner、单indexSet及份额转出/burn/实付严格绑定；R25.2d另准标准direct三腿，不套代理五腿/六腿；R25.2b只替代helper“整个receipt每类腿单例/批量不扩算法”的限制。neg-risk/yield/wrapped、目标分笔不齐/跨块付款/双token同condition等非本修订目标仍拒绝，不借批量支持扩大route或历史集合。

下表全是硬上限（同时适用，超限前停止新请求，失败不重试/换集合）。三次消费者的每读硬上限相同，整次尝试累计至多为三读之和；不以每块预算重置集合总预算。任一冷消费者超限则该尝试STOP，不进入下一槽/seed成功态。

| 度量 | 单集合/单冷消费者上限 | 整次尝试上限（2槽+seed） |
|---|---|---|
| 输入 | 集合canonical+LF≤32768 bytes；安全事实文件≤49152；完整首槽帧≤65536；final公配≤131072；原更严读限仍适用 | 仅同一冻结集合，不拼接新集合；两个source清单联合去重后≤16个文件、各≤1048576 bytes、总≤4194304，只Python原受控本地读；同path不同SHA拒绝 |
| 正兑付token/付款块/端点 | 16条/16个不同b/≤32个不同历史端点；每组span恰1，不查组间区块 | 同一组定位三次复核，最多96次端点实例；不跨组连接到当前 |
| 历史header响应 | ≤192次，含初取/原census/派生后及最终canonical复读 | ≤576次；每一次复读仍计RPC/字节 |
| 候选交易/收据 | 所有付款块累计≤2048 tx；batch及single解码收据条目合计≤4096，所有tx均须两路exact完整一致 | ≤6144 tx实例、≤12288收据条目；原单组32候选块/2048tx/4096收据限制同时保留 |
| 日志 | batch+single全部日志累计≤32768，不能仅数命中owner日志 | ≤98304；额外/重复/null/缺失/截断/removed等仍拒绝 |
| RPC和响应字节 | 新有限核验（含锚点、派生、补核库存）≤2400请求；单原始响应≤1048576 bytes，累计≤33554432 bytes；所有尝试在首次交接前计数 | ≤7200请求、≤100663296 bytes；失败/取消仍保留已消耗计数；原普通账户读取预算另沿原合同，不能以本额度豁免 |
| 时间/并发 | 全集合核验含锚点/库存/解码≤60s单调时间；每组原prove_cash≤20s；headers并发≤8、single receipts≤4、组串行 | ≤180s有限核验；均包含在原每槽≤300s及seed原更严期限内，不另加等待额度；900s年龄/原skew/deadline/有效期保持 |

请求/响应/条目/时间预算由native私有启动scope统一持有；仅原同scope历史尚未commit的启动读启用，同run合法commit后无论普通snapshot调用是否传closed均按原基线复用、不重读该集合，pending/异scope不得当commit；完整`cash_census`、token派生、owner逐腿现金归属与左右余额等式不放宽，只允许R25.2b的冷启动批量归属差量，不复制整套证明器。原RPC接缝只在此scope启用限长流式响应解码和累计计数，普通runtime路径仍原算法/解码/错误优先级；原HTTP client/端点/凭据不改，方法前门仅允许R25.2c冻结的cold code窄增量。测试替身也必须走计数和相同解码规则，不能跳过累计预算。无需全局census/writer服务、自动搜索、磁盘收据缓存或第三reconcile。不能一次收完巨大body再称已限长。

**三读绑定/审计/拒绝。** 首槽安全事实和stdin携带完整对象；`settlement_set_sha256=SHA256(canonical(object)+LF)`。物化时把同一对象放入唯一final批准、原准备记录保存集合SHA/来源SHA及首槽摘要，再由原verified_evidence/public_config/candidate绑定。第二槽和main/seed只从该final raw构造opaque请求，重新核同一历史集合，不需第二stdin或路径读取；三个冷context的`VerifiedStartupSettlements`只对当前identity/声明/attempt/集合摘要/原固定block范围有效，不序列化为可复用成功许可。原reconcile内部restart_preparation回执两阶段都增settlement_set_sha256、settlement_facts_sha256及完整settlement_facts；事实对象按下段精确schema重算，不能只写不可复验的SHA。三次结果的付款事实必须exact一致；final批准的startup_settlement_facts_sha256等于首槽settlement_facts_sha256，第二槽及seed均重算比较；当前读块/时间合法可不同；seed在commit前核final集合和当次事实，旧已付不再记I/opening_claim_cash。原STARTUP事件schema不加键，审计由final对象、准备记录、两回执、原STARTUP baseline交叉复验。

**跨语言事实对象。** settlement_facts精确键集为`{schema_version,settlement_set_sha256,binding,old_target,paid,zero}`；schema_version=`btc5m-startup-settlement-facts/1`，binding沿原首槽的`{run_id,risk_window_id,authorization_ref,attempt_id,candidate_identity}`，old_target精确为原5个`old_run_id/old_risk_window_id/old_authorization_ref/old_candidate_digest/old_activation_sha256`。paid按token数值排序，每项精确`{market_id,condition_id,yes_token,no_token,token,inventory_atoms,payout_millionths,payout_atoms,oracle_status,trading_status,outcome_status,tx_hash,block_number,block_hash,transaction_index,cash_log_index,left_anchor,right_anchor}`；前述字段规则不变，三status必须等原strict官方结果，不能自报Confirmed。每anchor精确`{block_number,block_hash,timestamp,collateral_atoms}`，timestamp为非负u64整数秒、collateral_atoms为U256字符串，均由真实native读得；不含本次当前观察时间/当前块。zero按token数值排序，每项精确`{market_id,token,inventory_atoms,payout_millionths,chain_inventory_atoms,oracle_status,trading_status,outcome_status}`，payout_millionths固定整数0，chain_inventory_atoms为当次固定块余额；不带payment/收入字段。所有键均必填，数组不得重复/排序后去重；对象canonical+LF≤32768 bytes，settlement_facts_sha256就是这些字节SHA。空正兑付仍须覆盖所有适用zero，不能跳过集合/身份/历史完整性。只作本次启动审计/摘要，不作下一次启动可复用成功许可。

缺材料/超限/不存在收据或付款/官方Unknown/不支持路线沿原不完整或读取typed出口拒绝；身份/净量/结果/tx/block/log/现金delta矛盾沿原冲突出口拒绝；配置载体/集合SHA漂移沿RESTART_APPROVAL_DRIFT，过期/重放沿原专用出口。不新加stop reason，不把source file hash匹配当到账。缺/错token、金额、账户、范围、源改、重放以及任一读缺实付，均不得发activation/CAS/controller；seed已进入controller后失败按原停止，不能谎称此前0controller或自动补发。

<a id="r25-batch-redemption"></a>
### R25.2b 完整批量代理兑付的归属合同（2026-12-04，T1）

**历史阶段及保留功能。** 本节/R25.2c严格helper证明语义保持；原T1/R2的“未实现/剩余6/待Gate”和下表GREEN待办均为历史。当前direct/helper/四pin已独立落地，非本次重做清单。旧证明三读启动义务由R25.2e取代；helper五/六腿route≠owner不得套给direct。

**范围和效力。** 本节仅取代R25.2a及历史Design V1.47中“冷启动只能原redemption_leg整receipt各类腿单例、不改归属算法”的约束；其它K0百分比、两reconcile+seed、schema/事实摘要、原单块读取及累计硬预算均不变。仅当前R25未commit冷scope可消费新的批量归属，legacy/普通runtime/R16/R22及其原错误首因/范围/现金等待不得自动换算法。T2须明确私有接缝和G3/受影响测试，不新增公共开关、wire、凭据、依赖、端点或预算，不重建ledger/启动框架。RPC方法仅R25.2c列出的cold `eth_getCode`窄例外；T1不实现候选算法。

**真实输入与native RED。** 下表原文件相对`data/reports/2026-12-04-btc5m-r25-payment-locators/evidence/`，末行相对`data/reports/2026-12-04-btc5m-r25-account-readonly/evidence/`。每份读取pointer指向的**完整receipt**，不裁剪logs；这些是7条locator，不是全部13条claims到账。原review SHA与locator-index SHA见RFC R25.3a；[逐字抽取与输入manifest](../../../data/reports/2026-12-04-btc5m-r25-batch-redemption/evidence/t1-4394/input-manifest.json)记录原文件/抽取段/receipt的SHA、tx及数量。原`runtime_claims.rs` SHA=`b3087b4800b35e3dd378a37193e3842e4275dd97248b14dedf8c1c651aa9e929`，606–657原函数未改；在scratch faithful extraction中执行原函数/原ABI/原parser，7测试均`Conflict("REDEMPTION_LEGS")`，cargo locked/offline、bwrap禁网、独立target，native exit101、0 passed/7 failed。[命令/边界](../../../data/reports/2026-12-04-btc5m-r25-batch-redemption/evidence/t1-4394/native-command.json)与[输出](../../../data/reports/2026-12-04-btc5m-r25-batch-redemption/evidence/t1-4394/native-output.log)实存；此原函数级RED的parser header上下文由receipt身份构造，RED断言的locator是待证明候选；不声称运行了原BOT全crate消费者/完整prove_cash、独立链header/历史余额或当前账户核验。初次cc链接setup失败单列，不计RED。Developer开始修改前须在其最终基线内重现同一缺陷，不能以T1抽取试验代替原实际消费者回归。

| market_id | 原文件 # JSON pointer | 原文件SHA-256 | 完整日志数；sent/burn/paid/funded | 候选五腿logIndex：S/B/C/R/F（非唯一性结论） |
|---|---|---|---|---|
| 4770752 | `rpc-035.json#/result/80` | `eea7ed6026001a5a453c20ee3977e681111b5c75baccda0f6be320873f72e240` | 168；1/22/30/1 | 1151/1152/1153/1154/1155 |
| 4772289 | `rpc-143.json#/result/52` | `2109af0b7f75bf98fb0b5d562150e4a7ca73af48a68a49cef708e557ddd7f887` | 180；1/27/30/1 | 2283/2284/2285/2286/2287 |
| 4822176 | `rpc-076.json#/result/44` | `4fb7a7d51bc987aa4567e1f1fe623a73ff871351b2a60f2bd26fcb9c1b89f337` | 174；1/25/30/1 | 959/960/961/962/963 |
| 4846323 | `rpc-190.json#/result/42` | `52b1912976316d0ce39ea0f48fb5229a788521600d5fd5ecab0ee692b5d4f08f` | 171；1/22/30/1 | 653/654/655/656/657 |
| 4869652 | `rpc-178.json#/result/24` | `2d0c53d724d8e44ae2cf022bbb2ad5b4e49060b7145d81581eb22436764cdddd` | 180；1/27/30/1 | 474/475/476/477/478 |
| 4870190 | `rpc-165.json#/result/37` | `32aab0e967cc2b76aa32d2064827c1c1cd63048d0ad7ff0c4a09d5db43a3fd74` | 171；1/27/30/1 | 3312/3313/3314/3315/3316 |
| 4876308 | `known-payout-01.json#/calls/1/result` | `b839d11d384b39735d2b3e73dbfece66c282374a84cfdf502c10f0db8d52f140` | 171；1/22/30/1 | 658/659/660/661/662 |

owner=`0xfc9eb66e6f22f96608058c0a711ed048eed8c2e2`，观察到的route=`0xfca64d34859b120c36426d41f941e708ea47cbec`，CTF=`0x22da1810b194ca018378464a58f6ac2b10c9d244`，USDT=`0x55d398326f99059ff775485246999027b3197955`。地址是此反例身份，不是新增自由配置/普遍授权。局部五腿金额各等于目标期望且route整笔USDT、目标token的净变化为0；[完整raw ABI普查](../../../data/reports/2026-12-04-btc5m-r25-batch-redemption/evidence/t1-4394/raw-census.json) SHA=`3353515d7d3de0bf7d5aa0c3e4785f9c84069f84db2669b10fcc10109194ac44`仅为描述性复算，**没有实现新归属算法或证明唯一性**。例如4870190内另有同额CTF付款8次；不能把这种竞争先删掉再称唯一。

**必须可执行的判定规则（必要条件合取；候选存在不等于通过）。**

1. **原完整性先行。** 保留同一交易的全部receipt logs及batch/single两路exact核验、成功status、chain/tx/block/transaction_index/canonical/removed和ABI严格检查。事件身份为`(chain_id,block_hash,tx_hash,logIndex)`，不是数组下标；logIndex全receipt唯一，重复即冲突，不能去重后接受。可按规范logIndex排序数组，但不得改写链上index或只保留目标邻段；位置重排不应改变结论。
2. **独立权威绑定。** 原Final历史净份额Q和原官方Confirmed计算P均为正、checked U256；market、condition、ordered YES/NO、目标token/indexSet、原direct部署与实际账户一致；原getCollectionId/getPositionId的token派生核验不省。每个目标只支持单indexSet=1或2、parentCollectionId=0、非neg/yield/wrapped。本helper分支route不同于owner/0/CTF；R25.2d标准direct明确以owner为redeemer，不从局部同额腿反推condition/token或官方结果。
3. **五腿只是候选。** S为CTF `TransferSingle(owner→route,token,Q)`，B为同CTF `TransferSingle(route→0,token,Q)`且burn.operator=route，C为USDT `Transfer(CTF→route,P)`，R为同CTF `PayoutRedemption(route,USDT,parent=0,condition,[indexSet],P)`，F为USDT `Transfer(route→owner,P)`且其身份exact等于locator；各腿独立、非零、资产/emitter/方向/金额精确。S的operator须等于route（仅本次已观察direct单腿形状），不能忽略或用operator代owner。目标部分/分笔/聚合替代五腿不在本次支持范围；不将多个小额凑成目标腿。候选须与已核direct调用的因果次序一致；对本次观察形状要求`S.index<B.index<C.index<R.index<F.index`，不要求相邻。次序/同额各自只是必要条件，不证明这些日志属于同一次调用。
4. **完整竞争闭包。** 对同receipt所有可能争用S/B/C/R/F的用户、condition/token/indexSet、route、USDT入出、burn和TransferBatch元素构造竞争约束；不得先按owner/condition或目标金额截掉竞争者。batch须严格解码ids/values/长度及重复ID语义，元素以`(事件身份,元素下标)`保留容量；不能因目标本身用single而忽略其它用户batch，不能把一个batch元素反复使用。其它condition不能借用目标token/burn，现金腿无condition字段，不能因此擅自排除竞争。无法确定的相关竞争保留为未知/可能分配；不能假设他人的官方结果、初始库存/现金为0或一律采用目标的五腿形状来制造唯一解。
5. **唯一性是充分论证的验收，不是greedy选择。** 定义A为在完整输入与已经独立证实的合约/调用事件语义下，满足身份、资产、数量、因果关系和守恒的全部合法归属解释；每个解释中一项资源最多给一笔核销。仅当A非空、每个解释中目标都完整存在，且目标的`(S,B,C,R,F,token,condition,route,Q,P)`投影在A上恰为同一项，才可称唯一。无解是冲突，多个目标投影/有解释可不归目标/证据不足以封闭A则不可证明，沿原typed拒绝，不按首个、最近、最小index或等额tie-break。其它用户间无关排列若不改变任何目标及资源容量，不必强求全receipt排列唯一；但须证明不影响，不能过滤掉竞争再断言。有限匹配/约束检查可由Design选等价确定性方法，不要求暴力枚举；超原预算/时间时拒绝，不截断解空间当唯一。
6. **守恒不能相抵冒名。** 在涉及目标的route/token/现金竞争闭包内逐资源核Q消耗、burn及R的P、CTF付款和route出款的非重叠覆盖；原完整receipt中的其它流必须得到可复验解释或保持可争用，不能以整笔净额0、跨owner/condition/token/tx配平取代逐腿归属。任何无法解释且可能改变目标归属的流使目标不可证明。其后仍须原完整付款块owner USDT逐腿归属、`other=[]`、每组主payout及claims全Some/locator exact、左右真实余额等式与canonical复核；route级净额0或目标五腿等额不代替这些检查。所有累加/减法/乘积/计数checked，溢出/下溢拒绝，不饱和或浮点配平。
7. **至多一次核销。** 同receipt多个targets联合检查资源互斥，不能各自helper成功却共享同一burn/CTF付款/R/owner收款；同`(tx,cash_log_index)`跨集合条目、重复receipt、已核成交腿及原claim已记账集合均维持原拒绝。不允许靠重复去重吞掉反证。原两槽+seed是独立只读重验同一事实，不是三次记收入；原commit后历史复用、opening_claim_cash=0、旧付款留K0且不进新I全部不变。证明失败不得返回部分Verified/stage/commit或新可交易余额。
8. **证据不足仍拒绝，R2补足真实语义。** T1时只有不带原owner的B/C/R，故不能以等额五腿封闭A；此历史判断保留。R2的R25.2c给出独立部署绑定的helper owner事件和delta结算语义，允许按该语义封闭经济归属A，不要求物理可互换atom标签唯一。只有满足R25.2c全部约束者才可进入新分支；缺/错语义、存在另一经济归属或超限仍拒绝。余额、人工签认、locator/SHA单项仍不替代；不授权trace、任意代理支持或新增schema/总预算。

**历史B25最小正负矩阵（run4394/4396时点义务，未变证据复用）。** 当前本地成果见R25.1，不重列候选GREEN待办；原严格证明验收保留但三冷完整旧付款启动义务被R25.2e取代。原private完整raw/native判定强度保持，不以裁剪receipt/纯Python/helper代替。

| 编号 | 输入/变更 | 必须结果 |
|---|---|---|
| B25-01 | 上述7份完整raw参数化；先在原基线运行，再运行候选 | 原基线native RED须命中REDEMPTION_LEGS，不得0 tests/setup错误冒充。候选逐条给第1–8项证明/反例；能唯一证明者返回精确F/indexSet，仍不可证明者明确拒绝及最少补证，不将7个局部候选报为7个完整PASS |
| B25-02 | 可证明的同condition/同token多用户批量，另含其它condition、无关/有竞争重复金额和非相邻日志 | 至少一份完整非空批量正控实际通过新归属+原现金证明；保留其它用户和batch，不因整笔burn/paid多条一律拒绝。正控须有可核唯一性依据；真实raw不足时用明确标记的有因果依据fixture补正控，不冒充raw已证 |
| B25-03 | 两套同额可交换目标腿、两个target争用同一B/C/R/F、同locator重复/已记账/重复receipt或logIndex | 多解/资源重复拒绝，不能按相邻/先到/金额挑一条；无关同额只有经第5项证实不影响目标才可通过 |
| B25-04 | JSON logs数组重排但规范身份不变；另改真实index制造逆序/重复/不合法因果关系 | 前者规范化后结论与身份不变；后者拒绝。排序不是新因果证据，不以改index配出正例 |
| B25-05 | 单独改owner/token/condition/ordered pair/indexSet/route/emitter/USDT/parent/payout/净Q；±1atom、零金额、route为owner/0/CTF、operator不符 | 每项独立负控拒绝，不借同条件他人/其它condition同额替换，不以定位索引绕过绑定 |
| B25-06 | 缺S/B/C/R/F任一；错误burn方向/数量、额外竞争burn、batch含目标/竞争token、ids/values不齐或重复元素 | 缺失/冲突拒绝；竞争batch不能静默忽略，目标不支持batch不得被single子集绕过。普通他人batch合法且不影响目标不应无理由阻断 |
| B25-07 | 目标局部五腿齐/整笔净额0但有未归属owner现金、另一route付款混入、伪左右余额/档案缺失、header/双路receipt不一致、removed/status0 | 原完整census/owner现金/余额/canonical门继续拒绝，不以新归属替代原证明器其它部分 |
| B25-08 | 完整竞争的另一合法解释/未知调用语义；checked数值溢出；原集合/RPC/块/日志/字节/时间上限+1 | 歧义/不可证明或原typed超限拒绝，无截断搜索/饱和/预算重置/本表外RPC（仅R25.2c的code例外），无部分成功 |
| B25-09 | 原两独立冷槽+seed消费同一非空可证明批量，第二槽/seed独立缺腿/歧义；commit后再次观察 | 三读事实/SHA一致、旧到账只留K0/P初值0，commit后无重复历史读/新I；第二槽失败0activation/CAS/controller，seed失败原停止且0新交易/补发，不伪称0controller |
| B25-10 | 原单例冷正例、legacy/普通runtime/R16/R22与原claim/现金等待消费者 | 未变路径算法、范围、优先级和风险政策保持，不能通过全局放宽redemption_leg附带开启新runtime能力；按最终Design受影响集合定向回归，不重跑无关全集 |

T1交付为本合同及原函数级RED；未来GREEN必须由developer和独立Validate分别按最终源码/输入身份实际运行。没有唯一性证明时结果是明确不可证明而非开放的“可放行”政策；缺其余6条定位仍阻断完整集合资格，不影响本次交Design。无本卡生产账户/RPC/认证/DB/activation/guard/交易/服务/调度执行授权。

### R25.2c 经真实helper语义绑定的有限批量证明（2026-12-04，R2）

本节保留R25.2b第3–8项严格证明方法及来源，不撤销完整性/唯一/守恒/容量；不是R25.2e本轮接管的完整付款前置。历史来源为RFC R25.3a/Design R25.C所指Sourcify完整JSON、7笔calldata/历史code；owner事件来自完整receipt，不是人工新字段，运行期不取calldata。

1. **固定部署语义。** 只支持chain56 direct USDT/CTF与helper `0xfca64d34859b120c36426d41f941e708ea47cbec`；按指定付款块核helper/CTF runtime原始bytes SHA-256分别为`8cfc20674e151c598ce69653c55e0ac1bce6ca7e939776dad931b256d967ec2f`、`2616346bc0ddba69ac455ba7b2e404b659e1022b3309ea471bcf777efea09ba1`。固定常量来自已复核的源码/runtime绑定，不从输入自报hash或地址选信任根；不支持proxy/delegatecall/其它版本。原canonical付款块复验包住code读取，空代码/错链/错块/不匹配/不可读拒绝。原可信RPC与canonical视图边界沿用，不冒充state trie proof。
2. **owner终结证据。** 完整严格解码helper `CTFAutoRedemptionHelper__PayoutRedemption(address,bool,bool,bytes32[],uint256[],uint256[],uint256[])`，topic0=`0x8590336ea0cbbbffdaec9cd96928f5088e8675594ded91e1a67455c355f70cb8`，恰2个topics、indexed owner规范零填充；flags两者false。四数组非空等长，indexSet为1/2，条件/position重复或ABI非canonical/offset重叠/尾随/截断拒绝。目标owner+condition恰有一个事件和一个array位置；目标请求只能单condition，数量Q、payout P、indexSet及F locator全等原独立期望。helper事件不能代替真实S/B/C/R/F。
3. **完整串行请求与竞争隔离。** 已核helper源码175–227/306–377先从该user转入有序token量，顺序调用各condition的redeem，用本次collateral delta累加，只向该user付合计，随后发终结事件；CTF276–322先烧当前余额、付款、再发R。对完整receipt全部helper请求段及相关Single/Batch元素/USDT流校验此有限语法，保留他人多condition/同额/非目标事件，不从邻接或金额择腿。允许合法他人多condition的有序TransferBatch和总额付款，逐元素不可复用；目标仍仅单condition五腿。未支持flags/调用形状且可能竞争、额外/缺失/跨段借腿、污染相关流均拒绝。具体确定性解析和唯一性证明由Design R25.C冻结。
4. **经济归属与守恒。** helper的H绑定实际user和逐condition delta；F必须等请求payouts checked合计，C/R逐condition相等，目标B=S=Q、C=R=F=H.payout=P。CTF按余额烧毁，不能在目标B>Q时把额外储备兑付认作该owner；他人储备不假定0。经上述约束，不同user即使同额也有不同H和不交叠请求资源，不能交换。route已有现金不改变本次redeem余额差与user支付义务，因此不要求给每atom贴来源标签；如果存在不同目标经济投影则仍不通过。原owner整付款块逐腿核对、`other=[]`、真实左右余额、原token派生/官方结果/净量/交易来源及allSome义务原样执行。
5. **读取差量和旧路径。** 未来仅active未commit冷scope可在原`rpc`增加`eth_getCode`，精确helper/CTF地址、明确已核历史付款块、无latest或自由地址；每个拟证明目标交易各2次，全部集合至多32次/每冷消费者、96次/尝试，均算入原2400/7200请求及原单响应/累计字节和60s/180s，不新增额度。超界不发下一请求，失败不退款/补读/换节点。无helper批量语义时不得回退宽松五腿；既有原singleton cold、legacy/普通runtime/R16/R22沿原算法与首因。原两独立冷槽+seed和commit后免读不变。

**历史B25矩阵增补（run4396时点，原B25-01–10不删除）。** B25-01当时七份真实raw均有可实现的精确六腿路径，预期新归属函数逐份返回原cash index，而非“七拒绝也签修复”；完整cash proof须有原生非空正控，真实七份的header/余额/全块上下文未在当时验证。B25-02必须包含他人真实多condition Batch、同额user和目标不在首尾的正控；B25-03的同额本身不是歧义，错归owner/跨请求交换/复用任一资源才拒绝。B25-05/06另逐项注入错helper emitter/runtime、缺/篡改H、flags、数组长度/condition/indexSet/amount/payout、重复H/元素、非canonical/截断ABI、跨请求借腿；B25-07保持全收据污染和原census/余额反例；B25-08补冷code预算及inactive方法拒绝；B25-09/10原Design定向三消费者和旧runtime不获得批量能力的判据保留，但三冷旧付款启动义务由R25.2e/N25取代。历史当时只做语义/静态审查、native GREEN待后继；当前已独立本地PASS见R25.1，未变严格证明器/原证据复用，不用旧未来式重派。

<a id="r25-direct-ctf"></a>
### R25.2d 标准direct CTF三腿与原证明器合取（2026-12-04）

**保留功能与历史输入。** 来源历史RFC V1.37 R25.3b；标准direct/helper已独立落地见R25.1，不再列实现待办。本节严格证明标准不改普通runtime/R16/R22；第6项及DCT25三读旧付款启动义务已由R25.2e取代。父run4405全13 locator、新6完整receipt来源/pointer/SHA见[历史输入审计](../../../data/reports/2026-12-04-btc5m-direct-ctf/evidence/design-4406/input-audit.json)；4694431旧RED=`Ok(None)`/exit101、0passed/1failed原样保留，不以本地PASS覆盖历史，也不把receipt归属当完整真实cash proof。

1. **独立绑定不变。** 官方Confirmed及Final历史净量先确定`(market,condition,ordered YES/NO,token,Q,P)`，Q/P>0，原direct部署USDT/CTF且非neg/yield/wrapped。单indexSet∈{1,2}，parent=0；原getCollectionId/getPositionId必须得到同token，错有序对/indexSet不能由目标自报修正。正兑付零库存、单付款块真实余额和allSome/locator核对不省。
2. **标准direct恰三项独立资源。** B为CTF `TransferSingle(operator=owner,from=owner,to=ZERO,id=token,value=Q)`；C/F为USDT `Transfer(from=CTF,to=owner,value=P)`；R为CTF `PayoutRedemption(redeemer=owner,collateralToken=USDT,parentCollectionId=0,conditionId=condition,indexSets=[indexSet],payout=P)`。规范身份分别唯一，`B.index<C/F.index<R.index`；C/F只占用一项资源、cashIndex就是它的index。不存在owner→owner转入S、helper H或第二笔中转付款，不得伪造。全部ABI严格decode/re-encode及全receipt身份检查沿既有严格规则；目标拆分/多indexSet/Batch/多条候选/重复R或缺腿不可拼凑成功。
3. **全竞争和唯一核销。** 固定CTF源码的标准direct串行语法闭合所有相关burn、CTF现金及R，再按owner+condition绑定目标；不是先筛目标金额/他人。其它用户同tx/同condition/token/同额，只要独立合法段不争资源可存在，不要求他们余额初值0，也不将其现金/R分给owner。不能解释的CTF价值事件、跨段借腿、unknown代理/flags/mixed helper+direct相关流拒绝，不为该最小分支扩通用代理或多indexSet算法。多个targets同receipt联合占用B/C/R；C/F同时是direct收入定位但不能给另一target、成交other或历史claim再次核销。合法两个独立direct targets可分别成功，共享任何一腿均拒绝。数组重排不改规范index则结果不变，改index逆序/重复/removed/status0仍拒绝。
4. **原证明合取。** 新结果仍仅为原`(cash_log_index,index_set)`；其后原prove_cash完整块census、batch/single exact、全部owner Transfer逐腿与known-other互斥、`UNATTRIBUTED_CASH`、`other=[]`、claims全Some/max_extra、token derive、真实左右USDT余额等式与canonical后验、check_paid的tx/block/transactionIndex/cashIndex/金额全部继续执行。新三腿函数不返回Verified、不改facts/public DTO；缺/错locator/source或外流抵销不能由三腿成功遮蔽，失败不得部分stage/commit。
5. **标准语义必须绑定历史code。** `CTF=0x22da1810b194ca018378464a58f6ac2b10c9d244`，付款块b取现有已核定位，仅`eth_getCode(CTF,b)`一次且原bytes SHA=`2616346bc0ddba69ac455ba7b2e404b659e1022b3309ea471bcf777efea09ba1`；与本地Sourcify原件/历史code绑定，空/坏/漂移/不可读拒绝。direct不读helper或EntryPoint/owner code，外层tx.to不参与资金归属。原固定地址/已登记付款块前门、每tx≤2、所有helper+direct code_txs≤16、每cold code≤32及2400请求/1MiB单响应/32MiB累计/60s全scope、20s单组都不变；1次direct code含在原额度内，不能给直连另开预算池或跳过失败计数。
6. **cold隔离及三消费者。** 只在原verify_startup_settlements scope内调用；helper路径不变、旧singleton仍走原算法。新direct一旦选中后任何解析/code失败不得catch后回退旧函数；无适用target可返回None，由原全集合allSome拒绝缺款。unknown代理不能冒充owner，inactive仍原函数并且0 code读取。两独立冷槽和原seed各自重验同集合/facts SHA；旧款仅留K0、opening_claim_cash=0、P初值0，commit后历史读取0；read2失败0activation/CAS/controller，seed失败不声称0controller但必须0新交易/补发。原latch/2000bps/B/预算/策略/期限及历史裁定不改。

**历史DCT25验收矩阵（run4406时planned，后续本地成果见R25.1）。** 保留原证明器验收强度；本轮不重跑整表，三冷旧付款资格由R25.2e/N25取代，不削减为全拒绝。

| 编号 | 必须输入 | 唯一可接受结果 |
|---|---|---|
| DCT25-01 | 4694431完整5 logs与真实owner/Q/P；最终crate原cold路径单点旧版回退→候选 | 基线实际Ok(None)且正预期断言RED；候选cash349/indexSet1，保留347/351且无S/H。分别记录原生exit/源码/fixture SHA；独立target，不能复用绿色artifact |
| DCT25-02 | 新5 helper全部完整raw + 原7便携完整fixtures | 12条继续精确F/indexSet；4694431另列，程序化去重总13。新5无事前FAIL假设，缺fixture必须失败不skip，4821385/4821733同额不合并 |
| DCT25-03 | 正direct copy-mutations：错owner/operator/from/to/token/condition/indexSet/ordered pair/CTF/USDT/parent，Q/P±1及零，缺B/C/R，重复/ABI畸形 | 每项经对应归属/原证明层拒绝，不借他人或old fallback补腿；错误emitter不能冒充真CTF；错indexSet但仍1/2的情况须原derive拒绝 |
| DCT25-04 | 其它用户同tx/同token/同额的独立direct段，两个独立目标；再交换/共享B/C/R、重复target/receipt/logIndex/locator | 合法不争资源正控成功；冲突或多解拒绝，规范数组重排结果不变，因果逆序拒绝；direct与helper相关混合不扩支持 |
| DCT25-05 | direct三腿齐但有未归属owner现金/相抵外流、错余额/缺archive/derive错、双路差/parent/reorg/removed/status0 | 原完整cash proof严格拒绝；至少一个明确synthetic非空全上下文正控经原prove_cash/verify_inner成功，不能假称13真实余额已证 |
| DCT25-06 | direct code正确/空/漂移/不可读；CTF固定块/错地址/latest/非规范块/未登记块；16tx/32code/总预算边界及+1 | direct每tx1 code且无helper/EntryPoint读取；helper2，合并原池不增上限；超限前0下一dispatch、失败不退款；inactive方法拒绝 |
| DCT25-07 | 原launcher两槽+seed的非空direct上下文；read2和seed分别缺B/C/R/code；commit后再观察 | 三读事实/SHA一致且K0/P/旧款不重计；各自拒绝点副作用按第6项；原helper三读/预算不退化 |
| DCT25-08 | ordinary/runtime/R16/R22、原cold singleton与helper，原census/现金等待/硬停优先级 | direct能力仅active cold；普通原函数不变、0code。按Design定向测试，未变旧矩阵仅绑定身份复用，不重跑全部策略或改pin/guard |

**run4406历史状态及当前边界。** 真实raw只证明receipt级输入，余额/其它收据不足时synthetic上下文须独立标记，不给真实receipt伪造余额求绿。当时最终native/独立Validate尚待后继，当前direct/helper及四pin已独立本地PASS见R25.1；真实13完整cash proof和当次账户准入仍未由此成立，旧完整proof不再是本轮前置。activation/guard/交易无本卡授权，生产HOLD。

<a id="r25-current-terminal-takeover"></a>
### R25.2e 本轮当次资金终态/有限人工接管合同（2026-12-04，优先）

#### R25.2e.1 取代、信任与严格分流

R25.2e 的原确认范围、必要逐单终态及其拒绝断言对普通路径不变。专项保留资金、来源、双读/seed、去重、期限与全部当前反证门；下文“必要终态”对 H/A 分别按 R28.2 整批结论、R28.3 事故处置与当次核验判断。原生不可见不等于发现不明占用，不要求操作者证明场馆终态或不可见事实。下文 S3 固定 scope、首槽绑定人工确认和 N25 原断言不前置或替代 R28.3 的一次确认；首读只绑定当时已有输入，原严格键集不可静默改义。

仅本次固定旧窗到一次另批新窗采用此信任模型，不设全局skip-proof/skip-history开关。取消的是R25.2a及R25.2d第6项、B25-09/DCT25三读相关条款中，已结束旧13笔付款完整区块重放、旧付款集合/facts必填和批准/seed强绑定；不再以缺archive/完整旧cash proof阻断已核清当前事实的合法新例。其它严格证明调用继续按R25.2a–d原算法/schema/硬预算/拒绝执行，不改变receipt归属、普通runtime/R16/R22或legacy判据。旧FAIL/BLOCK、只读调查缺口、既有本地PASS的各自范围保留。

**信任强度明确降低而不伪证。** 当前实际现金可作为K0，不再证明其每一笔已结束历史来源的完整区块现金路径；资金归属、已知写入口不并发及有限接管责任另由操作者当前明确确认。确认不是机器观测、不是付款proof，也不是全链/全局writer完备证明。机器Unknown/冲突、必要终态不明、当前应收/欠付或占用不明、实际latch/其它硬停仍拒绝；不能把未知义务扣掉后藏入K0，不能把claim可领取/claimed标签当现金到账。账户空仓/空挂单/同余额各自也不足以核清。

#### R25.2e.2 输入与输出合同（T2严格版本冻结）

本次T2来源为[Design V1.52 R25.N](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md#r25-current-terminal-takeover)及Pascal批准comment4662的政策收敛。run4413/B-N25-01是旧“迟到旧款自动唯一归属后继续”契约下的真实来源缺口；该继续运行义务现已撤销，不是producer已补齐。当前机器producer复用，不等于已取得真实账户事实。本轮无X分类器或新增数据能力；严格版本、三槽资格和最小allowlist按下文冻结，仍待主控Design Gate。

复用原安全事实输入、首槽opaque帧、唯一final批准和原准备回执，不新增manifest/启动器/reader/资金服务。新安全事实为`btc5m-restart-safety-facts/3`，新首槽frame kind为`btc5m-startup-observation/2`，新final为`btc5m-manual-restart/3`；旧safety/2、frame/1、final/2只配原严格proof功能，未知/混形/缺键拒绝，无optional proof、伪paid/Verified或legacy降级。首槽INTENT仍沿原5键公配，不新增可交易阶段。

**精确键集（Python/Rust逐字同源，集合并集是闭集合，不允许其它键）：**

- O=`{old_run_id,old_risk_window_id,old_authorization_ref,old_candidate_digest,old_activation_sha256}`；N=`{run_id,risk_window_id,authorization_ref,attempt_id,candidate_identity}`。candidate_identity精确`{binary_sha256}`，attempt_id=run_id，新run/window/auth分别异于旧值；旧run固定原1d6a。身份/asset沿原严格对象，chain56/USDT18、部署及声明有序逐项相同。
- S3=`O ∪ {schema_version,takeover_ref,account_identity,deployment_id,asset,declared_orders,not_before,expires_at,known_entrances_not_concurrent,old_loss_latched,other_hard_stop,occupancy_known_clear,funds_ownership_confirmed,source_evidence_sha256,operator_confirmation}`。无startup_settlement_evidence。operator_confirmation精确`{subject,confirmed_at,scope}`；subject为原public-ID语法的责任主体，confirmed_at为UTC毫秒Z，`not_before≤confirmed_at≤now<expires_at`；scope固定`CURRENT_FUNDS_KNOWN_ENTRANCES_TERMINAL_OBLIGATIONS`，只覆盖本S3的旧身份/账户/声明及frame N绑定的一次尝试，不是全局无writer/到账proof。known_entrances_not_concurrent、occupancy_known_clear、funds_ownership_confirmed必须显式true，old_loss_latched/other_hard_stop显式false，缺失/Unknown不得补默认；机器反证优先。
- A3=`O ∪ N ∪ {account_identity,deployment_id,asset,public_config_sha256,declared_orders,not_before,expires_at,known_entrances_not_concurrent,old_loss_latched,other_hard_stop,occupancy_known_clear,verified_evidence_sha256,cash_atoms,remaining_loss_atoms,schema_version,loss_policy,max_loss_bps,budget_atoms,operations_mode,duration_seconds,started_at,deadline_at,current_takeover_evidence,current_takeover_facts_sha256}`。current_takeover_evidence是完整S3，外层重叠字段逐字一致；不接受old_risk_atoms、旧两proof键或X字段。cash_atoms=K0、remaining_loss_atoms=R，risk/参数及所有原绑定不变。
- F2精确`{kind,intent_sha256,safety_facts_sha256,safety_facts,binding}`；safety_facts=S3、binding=N。首槽原路径/命名、一次限长stdin/canonical+LF/EOF、raw SHA和互斥规则不变，kind=/2与S3同配；观察类型不得转换成批准。
- 新facts Q1精确`{schema_version,binding,old_target,safety_facts_sha256,account_facts}`，schema_version=`btc5m-current-takeover-facts/1`，binding=N、old_target=O。account_facts精确`{collateral_atoms,gas_atoms,positions,positions_explained,settled_zero,retired_history_claims,open_orders}`；现金/Gas为canonical无前导零十进制atoms串，positions/open_orders必须为空且positions_explained=true。settled_zero每项精确`{token,market_id,condition_id,yes_token,no_token,inventory_atoms,chain_inventory_atoms,oracle_status,trading_status,outcome_status,payout_millionths}`；retired_history_claims每项在同11键上加`{claim_atoms}`，使用原official/净量/当前链份额核验的经济结果，**不是已到账paid，也不加入本轮I**。两数组按token数值排序、无重复/交叠，状态/金额沿原官方严格规则；condition/双token由原market+token_identity核验，inventory_atoms为必要终态净量，chain_inventory_atoms为本槽固定块读。正payout必须链余额0；零payout只许链余额0或该净量且无价值/义务，不能以此保留正应收。当前应收/欠付不明即失败，不因名称叫retired而清除义务。每槽非零历史token数量改按R25.2e.4同一完整声明派生，串行核验、原300秒总超时不增；不查历史付款块。此前SPEC V1.41的Current固定32为历史适用范围，不改R25.2a旧Strict32。
- OBSERVATION回执精确`{phase,approval_cash_checked,intent_sha256,context_sha256,safety_facts_sha256,current_takeover_facts,current_takeover_facts_sha256}`；FINAL精确`{phase,approval_cash_checked,verified_evidence_sha256,public_config_sha256,current_takeover_facts,current_takeover_facts_sha256}`；固定phase及false/true。facts为当次native生成Q1，摘要SHA256(canonical(Q1)+LF)；FINAL/seed须与A3摘要exact相同。Q1不放可变时间/块号：每槽原observation/block/read-only/complete及实际分页/终态独立读仍必需，不能用hash代读取。原account投影的claimed_win仅保留兼容经济投影，由新回执明确退休语义，不宣称13paid。

S3≤49152字节、F2≤65536、Q1≤32768、完整final≤131072，均先按原raw字节计限；超限拒绝不截断。source_evidence_sha256非空有序≤16项，项精确`{path,sha256}`，原相对路径≤240字节/无重复/无symlink/owner规则、单文件≤1MiB、合计≤4MiB，逐项读回；SHA为64小写hex，canonical沿原ensure_ascii/sorted/no-space、证据含LF，public_config身份不含LF。新atoms串用`0|[1-9][0-9]*`，整数token/布尔/时间/金额保持原更严校验。S3源码和声明核查只产生有限人工信任，不把任何bool变成机器事实；真实签认/来源仍是未来另批输入。

| 语义输入/产物 | 来源、最少内容与约束 | 输出/拒绝边界 |
|---|---|---|
| 固定目标与政策意图 | 原账户/chain56/USDT18位/有效部署，原旧run/window/auth/candidate/activation及声明，新run/window/auth/attempt/candidate；原公配B/bps/mode/duration和有效期 | 同源绑定原guard/锁；首读前无伪K0/R/最终批准。声明/身份/参数漂移、过期/重放拒绝，不降legacy |
| 当次机器事实 | 原native当前固定读的现金atoms、Gas、账户/route、完整挂单/持仓及必要分页；有序声明与必要有限旧单归属/终态；未决/在途提交、当前可兑付/待结算资产、不明占用检查及原时序/完整性 | 当前无挂单/风险持仓、无未决/在途或未核清应收/欠付/占用，Gas与其它原门满足才可继续。空REST/链上零值/claimed标签不能单项代核清，缺读/分页不完整/矛盾拒绝 |
| 人工接管确认 | 有明确来源与责任主体、当前确认时间/有效期，绑定同一账户/旧身份/候选/声明/本尝试；确认资金归属、已知入口不并发、已核必要终态及无当前未知义务/硬停；专项 H/A 不签终态或无债，按 R28.3 一次确认已知操作与有限风险 | 与机器事实分开标注来源/覆盖/未证明范围。T1不生成真实签认；缺失/过期/错scope/自填安全值/与机器反证冲突拒绝 |
| 首槽观测及原准备回执 | 原native真实exit0，实际K0、当前业务事实、必要终态和人工确认绑定/原证据摘要；观测时间/块与来源可读回。专项按 R28.4 只绑定本槽已有材料，不前置当轮声明与风险承接或最终批准 | 仅观察资格，尚未核“现金等于已批准K”，不是可交易许可。输出不能谎称13笔paid或旧完整proof成功；失败不物化/不次读 |
| 唯一final批准及第二槽 | 首读后按原整数规则生成R，冻结K0/B/bps/R/mode/期限/身份/声明、来源与人工确认、首读摘要和必要当前事实 | 第二槽独立新读同K0及同业务内容；块/观察时间可不同。只摘要相等不代独立读取。±1 atom/新风险/任何绑定漂移拒绝；不重读重算K0或第三reconcile |
| 原seed及有限baseline | 同一final严格批准经RunContext及ControlledLiveOptions送Broker，原启动读复核K0/当前事实/确认有效性 | 成功才stage/commit原有限历史/账户baseline；opening_claim_cash=0，P=0。失败无新交易/补发；不能把旧13 proof缺失映射为成功proof |

**必要历史没有归零。** 保留已知声明覆盖、订单归属与可执行/终态的有限核查，以及区分本窗/旧窗、当前未结算义务和后续去重所需的原记录；原可复用baseline/已提交delta/claim去重及generation fence保持。无需追每笔已结束旧款的完整付款block，也不恢复全历史扫描/P→C检查点/全局writer证明。若发现不能确定归属/关闭状态的订单或当前可兑付风险，暂停核对；不得以“历史免读”跳过，也不得把本次未取得的挂单/持仓/分页写成已观察。

#### R25.2e.3 旧款现金边界、迟到与运行期拒绝

1. **启动前。** 已在首读真实现金的旧款属于K0，不进入本轮I或opening claim credit；三处现金须精确同K0。首读到第二槽或seed才发生的迟到旧款会造成K0差异，即拒绝本尝试，不能热改K0续读。未到现金的已知待领取/待结算/延迟付款若仍是当前风险或资金义务，必须先核清，不得先开窗等待它作收益。
2. **seed后正常本轮业务。** 原已验证成交进入D/库存，本轮bound owner/官方结果及完整账户等式严格通过的claim进入I，计一次且重复幂等；现金随正常成交或claim变化不停止。旧历史只在启动baseline内，不能伪造本轮owner/attempt来credit。
3. **原精确核对。** 继续`cash_account=K0−D+I`及原逐token/费用/身份/完整delta规则，不增X来源、分类、核销或账务通道。迟到旧款或其它无法被本轮已验证交易/claim解释的变化即账差；不拿新现金配平或扩大B/R/caps/剩余损失空间。
4. **先核对，后提交。** check_runtime_account须先经runtime_payouts及check_account_delta_with_claims、原version/closed generation fence成功，才record_account_read及credit_claim/promote_pending_claim。混有正常claim与额外旧款也须整次失败，不能先成功credit再补停；无成功receipt/预算收入提交。P继续由原project_window得I−D+V，失败不以新余额估收益。
5. **未知即停新增。** 缺关键事实、±1 atom账差、相抵流反证/重复冲突或读取race沿原失败门，作废account_read、关闭新增RESERVE/签名/实际许可首次poll/POST。无法解释现金走原RECONCILIATION_REQUIRED终止，不自动恢复；瞬态READ_UNAVAILABLE的原降级策略不改，不能把账差降为瞬态。保留Unknown/预占/tombstone/晚fill，不撤单/强平/兑付，不热改K0、清真实latch、重授额度、续期/自动重启。不是全局writer/任意不可观测相抵流检测承诺，不新增扫描能力。

<a id="r25-current-declared-capacity"></a>
#### R25.2e.4 Current声明派生容量与可证伪验收（2026-12-06，局部优先）

**2026-12-07基线对齐：** 本小节“当前两处32/待T3/T4/Design V1.52未包含”是原容量T1历史，不再是当前阻塞。[独立容量验收](../../../data/reports/2026-12-06-btc5m-declared-token-capacity/validation.md)已给出OFFLINE_DECLARED_CAPACITY_AND_LOCAL_ARTIFACTS_PASS（t_662458d0、开放问题0），含Design V1.53、原三槽及双制品/四selector本地闭包；沿原证据适用范围复用，非本卡重跑、非账户准入。以下数量/资源/成员合同继续生效，新的实施差量仅R25.2e.5。

**唯一数量合同。** D=`unique_declared_orders_count`，本小节仅为数量、非资金净支出D(t)，来源只能是本尝试已绑定、完整、按原规则格式/去重校验的S3.declared_orders；重复输入须原样拒绝，不能静默去重、截断、删除或重排后扩大容量。沿原声明exact顺序绑定F2、A3、RunContext.reconciled_orders及Q1.safety_facts_sha256；完整是原声明覆盖与分页/未知历史检查的合取，不是数组非空或人工bool。H为原逐单归属/成交/终态核验后所得`HistoryRead.totals`的非零去重token集合。Current要求`len(H) ≤ D`，Q1的两数组联合恰覆盖H且`len(settled_zero) + len(retired_history_claims) ≤ D`。不是每数组各≤D，不用Q1条目数、matches数、market/outcome数或未绑定列表作D；D可大于H，不要求一单一token互异。无新增容量字段、公共配置、token白名单或schema版本；S3=/3、F2=/2、A3=/3、Q1=/1及原精确键集不变。

**源码不变量（只读静态核实，路径相对BOT，行号为开工基线辅助）。** `account/startup_history.rs::reconcile_account_history`（676–705）将完整声明并入待核hash，拒绝非bound且不在声明中的hash；本轮bound订单沿原分流跳过，旧proven缓存亦为同实例原核验结果。每个声明旧单由订单token、market/side/account构建唯一BoundOrder（718–815）；`fills.rs::BoundOrder::validate`（979–1020）前后核hash/maker/signer/token/side/金额/expiry，`fills/history_execution.rs::read_order_execution_observed`（127–191）只取本账户该hash的own legs、逐腿核同一token与Bid/Ask，多次成交经cumulative及原chain.settled核净量，分页/账务完整且Final才继续。`startup_history.rs`（830–859）每单仅存一个`ProvenHistoryOrder.token`，买卖checked分别累加；按token聚合后买卖相等剔除、sold>bought或溢出拒绝。因此H包含于已证明声明订单的单token像集，`len(H) ≤ D`。零成交终态/买卖零净量不产生H行，但逐单归属/关闭核验不省；有费用时按原net_inventory而非gross份额相抵。重复match、目标单owner/token冲突、同单多token、未声明旧单或必要终态未明不是扩大D的理由，仍原失败；正常交易中的非目标对手方腿不计入该单，不因其存在而拒绝。此为沿既有归属正确性前提的静态证明，非真实账户观察或新业务测试PASS。

**双端最小差量。** Rust `account/runtime_claims/current_takeover.rs::qualify`当前29行的`history.len() > 32`改为消费`ValidatedCurrentTakeover`内已验证同一声明的容量；必要私有只读accessor由T2定义，不能允许调用方传任意容量或构造成功资格。Python `btc5m_startup_equity.py::_validate_current_facts`当前466行的`count <= 32`改取同一已校验S3的D；OBSERVATION从绑定F2、FINAL从A3.current_takeover_evidence、materialize_final从同S3传入，必须同源，不另选较大列表。原`check_declaration`及槽前后身份/时间/请求不漂移继续合取；验证顺序不得使失败输入产生成功回执/批准/seed baseline。

**数量不是成员证明。** 两数组各按token数值严格递增，全局无重复/交叠，inventory_atoms>0，必须与H及原官方终态/condition/yes-no/token_identity/当前固定块链份额逐项一致。零payout只许链余额0或净量，正payout链余额必须0，均不证明旧paid或新增本轮I。数量≤D的foreign token也必须由原native归属链拒绝；Python结构检查不冒充链上归属认证。不可为“增加覆盖”省略核验、接纳未知义务、重复条目或给声明添安全值。

**资源及兼容。** 原300s总时限、串行和Q1≤32768 / S3≤49152 / F2≤65536 / 完整final≤131072原raw字节限制、原canonical+LF/hash与适用读取/分页/单响应/更严限额全保持，超限/超时拒绝不部分成功、截断或换RPC。数量满足仍不保证任意D成功。SPEC V1.41 R25.2e.2的Current固定32与当前两处源码32是被取代的容量基线；`startup_settlement.rs::verify_inner`（Strict分支）和R25.2a的32继续有效，不全局替换数字。K0/R/B、2000bps、旧窗身份、S3人工确认、空仓空挂单、官方终态/逐token链份额、双读/seed、未知STOP及实际latch不变，不恢复旧13完整付款proof。

**容量验收增量 CAP25（以下均为待T3/T4执行的synthetic离线要求，不是已PASS）。** 只扩受影响集合，保留未变N25及direct/helper/风险/reader已有独立结论；测试必须经原消费者，不以mock整段qualify/reconcile或拼Q1成功对象替代核验。T2须固定精确接缝/文件/命令/隔离和各槽拒绝的原typed错误与副作用断言；T3取得隔离基线固定32的首个RED，不回退共享树；T4审RED并独立跑必要GREEN。

| 编号 | 合成输入/原消费者 | 必须可观察的接受或拒绝 |
|---|---|---|
| CAP25-01 | 同一完整D=50声明，合法非零H分别32/40/41及资源内H=D，身份/官方结果/逐token链份额全合法；H=D+1恶意超界输入另在既有最窄map/facts数量门接缝注入 | Rust与Python均不再因超过32或40拒绝；恰D接受仍须全部原门。+1数量门拒绝；完整原生链中额外未声明token应先被归属门拒绝，不要求构造不变量下不可能的“全合法D+1”。记录实际字节/时限，不用真实50/40投影冒充Current或以资源失败代容量失败 |
| CAP25-02 | 两数组各有序无交叠：合计D及D+1（各自仍≤D）；以及全零兑付、全retired、两类混合 | 合计计数，D+1不得因分摊到两数组漏过；合法分类不产生paid/新I，联合覆盖H |
| CAP25-03 | 同token多订单/每单多fill；买卖净额相等、未成交已Final、非零净额、卖超/算术溢出；不同token排序打乱 | 多fill不增token数，同token只一行；零净量/未成交无Q1行且原逐单必核；卖超/溢出拒绝，不按gross抵消；数值排序，乱序拒绝 |
| CAP25-04 | 声明重复/缺项/顺序漂移/请求被换；Q1重复、跨数组交叠、零inventory；数量≤D却foreign token、错owner/hash/market/condition/route、同单多token、未知旧单/未Final/缺页 | 原声明/schema/归属/终态门拒绝；数量公式不得掩盖反例。foreign反例从原native链到失败，不仅Python手造行检测；不静默修输入或加白名单 |
| CAP25-05 | 数量≤D但Q1/S3/F2/final各超原字节1；原300s及适用读取预算超限/读取不全 | 原限长/超时fail-closed，无部分Q1成功/最终批准/commit，不加预算、分页平台或重试；另保留预算内合法正控，不把数量门通过等同资源通过 |
| CAP25-06 | 原首槽Rust producer→OBSERVATION回执→Python verify_preparation/materialize_final→严格A3→原第二槽及FINAL回执→原Broker seed，至少一个40或>40合法例及同一声明上界 | 三冷槽真正独立原读，Q1逐项同源且摘要canonical+LF精确一致；K0三处相等、opening_claim_cash=0、成功才stage/commit。只跑accessor/helper或伪造exit0不算端到端；seed负例沿原发送门零新增，不真实启动controller |
| CAP25-07 | 首槽、Python final、第二槽、seed分别注入容量或声明漂移；原K0±1atom/过期/硬停和Strict分流证据按未变输入复用，只补受影响负例，不扩全故障交叉矩阵 | 首槽失败不物化/次读；final/第二槽失败不交接controller；seed失败不commit或新增发送，不清latch。Strict原32及缺proof拒绝保持，新Current失败不得降级旧分支；旧原始证据不改判 |

**阶段与来源。** 本次只冻结RFC V1.41 / SPEC V1.42容量delta，Design V1.52未包含本次变化，交既有T2局部续修后再T3/独立T4，不新建任务或平台。[Current验收记录](../../../data/reports/2026-12-04-btc5m-current-takeover/validation.md)的t_05199ffd/run4429与t_a154b15f/run4431分别证明原Current离线能力与本地落地，结论/旧失败保持原作用域；不是07-008 reader线t_8db7c699/t_e122bbbc，也不是本容量PASS。旧文档“NOT_IMPLEMENTED/待Gate/缺口”仅保留原阶段历史，当前不重做已落地Current。上游t_1ad03916/run4445仅legacy 50声明/40分类投影，Current未运行、账户NOT_ESTABLISHED、生产NOT_AUTHORIZED/HOLD；本次无真实账户/网络/业务运行、无Design/源码/测试/pin/历史报告修改，未填S3/confirmation/K0/R/activation或解HOLD。

<a id="r25-current-final-start"></a>
#### R25.2e.5 严格Current FINAL年龄与单一写前判定（2026-12-07，局部优先）

来源为RFC V1.42 R25.3e及[重启可行性报告](../../../data/reports/2026-12-07-btc5m-restart-feasibility/report.md)、[源码/时序证据](../../../data/reports/2026-12-07-btc5m-restart-feasibility/evidence/source-and-analysis.json)。本小节只替换严格Current FINAL的通用起点偏差条件，并把同一时间/参数消费者前移到production写之前；不是RPC修复或生产激活授权。历史144.416秒是第二读耗时，不能写成controller已实际报错；公共固定块约75秒后状态不可用与本改动独立，托管RPC尚未选定/实测。

**ST25.A 精确输入与严格分流。** 路径相对BOT，行号为2026-12-07只读基线：

- 原`btc5m_control.py::parameters:472–487`调用`equity.classify_public_run/validate_final`；分类FINAL只证明分流，不证明完整合法。只有`validate_final(data, now)`全部通过、`data.manual_restart_1d6a.schema_version == btc5m-manual-restart/3`且`bind_controller:373–385`以当次参数/候选身份通过，才允许移除该次120秒条件。`loss_policy`单字段/文件名/局部形状/`schema_version`单独存在均不构成豁免；不增加配置字段、skip开关、版本或TTL。
- 原公开配置、A3及其S3精确键、来源摘要、旧身份/资产/声明、K0/B/R/loss、2000bps、mode/duration及public_config_sha256全部沿原消费者；S3=/3、F2=/2、A3=/3、Q1=/1不变。不重建旧13付款proof，不修改`btc5m_startup_equity.py`语义以换取成功。
- 共享纯判定的逻辑输入为：已strict-JSON解析的同一公开配置；实际controller的run_id、risk_window_id、authorization_ref、operations_mode、deadline_at、duration_supplied及有序predict_reconciled_order；当次带时区UTC墙钟`now`、boot样本和原`public_identity`的公开候选身份。均为现有变量/argv/输出，不写入新schema。原CLI模式/confirmation/RPC语法检查继续在原入口，纯判定不接管它们或拉取网络。
- INTENT仍由`parameters`拒RESTART_APPROVAL_REQUIRED；半final/混形/未知版本沿原PUBLIC_CONFIG拒绝，不退legacy。合法旧`/2`FINAL及其他原参数化legacy保留`abs(now − (deadline − duration)) > 120`即拒绝，恰120不因该条件拒绝；无controlled_run的原None分支保持原行为，不新加120限制。不修改其他120秒尾查/订单规则。

**ST25.B 时间、精度及可计算接受域。**

1. `N=not_before`、`E=expires_at`取原A3/S3；继续用`equity._time`（83–92、251–265）要求显式UTC且可解析，不借修复收紧/扩展其既有文法。`T=A3.started_at`、`D=A3.deadline_at`须原canonical UTC毫秒字符串（精确三位小数及Z），`d=controlled_run.duration_seconds`为原严格整数，mode为原supervised/unattended。时间相等按解析后datetime，不用字符串字典序、浮点秒取整或容差。
2. 原`materialize_final:388–424`在首读完成后现有物化点取UTC墙钟，先向下截断至毫秒形成T，再冻结`D=T+timedelta(seconds=d)`；`0<d≤21600`（supervised）或`0<d≤86400`（unattended）。`identity_windows:326–336`必须沿该T/D，不在第二读后重写T、D或public_config摘要，不补满6h/24h。冻结后准备/第二读/交接耗时计入期限；不是将首读之前的全程重定义为运行时间。
3. 每个调用者自取`datetime.now(timezone.utc)`及原`control.boottime()`（controller `run:2185–2186`），不截断now、不取第二读finished_at或launcher缓存now充作controller入场时间。`deadline_at`仍经`live.timestamp:108–115`解析显式offset、至多毫秒，再与D精确相等；不增加时间字段或外部时钟源。launcher须在准备/原preflight后、即将production写前取得新样本；不得只复用较早进入launch时的样本。
4. Current FINAL接受域是原全部严格检查的合取，至少`N≤T<E`、`N≤now<E`、`T≤now<D`、`D=T+d`、mode上限合法；原operator_confirmation仍须`N≤confirmed_at≤now`且原scope合法。now恰N或T可通过时间下界，恰E或D即拒绝；未来T/未来批准、反向/零期限、参数不等均不能靠“豁免”接受。
5. 原`bind_controller`继续令`elapsed=(now−T).total_seconds()`，核boot有限且`0≤elapsed≤entry_boot`，返回`corrected_boot=entry_boot−elapsed`。共享判定输出冻结起点T及该校正boot（legacy沿原相应输出）；controller必须将其送入原supervisor/boot期限，launcher输出不跨进程作时间凭证。墙钟回退至T之前或boot不足仍拒绝；不以此声称检测任意系统时钟篡改。
6. 原读取预算独立合取：`local_signer.reconcile_account`原subprocess timeout=300；`launch._restart_fresh:1280–1313`保持`earliest≤observation.started_at≤finished_at≤now`及单槽时长≤300，第二槽earliest继续取second_start、首槽finished及T的最大值（1420–1424）。`preflight:294–296`保持`0≤now−observed≤900`及原更严native门；300/900不是新增启动年龄TTL。纯判定不重造网络/freshness逻辑，原检查失败仍拒绝，不因年龄放宽而绕过。大于120只表示不再被额外120门阻断，不承诺所有符合预算的尝试能启动。

**ST25.C 单一消费者、错误优先级与production写序。**

- 将`control.run_live:2050–2088`的时间/参数/批准绑定逻辑收敛为一份纯controller函数，T2核定函数名/返回形状；不得I/O、读取真实账户/凭据/activation、写文件/guard或启动child。两端必须调用此函数，而非分别抄规则、只在launcher调用`validate_final`或只在controller跳过常量。候选身份由调用方原`public_identity`提供，不能传任意“已验证”bool。
- 同一逻辑输入的拒绝优先级：先保留原deadline解析，再`parameters`严格形状/金额，再duration_supplied/mode冲突（`Refused(CONTROLLED_MODE,args,LIVE_CONTEXT)`）。非Current原参数化分支仍先120偏差、再原activation_window_allowed/ID/声明及适用旧bind；Current则原ID/声明语法→完整`bind_controller`→原activation_window_allowed，不执行通用120，且完整bind前不得返回接受。这是Current限定的错误优先级调整，不迁移legacy规则。原window/authorization格式与声明hash语法检查保持；Current在完整配置已通过parameters后的时间/绑定漂移由原bind/validate_final拒绝，继续映射`Refused(RESTART_APPROVAL_DRIFT,config,LIVE_CONTEXT)`，底层时间边界原`ValueError(RESTART_APPROVAL_EXPIRED)`不冒充新公开错误。参数配置本身不合法仍优先原PUBLIC_CONFIG，语法ID/hash失败保持原LIVE_CONTEXT/BAD_ARGUMENTS，不能概括为所有漂移都同码。原早期CLI/config失败不改成成功；不为全系统建立统一错误平台。
- launcher保留原preflight、资金/身份/freshness、guard/activation校验、reserved摘要等前置；从即将发送的`controller_arguments:355–369`取得同值参数，写前新采样后调用共享判定，参数与后续command不得漂移。此调用在`launch:462–463`的`write_activation/rotate_barrier`之前，覆盖实际`activate:1750–1765`原子替换及`rotate:1767–1774`的production变更；原锁、读回、完整CAS及恰一次交接不变。前置拒绝必有production activation写=0、guard变更=0、dispatch=0；不是无只读准备或本地attempt证据。
- controller保留自身`run → run_live`终检，以自身entry UTC/boot重新调用同一函数；不能传launcher的成功结果代检。前置通过、后置到期/漂移必须仍拒绝，后续原seed失败零新增发送。此时可能已发布activation/轮转guard，不能承诺所有失败“零production写”或自动回滚/重试；沿原STOP/人工检查，不清HOLD或真实latch。原身份/签名/授权/gas/未知STOP依旧各自适用，纯时间函数成功不是总准入。

**ST25.D 最小可证伪矩阵（待T3及独立T4，T1未执行）。** 只补真实受影响链，现有`bind_controller`晚4秒正例不得当ST25-01；T2要复用原合成native三槽/launcher/实际controller参数入口，不能mock掉parameters、共享判定、validate_final或bind_controller制造接受。全部隔网、合成输入，无生产写/实盘；写/dispatch/发送用原fake回调与计数哨兵核定。

| 编号 | 合成输入/原消费者 | 必须观察 |
|---|---|---|
| ST25-01 | 严格Current FINAL，第二独立冷读推进合成时钟150秒（>120且<原300）；其余合法且在N/E/D/freshness内；原首读→唯一final→第二读后经真实launch/controller argv与parameters/run_live消费者 | 修复前隔离快照复现120门拒绝，修复后不因120拒绝并到达原seed成功接缝；T/D/public_config摘要字节不重写，boot按150秒及实际交接耗时消耗，K0/B/R/20%不变。不sleep等150秒、不以晚4秒helper用例代替 |
| ST25-02 | 同合法A3逐项令写前now=E、now=D、T>now；配now=N或T的下界正控（其余全合法），及expires前/冻结deadline前合法时刻 | 到期等号/未来start按原validate_final/bind时间门拒绝；适用下界接受；前置拒绝production activation/guard/dispatch均0。E先于D的用例不被另一门遮住，反之亦然 |
| ST25-03 | CLI mode/duration_supplied/run/window/authorization/deadline/声明顺序各漂移；配置d/loss/public_config摘要/候选身份漂移，至少一例年龄>120且同时有严格绑定错误 | 同一纯函数两端拒绝且原错误优先级明确；shape/config先于豁免，Current绑定错不被通用120覆盖；写前拒绝0production写，不靠文件名/loss_policy选择 |
| ST25-04 | 合法旧/2 FINAL与参数化legacy：恰120及120秒加1毫秒；INTENT/半final/未知/混形另测 | 旧分支恰120仅通过偏差条件，超出拒原CONTROLLED_MODE/DEADLINE；仍须其余原门。其余非法形状原严格拒绝、不得降级；无参数legacy不新增行为 |
| ST25-05 | 原第二槽现金±1 atom、身份/声明或Q1/来源漂移；原300秒观测超限、900秒freshness超限及未来observation | 在各适用原检查拒绝，未写production者保持0；分别记录最早真实错误，不把时间helper接受当资金通过。原当前持仓/挂单/未知义务/gas/hard-stop已验未变部分定向复用，非重跑全矩阵 |
| ST25-06 | 写前共享判定通过，controller自身entry推进至E或D；另使真实原seed读取失败/现金或身份漂移 | controller终检到期拒绝；seed失败不安装成功baseline，零新增RESERVE/签名/POST，保留Unknown/预占/失败证据。允许前置成功后既有activation/guard动作，不虚称全失败零写 |
| ST25-07 | 同一合法Current，写前与controller均调用真实共享函数；输入boot非有限或elapsed>entry_boot另测；supervised/unattended原期限上限正反控 | 无两份判定实现，校正boot及冻结T/D被原supervisor消费；异常boot与超限拒绝，不补满时长。原K0/R向下精度、独立B、20% sticky LOSS_LATCH与更早硬停定向复用/受影响回归 |
| ST25-08 | 使用原公开public_identity消费者核两Python启动文件及原已纳入身份的受影响测试，另以候选清单绑定其余测试；现有固定selector负控定向复用 | 新候选身份不漏掉启动接缝；篡改仍原拒绝，不读取秘密，不用mock identity冒充闭包，不为纳入未绑定测试盲扩LIVE_PATHS，不因此重建Rust或改四selector/ELF |

**ST25.E T2最小交接边界。** 当前真正待实现只有上述共享controller纯判定和launcher写前调用/受影响回归。建议源码allowlist为BOT `tools/predictfun/btc5m_control.py`、`tools/predictfun/btc5m_launch.py`；测试优先原`tools/predictfun/tests/test_btc5m_startup_equity.py`、`tools/predictfun/tests/test_btc5m_launch.py`，必要身份/参数测试由T2逐项核定，不无证据扩全套。原`control.public_identity:632–670`基础paths已含control及test_btc5m_control，`LIVE_PATHS:58–120`已含launch/test_btc5m_launch与test_btc5m_parameterization，未含test_btc5m_startup_equity；后者以候选清单绑定，不强加身份列表扩张。startup_equity、local_signer、live_events、Rust reader/seed与既有pin均默认只读复用，必须改变其语义则STOP报主控。control原2355行、launch原1827行属于G3受控扩张，T2写明增长/职责/拆分触发及独立Review；如control实质扩展达2401行即须按G3架构例外明确模块/迁移/验证，不按受控档继续叠加。优先原地抽取、去重复，不删断言求绿，不借机大重构或新增平台；必要范围扩大先STOP。身份文件内容改变会改变新候选摘要，旧批准不自动适用；未证Rust输入变化不重建ELF。

本轮T1只改RFC/SPEC；Design V1.53保持只读、尚无本差量，不声称三层一致。主控实质T1审计→T2续修现行Design→主控Design Gate→T3→独立T4→主控Closeout；不自动派发下游。RPC资格另须授权和实际证据，离线修复不承担它，也不新增独立Activation前置。所有旧失败/容量证据保留；未联网、账户读、生产配置/RPC采用、activation/guard、DB或实盘执行，账户NOT_ESTABLISHED、生产NOT_AUTHORIZED/HOLD不变。

### R25.3 唯一整数公式、账户基准与原净PnL

设 `S=10^18 collateral atoms/USDT`、`q=10^12 atoms/微USDT`、`n=max_loss_bps`，全部计算checked整数，不把展示f64乘回atoms：

1. K0由本次首槽实测；`0<K0<2^256`。预算B沿原解析及上限，`0<B≤K0`；单笔/市场/总额仍满足原关系。
2. `R=q*floor((K0*n)/(10000*q))`。乘法/除法/格式化全部精确且溢出拒绝，不能饱和。要求`R>0、R≤K0、R≤10^27 atoms`，最后一项即原1e9 USDT金额上限；R必须整除q。若低比例/低资金下floor为0即拒绝，不能夹到1微USDT。整数中间溢出拒绝而非浮点/饱和回退。
3. 不要求R≤B、loss<exposure，不做`min(R,B)`或`min(R,20*S)`。K0剩余非B部分不因作为分母而自动可下单；B/其他cap可先使运行停止，不能为追求触及R而提高cap。
4. 每个时点t，本轮累计已应用净现金支出为D(t)，精确已核销本轮claim现金收入为I(t)，剩余实际净库存的有效估值/原确认官方claim价值为V(t)。定义`P(t)=I(t)−D(t)+V(t)`（有符号atoms）。费用沿D及净库存中的原模型计入一次；预占限制available，不额外算亏损；pending claim价值不是可用现金。
5. 原project_window预算账仍`cash_B=B−D+I`、`nav_B=cash_B+V`、`net_pnl=nav_B−B=P`。账户baseline固定K0；完整有效账户`cash_account=K0−D+I`、`E−K0=P`。没有X通道；无法解释现金变化则该账户读失败、停止新增，不能从裸余额差猜I/D或先记收益再作报告扣除。原逐token/现金/去重不变。
6. project_window的cash/nav/budget仍预算账，不伪称全账户现金；K0在最终批准和原STARTUP/baseline证据中读回。net_pnl直接为本轮P，不加K0−B/重复减B。零本轮交易时D=I=V=0、P=0，即使K0≠B也无本轮收益。启动前旧款在K0，opening_claim_cash=0；启动后不能解释的旧款在成功credit之前失败，不加I/预算可用额。
7. 完整账务且`P<0 && abs(P)≥R`即LOSS_LATCH；等价`P≤−R`。R的floor使阈值不高于名义K0*n/10000，不四舍五入。原refresh_live_risk将latch保留到原check_locked/with_send_permit，禁止后续新增RESERVE/签名/POST；已发生的真实成交/事实仍入账，不能为了限制损失丢弃晚到fill或把Unknown变未发。触线后反弹不恢复；旧actual latch不自动清。
8. 缺fresh mark/UnknownMark不以0或旧值判通过，沿原Valuation降级/预算停新增；当前事实未知/账差/冲突按原硬保护。必要订单终态/当前可兑付/未结算/占用/资金归属不明均拒绝，不能重施已被R25.2e取代的旧13完整proof前置。Gas仍独立BNB保护，不虚构USDT估值，不以“外部成本不计”吞掉未知USDT差额。

**独立静态算例及反例（后续native还须执行）：**

| 输入/变化 | 唯一结果 |
|---|---|
| K0=87644512986227323800，n=2000 | 精确K0*n/10000=17528902597245464760 atoms；R=17528902000000000000 atoms=17.528902 USDT；物化数值17.528902 |
| 同K0、B=66872000000000000002，无本轮交易 | P=0；B不变，不产生K0−B的收益，也不要求预算等于K0 |
| seed后收到本轮已验证交易/claim不能解释的旧款，本轮D/I/V未变 | 原账户等式失败，在成功account_read/credit之前停止新增并人工核对；P、B、K0、R及剩余损失空间不提高，不自动恢复 |
| P=−17528901999999999999 / −17528902000000000000 / −17528902000000000001 | 前者此损失门未触发；后二者latch；前者仍可能因其他门拒绝 |
| 买入D=1*S、持仓V=1*S、I=0，费用已纳入 | P=0，不因现金少1 USDT误止损；若净库存费使V较低则按实际差额计损 |
| 先实现+5*S、再净损−6*S，相对K0累计 | P=−1*S，不是损失6*S、也不是从高水位回撤6*S；若此前曾触线，仍不解锁 |
| K0=100*S，n=2000，B=10*S，原cap关系均满足 | R=20*S>B仍合法，不夹R到B；不增加预算/敞口，其他门可更早拒绝 |
| K0=1 atom，n=1 | R=0，拒绝；不向上配平（即使其他预算门也会失败） |
| n=1 / 10000，K0=100*S | R分别为0.01*S / 100*S；n=0、10001、2000.0、true、"2000"均非法 |

### R25.4 首读取得K0、物化、次读与原seed（不新增读取轮次）

仅未来获得真实动作授权后，沿原 `scripts/start-btc5m-live.sh → btc5m_launch.py --auto-prepare → prepare_account → local_signer.reconcile_account → btc5m_reconcile`。本阶段不执行。整个准备/交接仍沿原账户锁/受控目录，一次尝试无自动重试。

1. **纯输入早校验。** 核新意图5键、无绝对loss及无批准、B及原cap、mode/duration/显式argv、候选/受控目录及原旧guard·activation/有序声明/新ID。人类批准的是该次固定目标、算法比例/B/期限及有限动作，不是在未知K0时填一个“实测K”。原当前入口不并发/硬停/归属核对仍是必需事实，不自动复制旧false/true。无合规意图即拒绝，0认证读取/activation/CAS/交易。
2. **第一原native槽：只读采集。** 按R25.2e使用同意图/有序声明，核当前现金/Gas/身份/路由、完整当前挂单/持仓/必要分页、必要有限终态与当前可兑付/未结算/占用，分别绑定人工确认；真实native exit0后返回K0及可核事实。无旧13完整proof可合法通过，但不可只凭余额或强设positions_explained。未构造最终批准，不运行旧risk_allowance(U)、不伪K/R/旧快照/exit4解堵、不用B+旧claim=K0。首槽只证明本信任边界的观察资格，不声称已核批准K相等或可交易；main/seed不得将此观察态当批准。
3. **一次物化/冻结。** 首槽成功后按精确K0派生R、核B关系，冻结started_at/deadline，将R无损生成原max_loss_usd及本轮唯一严格final批准。旧guard/activation、候选/声明/当前机器事实与人工确认及首槽回执绑定verified_evidence_sha256；仍用原目录/证据，不造平台。public_config_sha256按原canonical排除此批准对象，完整公配SHA绑定candidate_digest，读回逐字同值；不加self-hash/浮点近似。T2同步新接管版本，不能偷用旧v2付款facts来物化；失败STOP，不形成交易授权。
4. **第二原native槽：严格核冻结值。** 同一final公配及本轮严格批准，核版本/身份/声明/B/n/R/时间/摘要；独立新读collateral==K0及R25.2e同业务内容/人工确认有效性，不仅比较余额，也不强制重验旧13付款facts。块/观察时间可不同，不复制首槽；原300秒单读/900秒preflight年龄及更严时序保持。首槽失败无次槽，不加第三reconcile，不重取K0/续期；±1 atom/未知/矛盾拒绝。
5. **原发布/交接/seed。** 两槽通过后，原preflight核final严格批准/配置/旧guard/activation/candidate及固定deadline，再一次activation发布读回、原CAS及至多一次controller。main同raw向RunContext.restart_approval和ControlledLiveOptions.restart_approval传同一opaque批准；原seed再精确核K0及R25.2e当前资格，合法stage/commit有限baseline，opening_claim_cash=0、params.budget=B、params.loss=R。不能只传trader context而断Broker；不以旧13proof缺失拒合法新例或伪装proof成功。seed失败原停止/不补发，实际发送仍核同期receipt/generation/mark/risk；无法解释现金走原账户失败停新增，不进行旧流分类。

从物化至第二槽至seed的最终配置、候选、K0、B、rate、R、模式和截止不可漂移；首槽意图与final配置的允许差异仅是派生loss与新增完整批准，其他输入不变，不能利用两次config摘要本就不同掩盖参数变化。任何准备/发布/CAS/发送结果未知即STOP；单次尝试耗尽后不得换ID自动补发。实际latch或其他硬停不因物化新批准消失。旧不完整账、旧声明和真实失败保存；不要求重新证明旧U上界，不减去旧U，不宣称原旧20政策仍同时生效。

### R25.5 实际消费者与不变量（源码依据，非已实现声明）

当前ROOT/BOT见R25.1；先列本次定向核查的有限消费链，T2须核实最小精确allowlist/schema/受影响测试。其后“原生接缝”旧表仅为原T1时点记录，不代表当前待实现清单；已完成成果按run4410复用，不重建启动框架。

| 当前定向核查的原消费者（BOT相对，行号为本次基线辅助） | 当前耦合/真实缺口 | 本轮必须到达的行为 |
|---|---|---|
| account/startup_history.rs:495–520 | explained仍受cold_proof_required及旧claim现金判定影响 | 区分有限当前资格与严格付款proof，保留必要归属/终态/未知拒绝，不凭空仓置true |
| account/runtime_claims.rs:932–964；runtime_claims/startup_settlement.rs:543–585 | cold请求从批准/观察提取、qualify_cold_read验证后才能stage历史 | 本轮按新信任资格闭环，不能只禁cold_proof_required后漏回执/开账；旧证明函数不放宽、无假Verified |
| account/manual_restart_1d6a/percent.rs:10–17,48–72 | RiskBasis强持ValidatedStartupSettlements、exact risk keys强绑两proof键 | 原批准内严格分流且同源，旧v2不optional化，不使其他路径获得接管豁免 |
| account/manual_restart_1d6a/observation.rs:20–25,41–79,140–161 | 首槽opaque/frame/safety绑定旧请求，两个回执强要settlement事实 | 首槽/第二槽分别产本轮可核观测/批准事实；T2同步严格shape与摘要，观察态不能升交易许可 |
| tools/predictfun/btc5m_startup_equity.py::validate_safety/validate_final/bind_observation/verify_preparation/materialize_final；btc5m_launch.py::_read_startup_safety/_prepare_startup_equity/preflight | Python精确键、source清单、两槽facts比较与final物化仍绑旧付款集合 | 安全输入/帧/回执/final同源同步为本轮资格；保留来源/受控目录/严格限长/原时限，不造第三读 |
| tools/predictfun/local_signer.py::reconcile_account；btc5m_reconcile.rs；main.rs | 原只读二进制pin/固定路径、首槽stdin与final入口，RunContext/options传递 | 复用原dispatch，不加launcher/reader/CLI绕行；本轮严格schema贯通最终两端、非法不可吞掉fallback |
| src/bot/runtime/live.rs::seed_predict/check_runtime_account；live/claims.rs::applied_deltas/runtime_payouts；live_accounting.rs::project_window；live_control.rs::credit_claim/promote_pending_claim/refresh_live_risk/check_locked/with_send_permit | 原baseline/已提交delta/claim去重与实际收入提交、风险投影/原发送门 | K0 seed一致，旧现金不重计；本轮正常成交/claim继续；无法解释现金在成功credit前沿原失败门停新增，不进income/预算，不漏generation竞态 |

以上account/路径及其紧随的runtime_claims/路径相对BOT/src/service/predict_fun，live/claims.rs、live_accounting.rs和live_control.rs相对BOT/src/bot/runtime；其余带src/或tools/路径相对BOT，btc5m_reconcile.rs为src/bin/btc5m_reconcile.rs、main.rs为src/main.rs。符号定位是Design输入非源码修改许可；T2只选必要文件，不向大文件堆功能或造schema/checkpoint/风险套件。

| 原生接缝（BOT相对） | 实读事实 | R25必须保持/补齐 |
|---|---|---|
| `btc5m_control.py:450–487 parameters`；`src/config/run_parameters.rs:16–20,69–103` | strict形状现仅3键，loss来自max_loss_usd，budget/duration/mode已有 | 新字段解析/整数bps/阶段形状；最终loss唯一派生，不重建mode/duration或改legacy |
| `btc5m_launch.py:140–208 _restart_approval,1284–1440 prepare_account` | 旧固定B、cash先填、U>0及L−U；先验批准再双读 | 显式v2分支/首槽只读态、首读后冻结，去除本政策固定B与旧20绝对cap，不能令旧分支误通过 |
| `manual_restart_1d6a.rs:303–314 risk_allowance,508–522 for_native,525–545 for_live/opening_cash`；`btc5m_reconcile.rs:576–594` | native重复固定B及U公式；RunContext传批准 | v2同一schema和算术、首槽只能观察/最终才能批准；bin不得`.ok()`吞非法B/rate变None后退legacy |
| `src/main.rs:294–311`；`src/config/controlled_live.rs:35–43,69–85` | 同源raw设置params并将同一批准送RunContext/options，6h/24h已有 | 原native入口最终必需批准，B/R/mode/duration/deadline一致；不从环境或全局旁路取K0 |
| `src/bot/runtime/live.rs:711–798 seed_predict`；`account/startup_history.rs` | 原启动读、seed_cash及baseline、旧claim信用专用投影已有 | 同K0及原完整历史/commit，B不变、opening_claim_cash=0，不修改公共AccountSnapshot/OrderVenue以绕过核对 |
| `live_accounting.rs:400–539 project_window` | 预算现金=B−applied_total+本轮claimed_cash；P=nav−B，缺mark为Incomplete，abs(P)≥params.loss触线 | R25.3等价关系及实际R进入原params.loss；不因K0≠B增减PnL，不改原账本或增U状态 |
| `live_control.rs:621–643 check_locked,1070–1140 with_send_permit,1611–1651 refresh_live_risk` | State锁内refresh/stop/latch检查后唯一许可及首次poll，fresh mark/原receipt/generation/deadline | 等号/硬停/损失不可恢复及发送前竞态仍拒绝，不能以配置已验代原同期发送门 |
| `btc5m_launch.py::public_config_identity/identity_windows`、原producer→supervisor首次write→strict reader | 公开配置SHA/金额、started/deadline及实际PnL已有审计链 | 读取最终config中的policy/n/K0/B/R与两个原回执摘要，复核effective max_loss_usd及原net_pnl；不借新增独立审计服务或伪写历史事件 |

审计最小闭环：同run可读回最终完整配置/SHA、本轮严格批准及K0/n/R/B/模式/期限/版本、两原native回执/时序、分别标源的机器事实/人工确认、原STARTUP baseline、公配/candidate身份与PnL/latch。本轮claim去重及未知现金原失败停新增结果须在原消费链可核，不能只报告备注或事后扣收益。原live budget/cash/nav仍预算账，不要求新增顶层wire；未知schema不可忽略，loss仍精确。缺证不从17.528902或旧started反推签收。

**拒绝输出与副作用：** 解析/形状/类型/模式时长错误沿原`PUBLIC_CONFIG`或`BAD_ARGUMENTS`（封闭detail为CONTROLLED_RUN/DURATION/MONEY_PRECISION/MONEY_RELATION等）；需要最终批准而缺失沿`RESTART_APPROVAL_REQUIRED`，错版本/身份/摘要/声明/参数绑定沿`RESTART_APPROVAL_DRIFT`（原声明专用出口仍可用`DECLARED_ORDERS_MISMATCH`），过期/重放分别`RESTART_APPROVAL_EXPIRED/RESTART_APPROVAL_REPLAYED`；旧占用/当前硬停未知沿`RESTART_OCCUPANCY_UNKNOWN`，K0不等或不足沿`CASH_BUDGET_MISMATCH`，比例派生/算术/表达性错误沿`RESTART_RISK_NOT_EXPRESSIBLE`。账户不完整/读失败/账差/真实latch仍走原typed安全出口与既有优先级，不用自由异常文本选较宽松结果，不新增stop reason。前置拒绝0activation/CAS/controller/交易；只有已获授权的只读准备可产生原受控证据，拒绝后不得继续发布。已可能发布/CAS/发送未知时保留真实阶段及风险，不声称未发或自动重试。

### R25.6 最小正负例验收（Design细化，后续Implement/独立Validate执行）

**本轮最小N25矩阵（planned，T1只静态检查，不是候选GREEN）。** 复用未变receipt/direct、整数/风险/时钟与原保护证据；只补受影响原生/Python联通及反例。后续以离线raw transport/clock/签名替身执行原消费者，不用whole-native成功mock、纯helper/算例或全拒绝替代正例；fixture不证明真实账户核清。T2冻结精确落点，不新增无依据宽矩阵。

| 编号 | 必需输入/原消费者 | 通过或拒绝的最小可证伪结果 |
|---|---|---|
| N25-01 | 无旧13完整付款proof/不可读旧archive，但R25.2e机器当前事实、必要归属/终态及明确人工确认全合法；原Python首槽→native→final→独立次槽→seed→原发送门 | 原入口合法正例贯通，首读前无伪K/R/批准、无第三reconcile；实测K0/2000bps派生R进入实际params.loss，B独立默认66.872000000000000002 USDT、opening_claim_cash/P初值0；恰一次fake POST。新路径不请求旧13完整proof，不能用空entries/强explained=true过旧门 |
| N25-02 | 当前open order/持仓/未决或在途/可兑付未结算风险/不明占用/必要终态未知/缺分页/读冲突；人工确认缺失或反证；真实latch/其他硬停 | 各类拒绝，人工不覆盖机器Unknown；首槽失败不物化/不次读，次槽失败0activation/CAS/controller，seed失败0新交易/补发（不假称0controller） |
| N25-03 | 第二槽/seed K0±1 atom（包括首读后、seed前迟到旧款）；schema混形/未知、身份/声明/来源摘要漂移、批准过期/重放 | 原typed拒绝，无重采K0/R/换ID/降legacy/自动授额。确认有效性及身份绑定贯穿三处，不因旧proof不必需而放宽其它键 |
| N25-04 | seed前已在现金的旧款；seed后正常本轮成交/严格claim及重复观察；额外迟到旧款或未知入/出款，可与正常claim同时出现 | 启动旧款仅留K0、P0；正常本轮成交/claim精确等式通过并继续，I只计一次/重复幂等。额外现金不能解释则整次在成功account_read/credit前失败，0新POST；P/B/R/K0/额度不因该款增加，不自动恢复，无旧流继续运行要求 |
| N25-05 | ±1 atom账差、原claim重复资源/归属冲突/相抵流反证、读取失败；成功读后generation race再进原门 | 不部分提交/猜收益/重采baseline；作废account_read并在RESERVE/签名/首次poll前实际阻新增，0新POST。混合claim+旧款时fresh claim/成功receipt均不得提交；保留Unknown/预占/tombstone及晚fill，不清latch/撤单/回收 |
| N25-06 | 原P触线前1 atom/等号/越线及收益反弹；mode/期限及原身份/CAS/单次派发保护 | 等号LOSS黏性；无法解释现金不能抵新亏损/扩阈值或解latch；复用未变风险证据，仅补新分流和N25-04/05到原发送门的联通 |
| N25-07 | legacy/普通runtime/helper/direct严格证明消费者及原claim去重 | 未变算法/schema/付款完整性/预算/优先级保持；旧非法proof仍拒绝，原本地receipt/direct成果复用。不把本轮信任分支泛化，不重跑13完整proof调查/全历史或宽组合矩阵 |

**原D25矩阵的保留/替代关系。** 以下是原合同及复用索引，不是十套重跑清单。D25-03/04/05/09/10中旧v2proof强绑定、三冷完整旧付款要求由R25.2e/N25替代；公式/模式/身份/来源/发送及去重中仍适用项继续有效，不以修订改写旧FAIL/PASS。原B25/DCT25严格证明器测试按受影响面复用，不再当本轮启动付款前置。

| 编号 | 必需真实消费者/输入 | 必须结果与反例 |
|---|---|---|
| D25-01 | Python strict parser→Rust raw parser；合法2000及1/10000，非法0/10001/负数/bool/2000.0/指数/字符串/缺键/重复/未知；B和cap原边界 | 两端同值同拒绝；新意图/最终/legacy唯一分流，预算18位精度不丢。缺mode/duration/冲突在账户认证/activation/CAS前拒绝；不能依赖float token正好round-trip |
| D25-02 | 原整数派生/最终参数消费者，用R25.3全算例及floor=0/算术溢出/金额上限/非微精度/±1atom镜像 | 示例R精确17.528902，向下非四舍五入；非法不夹值、不取20或B；R>B正例可配置但不加预算，最终params.loss逐atom相等 |
| D25-03 | 原Python launcher→真实native第一槽→一次物化→真实native第二槽，延迟/分页/账户替身 | 首槽前无K0/R/max_loss占位/最终批准；原事实完整并exit0后才物化，首槽失败不做次槽；第二槽确为独立读取，不把whole native mock为成功。保持单读/新鲜度上限，不加第三reconcile |
| D25-04 | 两槽及原seed；K0≠B、启动前旧款在现金；原startup_history/实际账务 | baseline=K0、B不变、opening_claim_cash/P初值0；旧款不重计。现金±1atom、归属/必要终态/当前待结算或占用风险未知、pos/order/inflight/硬停仍拒绝；已结束旧付款缺完整proof不再单独拒绝（N25） |
| D25-05 | 原final严格批准→RunContext及ControlledLiveOptions→Broker seed→project_window | 同raw同typed批准及实际B/R，不能止于adapter；缺批准/错schema/身份/声明/hash/来源/过期/重放/读后变化拒绝。旧v2proof绑定由本轮严格形状取代，不自动U=0/减旧U |
| D25-06 | 原Broker实际net_cash/net_inventory/claims/fresh mark→project_window→refresh_live_risk | 触线下1atom/等号/上1atom、净盈利抵后损、买入现金减少但库存等值、费用、claim前后完整性均按P判定；mark缺/陈旧不当0或沿旧值放行；旧claim不进I，不加K0−B |
| D25-07 | 原check_locked/with_send_permit及实际首次fake transport poll | loss等号即0新POST，先合法候选后触线/硬stop仍拒绝，mark 按普通末检完整估值判；损失反弹、配置重载、cash回收不能清latch；健康正例经原门恰一次fake POST。已可能发送的未知/timeout等保持预占/tombstone不重发，晚fill仍入账 |
| D25-08 | 公配mode/duration→原argv→activation/context→native options→原drive双时钟 | supervised 21600 / unattended 86400端点，超1秒/0/错误类型及公配argv冲突拒绝；默认unattended不能覆盖supervised；固定deadline等号/准备耗时/暂停/回拨及更早stop不续期，不自动重启 |
| D25-09 | 最终公配/原public_config_identity→producer→supervisor首次write→strict reader、ended | policy/n/K0/B/R/版本/两回执/期限可追溯，max_loss读回等R，net_pnl仍预算账同一P；旧合法流兼容/不回写，混合schema/错loss/审计缺口拒绝，不新增假nav账户语义；代码改后两普通binary新构建身份，旧ELF不冒充 |
| D25-10 | 原入口一条隔离联通并组合既有锁/guard/activation读回/CAS/单次派发/非目标回归 | 只补受影响消费者，复用仍适用旧证据，不重开旧全链/检查点/双ELF组合矩阵。首读或物化/次读拒绝时0activation/CAS/controller；发布/CAS/发送未知时0自动重试/回滚/换ID补发，真实旧latch不被v2断言覆盖 |

**历史run4379冷证明验收补充（本轮启动义务已取代）：** 三个冷context非空付款腿/原cash proof及其负控，只保留严格证明功能的原验证含义，不能重新加作本轮启动前置；当前资格按N25。未改的公式/风险等证据复用，原历史native RED/FAIL不抹除，不以helper/空claim/whole-native成功mock伪造新例通过。

上述为必要覆盖而非新增十套平台：同一原消费者fixture可覆盖多行；独立reviewer在最终候选运行受影响native测试及原入口隔离联通，记录source/ELF/配置身份、真实命令/native exit和0 open findings。run4366/4368/4370的未变条件可以复用，不能当R25新路径PASS，也不再为报告重跑不受影响全集。

### R25.7 阶段边界、生产另批及最小Design输入

历史T1 `t_dbf0157b/run4412`及run4413阻塞版本V1.39/V1.40/V1.51保留；本次`t_0661b7ef`续接按批准收敛同步RFC V1.40 / SPEC V1.41 / Design V1.52。B-N25-01仅因旧继续运行义务撤销而不再必需，不是补齐producer；严格schema/最小allowlist/G3/N25闭合待主控Gate，非业务GREEN/账户或实盘通过。本卡不建下游/解锁/重派旧卡，不改源码/四pin/配置/guard/activation，不联网或做业务测试。direct/helper及四pin/离线receipt独立本地PASS复用，run4411调查done不是账户GO。原durability表格5列/表头4列缺陷保持披露未修；历史FAIL/BLOCK/混合来源保留。

**T2冻结及后续最小实现清单（不是新平台）：** ①R25.2e.2严格S3/F2/A3/Q1及原两回执，Python/Rust同源，旧v2不optional化；②Design R25.N当前资格私有叶接原history/qualify/stage/commit，必要有限终态/当前义务与人工来源分开；③原双读/main→RunContext/options→seed保持同K0/B/R/期限；④运行期原严格等式/claim去重及失败停新增路径保留，用N25-04/05真实消费者证伪，不加X或旧款producer；⑤仅Design R25.N精确allowlist/G3/cfg(test)适配及定向联通，复用未变证据。不得恢复旧13archive、全历史扫描、第二reader/启动器/代理/checkpoint/全局writer证明。

未来真实动作仍须另有明确授权及对象/范围：最终候选/原入口及身份pin（源码变后新普通release验证），受控路径、公配B/bps/mode/期限与算法式实例化授权，值守/接管人与准入有效期，当次原双读/seed按R25.2e核清，原activation发布读回/guard精确CAS，至多一次controller和限定交易及期限结束接管。不能重施已取消的旧13完整proof，但未知当前风险/资金义务/归属/实际latch不豁免。撤单/SELL/redeem/提款/approve、外部消息/长期调度不随止损授权。未知STOP，不手清guard/latch、不绕行、不增Activation/token服务。

<a id="restart-only-1d6a"></a>
## R24：人工核对接管的最小行为合同（2026-12-03）

本节来源历史RFC V1.32 R24；本次显式R25按R25.1/2e取代旧U/完整已结束付款准入。下文仅保留原继承政策和非目标语义，不把旧U或旧13三读再施于新窗。旧R23全链/检查点/权限全集不恢复，历史失败不改判。

1. **一次性目标。** 仅允许固定旧窗、原账户/chain/资产/部署、完整既有声明，以及一个新run/window/authorization。复用原可信部署目录的一份有限人工接管批准，绑定身份、候选/公配、旧guard/activation、有效期、已核证据、操作者已知入口不并发确认、现金K、旧风险U及本轮R。缺失/漂移/过期/重复或结果未知拒绝；标记出现不得降级正常路径。无新公共CLI模式/任意路径。
2. **当次事实。** 沿原两次新鲜独立native读取及原controller启动读，身份/有序声明、分页/解释、Gas、旧单终态/结算/到账和空仓空挂单必须完整；不得有未知提交或占用。两读业务事实一致，原时间/原读取上限保留；不增加C<60s/<20s及扫块/根预算。首读失败不做次读，不增加第三个native reconcile。
3. **正确开账。** 固定B=66872000000000000002 atoms仍是交易预算。人工批准K来自可核的当次真实资金事实，不能用余额自动改B、不能由历史净差猜当前K。native解释、launcher/preflight、controller seed均核同一K，差1atom拒绝；K须足额。历史claimed/settled仍逐单核验/提交，但其已到账值不再加新窗opening claim credit。原后续baseline+本窗已应用delta/claim核对保持；不改公共AccountSnapshot/OrderVenue或一般PnL公式。
4. **复用止损。** L=20USDT是旧总阈值，不是预算；用已核保守旧风险U，0<U<L。将R=floor_to_existing_money_precision(L−U)冻结为原max_loss_usd，且0<R≤L−U，禁止向上取整/重置U/用派彩或净现金差抵销U。R=L−U时，在相同有效账务下等价于U+max(0,−PnL_new)<L；因原精度向下取整而R<L−U时只会更保守。原refresh_live_risk/check_locked/with_send_permit和sticky LOSS_LATCH不重写，不新增U状态。U及既有硬停未知仍拒绝；再次停机不自动重用本轮额度。
5. **原执行保护。** 保留原single-instance锁、持久guard、身份pin、activation读回/原CAS与至多一次派发，不能手清保护。未确认的发布/CAS/发送只记录真实阶段，不回滚或自动重试。原行情主源/时效、签名/费用/现金/Gas、单笔/市场/总额及退出语义不放宽。单次有人负责的运行模式/期限待上线单批准，不自行更改现配置。
6. **最小验收。** 必测：目标合法开账/预算不变/旧claim不重计；±1atom/身份/声明/批准漂移和未知占用拒绝；批准缺失/过期/同尝试重放拒绝；R经原Python→Rust参数及发送门消费、等号/低1atom/未知/已有latch拒绝与不解锁；非目标回归；原入口一条隔离联通。复用既有发送/锁/账务证据，只补受影响范围，不恢复旧全根/容量/双ELF组合矩阵。独立reviewer须在最终候选运行必要native检查并给0 open findings裁定；合成/离线不能替真实准入。
7. **生产门。** 本节没有实际K/U/批准、当次账户核对或实盘许可。离线PASS之后，单张上线单绑定候选/账户/B/R/期限/退出处置和确切写入动作，由操作者/外部执行系统复核后调用原入口，不另建Activation平台。


## R19：第③项原请求出口观测与共享配额调度（2026-11-26，需求冻结）

本节落实RFC V1.18 §R19，只覆盖③；R18及旧章节中的阶段状态保留其当时时点含义，以本节/元数据为现行状态。①②已签收未部署基线及证据见RFC §R19.1，不重开设计或重报节省。④后续未冻结/未实现。本节中的字段、结果名和公式为可测试的逻辑合同，不预定新公开API、Rust结构、模块/锁实现或live wire；这些由下一Design落实到原出口及原消费者。

### R19.1 输入、输出与观测口径

输入必须能确定同进程固定API部署、实际HTTP method/规范化route、下述bucket、发起该请求的原业务caller/优先级、原逻辑操作及页/批/认证尝试归属、取消/硬stop与原截止、请求前及响应时双时钟、HTTP整数状态或transport失败类别、有限数字配额/缓存头。caller封闭为DISCOVERY、BOOKS、ACCOUNT、EXECUTION、SETTLEMENT、CONTROLLED_SEND、CANCEL、OTHER；auth作为子操作继承原caller/优先级，独立原认证入口属OTHER。逻辑操作关联仅用进程内数字ID，页/批序号为非负整数，非分页为null；outcome封闭为SUCCESS、HTTP_ERROR、TRANSPORT_ERROR、BODY_ERROR、LOCAL_REFUSED、CANCELLED。页cursor、原URL/query、ids列表、body、自由status/错误链和凭据不作为观测值。当前调用者不得由异步任务全局可变标签猜测；账户解释调用market/category时仍能归到该账户读，而不全部标作发现。

每次原REST transport首次交接分配进程内单调attempt序号（此前为null，通过逻辑操作ID关联排队），记一笔本地发送消耗；每个分页、book批次、auth两路和401允许的唯一重读各自计数。沿原脱敏log固定输出：method、route模板、bucket、封闭caller、逻辑操作/页或批序号、attempt序号、queued/handed_off/completed或cancelled的类别、queue_wait_ms、从交接到完成的duration_ms、HTTP status/null、封闭outcome，以及已校验数字配额和头部可信度分类。时间差非负且须合法取时；无法确定保留unknown/null，不夹0。一次attempt只计一次handed_off，终态至多一次；本地拒绝/尚未交接取消为0HTTP，已交接取消仍算已发；若响应头已收到则保留已知整数HTTP状态，否则状态未知。日志用固定标签与整数，不记录秘密/账户地址/原header及任意字符串，不输出key/JWT/signature的摘要。

输出行为为：允许一次交接；尚未交接、可取消的有界等待；或尚未交接的明确拒绝。交接计数指首次poll可发HTTP的原transport future，未等同socket已发字节/服务端已扣额；即使Pending或立即失败仍保守计入本地预算，不能把队列future的poll算成交接。已交接后只能报告真实HTTP/transport结果，不把被取消future当成未提交。RPC/Binance/Coinbase不计入Predict REST，原timing::net_calls和audit/event数不冒充REST总量；不为得到RPC数字增加任何RPC。逻辑操作、page/batch与HTTP attempt是不同计数，分列而不相加重叠总数；服务端Remaining另列为反馈，不当成本进程实际扣额。沿现有tracing/原测试transport，不新建sink、指标服务或事件schema；日志失败不创造发送许可，也不篡改原关键审计失败语义。

### R19.2 scope、route与缺头保守预算

同进程同固定API部署的原request出口共用状态，涵盖client克隆、不同实例、账户/JWT/key及所有caller；没有可核公开APP身份时保守合并同部署，不按秘密值分桶或读取新凭据。主网/测试网部署独立，不跨进程持久化/恢复/分布式协调；换client/新run不得给同进程仍有效的配额重新充值。没有当前服务端限额证明时，本地保守上界为下表，不声称这些是当前key实际限额：

| bucket逻辑名 | 实际route匹配，移除query且参数用模板 | 本地上界 / 来源 |
|---|---|---|
| ORDINARY | `/markets/orderbooks`先精确匹配；`/series`及其rounds、`/markets`、`/markets/{id}`、`/categories`、`/categories/{slug}`、`/account`、`/positions`、`/auth/message`、`/auth` | 每60s最多240次；源自分析普通旧key240/60s，低于公共250/60s。批量books必须属本桶，不能按名称含orderbook套500 |
| TRADING | `/orders`及其子路由；单市场`/markets/{id}/orderbook`，参数必须确为原合法ID且非批量路径 | 每60s最多500次；分析保存的官方交易路由分类，不是本key额度证明，收到更低有效反馈立即进一步约束 |
| SEARCH_OR_UNKNOWN | 其余未在上两行精确识别的路径，含search；不凭相似名字升级 | 每60s最多120次，保守采用分析中最小默认类；同时占用ORDINARY及TRADING的本地额度并满足它们的有效反馈/冷却，避免未知路径实际共享已知桶却另获一份额度。未知route日志只记OTHER，不反显原path |

匹配优先以精确批量例外→明确模板→OTHER，不将每个route独立配置一份额度。scope/bucket是本地保守共享域，不推断服务端不同bucket一定独立或同名标签就是APP ID；已明确归桶的普通/交易路由不额外套跨桶总额。未知路由是显式保守例外：其反馈/429约束所有可能共享桶，但观测HTTP attempt仍仅一笔，不按占用桶数重复计算；不猜它实际属普通/交易/search中的哪类。若反馈显示本桶更紧则受其约束，未识别低于上述默认的真实自定义限额仍可能先产生429，须如实披露，不承诺首次即零429。全部method均计一次，包括冷认证/刷新和原已授权写；不为探知额度增加额外请求。

本地上界是滑动窗口保证：在时刻t的准入线性化点之前，对所有适用窗口w，未持占位的新请求须满足`S_w(t)+H_w(t)+1 <= L_w`；S是此前已交接、其发送时刻在`(t-W_w,t]`内的次数（不含当前待准入请求），H是已授予但未交接且尚有效的额度占位。当前请求已在H中时要求`S_w(t)+H_w(t) <= L_w`并转换占位为发送，不再加1。表中60s本地上界持续存在；当前反馈只能进一步收紧，250反馈不把240本地安全余量变成新增信用。W使用含暂停的单调经过时钟，不猜服务器自然分钟边界；这比服务端固定窗口保守，属于本次明确取舍而非把单route当250。允许健康低于预算的真实路径，不以永久全拒绝代替调度。

### R19.3 数字头、多窗与权威性

1. 有限解析范围：兼容单组三头`RateLimit-Limit / RateLimit-Remaining / RateLimit-Reset`，以及既有探针识别的同标签`RateLimit-Policy`之q/w与`RateLimit`之r/t配对。L/q及W为正整数，R/r为非负且不大于对应L，reset/t为非负相对秒数，不是epoch/毫秒；拒bool、负数、非有限数、溢出、截断及冲突重复。允许HTTP字段名大小写和合法空白；只接受完整、无歧义的条目，不沿探针正则挑子串跳过坏项。多窗按同一安全标签唯一关联，不按列表位置强配；日志仅输出校验数字及本地window序号，不透传远端标签。没有q/w的独立reset仍可仅作429冷却下界。该子集是本项支持范围，不宣称覆盖未取证的全部标准扩展。
2. 每桶支持最多4个不同有效窗口（含本地60s，重复同W合并从严）；这是覆盖当前单窗及有限多窗输入的本地支持边界，不是服务端政策只有4窗的事实。有限响应头解析需有字节/条目上限，具体界限由Design按原HTTP边界给出。不认识的fresh政策、无法关联/冲突的有效多窗或超过支持数，不选宽松子集：记POLICY_UNINTERPRETABLE，受影响桶保持本进程新准入拒绝（换client/run不清除），本run沿原错误/失败预算退出，不新增控制台探针或盲降到宽松默认。单组三头缺失/普通畸形且无可确认新政策时只记MISSING/MALFORMED，保留已有约束和本地预算；不能因一次坏头清空先前紧限额。没有服务端w的单组三头使用本地60s作为本项支持的已知窗口，若另有政策冲突则不能猜；新窗口单位不被识别时不伪装60s。
3. 当前可用反馈限定同桶、同部署、实际收到HTTP响应的数字头。明确cache HIT/STALE/REVALIDATED、Age>0、stale warning或缓存年龄无效者为缓存/不可信反馈；不提供新的剩余额度/重置，不证明当前服务端状态。DYNAMIC/MISS/BYPASS且Age缺失或0可作当前反馈；仅有s-maxage不等于HIT。无缓存来源信息为UNKNOWN，只能从严收紧、不能释放旧约束或增加信用。重复Remaining=249不是免费请求：所有本地交接仍计S。已缓存的429也必须触发本地冷却，不能因缓存标志忽略429。
4. 对可信反馈的每个窗口，receipt双时钟为C，reset为d，逻辑有效期是`C.utc+d`及`C.elapsed_ms+1000*d`；额度恢复须两者均到、任一时钟异常/回退/溢出不能提前恢复。每个反馈给本桶增加未来发送的上界：`G=max(0,R-U)`，U为不能证明已被该响应计入的本地其它已交接请求数（至少包括该请求开始时仍在途的其它请求，及此后交接而响应未确定覆盖者）。尚未交接占位还须扣除，不能让并发都消费同一个R；当前返回请求不重复从R扣一次。所有有效上界取交集，新/乱序/缓存响应不得回补已发/占位或撤销较早尚有效的紧约束。未来每次交接消耗各适用G，响应应用与准入必须有可线性化的顺序；精确归并/存储属Design，不允许用最后响应覆盖剩余额度。
5. 对多窗同时应用各自L/W及G/失效时间，最紧者阻塞；同W多个有效反馈合并从严，不丢独立较长窗口。学到的L/W政策保留，后续可信政策可更新，但不能在旧约束有效期内放松它；缺坏/缓存头不删除已有政策。旧反馈到期只移除该反馈的剩余约束，不能擦掉仍有效的其它窗、本地S/H或429冷却；本地到期消耗只按原发送时刻老化。正常响应R=0且Reset=0或缺坏时，剩余额度不得立即回满，按本桶最长已知W从本次receipt计一个保守禁止新交接的区间，沿原失败预算而非忙循环。坏/缺/缓存头从不续写业务receipt或创建服务器免费额度。重启无旧信用；本地预算和冷启动仍适用，不承诺知道外部进程先前已用多少。

### R19.4 429、并发、优先级与取消

429响应在头可见时即更新所属桶冷却，不能等body读取/JSON解析成功；保留该次HTTP计数。可信正数Reset以本次receipt+Reset为至少等待的双截止；缺失、坏、0或缓存/未知可信度反馈至少等待本桶最长已知W（未学习时60s）。后者若仍能独立校验出正数Reset，则取`max(最长已知W,Reset)`为等待秒数，只作冷却下界、不作补额依据，不能因为缓存/缺其它头忽略一个更晚Reset。所有生效截止均须双时钟都到，不把0当成马上可重试。已存在冷却只能取更晚截止，2xx/401/同值头不能提早解冻；同桶所有caller/优先级及尚未交接占位都重新校验。冷却前已交接者允许原事实返回，但其迟到响应不清429。跨bucket不无依据冻结；未完成的普通桶依赖仍阻断需要该事实的交易。单独Retry-After不替代已取证的RateLimit-Reset，不新增429自动重试。

本进程同一额度的并发竞争必须原子，N个并发请求至多获当前可用额度数；不能先发完再靠日志发现超量。允许正常原并发账户腿，不要求把整个读串行化。优先级为：P0原当前账户/在飞execution/结算与已授权安全取消（其必要auth继承P0）；P1当前行情/发送准备及controlled初始写；P2目录/round发现及无当前风险的后台元数据。同优先级FIFO；更高优先级等待时不得给新到的低优先级占位，但不抢占已交接请求；低优先级可因持续P0或期限而失败，明确记录，不保证外部额度不足时无饥饿。不另设未获依据的每类额度保留百分比，不借P0绕冷却或自动执行cancel。caller沿实际用途传播，方法名本身不决定优先级。

等待有界于原逻辑操作已有截止、run deadline、所属失败预算及取消/硬stop；队列/占位集合必须有Design给定的有限容量，超量明确未发失败，不无限堆积。任何占位取消/超时/未交接拒绝恰释放一次；一经交接，无论transport错误/429/取消都不退还本地发送消耗。冷却或截止与获得额度同tick竞争时，先重检取消/硬stop/期限，等号不发送。等待时不得持Broker/attempt/发送门锁，不用阻塞sleep拖住其它安全消费者。父失联/输出故障/人工stop沿原控制机制唤醒/拒绝，不等Reset后再处理；不通过drop已发future伪造0POST。

### R19.5 读失败预算与controlled原子发送

配额排队是原读的一部分，其request_at不得挪到获额/响应后；原book/spot/account freshness须含等候，receipt仍取真实完整解码/核验完成时点，不能改request_at或仅看刚取得的receipt来掩盖旧请求。对R14账户Read/Execution及既有Settlement streak，额度不足首次阻止取得必要当前事实时即进入相应原失败计时；wait/下一tick/新header/reset不能重置since，120s与原deadline任一到即原停止，不另外再给等待后的120s。只有实际当前完整成功读可按原规则清对应streak；不能用只获额、单页成功、2xx坏body或其它消费者成功清零。行情仍原failed_ticks，不套账户120s；R17固定签名expiry/尾查、R16现金600s、sticky stop均不改变。原已存在的超时可更早结束单次读；内层等待不能把外层失败升级为无限挂起。

原`request.rs::controlled_write`在`with_send_permit`内首次poll request future，`fills.rs::place_controlled_tracked`已在此前完成token/签名/链检查/ACK。新增额度必须先在最终同步许可之外完成可等待准入；其后仍以原guard/当前CheckTime复核账号receipt、generation、绑定hash/quantity/route、book/spot/request年龄、expiry、deadline、stop/loss/监督及FINAL_SEND。额度占位不是发送许可、不是MayHaveSubmitted，也不冻结freshness；可等待位置及同步二次准入的内部方法交Design。

在原同步许可至首次真正transport poll之间，必须再次验证本桶额度占位/冷却版本仍有效，并原子转换为已消耗；与并发429的胜负须可线性化。配额变紧/取消/超界且尚未交接时0POST、保留明确未发送证据，按原拒绝/错误与自身未用预占处理，不清旧tombstone/硬stop。不得在`with_send_permit`的first_poll callback里首次遇额度等待并返回配额Pending，不在State/handle/gate锁内await、sleep或再次排队，不先耗原发送许可再等待；不得使新的quota锁与原State→handle→gate产生反向等待。最终检查到首次poll之间无额外I/O/日志刷盘/认证或锁外异步间隙，原保护不被额度快路径替代。

首次真正交接后唯一future的Pending/立即失败/401/429/timeout/坏响应均不构造第二POST，不因预算回退重签或广播同hash，保留MayHaveSubmitted/Unknown及原预占/账务/同hash读取。官方429“不处理”不是本项授权修改原Unknown证明。只读401仍限原一次刷新重读，每次auth/重读独立受预算及原总截止约束；429不能触发401刷新分支或原请求helper自动重试。配额缺口读用既有ReadUnavailable安全码及固定日志分类；明确未发送的controlled拒绝沿原typed路径，已可能发送沿原SubmissionUnknown；不新增stop reason或自由错误文本。

### R19.6 可计算验收与收益归因

同一离线脚本化业务输入/分页/认证/并发/时钟，分别给出：logical操作/页或批、实际handed_off次数（按bucket/route/caller/结果）、未发送拒绝/取消、等待区间、Reset前后发送时点；HTTP总量只取handed_off并与transport逐条一一对应。RPC/其它服务及audit另列已有可证计数，不拿原timing计数代替；未测为未测。所有准入在其线性化点当时有效的`S+H<=L`与反馈剩余约束、冷却期间0新交接须可用事件时点复核。新反馈把L降到已有S之下或G降到已授H之下时，不追改/退款已发事实，所有尚未交接占位失去无条件发送资格；0新增直至重新满足新约束，不能要求撤销过去HTTP或以旧许可继续超发。

健康低负载、相同成功序列下，相对已验①②候选不增加任何REST/RPC验证请求，①合格旧历史后续详情/官方0读、当前全页matches继续，②原目标路由与300s目录语义/冷热计数不退回；健康受控候选可到一次fake POST，不能全拒绝。饱和/429同输入对照必须在已知冷却期实际阻止原会继续发的请求，恢复后仍能完成原必要当前读；不是通过放宽freshness/延后deadline/删当前事实/新增自动重试完成。节省只报该fixture实际被抑制的attempt，不重复归③为①②的24→2/冷6→2收益；不把分析339–352/min条件模型当历史HTTP或新实现产能。

### R19.7 原消费者必需验收（Design细化，后续Implement/独立Validate执行；本卡未运行）

| 编号 | 输入与真实消费者 | 必须结果 / 反例 |
|---|---|---|
| D19-01 | 原request出口/真实adapter下目录、rounds、批量books、单市场book、账户/订单分页、冷auth与一次401刷新；原log/transport双计数 | 每次交接一对一且route/bucket/caller正确，批量250证据不误用500、同桶不按route拆额；auth/页/批/重读单列，0POST本地拒绝不算HTTP；RPC/audit不混。跨异步caller不串标签；恶意path/query/body/header/异常含secret哨兵，log/Debug/持久流均不泄漏 |
| D19-02 | 原出口注入三头与q/w-r/t；正例单窗/多窗，缺坏/重复/冲突/负数/溢出/不支持窗口、DYNAMIC/MISS/HIT/Age/s-maxage/未知缓存来源 | 本地保守上界、全部窗及R-U同时约束；坏缺不补额，缓存249重复仍每次扣本地；250不放大本地240，未知/超支持政策不挑宽松窗；未知reset不按epoch猜；无新增探针 |
| D19-03 | 同进程不同client/克隆/caller/key标签同时请求、同桶余额只够部分；mainnet/testnet隔离、乱序响应/在途重叠、新反馈降限低于已有S/H及未知route | 额度/占位线性化、无双消费/重复充值/迟到回补；降限不追改已发，但尚未发全部重检；未知路由不另领可能共享桶的信用、HTTP仍一笔。正常账户原并发仍能完成，另client/new run不能清同进程旧冷却；不同部署不串；并发与内存边界/取消无泄漏 |
| D19-04 | 原多caller同桶收到429，body挂起/坏JSON、Reset正数/0/缺坏/缓存；迟到2xx、重复429及独立bucket | 头到即冷却，同桶Reset前0新交接、两时钟均到且其它窗可用才恢复；不清已有更晚冷却，不因另一bucket成功解冻，不自动重试；普通依赖失败不放行交易。HTTP429保留原typed读失败，不冒充旧历史冲突 |
| D19-05 | P0账户/在飞/结算、P1准备/POST、P2发现竞争；排队/占位前后取消、deadline/stop/父EOF/输出失败同tick | 预算与冷却对所有级别生效、高优先级先于新低级、同级FIFO，已发不抢占；有限等待/容量，未发恰释放一次，已发不退款。无Broker锁跨等待、无busy loop；无未获授权cancel/写动作 |
| D19-06 | 同原guard/handle/gate/controlled_write受控消费者：等待后仍新鲜正例；等待至freshness/expiry/deadline边界，获额后并发429/stop、同步最后检查前后竞态 | 正例最多一次fake POST且first poll确在原同步许可内；拒绝在交接前0POST、不伪造MayHaveSubmitted、不排队后发旧单；许可内无额度Pending/sleep/await。交接后Pending/立即错/401/429/timeout/取消/坏响应均不重POST，Unknown/tombstone/预占保持，不借quota许可替代原全部校验 |
| D19-07 | 原account/Broker/drive的Read/Execution/Settlement分别额度不足→短暂恢复，连续120s边界及原deadline更早、暂停/双时钟回退；R17/R16/行情回归 | since从事实首次被阻止起、队列/reset不重置；仅完整当前成功清本streak，不跨清、不伪造receipt/generation。120s等号及更早硬stop仍停止；R17固定expiry+尾查、现金600s不续命；行情保持原failed_ticks。错误仍安全typed、事实冲突硬保护 |
| D19-08 | ①②同真实adapter→account/Broker连续观察与原read_rounds/策略，加原producer→supervisor首次write→strict reader；原paper/live/发送/控制受影响回归 | 保持①24→2/部分24→4资格语义及②同5系列冷2/热1、两页冷3/热1；当前matches/本run claim/结果发布fresh现金及原Final保护不删。低负载不新增REST/RPC、原健康fake POST可走，429前后同脚本实际少发无效尝试并恢复；原严格wire/未知hash/±1atom/输出故障反例不变。不是仅limiter helper/纯公式或另造客户端测试 |

### R19.8 closed/open、必要取舍与阶段输入

需求closed：原出口计数/脱敏、同进程同部署保守共享、route例外及本地240/500/120上界、有限多窗及反馈从严、429reset、并发/优先级/取消、读预算和首次poll同步准入、D19-01–08。open需求语义为空；明确取舍为保守滑动上界可少于服务端固定窗吞吐、无公开APP身份时合并同部署可能过限流、缓存/外部竞争无法保证零429、不支持政策fail-closed；不降低①②降耗目标、10s门禁/≤5s目标或120s预算。上述本地规则不是推断当前key真实配额，不要求真实账户/API补证才做离线Design。

Design必须在原链内选择最小状态/函数/锁与取消唤醒、头解析和队列有限上界、同步额度转换/失效接缝、safe错误映射及原fixture的HTTP状态+headers输入，列精确allowlist/G3/身份闭包/可运行RED-GREEN及原消费者映射；不能改本节经济/配额/失败语义，也不新增runner/平台/依赖。RFC与本SPEC V1.18独立存在；阶段指针同步：Design现为V1.18 §R19.1–R19.9（t_edbfef11）。主控已放行独立Design阶段，仍须在后续Implement前核三文档一致性/精确allowlist/G3/可执行边界后另放Implement行政HOLD；done不代表③实现/业务PASS/生产许可，④后续未冻结/未实现。后续正式必要结果只用`data/reports/2026-11-26-btc5m-rest-quota-part-3/`及evidence，本阶段仅静态文档与Kanban交接，无结果报告/任务镜像。

## R18：第①项已核清历史基线免重复读取（2026-11-26，需求冻结）

本节对应RFC §R18，仅启动已完整核验、最终结算且现金账务核清的旧记录可按缓存资格免重复读取；原冻结时点的计划不代表当前进度（见 R28 开头）。R28 的 H/A 不参与下述缓存命中、失效回查或逐单资格断言，直接按 R28.2–4 核对，缺证即停；普通记录和 T 不变。不引入wire/schema、容器、函数/API或实现文件决策；这里只冻结同run内存基线的行为合同。Pascal已明确批准不再主动轮询该基线的字段修订，取代未实施60秒TTL建议及旧草案永久不可修订/逐轮全字段修订检测前提；不声明远端所有字段永不变化。

### R18.1 输入、输出与 scope

启动资格及后续解释缺失历史token时所需的逻辑输入如下；复用原事实类型/状态，不宣称已有一个新基线结构，也不要求新增finality证明字段：

| 输入 | 完备要求 / 用途 |
|---|---|
| 绑定上下文 | 同进程及冻结run、account（含chain、账户模式/地址）、deployment/资产/合约route；换scope不得继承缓存资格，跨重启不恢复；R28 另验历史来源。普通策略轮次/generation不是scope变化 |
| 启动历史 | 原声明订单/hash及完整执行/费用/账务、Final闭合与已证明净贡献、market ID、有序YES/NO token pair、目标token/side；声明或本地Closed不等于已证明。只包含原启动核验成功覆盖的旧记录 |
| 启动官方结算 | 原严格market/category完整round事实：币种/300s轮次/strike/provider、起止价格、oracle/trading/outcome状态、争议标志、payout及原round身份；沿原Confirmed及0/0.5/1精确兑付规则，不由文件存在或状态字符串推定 |
| 启动已核清账务 | 原完整账户/历史/官方结果消费者已成功接受的逐token解释及现金核验：`explain_positions_mode`、正claim的`claimed_cash_matches`，以及`seed_predict`的完整性/身份/持仓一致性、精确预算现金与原账户baseline输入。须指向同一成功启动输入；不得只以总现金拟合替代订单净贡献/官方结果/到账解释；零兑付沿原解释不造现金 |
| 当前观察 | 原完整分页/账务/余额/positions/open orders/全量账户matches/新执行及费用、当前receipt/generation、当前已观测新事实/矛盾；这些仍实际fresh读取，不从基线生成 |

判定结果仅有三种行为（非新公开枚举）：

- 允许复用：原启动完整核验已成功、该旧记录结算/现金账务已核清，同scope/目标且当前读无不一致/已知冲突；免其旧订单详情与官方market/category解释重读，保留原净贡献/结算及到账解释，不能据此重记收益或代替当前账户事实。
- 不具资格/不适用：非启动基线成员、启动未核清、输入不全或当前新事实使旧解释不再适用，走原必要严格证明及typed失败。未发布/争议/未到账不能补旧成功；读取失败绝不stale-if-error。真正换scope/重启须重新完整启动核验，不从旧文件恢复缓存资格；历史取证例外仅见 R28。
- 已知矛盾：当前读取或原消费者已发现结果/身份/数量等冲突时沿原硬停，保留预占/风险/旧证据；不得覆盖后重试或把冲突降为miss。已有硬stop永不被基线命中撤销。

最小scope覆盖同一冻结run内的连续完整账户观察，策略进入下一BTC5m市场仍复用相同旧历史目标；不同market不得混用。基线仅内存且成员固定为启动已核清历史，本run新增记录不纳入；缓存持久化、跨run/账户/进程共享不在范围；R28 不共享缓存。一次观察内去重不算完成。

> 修订指针（t_7fe32a05，2026-12-21）：持久化与跨重启共享的边界修订见 [RFC-07-009](../../rfc/07_trading/RFC-07-009-btc5m-archived-history-reconciliation.md) / [SPEC-07-009](SPEC-07-009-btc5m-archived-history-reconciliation.md)：仅经其资格合取与放行后允许本地持久证明在同 account/chain/deployment/资产 route 内跨 run/重启使用；跨 account/deployment/route 不共享；本 run 新增记录仍不纳入。

### R18.2 资格、失效及新事实发现

对历史目标i，`startup_qualified_i = startup_full_audit_succeeded AND startup_history_member_i AND order_final_accounting_complete_i AND strict_official_confirmed_i AND baseline_metadata_qualified_i AND settlement_cash_cleared_i AND startup_identity_route_bound_i AND no_known_conflict_i`；`eligible_i = startup_qualified_i AND same_run_account_deployment_route_i AND same_market_ordered_pair_token_side_net_contribution_i AND current_observation_complete AND no_observed_inconsistency_i AND no_known_conflict_i`。各谓词仅取上述原消费者实际成功输入/当前完整读的可计算真值，未知不当true；不再含远端字段永久不可修订或轮询全部修订源的条件。这里的完整round/provider是新增的“免重复读取资格”，不是对原启动准入或通用结算器的新拒绝条件：只允许实际已读的CRYPTO_UP_DOWN、BTCUSDT、CHAINLINK、完整起止时间且相差300秒、合法起止价格及原Confirmed共同满足者加入基线。仅这些附加元数据缺失/不适用/不匹配时，该历史目标不加入基线，保留原严格读取和原启动结果；可提交空或部分合格成员集。不得仅因此把原本positions_explained=true改成false或让启动硬拒绝；原身份/账务/官方结果冲突、未到账及原必要检查失败仍原样拒绝。原双fresh/审计全部成功后才可使用资格，任一启动必要检查失败不得部分激活；复用原事实状态，不新建资格平台。

1. 仅启动已核清旧记录的订单净贡献及结算/到账解释可复用；原双fresh/完整审计不使用尚未生效的历史基线跳读。当前余额/gas/allowance、positions、open orders、全量账户matches、新执行/费用、未结算/未到账claim仍fresh，原10s与失败预算不变。当前receipt/generation绑定实际当前采集，历史输入保留原观察语义，不伪造为新观察。
2. 同run内符合资格的旧历史，不按tick、固定60秒或其他TTL重读订单详情和官方market/category，无后台刷新。普通跨策略市场、当前generation推进或缓存访问不失效整批基线；不靠每tick全miss回到原读取来逃避降耗验收。
3. matches每次仍从第一页走完原完整分页，未知hash/token、净贡献/费用变化、持仓重现/数量不等及身份/route变化不能被基线遮蔽，受影响解释转原必要证明。未知历史仍原`RECONCILIATION_REQUIRED:UNEXPLAINED_HISTORY`；缺页/读失败不得当零或“无新事实”。已有`history_proven`仅是净贡献复用，不独立授予本项结算/到账资格，也不要求重做已验证的原记忆化。
4. 已观测结果修订、round/token/side或数量/route矛盾立即沿原`FACT_CONFLICT`或原typed硬保护；保留旧证据与风险，不覆盖/吞错。基线不主动检测远端未读到的字段修订或重组，不设检测时限承诺，不伪称“没有修订”；若原当前读取确已观测矛盾则不可忽略。没有资格是原严格读取/原失败，不伪造冲突；已知冲突也不能当普通miss。
5. 启动已核清claim留在原账户baseline，正claim不重复入账；零兑付不造现金，半兑付与±1atom拒绝不变。本run claim继续原exact_floor_mul/atoms、库存和现金核销；未到账仍CASH_PENDING/原不完整，不得以基线认定cash_complete。`account/runtime_claims.rs`中本run bound claim及`settle_controlled_live`/`revised_result`原路径、本run结果发布后的fresh账户/现金核验不改；不改变本轮Final轮询或通用`settlement_market`。
6. 跨重启/换run/换account/deployment/资产route不恢复 R18 资格，重新完整核验；仅 R28 允许同身份同路线重验历史前缀；旧proof/运行证据不改写。本地Closed、声明、空仓、总现金拟合、旧文件、REST终态或等待时长均不能替代资格公式。无TTL/服务/DB/WebSocket/finality平台，原fixed deadline、120秒读失败预算、sticky stop、未知提交保护及业务签名/交易阈值不变。

   > 修订指针（t_7fe32a05，2026-12-21）：持久证明的跨重启/换 run 允许条件与拒绝条件见 [RFC-07-009](../../rfc/07_trading/RFC-07-009-btc5m-archived-history-reconciliation.md) §10 与 [SPEC-07-009](SPEC-07-009-btc5m-archived-history-reconciliation.md) §4：在原换 scope 仍不继承的前提下，仅同 account/chain/deployment/资产 route 且满足其资格合取者可复用；仍无 TTL/服务/DB/WebSocket/finality 平台。

### R18.3 可计算成本与验收口径

同输入的一次启动后成功完整账户观察，以原消费者实际route计数定义：`C_base = C_shared + Σ(H_i + L_i)`，`C_new = C_shared + Σ(不复用目标的H_i + L_i) + V + D`。H_i为旧订单详情在原路径实际发生的普通REST次数（已有history_proven命中时为0），L_i为旧官方market/category解释实际次数；C_shared为当前账户等不变路径中实际计入普通REST桶的请求；账户matches仍全分页扫描，其交易桶请求另列，不混入该普通REST公式。V为本项资格/不适用检查新增普通REST，D为本项其他新增普通REST，互斥归因。正常合法基线目标后续H_i/L_i请求须为0，不能以新验证请求等价补回；净节省`C_base-C_new`必须为正，不能只报hit。启动完整核验成本单列并纳入连续观察总量对照，不冒充已省；分页/冷认证/不具资格/已观测冲突或失败路径另列，RPC及其它服务请求也单列，不混当Predict REST。

既有调查单页热历史模型中H_i=0、C_shared=2、11个独立market均L_i=2；24→2和5秒情景288→24/min仅在全部启动合格、V=D=0时成立，是引用的条件需求模型，非本卡新计算/实测或生产HTTP总量。旧保存的5条claimed_win/6条settled_zero不直接认证资格。必须用原启动成功输入形成可命中正例、证明后续实际少读；保留全部原请求、全miss或同观察去重不能签收，不把已有history_proven收益当本项新增。

### R18.4 原消费者必需验收（Design细化，Implement/独立Validate执行，本卡未运行）

| 编号 | 输入 / 原消费者 | 验收要求与反例 |
|---|---|---|
| D18-01 | 同一synthetic transport下原PredictFun adapter→account reader→Broker，原启动成功后至少两次独立完整观察，覆盖跨tick/下一market/generation及超过60秒 | 对照原路径与候选逐route计数：启动双fresh/审计仍实际执行，只有全部成功才生效；合格旧目标后续订单详情及官方market/category请求为0，普通REST净减少，跨60秒不刷新。启动/新增验证/RPC成本单列；全miss、同次去重、只测helper或公式均不通过；11目标情景逐目标说明资格，不能追认旧真实文件 |
| D18-02 | 原历史订单Final/完整执行账务→严格market/category→round/token/side→启动精确现金核验 | 赢/零/半兑付均须原完整成功输入及合格元数据才能成为基线；原缺必要字段/争议/未发布/未Final/账务缺失/未到账/±1atom/原pair或结果矛盾仍原拒绝或不完整。仅新增免读所需provider/feed/variant/时间元数据不合格时，不入基线但不强化启动或原官方判定，保留原成功/失败与后续严格读取；空/部分合格集提交不得冒充实际降耗，完整BTC5正例另测命中。不因启动必要失败部分生效。不凭Closed/声明/空仓/总现金拟合/文件存在命中；双fresh任一必要失败不准使用基线跳读 |
| D18-03 | 合法基线后的未轮询远端字段变化，与当前实际读到的结果/身份/数量/route矛盾分别注入 | 前者不新增旧结果请求、不声称检测或据此伪造冲突；后者必须原硬停并保留旧证据/风险/sticky stop，不覆盖或降为miss。无资格对象严格读取失败仍typed失败、不stale-if-error；本run官方结果读取中的revised_result反例保持 |
| D18-04 | 原全分页matches/positions/账户/执行读：新foreign hash/token、净贡献/费用变化、持仓重现/数量不等、缺页及失败；重启/换run/account/deployment/route | matches从第一页走完分页，异常历史及原失败码保留；当前变化不得被hit遮蔽，须原必要证明/冲突保护。真正scope变化不继承资格且重走原启动完整核验；普通market/generation推进不使全部基线退回重读。当前余额/开放订单/新执行仍实际fresh |
| D18-05 | 原claim/现金核销→账本/原producer→严格reader | 启动赢/零/半兑付账务与重复观察一致，旧现金/收益不重复入账；本run两种R16到账顺序、结果发布后fresh现金读、错净量/±1atom/未到账反例仍沿原路径。不把本run新增/未核清记录纳入启动基线，不仅mock claimed_win绕过原适配器证据链 |
| D18-06 | 原paper/live结算与账户/发送保护；原tracing或必要synthetic route计数 | 不改本run Closed+Accepted sync/Final、settle_controlled_live/revised_result及通用settlement_market；原fixed deadline/120秒读失败预算/10s freshness/阈值/sticky stop/未知提交保护不变。无新客户端/TTL/后台刷新/服务/DB/WebSocket/配额平台，不改旧proof；仅离线fixture/transport，不运行真实或模拟交易，不读真实API/账户/凭据。不以离线计数冒充生产配额或历史HTTP总量 |

### R18.5 决策闭合与最小阶段输入

本项需求已冻结，无未决语义输入：资格以原启动完整核验/最终结算/现金核清成功为依据，运行期明确不再主动轮询该历史基线的字段修订。公开文档不提升为合约审计结论；没有永久不可修订证明不再构成门禁，也不要求Design发明TTL/确认数或finality平台。未轮询远端变更的不可见性是已接受边界，不伪称仍逐轮检测全部旧字段。原始proof、旧运行/拒绝及研究事实保留，不追认历史验证。

下一阶段只需以本节及RFC §R18为输入，围绕原启动成功账户baseline和历史缺仓解释选择最小接缝、绑定/失效方法、精确allowlist与D18-01–06离线正反例；本节不抢写Design方法。本卡完成不自动解除既有Design行政HOLD，主控须先核两份V1.17独立文件/条款一致性，再放Design；实现、独立Validate及主控Closeout尚未完成，后项②③④继续未冻结/未实现。

> 修订指针（t_7fe32a05，2026-12-21）：RFC-07-009 的持久证明复用为独立修订链，Design 输入为 [RFC-07-009](../../rfc/07_trading/RFC-07-009-btc5m-archived-history-reconciliation.md)/[SPEC-07-009](SPEC-07-009-btc5m-archived-history-reconciliation.md) 及本次 §R18 指向修订；其 D09-01–12 与原 D18-01–06 并集，不删除、不弱化任一方。

## 发送前保守 edge 预检与候选级拒绝增补（2026-11-25，Pascal明确授权）

本节为用户本次“两个事情一并优化，由主控接手”的窄行为增补，优先于历史将所有SIGNED_BOUND_UNPROVEN笼统硬停的表述，不重开R17/结算/接管工程，不修改最坏资金或份额证明。分开“证明缺失/矛盾”与“已证明约束下经济性不合格”。本节不是已测试或生产放行结论。

1. 仅受控PredictFun live候选进入原下单准备时，在本候选RESERVE/sign/POST之前，用已有冻结gross数量Q、候选fee_rate_bps、candidate.fair、候选限价下原reservation现金A与原min_edge，按最终保守检查相同整数公式预检。N_min=Q-floor(Q*b/10000)；V=floor(N_min*fair)沿原exact_floor_mul；所需利润原子量沿原cash_at_limit_atoms(Q,min_edge)。仅V-A>=所需利润才继续；经济性不通过跳过候选、无attempt/预占/签名/POST，不停止窗口。预检是原live Broker准入，不修改共享core/paper模型输出及初筛fee模型，也不保证之后账户/时效/真实签名检查通过。
2. 原guard所有身份/hash/数量/fee/route/签名/receipt/generation/风险检查必须先通过；已证明且正的N_min下，仅经济性不合格、阶段仍为发送许可前的Candidate且原attempt仍Prepared/NotSubmitted时，使用原typed CandidateRefused/封闭INPUT_CHANGED，诊断保留EDGE_BELOW_MIN。沿原release_not_submitted仅释放自身预占、保留hash/tombstone及审计，清本候选，不stop、不takeover，下一原tick产生新candidate再评估；不重试旧candidate。
3. 在Window/send-permit或may-have-submitted/unknown/已发阶段，不扩大软拒绝；无法证明bound、零/非法数量、fee/route/identity/hash不符、算术或取时错误、账户异常、ACK/输出/父失联、loss latch等继续原硬保护。不能仅凭NOT_SUBMITTED或字符串包含edge把其他错误降级。不撤销已有stop，不重启旧run。
4. 共享小函数只复用已存在的minimum_net_shares/exact_floor_mul/cash_at_limit_atoms整数规则，预检和最终guard共用经济性判断；费率签名域原cap、min_edge=0.03、min_secs_left=30、10s新鲜度、预算/敞口/损失阈值、allowance、R17等待/Final、结算及接管均不改。
5. 原生回归分别证明：真实core合格但保守不足的历史参数候选在原Broker预检0sign/POST/RESERVE且运行继续；原guard已准备场景的纯经济性拒绝为typed候选级，Window/真实无证明仍硬错；拒绝后同一Broker/adapter/core下一新候选正常单次fake POST，旧候选不可复用。保留等号/±1atom、零数量/坏费率/身份/bound/未知发送反例，并通过原producer→Python严格reader消费。公式回算不是native RED；必须先原生RED再GREEN。

实现限定BOT原controlled.rs（小经济性helper）、taker.rs（仅准备前预检）、live_control.rs（仅已证明经济性分级）、原live004_regression.rs回归。必要原fixture最小参数化可用tests.rs/controlled/r16_fixture.rs，不新增平台/runner/schema。live_control.rs已1201–2400受控，本次仅替换原check_locked分支、职责不增，不继续堆无关逻辑；共享算法放controlled.rs以保持父职责。两binary重建至本主题新candidate-edge目录，旧制品不覆盖；原control selector及signer reader pin机械绑定、完整source身份新冻结。原shell/生产activation/guard不改，代码绑定不等于启动许可。本次Light Implement→独立Validate，0open才能离线签收，无真实账户/交易/生产写。

## R17：完整 accepted 执行事实的有界等待（2026-11-24）

本节仅实现RFC §R17，优先于旧R14补注中“所有在飞零成交一律120s”的解释。R16/冷历史/接管已实现，不重做旧Draft缺口或旧Gate；其账务、现金600s、unknown、Final、身份/额度及授权保持。事实及未取得的历史raw status/链状态见RFC §R17.1；本节为待实施合同，不是业务测试结果。

R5 t_74460a41原任务/验收将UNKNOWN与0合并为120s到点停机，完整零成交与真正缺失的区别当时未冻结；本节补足该生命周期语义，不追认旧实现违约、不归因今天launcher/reader，不重开旧卡。详细Git/时间来源见根因报告§6及RFC §R17.1。

### R17.1 唯一准入与事实分类

仅显式controlled PredictFun live启用；旧venue默认不提供lifetime便不获新宽限。正常pending须同时满足：

- 当前run恰一个未闭合且可能已提交的attempt；其记录及本次snapshot均Submission::Accepted，原accepted venue_order_id非空且精确匹配、signed_hash合法且同原bound、账户/chain/market/token/side/local_attempt及原requested/签名amount约束全部一致。Unknown、多owner、未知提交不进入正常pending。
- 必须是本次真实execution读取，完整分页、`gross_q_before == gross_q_after == accounting_gross_q == quantity.gross_q`，五现金/费用/库存项KNOWN且各覆盖当前gross_q；`accounting_complete()`及原apply/累计单调/费用/net/风险检查通过。零成交vwap沿原N/A语义，不强造价格。不能仅凭旧watermark、旧完整读或重复generation推断当前健康；重复旧generation不重置任何时钟或清真实失败。
- expiry来自该attempt原签名bound，正整数Unix seconds、可表示为UTC且checked毫秒算术不溢出，所有绑定一致；首次正常pending时尚未到该expiry。缺失、坏值、错hash/identity、无法证实归属不获宽限；错误沿原类型硬停，单纯不支持/缺expiry沿原unread预算，不推now+300、不回填AttemptRecord或改全仓构造器。

OPEN→Accepted/Open，FILLED/CANCELLED/EXPIRED/INVALIDATED按原submission/closure映射；未识别status→Unknown/Unproven，不能因历史accepted而覆盖本次Unknown。零/部分成交、Closure::Open或Unproven可在完整事实与上述准入下观察；不把FILLED部分量或终态文本直接Final。已有部分成交仍经原累计增量/费用/net/mark/generation路径，不能因gross_q>0就停止跟踪非Final订单；完整Final路径保持原判定，不强制所有成交等到expiry。

### R17.2 固定双时钟算法（唯一预算口径）

时间单位为毫秒；E为已验证签名expiration换算UTC毫秒。B为原UNREAD_FACTS_BUDGET=120s（生产120000ms；原测试参数可缩短，不改公开配置）。首次满足§R17.1时在原phase1.clock取得W0=(utc,elapsed_ms)，冻结完整逻辑键及E；记：

`remaining = checked(E - W0.utc)`（首次须>0）；`P_m = checked(W0.elapsed_ms + remaining)`；`T_w = checked(E + B)`；`T_m = checked(P_m + B)`。

这些值持有于原run内同attempt的等待元数据，跨helper返回/下一tick保留，不是每次调用的Instant。pending有效阶段为 `now.utc < E && now.elapsed_ms < P_m`；任一先到进入尾查，尾查结束锚点仍为T_w/T_m，不是在发现到期的now再加120s。最终有界条件为 `now.utc < min(T_w,deadline_at) && now.elapsed_ms < min(T_m,run_deadline_elapsed_ms)`；任一等号或超过不再恢复/新增风险。市场300s轮次结束不是E，MARKET_ORDER_TTL_SECS=300只解释原签名，不参与重建等待寿命。

每次tick、read前后、准备恢复及停止观察检查原双时钟。elapsed须包含暂停（现有SystemClock/CLOCK_BOOTTIME）；wall或elapsed相对上一读回退、取时失败、算术溢出均沿原DATA_UNAVAILABLE/时钟fail-closed路径，不夹0、不重锚。进程调度暂停至边界外，恢复即判超界，不能再补一段尾查；wall前跳可更早终止，wall回拨不能延长。成功读、重复快照、部分/晚到成交、generation变化、换市场、临时读失败与恢复均不重置W0/E/P_m/T_w/T_m；同一逻辑键不得删除后重建以续命。仅实际Final及原恢复条件成立后才清本次等待；硬stop/超界保留耗尽事实，原final收尾不能重新给它600s或120s恢复额度。进程重启不复用elapsed原点，仍走现行冷启动/人工接管，不新增恢复存储。

真正缺失/Unknown仍以首次该连续缺失起点U0计原120s双时钟上限；真正execution读取失败仍走R14 Execution failure streak及原120s，不因订单有较晚expiry而暂停。重入helper不能重置U0；收到新的、当前完整且绑定正确的成功读才可按原规则清对应失败，不清W0。连续缺失/读失败截止、T_w/T_m、原deadline/硬stop取更早者；交替正常pending与短故障不会延长固定生命周期。完整成功但矛盾不是“暂时失败”，立即沿原冲突保护；原已有硬停缺失分支不改成宽限。无expiry的旧venue/旧fixture保留原预算及拒绝语义，不授予推测性生命周期。

### R17.3 控制流、Final及终止优先

- 在原Broker/drive内观察：每个原poll tick仍sync同hash execution、原账户/必要mark/官方结果；候选被拒触发的re_read也消费同一份元数据，不能只从unread筛掉零成交后不轮询。正常pending不是RunControl硬stop或CASH_PENDING，`must_end`不因合法pending为true，但`may_add_risk=false`；各清失败/刷新风险分支也不得意外打开风险。无新RESERVE/sign/POST/补单/自动cancel，不创建第二runner或状态机。只中断只读future，不丢弃可能提交的发送future，不跨await持State锁或递归获取operation lane。
- 当前读先沿原consume_snapshot/apply/事件/账务消费。释放仍只由原Actual Final且完整分页/quantity/费用/net路径执行，normal pending和时间到期自身不释放；partial已证实支出按原账本应用，未用剩余预占不因等待释放。Final后风险/mark/receipt/generation/账户不完整仍不得恢复。清等待后下一原tick重采输入，经同DecisionCore/预算/ACK/最终许可；不对旧candidate续发。
- 每次观察先判已有硬stop、父/输出/loss/identity冲突、原deadline及已耗尽预算；与Final同tick时先关新增，Final可如实补事实，不撤销硬stop。deadline沿DEADLINE、真实读失败耗尽沿原READ_UNAVAILABLE/DATA_UNAVAILABLE、未知提交沿原保护；生命周期尾查耗尽仍无Final沿FACT_INCOMPLETE并接管，禁止新stop reason。FINAL不完整时预占/风险保留，不能因exit0标COMPLETE。
- 原ChainRead::closed不放松：完整FILLED且q=requested可闭合；否则必须认可终态FILLED/CANCELLED/EXPIRED/INVALIDATED，再有固定链块timestamp严格大于签名expiry，或同路由filled-or-cancelled/nonce失效。OPEN及未知status即使本机已过expiry仍不算Final；本机时钟决定“等多久”，固定区块证据决定“可否关闭”，两者不混用。
- 本次只允许原日志诊断，封闭字段为 `venue_status`=OPEN/FILLED/CANCELLED/EXPIRED/INVALIDATED/UNRECOGNIZED、`expiration`=验证后的Unix seconds或null、`block_time`=该次固定块Unix seconds十进制字符串或null、`closure_branch`=FILLED_COMPLETE/SIGNED_EXPIRY/CHAIN_CLOSED/NONCE_INVALID/STATUS_UNPROVEN/STILL_EXECUTABLE/READ_UNAVAILABLE；判定顺序严格复用上述原分支，非新增资金状态。既有log framing/长度/脱敏继续有效，无raw自由文本、签名、JWT、URL/body，无新event_kind、wire键、reason或sink；没有读到的值明确null，不造历史status。

### R17.4 必需回归（后续离线执行，非本卡已测）

| 编号 | 真实消费者路径 / 输入 | 必须证明及反例 |
|---|---|---|
| D17-01 | fake双时钟+native PredictFunTrader/account reader→原Broker/sync/resolve→drive；重放ledger的两组accepted/market_end/expiry/stop时点 | 在121.792/123.679s与各自107/105次完整零读取不误stop，持续同hash原读取；不是硬编码OPEN假称历史raw status，而是分别注入受支持status假设并明示 |
| D17-02 | 签名300s/缺失120s；E前/等号/后、E+120s前/等号/后，原deadline更早/同tick；晚调度至尾查外 | 正常完整零跨120s仍观察；尾查不从醒来时间起算，等号无风险恢复；成功读/重复generation/换轮/暂停/双时钟任一先到/回拨/缺clock均不能重置上界 |
| D17-03 | 实际REST双读/matches分页/chain固定块→真实Final/原producer/严格writer与reader→同run下一新轮fake执行器 | expiry后仍OPEN/UNRECOGNIZED、q部分FILLED、只有本机过期、只有零持仓均非自动Final；除原FILLED完整量分支外，链timestamp==E且无其它关闭证明仍不Final；认可终态+timestamp>E或原链/nonce证明才关闭。Final+当前账户/risk/mark/generation合法才可续轮，旧attempt sign/POST恰一次、无cancel/补余量 |
| D17-04 | 当前完整零→partial/晚到fill→Final，重复/旧generation、费用页缺失、数量变化、1atom差/overfill/错身份 | 原累计账务一次应用、净风险与预占规则不变；partial未Final不释放剩余/不新单；Unknown/缺分页/缺五项/错误hash或venue ID/坏缺expiry/多个owner不得宽限，真正缺失/连续失败120s仍stop，完整成功矛盾立即硬stop |
| D17-05 | pending先到与硬stop先到、读中deadline/loss/父EOF/control/output、与Final同tick | 无一被pending遮蔽，第一硬stop保留；终止后Final仅补事实，不能恢复；read可中断且无死锁/热循环，读失败成功仅清对应failure，不清生命周期 |
| D17-06 | 生产原有tracing→既有脱敏stderr/log边界；native producer→原first writer/reader；paper/live真实共同账务/结算/风险消费者配对 | 状态分类未知为UNRECOGNIZED、expiry/block_time缺则null、关闭分支准确，注入自由敏感status/错误不泄露；wire及旧合法流不变，paper/其它venue行为不变，R16现金/冷历史/旧接管不退化 |

每项至少由实际native适配器和原Broker/drive组合提供关键正反例，不以fake OrderVenue helper单测替代；fake仅transport/clock/订单签名替身，拒绝真实网络/凭据/账户/DB。最终候选身份与受影响回归由独立Validate记录在既有卡及其授权证据位置，本卡不新建报告或路径门禁。实现文件/G3及原测试保全见Design §R17.3/5；本卡业务测试、构建、生产/模拟运行均NOT_EXECUTED。

## R16：本轮生效增量（2026-11-23）

本节优先于下文同题旧条款和旧阶段叙述；仅替代 WAIT_CASH 立即结束、只接历史 claimed_win 的缺口及“精确回收仍不能在同 run 继续”的解释。F-008/MANUAL_PAUSE 仍禁止自动资金动作，不禁止人工/场馆既有机制回收经证明后在原风险窗口继续。已有 R14 读失败降级与 R15 提速、R13 局部核销/reader 清除均是保留基线，不是重建任务。完整事实/定位与证据限度见 RFC §R16.1；本节全部为待 Design/实现/独立 Validate 的合同，非完成声明。

### R16.1 范围与基线协调

BOT=`skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits`，下文 src/、tools/ 相对 BOT。两处已复核的真实缺口是 `src/bot/runtime/live_control.rs::RunControl::must_end` → `paper.rs::wait_controlled_stop` → `runtime.rs::drive` 对 WaitCash 立即 finish/return，以及 `src/service/predict_fun/account.rs::reconcile_account_history` 跳过 bound_orders 而 `src/bot/runtime/live.rs::claimed_payouts` 仅消费 snapshot.claimed_win。只接通这些缺口及 R15 三 minor/必要诊断，不重写账本、settlement core 或交易框架。

不变项：单笔金额、min_edge/min_secs_left、盘口/账户10s新鲜度及原 spot 规则、预算/allowance/敞口/止损、签名/ACK/首次发送原子门、identity/generation/unknown 保护。无自动 redeem/SELL/提款/approve、冷启动恢复、deadline延长或其他 stop/loss 解锁。paper 只复用现有纯规则作配对，不为 parity 改其账本。Pascal 2026-11-23 仅授权研发/离线验证；生产选择器、activation/签名授权、真实或模拟交易执行、网络账户/凭据/链上动作、生产DB/屏障/调度写入均不在本轮。mark_time 投影及暂时 generation INCOMPLETE 不扩成独立专题。

### R16.2 拒绝分类与兼容诊断

| 事实类别（说明口径，非新增 wire 枚举） | 判断依据 | 风险与归因 |
|---|---|---|
| 正常无机会/经济拒绝 | 原 decision 的 phase/reason/两侧诊断，未产生可提交候选 | 0新增风险；不是运行故障或交易所拒单 |
| 本地门禁拒绝 | attempt 可证明仍 NOT_SUBMITTED；原 candidate/guard/bound/账户/ACK 等分支拒绝 | 原候选级拒绝继续窗口，硬安全门按原语义终止；仅明确未发且无未决事实才释放本 attempt 未用预占，不影响其他风险 |
| 交易所终态拒单 | 确有发送且权威答复映射原 RejectedFinal/REJECTED_FINAL、终态和零成交/核算完备 | 不把 INPUT_CHANGED 或 HTTP status 单独当交易所终态；原闭合条件满足才释放 |
| 提交未知 | 已可能发送，timeout/401/坏响应/断线不能证明未提交或权威终态 | 保留同 hash/tombstone/保守预占，原同 hash 查询，无重新签名/POST；诊断不得将 Unknown 降成 NOT_SUBMITTED |

沿 `btc5m-controlled-live.v1` 的既有 order payload 增加唯一可空键 `diagnostic`，不增加 event_kind 或 reason。旧流缺键仅在内存规范化为 null，不回写；decision 继续原07-005诊断，不给无 attempt 的拒绝编造 order。新 producer 对本轮可达的失败分支提供有类型诊断；旧流的空值只能解释为 UNKNOWN，不能倒推 run018 各次拒绝原因。首次 writer、typed producer、关系校验及 canonical reader 必须同步支持封闭对象；老 reader 不保证能消费新可选字段，新 reader 必须消费原合法旧流，不以忽略未知键实现兼容。

diagnostic 非 null 时恰含下列键；没有自由 error/raw/body、额外账户详情、URL、密钥或签名字节：

| 键 | 类型 / 约束 | 来源与语义 |
|---|---|---|
| stage | enum PREPARE / SIGNED_BOUND / FACTS / ACK / SEND_PERMIT / POST | 实际发生拒绝或完成校验的边界；不是猜测的最后成功步骤 |
| detail | 封闭安全码 enum | 下述实际分支映射，不能由异常文本解析/拼接 |
| checked_at / checked_elapsed_ms | 既有 timestamp / 非负拒bool整数 | 本次检查的同一 CheckTime，elapsed 同本 run 原点 |
| tick_started_elapsed_ms | 非负拒bool整数/null | 本 tick 首次账户采集请求发起时的 elapsed；不从事件 wall 推测；拿不到为 null |
| book_receipt_age_ms / spot_receipt_age_ms / account_receipt_age_ms | 非负拒bool整数/null | 在 checked_at 按双时钟计算的各 receipt age，三者不得混成一个 age |
| book_request_age_ms / spot_request_age_ms | 非负拒bool整数/null | 各原始 request age，另列而不拿 receipt age 替代实际 freshness gate |

detail 允许集：NONE、UNKNOWN、BOOK_STALE、SPOT_STALE、ACCOUNT_STALE、FROZEN_INPUT、LIMIT_PRICE、DEPTH、ROUND_TOO_LATE、EDGE_BELOW_MIN、EMPTY_BOOK、ACCOUNT_INCOMPLETE、IDENTITY_MISMATCH、GENERATION_MISMATCH、ATTEMPT_MISMATCH、SIGNED_BOUND_UNPROVEN、RUN_STOPPED、ACK_UNAVAILABLE、READ_UNAVAILABLE、VENUE_REJECTED、SUBMISSION_UNKNOWN。NONE 仅检查成功；未被已知分支覆盖为 UNKNOWN。已有 core 的精确拒绝分支应映射到对应 detail；不得把所有 INPUT_CHANGED 归为 STALE。具体映射由 Design 逐分支列出，不准改变 guard 原求值/错误优先级、硬停与候选拒绝之分。以上只属诊断词汇，不进入 stop reason 集合；原 reason/diagnostic_reason 原字节与判定保持不变。

各 age=max(checked.wall−receipt或request.wall, checked.elapsed−receipt或request.elapsed)，两者都非负才有效；时钟倒退/缺时钟为 null，不截成0、不新增放行。新鲜度仍由原两时钟 guard 判定；account receipt 不代表链块时间，REST receipt 不代表上游 event time。诊断在原检查中取值、后沿原事件管道发出；SEND_PERMIT 成功时仅捕获固定大小的值，交给首次 POST 之前不得新增阻塞 I/O/日志确认/网络等待。身份/hash/account 故障仍按原 fail-closed，不因诊断字段可空而放行。

### R16.3 ≤5s 目标与 R15 三 minor 闭合

精确测量定义：T0=同一 drive tick 首次账户采集请求发起（前移账户读之前）；Tb=该候选决策实际使用的原盘口校验 receipt；Tp=签名及耐久 ACK 完成后、原子发送许可内最后一次校验完成、紧邻首次 transport handoff 前。主目标 `tick_to_send_permit_ms=Tp.elapsed−T0.elapsed <= 5000`；并列 `book_receipt_to_send_permit_ms=Tp.elapsed−Tb.elapsed`，不包括交易所响应耗时。拒绝在 Tr 发生时只报告 `tick_to_refusal_ms=Tr−T0`，不得伪造 Tp；在最后许可再次被拒时，Tp 不算成功发送样本。Tp 后的 transport handoff/POST 响应另按原 trace 留证，不能把网络答复叫 final check。

同次成功/拒绝应关联 candidate/attempt 与 §R16.2 的检查点，book/spot/account receipt age 三列、spot/book request age 两列，保留 null/缺测计数。≤5s是性能目标，不是新发送阈值；原10s门禁不得放宽。新报告列全部样本的 n、成功/本地拒绝/unknown 分组、p50/p95（nearest-rank）、max、输入/候选身份、RTT模型与冷/热历史条件；样本不足仅报告实测，不新增交易笔数或收益门槛。真实 PredictFun/BSC 目标环境测量 NOT_EXECUTED，必须另授权；合成/重放不签生产达标。

| R15 遗留 | 必须闭合的最小结果 | 不可接受的替代 |
|---|---|---|
| before JSON 重复 key/旧标签 | 新输出递归拒重复键、统一 measurement revision/指标定义/单位；同探针、同fixture、同RTT/次数及声明的冷/热历史条件才标直接可比。旧 before 原字节不改，标 NON_COMPARABLE；可复现的基线才另存新证据，否则只撤回旧直接比较并报告新候选绝对值 | 默默用 last-key-wins 修旧 JSON；拿 R14 生产13.8s与R15合成2.234s作前后比；为基线 checkout/reset/stash 共享树 |
| positions-first 缓存依赖 | 保留并发可证明独立的腿，history 在 lookup 所需 market 绑定可用后才能消费；增加“declared hash 不在 matches、market 仅 positions 提供且 positions 被延迟”的冷缓存反例与热缓存对照 | 靠调度偶然顺序、全局预热、catch 后放行或删除历史读取/未知 hash 检查 |
| balances/authorize 双故障优先级 | 有可注入 authorize 失败的离线 fixture；断言余额读取失败优先，其次可读但不足余额/零gas→原 INSUFFICIENT_FUNDS，再其次余额足够→authorize 原失败；每种0签名/0POST，受影响 preparation 竞争也按原顺序 | 只代码审查、只测单故障、因另一路成功而忽略失败或改变 reason |

R15 上游独立 PASS 与3 minor原结论保留；本轮逐项用新证据关闭，不回写历史卡。当前 `send_timing_bench.rs::book_to_facts_us` 截在 facts（早于 ACK/permit），旧 end_to_end 不含前移账户读，故0.860s/2.234s不能冒充上述主目标。fixture无历史hash意味着缓存收益未计时，必须如实标注；不要求为了显得更快重做已验提速。

### R16.4 精确 claim 归属及核销

1. 唯一主账仍是原 Broker LiveState；在其原锁/operation lane 内消费事实，不持锁跨网络 await。核销逻辑键绑定 `(run_id,risk_window_id,account_identity,attempt_id,signed_hash,market_id,token)` 及所依据 generation；复用已有身份，不把账户余额变化当 claim ID。恰好一个本 run owner 才可核销，错 token/foreign/多 owner歧义不猜归属。attempt须 Closed、execution pages/费用/net完整、剩余预占0；本 run bound_order不能因从历史扫描跳过而失去归属证据，也不能为补它把该单当历史收入重复计。
2. 设 Cb 为已保存 opening baseline 的实际 collateral（不是裸配置 C0），Ib(t)为baseline库存；Dout/Din为baseline后本run已唯一应用的实际交易净现金支出/收入，ΔI(t)为这些交易的实际净库存变化。三者均累计自baseline，明确排除下式单列的claim现金、claim库存移除与零兑付归零Z；故核销后的重复读也不会把claim再计入Din/ΔI。Q_i为本run闭合attempt可归属净份额。官方结果沿原严格 market/token-pair/side/round身份与非争议确认规则，p_i仅0、0.5、1，`P_i=floor(Q_i × payout_millionths / 1_000_000)`按原atoms乘除/溢出保护，不能从f64展示值反算；该floor是原兑付规则而非允许±1atom容差。
3. 对已核销集合 A 和本次拟核销集合 N，要求所有 i 的同token库存移除量精确等于Q_i、拟入现金精确等于P_i，且在同一完整、同身份、当前generation的账户读回中同时成立：`Cobs = Cb + Din − Dout + Σ(i∈A∪N)P_i`；`Iobs(t) = Ib(t) + ΔI(t) − Σ(i∈A∪N,token_i=t)Q_i − Z(t)`。Z(t)仅原已证明零兑付份额归零量，不含正claim且不产生现金；所有token分别比较，不跨token相抵。持仓/挂单完整分页、链/账户身份和原history新未声明hash检查继续有效。startup历史claim已纳入Cb，不再次加Σ；不能用 `C0+claims` 代替runtime已发生支出的全量等式。确认一组有多个claim时必须各自唯一归属，不靠总金额相等省略逐项核对。
4. “余额增加”或“positions空”单项均不构成入账；必须有原适配器/账户消费者的同目标库存与官方兑付证据，再用上述全量等式核对。外来现金无本run归属、错token、仍持有份额、差1atom、未闭合费用/generation或无法解释的额外风险一律不恢复；不能设置 positions_explained=true 来跳过证明。startup历史证明与runtime本run证明须分责，现有 ClaimedWin 的历史C0解释不能冒充本run现金证明。不新增资金工具调用/第二客户端/自动链上操作。
5. 官方结果先被runtime确认而账户现金未到：记录CASH_PENDING、保留K/claim与风险，继续有界读；现金及库存证据先被账户适配器读到、runtime结果尚未消费：仅保留pending evidence，不增加B/实现收益，立即按§R16.5进入同一WAIT_CASH并从首次该证据起计时、0新增风险，等原官方结果消费者确认后用同一核销条件再判。此“现金先到”不是官方未确认时凭余额猜结果；适配器能提供官方证明但runtime尚未消费是可覆盖顺序，两个消费者都缺结果时证据仍未知，不伪造ClaimedWin。不得让同一可归属pending证据在先后两次检查间被丢弃或误当foreign而提前终止；generation改变须新完整读回重证，不能拿旧pending绕过当前generation保护；真正无法解释的变化沿原reconciliation拒绝。
6. 重复官方结果、重复快照、同一claim再次出现只核销一次，旧generation不能回退；相同键不同Q/P是冲突，不冲销重入账。仅在完整读回、官方结果及等式都通过后原子提交claims/K/B/R变动，发一次有cash_received_atoms的CASH_CONFIRMED，canonical reader也仅应用一次；任一失败不部分记现金。若多个claim尚待回收，已证实项可以入账，但不得清除整个等待；reconciliation、payout和下一次RESERVE的序列由Design绑定到真实producer→writer→reader，不依赖手拼JSON。
7. 恢复前还须：无剩余经济持仓（零兑付链上残余单列）、无open/removing/unknown/inflight、预占0、当前generation/费用/账户完整且receipt仍新鲜；所有正claim闭合；无其他终止/loss/degraded，原deadline未到。核销成功不是直接POST许可：废弃旧candidate、重新采集输入并经原 DecisionCore、预算、签名、ACK及最终发送门。保留同轮tombstone，不补已成交余量。cash_complete只在全体必要现金事实闭合时为真。
8. 这是原账户事实模型内的精确归属，不冒称链上逐tx资金来源审计：若已有事实提示外部流或归属歧义，必须拒绝，不能用等式掩盖。观察上完全相同的外部转移/入金与兑付无法仅靠余额证明来源，不能宣称能识别任意抵消的外部流；真实运行仍继承账户独占约束。以后若要求此类链上provenance，需要另行授权数据/接口，不在本轮偷加RPC或资金动作。

### R16.5 WAIT_CASH 有界等待与原 drive 恢复

- 触发：原官方结果消费者对本run闭合净库存确认正claim且未核销，或账户适配器先提供同目标官方正兑付/库存移除/精确现金证据、但runtime结果尚未消费，二者任一先出现即READY→WAIT_CASH；后者只暂存pending evidence，不加B。若已存在不可恢复stop则不把它改成WAIT_CASH。首次进入记录原同一CheckTime W0及该批待回收身份，0新增风险；runtime后来消费结果、结果重复、部分核销/读成功或失败、轮次变化不重置W0。
- 独立等待预算：逻辑 `CASH_WAIT_BUDGET=600s`，复用现行 `live_accounting.rs::LIVE_TAIL_BUDGET` 的600s只读上限，不修改该既有常量；不是 `READ_FAILURE_BUDGET=120s`，也不复用读失败计数。有效等待仅在 `now.utc < min(W0.utc+600s,deadline_at)` 且 `now.elapsed_ms < min(W0.elapsed_ms+600000,原run经过时钟deadline)` 时成立，任一先到/等号即不得恢复；双时钟缺失/倒退不能延长窗口。W0仅在本轮等待完整清除时移除，未来另一轮真实新claim可另建等待，但总run deadline永不重设。
- 等待动作：`may_add_risk=false`，无新RESERVE/签名/POST；原drive按已有poll/settlement读取节奏继续账户/同hash执行/官方结果观察及原必要mark，不新建定时服务、不热循环。`must_end`/`wait_controlled_stop`不得只因可等待的WaitCash立即触发finish；不能只改must_end后仍由is_halted或entry_stop提前return，也不能在等待时跑出有资金副作用的策略路径。读操作保留原请求超时；等待截止/父EOF/控制及输出故障须能中断等待，不以长await延后发送关门。
- 清除：仅§R16.4全部通过且硬终止条件未出现，清除这一CASH_PENDING等待与其临时停新增标记；记CASH_CONFIRMED后继续同run原drive，直到新的合法轮次实际到原fake执行器，不能只断言内存Ready。恢复后输入、receipt/generation均重新证明，fresh receipt不免原检查。
- 终止优先：人工stop、原deadline、loss latch、父失联/控制/输出故障、unknown/事实冲突、读失败耗尽原预算或现金等待耗尽，立即取消恢复资格，走原有界安全收尾/final/return。CASH_PENDING是可撤销等待而非可遮蔽后续硬停的首因；后到硬stop作为新的既有stop事件保留、reader也锁住，历史CASH_PENDING不删除。终止首因仍按既有优先/先到规则保留；即使后来CASH_CONFIRMED可如实入账，也不解除硬stop或loss、不再RESERVE。`DATA_UNAVAILABLE→CASH_PENDING→CASH_CONFIRMED`与反向先现金等待后硬stop两种都必须锁住后续新增。
- 等待耗尽仍有pending：复用现有CASH_PENDING及takeover_required，final现金不完整；不新增“恢复成功”或stop reason来遮盖缺口。恰好在600s/deadline边界才读到精确到账，也只能消费事实/安全收尾，不能恢复。原deadline优先记录DEADLINE；已有更早硬stop不改。等待期间的瞬时Read/Execution/Valuation失败沿R14各自120s降级计数，成功只清对应失败，不能清cash wait；已成功读但账实冲突不是瞬时读失败，不能借120s或600s豁免。
- 收尾仍沿原30s清理/既有只读尾查，不因等待重新给现金恢复计时或再次开放风险；同一现金等待从W0到只读尾查也不重置600s额度。截止后缺必要事实如实INCOMPLETE/接管，无自动重启、redeem/SELL/提款/approve或清屏障。600s选择沿用已批准只读上限、避免新增数值/配置，不是到账SLA；真实延迟分布NOT_VERIFIED，run018的5.407s单例不用于推定分位数。

### R16.6 本轮可证伪验收矩阵与证据

本矩阵增量补充A-001–A-024；仅离线fake clock/transport，无凭据/网络账户/生产写入。下述是后续必须执行的覆盖，不是已存在测试名或本卡PASS。

| 编号 | 必需消费者/正例 | 反例 / 完成标准 |
|---|---|---|
| D16-01 | 原decision正常无机会；真实guard各可达拒绝→order诊断→首次writer→reader | stale book/spot/account分别、非过期INPUT_CHANGED的limit/depth/edge/round、identity/generation/ACK各分支；原reason/求值优先级不变，禁止自由文本/秘密/未知键/重复键，旧流缺diagnostic可读 |
| D16-02 | 明确未发本地拒绝后下一合法轮可继续，预占仅释放该attempt | 未发新增风险0；权威RejectedFinal与Unknown分开，timeout/401/坏响应不当未发、不释放unknown、不二次POST；硬安全拒绝仍硬停 |
| D16-03 | 新同版探针严格JSON、主目标T0→Tp及Tb→Tp、receipt/request age分列；冷/热历史有标记 | 旧before不可比显式声明，缺测计数；Tp含ACK/最终原子检查，end_to_end不漏账户采集；合成/重放不得签生产≤5s |
| D16-04 | positions-only market、declared hash不在matches，延迟positions且冷缓存→完整账户读；热缓存对照 | 不因history抢跑lookup误拒；新未声明hash仍拒绝；保留闭合记忆化/完整分页与错误优先级 |
| D16-05 | balances/authorize双故障注入，逐项固定§R16.3顺序 | 余额读失败、余额可读但不足/零gas、余额足够且authorize失败；0签名/0POST，原失败码不变 |
| D16-06 | 真实适配器账户/官方事实投影→runtime精确核销→producer→严格writer→reader→原drive：结果先到、现金后到 | 等待中0新增、drive未finish；精确到账后CASH_CONFIRMED且同run下一新轮实际到fake执行器，不补旧轮；非仅直接调用credit_claim |
| D16-07 | 反向顺序：账户适配器先证明现金/同token移除，runtime官方结果延迟；多claim分批到 | 确认前不加B/不解等候，不误foreign停死；最后结果到且全体闭合才一次恢复；一项未闭合不恢复 |
| D16-08 | 重复账户/官方/claim、旧generation重放及startup历史claim与本run claim同流 | Q或P差1atom、错market/token/side、foreign/外来现金、持仓未移除、未知owner/多owner、额外挂单/inflight/费用缺口/读页不全均不恢复；重复不重复B/R/收益，历史现金不算本run收益；零兑付/官方DRAW按原atoms规则 |
| D16-09 | fake双时钟测试W0+600s前/等号/后、原deadline更早、暂停与回拨；等待中短暂读失败后成功 | 不重置W0或延长deadline；读失败120s耗尽仍终止，成功读不清现金等待；硬stop/loss/父EOF/输出故障先后两序及与到账同tick均不再新增；终止后到账只补事实，final未闭环不假绿 |
| D16-10 | paper/live共同允许输入域，同core规则配对；R13/R14/R15受影响回归与最终候选身份/实际delta | 概率/方向/净EV/纯拒绝同义；live专属账户/现金/真实执行差异有明示，paper账本未改；保护门、历史run/candidate/证据、selector/activation未变；不把上游dirty按mtime算本卡越界 |

新唯一正式验收报告为 `data/reports/2026-11-23-btc5m-r16-integrated-validation/report.md`，原始证据放其 `evidence/`，新文件create-new不覆盖历史；取代下文针对初版的旧报告路径作为本轮输出位置。临时探针只用当前profile scratch，不建data/tasks或任务状态镜像。各项记录最终候选HEAD+实际delta/hash、原生argv/cwd/exit、来源/输入/运行条件与未验证项；旧独立证据仅在身份/输入仍适用时复用。Design给最小精确文件/符号/wire/reader映射、G3与离线命令，不能把这些任务再写成全平台待办；未同步Design不进入Implement。

本T1只改独立RFC/SPEC两文件并实际做静态实体/版本/互引/契约/scoped diff-check；Design只读。R16业务测试、真实环境延迟及claim分布、生产部署/选择器/activation/签名授权、真实/模拟交易和资金动作均NOT_EXECUTED；不重写R15旧卡PASS或自动解锁/归档旧blocked/triage。

## 既有生效契约：公开 run JSON 参数化（2026-11-22）

来源：t_298e36df 与 Pascal 本轮已授权 Light 决定。下文旧 100/2/2、98/1/1/10/20 及历史算术、FAIL、原始 bytes 均保留为历史示例；本节替代其“唯一合法数值”含义，不追认旧运行。新入口显式要求 `controlled_run={budget_usdt,duration_seconds,operations_mode}`，资金仅复用 `strategies.btc_arb.order_usd` 和 `strategies.limits.{max_order_usd,max_market_usd,max_total_usd,max_loss_usd}`。缺省时旧 paper/legacy/replay 行为不变；同一候选 binary 与通用 launcher 从一份公开 JSON 冻结全 run 参数及 config SHA，不从账户现金自动推预算，不换 config 复用 activation。

参数关系为 target≤order≤market≤total≤budget；各金额必须有限、正数、非 bool、无溢出，最多六位 USDT 小数且≤1,000,000,000 USDT（限定到微 USDT，保证现有 f64 DecisionCore 输入的公开十进制往返唯一；风险 atoms 从原始 JSON 数字 token 精确解析，不从 f64 反算；budget_usdt 另可为≤18 位小数的十进制字符串（按 atoms 精确映射，不截断、不四舍五入、不容差），使 C0 能逐 atoms 等于观察到的 collateral，其余金额仍限六位小数）。loss 独立为正，不要求 loss<exposure；原 0.5 USDT dust floor 保留，不自动缩单。当前公开示例 budget=97、target/order/market=1、total=10、loss=20、duration=86400、unattended，仅示例。预算 B=C0+R−K、NAV=C0+net_pnl 的 C0 与 loss/各 cap 全部取本 run 冻结值，原账户现金单独保留。实际 exposure≥total 沿原黏性停止，不重启。

新 controller 从配置 duration 生成 deadline；若显式 CLI deadline/mode 存在须相同否则拒绝。native options/run/context/runtime 与现有双时钟一致；supervised 0<duration≤21600、unattended≤86400，旧 unsigned 6/72h 与旧 signed 6h 不变。started/final/ended 与严格 reader 使用同份 frozen 配置，禁止通过任意预算常数放宽检查；旧 run007..011 只读兼容、不回写。

定向消费者：config.StrictJson/load_controlled → native options → Broker LiveState；arbitrage 原 order_usd→DecisionCore target→attempt；live.seed_predict 预算准入；taker 预占/可用额/check_caps；live_control FINAL_SEND/total stop；live_accounting project_window 预算与 loss；Python control 固定值/started/deadline 与 live_events 首写、关系索引、ended/reader。超大文件仅原位接线，参数解析与新测试放小模块，不扩既有 tests.rs；本次修改仍须由独立 reviewer Validate。

Canonical `tools/predictfun/btc5m_launch.py` 仅机械归位获准旧 wrapper 步骤，复用 control/live_guard/reconcile 事实及 lazy PortfolioMongoLoader。import/参数检查/默认预检无执行副作用。run/window/auth、声明订单 hashes、精确旧 ARMED 目标显式输入；完整新鲜≤900s、同账户/config 的 reconcile、positions/history、无挂单、外部流及 gas、现金≥budget 的资格检查先于 activation 改动、旧 ARMED 轮换、arm、秘密读取及 child。失败上述副作用为零；成功仍需显式执行授权；精确匹配一条旧 ARMED、不通配删除、不重试，保存旧记录及 activation 原 bytes。原 child 再核账户/预算；本轮仅 fake collection/activation/child 离线验证。

## 1. 需求摘要

显式 07-007 候选使 signed live 与 unsigned paper 共用既有 phase1_net_shares DecisionCore，原 Broker/venue 负责真实执行，不给 live 创建 PaperCash。输出新分版、严格白名单的 live 决策/订单/实际净额/风险/结束证据；旧 signed-null 输出不能证明本轮能力。有人策略 pilot 和无人单次运行共享经济/执行不变量，无人额外覆盖单实例、异常停手和拒绝冷启动。跨重启自动恢复及自动连续复投不在本轮；首次需要人工赎回时停新增，资金读回由原 SDK/人工承接。

本次t_dbf0157b仅按R25.2e有限当前终态/人工接管取消旧13完整付款准入；原双读/seed实测K0、2000bps整数R/等号停、B独立及所有实际硬停保持。迟到旧款在原账户/claim/风险/发送消费者排除本轮收益与额度，不可归属停新增。只交RFC/SPEC，Design待同步、无新候选GREEN或真实账户准入。

## 2. 范围与增量优先级

### 2.1 三类矩阵和事实来源

[RFC §2](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md)的“已验离线基线 / 真实工程缺口 / 生产授权缺口”三矩阵为本 SPEC 的分类依据。BOT=`skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits`；下列路径相对 BOT。

| 当前接缝 | 已有、不得重建 | 本轮必要差量 |
|---|---|---|
| src/bot/arbitrage.rs:69–73；arbitrage/phase1.rs | 唯一 DecisionCore、source/clock/EV/候选 | 显式策略契约与执行模式解耦，沿原 RoundTaker 接 live |
| src/bot/runtime/paper.rs:641–673,880–952 | phase1 时钟/事件/候选当前依赖 paper | 分离必要运行元数据，原 Broker live 薄适配；不是把 paper 撮合迁给 live |
| src/bot/runtime.rs:624–766；runtime/live.rs | attempts、tombstone、实际执行应用及 unknown 闭锁 | final-send guard、真实状态投影及窗口/停新增集成 |
| src/service/venue.rs；predict_fun/fills.rs:95–208 | snapshot/原子量、签名hash、单次POST/账户/权限/签名检查 | 现有适配器最后可能发送前调用同候选检查和耐久证据屏障；保持真实回执语义 |
| tools/predictfun/btc5m_control.py:957–1064,1565–1703 | 固定child、环境、监督、首次过滤、signed接线 | 显式live协议/值守选择、关键事实确认、互斥/冷启动拒绝与审计消费 |
| tools/predictfun/local_signer.py、cli.py、sdk_ops.py | 已有 keyring / lazy FD / 主网API / 资金工具 | 默认不改，只复用；仅直接必要兼容才可在T2逐文件证明 |

不是逐文件实现授权。T2 须把保留项与真实差量分开，给精确新增/修改路径、类型/字段映射、G3、动态加载隔离、离线命令。源码单位/行为与旧文档不一致时以当前源码和仍适用的独立证据为先，不重复修旧 unknown→planned finding。

### 2.2 有限替代、兼容与禁止

仅显式 07-007 候选替代旧 07-005 的 signed 不启 phase1、07-004/005 的 signed final-only/null、07-002/004 的无跨进程保护边界；只扩到本契约的单实例和拒绝冷启动，不冒称自动恢复。旧历史语义/FAIL 保留，不批量回写旧文档/事件。

默认普通 paper/live、其他策略/venue、replay/1、history、07-006 unsigned-only observer 和已运行 paper 不变；旧 v1/v2 仍只读按原版本解释。保留所有原安全 signer、RPC/身份/账户/预算/分页/去重保护，不因 phase1 标签或人在场绕过。混合模型/动量/OBI/alpha优化、主动退出策略、第二 core/Broker/OMS/runner、自动重签/补单/解锁、跨主机互斥、生产 DB/schema/依赖/服务/调度/profile/权限/commit/push 均排除。

本卡仅新增 RFC/SPEC，静态阅读和检查，不写 Design/业务代码/配置/数据库，不启动任何业务。本轮后续工程也只离线 synthetic/fake；真实认证、私有API/链上刷新、真实签名/订单/撤单/资金、外部告警及上线均另授权。

## 3. 功能规格与授权矩阵

| 编号 | 必须行为 | 失败边界 |
|---|---|---|
| F-001 | 显式 contract=phase1_net_shares；execution 与 operations_mode 独立 | 缺 opt-in 保持旧行为；不得旧 signed-null 冒新候选 |
| F-002 | 同 core 候选经济与提交前重验 | 裸 phase1 BUY、无上下文、普通末检过期或换源/身份变更不发送 |
| F-003 | 原实际 snapshot 记账、未知保留风险 | 不能拿计划量/模型费/订单status充实际净额 |
| F-004 | 严格 live 事件与真实消费者审计 | 坏事件首次落盘前拒绝；重要输出失败停新增、不假绿 |
| F-005 | 固定风险窗口、现金/预占/浮亏/费用分责 | 换run/换日/重启不清loss；未知不零填 |
| F-006 | 单host同账户单实例、拒绝冷启动 | 抢锁/屏障耐久失败不取signer、不启child；新run_id不能绕过 |
| F-007 | 故障停手与人工接管 | 不自动重启/重签/解锁/改salt，告警失败仍停手 |
| F-008 | MANUAL_PAUSE 资金回收 | 账面settled不回现金；WAIT_CASH停新增，无自动approve/redeem |

| 动作 / 验收层 | 当前T1 | 后续离线Implement/Validate | 以后有人值守真实动作 | 以后无人值守真实动作 |
|---|---|---|---|---|
| 文档、静态检查 | 仅本两文件 | 按阶段allowlist | 不自动需要改文档 | 不自动需要改文档 |
| 原消费者fake、合成子进程 | 不执行 | 允许，凭据/业务网络调用即失败 | 不是实际结果 | 不是实际结果 |
| 真实auth/账户/余额/RPC查询 | 禁止 | 禁止 | 明确目标/时间的只读授权后 | 同左，另含完整就绪/接管核对 |
| 签名、下单、撤单、卖出、approve、redeem | 禁止 | 禁止 | 各动作/额度/次数/期限/退出明确，外部执行及风控确认 | 同左；人在场通过不自动授予无人模式 |
| 自动重启/补单/新salt/清latch | 禁止 | 仅负例证明禁止 | 禁止 | 禁止 |
| 外部告警、生产Mongo/schema、长期调度 | 禁止 | 禁止，只fake接收者/存储 | 另具体授权 | 另具体授权；不能把本地事件说成已通知 |

## 4. 行为、数据与接口契约

以下是新增逻辑合同，不声称源码已有同名类型/API。T2 只决定内部签名、wire同义分组、CLI拼写和文件落点，不重选经济、恢复或授权语义。

### 4.1 模式、准入与风险窗口身份

- execution_mode=UNSIGNED_PAPER / SIGNED_LIVE；operations_mode=SUPERVISED / UNATTENDED。新live仍由原 signed-future-live 固定入口显式选择新契约，不另建runner；不能通过旧config或enable_trading隐式升级。
- 新候选 started 必须绑定：schema_version、strategy_contract、operations_mode、run_id、risk_window_id、固定 account_identity、候选binary/源文件/公开配置SHA、授权引用 authorization_ref、started_at/deadline_at、recovery_policy=COLD_START_REFUSE、cash_recovery_policy=MANUAL_PAUSE。authorization_ref是公开工程关联，不是凭据或自动审批token。
- account_identity 仅 {venue:PREDICT_FUN,chain_id:56,account_mode:predict-account,trading_address,signer_address}，继续07-003固定绑定，不能用signer当持仓账户。地址先严格0x+40hex，再按原绑定比较。run_id沿原受控格式；risk_window_id/authorization_ref沿同受控公开ID语法，不接受任意文本/路径。
- window覆盖一次已批准实验而非一进程/自然日；受控 run 的 C0 取本 run 配置冻结的分配预算（legacy 缺省 98 USDT，`live_accounting.rs` 的 `BUDGET_C0_USDT=98` 为历史常量；`live.rs` 的 `seed_predict` 中 `cash_matches_budget_and_claims(budget, collateral, claim_cash)` 要求观察到的 collateral atoms 与本 run C0 加已核验 claim atoms 逐 atoms 相等——含 claims，不等即 bail `CASH_BUDGET_MISMATCH`，早于任何下单；行号仅辅助（当前约 live.rs:782–788，随字段演进可动），`btc5m_launch.py` preflight 同义），不是凭空写入真实账户。startup完整官方对账及原预算确认通过，证实可用资金后才可在限额内活动。当前无真实预算授权，不给本轮填未来金额/期限/Gas批准。
- 准入先公开模式/版本/固定参数/期限/身份 → 单实例锁与持久拒绝屏障 → 原交易秘密来源/keyring → 单一child → 原完整账户/权限/预算核对 → READY。本文0secret计数指交易私钥/行情API/JWT读取，Mongo自身连接凭据只可由以后获批的明确存储绑定取得，不传child，不全量load_dotenv；测试注入fake存储且两类真实凭据读取都为0。失败不fallback、不自动sign-in/check-venue/approve；无有效监督控制通道的受控live拒绝。
- 当前paper及旧signed入口的原期限不能被新选项改变。新受控 live 的 activation 三入口共用 mode-aware 判定：`supervised` 时 `0 < duration <= 6h`，`unattended` 时 `0 < duration <= 24h`，等号允许、超限及未知 mode 拒绝；不把 unattended 授权扩到 supervised。具体运行仍须有效授权；native options、run/manifest 预算绑定和 runtime validator 同样共用 `OperationsMode::allows_duration` 的 6h/24h 完整精度判断，不用整秒截断放过超限；双UTC/包含暂停的经过时间任一先到即停；工程fixture可推进fake clock，无真实长跑。

### 4.2 phase1 live 经济与最终发送约束

1. 净份额模型/公式完全继承07-005 §4.1：h(p)=bps/10000×min(p,1−p)，q_net=q×(1−h(p)/p)，cost=q×p，EV=q_net×fair−cost，edge=EV/q（USDT/gross share），min_edge=0.03。BUY不再把份额费等值额扣现金；实际费用另来自官方事实，不替换成模型费。Down镜像、同edge选Down、q向下取整、模型/EWMA/20returns/300秒gap/5与10秒时效/30秒边界等不变。
2. common允许输入子域的paper/live同core输出同p_up/候选/净EV/原因；paper可Coinbase降级，signed保留Binance-only。signed遇Coinbase给SOURCE_NOT_ALLOWED，未签名/未POST；不伪称通过相同经济判断就获得相同执行授权。
3. phase1裸BUY缺candidate即CONTEXT_MISSING。唯一候选冻结原07-005身份、revision/source/epoch/clock/fee、q/limit/两侧诊断。live保留EVALUATE与PRE_SUBMIT，额外FINAL_SEND在最后账户/盘口/权限/认证/签名等待及关键证据确认之后、第一次可能POST之前。每次重新取合法CheckTime，以同core重新计算剩余期限/fair/edge并检查输入/期限/stop/loss/data/account gate。不能持Broker锁跨网络await；预占与最终本地check/send许可状态变更须在原原子保护下序列化。<a id="ordinary-checks"></a> **普通末检**仅指未来采用 [07-010 V1.4 §4.2.4](SPEC-07-010-btc5m-risk-stop-durability.md#step-checks) 的普通 SUPERVISED / UNATTENDED；其余路径含 R28/S4 保持原约。逐动作等完必要等待后同步正证监督、通信，各验原双截止、账户 checked、spot/book 请求年龄及适用源龄、轮次及同次经济重算（含适用 execution_edge）、签单 expiration 和全部必要库存原 mid 接收双钟与完整估值。首 poll 须在 AccountGate 内重新核，等锁失鲜拒，不重打戳。仅各自通过后突亡、非主动独立断管或非主动抢占致列举时间变化可留本步，不传下步；已知反证、主动撤回、硬停、止损、资金等仍拦至实际动作。按[逐项反控](SPEC-07-010-btc5m-risk-stop-durability.md#step-tests)验，无已证延迟上界，未证并发笔数与敞口上界禁用。
4. 原venue获取的最终book、fee、market/route和签名maker/taker约束必须可与候选核对；不同输入使旧candidate INPUT_CHANGED终结，不能悄悄沿旧fair签新量。若重考虑，只能在尚未可能提交、仍未入场且授权有效时，由原core新attempt重新评估；不是网络重试补单。signed金额必须遵守原限价、净EV及最坏现金/最低净到账约束；不能凭API的isMinAmountOut/slippageBps名字忽略实际已签约束。不能证明则SIGNED_BOUND_UNPROVEN，0POST。2026-11-21轻量纠错：本条“最终book与候选一致”只解释为最终盘口完整且足以支持冻结决策——非空、不越过候选限价、深度覆盖冻结股数；越限或深度不足均为候选级拒绝（释放本候选预占、按NOT_SUBMITTED记录证据、保持窗口，不终结整窗）；身份/hash/ACK/bound/账户/风控不一致仍为硬终止；缺一侧盘口为READ_UNAVAILABLE。其余语义不变。
5. 顺序：候选检查 → 原原子预占 → 原签名及身份校验 → 同hash的order证据经supervisor严格校验且确认耐久 → FINAL_SEND → 原单次POST。关键证据确认失败不发送；确认等待也不能延长freshness/期限。最后检查和交给POST之间不得另做阻塞证据写入/账户请求/等待；必要控制通道由T2复用原管道，不新建服务。终止发生在发送许可前必须0POST，已可能发送的不能靠取消future假装未提交。许可不代首 poll 末检。
6. live无paper PRE_APPLY“拒绝本地模拟成交”语义。POST后实际晚到/部分/负EV/过30秒/到期成交一律按同hash事实入账，即使已经停新增。能取消仅按预批准原cancel流程；不得回滚真实成交取绿灯。
7. 原core只有确认正净fill才confirm_fill；费用/net未知时不捏造净量。原round/intent tombstone从可能发送持续阻止同轮补单；确认正gross但net未知也须账户闭锁，不能因core尚未entered自动再试。部分终态也不补余量。同candidate至多一次初始提交，未知时同hash查询不签名、不广播重发，401/timeout不自动重POST。

### 4.3 实际执行状态：四个维度独立

沿原AttemptPhase/Submission/Quantity/Closure与ExecutionSnapshot，不新造替代OMS。公开投影使用下列固定枚举，原映射由T2按源码逐字段绑定。

| 维度 | 值 / 转移 | 允许与禁止 |
|---|---|---|
| attempt_phase | Prepared → MayHaveSubmitted → Submitted / Closed；Unknown可停在MayHaveSubmitted | hash在可能发送前保留；明确未发才可回收；进程死不当Closed |
| submission | NotSubmitted / RejectedFinal / Accepted / Unknown | HTTP201只是Accepted；异常可能发送即Unknown，不重签 |
| quantity_class | UNKNOWN / ZERO / PARTIAL / FULL | 依据权威实际gross而非净到账或FILLED状态；MARKET部分FILLED仍PARTIAL |
| closure | OPEN / REMOVING / UNPROVEN / FINAL | removalLockedUntil未到、remove accepted、网络错、空列表均不证明FINAL |
| accounting_status | COMPLETE / INCOMPLETE / CONFLICT | quantity已知可核算不全；已知费用0须明确事实；每字段coverage保存 |
| payout_status | UNRESOLVED / CONFIRMED / CONFLICT / CASH_PENDING / CASH_CONFIRMED | 官方结果、链成交settled和赎回到账分别判断；DRAW按官方0.5 |

- 实际Q/C/fees/net依原snapshot完整字段或明确官方映射，按官方ID或完整单调累计coverage去重。generation旧值不回退，矛盾累计/费用修订不自动冲销；partial补齐时只记新覆盖，不重加份额。
- COMPLETE且FINAL时才释放未成交余量；单量全额但费用未知仍占用/停新增。数量完整零且权威不可成交才释放，VWAP=NOT_APPLICABLE，不是0。
- matched、链settled与cash_received各自给可核事实，order_id/signed_hash/tx_hash不能互换。链settled的交易hash不证明用户已redeem。
- 只读查询可有原有界重读/分页；不得新加写操作自动重试。rest受控仍拒绝；意外/继承挂单或撤单竞争保留全部风险，不因本策略不maker就忽略它们。

### 4.4 风险、单位、费用和可用现金

原子量均为十进制ASCII字符串：无符号`0|[1-9][0-9]{0,77}`且≤U256最大值；带符号USDT损益为可选单负号的同义规范整数，禁止−0。ID/hash先格式再比较：market/token沿1..78位十进制ID；signed_hash/tx_hash为0x+64hex。venue_order_id是原API返回的String，不是market/token十进制ID；新公开order-ref类型限定`[A-Za-z0-9_-]{1,128}`，按原字节保留、不得截断/重编码/替换为hash，越界则FACT_INCOMPLETE并保留原signed_hash查询。不用自由响应文本。时间RFC3339显式UTC/offset、毫秒精度，elapsed_ms为拒bool的非负整数；重启不混用经过时钟原点。

- 金额/份额保留asset、decimals与atoms。当前支持部署转换沿原1e18路径，仍须核实metadata一致；缺decimals拒绝，不猜6/18。USDT、BNB、shares不可混加；VWAP/模型价是USDT/gross share，不是持仓成本单价。gross与net原子量严格区分，展示小数不能反馈预算判断。
- 成交实际现金出入用net_cash，份额用net_inventory；额外USDT费只在尚未净额时纳入，份额fee不再从现金/PnL重复扣。累计费是展示项，不从已经净额的NAV再减一次。不同fee币种不支持则INCOMPLETE，不取0。
- 风险窗口C0取本 run 配置冻结的分配预算（legacy 缺省 98 USDT，`live_accounting.rs:32` 为历史常量）；K为该窗口尚未回收成本（含到期未兑付），P为仍可能增加的最坏现金预占。单笔最坏现金（含可能额外现金费）0.5≤w≤1（下限 `live_accounting.rs:30 MIN_ORDER_ATOMS=0.5`，上限 `MAX_ORDER_USDT=1`）、市场K_m+P_m+w≤1、K+P+w≤10（`taker.rs:419–436`、`live_control.rs:386–395`），且足够真实/预算可用现金。原q向下取整后不满足最低金额就拒绝；不提高单笔/市场上限、不改fee公式/参数、不自动缩单凑成功。
- 当前实际敞口 `K+P >= 10 USDT`（含等号）触发既有黏性 stop，沿 graceful cleanup/final 进入原 drive 返回，不空转、不重启；使用既有 `MANUAL_STOP` reason 与安全 `TOTAL_CAP` detail，不新增事件或错误类别。候选 `w` 尚未预占时不计为实际敞口；`K+P<10` 但 `K+P+w>10` 仅拒候选。保留已有 stop、20u loss latch、在飞/未知订单的保守余量、unresolved 和人工接管，退出不等于平仓。
- 预占占用为同单已确认成本+尚未闭合余量，不能把整笔R0和确认成本双算，也不能低于max(R0,已知实际更高风险)。未确认风险不默认为0；实际超预占保留更高实绩并halt，不裁剪。P是B受限部分，不能再从NAV重复扣。
- B为窗口真实已到账现金的预算余额，从本 run C0 开始（legacy 缺省 98；`live_accounting.rs:32` 为历史常量），只按归属已核的实际现金支出/收入变动；真实总账户余额另外读回，不代替B。可用额≤B−P且≤完整账户读回的可支用USDT减未闭合预占；不把未兑付余额当现金。无法解释的入金/提款/其他客户端交易导致RECONCILIATION_REQUIRED，不自动改C0。
- V为净持仓的有效原mark价值与已确认待兑付claim价值之和，同一资产不可同时作share/claim双计。U=V−K；R为已实现净收益；完整、无外部流的窗口满足B=C0+R−K、NAV=B+V、net_pnl=R+U=NAV−C0（legacy 示例 C0=98）。官方已确认零兑付可移除其经济成本并实现损失，链上残余无价值份额仍独立披露；非零claim在现金/烧份额读回前保留成本，不以预计赎回实现现金收益。真实读不全时相关派生值null+原因，不能强套恒等式反推未知余额。
- mark沿原mid与原有效性；不是模型fair/保证清仓价值。浮亏必须计入20阈值。为与原子现金对账，live估值换算按原有效mark保守向下到USDT原子量，注明VALUATION而非链上cash事实；不修改paper模型/mark。loss判断原子量≤−20 USDT含等号，阈值无epsilon；未获得可用mark/完整风险时DATA_UNAVAILABLE停新增，不能用成本/旧mark证明安全。
- loss_latched一旦真，在同窗口永久真；下一tick、结算回升、换日、换run/重启/改配置不得清除。同tick成交/费用/估值/结算后更新以及每个FINAL_SEND前都检查；native费用BNB单列，不把BNB加USDT。gas_status=NOT_MEASURED / KNOWN / UNAVAILABLE，NOT_MEASURED不等于0；KNOWN需同payer/tx/读回依据，归属不明不得乱扣。本方案20只为USDT累计净损失停新增，不包括无转换依据的BNB；真实授权须另给Gas支付者、BNB可用/消费预算及停止条件，缺则不启动。2026-11-21轻量纠错：本支持的Predict Account路径保留原ChainRead不变，Gas payer必须等于固定account_identity.signer_address；trading_address仍为USDT持仓账户和锁/屏障作用域，不能替代Gas payer，不新增任意支付者RPC。无新增模型汇率、无保证总损失/回撤≤20声明。

### 4.5 新live事件、严格白名单与真实消费

新schema_version固定`btc5m-controlled-live.v1`；只在显式07-007 signed候选接受。原BTC5M_EVENT framing/64KiB行界/每数组1000界保留，不能用新schema放宽原v1/v2；每次版本按started绑定，禁止混流。event_seq从1严格递增，无重复倒序/漏号；bad line不先write后清洗。

新envelope仅以下全部必填键，nullable明确存在；payload按kind精确匹配下面字段。不存在自由detail/raw/body/error字典。所有对象递归拒未知键、重复JSON键、NaN/Infinity/bool冒数、非法null/enum/身份/关联。验证成功才提交关系索引/写盘，写盘失败不重试可能资金副作用。

| envelope字段 | 类型 / 可空 | 含义 |
|---|---|---|
| schema_version | 固定string | btc5m-controlled-live.v1 |
| run_id | 原受控ID，非null | started匹配 |
| risk_window_id | 受控ID，非null | 窗口不会因run变化重置 |
| event_seq | positive integer，非null | 本run顺序 |
| event_kind | enum，非null | decision / reservation / order / execution / reconciliation / loss_latch / stop / recovery / payout / final |
| event_time | timestamp，非null | 产生事件时点，不伪装报价/官方事实时间 |
| market_id | id/null | 关联市场时必填，否则null |
| token | id/null | 关联token时必填，否则null |
| accounting | accounting对象，非null | 原Broker风险投影，字段如下；合法未知保留null/status |
| payload | kind严格对象，非null | 下表的字段，不能添加未列内容 |

accounting每个键必有：cash、available、reserved、cost、realized、unrealized、nav、net_pnl为对应USDT原子量字符串/null（后三者及realized允许符号）；loss_latched为bool；status=COMPLETE/INCOMPLETE/CONFLICT；reason为§4.9枚举；mark_time为timestamp/null；pending_claim_value为USDT atoms/null；gas_status沿§4.4；gas_paid_atoms为BNB atoms/null。原始代币shares在execution/positions里，不跨token求和称财富。COMPLETE须关键现金/预占/成本/R/U/NAV均可知且恒等式成立；未知snapshot不能使旧真实K/P消失，reserved至少保留已有保守值。gas未测可不影响USDT恒等式，但不能宣称全币种全成本收益已知。

| kind | payload全部字段 / 类型 | 约束 |
|---|---|---|
| decision | decision:07-005 §4.5同义完整对象 | phase限定EVALUATE/PRE_SUBMIT/FINAL_SEND；strategy_contract固定；FINAL_SEND不叫模拟PRE_APPLY；其他null/clock/两侧诊断沿原合同 |
| reservation | candidate_id:id、attempt_id:id、action:RESERVE/RELEASE、worst_cash_atoms:atoms、remaining_atoms:atoms、reason:enum | 同候选/同attempt；RELEASE仅权威闭合/明确未提交；数值是现金预占不是股份 |
| order | candidate_id:id、attempt_id:id、signed_hash:hash/null、venue_order_id:order-ref/null、attempt_phase:enum、submission:enum、request_gross_atoms:atoms、max_cash_atoms:atoms、min_net_shares_atoms:atoms/null、expires_at:time/null、removal_locked_until:time/null、reason:enum | 签名后hash非空；初始Prepared可无hash；首次可能BUY POST前完整signed bound/hash耐久、min_net_shares非null且>0；lock未知不能当已到期 |
| execution | attempt_id:id、signed_hash:hash、venue_order_id:order-ref/null、generation:positive integer、observed_at:time、pages_complete:bool、quantity_class:enum、gross_q_atoms:atoms/null、accounting_gross_q_atoms:atoms/null、closure:enum、final_gross_q_atoms:atoms/null、facts:对象、delta:对象、tx_hash:hash/null、settlement_status:UNVERIFIED/MATCHED/CHAIN_SETTLED/CONFLICT、settlement_checked_at:time/null、reason:enum | facts/coverage及delta见下文；PARTIAL可FINAL；不能用FILLED补请求量；有tx_hash不等于CHAIN_SETTLED，须同交易receipt及同目标状态证实，否则保留UNVERIFIED/MATCHED，不能暗中增加未授权RPC |
| reconciliation | scope:STARTUP/RUNTIME/HANDOFF、checked_at:time、complete:bool、collateral_atoms:atoms/null、gas_balance_atoms:atoms/null、positions:数组、open_hashes:hash数组、foreign_risk:bool、reason:enum | positions每项仅{market_id:id,token:id,net_shares_atoms:atoms,cost_atoms:atoms/null}；只输出窗口关联最小事实，陌生风险标志而非任意隐私全表；读全成功才complete |
| loss_latch | latched:bool、trigger_net_pnl_atoms:signed atoms/null、reason:enum | latched必须true，不能输出解锁；未知损益停新增不伪造触阈值 |
| stop | stop_new_risk:bool、reason:enum、takeover_required:bool、alert_status:LOCAL_RECORDED/DELIVERED/UNAVAILABLE | stop_new_risk必须true；DELIVERED只用于以后已授权接收者确认，当前fake不得冒外部送达 |
| recovery | policy:COLD_START_REFUSE、state:ARMED/RECONCILIATION_REQUIRED/HANDOFF、reason:enum | 不承载可交易余额/自动reset；与持久屏障关联 |
| payout | status:enum、payout_yes:number/null、position_net_atoms:atoms、claim_value_atoms:atoms/null、cash_received_atoms:atoms/null、tx_hash:hash/null、observed_at:time、reason:enum | payout只取合法官方身份/结果；CASH_CONFIRMED须同目标份额/现金读回；未知保持null |
| final | run_status:COMPLETED/STOPPED/INCOMPLETE、stop_reason:enum、execution_complete:bool、cash_complete:bool、audit_complete:bool、takeover_required:bool、unresolved:数组、positions:数组 | unresolved每项仅{attempt_id:id,signed_hash:hash/null,closure:enum,reserved_atoms:atoms,reason:enum}；positions复用reconciliation结构；完成运行≠无持仓，pending不得假现金闭合 |

2026-11-21轻量纠错：stop与final的payload各增加一个**可空键`stop_detail`**，值为原生代码中已存在的失败码字符串（例如ACCOUNT_LEDGER_MISMATCH、READ_FAILED、LOCAL_ACCOUNTING_UNPROVEN；无诊断时为null；非法/超长值按`UNKNOWN`），仅用于停机归因，不承载自由文本、地址、URL或凭据。对应`ended.json`增加可空键`incomplete_detail`并原样透传该值。其余payload字段、封闭白名单、reason枚举，以及停机/放行判定语义一律不变。

2026-11-22轻量修复补注：旧v1 stop/final缺少`stop_detail`、旧ended缺少`incomplete_detail`时，仅在内存中于精确键校验前补null；其他必需键及未知键仍严格校验，不回写历史、不补造final。私有账户读请求在原边界按ApiError整数status、reqwest/serde_json错误类型安全投影为固定操作标签加既有READ_UNAVAILABLE/FACT_INCOMPLETE码（HTTP另带整数状态，如`POSITIONS_READ_UNAVAILABLE_HTTP_503`）；VenueError原reason及既有短码保留，未知自由文本仍UNKNOWN，不保存body、URL/query或原始stderr，不增诊断sink/重试。该补注不认定历史run006的原始根因。R1修复：账户请求类型投影不保留原始cause；启动及runtime账户检查返回前只保留安全类型code/step/reason或既有短码/UNKNOWN，Debug链、普通日志与持久协议同样不得披露原始错误。

2026-11-22 R2b事实补注：`signed_hash`仅为事件投影口径（`live_events`按hash归属本窗口订单），不参与账户delta放行；`open_orders`放行规则只认`venue_order_id`——仅当恰好一个attempt已ACK、持有`venue_order_id`且未闭合时，列表每一项都必须等于该id才放行，hash命中不足以豁免；启动路径仍对任何非空挂单列表拒绝。

execution.facts恰含gross_cash、collateral_fee、share_fee、net_cash、net_inventory、vwap六键。每值为严格{status:KNOWN/UNKNOWN/NOT_APPLICABLE,atoms:atoms/null,coverage_gross_atoms:atoms/null,reason:enum}；gross_cash/collateral_fee/net_cash单位USDT，share_fee/net_inventory单位该token份额，vwap沿原适配器固定点单位。status=KNOWN必须atoms/coverage非null，UNKNOWN必须atoms=null；NOT_APPLICABLE仅确认零成交的vwap，其atoms=null。coverage来自原snapshot字段覆盖，不从新gross倒推；不足覆盖不得称COMPLETE。

execution.delta恰含gross_q_atoms、gross_cash_atoms、collateral_fee_atoms、share_fee_atoms、net_cash_atoms、net_inventory_atoms，值为本次唯一原Broker实际应用非负增量atoms；核算未全而未应用的字段为null（不是伪已应用0），重复已知快照确认为无新应用才可0。无法从现存状态直接获得的delta须T2给最小类型投影，不在Python重建可交易账。实际币种/decimals由started的asset_units声明，asset_units恰为{collateral_symbol:USDT,collateral_decimals:integer,share_decimals:integer,gas_symbol:BNB,gas_decimals:integer}；与原部署事实不一致启动拒绝。

supervisor关系规则：decision→candidate→reservation→signed order持久确认→FINAL_SEND→最多一次初始submit；一个candidate可有多代execution而非v2一个fill终态；同attempt identity/hash/account不可变，venue_order_id在首次获知后固定。execution累计/coverage矛盾拒绝，晚到真实事实不能因运行deadline过去被过滤掉。reader必须实际从校验后文件读取，逐事件核对actual增量、预占转换、风险和final，不以拼装JSON纯函数替代真实producer链。

正式final至少拆开运行状态、原生child/launcher退出、订单闭合、资金回收和审计完整性。exit0、无新单或收到final不自动PASS；missing final、未知hash/费用、未终结预占、强制清理、writer/reader关系失败必须INCOMPLETE或takeover，不能写completed资金闭环。待官方结果/赎回可正常停止观察，但cash_complete=false；不能把run_status=COMPLETED解释为账户清空。旧signed的LIVE_ACCOUNTING_UNAVAILABLE仍只读保留，不迁移为新COMPLETE。

### 4.6 有人值守/无人值守可用性与故障状态

运行安全状态：STARTING → READY → STOP_NEW_RISK → HANDOFF / ENDED；任何硬 STOP_NEW_RISK 后本 run 不回 READY。观察等待不是硬停：R16 WAIT_CASH、已发布的 R3 官方结果复核和 [§R22](#r22) 各自按专属条件和截止清除；任一阻断仍在，不回 READY。WAIT_CASH 只有当账户读回证明的 claim 与已确认官方结果的净份额和兑付金额逐 atom 精确相等，并满足 §R16.5 时才可清除；原 wire 仍由 payout `CASH_CONFIRMED`（含 `cash_received_atoms`）携带该事实，canonical reader 据此只撤销相应 `CASH_PENDING`，不能因合法恢复把后续 RESERVE/FINAL_SEND 判为 OUTPUT_INVALID。后到 `CASH_PENDING` 不覆盖已有硬停，`CASH_CONFIRMED` 不解除硬停、其他等待或 loss。临时行情失败的恢复也不解已触发的停止/loss。首次 STARTING 的确定未发故障可以 0 订单退出，但不能自动重启一个新 run。

| 条件 | 新增风险 | 允许行为 / 不代表什么 |
|---|---|---|
| READY且所有输入/账户/预算/监督/期限通过 | 按普通末检逐步通过才可经同core候选初始发送 | 离线健康正路径必须能到原执行器，不全拒绝取PASS |
| keyring不可用/locked/需Prompt | 0child/0签名/0POST | 原固定失败，无Unlock/其他key/file fallback |
| 行情/账户/RPC失败、缺页、费用/mark未知 | 停新增，保存已知风险 | 原有界只读对账；不以空列表/零值恢复健康 |
| 提交不明/核算冲突/撤单锁/late fill | 停该资金账户全部新增 | 同hash查询、记实际增量、按既有许可取消；不补余量、不释放至零 |
| loss≤−20或deadline到/人工stop/父失联/控制通道故障 | 立即关闭下一发送许可，按普通末检分判本步 | 保留in-flight身份及占用；已有可能发送不冒称已撤销 |
| 关键证据/耐久/确认/协议校验失败 | 停新增，audit不完整 | 不回滚真实状态，不把事件故障降为可丢自由日志 |
| child异常/强制kill/宿主重启 | 无自动child复活；冷启动拒绝 | 屏障+缺结束标异常；锁随进程释放不清屏障 |
| 首个正兑付claim待回收 | WAIT_CASH，0新增 | 原手工SDK/官网另授权后读回；不自动继续复投 |
| §R22 唯一合格结算持仓差异 | 仅观察，0 新增 | 原 lane 限时复核；确证前不核销、不释放风险，硬停后仅原安全收尾 |
| 告警不可用 | 停新增，takeover_required=true | 本地固定code/退出/屏障仍可见；不假称已有人收到 |

父死亡/控制EOF时，child须独立停新增，不等下一完整网络tick后还发新单；每次可能POST前重检。普通末检须正证监督和通信，不等 reader。停止有界沿原30秒正常清理、超时强制并如实未决；原600秒只读尾查上界不能变成自动live赎回授权，超界保留pending，不能无限等健康。MAX_FAILED_TICKS既有撤报价保留，但它不是允许失败期间继续新增的宽限。T2必须按原停止管道给出精确EOF/超时检测与测试点，不凭空新增心跳数值或无限恢复loop。

SUPERVISED工程首单可一笔加预批准退出，由人核官方回执/账单；不要求先自动赎回或无人全能力。SUPERVISED策略pilot必须本轮phase1和新live审计通过。UNATTENDED额外要求下面单实例/冷启动屏障/故障/接管/WAIT_CASH演练，能力定义为一次有限窗口内的自主健康交易，不是自动跨重启恢复或连续资金循环。未来真实无人验收还须明示告警接收者/响应安排和允许退出；本轮不发送外部消息。

### 4.7 单实例、持久屏障、冷启动与人工恢复

1. OS锁作用域固定(host,venue,chain,trading_address,account_mode)，覆盖全部受控signed run、不同run_id/risk_window_id及两种operations_mode；Mongo拒绝屏障的唯一主键不含host，其他host也不能凭新host绕过同账户已有屏障，但不因此宣称实现分布式自动恢复/完整外部客户端互斥。不能只按策略/runID锁；unsigned paper无wallet不抢live锁。仅保证合作消费者，真实账户须声明无其他host/客户端并行；不宣称恶意同UID隔离。
2. 在原launcher取secret/启动child前取得OS排他锁并持有至child确证退出/风险交接；锁失败即ALREADY_RUNNING。父死但child还活时，不得因仅父FD解锁放行另一个child；持久屏障仍拒绝第二次启动。T2用本机已有OS/标准库能力，禁止新服务/包。
3. 同作用域拒绝屏障默认Mongo逻辑LiveRunGuard，使用固定scope作唯一主键，以一次insert创建ARMED、取得持久写确认并同目标读回后才取signer/启child。依赖复用项目venv既有pymongo，不在BOT专用venv安装包；原launcher同进程lazy调用最小存储接缝，不新增worker/服务。单文档足以表示拒绝屏障，不需要多集合恢复事务。主键不得包含run_id/window以绕过唯一性；必须沿Mongo内建_id唯一约束，不能以先find再普通upsert实现互斥。
4. 屏障写入要求writeConcern={w:majority,j:true}且同primary的majority读回精确匹配scope/版本/原始内容；未确认、超时或读取不全均不启child，不盲重insert。实际既有Mongo部署不能满足时阻断激活，不自行扩服务/改配置；当前只fake验证调用/失败顺序。缺明确批准的连接/库/集合绑定、driver/存储不可用、冲突/损坏/未知版本、写或耐久不明全拒绝，无自动删文档重建、文件/易失内存fallback；不导入会load_dotenv的MongoWriter作为资金存储。
5. 屏障一旦ARMED，正常/异常结束、OS重启、锁释放、日志显示零仓都不自动撤销。另一个新run遇屏障直接RECONCILIATION_REQUIRED，0secret/0child/0POST，不用当前余额/参数或普通budget-confirmation单独覆盖。
6. 人工接管只能在明确授权下，由原账户/订单/资金消费者核对窗口内全部attempt/hash、权威终态及late fill、完整现金/净份额/费用、待兑付、R/U/loss和Gas；丢失hash必须完整官方历史核对，不能“查不到即没下过”。仅 R28 对完整声明中 H/A 的历史证明、原生不可见资金风险及历史迟到另定边界，不豁免缺失身份。保留原窗口和latch证据，无法解释则继续阻断。
7. 本轮没有自动resume/reset/轮转命令；屏障的人工轮转/新窗口开启是后续具体授权操作，旧屏障原始内容留档，不提供一个bool清loss入口。同窗口若loss已触发，不再启动风险新增；以后新实验须主控明示承接累计风险和新授权，不把换窗口当技术性续命。
8. 独立离线验收要证明：首次无屏障、资金/授权完整的fake可READY并实际触发原fake执行器；随后异常的冷启动必拒；同一健康进程内至少两不同轮合法候选可依次执行。不能只测试全拒绝或把未生产部署的屏障当线上已有。

### 4.8 结算、人工回收与final

严格读取的官方结果仍须同market/token/BTCUSDT/300秒、固定起止价与非争议结果一致；模型/本地spot不结算。启动完整核验或不具R18基线资格的history-only 仓位解释归零前，目标 token 必须明确属于最新官方 Yes/No outcomes，且完整 token 对/侧别与读取前的历史 known 市场绑定一致；同 market id 不足以放行，缺失/替换/互换/重复/额外 outcome 不得默认当 No，拒绝结果不得污染下一次的 known 绑定。复用原 settle_from_facts/settlement_payout，只有 RESOLVED/CLOSED、非 contested 且目标 payout=0 才可解释归零；平局与正兑付只在官方结果已确认、该 token 的 claim 按 inventory×payout（1e6/5e5）逐 atoms 与持仓精确相等、budget+Σclaim 逐 atoms 等于观测 collateral 时才可解释为现金已到账；缺元数据、矛盾、未结算、额外持仓、数量不符或任一 atom 差异仍 fail-closed。启动已完整核清且仍满足R18资格的旧记录在同run后续观察复用其原结算/到账解释，不周期重读旧官方结果、不重计旧现金；本run新claim与当前账户fresh/现金核销不受该豁免影响。不增加请求种类或客户端。DRAW官方0.5只形成相应claim，不保证可卖价或USDT已到账。实际库存烧毁与同笔USDT回读须沿原SDK target/route/receipt，tx hash或success单独不够。

默认MANUAL_PAUSE：首个需要回收的官方正claim即WAIT_CASH并停止新风险，列claim/净份额/成本/未决。可以在已有持仓上完成有界对账，不自动approve/redeem/merge/卖出。人工以后获得具体目标许可后调用原SDK或官网，读回失败保留同hash并停，不重签/重发。claim先判定后入账：账户读回只把claim记为已证明的待兑付，只有当已确认官方结果逐atoms精确等于该claim（同净份额、同兑付金额）时才入账为本run现金并清回READY；差任一atom、结果未确认或token不属于本run时，claim不入账、cash_complete=false、WAIT_CASH继续，reader亦须观察到仍未停窗解除。下一启动服从冷启动人工核对。若只有官方零兑付，按§4.4记经济损失和链上剩余份额，不造赎回现金。

自动连续运行当前NOT_SUPPORTED；资金回收责任明确由指定接管人承接，不能用虚拟paper回款或“人工以后会看”证明自动周转。资金工具既有能力不重建，未来如另批自动回收须明确有限route/target、Gas/失败/原消费者验收，不能隐式approve所有路线。

### 4.9 错误、重试与失败关闭

新协议reason固定集合：NONE、CONTEXT_MISSING、SOURCE_NOT_ALLOWED、INPUT_CHANGED、SIGNED_BOUND_UNPROVEN、ALREADY_RUNNING、RECOVERY_GUARD_UNAVAILABLE、RECONCILIATION_REQUIRED、SUBMISSION_UNKNOWN、FACT_INCOMPLETE、FACT_CONFLICT、ACCOUNT_MISMATCH、READ_UNAVAILABLE、DATA_UNAVAILABLE、OUTPUT_INVALID、AUDIT_UNAVAILABLE、KEYRING_UNAVAILABLE、LOSS_LATCH、DEADLINE、PARENT_LOST、CONTROL_CHANNEL、MANUAL_STOP、PROCESS_FAILED、CASH_PENDING、CASH_READBACK_UNAVAILABLE、GAS_UNAVAILABLE、GAS_BUDGET、NOT_APPLICABLE。decision.reason保留07-005完整原枚举，不混成此reason；原Broker正常资金/深度拒绝沿diagnostic_reason=BROKER_BLOCKED及其已冻结枚举，T2做显式穷举映射，不放开任意error字符串。

公开参数/身份/依赖缺失在可能发送前拒绝；命令非零，只有明确未提交才可报告NO_SIDE_EFFECT。签名/POST/撤单/赎回可能发生后，不报“绝未执行”，保留关联和未知。查询重读复用原有界政策；写动作只有一次初始尝试，不自动重签、同hash广播重发、新salt补余量或清loss。stdout/stderr/异常仅稳定code/step/reason及允许公开身份，不传raw异常、URL、HTTP body、JWT/API/signature/环境/秘密摘要。

## 4.bis 持久化与兼容契约

默认业务恢复存储方向Mongo；已核项目venv有pymongo 4.17.0/eth-account 0.14.0/jeepney 0.9.0，BOT专用venv无pymongo；不能直接套用MongoWriter/UD缓存的理由见RFC §4。当前选择Mongo单文档拒绝屏障+COLD_START_REFUSE，不是自动恢复/SQLite或第二可交易账本。T2冻结原BOT内的精确存储接缝、逻辑字段映射、OS锁路径和项目解释器兼容；实际部署绑定写成明确待批准的database/collection，不假称已存在，不自动创建生产集合/索引，不在工程测试连接生产Mongo。

| 对象 | 单字段 / 规则 | 类型 / 必填 | 来源 / 生命周期 / 隐私 |
|---|---|---|---|
| Mongo逻辑LiveRunGuard | _id | scope的规范唯一键，是 | venue/chain/trading_address/account_mode；不得含run/window/host以规避同账户唯一；Mongo内建唯一索引，不新建索引；L1 |
| 同上 | schema_version | 固定btc5m-live-guard/1，是 | 创建后保留，无TTL/自动删除；L1 |
| 同上 | scope | account_identity + 初始host公开受控标识，是 | 固定账户为唯一主键来源，host仅原始归属；不可用户随意换存储绑定；L1 |
| 同上 | risk_window_id | 受控ID，是 | 初次窗口引用；后续窗口遇原屏障仍拒绝；L1 |
| 同上 | run_id | 受控ID，是 | 初次启动关联，不作为锁作用域；L1 |
| 同上 | state | 固定ARMED，是 | 不靠退出写CLEAN自动解锁；L1 |
| 同上 | armed_at | UTC timestamp，是 | 在secret/child前实际生成；L1 |
| 同上 | authorization_ref | 受控ID，是 | 非审批token；L1 |
| 同上 | candidate_digest | 64hex SHA，是 | 仅公开binary/源代码/公共配置身份，不含秘密摘要；L1 |
| 同上 | durability | majority+j写确认及primary majority读回 | 行为要求 | 不用文档里的true自证耐久；写超时不重insert，存储异常不取signer/启child |
| OS锁 | 唯一作用域/持有 | 非持久金融字段 | 单host合作消费者互斥；进程释放不删除屏障 |
| 新started.json | schema_version | 固定live版本，是 | exclusive-create新run；L1 |
| 同上 | strategy_contract | 固定phase1_net_shares，是 | 无默认升级；L1 |
| 同上 | operations_mode | SUPERVISED/UNATTENDED，是 | 绑定本次授权；L1 |
| 同上 | risk_window_id | 受控ID，是 | 不按run/日期重置；L1 |
| 同上 | account_identity | §4.1严格对象，是 | 固定身份；L1 |
| 同上 | authorization_ref | 受控ID，是 | 非秘密；L1 |
| 同上 | recovery_policy | COLD_START_REFUSE，是 | 不能advertise自动恢复；L1 |
| 同上 | cash_recovery_policy | MANUAL_PAUSE，是 | 明示无自动连续复投；L1 |
| 同上 | asset_units | §4.5严格对象，是 | 来源原部署事实；L1 |
| 同上 | run_id | 受控ID，是 | 原格式；L1 |
| 同上 | started_at | UTC timestamp，是 | 实际启动尝试起点；L1 |
| 同上 | deadline_at | UTC timestamp，是 | 未来授权固定值，等待不延长；L1 |
| 同上 | candidate_identity | 原公开文件/binary SHA对象，是 | 不复制环境/凭据；L1 |
| 同上 | public_config_identity | 原公开配置SHA及固定参数，是 | 98/1/1/10/20和原模型参数；L1 |
| 新events.jsonl | 每字段/关系 | §4.5逐字段，是 | 校验后追加，关键订单发送前耐久确认；L1，行情L0关联后按L1 |
| 新ended.json | schema_version | 与started一致，是 | 原生退出后独立创建，不覆盖；L1 |
| 同上 | run_id | 受控ID，是 | 与started一致；L1 |
| 同上 | exit_facts | 原launcher/child native exit、signal、forced_cleanup、stop_reason，是 | 不以外层exit0覆盖child失败；L1 |
| 同上 | final_event_seq | integer/null，是 | 真实已写final序号，缺为null；L1 |
| 同上 | final_accounting | §4.5 accounting/null，是 | 真实投影，不补造；L1 |
| 同上 | incomplete_reason | §4.9 reason/null，是 | 不完整必须非null；L1 |
| 同上 | execution_complete | bool，是 | 未决不得真；L1 |
| 同上 | cash_complete | bool，是 | pending claim不得真；L1 |
| 同上 | audit_complete | bool，是 | 坏/缺事件不得真；L1 |
| 同上 | takeover_required | bool，是 | 必需接管显式；L1 |
| 新stop-output.json | schema_version/run_id | 固定btc5m-stop-output/1及受控ID，是 | 真实OUTPUT_INVALID停机的触发片段记录，create-new一次性；L1 |
| 同上 | stream/bytes/newline_terminated | stdout/stderr、原始字节数、原始是否以换行结束，是 | 原片段元数据，不改写原文；L1 |
| 同上 | truncated/text | bool及按形状脱敏后最多2048字符，是 | 秘密名值/Bearer/带凭据URI/裸64hex替换为脱敏标记；L1 |
| 同上 | occurred_at/child_returncode | UTC timestamp及int/null，是 | 与ended同源的停机时刻和原生退出事实；L1 |

`stop-output.json`只在停机原因本身是`OUTPUT_INVALID`（EOF残留、超长行、stderr行三类真实触发，或store拒绝该行）时create-new一次，写在该run的`ended.json`之前。模糊审计I/O失败既不写该文件也不写`ended.json`，`stop_reason`保持原样；其他停机原因之后到达的尾部输出不写该文件、也不改变`stop_reason`，该run仍按原原因正常写`ended.json`。

所有新证据文件保留原字节、屏障保留原始内容，无TTL/自动压缩/删除/迁移/覆写/上传，旧v1/v2只读不补字段。人工轮转屏障需另明确授权并留证据；本轮无生产DB DDL/DML/schema/索引和真实部署。秘密仅原keyring/内存/匿名FD，L3禁止入事件/屏障/报告；Mongo连接秘密不传child/事件，不记录RPC敏感URL/签名字节/API/JWT/完整账户原响应。OS/同UID/管理员、存储物理耐久/人为删除不是本方案可保证隔离；必要Mongo确认/本地审计文件耐久不满足即拒绝，不降级临时目录或其他数据库。

## 5. 可证伪验收矩阵

以下为未来Implement自测及独立Validate要求，本卡未运行业务测试。全部synthetic/fake clock/transport/隔离子进程；业务网络、生产keyring/.env/真实signer/DB调用即失败。不是要求先真实成交才能离线PASS。

| 编号 | 正例 / 必需路径 | 负例 / 必须结果 |
|---|---|---|
| A-001 | 同DecisionCore/同有效Binance输入/clock，原paper和新live候选逐字段对拍概率/两侧fee/净EV/选择/原因/epoch | 旧cash edge通过净edge不达0.03拒绝；精确阈值和Down同edge规则不变；不是两套公式互测 |
| A-002 | 原真实装配显式07-007到phase1，旧默认回归 | 无opt-in旧行为不变；Coinbase只paper降级，live SOURCE_NOT_ALLOWED且0签名/POST；observer仍unsigned-only |
| A-003 | 真实RoundTaker→Broker→Predict适配器，合法候选健康正路径 | 裸BUY/无context/旧revision、错market/fee/route/q/已签bound不可证，均0POST；不注入PaperCash |
| A-004 | 各await与关键证据确认后FINAL_SEND，30秒/5秒/10秒边界和deadline等号 | 账户/book/auth/sign/ack等待使过期、loss、stop、末检前父EOF均不得POST；另验普通末检后残余；输入变化旧candidate终结，不能旧fair签新量 |
| A-005 | accepted→known partial FILLED→terminal partial；官方amount/fee/net/实际VWAP | accepted不满额；只应用实际partial；剩余不补单，费用未知不称COMPLETE；actual late fill越期限仍记账 |
| A-006 | 单hash timeout→query missing→later fill→settled，重复/旧代/fee coverage补齐 | 初始POST最多一次、无新salt/重签/同hash重发；查不到不释放，旧代不回退，冲突停全账户新增；沿原consumer |
| A-007 | Rust实际producer→原supervisor→首次write→reader→final，order前耐久确认 | 手拼JSON纯函数不算；signed-null不能当新账务；同hash、candidate、seq、覆盖均实际关联 |
| A-008 | 原子量/decimals、现金和净份额、费用方向及累计/增量对拍 | NaN/Infinity/bool、缺键/未知键/坏ID/hash/null/enum/递归秘密、未知schema或v1/v2混流均在首次写入前拒绝；不回写坏行 |
| A-009 | 重复快照无新增，迟补费用/net原Broker只应用一次 | 0/unknown/N/A不混；coverage未全不假full；Python不另建余额、模型费用不冒actual，BUY份额费不双扣USDT |
| A-010 | 先持久signed hash再发送，崩溃发生在每个write/ack/FINAL_SEND/POST边界 | 发送前失败0POST；可能发送后缺结果则保留hash/最坏占用/INCOMPLETE；不得补final或假NO_SIDE_EFFECT |
| A-011 | 完整final/原生child与launcher结果；pending与可估值仓位明确 | exit0但漏final/未决/坏关系/强制kill/audit缺口非健康；账面settled但未兑付cash_complete=false |
| A-012 | 同host同账户两operations_mode/不同run/window并发争锁 | 至多一child，一方在secret前ALREADY_RUNNING；unsigned不抢live锁；不声称跨host可保证 |
| A-013 | 现有pymongo薄接缝→fake collection首次唯一insert/majority+j/精确读回→READY；同进程至少两不同轮健康候选原fake执行 | duplicate-key/写或读超时/未确认/坏绑定/版本/身份错误不取signer不启child；不重insert、不自动建集合/索引、不fallback文件，不能只有拒绝stub；本地关键审计fsync失败同样0POST |
| A-014 | 崩溃后新run_id/新window/换日/宿主重启/缺ended均遇原屏障 | 全0secret/child/POST、RECONCILIATION_REQUIRED；OS锁释放/当前余额健康不能清屏障/latch |
| A-015 | 进程内R+U恰−20及邻值、回升/结算/同tick第二单 | ≤−20立即锁，后续回升不解；换run不重置；mark未知先停新增，不能靠旧值/成本/浮亏0；Gas另币种不混 |
| A-016 | 持久屏障+已写事件供人工同账户对账，含无hash窗口不完整 | 普通budget bool/换collection或scope/删屏障/新run不构成恢复许可；未解释hash/损失/持仓仍拒；无自动reset命令 |
| A-017 | fake keyring正常/locked/缺失/Prompt、断网/账户缺页/无mark | 失败停新增，无Unlock/file备用/秘密重读循环；丢数据保留K/P/持仓，绝不作零账户 |
| A-018 | 父EOF/监督失联、child异常、控制/证据输出/告警失败、deadline与inflight竞争 | child按普通末检停手，集合外零新增；原有界退出/原生exit可见，不自动重启；已可能发单即未知，不能假撤销 |
| A-019 | remove accepted+removalLockedUntil+late fill+最终权威不可成交 | 原cancel/query消费者处理竞争，只终态且核算全才释放；rest/继承风险不能靠cancel_all成功当清零 |
| A-020 | 分别考验真实现金不足/单笔/市场/总额/预占并发及实际风险超R0 | 100真预算非仅报表分母，2/2/10各独立约束，等号可、超额拒；不双算/漏算、不自动升额/缩单。（2026-11-22 口径注：该条冻结的 100/2/2 为旧 1u 前验收事实，保留原文不改写；现行契约见 §4.4——C0=98 USDT、单笔下界 0.5（`live_accounting.rs:30`）且上限 1、单市场 ≤1、总额 ≤10，旧“2/2”单笔/市场额度已被 1/1 取代，等号/超额/不双算等判定语义不变。） |
| A-021 | 官方WON/LOST/DRAW/争议/pending→claim→人工fake原SDK receipt+同目标份额/USDT读回 | 官方结果不代表到账；正claim WAIT_CASH且0新增/自动redeem/approve；错route/读回失败保留未知hash；零兑付不造现金 |
| A-022 | SUPERVISED首单、策略pilot与UNATTENDED能力/授权分别判定 | 有人首单不要求先自动赎回；有人pilot不可用null final通过；无人必须多故障/接管/冷启动，不能声称自动连续复投或外部已通知 |
| A-023 | 原安全signer、SDK lazy FD/API、07-004/005受影响资金/clock及兼容回归 | 仍适用旧独立证据按身份复用；必要回归不删/skip弱化；实际auth/签名/网络/DB调用计数0，依赖/配置/调度/权限不变 |
| A-024 | 最后编辑后的身份、scope/冻结清单及候选隔离核对 | 当前paper进程/环境/期限/source加载行为/binary/evidence不动；旧研究参数/冻结制品不变、不读中途评分；禁止旧target-dir构建 |

金额模型向量可复用07-004 A-009–011及07-002 A-004，另以真实适配器atoms/coverage独立验证，不把旧fixture当真实场馆报告。模型数值对拍abs或rel≤1e-9，原v2传输1e-7不放宽；live原子量/身份/序号/动作计数/预算阈值零容差。不同模式实际fill可不同，但差异必须来自声明的执行事实而非第二经济公式。

## 6. 测试与证据要求

T2须给实际可执行argv/cwd/解释器/既有测试入口与隔离target，按原BOT模块colocated单测及必要集成消费者覆盖上表。Rust使用既有--locked --offline但仍禁止业务网络；Python复用项目或现有predictfun专用venv，不安装包。新测试名/统计数须源码真实存在后再引用；不为整理日志重跑已闭合套件，不运行ignored联网测试、长回测、当前paper/研究或真实binary业务入口。

独立Validate记录最终HEAD+源文件/配置/binarySHA、实际命令/nativeexit、输入依赖/正反例覆盖和未运行项；开发者自测不替代。正式唯一报告 `data/reports/2026-11-19-btc5m-live-parity-and-operations/report.md`，必要 `evidence/`；临时探针仅当前profile scratch。没有data/tasks/任务镜像/逐卡重复报告。真实小资金验证与本轮离线独立Validate分开，不用synthetic签真实PASS，不以盈利或交易笔数门槛求绿。

T1仅静态核对两实体/互引/版本/来源路径/字段和验收映射、scoped diff-check与hash；没有构建或业务测试。安全拒绝停对应动作及依赖分支，不换解释器/工具/包装/worker重放；可选步骤记OMITTED可继续独立授权工作，必需缺口仍block；普通参数/patch/stale保护按原工具在scope内纠正。

## 7. 当前运行保护、实施边界与回退

当前btc5m-baseline72-002（2026-11-19 12:12:10至2026-11-22 12:12:10 Asia/Shanghai）不得改动。active binary、完整SHA和launcher/child/session身份见RFC §6及卡面；control SHA=5590892add29593d71d5233e5c14d831da06bad0bee32822e41b966bcd8250f8，observer SHA=29edb8df1a2b1b1cbe02ee1f0b9ec613a7babe1eb54d3db245acdafb6b71f456，publiccfg沿原run身份cf27481d前缀保留，不反推缺失完整hash。

优先原fork源码+独立候选build/config；T2须先识别当前supervisor后续动态加载的Python源码，可能被当前run再次加载的文件等待paper完成才编辑，不能靠改run source/加载行为或重启隔离。构建禁止使用 `data/reports/2026-11-19-btc5m-observer-runtime-fix/evidence/validate-v11/cargo-target` 或覆盖任何旧binary/证据；新获批候选身份与旧运行身份分区管理，不把旧hash永久当新代码不可变契约。

旧14日四组冻结 `data/reports/2026-11-18-btc5m-joint-forward-validation/evidence/review-preparation/final-freeze.json` 的指定文件/parameters及其附属受保护制品原字节保留，不改参数/重跑/看中途评分。只读manifest身份不等于读取评分。T2最终按当前G3处理：本卡实读arbitrage.rs1493、phase1.rs1566、runtime.rs2370、paper.rs2378、runtime/live.rs1957、predict_fun/fills.rs1972、control.py1722行；大文件增长/跨2400的模块拆分由Principal Design说明，不授权全仓重构。

回退只停候选新增、保留实际账务/hash/占用/latch/屏障，原SDK按明确授权接管；不以旧binary/新run重新试单，不reset/stash/clean/checkout、不改gitlink或共享他人dirty。除本轮两文档外本卡无修改权限。

## 8. 开放问题与阶段交接

业务语义开放冲突0。已选复用项目现有pymongo的Mongo拒绝屏障，不把数据库方法选择退用户；实际生产库/集合/写入/连接绑定须以后明确批准，不能因离线代码完成就写生产。若确需自动跨重启恢复，另做必要字段/事务/fencing最小决策并同步正式合同，不自行加SQLite/包。T2必须完成内部typed字段/source映射、关键order耐久确认与FINAL_SEND hook、OS锁路径/Mongo薄接缝与待批准部署映射、人工接管边界、原supervisor动态加载隔离、allowlist/G3和可执行离线验证；不再把这些留实现者随意决定。

真实Gas预算、批准额度、期限、退出/取消/人工回收目标和可达接管者均为以后实测的明确授权输入，不从历史余额/旧budget flag推定，不在本卡填伪值。本阶段两文档完成静态检查后交主控Gate，按原Full图推进，不自行创建真实运行/同卡重复review或提前Implement。

历史参数化修订 V1.4：t_298e36df / Pascal Light；其参数化契约继续优先于历史固定示例。本轮RFC/SPEC V1.18 §R19仅冻结③需求，①②按RFC R19.1复用已验未部署基线；R18及旧阶段状态保留各自历史时点含义，不覆盖本轮元数据。R17及既有行为不变，③无实现/验收或生产放行。

## 版本记录

| 版本 | 日期 | 内容 |
|---|---|---|
| V1.86 | 2026-12-28 | 配 RFC V1.85 / Design V1.92；仅同步 07-010 V1.4 普通末检，候审未生效，原专项及历史不改。 |
| V1.85 | 2026-12-27 | #6131 配 RFC V1.84 / Design V1.91（R28-T15）。R28.1–2、5 明确两用原件、冷槽与热读、验收来源适用性；不改变任何运行判定或 #6101 必验效果。 |
| V1.84 | 2026-12-27 | #6101 配 RFC V1.83 / Design V1.90（R28-T14）。R28.4–5 仅修订 10/05/07/09 验收分工；不改公开接口、资格、资金或拒绝次序，不代独验。 |
| V1.83 | 2026-12-24 | 仅管理同步 RFC V1.82 / Design V1.89，政策正文不变。run4935 PASS 仅及原两件政策，本件原 V1.82 SHA256 `e61ad5c3b796d318e67a4a6557936f9ebd78343c41854dc0a6c22b828934639b`；不覆盖新字节或设计。 |
| V1.82 | 2026-12-24 | #5818 配 RFC V1.81，Design V1.88 待同步。仅 232827 分段核反证、实测开账、有限读面与 D28-02/03/07；新窗严格记账、#5787 和其它保护不变。待独审。 |
| V1.81 | 2026-12-23 | #5787 配 RFC V1.80 / Design V1.88；仅取消 232827 离线研发的 403 前置条件，保留上线前资格核验、运行拒绝及另次启动授权，D28-01–10 不变。 |
| V1.80 | 2026-12-23 | #5782 配 RFC V1.79 / Design V1.87；仅管理性同步，保留 run4906 所审 R28.1–6 及 D28-01–10 原文，不改判 run4908。 |
| V1.79 | 2026-12-23 | #5780 配 RFC V1.78 / Design V1.86；仅管理性同步，R28.1–6 及 D28-01–10 保持 run4906 所审 V1.78 原文。 |
| V1.78 | 2026-12-23 | #5778 配 RFC V1.77；R28.1–6 仅 232827 单次有人接管，分开一次历史独验与当期机器核验，取消后继，补交接、撤回与 D28 反控。Design V1.85 待 T2 对齐，未放行。 |
| V1.77 | 2026-12-22 | #5772 仅改 R28.2 专项来源联合件数和边界验收；配 RFC V1.76 / Design V1.85，未独审。 |
| V1.76 | 2026-12-22 | 仅管理同步 RFC V1.75 / Design V1.84；不改 run4901 所审政策，不代表新字节或 Design 已审。R28.6 的 V1.83 与待复核为 T1.2 时点。 |
| V1.75 | 2026-12-22 | #5767 配 RFC V1.74，R28.1–6 及联动条款：仅 232827 专项一次声明并承接不可见风险，不以页面为门；D28-03/07/08/09 待验。Design V1.83 未同步，非签认或放行。 |
| V1.74 | 2026-12-22 | 仅管理性同步 RFC V1.73 / Design V1.83；不改 run4897 独审的 RFC V1.72 / SPEC V1.73 语义。R28.6 的原 Design 指 V1.82，D28 仍待验。 |
| V1.73 | 2026-12-22 | #5760 配 RFC V1.72，修订 R28.1–6 及原适用域：整批封存、专项取证、有限承接、运行期整批拒绝与 D28-01–09。Design V1.82 待同步，非签认或放行。 |
| V1.72 | 2026-12-22 | 仅管理同步 RFC V1.71、Design V1.82 及接管 HOLD；不改变 #5756 签收的 V1.71 政策及验收要求。 |
| V1.71 | 2026-12-22 | R28 配 RFC V1.70；原件前缀、专项准入、历史废单与当前义务分判、三槽和 D28-01–06。Design 未同步，工程未验，生产 HOLD。 |
| V1.70 | 2026-12-21 | R18 边界最小指向修订（不改 R18 现行语义）：t_7fe32a05 仅在 §R18.1/§R18.2.6/§R18.5 追加 RFC/SPEC-07-009 指针；持久化与跨 run 共享仍以该修订放行为准。配 RFC V1.69；仅文档，无实现/验收/生产变更。 |
| V1.69 | 2026-12-12 | #5100 R27.4f：三槽、同次成功 Q1、唯一 v6c 及 G6 首门；配 RFC V1.68 / Design V1.81，不改旧结果。 |
| V1.68 | 2026-12-11 | #5008 配 RFC V1.67 / Design V1.79；仅验收层级：36原node紧凑映射、条件30入口＋6组件、3PASS/4FAIL历史与27条件结余分列，不代签新候选PASS，不扩业务。 |
| V1.67 | 2026-12-11 | 配 RFC V1.66 / Design V1.78；R27.4d 冻结 v6 同 ELF 对双 manifest 唯一选择判定/拒绝矩阵与指定 case 真实 Unknown 注入到期必拒合同。仅文档。 |
| V1.66 | 2026-12-11 | 配 RFC V1.65 / Design V1.77；冻结到期即时停止与事后核清的分立判据、原生与入口正反控；旧故障不重判。 |
| V1.65 | 2026-12-11 | RFC V1.64 / Design V1.76；逐项替换故障接管成功期待，冻结两种资格与九项原入口零副作用反控，保留迟发故障的实际阶段。 |
| V1.64 | 2026-12-10 | 配RFC V1.63/Design V1.75，公开test_rr27_public_cash_pending_current_entry四case故障注入前共用断言唯一例外为精确COMPLETE/NONE，不用宽泛or；独立保留/新增旧合法INCOMPLETE/FACT_INCOMPLETE分支回归，原S前缀/D恰4/两sign与POST账册/三反控/现金审计退出风险断言不减。双ordinary fresh/真实.d及recovery-m2-v1原闭包不复用旧reader；run4539旧REVISE及所有旧失败不改，动态未验/生产HOLD。 |
| V1.63 | 2026-12-10 | 已批M2最小同步，配RFC V1.62/Design V1.74：统一reconciliation/FINAL持仓且保原始零赔审计，区分COMPLETE/NONE估值与未完成现金/ended FACT_INCOMPLETE；原INCOMPLETE分支及全部安全门不减，严格reader/会计只读。原11+live_events.rs十二路径、新受影响不可变普通候选/真实.d/manifest/source/公配/attempt闭包；旧v3/失败不改。run4537墙钟超时及41PASS/1FAIL仅开发子集，非动态验收/生产许可。 |
| V1.62 | 2026-12-10 | Pascal确认M1/M2最小修正，配RFC V1.61/Design V1.73。G0–G7原字段/reason/读序/预算/时间/完整声明及发布、CAS尝试/结果、读回、证据、dispatch止点回源；ordinary原0500/真实.d/上限/create-once/输出与新增检查分列。冻结仅cfg(test) PredictFunTrader关联构造器完整可命名返回类型/导入/每槽及bot调用，白名单不扩。D6.5唯一ledger三栏、旧run4525/4526及全部历史裁定不改，新增能力planned/NOT_RUN；仅文档候选非Gate PASS。 |
| V1.61 | 2026-12-10 | 按Pascal分层裁定配RFC V1.60/Design V1.72：A固定历史成功UNPROVEN/本次不支持，B原wrapper共用安全段/C当前真实E→N→直接后继与G0–G7逐断言分验；M2选定S2＋原两发送A2的共同raw/原writer/原ACK完整CASH_PENDING四case及新增反控，全部planned/NOT_RUN。独立Gate/主控待签收精确未来范围，历史结果/账户NOT_ESTABLISHED/生产HOLD不改；仅三文档，无源码/制品/动态业务。 |
| V1.60 | 2026-12-10 | Pascal“同意纠偏和修改”下集中纠偏，配RFC V1.59/Design V1.71。CASH_PENDING字段位置/原因域与原finalizer/store/reader一致，不改业务代码；终止子步骤已定位但合法seed完整链及M1独立basis未闭，保存增量并blocked，非Gate-ready。CL2/3/5核心义务、原finding/结果、安全边界及四卡依赖不变。 |
| V1.59 | 2026-12-10 | 同卡有界续修配RFC V1.58/Design V1.70：M1完整参数组/原断言与公开替代止点，ordinary manifest独立；M2合法seed及本轮ACCEPTED有序去重合并D恰4、完整CASH_PENDING/audit必需。M1/M2未定本作者卡blocked，不再WITH_OPEN_DECISIONS done。CL2/3/5核心与既定planned接线、CL6三域及原图/授权不变，历史裁定不改。 |
| V1.58 | 2026-12-10 | t_22f51117按comment4900同步RFC V1.57/Design V1.69的R27.4c六项closure：runner闭包/独立FAIL分类、A4核心正控、retry同生产消费者逐断言替代、R3/018历史与通用命题分列、候选适用性及reviewer scratch test-build/fresh原消费者。原FAIL/ERROR/NOT_RUN不改判、无合法材料/等强度未证为DECISION_REQUIRED；三类结论和本轮写范围与整卡义务分开，仅交文档候选、业务/生产不放行。 |
| V1.57 | 2026-12-10 | t_ad10b739依comment4888同步RFC V1.56 R27.4b/Design V1.67：单次cfg(test)hook、真实stage拒绝/receipt后取消及非test零行为差量证明、5源码路径/固定recovery-v3五制品闭包与无环顺序；旧阶段权限不累加，v2/v1只读，旧失败/必需NOT_RUN保留。只交文档，待fresh静态Gate/主控签收，不构建、不解锁或代签最终Validate，账户/生产HOLD不变。 |
| V1.56 | 2026-12-09 | t_9390954d依Pascal comment4867局部授权新增R27.4a：恢复槽全失败原子性实施边界、有限release重复消费者、原23路径仅加recovery及recovery-v2双制品/pin闭包；来源RFC V1.55/Design V1.64，业务/风险/原断言不减。旧RED及实质未完验收不改；待新独立delta Gate，非实现/独验/账户/生产完成。 |
| V1.55 | 2026-12-09 | t_afe924aa，依Pascal重锚授权同步R27.5/RR27-07/08/09/12：L1单hash归档完整入口＋完整声明/入口exact负控，L2多未决原始约束/实际消费者及明确未覆盖来源入口；旧无LF/新单LF和来源分域澄清，非等价覆盖。来源RFC V1.54、配Design V1.63；不重开业务/风控政策，新候选再独立Gate，NOT_RUN/生产HOLD不变。 |
| V1.54 | 2026-12-09 | t_29b1af2a T2管理性同步，来源RFC V1.53 / Design V1.61；仅版本/互引/阶段状态，R27.2–6及RR27/RR26业务原字不改。工程设计READY_FOR_INDEPENDENT_GATE，非Gate/业务PASS，run4491真实阻塞与not-found/403/生产HOLD保留。 |
| V1.53 | 2026-12-09 | t_19ec827e T1.x，来源RFC V1.52：R27.3a–e冻结原字段来源/精确值及原边界、原native核清、最小机器结果/摘要覆盖、恢复专用严格表示/旧新端fail-closed及实际写前消费时点；RR27-08/09/11/12受影响增补，A与RR26不重做。not-found外部缺口独立HOLD，旧Design V1.60未同步，旧阻塞/失败保留。仅待独立文档审查，非Design/业务/账户/生产PASS。 |
| V1.52 | 2026-12-09 | t_29b1af2a/run4491仅T2管理同步，配RFC V1.51/Design V1.60；R27业务仍冻结于V1.51，RR27/RR26表格不改。Design已承接A原producer/consumer最小差量及测试，B成功投影/旧约束传递与not-found能力明确阻断；不签完整Implement READY，业务NOT_RUN、账户NOT_ESTABLISHED、生产HOLD。 |
| V1.51 | 2026-12-09 | t_91b0e3ea仅T1，来源RFC V1.50 R27：严格一次SEND_PERMIT→POST UNKNOWN观测对、机器精确hash终态/当前义务、原人工/3只读求证及各写前合取；RR27-01..12和逐文件Design候选/能力缺口。R26既有离线成果复用，旧87帧/OUTPUT_INVALID/三false及403不翻案；Design V1.59未同步，业务NOT_RUN，账户NOT_ESTABLISHED，生产HOLD，仅交主控T1 Gate。 |
| V1.50 | 2026-12-08 | t_d48add72仅管理性同步来源RFC V1.49/对应Design V1.59，run4482 REVISE转新独立Gate；D3a补T1真实保护反证，SPEC业务及RR26-01..14逐字不变。人工差量planned/NOT_RUN，账户NOT_ESTABLISHED、生产NOT_AUTHORIZED / HOLD；最终SHA在Kanban。 |
| V1.49 | 2026-12-08 | t_492c3e40仅T2管理性同步：来源RFC V1.48/对应Design V1.58，更新阶段/交接，T1 V1.48业务与RR26-01..14逐字保留，旧版本记录不重写；人工差量planned/NOT_RUN、待独立Design Gate，账户NOT_ESTABLISHED；最终SHA在Kanban。 |
| V1.48 | 2026-12-08 | t_7fc0d9be仅RFC/SPEC T1，source RFC V1.47：解除人工/3统一Q+N/E及旧审计/child退出/旧路径前置，保留严格N/E和真实当前机器反证/硬停；冻结共同安全首检/激活前复核、无资格attempt/verified摘要与后继Current一致，RR26-04/13/14人工0942同形→seed→B正常后C。旧范围PASS非新政策PASS，Design V1.57只读待T2，新差量planned，账户NOT_ESTABLISHED，无生产操作。 |
| V1.47 | 2026-12-08 | t_c837f5cf仅R26-GATE-01：配RFC V1.46 / Design V1.57，冻结CONTROL_CHANNEL_BEFORE_NATIVE_CONTEXT_READ/PRE_NATIVE_CONTROL_CHANNEL_EXIT、真实流/argv/普通ELF/release锚与原小回执界限；RR26-03/07完整无procfs正控→原资格→新轮三槽及逐项反控。原写前门/7+7/4/资金保护保持；0942缺证且非本族、旧REVISE不改PASS，实际运行planned。 |
| V1.46 | 2026-12-08 | 主控同步用户范围决定、RFC V1.45/Design V1.56互引与T1/T2真实阶段状态；7生产+7测试闭包按Design D7，N/E/路径/资金/保护契约不放宽；0942不准自动重启，独立Design Gate待签收。 |
| V1.45 | 2026-12-08 | t_ad11d771仅T1.x路径纠偏，配RFC V1.44：R26.2唯一四层、CLI默认/显式等价含/evidence、真实controller传root/child manifest、最终冻结started_at的UTC+08日期与双跨日示例、已知非法尽早拒绝及durable写前终核；R26.6/RR26-01/R26.8同义同步。取代原R26路径层级含混，不改N/E、资金/防重放/保护状态、0942失败或5文件/工时估算。Design V1.54只读尚未承接，原57/57仅历史；待独立路径复核及主控T1 Gate，不放T2/实现/生产。Asia/Shanghai（UTC+08:00）。 |
| V1.44 | 2026-12-08 | t_6c980347仅T1：配RFC V1.43，R26冻结规范路径durable写前拒绝、Q/N/E资格与旧账务分离、动态前驱/新轮批准防重放、新K0/R/B原语义、原入口及RR26-01..12消费者矩阵。取代旧固定run/单次后继边界，不扩任意INCOMPLETE/旧严格分支；保留历史失败及已验容量/脱敏/参数化。最小范围估算见RFC R26.5，Design V1.54待T2，未实现/账户/生产通过。Asia/Shanghai（UTC+08:00）。 |
| V1.43 | 2026-12-07 | t_4421da0f仅T1：R25.2e.5/ST25-01..08冻结严格Current FINAL有限年龄放宽、时间/精度/错误优先级、同一纯controller写前与终检、原seed及精确副作用边界；配RFC V1.42，容量已验基线对齐。Design V1.53只读待T2，未实现/业务测试/生产通过；旧失败保留。日期时区Asia/Shanghai（UTC+08:00）。 |
| V1.42 | 2026-12-06 | t_16a6afba/run4446仅Current容量：R25.2e.4冻结完整绑定声明派生D、源码单token不变量、两数组合计及CAP25-01..07；配RFC V1.41。旧Strict32/资源/全部风险门和原Current离线、本地通过保持；容量Design/实现/独立Validate待续，本次不作业务PASS。 |
| V1.41 | 2026-12-04 | t_0661b7ef/run4414续接：按Pascal批准comment4662撤销旧款自动归属继续义务；无X，正常本轮交易/claim继续，未知现金在成功credit前原门停新增。冻结S3/F2/A3/Q1和三槽/最小allowlist/G3/N25，配RFC V1.40 / Design V1.52，待主控Gate；无代码、业务测试、账户或生产通过。 |
| V1.40 | 2026-12-04 | 历史t_0661b7ef/run4413 T2仅同步状态/来源：RFC V1.39 / Design V1.51记录B-N25-01旧窗到seed后现金腿producer未闭合；新schema/cfg(test)/allowlist未冻结，设计阻塞。已核收T1政策/K0/B/R/N25不变，原durability列数缺陷保持，无业务执行/账户/生产通过。 |
| V1.39 | 2026-12-04 | t_dbf0157b T1：R25.2e定义当前机器事实/有限人工确认的分源I/O与拒绝；替代旧13完整付款三读/批准/seed硬前置，迟到旧款X精确解释但不进新PnL/额度且原发送门消费，N25最小矩阵。RFC V1.38同步，Design V1.50只读待后续；保留严格证明器/历史FAIL/本地direct-helper四pin成果，无业务测试或账户/生产通过。 |
| V1.38 | 2026-12-04 | t_72c25545/run4406：R25.2d仅active cold标准direct CTF三腿，固定CTF历史code原预算内；owner/token/condition/indexSet/Q/P/唯一资源与原cash proof合取，DCT25矩阵覆盖新6+原7及不扩runtime。RFC V1.37 / Design V1.50同步；direct原函数native RED=Ok(None)、13定位齐但真实完整证明NOT_RUN；原helper/四pin落地保留。 |
| V1.37 | 2026-12-04 | t_11c5250f/run4396：R25.2c补固定helper/CTF runtime、owner终结H、串行Batch/delta语义及有限cold code读取；全竞争/唯一经济投影/不可复用/守恒与原schema/总预算不变，扩B25语义反例。RFC V1.36 / Design V1.49同步，B-01仅设计闭合，旧BLOCK/RED不改判，无实现/生产许可。 |
| V1.36 | 2026-12-04 | t_422ea9b6/run4394：R25.2b冻结完整批量竞争/五腿候选/全解释目标唯一/容量互斥/守恒/歧义拒绝及B25正负矩阵，原7份完整receipt原函数级native RED实跑；只取代冷启动整receipt单例限制。RFC V1.35同步，Design V1.47只读待T2；原schema/预算/风险/启动链及历史落地PASS保留，不放Implement/生产，不造齐13条到账。 |
| V1.35 | 2026-12-03 | t_025181c7/run4379：R25.2a冻结安全v2/完整startup_settlement_evidence与事实schema、v2两新增键、来源/真实锚点/单块读取/累计硬预算/原付款标准/三冷读同绑定及拒绝。RFC V1.34 / Design V1.47同步；只修冷证据闭包，旧阶段/失败/来源保留，非业务PASS，待主控Gate。 |
| V1.34 Design指针/阶段同步 | 2026-12-03 | t_c2cc71e7/run4373：仅将Design来源指针同步V1.46 R25及真实阶段状态；T1独立Gate复用run4372，RFC V1.33 / SPEC V1.34 R25行为不变，原fallback provenance保留。Implement仍待主控Gate，生产NOT_AUTHORIZED。 |
| V1.34 | 2026-12-03 | R25：落实RFC V1.33，冻结5键配置意图/最终形状、单一v2批准、整数K0/bps/R与原预算净PnL等价、首读后物化/次读及seed、legacy拒绝边界和D25-01–10；不伪造U=0、不清旧latch。Design V1.45未更新，实现/业务测试NOT_RUN、生产NOT_AUTHORIZED。 |
| V1.18 Design指针同步 | 2026-11-26 | t_edbfef11仅把对应Design/阶段元数据机械同步为V1.18 §R19.1–R19.9；下方RFC/SPEC阶段历史记录保留，R19需求语义及D19验收不改，Implement仍须主控Gate。 |
| V1.18 | 2026-11-26 | R19仅③RFC/SPEC：冻结原REST观测/计数/脱敏、同进程scope与显式route桶/保守上界、多窗/头部权威性/缓存/乱序、429reset、优先级/并发/取消、120s/固定deadline及controlled首次poll同步准入，D19-01–08原消费者验收；复用①②已验未部署基线。Design仍V1.17 R18，本卡不改Design/代码/测试/生产状态，④未冻结/未实现。 |
| V1.17 | 2026-11-26 | R18仅第①项：依Pascal决策冻结原启动完整核验/最终结算/现金核清的同run内存历史基线资格，免周期重读旧详情及官方解释；同步输入/三分支输出/资格公式/净成本/D18-01–06，保留fresh当前账户、全分页matches、已观测冲突与本run结算/现金保护。替代未实施TTL及永久不可修订/逐轮全字段检测前提；仅两文档，无业务实测。 |
| V1.16 | 2026-11-24 | R17：完整accepted准入、固定签名expiry双时钟及120s尾查/故障预算、原Final/预占/硬stop不变、封闭log诊断及D17-01–06 native/drive回归；Light文档delta，无业务实测。 |
| V1.0 | 2026-11-19 | 冻结phase1 live同core/FINAL_SEND、实际原子量与新live白名单、窗口/单实例/拒绝冷启动、MANUAL_PAUSE回收及24项离线正反例验收 |
| V1.1 | 2026-11-22 | 事实补注：已有ACCEPTED且带venue_order_id、closure仍非FINAL的订单视为在飞；在飞期间的未完成快照为事实未到，不得作为run级停机理由；只有无ACK/身份或账本不匹配/签名hash不符/风控触发，或订单已FINAL/超期仍无法证明时，才停机并携带既有失败码 |
| V1.2 | 2026-11-22 | 纯文档数值对齐：§4.1/§4.4 的当前生效契约改为 C0=98 USDT、单笔 0.5≤w≤1、单市场 ≤1、总额 ≤10、B 从 98 起、恒等式 NAV/98；A-020 的旧 100/2/2 作为历史验收事实保留原文并加显式取代说明。无代码/语义/金额授权变更 |
| V1.3 | 2026-11-22 | R2 V1/V2/V3：§4.1 三入口共用 mode-aware 6h/24h 正时长边界；§4.4 区分实际敞口≥10u 的 sticky stop/cleanup/drive 返回与拟新增单超额的拒单；§4.8 官方完整 token/side 绑定和历史一致后才解释零兑付，拒绝不污染后读。预算/限额、20u loss、paper、旧证据和上线授权不变。 |
| V1.4 | 2026-11-22 | 公开 run JSON 参数化（Light）：C0/金额改为取本 run 配置冻结值（legacy/历史示例仍为 98/1/1/10/20），并按 target≤order≤market≤total≤budget 校验；事件与 ended 账务读者取该 run 的 budget/loss，元数据读者保留 public==limits 且不发明 target==cap。不改经济、授权或历史证据。 |
| V1.5 | 2026-11-22 | R7 Validate 文档校正（MINOR-1/2）：§4.4 C0 改为取本 run 冻结预算（legacy 98，早期 100 仅历史示例）；预算/caps 行号指针更新为 live.rs:746–754、taker.rs:419–436、live_control.rs:386–395，常量指针校正为 live_accounting.rs:30/32/34/38/40；不改代码/额度/授权语义 |
| V1.6 | 2026-11-22 | R12 窄修订：§4.1 逐 atoms 相等门行号校正为 live.rs:757–764；预算须逐 atoms 等于启动时观察到的 collateral（budget_usdt 支持≤18 位小数的十进制字符串、按 atoms 精确映射，不截断、不容差；±1 atom 即启动前 CASH_BUDGET_MISMATCH 拒绝）；不改经济、额度或授权语义 |
| V1.7 | 2026-11-23 | R13 窄修订：确认的正兑付 claim 在官方结果已确认后，按官方结果的 claim_value_atoms 与已兑付份额核对；claim 未确认前不入账为现金 |
| V1.8 | 2026-11-23 | R13b 窄修订：官方结算先到、精确 claim 后到的顺序下，本 run 内允许把该精确 claim 清回 READY；差 1 atom、结果未确认、foreign token 仍停窗 |
| V1.9 | 2026-11-23 | R13c 窄修订：claim 先判定后入账（账户读回只记为已证明待兑付，已确认官方结果逐 atoms 精确相等才入账为现金）；canonical reader 与 Rust 侧对同一合法流给出一致结论（已兑付持仓不进终态 positions、reader 观察 CASH_CONFIRMED 后不再视为停窗） |
| V1.10 | 2026-11-23 | R13d 窄修订：reader 收到 payout `CASH_CONFIRMED` 且该等待由 `CASH_PENDING` 造成时同步解除 `stopped`（其它原因停止仍黏性，并以 producer→reader 双用例覆盖续单与反例）；逐 atoms 预算门等指针改为符号锚定（`seed_predict` 的 `cash_matches_budget_and_claims` 不等即 bail `CASH_BUDGET_MISMATCH`，行号仅辅助）；移除 `live.rs` 未使用的 `cleared_waits`；不改经济、额度或授权语义 |
| V1.11 | 2026-11-23 | R13e 微修：停窗原因首因胜出——reader 的 payout `CASH_PENDING` 仅在 `stop_reason` 为空或已是 `CASH_PENDING` 时写入停窗，`CASH_CONFIRMED` 只撤销由 `CASH_PENDING` 造成的停；补一条 wire 级反例用例（stop DATA_UNAVAILABLE → payout CASH_PENDING → CASH_CONFIRMED → 后续 RESERVE/FINAL_SEND 仍被拦）；不改经济、额度或授权语义 |
| V1.12 | 2026-11-23 | R14 窄修订：live 健壮性对齐 paper——候选被拒不致命（无未决事实的 NothingToRead 不再停窗，仅 Expired 保持 FACT_INCOMPLETE）；瞬时读失败按连续失败计数 + 具名 `READ_FAILURE_BUDGET`(120s) 降级（禁新增风险、继续观察、清零可恢复，超预算才以既有 `READ_UNAVAILABLE`/`DATA_UNAVAILABLE` 停）；估值缺口（UnknownMark）降级、事实缺口保持既有停机；子进程 stderr 与非事件行留证不杀运行；不改经济、额度、授权、stop reason 词汇或既有逐 atoms 门 |
| V1.13 | 2026-11-23 | R14b 窄修订（文档对齐 + 守护断言）：R14 行为补注把「行情读」从 `READ_FAILURE_BUDGET` 降级列举中移除，并注明行情/报价读保持既有 drive `failed_ticks` 路径（`MAX_FAILED_TICKS` 达上限只撤挂单、不退出窗口，不使用 `READ_FAILURE_BUDGET`）；补 C 项守护断言（degraded 窗口不提前返回、一次成功读即恢复）与 Read/Execution 两类 `clear_failure` 用例；不改经济、额度、授权、stop reason 词汇或生产行为 |
| V1.14 | 2026-11-23 | R15 窄修订（延迟，不改门禁）：live 的账户全量读前移到 tick 获取决策输入之前（drive 的 `sync_live`），发送准备复用这次 receipt-bound 读——守卫在 facts/ack/permit 每次仍复验完备性、身份、ledger generation、attempt 绑定与 10s 新鲜度（`MAX_ACQUISITION_AGE_MS` 未改）；账户读各腿（持仓/挂单分页/`/account`/链快照/历史）并发、按原顺序校验返回原 reason；已证明 `Closure::Final` 且账务完整的关闭历史订单记忆化其净贡献，仍每轮扫 `/orders/matches`，新出现的未声明 hash 仍 `RECONCILIATION_REQUIRED:UNEXPLAINED_HISTORY`；发送路径仅并行可证明独立的读（book 与链快照、balances 与 authorize），签名/ACK/POST 与依赖前序结果的调用保持串行。不改经济、额度、allowance、stop reason 词汇、fail-closed 语义或 paper 路径行为 |
| V1.15 | 2026-11-23 | R16 T1：对齐 R15/R13/R14 已验基线；冻结兼容拒绝诊断、R15 三 minor 闭合、本 run 精确 claim 与600s/deadline有界 WAIT_CASH 续驱动及新测量/验收定义。仅 RFC/SPEC，不表示实现或部署；R15 原卡历史结论不变。 |
| V1.19 | 2026-11-26 | R20 RFC/SPEC按Pascal最新范围冻结：仅非原子现金逐腿floor候选与原settled逐atoms核对、双消费者及D20-01–02；撤回本卡未签收的expiry/市场终态新闭合分支；Design/实现/独立验收待下游，不授予重启。 |
| V1.20 | 2026-11-27 | R21：冻结指定旧窗的原始证据/原生控制流/旧 C0 绑定、两次新鲜原生只读、activation/全 guard CAS/单次交接及 D21-01–07；旧审计与其他恢复不改，不授权实盘。 |
| V1.21 | 2026-11-28 | R22：本 run 唯一精确结算持仓差异，独立 120s 双时钟，只读复核、精确核销才恢复；原硬停、R3/R16/读失败不变，D22-01–07。 |
| V1.22 | 2026-11-28 | D22-01：以派彩前可信对账基准衡量目标现金增量，链款先到账、第二槽才完成验证和一次记账；D22-02–07 和运行边界不变。 |
| V1.24 | 2026-11-28 | 冻结最终恢复范围：保留原事故与已实测的 C 段单笔独立派彩；其余组合按原规则保护性停机。资金来源、时限、独立验收和实盘 HOLD 不变。 |
| V1.23 | 2026-11-28 | D22-05：按当前基线验证原路径 429、首次失败时间保全、无新增重试和到期拒绝；R19 第③项继续暂停，其他场景及门禁不变。 |
| V1.25 | 2026-11-29 | R23：明确全历史、完整声明、结算来源、资金锚、原双读与交接的可计算准入；D23-01–08；锚例 discovery-only，既有合同不变。 |
| V1.26 | 2026-11-30 | §R23.8 DRAFT / NOT EFFECTIVE：仅 1d6a，定义可证风险上界、已知单截止、原双读、独占交接、首单及持续发送验收；不改通用 R23。 |
| V1.27 | 2026-11-30 | §R23.8 仅 1d6a：接受操作者未触线裁定，不替代可核非零旧风险或原预算加实付等式；原门及 NO-GO/HOLD 不变。 |
| V1.28 | 2026-11-30 | §R23.8 仅 1d6a：替换重复启动现金等式，冻结现金与风险两套判据及证据绑定；原预算和 NO-GO/HOLD 不变。 |
| V1.29 | 2026-11-30 | §R23.8 仅 1d6a：明确启动现金锚的已核固定块与未覆盖区间，原预算、风险、两槽及 NO-GO/HOLD 不变。 |
| V1.30 | 2026-11-30 | §R23.8 仅 1d6a：纳入启动锚桥接证据，区分封存前缀与逐槽真实尾段；原门禁及 NO-GO/HOLD 不变。 |
| V1.31 | 2026-11-30 | §R23.8 仅 1d6a：原计时外绑定经独立验证的 C，原两槽各验完整短尾、同哈希余额与场馆读；NO-GO/HOLD 不变。 |
| V1.32 | 2026-11-30 | §R23.8 仅 1d6a：冻结逐槽链读/计时计量、同次原生回执及双制品身份验收；NO-GO/HOLD 不变。 |

2026-11-23 R14 行为补注：候选在本窗口没有任何未决订单事实时被拒（例如 ROUND_TOO_LATE 在提交前拒绝），不构成致命事实缺失，只记录 blocked 事件并继续该窗口，只有确有一个在飞订单、其事实到既有 `UNREAD_FACTS_BUDGET` 仍不可见才以 `FACT_INCOMPLETE` 停窗。live 读路径（账户读、执行读）的瞬时失败改用 paper 的连续失败计数加预算语义：期间禁止新增风险但继续观察，成功即自动清零并恢复，只有连续失败超过具名 `READ_FAILURE_BUDGET`（120s，沿用 `UNREAD_FACTS_BUDGET` 的既有常量风格）才以既有 `READ_UNAVAILABLE` / `DATA_UNAVAILABLE` 停机；行情/报价读保持既有 drive 的 `failed_ticks` 路径（`MAX_FAILED_TICKS` 达上限只撤挂单、不退出窗口，不使用 `READ_FAILURE_BUDGET`），run 内行情侧唯一既有的 `ReadUnavailable` 是 guard 的空候选簿拒绝，未改动。`refresh_live_risk` 中缺新鲜 mark 的 `UnknownMark` 属可恢复的估值缺口、按上述降级处理，而现金/gas 等事实缺口与 `Conflict` 保持原有停机语义（`DATA_UNAVAILABLE` / `FACT_CONFLICT`），不因缺 mark 而降级事实缺口。

## R20：冷启动 NON_ATOMIC_CASH 的最小整数账务契约（2026-11-26）

### R20.1 来源、版本、范围与证据状态

本节来自 [RFC-07-007](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md) V1.19 §R20.1–R20.5，两文件分别独立存在，旧尾注保留历史阶段含义；[Design](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md) 当前V1.18 §R19，R20待t_0722b40a。本节按Pascal最新范围撤回未签收草稿中的新闭合分支及十项扩张验收，只修cumulative及必要直接调用点；不重构/重命名/迁移，不新增模块、运行时、框架、配置或错误码族。

事实源为 [根因报告](../../../data/reports/2026-11-26-btc5m-history-not-closed-root-cause/report.md) 及其 `evidence/venue-order-matches.json`、`chain-orderfilled.json`、`root-cause-arithmetic.json`、`poststop-read-{1,2,3a}/summary.json`。run `btc5m-live-4d633f8696984a73`、订单 `0x48a26f35ecf5651d1409958c7fc0aacd2f453c621ed9b0213bce6f6a2d06baef`有两腿成功OrderFilled。源码+保存的整数重放定位了`cumulative`非零余数拒绝→execution降级→startup_history的HISTORY_NOT_CLOSED/native exit 4；原生仅记录外层错误，未捕获原生细粒度NON_ATOMIC_CASH，不能宣称已排除全部并存拒绝条件。移除声明则UNEXPLAINED_HISTORY，不允许删声明绕开历史。

链上正确 CTF Exchange `0x8BC070BEdAB741406F4B1Eb65A72bee27894B689` 的状态为 `(false,1)`；市场 RESOLVED/CLOSED。根因报告的“0.38 不可精确表示”在本契约中严格解释为乘积现金有非零余数：`p=380000000000000000` 自身可精确表示。完整 OrderFilled ABI topic 必须校验，报告 `0xd0a08e8c` 仅前缀，不能用前缀匹配实现核对。摘要并非完整 receipt/transfer/签名 expiry/固定块 timestamp/nonce 证明；本节不裁定真实订单现已满足 Final。

本节只取代“非零余数本身即拒绝”的现金计算条件；settled其余拒绝条件全部保留。R17.3/D17-03的OPEN/过期反例、原完整成交及终态关闭、remaining=1、expiry/nonce/市场状态判定均不改；R16/R17等待与R18/R19独立目标不改。主控已核实引入来自2026-11-13 commit `0b8b310`（07-002），今日①仅抽取startup_history文件未改语义，不重查归因。逻辑变量不要求新增wire/schema或数据流。

### R20.2 输入与权威性

| 输入 | 必需语义 |
|---|---|
| 原订单绑定 | chain/deployment/exchange路由、trading address/maker/signer、hash/venue ID、market/token/side、原签名maker/taker/requested/expiry沿原消费者；不新增nonce读取或签名证明获取流程 |
| 官方执行读 | 原 before/after 订单完整绑定及同一累计量、全部 matches 页/无循环或歧义重复、own legs、精确十进制 q/p、明确 fee amount/type、tx；Q 不得超 requested |
| 结算证明 | 正确链/路由且成功 canonical receipt，原完整 OrderFilled 及 collateral/CTF 实际转账；tx/block/log 身份和固定块上界沿原 settled 检查 |
| 原闭合输入 | 原固定块时间、订单状态、getOrderStatus/isValidNonce沿原closed读取与分支；市场状态不变成新增关闭证据，不增加请求 |
| 时间与消费者 | 原 request/receipt/generation/双时钟新鲜度；reader 和 live child 使用同候选共享 crate；不把 receipt 时间或本机时间当链 T |

权威顺序为：经独立实际转账印证的正确 OrderFilled 金额 > 与其精确相等的场馆显式逐 atoms 结算金额 > 报价导出的 floor 核对候选。这里的顺序不是冲突覆盖规则：前两者若冲突必须拒绝。当前 ApiLeg/ApiMatch 不提供独立现金字段，不能虚构字段或无链 fallback。只有报价时，即使乘积能整除，也无权报告已支付或已结算。完整零成交沿原账务零值与闭合门，不要求不存在的成交回执。

### R20.3 唯一整数算法与状态转换

所有 atoms 为非负整数；乘法用足够宽整数，累计/减法 checked，禁止浮点。设 `S=1000000000000000000`，对每条有效 own leg：

- `n_i=q_i*p_i`，`f_i=n_i div S`，`r_i=n_i mod S`，`n_i=S*f_i+r_i`，`0<=r_i<S`。
- 无论 `r_i=0` 还是 `r_i>0`，都计算逐腿 floor 候选 `f_i`；非零余数不得单独触发 NON_ATOMIC_CASH。不得用 ceil、四舍五入或 `floor(sum(n_i)/S)` 取代 `sum(f_i)`。
- 在每个 tx 的本单/同资产/同方向完整集合内，`Q_rest_tx=sum(q_i)`、`C_quote_tx=sum(f_i)`、`Fc_rest_tx=sum(collateral_fee_i)`、`Fs_rest_tx=sum(share_fee_i)`。缺 fee 不等于 0；不支持的费种组合保持原不完整/拒绝。
- 独立解码同集合事件：BUY 的 `(C_event,Q_event)=(sum(makerAmountFilled),sum(takerAmountFilled))`，SELL 对调；maker/taker asset ID 必须分别对应 collateral 0 与原 token/side。每个匹配事件必须与原 owner/hash 绑定，不把 tx 中其他订单或 counterparty 的量混入。
- 当前支持的精确报价/floor 路由必须满足 `Q_event_tx=Q_rest_tx`、`C_event_tx=C_quote_tx`、`F_event_tx=Fc_rest_tx+Fs_rest_tx`，且沿原规则至少一种 fee 总额为 0、费用单位绑定正确；不能把两种单位的非零 fee 相加解释。无唯一 leg↔log 映射时只在原严格 tx 集合比较，不创造逐腿映射或新增成交 ID。
- 再独立核对转账净额（下一节）；全部通过后数值满足`gross_cash=sum(C_event_tx)=sum(C_quote_tx)`、`gross_q=sum(Q_event_tx)`，允许沿原字段/返回类型记账，不要求另存链上金额或改变settled接口。若场馆另给实额也须逐tx相等；跨tx的`+1/-1`不得抵销签收。
- before/after/matches 满足 `Q_before=Q_after=sum(Q_rest_tx)`，全分页结束无缺失才可 pages_complete；数量变化不拼接成成功。不能靠改分页布尔值、重写数量或跳 settled 得到成功。

floor是报价核对必需的整数化步骤，只有相同tx完整链上金额及实际转账均证明后才能成为已结算金额。来源规则不符或`C_event!=C_quote`时不能自动接受或修正expected；链上支付事实可留作诊断，不能声称完整账务通过。缺失保持Unknown/Unproven，不将旧快照/估计/零填为Known。严格沿原错误分类：settled返回false时原execution把净现金/库存置SETTLEMENT_UNPROVEN，原返回Err或身份硬拒绝仍按原路径；不得为本次改造新增硬错误、改写原因或伪造成功。无需新增余数字段、持久化或typed reason。

### R20.4 净额、边界与真实金额向量

对每 tx，`C=C_event_tx,Q=Q_event_tx,Fc=Fc_rest_tx,Fs=Fs_rest_tx`：

- BUY：预期现金支出 `C+Fc`，预期净库存流入 `Q-Fs`；要求 collateral `out-in=C+Fc`、目标 token `in-out=Q-Fs`。
- SELL：预期现金收入 `C-Fc`，当前原支持路径要求 `Fs=0`、预期库存流出 `Q`；要求 collateral `in-out=C-Fc`、目标 token `out-in=Q`。本修订不启用 SELL share fee。
- 任一 checked 运算失败、费用缺失/单位错、上式任一原子不等均不完整/拒绝。VWAP 只能由已证实金额按原整数派生，不反推或覆盖支付实额。原预算、损失、mark 与 claimed cash 恒等式不改。

本次 BUY 向量（现金单位为 USDT atoms，份额/费用为本 token atoms）：

| 腿 | q | p | floor f | remainder r | 链上现金 | share fee |
|---|---|---|---|---|---|---|
| 1 | 349533875338742820 | 380000000000000000 | 132822872628722271 | 600000000000000000 | 132822872628722271 | 6990677506774856 |
| 2 | 2280466124661257179 | 380000000000000000 | 866577127371277728 | 20000000000000000 | 866577127371277728 | 45609322493225143 |

合计 `C=999399999999999999,Q=2629999999999999999,Fc=0,Fs=52599999999999999,net_inventory=2577400000000000000`；原 requested `2630000000000000000` 减实际 Q 为 1，不能补成成交。net_inventory 与签名 min_net_shares 精确相等只是经济数量事实，不证明订单关闭。该表是已给历史证据向量，不声称本卡已跑 synthetic/native 消费者。

边界：腿 1 事件现金改为 `132822872628722270` 或 `132822872628722272`，即使 net transfer 同步改动，仍违反独立 floor 等式；只改 net transfer 则违反净额等式。两 tx 分别 `+1/-1` 即使总现金不变也失败；fee/share quantity 任意 `±1` 同样失败。两条合成腿 `q=2,p=380000000000000000`，逐腿 floor 合计 0，合并 floor 为 1，禁止后者；此向量只验算法，不授予微量下单。正常原子正例可用 `q=S,p=380000000000000000`，得 `f=380000000000000000,r=0`，仍须独立回执/转账。

### R20.5 原闭合谓词保留及反例

只复述当前`account.rs::closed`，不修改它：设`Q`为实际累计份额、`R`为requested、`s`为平台状态、`E`为原签名expiration、`T`为原固定块timestamp。按原短路顺序：`s=FILLED && Q=R`返回FILLED_COMPLETE；否则仅`s`属于`FILLED/CANCELLED/EXPIRED/INVALIDATED`才继续，OPEN或未识别状态返回STATUS_UNPROVEN；继续后`E>0 && T>E`返回SIGNED_EXPIRY，否则正确exchange的isFilledOrCancelled为true返回CHAIN_CLOSED，否则原maker/nonce=0读取为false返回NONCE_INVALID，最后STILL_EXECUTABLE。RPC失败、原整数转换与身份检查沿原错误路径，不新增nonce语义或默填其它历史签名。

`read_order_execution`仍要求`Q_before=Q_after=sum(q_i)`且原closed为真才生成Final；否则OPEN保持Open，其余Unproven。全分页及原数量/身份/settled门各自保留。`startup_history`仍严格要求`pages_complete && accounting_complete && closure==Final`。Final成交量始终是Q，不补成R；实额核对与闭合互不替代。

反例：OPEN即使E已过期、市场RESOLVED/CLOSED、OrderFilled成功、remaining=1、零仓或净份额达标，也仍不能绕过STATUS_UNPROVEN。原允许状态但不满足过期/chain closed/nonce失效时仍STILL_EXECUTABLE；remaining本身不增加分支。`T=E`不满足原SIGNED_EXPIRY的严格大于条件，但原其它合法分支仍可证明闭合。本次不改这些判定，也不强加市场终态条件。算术修复后真实历史仍可能HISTORY_NOT_CLOSED，属于预期结果，不能为转绿改Final。

### R20.6 必需验收矩阵（Design 细化，Implement/独立 Validate 执行；本卡未运行）

| ID | 原消费者输入/覆盖 | 必须断言 |
|---|---|---|
| D20-01 | 在现有测试文件/Scenario重放本节两腿非原子金额，经原execution→settled消费者；历史成功子例只沿用已具原合法Final证明的fixture | 旧候选在cumulative因余数失败；新候选现金999399999999999999、share fee52599999999999999、净份额2577400000000000000被原回执/transfer精确核对，账务完整；不能只过helper。真实remaining=1输入若无原Final证明仍拒绝历史，不伪称真实账户已成功 |
| D20-02 | 复用同Scenario，把某tx事件现金改为其floor候选±1 atom；可同用例参数化转账同步改/仅转账改、跨tx抵销，不另建矩阵框架 | 原settled现金/净额等式仍拒绝，execution保持SETTLEMENT_UNPROVEN、不报完整可用现金；即使closure有原Final证明，历史仍因账务不完整拒绝，不用事件值反改expected |

至少增加上述一正例一反例；必要整数边界复用同文件参数化或既有测试，不新增平行框架、不扩大套件时长，不要求新十项测试链。已有原子/零成交、费用/身份/闭合保护按受影响路径复用，不取消任何拒绝条件。离线fixture明确真实金额与合成receipt/transfer/状态字段，摘要JSON不能冒充完整回执。本卡不跑业务测试/真实账户/API。

两消费者`btc5m_reconcile`与交易二进制必须共享同候选crate及相同正反例结论，不能只修reader或只过helper；由Design映射既有消费者入口。需要重建时沿用原命令并使用`--locked --offline`、保留两binary与源码身份，不覆盖已发布旧制品；具体构建/selector/pin同步点交Design，不猜当前运行hash、不部署/改交易配置。

### R20.7 不得放宽、closed/open 与阶段交接

不得削减：settled 的成功回执、tx/block/log 身份及 canonical 固定块/完整 ABI/emitter、金额/实际转账/fee 等式；账号/原签名 hash/venue ID/market/token pair/side/四类 exchange 路由绑定；分页完整/数量稳定/overfill/未知历史保护；预算/损失/敞口、10s freshness 与 request/receipt/generation、Final 才能释放剩余风险、sticky stop 与 fail-closed takeover。不得引入数额带宽、补齐 1 atom 或跳过核对；这些来源为原 §4/R17、根因报告§6 与本卡明确约束，不是新建安全平台。

closed：非零余数不单独拒绝、逐腿floor候选/原settled权威实额精确核对、费用/净额与原闭合全部保留、双消费者、D20-01–02及授权分离。范围内open需求：无。Design只落实cumulative及必要直接调用点的最小修改、精确allowlist/G3、原Scenario与双binary身份；不新增模块/配置/错误码族、不重构。如果必须改closure或扩大范围才可交付本算术目标，先停止报告缺口和最小选项，由Pascal裁定。

范围外待决：真实remaining=1订单能否按原规则Final，以及旧OUTPUT_INVALID窗口恢复资格，均未完成、不阻塞本次算术修复，却阻止宣称可重启；本阶段未核清完整receipt/transfer及真实闭合输入，不赋予新增expiry/市场证明语义。修复后原生读仍可fail-closed，只有另获授权的fresh原生读可报告当前账户结果。修复通过不等于可重启，仍须原受控入口fresh双读、独立验收与主控核对。旧OUTPUT_INVALID观察者修复已有独立验收，见 [报告 §12](../../../data/reports/2026-11-26-btc5m-execution-facts-output-fix/report.md)，不表示原启动脚本已能恢复该窗口；不新增恢复分支。

本卡仅 RFC/SPEC 追加及文档检查；Design 未更新、业务实现/构建/业务测试/账户读取均 NOT_EXECUTED。不读凭据、不调场馆 API、不签名/POST/撤单/补余量/claim/转账、不写 DB/guard/activation、不改调度/真实交易配置。不额外创建任务或恢复平台，沿预建 Design→Implement→独立 Validate；主控核对产物和所需授权后推进，不由阶段 done 自动授予生产或旧窗口恢复许可。

<a id="r21"></a>
## R21：指定窗口下单前异常退出的受限恢复契约（2026-11-27）

### R21.1 来源、作用域与状态

本节落实 [RFC-07-007 V1.20 §R21.1–R21.4](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r21)，只在原 `scripts/start-btc5m-live.sh` → `tools/predictfun/btc5m_launch.py` 的 `--auto-prepare` 启动准备中扩展一个历史资格；不改 Shell 或暴露新入口。只适用于旧 `btc5m-live-4d0577d73dee4106` 与旧交易制品 SHA-256 `06954cb544d700c5c18933018aca949d897e67182c5a28668a2cb9b8834e8543` 联合绑定的精确窗口。按 [Design](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md) §6.3–6.5 继承故障、接管和 G3。§6.5 的 `UNSENT_EDGE` 仍须完整旧审计；其“最后一条”是当时范围，不排斥本次单窗补充。RFC/SPEC §R20 及其历史阶段描述不改；R21 不改变 `HISTORY_NOT_CLOSED`、Final 或任何场馆闭合条件。

定点证据为 [pre-send-exit-recovery-intake.json](../../../data/reports/2026-11-27-btc5m-fact-incomplete-stop/evidence/pre-send-exit-recovery-intake.json)（SHA-256 `a98ce32fa6b45395ed79f1e46e7dbccfc95e8ce07099ffdf8f4ea2833456e729`，16 项本地交叉检查）。其中 `source_sha256` 列出应读取并核验的原字节路径；`checks`、历史读数摘要及现有 `exit 4 / HISTORY_IDENTITY` 均不是独立准入信号。[旧制品及来源绑定](../../../data/reports/2026-11-27-btc5m-fact-incomplete-stop/evidence/closed-reread-bound-candidate/binding.json) 与 [新制品绑定](../../../data/reports/2026-11-27-btc5m-fact-incomplete-stop/evidence/context-root-production-binding.json) 分属不同证明：新交易制品 SHA-256 `66f1286dae49bfc9b4ce2d7e66897c42d1034d20cccd341bfeac8f65d3482f21`，未换 reconciler；`t_6b2c9b97` 的[独立离线验收](../../../data/reports/2026-11-27-btc5m-fact-incomplete-stop/evidence/context-root-fixed-candidate/validation.md) 仅覆盖打包/凭据前门禁，不能当作本资格或实盘验证。

### R21.2 进入新鲜对账前必须闭合的历史证据

下列条件为合取，只认同一次执行、同一份冻结证据；先闭合历史，再触达新的原生账户读取。Design 须精确展开路径/字段/校验顺序，不把 intake 的 `true`、run/错误名白名单或摘要相等单独当作验证。

| 绑定 | 必须成立 |
|---|---|
| 唯一窗口、旧 guard/activation | 对应唯一旧 run 目录与唯一启动尝试目录；旧 `started.json`、`live-context.json`、`public-config.json`、`ended.json`、启动尝试/轮转记录，共同与现有账户锁下 `_check_old_guard` / `_old_activation` 查得的同一 `ARMED` 窗口及存储绑定一致。逐项核对 run、风险窗、授权引用、账户身份、候选 digest、旧时序与模式，保留原完整校验。旧 metadata 仍经 `btc5m_live_events.check_metadata` / `candidate_digest` 的既有身份规则，不能拿当前候选摘要换旧摘要。 |
| 完整来源与旧原生因果 | `started` 的完整候选身份（HEAD、文件成员与摘要、交易二进制）须与旧绑定相符，原 `launch-dispatch.json` 实际记录的命令/参数、制品与规范 context 路径归属同一窗口，且只有一次 controller 调用承诺和记录、没有重试证据。旧制品实际字节及相关源字节须有绑定，以 `src/main.rs::main` → `src/config/controlled_live.rs::read_live_context` 的可审计顺序、原调用和旧制品独立差分共同证明：同一错误分支在 control pipe/activation/manifest 读取、业务配置及 `bot::run` 前返回，因此未进入账户业务、签名、permit/ACK/可能发送路径。差分不是历史执行追踪，不以新制品或源码相似替代旧绑定。 |
| 原日志与退出 | 原 `run-log.txt` 精确为该次唯一 tagged `[stderr] Error: CONTROLLED_MODE: LIVE_CONTEXT_PATH` 行及行尾，`events.jsonl` 是原始零字节；`ended.json` 为 `PROCESS_FAILED` / launcher=1 / child=1 / signal=null / forced_cleanup=false，`audit_complete`、`cash_complete`、`execution_complete` 都为 false，`final_accounting`/`final_event_seq` 为 null，`incomplete_reason=AUDIT_UNAVAILABLE` 且原 takeover 标记保留。日志与空事件只做交叉证据；截断、额外字节/事件、冲突或存在任何后续许可、未知发送或成交证据，不得进入本分支。不得改写旧 run 或合成 final、账务、零风险或完整审计记录。 |
| 旧尝试、轮转、C0 与声明 | 原 `barrier-rotation.json`、`attempt-reserved.json`（seed）、原调用与 `started` 必须互相闭合；seed 固定一次 handoff/no retry，并绑定 `reconciliation.json` 原字节摘要。以旧 run public-config 定值为 C0 权威，核验与尝试配置、seed 预算及旧原生读中的现金等式相同；本窗 C0 为 `80760100000000000001` USDT atoms，无该失败窗引入的成本或损益调整。沿旧 seed 的完整有序 25 条声明，核对 dispatch、两次读及汇总；不追加、移除、重排、去重、以空列表替代或推断本窗出现新订单。 |
| 旧双读与汇总 | `reconciliation-pass-1.json`/`reconciliation-pass-2.json` 的原始摘要须与旧 `account-read-recovery.json` 当时的证明相符；与 seed 引用的 `reconciliation.json` 一起交叉核对同账户、声明、两读当时合法时序、完整只读成功链、分页/历史解释、显式空挂单/持仓、Gas 与逐 atom 现金等式。以旧提交/启动时点及当时门槛验证原新鲜度；若原生 exit 未单独存档，只能由已绑定的原完整读结果与原 anchored `prepare_account` 成功链共同证明，不补造退出记录。两读与汇总的规范化完整账户事实及完整 `claimed_win`/`settled_zero` 多重集一致。它们只证明旧基线，不计入新鲜双读；当时 `account-read-recovery.json` 是旧启动准备的来源，不是本失败窗的新 final。 |

`btc5m_launch._stopped_window` 原拒绝基线为 exit 4 / `HISTORY_IDENTITY`；`btc5m_payout_recovery.known_ended` 只认其原 `OUTPUT_INVALID` / child=0 形态，不扩展、不改 `check_ended`。对本精确对象完整证明后只返回可进入原 `prepare_account` 的受限资格、旧 C0、完整声明及可追溯历史基线；其余保留原分类/拒绝。缺失、歧义、不匹配、原始材料不可信或原生顺序无法可靠证明均 **NO-GO**：本类 0 次新鲜账户读、0 次 activation 发布/guard CAS/controller；保留原拒绝或接管，不以余额相符反推未发送。

### R21.3 两次新鲜完整原生只读

复用 `btc5m_launch._main` 的 `AccountLock`、guard 快照及 `prepare_account` → `local_signer.reconcile_account`；仅同一次原启动准备内依序两次，第一读之前已将旧 C0 与同一完整有序声明绑定到两次输入。不得走普通首读容许 exit 4 或由 `cash - claims` 反定 C0 的分支；失败立即终止，不补读、不自动重试、无新增人工轮次。两次必须各自是此次实做的原 pinned reader、原生 exit 0、`read_only=true`、`complete=true`、原账户身份/完整分页和历史解释（含 `positions_match_history` / `positions_explained`），且各自满足原新鲜度。不能用缓存、旧两读、聚合 `reconciliation.json` 或同一次读的复制品充数。

各次应显式包含 `open_orders=[]` 和 `positions=[]`，不以默认空值接受缺键；必须过原 Gas 门、`_cash_snapshot(..., require_complete=True)` 及逐 atom `collateral_atoms = C0 + Σ(confirmed claimed_win.claim_atoms)`，无容差，不以等额抵销代替逐项核对。两读规范化的完整账户事实须一致（沿 `_account_facts` 比较业务事实，不把读时间/采样块等采样元数据误当漂移；字段完整/可解释仍各自验证）。各次的完整 `claimed_win`、`settled_zero` 多重集必须分别与已证旧锚严格相同，只允许记录排列变化，拒绝缺失、null、重复增量、删除、字段改写及新增历史，即使总金额不变。声明列表按原有序比较，与派彩多重集的排列规则不同。保留原 `preflight` 对输出配置/对账记录的复验，并在新尝试的原证据目录保留旧来源、锚及两次新原生输出的可追溯绑定；不回填历史文件。

### R21.4 原 activation、全 guard CAS 与单次交接

`btc5m_launch.launch` 仍在任何轮换前做原授权/部署/参数、`read_barrier` 全快照一致性及 activation/context 核验。沿原账户锁保护准备与轮转；两读及其校验成功后，沿原 `activate` 的旧字节一致性、原子发布与读回，再由 `rotate` 按**全**旧 guard 快照 CAS、检查仅删除一条且读回已不存在，最后才能按原账户锁交接顺序移交 `dispatch` → `btc5m_control.run` 一次，不放宽任何原控制端授权或 guard 校验。旧 run 不回 READY，不重置 loss latch，不把 R21 视为取消原冷启动或后续运行门禁。

第一读失败时只有 1 次已尝试原生读，不启动第二读；第二读失败时至多 2 次。两类均无 activation 发布、guard CAS 或 controller。双读以后，guard 漂移或发布前 activation 字节漂移拒绝交接；CAS 失败可能已经发布 activation，读回失败也可能已经发生部分副作用。按原顺序如实保留状态，不声称两系统原子事务，不自动回滚/修复/重试，不 dispatch。仅本次全部门禁通过可有一次交接，交接返回也不是实盘启动成功证明。

### R21.5 可证伪验收（后续离线执行）

用冻结原件的受控 fixture，通过原消费者和明确的外部替身；故障注入在隔离副本，不能改原件。记录每例实际 reads、activation 发布、全 guard CAS/读回、controller 次数、拒绝阶段/码与原证据前后摘要。除历史拒绝基线外不给本节发明公开退出码；由 Design 映射既有拒绝边界。

| ID | 输入或扰动 | 断言 |
|---|---|---|
| D21-01 | 冻结原窗 fixture：先旧 `_stopped_window` 路径，再用候选原 parser/main，只替换外部边界，以替身提供两个足额、完整且无漂移的新鲜读结果 | 旧入口 exit 4 / `HISTORY_IDENTITY`；候选历史资格不改旧 `INCOMPLETE`，两次原生读边界调用从第一次起用旧 C0 与同一份 25 条声明；原门禁齐备才有一次 activation 发布、一次全 guard CAS 成功及一次 controller 交接。不得只过纯 helper。 |
| D21-02 | 改 run/账户/风险窗/授权/digest、缺/重复归档、交易二进制或来源不匹配；截断 stderr、追加日志/事件、信号/强制清理、出现发送许可/未知提交/晚到成交 | 即使余额相符也不获本类资格；0 新鲜账户读，0 发布/CAS/controller，不生成旧 final。 |
| D21-03 | 原轮转或单次 dispatch 证据冲突、错 seed 或 reconciliation SHA、错旧 C0、历史两读/汇总/声明不闭合（含历史证明 hash 不符） | 0 新鲜账户读，0 发布/CAS/controller；旧两读不能代替新两读。 |
| D21-04 | 任一新读非 0、不完整、不新鲜、错身份/声明、挂单或持仓非空/缺失、Gas 低或现金差 ±1 atom | 首读失败仅 1 次，次读失败仅 2 次；0 发布/CAS/controller，无拟合、重读或重试。 |
| D21-05 | 两读规范化事实漂移；或两次均呈现同一份额外/删改/重复历史（含净额不变）；对照仅重排原两类记录 | 漂移或历史改变拒绝，0 发布/CAS/controller；仅重排且完整原子事实无差异不误拒。若首读已经违背历史基线，不做第二读。 |
| D21-06 | 锁/旧 guard/旧 activation 不符；双读后 guard 或 activation 漂移；activation 发布/读回失败；CAS 失败或读回仍有 guard | 锁或历史前置失败 0 原生读；双读后漂移 2 次读且无发布/CAS；activation 未通过则不做 CAS，即使文件可能已发布；CAS 或其读回失败不得二次尝试或 dispatch，单列可能已发布/轮转的事实。 |
| D21-07 | 普通健康、原受限恢复及其拒绝例（包括 `OUTPUT_INVALID`/child=0 原分类、`UNSENT_EDGE` 完整审计要求、未知提交/晚到成交、loss latch 与风险阈值触发） | 旧接受、拒绝与副作用语义逐项不变，不引入任何其他窗口、停因或恢复类旁路。 |

### R21.6 不变项与阶段交接

不改 Shell、Rust、原制品/编译路径修复、guard/activation/事件 wire 及 DB 接口/schema、签名、策略、交易参数、风险阈值、原授权、历史证据；不新增通用重启逻辑、公共参数、服务、人工对账轮次或替代入口。T2 `t_74644667` 只同步 Design 和来源指针，依 §6.5 G3 规划纯历史资格及 launcher 最小接线、确切 allowlist、实际 `btc5m_control.public_identity`/`LIVE_PATHS` 及固定身份测试闭合。需要扩大范围或无法可靠闭合时停止，不另作放宽。

本轮只做 RFC/SPEC 和静态证据检查，未运行 launcher、账户、guard/activation、RPC、网络、业务测试或生产操作；未更改 Design、代码、制品、历史证据，不 commit/push。Design/实现/独立 Validate 与真实账户/生产授权分开；本契约及未来离线通过均不表示生产恢复，当前实盘仍 HOLD。

<a id="r22"></a>

## R22：结算持仓差异限时复核（2026-11-28）

本节派生自 [RFC §R22](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r22)。只改变受控 live 当前 run 的一种账户观察处置；不改变冷启动、R21 历史接管、历史读取/分页、水位或既有经济与授权。原路径是 `ChainRead::position` 的 REST 数量与固定块链数量比较 → `read_runtime_account_observation` 返回前拒绝 → `check_runtime_account` 以 `RECONCILIATION_REQUIRED / INVENTORY_MISMATCH` 停窗；不是已通过前置观察之后的 Broker 账本等式失败。证据与 2.680s 的限制见 RFC §R22.1。

**R22 最终范围（2026-11-28，按 Pascal 裁定）：** 只支持一个可唯一归属的目标结算恢复。允许保留一个已证实的组合：目标派彩在 A 段已证明，C 段最多另有一笔同批可独立核销的派彩，每笔有独立完整证据；已证且已应用的原成交现金腿仍逐笔核对。A 段出现独立新派彩、C 段超出这个组合、第二处结算持仓差异，或另有不同目标的 R16 现金等待与 R22 重叠，均不支持自动恢复：已确认超范围走原保护性硬停，不在本批做部分核销、不发可交易凭证、不新增风险；不可读、缺证及已有更早硬停仍走原分类和首因。原 R3 优先级和原 R16 单独行为不变。硬停后仅复用原安全收尾，能按原路径证实的事实可如实记账；未闭合则如实留作待对账，不新增停后恢复或补证流程。完成这一范围并经独立验收即收口，不再扩展结算组合。

### R22.1 准入：必须同时满足

1. 原受控 live 账户 lane 正在处理同一活跃 run 的 runtime 观察，有已核清基线及当前读代，无既发硬停。目标轮次在本 run 已知，官方市场/轮次、账户（venue、链、trading account、账户模式及原签名绑定）、资产路由/合约、结果 token/side 可唯一绑定；经验证的市场截止 `ends_at <= now.utc`。订单 Final 不证明市场已到期或官方结果已发布。
2. 恰有一个差异目标且有唯一归属：当前 run 自有 accepted attempt 的原签名 hash/venue 订单标识、市场/token 与当前执行证明一致；已 Closed，官方执行为 Final，分页、成交、费用、净现金和净份额全量可证且已按原账务全量应用，该已闭合 attempt 的原预留为零。`Q` 是所绑定执行尚待结算的已证净份额（`Q > 0`，整数 atoms；同目标无其他未能分离的经济 owner）。当前代不能用旧快照、历史仓、预期买量或浮点重建。
3. 同次当前观察中，完整 REST `/positions` 的该 token 恰仍为 `Q`，在已验证的固定块链读中，同 owner/同合约/同 token 的实际量恰为零。区块只保证链上读使用所选固定块，不声称 REST 与链共用快照。只有此方向且只有此差异可候选；账面 `Q` 与 REST 差 1 atom、链余额非零（即使也只差 1 atom）、REST 已为空但链非零等均不在例外内。
4. 同次原账户身份、完整持仓/挂单/成交历史和抵押读须足以排除其他差异；其他资产、订单、费用均可按原规则解释。任何未知提交、无法核清的未决订单/预留、未归属资产/资金变动、分页或身份缺口、块/route 矛盾，或读中状态/代变化导致本证据不能绑定，均不得开启。目标官方结果可尚未发布，但不能把有矛盾或缺必要身份字段的结果视为正常未发布。扣除其余已证变动后，抵押残差必须为 0（目标尚无新增到账），或按原证据可精确归属给该目标；未归属的残差不能猜作目标兑付。该判断仅用于准入，不构成核销。

合格差异不是完整成功读：原账户凭证失效，不签发新凭证，不清读失败 streak。保持原失败分类：真正读故障沿其原预算，事实冲突或无法归属的差异沿原硬停；不按日志字符串/错误码白名单拦截，不在通用 `ChainRead::position`、启动等其他消费者全局豁免。已开启后，同一合格差异重复出现只维持等待；若 REST 已归零但官方结果或抵押尚未闭合，只有仍满足原消费者认可的非冲突等待条件（例如同一已证正 claim 尚未到账），才可在原截止内继续观察，不能记完整或放开风险。其余无法解释的变化硬停；真正瞬时读失败只按原预算处理。

### R22.2 独立截止、只读调度与优先级

- 首次完整满足 §R22.1 的观察在原 lane 核验时取双时钟 `T0=(utc, elapsed_ms)`。可恢复范围同时要求 `now.utc < min(T0.utc+120s, deadline_at)`、`now.elapsed_ms < min(T0.elapsed_ms+120000, run_deadline_elapsed_ms)`，且未触发任何既有硬停止或已生效的更早期限。elapsed 含暂停；任一时钟达到等号即超界，缺失、回退、溢出沿原时钟 fail-closed。准入、发读前、读完成及原同步提交/放开新增风险前均检查；读提前发出不取得晚完成豁免，停止不能依赖下一次 poll 才发现。持续差异耗尽 120s 仍以原对账硬停（`RECONCILIATION_REQUIRED / INVENTORY_MISMATCH`）并保留未闭合与接管证据；若原 deadline 或其他硬停先到或同刻触发，沿原硬停优先级/首因处理。
- 保留 `T0` 与逻辑绑定至本次完整闭合或硬停；重复信号、成功/失败读、代更替、进入其他等待、市场轮转、调度暂停、证据晚到或在同一未闭合差异上重进 helper，均不得重置或再建等待。重启不恢复旧 run。等待即封锁新增风险及旧候选授权；保留已有预留/敞口/loss 与原风险监控，不产生新的入场、预占、签名、提交、赎回或凭等待/信号做现金入账或库存清零。
- 只在原 lane 用同一批必要读消费者；复核串行、同目标合并同时到期的读，不另开并发轮询/runner。正常 60s poll 不变；为 R22 在同一原 lane 加有限的定向机会：首次合格后尽早安排；首次复核仍可观察且时限和调用延迟允许时，120s 内必须至少有第二次机会，不可只等两次普通 poll。每次按原请求超时、lane 等待及剩余时限准入；原路径 typed HTTP 429 按原读失败计时与分类处理，不清除或重置既有首次失败时间，不触发立即重试或新增复核批。只能按原排定轮询或剩余定向槽继续，全部硬界不变；未取得完整证据不得记账、发凭证或恢复下单。R19 第③项继续暂停，不假设、不实现、不验收共享额度、429 冷却或配额排队。保留可验证的固定轮数/调度、原时限和在途只读取消；不新增可调配置，不做通用重试。
- 优先级：人工停止、deadline、loss、父失联/控制/输出故障、未知/冲突及既有读失败等硬停压过所有等待、即使与精确证明同 tick；先到的硬停保留。发现另有不同目标的未解除 R16 `CASH_PENDING`，无论哪一方先存在，按 §R22 最终范围退出，不进入或继续 R22 自动恢复，不清或延长原 R16/读失败状态；不把同一原子提交内用于受支持派彩的临时入账投影当成独立的旧等待。真正读失败照记原 streak。
- 已发布 R3 的正常 60s poll、资格、下一次原 poll 的官方重试、原上限及必须取得当前完整账户凭证的裁决不变（原 `settle_live_results` / `recheck_budget_at`；沿 `LIVE_TAIL_BUDGET` 600s 与原 run deadline 取早，不是 R22 的 120s）。R3 先在等时，R22 不得抢读成为其重试、提前解除或改写结果；R3 若在 R22 之后依原规则触发，仍按自己时点和条件裁决，两者均拦风险，先到硬上界生效。R3 原读在本应失败时（含复核仍未得到合格账户凭证）仍硬停，不得由 R22 将失败转为可继续观察。没有活跃 R3 锁定该官方重试时，R22 可在原 lane 复用原官方结果核验及账户读；目标正常未发布不等于官方确认，也不由 R22 启动或代替 R3。

### R22.3 恢复、记账与迟到事实

必须在 §R22.2 的有效区间内，经原官方结果消费者证实同一轮次、账户绑定下同一 token 的完整、当前、未被冲突或修订推翻的结果；仅 `WON`/`LOST`、缓存、原余额、旧 outcome 或半份证明均不够。随后原同次新鲜完整 runtime 账户复核须重新绑定执行、账户、资产和当前读代，证明目标 REST/固定块链上持仓均已归零，且全账户持仓、订单与抵押逐 atom 核清。R22 不以原 R16 零兑付可解释未烧币的情形，替代本次已见链上零的闭合证明；链余额重新非零且不能解释为原有合法变化时仍走硬停。

用原可信基线及本 run 全部已证执行净库存/净现金与费用投影、原官方派彩规则和集合核销：目标扣除同一 `Q`；本次唯一增量抵押须等于同 token/同 `Q` 的应兑付 atoms（沿原整数规则；零兑付不增加现金），其余已解释变化按原账务计一次。不得以其他转账净额抵销、用 ±1 atom 容差或仅凭总余额一致通过。原状态版本/read-generation fence 与完整等式均通过后，沿原核销提交者幂等应用；同一兑付及库存移除不得重计，重复、乱序或过时证据不得发新凭证。未解释冲突不得部分提交或恢复。

D22-01 的「抵押精确增加」以派彩前同 run 的原可信对账基准计量，逐笔归属后扣除其余已证变动，不以首次差异块 `A` 为比较基准。链款可在 `A` 观察之前已收到；`A` 的 REST 滞后，故即使已证目标到款也只保留待核验证据，不能核销、签发完整账户凭证或新增风险。闭合须复核已见到款仍属 canonical、后段资金流逐笔可归属及原完整账务等式；已证到账不要求第二笔目标款，但仍逐笔核对后段的已证非目标变动。A 段不接受独立新派彩；唯一额外正例为目标已在 A 段证明、C 段另有且仅有一笔独立派彩，两笔按各自来源原子核销一次。零仓、同额入金或缺证均不证明来源。

只清本次已经闭合的 R22 观察等待，不清仍有效的其他等待、失败或硬停。原审计成功且风险/权限/freshness 检查全过后，下一候选从原 drive 重新采集输入并走原发送许可，绝不复用旧候选。等号/超界或已硬停后的可信事实仅能在原安全收尾允许时如实记账/留证，不能续回同 run 的交易；不得新增停后补证或续单流程；原收尾未闭合时保留不完整及待对账状态。

### R22.4 行为验收（后续离线执行）

以原 adapter → Broker → drive、可控时钟和 scripted 只读输入验证以下结果；不能仅把错误字符串或预制 `eligible` 注入 helper，也不能只断言内存 READY。

| 编号 | 输入/次序 | 必须观察到的结果 |
|---|---|---|
| D22-01 | 同目标已 Final/全应用。派彩前有可信对账基准；同一成功 canonical receipt 证明转份额、burn、同轮次/condition/indexSet、付款路径与本账户到账，已证目标增量相对该基准恰为 2.3324 USDT（2332400000000000000 atoms）。首次差异块 `A` 的固定块链仓已零，REST 仍为 `Q=2.3324`；该批有可归属正额的绑定与官方事实。槽 1 仍见滞后 REST；在健康预算内，槽 2 取当前完整官方结果、同次 REST/链双零，复核 `A` 段证明仍 canonical、后段资金流全部可归属且原账务等式逐 atom 成立，不再有目标到账。 | 同 lane 进入观察，不误硬停，实际使用两槽；闭合前无先行入账、无完整账户凭证、0 新预留/签名/提交/赎回。沿原提交者和严格审计仅核销一次；此后同 run 的下一合法轮次可达原 fake 发送器。用脚本化只读合格输入验收，不回放或追认历史停窗。 |
| D22-02 | 逐项替换市场未到期/未知截止、执行非 Final/未全应用、历史仓/多 owner、身份或路由/块不符、REST 差 1 atom、链非零、第二个差异、缺页、未知提交或不可绑定的并发代变化 | 不获 R22 宽限；冲突或不可归属按原硬停，真正读失败仍按原分类和时钟；不核销、不获得可交易凭证。 |
| D22-03 | 同一差异持续；在双时钟各自 120s 前/等号/后证明；原 deadline 更早/同刻、暂停跨界、回退/缺时钟，或者更早硬停与证明同 tick | 只有严格在所有边界前才可能恢复；未闭合到界硬停，迟到仅原收尾；重复信号、代更替、其他等待、读失败或重新进入不延长。 |
| D22-04 | 官方冲突/修订、旧代或旧官方证据、库存不闭合、现金差 ±1 atom、同额外部入金；对照为原规则可证的零兑付且库存/抵押精确，、目标已在 A 段证明且 C 段仅一笔独立已证派彩，以及同一有效证明重复送达 | 不完整/过时不得恢复，冲突保留原硬停，外部入金不冒充兑付；合法零兑付不造现金；二笔合格款各记一次，A 段独立新派彩和 C 段超范围不予自动恢复；重复无二次核销或凭证。 |
| D22-05 | 健康对照；经原读路径返回 typed HTTP 429；在原 lane 等待或只读响应延迟至较早 deadline / 原读失败期限，含与常规 60s poll 同醒 | 健康有两次定向机会、同醒合批；429 保留原失败分类和首次失败时间，无立即重试、额外批、并发复核或忙等；较早截止不延迟，等号与跨界不发新读或恢复，取消在途只读不改原安全收尾。无完整证据，不记账、不发凭证、不恢复下单。原常规 60s poll、两个额外槽及独立失败预算保留。 |
| D22-06 | 沿用 R3 原 poll 正反例；另一个目标的 R16 等待与 R22 重叠 | R3 无当前完整凭证仍硬停，定向槽不代耗、不抢用；独立 R16 重叠保留原停机和数据，不新增风险，不要求两等待联合恢复或组合正例的第三笔假 POST。 |
| D22-07 | 超时、输出故障或其他硬停，含迟到证据；对照为原事故完整恢复 | 不撤销停机、首因、loss 或接管；无后续发送。原安全收尾能接受的可信事实只入账/留证，未闭合留待对账；不新建停后补证。沿原严格消费者验证正反例及历史兼容。 |

### R22.5 既有兼容义务（不是本次行为增量）与交接

继续遵守 §4.5–4.6 及 §R16.5 的 producer → canonical reader → final/ended 严格关系：保留原事件顺序、真实完整性、既有硬停/首因、loss、预留及接管语义；不能记录虚假的完整对账、用 `CASH_PENDING` 冒充 R22、把真实硬停改写成可撤销信号，或放宽 reader 使后续发送表面通过。原 `CASH_CONFIRMED` 继续仅表述已证现金及原现金等待的相关清除，不是通用解锁。后续须在真实 producer 和严格 reader 检查合法续单、硬停后拒绝续单及历史记录兼容；不以本条另立协议、不重写旧审计。

T1 V1.21 阶段只改 RFC/SPEC，Design V1.20 为当时的只读基线；当前接线、调度、G3 边界与独立验收范围见 [Design V1.30 §R22](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md#r22)。历史 V1.23 校正 D22-05 的 429 验收基线；现行 V1.24 冻结最终恢复范围。逐腿私有接线不扩到历史增量。文档静态检查不构成行为通过或生产授权；实盘仍 HOLD。

<a id="r23"></a>
## R23：可复用的读中断旧窗接管准入（2026-11-29）

### R23.1 适用入口与历史入围

本节落实 [RFC V1.24 §R23](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r23)。只在原 `scripts/start-btc5m-live.sh` → `tools/predictfun/btc5m_launch.py::_main` 的 `--auto-prepare` 中增加条件；不改 Shell、手动输入路径、原 `AccountLock`、`_check_old_guard`、`_old_activation` 或单次派发。以下为准入合同，不是当前已实现行为。保留 `btc5m_account_recovery.qualify_read_unavailable` 已有的制品绑定、`_check_tail` 与零成交规则，以及 `btc5m_payout_recovery`（含部分成交发布特例）、R20、R21 和其他既有分支的优先级、接受/拒绝及副作用。不以 R23 重试已归类为既有特例且遭拒的尝试。

历史入围须在新鲜账户读前验证，任一失败为 0 次新读。与 `_stopped_window`、`btc5m_live_events.check_metadata` / `candidate_digest` / `validate_live_event` / `LiveRelations.stage` / `check_ended` 衔接：

1. 只认同一原 `ARMED` guard 所绑定的唯一窗口及尝试。原 `started.json`、`public-config.json`、`live-context.json`、`ended.json`、完整 canonical `events.jsonl`，及原启动准备/交接记录（含 `attempt-reserved.json`、其所绑定的 `reconciliation.json`、原双读、轮转与 dispatch）相互绑定；逐项验证同一账户、链、模式、run、风险窗、授权、时序、配置及候选 digest、制品、来源成员/摘要和一次 controller 交接。旧候选的身份用于取证，不是允许名单，也不被当前候选替换。完整性必须由既有可信绑定验证；临时重算一组互相引用的散列不是来源证明。路径歧义、截断、缺档、替换或未能证实摘要绑定一律拒绝。
2. 严格回放从首帧到真实唯一末帧，连续序号、身份、generation、成交增量及会计关系原样校验；最后完整对账仅为检查点，不覆盖前后历史。`known_read_unavailable` 的原生正常退出窄形态是必要条件：同因 `READ_UNAVAILABLE`，详情为 null，launcher/child 均 0、无 signal/forced cleanup，原审计结构完整但执行/现金维度不完整、`FACT_INCOMPLETE`、仍需接管；原件中的 stop、若有的原接管记录、真实 run `final` 帧及 `ended` 相符。须证明读失败是首因，保留原损失/硬停、预留和提交事实；终止性停机后的证据不得显示新增发送权限、未解释经济变化或其他硬停。任一未决未知提交、冲突、外来风险、持久停止/loss latch 或第二停因不许进入；正常瞬时的发送意图仅可由原关系证明其最终归属，不能将 `UNKNOWN` 抹作未发送。
3. 固定完整的旧启动声明 `D0` 与全窗 attempt 清单。已证零风险未发送（沿 `LiveRelations._zero_risk_unsent`）/已证未受理且无成交的记录不伪装成场馆历史；每笔已接受订单从严格回放绑定唯一 signed hash、venue order、market、token、side、账户，包含真实 Final 的零成交。生成 `D = D0 + 新发生且已证归属的场馆订单`，追加顺序以严格事件第一次确立该订单归属的次序为准。校验哈希及唯一归属（包括大小写等价的重复/冲突），保留 `D0` 的字节值和次序，不用 launcher 的兼容去重路径掩盖异常；不得按成交筛掉零成交，不得补猜或用调用者声明替换。seed、旧输出、原 dispatch/旧配置证明 `D0`；`D` 的冻结值从第一读起逐项有序绑定两次读、汇总、`preflight` 与新 controller。50/7 不定义声明、订单或结算基数。

### R23.2 原生只读能证明什么

原路径：`btc5m_launch.prepare_account` → `local_signer.reconcile_account`（核验固定 `RECONCILE_BINARY` / `RECONCILE_SHA256`，保留真实子进程 exit）→ `src/bin/btc5m_reconcile.rs::run` / `project`，即认证的 `OrderVenue::account_snapshot` → `account.rs::read_account_snapshot` → `account/runtime_claims.rs::read_runtime_account_observation(None)`。其中 `startup_history.rs::reconcile_account_history` 分页、拒绝歧义/未解释成交哈希，对声明走原 `read_order_execution`，要求 `pages_complete`、`accounting_complete()` 和原 `Closure::Final`，按 token 计算买减卖净库存；`explain_positions_mode` / `official_settlement` 在同 token/market 上判定官方结果，冷态正派彩可由 `claimed_cash_matches` 检查配置现金锚加 claims 的等式。原终态规则（含 §R20.5）不变。`runtime_claims.rs` 在有 `closed` owner 的运行时分支才可能产生 `bound_claims` 或用于 R22 的有限现金来源证明；启动投影不暴露这些证据，不能把该内部能力许诺给 Python。

- `btc5m-reconciliation-read.v2` 的成功读（非 `--help` 等）原生 exit 0：已写出投影且 `reconciliation.complete=true`。`project` 的 `account.pagination_complete` 来自已通过 `verify_read` 的 `snapshot.complete`；`reconciliation.positions_match_history` 与 `account.positions_explained` 是**同一个**原生布尔，`reconciliation.complete` 是完整快照与该布尔的合取。声明字段是输入回显，不是逐单原生明细。即使 exit 0，显式空挂单/仓位、实时 Gas、完全归属、精确历史及到账仍由上述历史证据和本节额外核对；进程成功不等于可接管。
- exit 4 可能是投影已写但 `positions_explained=false`、`positions_match_history=false`，即虽有完整分页和部分业务字段，仍未对账；原生 `Failure` 也可映射为 4 而没有成功投影，例如 `HISTORY_NOT_CLOSED`。`local_signer.reconcile_account` 可以返回有投影的 4，但不是放行；任何 4、其他非 0、读错、输出缺损或包装失败均拒绝。`observation.block_before/after` 是原生固定块的外围观测范围，不是那一块的可签收身份、历史现金流水或 REST/链统一快照。
- 现有 JSON 没有逐单终态/成交详细明细、逐结算的到账交易/腿、完整资金变动流水或历史 Gas 支出。原生内部遇到的事实不能假定已交给 Python；逐笔归属须由不可变严格旧证与现有等价权威联合闭合。旧 run `final` 审计帧不等于单笔 `Closure::Final`；新证据也不得回填旧 `Final`、`ended` 或账本。

### R23.3 逐单、结算及资金闭合

对 `D` 的当前窗成员逐项取得真实终态、原费用与成交覆盖，绑定原执行身份及已知/已应用增量：按唯一成交来源去重，同一事实重述不重记；原净库存、净现金、两类费用和零成交必须精确。只有可归属的合法最终事实可闭合已知订单；若旧 replay 缺最终明细，必须能从**既有**等价权威取得并与原足迹逐项一致，不能从声明回显或总额推得。原生完整读只可在其实际可见边界内佐证全组已解释。原预留须证实已关闭且无其他占用；源料无从区分终态、成交或晚到活动，一律拒绝。旧审计成立的已应用增量不可再应用。

以同一账户/链/资产路由和 `(market_id, token)` 为键，连同可核验来源属于哪笔成交、哪份官方结果、哪条到账及是否已计入基线，形成完整结算期望；在归组前先证明每笔来源唯一且全量。保留旧启动成功读中 `claimed_win`、`settled_zero` 全部既有记录及来源，另逐笔解释当前窗新增结算；若原生按 token 汇总，按同一合法聚合规则比较，要求能拆清既有和新增贡献，不允许以集合去重、同金额跨 market/token 匹配或覆盖前史。所有需结算的已证净库存都要有完整且相容的结果与移除/已消化证据；零成交不产生结算。有库存、重复/额外/缺记录、官方结果冲突、资金腿未归属或缺任一适用市场，拒绝。双读取完整规范化记录多重集作 exact 比较（只允排列变化）；`btc5m_payout_recovery.fresh_history_matches` 的 exact 多重集规则是基线，不是替代来源验证。

| 投影 | 核对与禁止推断 |
|---|---|
| `settled_zero` | 同 market/token 与完整官方状态绑定，`payout_millionths=0` 是**兑付率零**、现金增量为零；不代表无成交或原净库存为零。现有行无库存/到账 atoms 字段，净库存和终结范围从已验证订单与原生账户/结算证据核对，不得读缺键当零。 |
| `claimed_win` | 同 market/token、官方结果和可唯一归属净库存 `Q=inventory_atoms>0`；原支持兑付率 `r` 为 500000 或 1000000 millionths，按 `OfficialSettlement::claimed_win` 原整数语义取 `P=floor(Q*r/1000000)>0`，`claim_atoms` 必须恰为 `P`。`P` 是原生按库存和结果算出的应兑值，不是逐笔到账回执；实际收到的抵押 `P` 另须由已有权威绑定至该受益账户、资产、结算及唯一成功资金腿，与应兑逐 atom 相等。原严格 `LiveRelations._payout` 接受的 `CASH_CONFIRMED` 只能在其源和原核对可信、且实际证明相同现金腿时作历史证据；`CONFIRMED` 零兑付、`CASH_PENDING` 或余额抵销都不能证明正款已到账。 |

**资金等式（全部为同一账户的整数 atoms，且是逐项归属之后的必要条件）：**

- `B0` 为候选绑定的旧 public-config `C0`（不含继承的 claims）；`H` 为旧启动完整成功原生读的已证既有到账和。旧 seed 仅佐证；旧 STARTUP 抵押 `A0 = B0 + H` 必须由原完整对账、旧只读和严格 replay 交叉证明，不用当前读反推。以 `A0` 与末次可信完整历史抵押作为交叉检查点，分别核验其前后发生的流量和边界；不能只验末次至今净差，也不能把截止前已确认到账的款在后一段再计。
- `E` 为 `A0` 后每笔唯一已证成交的带符号抵押净变动（买负、卖正，使用原 `net_cash_atoms` 语义及原费用归属；已含于净现金的费用不再扣，份额费计库存而非重复扣抵押）。`P_new` 为 `A0` 后可确证归属于该窗的新增到账抵押和（可以在停后到账，但成交/结算来源必须属于该窗）。只计实际到账，一笔腿一次；`H` 已计入 `A0`，不会重算为新增。有末次可信完整对账快照 `A_last` 时，按来源与时序将 `E`、`P_new` 分为截至该快照及其后的两个不重叠分量：`A_last = A0 + E_before + P_before`、`A_read = A_last + E_after + P_after`。无法划归、无法解释的账目、外来转账/抵销腿/账外补款一律拒绝，不新增其他资金腿类别。
- 仅在原预算语义有定义时，独立计算固定给两读的 `B_next = B0 + E`（不得把 `P_new` 灌回该基数）。原约束下 `B_next` 须为可接受的正整数预算。每读验证 `A_read = A0 + E + P_new = B_next + H + P_new`，并验原 `preflight` 的 `A_read = B_next + Σ完整 claimed_win.claim_atoms`；**任一等式**差 1 atom 即拒绝，不通过反推 `B_next` 或放宽舍入/坏账求绿。若历史聚合无法使完整 `claimed_win` 与已归属的 `H + P_new` 无重叠地等价，拒绝。损益按同一已证流量、库存及费用沿旧风控核算；不得以新 `B_next` 清除旧 loss、重置亏损预算、修改限额或绕过持久屏障，无法沿既有语义判定则拒绝。
- Gas 按原独立资产/付款方与原门槛核验（当前 `MIN_GAS_ATOMS`），不折进抵押等式；历史 Gas 缺测保留未知，既非零成本也不由当前快照余额反证。需要历史 Gas 才能解释资金或通过原风控而缺证时拒绝；需逐笔解释的 Gas 变动、外部资金腿或抵押残差即便相抵为零也不得通过。

### R23.4 两个独立样本与原交接

沿 `_main` → `_stopped_window` → `prepare_account`；仅历史入围、`D` 与独立 `B_next` 固定且无禁入风险后在**同一次原账户锁保护的准备**内顺序发两次认证原生读。复用 `_pre_send_fresh` 所示的样本绑定规则和 `_cash_snapshot(..., require_complete=True)`、`_account_facts`、`preflight`；不能复用健康首读接受 4 或 `cash-claims` 反推预算的分支，也不能将任一历史读/receipt、样本复制、替换输出、fixture 当作新鲜权威。每读须验证 pinned 原生身份/配置/有序声明、原生 exit 0、`read_only=true`、完整分页/解释标记、同账户与链、原观测范围/时序、显式 `positions=[]`、`open_orders=[]`（无缺键默认空）、显式完整两类结算记录与原 Gas、§R23.3 等式及来源。第一读失败不做第二读。

沿原 `MAX_RECONCILIATION_AGE_SECONDS`（当前 900s）及样本起止/调用起点、顺序、不可重用校验；每读产物的严格解析必须等于 wrapper 返回投影，保留各自原始摘要及同一输入身份，第二读不是第一读的重播。两读业务事实含 Gas 与完整结算多重集须与 `_account_facts` 相容地 exact 一致；时间/采样块作为独立有效性约束，不要求随取样重复。先逐读分别比对旧基线、完整期望及到账归属，再比两读，不能把两次相同缺证当作合格；交接所用冻结样本、配置、声明、来源发生替换/漂移，按原门禁拒绝。当前私密字段在公开交接中一律 `[REDACTED]`。

双读和原 `preflight` 通过后才由 `launch` 核对原授权/候选/配置与 `read_barrier` 全快照并 `validate_activation`，在原证据目录保留本尝试的来源/输入/两次输出绑定；沿 `activate` 检查旧字节、原子发布并读回，再由 `rotate` 对全旧 guard 快照 CAS（恰删除一条并读回不存在），最后沿 `dispatch` 交接账户锁至 `btc5m_control.run` 至多一次。首读/第二读拒绝分别为 1/2 次尝试，均 0 activation 发布、CAS、controller；锁/历史前置拒绝为 0 次新读。activation 漂移不发布；后续 CAS 或读回失败可能已发布 activation 或部分完成轮换，如实记录实际副作用，不自动回滚/修复/补读/重试，不交接。禁止改写旧停止、将旧 run 标为 READY 或把一次交接当成实盘成功。

### R23.5 锚例结论与最小缺项

见 [RFC §R23.2](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r23) 的 `btc5m-live-1d6a37813fbe4b7e` 脱敏 receipt。`native_exit=4`、`positions_match_history=false`、`reconciliation_complete=false`；`pagination_complete=true`、零持仓、零挂单、相对末次完整观测现金净差零及 50 条声明/7 条匹配均不改变 `DISCOVERY_ONLY` / `restart_qualified=false`。它未带可绑定的资金锚，不是完整订单或派彩历史，也不是两次新读中的任何一次；不能断言补一个 `C0` 就能通过。未证明的最小前提是：① 可从可信原件闭合精确的有序声明及各单终态/成交来源；② 每个适用 market/token 的完整结算及逐笔实际到账等价权威；③ 独立 `B0/A0`、全部必要变动/Gas 与 `B_next` 可计算；④ 使用这些已绑定输入时当前 pinned 原生边界确能在**两次**新鲜读返回合格完整证据。仅凭现有脱敏 receipt，四项均不得签收。现有 `v2` 投影本身不能补齐 ①–③；只改 Python 不等于能取得它们。

### R23.6 最小正负例矩阵（后续独立离线验收）

走原 parser/main、strict replay 和原准备/锁/读边界，只在隔离环境替换外部依赖。必须验实际 native 判定和消费者观察，不得注入 `eligible` 让 helper 自证。fixture 只用于行为覆盖，绝不赋予真实旧窗资格。逐例记录真实触发阶段/原拒绝分类、读次数、发布/CAS/读回/controller 次数和旧证据摘要是否不变；不新设公开退出码。

| ID | 输入或扰动 | 应观察到的结果 |
|---|---|---|
| D23-01 | 至少两个不同身份及不同数量的可信停窗受控正例，不依赖锚例或旧零成交 pin；组合覆盖零成交、已证带费用的成交、零派彩、正派彩已到款（可含 `r=500000`）和窗口内检查点前后均有已证流量 | exact `D`、来源、多重集与两段账各闭合；两次独立 native 成功读后原发布、全 CAS/读回与原 controller 各一次；已证早到款不要求重付，不重计，旧 `INCOMPLETE` 不变。仅结算记录重排不误拒。 |
| D23-02 | 非本类/混合先发停因、loss latch、未知提交、未证 Final、未解释晚到成交；缺、冲突、截断或替换旧原件/候选/guard | 历史前置缺证不发读；如缺口仅在新鲜权威返回时可判，立即停于当次；0 发布/CAS/交接，不合成 Final 或覆盖首因。 |
| D23-03 | 变更声明次序/成员（含删零成交、重复/大小写歧义），或按同计数/同金额替换 market/token、成交/结算来源、账务 owner | 逐项拒绝；计数、去重、净余额、相同投影不能补缺，0 发布/CAS/交接。 |
| D23-04 | 真实锚例脱敏 receipt 单独输入；另模拟分页完备但 exit 4 的新读，以及未产生合格投影的 4 | 锚例单独不具入围权；首/次读遇 4 立即拒绝，分别仅 1/2 次尝试。即使空仓及现金净差零、50/7 也无副作用、无补读、不提升资格。 |
| D23-05 | 正派彩只应兑未到账、同额第三方入金、重复记账、零兑付率误解成零库存、缺结算/多结算、抵押差 ±1 atom、缺历史必要 Gas/错误费项或风险超限 | 无部分通过/容差、无填零或预算重置；拒绝且不发布/CAS/交接。 |
| D23-06 | 新读过期、重复、缺键、身份或有序输入错、输出替换、第二读业务事实漂移（含两个结果都静态相同却缺到账来源） | 逐读检查失败即终止，至多两次读，0 发布/CAS/交接；不以 `preflight` 的兼容默认值或另一份读补齐。 |
| D23-07 | 原锁失败、双读后 guard/activation 漂移、activation/guard 发布或读回失败、controller 边界故障 | 失败即停，不执行后续读/发布/CAS/交接；无二次 controller 或自动重试；逐阶段记录可能已发生的副作用，不声称跨存储原子。 |
| D23-08 | 健康启动、原零成交 `READ_UNAVAILABLE`、部分成交修复及发布特例、原指定窗接管、其他停因与既有拒绝路径 | 原接受、拒绝、账务、读/锁/副作用及发布边界不变，未发布 R22 不依赖、不触发、不合入本变更。 |

### R23.7 Design 交接与停手线

下一阶段仅补既有 `DESIGN-07-007` 同编号文档。沿 §6.3–6.5（含 G3）以实际 launcher、严格 reader 和 pinned 原生契约逐项映射 §R23.1–R23.5：字段/来源覆盖、完整性校验、整数账、现有锁期与提交点、不可解时的原拒绝和最小文件/身份测试范围。先闭合 §R23.5 的权威前提，后决定是否能在 Python 最小接线；任何必需事实在现有边界不可取得，就记最小缺项并阻断该窗口及超范围设计，不设计新采集器、公共参数、Rust/wire 变更、历史补写、生产查询/操作、风控变更或 R22 混合方案。完成本文的静态核对不表示获得窗口资格、实现通过或独立行为验收；实盘仍 HOLD。

<a id="r23-1d6a"></a>
### R23.8 历史：1d6a 全证据接管草案（本次已由 R24 取代，不再执行）

实现落点增补（2026-12-01）：[Design V1.44 §R23.11](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md#r23-1d6a) 只增列私有 `src/service/predict_fun/account/checkpoint_1d6a/handoff.rs` 及本窗候选身份闭包。仍只验原第二槽回执、在原 controller 启动读内核准并消费，双读、原风险门和本节验收矩阵不变，不新增实盘授权。

落实 [RFC V1.31 §R23.4](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r23-1d6a)，两个接线缺口见 [Design V1.40 §R23.11](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md#r23-1d6a)（复审 run 4273）。只绑定 `btc5m-live-1d6a37813fbe4b7e` 的原上下文/guard 与既有账户、signer、链、有效合约/资产路由、资金、策略、预算、限额；本次尝试也须唯一绑定。不改通用 §R23.1–R23.7、D23-01–08 或既有分支。原 `INCOMPLETE`、`DISCOVERY_ONLY / HISTORY_REQUIRES_TAKEOVER / NO-GO`、4264 `EXACT_BLOCKER`、父审查 4263 `REVISE` 及 run 4271 旧路径的容量裁定不改判。以下是条件路径，不是已验证接线、生产读结果或接管授权。

1. **先证旧风险，再定上界。** 旧 `started.json` 指定 `public_config_identity.sha256=ec5ec6b40c6dcd8d1e7b4ff1b8907ef9fb990e901589bbabf5be3191c911fc48`，与旧 `public-config.json` 的 canonical digest 相符；`btc5m_control.py:449–485` 实际映射 `strategies.limits.max_loss_usd`，与固定生效值 20 USDT（`20000000000000000000` atoms）相等，非 legacy 值。冻结增量记载 `events.jsonl` 4,858 条连续同窗事件与 `ended.final_event_seq` 相符、1,137 帧 COMPLETE、最低记录 PnL −4.6646 USDT、未记录 LOSS；seq 606 `CASH_PENDING` 于 seq 627 `CASH_CONFIRMED` 2.2736 USDT（先于后续签单），seq 4856/4857 `READ_UNAVAILABLE`。这些观测不证明无遗漏硬停、已封尾或原件来源。在 `live_accounting.rs:400–445,489–523` 的有效投影 `PnL=max(B−D,0)+C+V−B` 下，原预算 `B`、净扣款 `D`、已到账 `C`、估值 `V` 给出 `max(0,−PnL) ≤ D`（`C,V ≥ 0`）；不以派彩、估值或 −4.6646 净额减小上界。
   - Pascal 在 `t_a6bbc90e` 本轮正文裁定本窗未触 20 USDT：它是历史阈值输入，不再要求重做历史触线审计，不当作链上/日志证明，不覆盖实际锁存或矛盾证据，也不证明其他硬停、挂单、未结算或 writer 不存在。`U_old` 必须另有严格正值上界证据；不从裁定反推额度。
   - `6938200000000000000` atoms 是 §12 有界区间的总实扣上界候选。复用 §6 的七成交/费用对拍、§7/§10 的已知终态与本卡主控核实的两条正扣款：`4876308` seq `319` → `136406139/313`、`4876319` seq `643` → `136406795/556`，按原 attempt/signed_hash、交易回执及 `OrderFilled` 唯一连接，现金费均 0，份额费不再扣现金；末次 `null`（4845/4846）仍为 `null`。若从可信启动锚到实际截止已覆盖全部适用扣款，且原风险投影每笔 `D` 均由这些链腿逐笔封顶、无现金费漏扣/重复或尾段追加，才可令 `U_old` 等于该上界；否则有界数值不升级为接管上界。已知订单到期只约束其未来执行，不代替逐槽现金/终态完整性。
   - 若窄界不能证明，可选 `9980500000000000000` atoms，**仅**当同窗十个 `MAY_HAVE_SUBMITTED` 与 `ACCEPTED` 的唯一签单身份集合覆盖所有可能执行（另一个 `CLOSED/NOT_SUBMITTED` 确证未签未发），且逐单验证实际签单与执行的 `max_cash_atoms` 是全部可能原生扣款上界时成立。核对 `controlled.rs:145–187` 的签单 `makerAmount`、BUY 份额费与实际执行/记账语义，证明无另扣抵押费、未覆盖扣款、重复归属或可重复超额执行；不能只加总日志字段。该档不免除事实、账目、结算或占用的独立核对。两档均不能成立、上界触及/超过旧阈值，或任何持久硬停、loss latch、账务冲突/资金归属仍未知，均拒绝。上界触限不是历史上曾锁存的证明。
2. **只用已有来源闭合已知旧单。** 用[冻结报告 §7、§10、§12](../../../data/reports/2026-11-29-btc5m-takeover-evidence-sample/report.md)、[冻结 BSC 回执](../../../data/reports/2026-11-29-btc5m-takeover-evidence-sample/evidence/public-bsc-1d6a-window-reconstruction-02.json)及[冻结三单](../../../data/reports/2026-11-29-btc5m-takeover-evidence-sample/evidence/order-detail-authorized-release/orders-once.jsonl)逐单绑定七成交及三笔 `CANCELLED` / 零成交，区分实际成交块 `136406139/136406795` 和事后状态读 `136460000`。回执树只验证 `(136405132,136428933]` 同账户同资产 Transfer 覆盖；三段逐 atom 等式使用归档余额观测，既非余额状态 trie 证明、原生采样块，也非后续流水证明。第三方所付 Gas 不计原账户直接 Gas，归档 nonce 仅为有界推断，不替代原当前 Gas 门。冻结材料不是再次认证或历史扫链的授权。
   - 对每个已知可能执行身份绑定 original signed hash、maker/signer、market/token/side、实际执行 Exchange 和签单 `expiration>0`，最晚为 `2026-11-29T11:27:07Z`。依据 [Predict.fun 签单说明](https://dev.predict.fun/resources/order-signing)及主控已经核对的 Sourcify v2 chain 56 `exact_match` / runtime `exact_match`（`https://sourcify.dev/server/v2/contract/56/{exchange}?fields=sources`，四原地址见 BOT `src/service/predict_fun.rs:120–123`）；对应 `contracts/Exchange/mixins/Trading.sol` 只在 `order.expiration > 0 && order.expiration < block.timestamp` 时拒绝。须证实际执行身份/运行字节及适用路径受该检查约束。两读各自绑定可信的同链 finalized block 身份与 `block.timestamp > max signed expiry`；不能用本地钟、`==`、还未 finalized 的块或原生外围 `block_before/after` 冒充证据。终态与截止一起排除已知旧单再执行，不能排除档外提交或尚未可见的前序执行、结算和现金；旧单结算、现金归属及占用必须独立核清。无可用截止绑定即拒绝，不假定现有 `v2` 已输出该字段。
3. **当次双读与独占交接。** 沿唯一 `scripts/start-btc5m-live.sh` → 原 launcher `--auto-prepare` → `prepare_account` → `local_signer.reconcile_account` → `btc5m_reconcile`，在原账户锁内按 §R23.2、§R23.4 保持 pinned 原生身份、真实 exit 0、完整字段/分页/解释、输入回显、原时序与新鲜度。两次应为同账户/链/有效合约/尝试的独立完整只读，各自逐 atom 核对同一有归属资金基准、当前现金、原预留、Gas、挂单/敞口、完整逐市场与逐 token 的终态、结算和实际到账；无可执行旧单、未结算或未知占用。跨两读完整业务事实 exact 一致，原时间/块身份各自验证，不要求相等。不得以余额相等替代逐项来源；差 1 atom、同额抵销、见未知或首读非 0/不完备即拒绝，首读失败不做第二读。
   - 每槽以同一次内层现金读的可信 finalized `{chain, number, hash, timestamp}` 为截止 `F_i`，精确校验 `cash_i = A_start + Σ_{(anchor,F_i]} Δ_cash`，全部为整数 atoms、扣款为负/真实到账为正。覆盖同链、同账户 owner、同有效 USDT 合约的完整变动；逐腿以块哈希、tx/log 与原订单/结算身份绑定方向、净额、费用及唯一归属，任何缺段、未知/外来流、冲突、重复或 ±1 atom 均拒绝，即使未知正负腿相抵。`A_start` 候选为两份原启动回执 `92.3091129862273238 USDT` 与 §12 启动前相应资金状态；须证明起始切点及其和原读的资金等价边界，外围块不是原采样块。已含于锚的 12 条历史 `claimed_win` 是原投影，不补造到账原件、不再入式；锚后按结算归属核唯一真实到账，`settled_zero` 不是现金腿。不得以当前余额反推锚、以 `U_old` 扣现金或以配置配平。
   - 本窗采用[已验 start-anchor bridge](../../../data/reports/2026-11-29-btc5m-takeover-evidence-sample/evidence/public-bsc-1d6a-start-anchor-bridge-01.json)（SHA-256 `1e95ec6f9720f7c9f50c7a2e4575564b9da08d4a382fcaa5ac8e86379fdd43ce`），以 `(136404915,136405132]` 同账户同 BSC USDT 的相关 Transfer 为零，加 `136405132` 的固定块归档 `92309112986227323800` atoms，绑定 `[136404915,136405019]`、`[136405031,136405132]` 两个原槽的全部候选余额和逐腿边界等价。校验四边界哈希、桥及 §12 同链/同资产/同账户并在 `136405132` 同块同哈希无缝相接；任一漂移或缺证在首读前拒绝。原内层 exact block、finalized 回执和状态 trie proof 均未取得；历史归档观察不可充当未来槽的证据。
   - **计时外检查点。** 封存前缀止于 `P=136428933`（含）。以既有只读取证算法完整验证 `(P,C]`，由独立核验验证规范头／回执覆盖、逐腿归属、同哈希余额、atom 守恒及全部适用旧扣款上界。保存 `C={chain,number,hash,timestamp}`、`cash_C`、从 P 接上的覆盖和有序腿、证据字节长度及 SHA、来源/验证身份、`U_old/L_old`；原部署授权核验并固定清单 SHA、不可变旧身份、新 run/window/授权/候选、尝试期限和独占绑定。仅接受来自原授权信任边界的预先固定值；槽和 launcher 同一身份，不读长段原始链数据，不认同目录自报摘要。`cash_C` 从 `A_start` 加至 C 的已归属净流算出并与同哈希观察逐 atom 对平，不能由 `cash_C` 或槽余额反推锚。
   - **原双槽短尾。** 每槽固定独立的双源共同 finalized `F_i`，核 `cash_i = cash_C + Σ_{(C,F_i]} Δ_cash` 及同哈希余额、原场馆全分页及原账户事实；区间拼接须 `F_i.number >= C.number`、同链同哈希祖先，`F_2.number >= F_1.number` 且相同高度必须同哈希。跨槽事实按原要求对齐，不要求 `F_1=F_2`。能验证空区间（同一 `C/F_i` 哈希）或有头无相关腿，不能用空响应、净额或另一槽证据通过。完整覆盖由已重新哈希的连续块头、双向 bloom 筛查、候选完整回执的 `receiptsRoot` 重算及可信来源的交易／归属绑定提供。`eth_call/eth_getBalance` 必须按 `F_i.hash` 固定；无支持、权威不一致、短批、根不符、缺腿、未知/相抵、错哈希、±1 atom 或推翻已固定 `U_old` 均拒绝。
   - **同槽的链读和原外层观测。** 仅本分支不发送原外围 `ChainHead` 的 chain ID 与 `latest` before/after，也不为原内层或声明核对另选 `latest`；以同槽双源 chain ID、共同 finalized、C/端点交叉锚替代。保留 UTC `started_at/finished_at`、时序及反向/未来时间拒绝、900s 新鲜度；不写出伪 before/after 或将旧外围范围标为 exact。原 300s 硬期限仍包住两条腿、join 与输出，900s 不重授。
   - **固定限额与停止顺序。** 链腿与原 REST 并发推进，在首个链请求前只启动一次单调 20s 截止；选块、同哈希余额/Gas/必要合约状态、完整尾段与链根核验都必须在严格 `<20s` 完成，不能排到 REST join 后或重置。REST 晚到可用已经及时完成的同槽事实；若发现未在同槽已证集合中的必要事实，拒绝，不漏读、不跳核或补发到新期限。每槽限 96 块、32 bloom 候选块、2,048 份回执、32,768 条日志、200 个实际 JSON-RPC 方法、200 个实际 HTTP 请求（每批最多 16 项）；在发出前原子预占，真实响应流以内容解码后字节计，每响应 4 MiB、累计 32 MiB，等于上限仅在完整 EOF 时成立，发现超额、超时或截断均拒绝，不以 `Content-Length` 或解码后 `Value` 作替代。槽内复用同源同锚同参数的已核事实，不回收已发/失败额度、不挪分箱、不重试、不改源或开第三槽。首读前查 C 已批准且 UTC 年龄 `0 <= age < 60s`，两槽冻结 `F_i` 各复验年龄及高度差；C 过期不进该槽，冻结才发现超高不读该范围；任何失败不发布、不 CAS、不派发。仅能在启动计时外从已独立核验的 C 追加覆盖更新，另批未用身份后才可人工新开始；已开始槽、预留/消费或结果未知不可重放。
   - **同一次原生回执。** 仅原 binary→library 窄入口能以受控输入和已绑定上下文取得同次 typed 账户、分页及 `F_i`/逐腿证明；公开 `AccountSnapshot`、`OrderVenue` 契约及默认 v2 不变。目标槽缺绑定、调用失败、证据截断或串槽即拒绝，不降级产出或接受 v2。隔离验收必须用原 pin 校验分别验证真实 reconcile 与 controller 候选路径和各自 SHA，经原入口贯通；生产四 pin 不从 CLI/env 覆盖，原资格、交接、发送风险门不 mock。
   - 仅此分支替换而非叠加原 `budget + claims` / `cash − claims == budget`；native 解释、launcher 两槽及两处 preflight、controller 原启动消费同一证据绑定，缺绑定拒绝，不退回默认/通用公式。固定 `66872000000000000002` atoms 仍是预算，保留预算确认、实际资金充足、声明、Gas、预留、当前持仓/挂单、终态和持续账户差分。controller 原启动读须核对已消费的第二槽基准及同一历史/现金事实，不能以自身读替代槽、建立第三个现金证据截止或重新锚定预算。保留原首读失败不发次读；不添第三次原生对账。
   - 由操作者提供当次可核验的独占证据，覆盖同一账户、能够下单/结算或改变资金和敞口的 signer、人工及其他程序/主机，覆盖第一读前至首单，并在接管期间持续有效。本地 `AccountLock` 只互斥合作进程；空读、相同余额、本机无进程或口头承诺不证明无其他 writer。原账户锁与原 guard 的保护须连续传递；现有 launcher 释放再重取锁的路径不满足本窗。按原顺序严格匹配全 guard/activation：先核一致并发布 activation、读回，再全旧 guard CAS 恰一条并读回确认，最后至多一次交接；已消费或结果未知的尝试不得重放。异常只记录真实阶段副作用，不把发布、CAS 和交接称为事务，不回滚、不手清、不补第三读、不自动重试。
4. **风险必须到达原消费者。** 原 controller 只接受由上述同一上下文及尝试交接的同一 `U_old`（已证旧损失上界）；首单和后续实际 `check_locked` / `with_send_permit` 均须消费它及原生风险状态。以整数原子单位检验 `U_old + max(0,−PnL_new) < L_old`，其中 `PnL_new` 只取原生当前窗口的有效预算基准损益，不重计旧现金腿；不得以新窗口盈利抹去旧风险。触线（含等号）按原硬止损约束拒送、保留锁存；任何原门禁拒绝、风险事实不可用、遗失绑定均不发。旧风险只占用损失余量，不从当前现金再扣，不改预算、不重新注资、不放宽原单笔/逐市场/总额/预留/现金/Gas/终态门。当前静态路径会初始化新风险（`btc5m_control.py:2052–2084`、`live_control.rs:1243–1293,1611–1649`），尚无该承接证据；一次 launcher 比较、CAS 或双读成功均不能代替。Design 须证明原入口到实际发送点能承接，否则记录精确缺项并维持拒绝，不加入口、通用 bypass 或承诺超出当前证据边界的接线。

**可证伪验收（供后续离线验证，本轮全部 NOT_EXECUTED）：** 正例须在原入口的隔离验证中以完整绑定来源满足 1–4，观察恰两次独立原生成功读、原全 guard CAS/读回及至多一次原 controller 交接，并证明首单和后续发送实际计入同一 `U_old`（现金和预算不重复扣）。正例覆盖 `F_1 != F_2`、已证空区间和零长段读取。反例含候选互换、两槽回执串用、200/201 方法、HTTP 与实际解码字节边界、错批 ID／截断、20s 等号、REST 晚但链腿及时完成或缺事实后不重开、C 前置过期／冻块超高。对照例须显示仅改旧风险、在其余原门均满足时，首单或后续到等号即零新增发送；已锁存、签单身份/费用/短尾缺证、时间戳等于 expiry、外部 writer 未排除、错窗或证据漂移、相抵流水、差 1 atom、仍可执行/未结算/unknown、首读失败、CAS/读回未知、重放均在相应阶段拒绝。再验 C 冒用/已用、短尾到界/超界、限流/短批/根不符和第二槽过期；首读失败仅一次读，前置失败不发读，交接前失败不派发，消费者失败不发单。隔离正例、公开小样均不是生产资格。本轮没有 C 实际准备、两次生产原生读、当次 finalized/独占证明或发送门行为验证；1d6a 仍 NO-GO，实盘 HOLD，未授权实现、发布或启动。
