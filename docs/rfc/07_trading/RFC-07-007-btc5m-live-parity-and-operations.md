# RFC-07-007: BTC5m live 一致性与有人/无人值守最小运行安全

## 元数据

| 项 | 值 |
|---|---|
| 状态 / 版本 | V1.85；[普通末检](#ordinary-delta)候审未生效；232827 离线修约候选，已有局部实现，未贯通、未验收；工程 INCOMPLETE_NOT_FOR_RELEASE；#5787 实际合规接入及 API 交易权限待上线前核验；账户 NOT_ESTABLISHED；生产 NOT_AUTHORIZED / HOLD |
| 本次决策 | 仅同步 07-010 V1.4；上轮 Pascal #6131：[R28.4](#r28-evidence) 区分复现、准入所需旧事实及本轮实测。沿用 #5778 单案、#5818 及 #6101；无新增专项豁免。 |
| 作者 / 更新 | YQuant Principal，t_256f8a3b，2026-12-28；上轮 t_161aa582，2026-12-27，Asia/Shanghai；#5100 原记录见 R27.4f。 |
| 对应 SPEC | [SPEC V1.86](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#ordinary-checks)；[R28.1–6，验收见 R28.5](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r28-contract) |
| 对应 Design | [Design V1.92，保留 R28.D1–4、T14 与 T15](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md#r28-t15)；#5818 待同步为修前状态；T15 待主控核对和独立静审。 |
| 历史 | R26人工差量已有run4489候选离线验收，旧planned/REVISE为各自时点；305 fresh与181适用旧结果不是486全跑，也不覆盖R27。旧N/E、旧/2及legacy、历史FAIL/NO-GO与原风险门不变；不复活已SUPERSEDED旧事故链 |

<a id="r28-decision"></a>
## R28：232827 单次有人接管（2026-12-24，限域修订）

**决策。** 仅 `btc5m-live-20261208-232827` 为直接前驱的一次有人值守接管。历史整批解释不能代替当期账户事实；现在能读的必须读，操作者只就本人所知作声明并承担本窗明确列出的盲区风险。#5778 同意改约和开始离线工作，不是取证批准、当轮签认、账户无债证明、场馆准入或启动授权。

### R28.1 已获 Pascal 确认的边界

1. 复用原 `MANUAL_RESTART` 受信批准流程，首检前明确选路，绑定全新 run/window/auth/attempt。锁内独立核 guard、activation、唯一直接事故前驱、进程已退、互斥、身份、原件、87 accepted 与被拒 88 的同形因果及真实保护后，才允许只读取证。OUTPUT_INVALID 仍非正常 E/N。不得失败改道、预填 K0 或由取证权推出启动权。下次不得复用本专项，后继 N/E 也不继承封存、例外或授权。
2. Pascal 根据第 50、51 笔前后钱包资金未变，已将**本事故第 51 笔按历史废单人工核销**。不再要求同一确认、客服回执、重取详情或逐单终态来完成此处置。旧运行已结束，0.9983 USDT 是原进程预占上界，非新窗占款、损失、信用或可用资金，无活动内存项可再次释放；不做冲销、退款、加款或授额。原 UNKNOWN、预占、失败及不完整审计照存；不推知未建单、零成交或场馆 FINAL，不产生未来同余额自动作废规则。实际冻结、迟到履行及其它未结义务无一豁免。
3. 原件独立重建全部 51 项有序声明。H（前 50）在独立 Validate 一次核原双读、实际程序与账户、同序同批声明、逐 token 历史贡献及来源摘要，结果绑定本次受信批准。仅就旧批独验专用原件，运行核绑定而不重开；兼作直接资格的原件仍由首检、复核与各冷槽实读，热读须有同窗已提交的来源及当期反证核对。A 为上述唯一事故项，不是 H 或严格终态；其余 T 保持原严格证明。不能靠调用者自报、报告、删行、序号或开关取得资格。H/A 从构造、执行前后到 seed 和运行期不重取逐笔详情，不反推旧逐腿底稿或重记收益。T 空仍核当前账户，不因 404 改道。
4. 机器必核身份、原可核执行边界、固定块精确余额与 Gas、适用 allowance、完整挂单/持仓/库存、可取成交全页及已知变化。以目标适用的公开官方协议及版本、账户模式、链/部署和资产路线划定读面。定义内必读及可核的已知订单、占用和适用回执必须实核；适用性不明、未接、缺字段/页、错误、403/404 或超时均拒。仅该范围不直供的账户资金分项和不可穷尽的尾险可列明范围与依据记未知；不从单个响应缺字段推定，不要求排除一切其它或非公开接口。页面仅供参考，不要求截图、分项、与链上精确相等或官方连续历史。缺展示或仅舍入不单独拒绝，也不设金额容差；同显不证全额可用。已知冻结、未决、在途、不明占用、无法解释的资金差异、任何实质矛盾或硬停仍拒绝。
5. 机器首读通过只到待确认。唯一 FINAL 前只作一次专项人工确认，分别留存两部分：本人如实列示并核对封存以来已知交易、充提、转账、领取及其余操作（无则明确无），声明无已知异常冻结、未决、在途或其它义务；仅当窗承接上述范围内不可观察的可用额差异、未展示的冻结/待结算及 H/A 迟到成交、费用或结算风险，损失可能非零。绑定责任主体、账户、批次、首读、尝试、窗口、范围及有效期；缺项、越界、失效、撤回或反证即停。取证权、实际确认和另次启动许可互不替代。
6. 复用 recovery 双读、唯一 FINAL 启动批准（非 A 的订单终态）、写前复核、CAS 与读回、一次派发、同 broker 独立 seed 和原停止控制。账户独占连续交接，撤回或过期先于相应动作即拒，包括 seed 提交与发送末门，不靠异步通知推定已停。K0 只取本轮首读实测正现金，三槽一致后独立开账；未知不记零，总额和页面金额都不是可交易额。B 独立，不因确认增加；原现金与预算双门、20%（2000 bps）含等号止损、粘滞 LOSS_LATCH、策略、订单和发送保护不变。至 seed 漂移拒绝；运行期旧项反证或不明变化即使伴随合法 claim 也在首笔官方提交、成功读、记信用及推进锚点前整批拒绝、停新增转人工。本轮已证项仍幂等，不自动归因、重发或重授。普通和旧特批路径不变；拒重授与保护拒因按 R28.4 同源分证，不改变首检顺序。

**封存不等于滚账，也不抹差。** 旧双读只证当时整批；后续已知事件（含第 82 帧核账）按各自实际覆盖核对，不延长旧读、不代表事故后终值。首槽将可见事实与这些约束对照：相容旧事实只解释历史，已领、零赔付均不重记。无需还原旧现金全史、逐笔旧费及计入状态或从旧账滚至 K0。影响本次的已知变化须逐项核清；同口径实测差异不能解释、已知矛盾、迟到旧履行即使净额相抵也拒。首槽冻结本窗可见集与现况，verify、seed 独立复核；新窗从该实测基准逐笔严格核收付、费用、份额、结算和占用。

### R28.2 冻结文本变更清单

**#5818 获准替换（Pascal 2026-12-24「同意」，t_fa4b28fe）。** 仅本次直接事故。R、S 为下列同名 RFC、SPEC 路径，Dg 为 `docs/design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md`；行号取 `add0b0a3be2ef9b20f8086395ba55e6122b8a82c` 的 R V1.80、S V1.81、Dg V1.88。下列逐字片段只作修前对照，右列为本案替换，Dg 待同步。①②离线签收不重开，③需求冻结仍暂停，④未冻结；07-009、#5787、原预算和其余拒绝门不变。

| 修前 file:line | 原文片段 | 获准替换及范围 |
|---|---|---|
| R:26；S:43,61 | K0 只取本轮机器实测现金独立开账；与封存范围、已知水位、结算、现金和库存交叉核对；从封存基准至当前及槽间，逐项核已知变化的来源、归属、方向、时间、数量、费用与是否已计入，按原 atoms 等式与现金、份额、结算闭合。 | 旧双读只证当时整批；后续已知事件（含第 82 帧核账）按各自实际覆盖核对，不延长旧读、不代表事故后终值。K0 只取本轮首读实测正现金，三槽一致后独立开账。 |
| Dg:53,72,77,97 | 已核现金/份额与已知水位及计入标记；逐项核封存以来和槽间的来源、时间、归属、方向、数量、费用、计入状态；以 cut 已核现金、份额为起点，按账户、资产、交易及腿唯一匹配官方回执，逐笔带符号累加未计入的已证收付、费用、领取和库存变化，已计入只核一次；已核逐笔变化 | 相容旧事实只解释历史，不要求旧账滚算或补齐旧逐腿底稿。影响本次的已知变化须逐项核清；同口径实测差异不能解释、已知矛盾、迟到旧履行即使净额相抵也拒。新窗严格记账。 |
| R:24；S:59,63 | 原生接口提供项必须实读；原生提供的可用、冻结、划转、待结算等逐项实读；逐项按目标 category 的适用协议、官方接口定义和实际覆盖辨明能力 | 以目标适用的公开官方协议及版本、账户模式、链/部署和资产路线划定读面。定义内必读及可核的已知订单、占用和适用回执必须实核；仅限上述读面解释本案各处“原生不可见”。 |
| R:25 与 S:72 同文；S:98 | 平台原生不可观察的可用额差异；全页相容旧腿再现 | 仅当窗承接上述范围内不可观察的可用额差异、未展示的冻结/待结算及 H/A 迟到成交、费用或结算风险，损失可能非零。相容旧腿全页重见须能通过历史对照，不得因无旧逐腿底稿一律拒绝。 |
| Dg:73,75；S:99,103；Dg:113 | 归档未证明其它适用接口也无；完整适用定义确无才记 `UNOBSERVABLE` 及依据；原生缺项且无页面分项或仅两位舍入；确属原生不可见；原生实读与确无分项加完整承接分别过本项 | 仅该范围不直供的账户资金分项和不可穷尽的尾险可列明范围与依据记未知；不从单个响应缺字段推定，不要求排除一切其它或非公开接口。机器首读通过只到待确认。D28-02/03/07 须证干净路径可达和单变拒绝，不能全拒。 |

**#5778 已确认的替换。** R、S 路径同下，行号取修前 `e716e93f39ceb3acb7f9482aaa6bdb173c7f4f58` 的 RFC V1.76、SPEC V1.77。仅以下专项差量取代旧要求；原事故、审计和失败记录不改判。

| 修前位置及联动条款 | 原文片段（撤销） | 替换为 |
|---|---|---|
| R:21，S:17、25、29、37、42 | 合法后继仍须自己的严格直接 E/N，只可重新绑定同一段历史，不继承事故资格。 | 下次不得复用本专项，后继 N/E 也不继承封存、例外或授权。 |
| R:23，S:27–33、44、47、79 | 封存是重验当时已批准且实际消费的双读整批，不另写证明库。 | H（前 50）在独立 Validate 一次核原双读、实际程序与账户、同序同批声明、逐 token 历史贡献及来源摘要，结果绑定本次受信批准。运行只核历史绑定的身份、范围、摘要和当期反证，不重复整批取证。（#5778 原句；“只核”适用范围以 R28.4 #6131 为准。） |
| R:30，S:44–47 | 直接事故至多 22 件，携同一历史的直接 N 至多 34 件、直接 E 至多 38 件 | 只保留直接事故上限：首检至多 20 件、完整至多 22 件。 |
| S:93、96 | 后继混合 H/A/T；合法新批直接后继 | 只验本次 H+A 的正链，跨窗或追加声明套用专项均拒；普通回归仍按 D28-06。 |
| S:81、84、99–100 | 原审计、同锁交接和 FINAL_SEND 独立复核不变。 | 账户独占连续交接，撤回或过期先于相应动作即拒，包括 seed 提交与发送末门，不靠异步通知推定已停。 |

R18 中「另证同账户历史前缀」及相应 SPEC 的「重验历史前缀」仅指这一次按上述分工取证和核绑定，不建立跨重启资格。#5772 的原件角色依据仍供独验核对，单件、总量和独立子集不扩容，不要求各运行消费者重演旧双读。Design V1.85 的后继分支、逐槽重验历史全包和相应估算不再适用。

**历史对照：#5767（人工边界沿用）。** R、S 路径同下。首位置为共享树修前 R V1.73、S V1.74 的逐字片段，其余为联动位置；右列为当时替换。仅替换本专项人工边界，详见 S R28.1–6。

| 修前位置及范围 | 旧片段（不再适用） | 替换为 |
|---|---|---|
| R:24、74，S:50、59、61、67、103 页面 | 仅对接口原生不提供而官方界面可核的冻结、可用、待结算及人工交易和资金操作 | 页面仅供参考，不要求截图、分项、与链上精确相等或官方连续历史。 |
| S:61、90 精度 | 核冻结和待结算为零、全额可用与机器值一致 | 缺展示或仅舍入不单独拒绝，也不设金额容差；同显不证全额可用。 |
| S:55、74、248，R:26 资金 | 且可用额与同口径实测现金相符并足以支持 K0 | 未知不记零，总额和页面金额都不是可交易额。 |
| R:687 可用额 | 真实可用额必须另读证实 | 真实可用额必须另读证实（仅 R28 原生不可观察部分按专项承接，不虚报全额可用，不放松发送门） |
| S:63、22–23、29、62、65、71–73、98、305、512、764、791–792 时序 | 补核在本次首读开始后、唯一 FINAL 前完成 | 机器首读通过后、唯一 FINAL 前只作一次专项人工确认 |
| R:25、121、138，S:65、75–76、246、1495 范围 | 本次 H/A 仍不可观测的迟到履行风险 | 仅当窗承接平台原生不可观察的可用额差异、未展示的冻结/待结算及 H/A 迟到成交、费用或结算风险，损失可能非零。 |
| S:86、90–92 验收 | 接口原生不提供项有同范围界面实证，只有不可观测迟到风险 | 原生缺项且无页面分项或仅两位舍入，一次完整确认 |

**历史对照：#5760（修前 R V1.71、S V1.72）。** 下表记录 T1.1 当时的替换，界面补核及仅迟到风险的旧判据已由上表取代，不作为现行要求。

| 修前位置 | 原文 | 替换为 |
|---|---|---|
| R:23、S:22 取证 | 进入原入口的安全核验 | 允许只读取证 |
| S:38、32、42 历史 | 若新事实与旧结果无法唯一分界 | 不要求把每条旧腿分回某次旧读 |
| S:36 事故 | 有完整原生途径且事前选定时可归 T | A 不得改归 H 或 T |
| R:23、S:48、52、53、56 完备性 | 接受机器可核、能穷尽剩余义务的等价账户证据 | 机器必核当次身份、余额与 Gas、挂单、持仓与库存、可取成交全页及变化、已知待结算与在途。 |
| S:48、58、75 迟到 | 何时记载完整且不会再发生未反映的迟到履行 | 不要求机器证明隐藏义务穷尽或未来迟到截止 |
| R:103、120、S:232、235 人工边界 | 有限人工确认只能补其允许的历史承接 | 专项按 R28 分开核机器事实、界面补核和当轮残余风险承接 |
| S:62–63 交接 | 每槽均自行核 R28.2–3 | 每槽独立核机器事实与分区，按阶段核人工材料 |
| S:75 验收 | 分别配完整等价证据和只有同余额、人工零、空 OPEN/持仓、403/404、缺截止 | 机器必核完整，接口原生不提供项有同范围界面实证，只有不可观测迟到风险，无穷尽证明和未来截止，明确当轮承接 |
| S:1475 旧屏障 | 权威终态及late fill | 仅 R28 对完整声明中 H/A 的历史证明及不可观测尾险另定边界，不豁免缺失身份。 |

**以下是上次 T1 的历史对照，不是本次替换指令。** 其中 R:59、74、S:153 的等价机器证明已由上表取代；其它项以现行正文限定的适用域为准。

修前 `4ee9ed05154c4af87f77f4bd547a1169f3d2c0e8`；下列 R = `docs/rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md`，S = `docs/spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md`。均为修前 file:line、逐字原片段 → 生效替换片段；未列文字、原测试所属版本及历史事实不改。R28 不重开 ①② 已离线签收项；③ 已冻结需求但暂停，④ 未冻结（R:386,413；S:1765）。07-009 的持久证明提案及指针继续暂停，既非依赖也非许可；本项只重验已有原件，不建证明库、服务、第二入口或扩扫链。

| 修前位置及范围 | 原文 | 替换为 |
|---|---|---|
| R:21 普通正链 | 只认严格直接前驱，故障拒续、不自动续期 | 本普通链只认严格直接前驱，故障拒续、不自动续期 |
| R:46 直接资格 | 每轮都须有本次有效批准，且账户锁内读到的**直接前驱**只能是 | 每轮都须有本次有效批准；普通续跑的账户锁内**直接前驱**只能是 |
| R:46 失败止点 | 不能证明就拒绝，不再尝试人工分支。 | 不能证明就拒绝，不回退人工分支。仅 R28 明确预选的专项接管可另验取证资格，不授 E/N。 |
| R:48 旧成功承诺 | 将来有独立授权的人工故障接管须另议，本次未设计或实现。 | 仅 R28 新增限域接管政策；旧正控不复活，其他故障仍须另议。 |
| R:59 B 当前判断 | 精确hash终态/累计成交/现金和义务由原机器读链核清 | 精确hash原证或 R28 等价机器证据核清当前经济义务 |
| R:74 B 证明方式 | 只能由**新取得、绑定此次尝试的机器终态事实**满足当前安全谓词 | 只能由**新取得、绑定此次尝试的机器终态事实或 R28 等价剩余义务证据**满足当前安全谓词 |
| R:419 旧文件 | 不得先拿旧文件或本地Closed作为资格 | 不得仅拿旧文件或本地Closed作为资格；R28 另验历史前缀 |
| R:435 运行内缓存 | 仅同run内存有效，跨重启/换run/换account不沿用，重新走原完整启动核验。 | R18 缓存仅同run内存有效，跨重启/换run/换account不沿用；重新完整启动核验时仅 R28 可另证同账户历史前缀。 |
| S:26 三槽计数 | 唯一历史键精确覆盖 D，跳过与复用均为零 | 普通链唯一历史键精确覆盖 D，跳过与复用均为零；专项按 R28.2 分区实测 |
| S:85 入口 | 只认原普通发送前 | 普通续跑只认原普通发送前 |
| S:85 首检 | 首检失败不试人工、不重试 | R28 专项须在首检前独立选定；首检失败不试人工、不重试 |
| S:106 旧事故反控 | 原入口负控，首读前拒绝。 | 无 R28 专项资格仍为原入口负控，首读前拒绝。 |
| S:142 运行内预占 | reserve不释放。 | 本运行未知时reserve不释放；已结束事故的历史预占按 R28.3 处置。 |
| S:153 保护 | 只有下行机器终态才能满足当前安全谓词 | 只有下行机器终态或 R28.3 等价机器核验才能满足当前安全谓词 |
| S:154 严格逐单 | 对完整声明中的精确hash构造BoundOrder | 对完整声明中的精确hash（R28 专项仅限原严格分区）构造BoundOrder |
| S:993 缓存上下文 | 换scope不得继承资格，跨重启不恢复。 | 换scope不得继承缓存资格，跨重启不恢复；R28 另验历史来源。 |
| S:1002 重启 | 真正换scope/重启须重新完整启动核验，不从旧文件恢复资格。 | 真正换scope/重启须重新完整启动核验，不从旧文件恢复缓存资格；历史取证例外仅见 R28。 |
| S:1005 共享 | 持久化、跨run/账户/进程共享不在范围。 | 缓存持久化、跨run/账户/进程共享不在范围；R28 不共享缓存。 |
| S:1018 资格 | 跨重启/换run/换account/deployment/资产route不恢复资格，重新走原启动完整核验 | 跨重启/换run/换account/deployment/资产route不恢复 R18 资格，重新完整核验；仅 R28 允许同身份同路线重验历史前缀 |

### R28.3 取舍与实际缺口

依据 `data/reports/2026-12-22-btc5m-` 下列同名前缀主题：`snapshot-feasibility/report.md:7–23` 与 `evidence/coverage.json:1–126` 交叉核过旧双读，不含全批逐单请求、费用腿和原始回执；`51-balance-once/report.md:5–23` 和 `current-read-scope/evidence/operator-observation-02.json` 只支持历史处置及人工观察。`restart-minimal-scope/report.md:7–32` 的旧逐单方案只保留为严格路径，不能再作为人工核销前置；`current-read-scope/report.md:9–17` 及 run4892、#5753/#5754 仍未证冻结、在途和迟到结算的完整来源。放弃“直接导入旧快照”“仅查末单”“以空列表视为安全”和全历史重扫：前者混用时点或漏义务，后者超出必要范围，且不能补场馆盲区。

**显示能力不是账户结论。** 据 #5767 相关脱敏说明，可用额只显示两位，所示范围未单列冻结/待结算；持仓与未成交页虽未勾选隐藏小额且显示为空，动态也只截一段。这既不能证明无占用、历史完整或接口缺项，也不能把页面精度当作准入门槛。发现实质差异须解释，否则拒绝。

**#5787 仅调整离线开工顺序。** 2026-12-23 Pascal 就实际 API 接入验证后移至上线前、立即推进离线实施答复「403 建议不作为前置条件」。仅取代 #5778/#5786 的这一开工条件。run4912 的设计 PASS 仅对应以下旧版 SHA，不覆盖本次修订，不是实施或验收结果。

旧版冻结原文 → #5787 获准替换规则（行号均取 run4912 所审版本）：

- RFC V1.79 `RFC-07-007-btc5m-live-parity-and-operations.md:7,100`「未放行实施」「实施仍暂停。」「场馆 403 交易资格未确认不放行实施，不试单。」→ 仅本案可推进离线实施、构建、自测和独立离线验收；历史 403、根因未明及特定环境/API 交易资格未实测均不阻塞上述工作。
- SPEC V1.80 `SPEC-07-007-btc5m-live-parity-and-operations.md:7,119`「未放行实施」「场馆 403 交易资格未确认不放行实施、不试单」→ 实际合规接入及 API 交易权限仍须上线前核验；不试单、不规避。运行中 403/404、缺页、未接等仍拒绝，不得归为原生不可见。
- Design V1.87 `DESIGN-07-007-btc5m-live-parity-and-operations.md:7,22,118,120`「未放行实施」「不是修复 403；交易资格未证不进实施。」「另获实施授权后」「403 资格」→ 按原流程推进离线研发与双制品构建，资格待上线前核实。仅据用户转述账户已获官方确认，不证明 403 已解除，也不授予外访、启动或交易许可。

Design t_d3c2fd1e 历次止点及 #5776 静态缺口保留，旧案不恢复。历史一次独验及受信绑定、当期接口覆盖、锁交接与撤回排序均未证，接缝见 SPEC R28.6。必要核验无法满足、须换协议或新建平台即停，不恢复 07-009。原故障防复发、旧风险承接、当次账户、独验发布和另次明确启动授权分别判定；任何一项未证不得宣布恢复。

<a id="r28-evidence"></a>
### R28.4 验收分工：#6101 同源实证与 #6131 历史相关性

**D28-10。** 修前 Design V1.89 + T13:4389「须能对应真实触发的事件/账与保护读取的 `LOSS_LATCH` 首拒」、:4603「真实锁存至整链拒重授」仍要求真实来源及拒重授；只替代将二者解作“新损失窗须从启动入口一路走到保护函数并以该码首拒”的要求。固定事故身份不能换成新损失窗，普通前驱也可能先失去资格。不得放过前门来验证后门。

同一次真实逻辑触发的事件与账，既要在原支持入口用未锁可达对照证明已锁实际最早拒因与无重授效果，又要由原保护读取独立明确拒 `LOSS_LATCH`。缺一未证；错代、声明单拒或坏输入不能替代。事故身份错代另验。核销、确认、换窗、换 K0 或价格恢复均不能消锁、增加 B、重授或进入新 seed；保留原三对资金实达、阈值两侧与等号、已发生效果及尾查。

- **D28-05**：无变化与已反映划转各证原链连续交接、实测 K0 与独立 B；还须最终同一候选在正式离线两域实收，从 Reader 两读到含唯一 FINAL 的完整公配、child 实际映像及同 broker seed。测试桥不替代，不留到实盘试。
- **D28-07**：可单验读取子段；仍须 D28-02/03/07 共用正链、原 observe 成功、各反例真实首因与止点、公开结果和退出。协议响应、事故来源、正式入口不能互相推定。
- **D28-09**：合法同源 seed 后，先证同读有可新装官方结果及未记实收，实装、入账一次、重见幂等；再证单变、混合、相抵及撤回均在首笔前整批拒、无新增。等待或预装结果不作正控。

这是同一离线验收的证据分工。仅复用候选、输入、依赖与条件仍匹配的实证至实际止点；来源、可达性或次序未证即保留缺口。缺材料不判灭失，不重开第 51 笔核销，A 仍 UNKNOWN，不能填零。旧失败、全回归、最终独立 Validate、实际合规接入与 API 交易权限核验、另次上线和启动授权互不替代；本次仅文档及独立静审，不恢复旧许可。

**#6131（Pascal，2026-12-27，原 I4 t_a7a32284）。** 新窗改变开账时点，不改变谁有资格、谁仍欠款或谁可再发。独审须沿来源、实际消费者直至副作用，固定相同当前投影，尝试只改变一项旧事实及其必然结果。只有证明删去某项历史验收后，所有适用路径的身份与授权、余额与占用、敞口、可发送性、锁存、已计入及重授权判断都不变，才可独立裁定移出。任一可区分、无法证明或仍为受信输入即保留；冻结、缺档、难测均不是无关证明。此次净移出为零。

| Run 5029 所审前像原文（R V1.83、S V1.84、Dg V1.90 + T14） | 本次替代的验收解释与保留项 |
|---|---|
| R:28「无需还原旧现金全史、逐笔旧费及计入状态或从旧账滚至 K0。」S:41「无需重建旧逐单事件链」 | 原已免，非新删项。重造旧交易、重跑旧双读或重演错误输出不作准入证明；不撤原故障防复发验证、同形因果核验、旧失败或回归。 |
| R:23「运行只核历史绑定的身份、范围、摘要和当期反证，不重复整批取证。」S:53「供独验」Dg:47「仅独立 Validate 一次核 01–07、09–19。」 | “一次”限于证明旧批确曾被消费，不是一次核完即免读直接前驱。01–07 两用，09–19 不在运行端重开但须保留独验与受信绑定；事故代守卫、激活及本次批准另核。相同余额不能区分旧款已领与未领、旧许可已用与未用。 |
| S:105「完整来源夹具走原消费者」Dg:4638「沿 D1–4 核真实来源、批准与同一尝试」 | 按待证行为确定来源。无事故依赖的组件、普通回归及原支持入口对照不要求重演 232827；不能代签专项。依赖事故的本轮行为须实过直接原件门及后续各门。禁读下无专项正链，不转普通、不换前驱。 |

<a id="r27-5100-decision"></a>
## R27.4f — #5100：证明本次消费，不改变被测行为

依据 `data/reports/2026-12-12-btc5m-r27-selftest-convergence/report.md` §16:46（事实与建议，非授权）及 Pascal 2026-12-12 对原开发卡 #5099→#5100 的确认。两次冷读与最终余额相同，不能证明 child 用过同一批准下的历史和库存；开启旧回执作用域又会把 SEED 变成 FINAL。仅准在原核验成功点以独立 `cfg(test)` 旁观局部事实，在原测试叶按窗证明真实读取、无缓存、顺序和 broker 消费。禁止增加账户读、逐单 trace、第二余额源或修改时钟、相位、控制流、生产接口。

测试代码仍改变两目标固定输入。只为此差量预留一个离线 `recovery-expiry-v6c`，按 R27.4f / D6g 实测重建、一次登记；v6/v6b 双清单作为原组只读保留。即使 ELF 相同也不能借旧身份；异 ELF 不自动获准。同键例外仅限明确登记的这一组，完整双目标不能唯一匹配就拒绝。无滚动、无默认生产 pin 或生产流程变化。

一次新公开 E→N2→N3 正链合取两窗证据，G6 七命题按真实消费者补必要反例，不以正例、日志或历史自测代签。#5008 分层与独立验收保留。本普通链只认严格直接前驱，故障拒续、不自动续期；每窗新批，实测 K0、独立 B、期限、20%、旧风险与 LOSS_LATCH、双读、锁、majority、guard/CAS 读回、单派发及资金、订单、审计、预占、最后发送门全部不变。未证即停，不授账户或生产权限。

<a id="r27-5008-layering"></a>
## R27.4e — #5008 受限测试分层，不改变业务合同

来源：Pascal #5008、#5004 的 g-ledger / cl5-delta 与原源断言；权威映射见 SPEC R27.4e，接线见 Design R27.D6e。旧逐参数强制 E2E / 仅 Python 限制仅在本增量明确范围内被覆盖，不扩生产权限，不新建卡或阶段。

- 36 原 node 全部有去向：计划 30 入口义务＋6 对应阶段真实组件义务；并非 6 项断言被删除。组件必须保独有字段反控及真实拒因，和同阶段入口代表的编排/副作用证据合取才等强；缺其中一项则该项仍 OPEN、回到原入口，不冒 PASS 或已节省执行。
- 17 交接参数不因相同错误名或统计 tuple 相同而合并；observe/verify/seed 都保入口代表，到期/重放/风险锁各阶段保留。正常 E→N2→N3 仅共用一条公开正链并保原全部有效断言；旧 archived-positive/打印器不再作正控。
- #5004 同源 3 PASS / 4 FAIL 为历史，未通过的新接线不改判；606 仅历史索引，历史 PASS 提升数为 0。已闭 Unknown 不为进度重跑：Unknown/到期时预占保留，原完整 finish 权威核实成交后可释放；最终仍 cash=false / INCOMPLETE / takeover=true，不可正常续跑。
- #5008 当时的两文件、两诊断再两验证及原卡 block 交接仅属该阶段；本次范围与顺序见 R27.4f / D6g，不重启该批次。

<a id="r27-unknown-takeover"></a>
## R27：重复UNKNOWN观测与直接续跑

<a id="r27-planned-expiry"></a>
### 计划到期：先停发送，再判断能否正常封存

旧窗授权在原截止边界终止，不取决于账户是否已核清。到期即禁止新通过及重试，仅容[普通末检](#ordinary-delta)已通过的本步残余；此外只留下原有、有界的只读执行与账务收尾，不授撤单、赎回、再开仓或延期。**停新增是立即动作，正常结束是事后举证的结果。** 原生生产者须证明：停止时本窗已按批准计划到期，没有更早或并发的故障；收尾正常完成，风险、订单执行、账务、现金及审计逐项核清。届时才可按原格式产出无需接管的终态，供原严格 reader 判 `NORMAL_COMPLETE`。任何一项未知、冲突、未清或丢失均不可正常封存。

本条只改变新候选如何生成正常终态，不改变[直接前驱准入](#r27-direct-only)。旧 `DEADLINE`、退出码 0 或余额不构成证明；旧异常不重分类。即使本窗确认为 N，下一窗也须独立批准、独立期限和预算并通过全部原门。run4554 的 `normal-origin` 已留下需接管的 FINAL，原入口拒绝正确；不得倒改历史或把本决策当成发布/交易批准。

<a id="r27-direct-only"></a>
### 当前裁定：哪些前驱可以续跑

每轮都须有本次有效批准；普通续跑的账户锁内**直接前驱**只能是有完整普通制品、因果及零发送证据的发送前 E，或有完整来源、现金和审计已闭合的正常 N。资格和批准缺一不可。S3 的资金、入口和终态确认不是对故障接管的授权。标签、运行模式、历史批准、当前余额或调用者给出的路径均不能选另一条路线；不能证明就拒绝，不回退人工分支。仅 R28 明确预选的专项接管可另验取证资格，不授 E/N。

以下 R27.3–4c 与旧 R26 中，以故障前驱经人工确认启动为正控的条款仅记原版本。特别是 0942 三种标签、232827 的单未决全入口及其后继，不再是本轮成功承诺。合法的 E→N2→N3、安全来源、双冷读、20%/K0/独立预算及期限、未结义务、写前复核、完整 seed、单 dispatch 均仍须实证；组件能核清一项事实不等于可接管。逐项替代见 SPEC。run4551 九项真实离线失败及全部既有局部 PASS 原样保留；不修改历史批准、归档或其他服务。仅 R28 新增限域接管政策；旧正控不复活，其他故障仍须另议。

### R27.1 决策、事实与三个闭环

本节只增补[对应SPEC R27](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r27-unknown-takeover)的需求依据；R25资金和R26人工/3既有分域、身份、锁、CAS、当前反证、双读/seed及发送许可继续有效。不把审计可消费、当前风险核清和发布/启动混为一个PASS；原T1阶段不实现、不跑业务、不查询账户/网络、不修改Design或历史原件。本次T2只改三文档必要条款；新增测试来源/分层合同见R27.3b，不实施、不生成fixture。

来源为[232827事故结论](../../../data/reports/2026-12-08-btc5m-controlled-paper/live-stop-232827.md)及其所引原件；[固定前缀重放](../../../data/reports/2026-12-08-btc5m-controlled-paper/evidence/btc5m-live-20261208-232827-takeover/offline-stop-replay.json)、[源码pin复核](../../../data/reports/2026-12-08-btc5m-controlled-paper/evidence/232827-root-cause-reviewed-source-pins.json)、[认证源码比较](../../../data/reports/2026-12-08-btc5m-controlled-paper/evidence/232827-root-cause-auth-comparison.json)、[GET检查](../../../data/reports/2026-12-08-btc5m-controlled-paper/evidence/predict-key-unsigned-check-232827.json)、[代理证据边界](../../../data/reports/2026-12-08-btc5m-controlled-paper/evidence/proxy-route-check-232827.md)及[前驱保护拒绝](../../../data/reports/2026-12-08-btc5m-controlled-paper/evidence/predecessor-gate-check-20261208T223248574145Z.json)各自仅证明其记录范围。2026-12-09当前只读ROOT HEAD=`0be0ff62b303b5b7884e0d10139cc0d1fb379b3d`、BOT HEAD=`1dc3383c48d718dceb300f433abd8fea7c321970`；目标producer/consumer相对事故pin `618b99d74540dc2f4f219eb58137d055c4f8d701`的定向差分无变化，ROOT定时Auto commit不是新修复。

| 闭环 | 已证事实 / 不可外推 | 成功标准 / 当前最早缺口 |
|---|---|---|
| A 原故障防复发 | Rust seq87是SEND_PERMIT/NONE、seq88是POST/SUBMISSION_UNKNOWN；同attempt3/hash、phase=MAY_HAVE_SUBMITTED、submission=UNKNOWN。事故时schema可接受而LiveRelations拒绝同phase导致OUTPUT_INVALID | 原producer→未改原始新流→schema→关系→supervisor完整消费且经济副作用不重复；现有实现/开发证据按Design D6.5.5核候选适用性，最终独验未完成，不再仅据事故时缺口重写consumer |
| B 旧风险承接 | 旧流只接受87帧，三complete=false、takeover_required=true、final_accounting=null。attempt3 reserve=`998300000000000000` atoms，即0.9983 USDT，仅预占上界而非损失或成交额；当前停后账户未核 | 专项按 R28 核机器事实及一次确认中的已知操作声明与有限风险承接；未证明无债。原 launcher 仍在读取前拒绝，普通严格证明不变 |
| C 候选发布及新轮 | 旧child returncode=0但launcher_exit=1，不是正常完成。POST实际403为This operation is not available in your jurisdiction；GET auth/message 200只证明该GET接受key | 独立Validate最终候选、发布身份/制品对齐、当前账户准入及Pascal另次启动确认分别成立。资格/历史实际出口未证，为外部独立阻塞；不以再次下单试403 |

旧精确hash为`0x45c5c72b98369eed7e392d60a99ff5685b04eab5d13c825038cb187d3bf20ddf`，来源是已接受seq85/87，不是推测。stop-output的公开token曾脱敏，历史重放仅从同attempt/hash的seq87恢复唯一公开字段；其87前缀+恢复帧可重复关系拒绝，但不是原始未脱敏流独立封存、完整审计修复或账户证明。原events/ended/OUTPUT_INVALID事实不得补帧、改FINAL或翻案。假设仅限已核pin/原件引用仍适用；未知包括订单是否接受/晚到成交、当前余额/持仓/盈亏、实际历史网络出口及场馆资格，均不得写零。

### R27.2 A：选择严格消费观测对，而非producer消重

当前`live_control.rs::LiveCandidateGuard::with_send_permit`在首次poll交接后投影SEND_PERMIT；POST失败后`LiveCandidateGuard::emit_order_result`经`live_events.rs::prepare_order`再投影实际仍Unknown的handle和POST诊断。后者不是又下了一单，而是新增诊断。producer按phase消重会吞掉这条必要事实；跨两处引入经济状态缓存也比修消费者更大。本轮选择**不改producer语义，最小增加consumer对这一有序观测对的严格经济幂等消费**，不通用放开MAY_HAVE_SUBMITTED自循环、不绕过schema/持久化/关系/账务检查、不新增wire版本或配置开关。

只允许同一已ACK、未stop/未latch/未FINAL的attempt从既有SEND_PERMIT/NONE观测到一次POST/SUBMISSION_UNKNOWN：run/window/candidate/market/token/hash和签名经济约束完全一致，submission始终UNKNOWN，reserve、已知执行水位和账务不变，诊断时钟不倒退，原STOP和FINAL优先。第二帧只更新诊断/序列，不产生签名、POST、ACK、reserve/release、execution、现金或PnL；第三次同phase不在本窄许可内。错hash、错身份/约束、重复reserve、seq重复/缺口、未知倒退为NOT_SUBMITTED和stop后同态帧均拒绝。403/超时后保持Unknown、不自动重试、不降格为未提交；受控尾查仍按原有界策略。具体谓词及反例见SPEC R27.2/RR27。

### R27.3 B：原严格机器证明（非 R28 事故承接判据）

R27.3–4c 的原逐单证明、投影及旧接管正控只按各自原范围解释，不决定 R28 的入口资格。下列逐单取证、终态与相应投影仅用于严格项 T，不用于 H/A；专项的旧约束、保护、资金及交接按 R28 与原共同门合取。

人工/3不能把旧OUTPUT_INVALID加入reason白名单，不能将S3的`occupancy_known_clear=true`或`old_loss_latched=false`当作当前机器证明。复用旧原件完整读取、机器保护反证、账户独占锁、activation/guard原样快照和CAS。只对R27.2同形原因可识别且无其他保护反证的旧窗，允许在**保持production activation/guard轮换/dispatch及发送关闭**时进入原只读双槽取证；这不是准入、不是授予N/E，也不能先发布/轮换/dispatch后再补证。锁元数据、首读本地输出及首读成功后的attempt证据有各自原时点，不声称全阶段零文件写。

读链必须在完整声明中包含该精确hash，绑定原账户/chain/market/token/side及旧已接受数量、现金/份额约束、expiry/removal事实。原严格分支证明最终累计份额、逐atoms现金/费用、无在途/待取消/兑付/现金义务及当前账户持仓/挂单解释；原历史reader与固定块链上闭合规则保持。旧事件不是完整签名订单，不能假称记录了salt/签名字节/feeRateBps等原字段。精确等值与原边界判定的区别见SPEC R27.3a–b。订单not-found、空matches/挂单/持仓、新余额、签名expires_at已过或403均不能独立推出未提交或FINAL。先前Unknown不回写历史为false；专项按 R28 核机器事实及一次确认中的已知操作声明与有限风险承接，不能据此声称取得机器终态。

T1时`_read_predecessor_protection`的旧reason拒绝与原账户reader缺少受限“可只读求证但不可写”接线；该原缺口由现有Design D3a–e及已落盘候选承接，不据旧措辞重建功能。当前仍须按D6.5.2/5验证同形识别、原件不可变快照、两槽精确hash闭合投影/消费与写前合取，A4直接后继失败未闭；不得自行发明schema。任何真实LOSS_LATCH、账差/冲突、外来/未决风险、读失败/漂移、身份/批准/锁/CAS异常仍拒绝，不允许同形分类覆盖它们。旧guard不因取证而清除；只在原获准交接时CAS轮换，原件不修复成正常历史。

### R27.3a B-PROJECTION-01最小裁定：原边界核清，只传必要机器保证

**既有能力不贬低。** `startup_history.rs:710–813`已由接口构造BoundOrder，`fills.rs::BoundOrder::validate`核hash/账户/market/token/side/金额/expiry，`history_execution::read_order_execution_observed`核前后累计Q、全分页、固定块回执/settled/closed；`CheckTriple`完整后才收入history_proven。`HistoryRead`还保留EconomicLeg，不是内部所有经济事实全丢。真正不足是**旧accepted PREPARED/SEND_PERMIT的风险约束未作为输入在该边界比较**，成功v2/Q1聚合投影及写前消费未表达这一新保证；只有declared hash或对未核内容再hash不能补足。

**选择：** 在原startup历史/Current限定边界，对全部已知未决hash核旧输入与现有BoundOrder/ExecutionSnapshot；保留共享live/history终态算法原义，不改通用`history_execution`的FINAL政策。内部逐hash核验及足够复算/审查的有界事实是必需；向每层重复传完整snapshot、matches、回执是可选且本轮不要求。成功只外传**严格可区分的机器核验结果及其输入/已证业务事实摘要绑定**，同现有Q1、首读文件SHA、verified_evidence、公配/候选/attempt绑定合取；不接受人工bool、只hash人工表、未核原约束的“成功”或空集合冒充全部覆盖。OBSERVE/FINAL各独立核，seed再核同一业务断言；具体断言与时点见SPEC R27.3c–e。

**表示变化必要性及上界：** 当前F2观察frame严格五键，S3=/3、A3=/3、Q1=/1及Python preparation/Rust Current均严格键集；旧路径只传完整声明和来源摘要，没有原约束输入或上述成功断言。故不能仅以原无区分请求+旧Q1成功承担新恢复保证，也不能无版本塞键。本次仅允许T2为**同形恢复分支**定义必要的有界、显式版本化输入/结果及FINAL承接形状：输入可复用既有来源/hash机制，结果优先复用既有摘要链；名字、键布局和准确版本由T2冻结。Q1业务语义/键集优先原样保留，可由恢复结果绑定其摘要，无需预设Q1升级或S3/F2/A3/Q1全链换代。凡确需触碰的严格载体须列直接读写端与拒绝矩阵；旧reader不能把新恢复请求误认旧成功，缺新结果不能降级。该变化不是事故资格、独立许可或新平台。

| 路径/分类 | 保留的保证 / 本次真正差量 | 消费与拒绝/兼容影响 |
|---|---|---|
| existing，静态源码 | 精确hash/BoundOrder、原终态reader、EconomicLeg及Current聚合资格已有；R27真实账户可达性unverified | 原完整分页/固定块/现金费用/closure拒绝保持，不把函数存在当事故PASS |
| offline verified，历史run4489候选 | 人工/3、容量/参数化/脱敏与原保护闭包复用，非本卡新运行 | 正常新轮/原人工接管、严格N/E、旧/2/legacy不强索恢复材料；原拒绝不放宽 |
| delta，恢复专用 | 旧accepted约束进入native、全未决集合覆盖、核验后最小结果/摘要到写前链 | OBSERVE/FINAL/seed及activation/rotate/dispatch消费同源绑定；缺失/错版/漂移拒绝，不能自动退旧路 |
| external capability gap | not-found尚无原hash/账户/约束下权威否定义务来源；jurisdiction403及历史实际出口独立未知 | Unknown/HOLD；不造NOT_SUBMITTED/人工申报余额，不以存在订单合成正控证明232827可恢复，不换proxy/VPN/key/endpoint/账户或实盘再试 |

20%/K0/独立B/mode/duration、原锁/CAS/双读/FINAL/seed/发送门、容量/新鲜度/资源上限全保留；不重算历史、不回写旧UNKNOWN/FINAL/latch。未来native非test输入改变才按直接依赖核reader/普通ELF与pin闭包，当前不构建、不更新pin。A仍仅consumer窄观测对及原producer测试，旧Design A与RR27映射复用，B不得借机重做A。

### R27.3b 已批准测试分层与来源边界（2026-12-09）

Pascal在主控逐证据说明后批准：**撤除同一232827归档必须产生多个未决并走全入口正控的旧要求**，不是等价覆盖，也不推断producer永不可能产生多个。L1保留冻结87 accepted原字节，由原分类器实际提取唯一事故未决hash；多历史声明不等于多未决。完整声明按已核原历史H及accepted前缀首次hash序列A有序并集生成D，保留格式/重复/错来源等拒绝规则；真实入口和native以旧来源重导D并exact比，不缩为单hash查询、不容额外无来源hash。

L1只在隔离TEST_FIXTURE目录以原helper内联构造行为及原验证器构造232827代际guard/activation、新轮S3/有限operator确认；I.sources的8角色是7份只读归档原字节＋1份synthetic old_activation，0942 superseded-activation仅祖先历史对照，原件SHA保持，fixture SHA不叫历史实证。S3由operator helper给定，reader只读验、不计算真实确认；本次fixture时钟与旧started_at验证时点分开。原_main→分类产I→F3→冷history_execution/Current→capture P1→A4→独立复读/FINAL→各写前→seed仍完整正反控，漏事故hash/额外hash/重复/错来源入口负控不减。机器Unknown/latch/账差不能被synthetic确认覆盖。

L2允许明确测试用**未验证原始约束集合**及synthetic外部响应，通过同一生产逐项核验/集合/Current/capture及Python/Rust摘要消费者测试多未决、缺/多/重复、一项Unknown整次拒绝和跨槽绑定；不得预填成功I/P1或mock history_execution/Current成功。Design D6.3冻结最小共用内部接缝、输入和断言；L2不覆盖_main、归档producer/来源权威、真实activation/各写前/CAS/dispatch或完整seed，不称多未决归档全入口。无需新producer平台/registry/运行模式/schema层，接缝若不可实现必须报具体缺口，不留Implement临时绕过。

旧candidate/guard摘要维持原canonical无LF，新I/S/E/R为规范对象加**单个LF**后一次SHA256，raw文件SHA独立；source_pins无digest布尔只索引，7必需语义path冻结摘要/blob核、2包装器登记、3测试path仅合法digest存在性记录，未知/缺失/冲突fail-closed。该同步仅改变已批准测试来源/层级及澄清原摘要，生产全未决exact/完整声明/资源上限和风险政策不变。三层候选须再独立Gate；所有动态路径NOT_RUN，不构成账户安全/现实授权/403解除。

### R27.4 C、范围分类与阶段边界

| 分类 | 本轮处理 |
|---|---|
| 现行契约必需 | R25/R26资金K0/B/亏损率、有限人工确认、独立机器反证、完整声明、锁/屏障/CAS、防重放、双读/seed/FINAL_SEND与未知硬停继续；严格N/E不降低，也不恢复成人工统一前置 |
| R27 原目标直接必要 | A的受限观测对及真实消费者反控；B的精确hash当前终态和只读到写前的合取接线（专项改按 R28）；C的最终候选独立验收/制品核对及另次启动授权。A通过不推B/C，B核清也不代表403解决 |
| 可选增强 / 非门禁 | 通用诊断去重框架、独立恢复runtime/registry/数据库、自动历史扫描或新监控均不选；不重做R26、容量/脱敏/参数化，不追加部署平台 |

已验证离线基线是历史run4489 PASS_OFFLINE_MANUAL_RESTART的原候选范围（305 fresh+181逐项适用旧结果，不是当前全套）。当前已有但R27未验证的代码包括原订单历史/固定块读链及双读/seed/保护读取接缝；其存在不证明232827订单已闭合。真实缺口为A的consumer窄分支与集成验收、B的受限求证/旧约束核验及最小成功绑定；存在订单合同现按R27.3a/SPEC R27.3a–e收敛，本次T2已在Design V1.63落精确表示及获批L1/L2测试边界，run4500仅对该修前候选独立Gate PASS；当前局部delta见R27.4a，仍待新Gate，不以not-found外部缺口反复冻结已明确的正路径合同。not-found仍HOLD。生产缺口为停后账户事实、资格/实际出口证据、最终发布身份和单独启动批准。最小逐文件候选及验收矩阵由SPEC R27.5–R27.6给出，原T1.x不定实现allowlist或修改Design；本次T2 allowlist仅为待Gate设计，不是代码授权。

修前版本链（下列“本次”均指V1.54/V1.55/V1.63当时，不是当前放行指令）：T1历史交接为RFC V1.50 / SPEC V1.51、Design V1.59 SHA=`155f0402ff26af9bd281a414d33cef781b006c63c0fe7193d05190e9e08a6eba`及RFC_SPEC_READY_FOR_ORCHESTRATOR_GATE；T2 t_29b1af2a/run4491的RFC V1.51 / SPEC V1.52 / Design V1.60及B-PROJECTION-01真实阻塞保留。原T1.x仅交RFC V1.52 / SPEC V1.53，Design V1.60 SHA=`43d3e7e1d898279560602d7f7188e4a8a334fe9b184cd311b8e483f7fd920de3`当时未改、未同步新合同。旧Design的全量缺字段候选不等于本轮必须贯穿传输；本次T2续修Design V1.63并同步本RFC V1.54/SPEC V1.55测试边界，不重做A，工程设计DESIGN_READY_FOR_REANCHORED_GATE，须主控及独立Gate后才Implement。作者静态不是独立验收；旧FAIL/NO-GO不改判，本卡不创建下游。

### R27.4a 已批准两项delta的保留语义（历史实施范围；当前完成路径R27.4c）

来源为原Implement `t_c28bdd07` comment4864–4867，本卡comment4871提供原文；Pascal对两项差量明确“同意”，不是新增业务授权。run4500静态PASS只覆盖入站三文档；resumed10两`missing_row`虽然整次Err且无P1/order/baseline，`history_proven`仍非空，原34控制/native101的RED保留。当前普通ELF生产E后消费同E遭旧release门拒绝也是真实缺口，不是0942祖先误装配；不换旧ELF或测试白名单求绿。

1. **恢复槽失败原子性。** 复用既有history/Current：history入口对F3内完整原约束exact绑定，且对history局部成功之后的Current、来源复核、账户/chain腿及stage失败实行恢复槽限定的失败清理；只提前比较不能替代后续失败闭包。任何恢复槽失败不得留下partial cache、成功receipt/P1、runtime order或baseline。无恢复/已commit正常runtime的原cache语义、完整D及join/stage/commit原顺序不改；具体最小同文件guard及调用边界见Design D3b.1，不建通用缓存系统/第二reader，不改history_execution公共接口。
2. **有限release而非任意manifest。** 原阶段已将`tools/predictfun/btc5m_pre_send_exit_recovery.py`的release选择/qualify绑定接缝与launcher接通，按前驱started的binary SHA选择同一受信manifest；当前不重做该算法，仅按R27.4b追加实测v3有限常量项。旧登记保留，新登记仅最终同源码普通制品的实测SHA。producer→selector→固定manifest→launcher测量→recovery重复资格校验须完整一致，旧path/mode/nlink/rawSHA/depfile/producer及唯一E因果全部保留；重复资格复用既有A3/A4严格FINAL及历史绑定而非只放宽版本。不新增CLI/API/registry，不接受自报成功、未知release或宽路径。
3. **制品闭包的阶段替代。** 原V1.55阶段使用固定recovery-v2；其制品及manifest现在只读。此次已知`runtime_claims.rs`整文件raw SHA变化只按R27.4b/Design D5.1规划固定recovery-v3双普通制品及真实`.d`，不是实现者自增版本权。双pin/source/public-config/attempt/A4无环顺序保留；本卡不构建、不发明SHA。

原V1.55阶段D5的22路径＋特准`test_btc5m_live_events.py`＋recovery模块共24路径只保留历史归属，不重新开放；D5.4已落盘只读，当前本卡仅三文档，后续最小接缝/测试范围见R27.4c/Design D6.5、须主控签收。G3阈值不变，不删断言挤行，触及2401先报具体拆分与scope差异。resumed9 Current14/L1九参数及resumed10 L2正控仅逐候选适用复用；1013账本904/107/2为多轮合并，非独验PASS。同Q1/S漂移、完整_main负控、RR26 E→N/后继及C身份闭包仍须最终候选取证。敏感loader保持FROZEN_NOT_RUN，原legacy `test_m123_rotation_client_explicitly_disables_driver_retries`仍NOT_RUN；其精确必跑义务由D6.5.3同生产消费者逐断言替代，retry命题不豁免、未补齐不能交接；已拒动作不等价重放。

本次只交三文档局部修订，由主控核候选后另派独立静态Gate，原Implement继续blocked，最终Validate不替换、不释放；旧阶段结论不改判。文档修订完成≠实现/独验/账户/生产完成，not-found/403/历史出口及另次启动授权HOLD不变。

### R27.4b 历史阶段：单次测试接缝与普通制品身份最小闭包（2026-12-10）

**授权及现状。** 原Implement comment4888登记Pascal已知情批准的局部delta；只补receipt发布后原stage前的确定性接缝及随之必需的身份闭包，不重建Full。resumed13报告§resumed13（382–419行）记录19 passed/native0：3项完整runtime取消/None/committed/scope及16项同叶既有测试，均仅开发自测；桥接`rr27_l2_python_consumers_probe`本轮NOT_EXECUTED。resumed12 calendar/控制器前提及manual269/native0不重做。receipt之后原stage拒绝/取消仍NOT_COVERED，不把receipt之前raw-wait取消冒作此覆盖。

**唯一未来差量。** `runtime_claims.rs`只在`closed.is_none()`内、原`stage_history`调用前加`cfg(test)`单次hook调用；hook实现及补测全部在既有`runtime_claims/current_takeover/tests.rs`。真实history→Current qualify/同步RECEIPT→settlement→原stage→原guard disarm/后续commit顺序及non-test行为不变；hook不返回伪造错误/成功，不填receipt/P1，不mock资格或用线程竞态。Design D5.4冻结task-local一次消费、锁不跨await、真实stage冲突及暂停后drop的可达构造与非test零行为变化证明方法。

未来源码写范围精确为BOT相对5路径：`src/service/predict_fun/account/runtime_claims.rs`、`src/service/predict_fun/account/runtime_claims/current_takeover/tests.rs`、`tools/predictfun/btc5m_control.py`、`tools/predictfun/local_signer.py`、`tools/predictfun/btc5m_pre_send_exit_recovery.py`；后三者仅必要双pin/有限登记常量；control.LIVE_PATHS仅补既有清单缺失的`src/service/predict_fun/account/runtime_claims/current_takeover.rs`及同目录`current_takeover/tests.rs`两精确身份项，不改selector、public_identity或业务算法。launcher已有同一`_release_selector`及历史argv认证路径，保持只读；其它Python测试/源码、Rust源、Cargo.toml/Cargo.lock/依赖均只读。不累加D5旧24路径、D5.2两测试或D5.3单叶权限；需要第6源码路径则停相关分支并精确报告。

**固定身份、非自动分配。** 尽管调用是`cfg(test)`，`runtime_claims.rs`仍是两普通v2实际`.d`的raw输入，必须按最终字节同源码`--locked --offline`构建reader/live并保留真实`.d`全输入SHA；不能忽略test-only文本、删输入或用lib-test替代。唯一规划五制品路径为原主题`evidence/artifacts/recovery-v3/{btc5m_reconcile,polymarket-toolkits,btc5m_reconcile.d,polymarket-toolkits.d}`及`evidence/artifacts-recovery-v3.json`，完整展开见Design D5.1；本卡不创建/填假SHA。v2/v1/旧manifest/旧`.d`/失败原件不覆盖；任一v3目标已存在或有限键冲突即STOP，不自增v4。冻结顺序唯一为Rust→普通ELF/真实`.d`→manifest→Python双pin/有限项→source identity→公配/attempt/A4；保留无环、严格旧身份及唯一E因果。

**交付/未完。** 本卡仅三文档，HOOK_DOCS_READY_FOR_INDEPENDENT_GATE≠静态Gate通过或动态PASS；fresh独立静态Gate与主控签收后才沿原Implement续接，不自行解锁原Implement/最终Validate。新候选须补晚stage真实拒绝/receipt后取消，并按最终身份复核原RR27及受影响RR26、两端有限release、严格旧正控/拒绝及A4/公配/attempt适用性；旧v2 PASS不外推，已有三取消测试不重写。旧R3两个正控FAIL、run018四参数缺无认证且绑定原run完整声明、敏感loader FROZEN_NOT_RUN及上述精确legacy必需NOT_RUN、最终独立Validate全部保留；L1/L2/来源/写前CAS/dispatch/完整seed不交叉代签。账户NOT_ESTABLISHED，生产NOT_AUTHORIZED/HOLD，20%/K0/预算/期限/锁/majority/CAS、not-found/403/历史出口及另次启动授权不变。

### R27.4c 前一版验收与安全材料合同（2026-12-10；直接续跑差量见页首）

**替代范围与版本记录。** 本V1.63/SPEC V1.64/Design V1.75以V1.62/V1.63/V1.74为本轮基线，仅同步Pascal“同意 请继续”已批M2公开单条断言例外及双ordinary fresh规则实例，不重做原设计；run4539 REVISE/open0/1/0及comment4944保留，新三SHA须由主控绑定原Gate，不自签其裁定。原A/B/C分层、CL1–6及全部历史裁定保留；旧固定历史成功UNPROVEN/本次不支持，通用Current安全覆盖不豁免。原Implement run4537为墙钟超时（dispatcher原始error=`elapsed 4548s > limit 4500s`），不是迭代耗尽；final-source开发子集41PASS/1FAIL（36 Current＋5归档回归通过、M2 None失败），不是一次全套绿/独验。M2原native exit1、child0/launcher1/OUTPUT_INVALID/38events/33discarded均保留；E→N2→N3正链通过但全反控未齐。详细候选绑定/两冲突唯一差量ledger见Design D6.5.4；旧v3只按仍适用输入复用，不能认证新Rust输入。复用t_22f51117→t_33a79384→t_c28bdd07→t_633f0946及原父边，不新建卡/runtime/Activation/额外Gate。

1. M1/CL1分A/B/C：A固定RUN/bytes/release/旧因果绑定的成功路径保UNPROVEN且不列本次支持场景，严格wrapper资格/拒绝谓词不变、不授旧恢复入口可用；B账户/完整历史multiset/现金/Gas/时序等共同段由原wrapper真实调用同一提取实现，再以独立公开raw正反控测该段，不冒称旧wrapper全链；C由原_main→真实E生产/采集/核验→N→直接后继完成当前通用全链，E保持PRE_NATIVE_CONTROL_CHANNEL_EXIT，不改标PRE_SEND_EXIT、不反填C0/造proof。每轮新身份/批准、实测K0、独立B/期限、当前风险与真实LOSS_LATCH、账户/来源、锁/majority/CAS/双读/seed/写前/发送门全部必需，不能塞入A豁免。G0–G7逐原断言到实际consumer/输入/正反控/止点见D6.5.1a；B成功≠C成功≠A通过。ordinary原node仅tmp_path、不依赖frozen/native_main；原双ELF0500副本bytes相等、两真实.d全部BOT输入/Cargo/成员与字节上限、scratch xb create-once/再次bytes相等/原三项输出摘要完整保留。ELF magic/reader0755/reader SHA与manifest版本/原helper读回/max_bytes=1等新增检查另列，不冒原断言。G5逐原HANDOFF的reason/reads/published/CAS尝试与结果/读回/guard_state/证据/attempt/事件顺序核对：fsync及activation-readback已rename发布、前者未读回而后者真实读回已发生；dispatch-evidence在controller前，children/dispatch/controller_calls全0；不使用混淆上述量的四元或全reads2/全零写。G6是纯_qualify_bound两次直接调用、无重算EXTRA/入口计数；G7保原main跨窗拒绝，known_window组件正反控另列。原frozen/117ERROR/独立call FAIL保留，不读敏感原件、不批量skip/PASS、不重放被拒探针。
2. E→N2→N3 及其安全反控仍属核心离线必需。旧 RESTART_APPROVAL_DRIFT 失败与 resumed18 局部通过保留。新候选从合法正常历史产生真正的普通 E，再经原入口、双槽及完整 seed 证明两次续跑；退役事故前驱不再是产生 A4/E 的必经步骤，不能用七个负控代替合法正控。
3. loader原件永久保持本轮FROZEN_NOT_RUN；原legacy node继续NOT_RUN。其retryWrites=False/单client/connect=False/超时/majority断言改由Design D6.5.3定义的真实生产client构造段私有提取＋同消费者测试＋静态接线证明承担；不得fake loader/资格成功，也不得说原node运行。接缝未授权/未实测则该离线命题仍未证、候选不能交接。
4. M2/CL4沿用合法S2＋原DecisionCore两发送A2、D恰4、原writer/seed/ACK/cleanup/唯一完整FINAL及原严格消费者。仅在BOT `src/bot/runtime/live_events.rs`共用同一持仓投影，使末次reconciliation与FINAL严格相等；官方零赔退休须有同账户/market/token、足额库存和原官方确认，原execution/payout的原始零赔份额及支出审计不抹除，未知/外来/未确认/未结清风险不滤掉。`live_accounting.rs`和严格`btc5m_live_events.py`（含FINAL等于末次对账）只读。估值已由可信完整官方结果核清时，accounting允许COMPLETE/NONE且pending_claim_value>0；这不是现金到账：cash_complete=false、takeover_required=true、stop=CASH_PENDING、ended.incomplete_reason=FACT_INCOMPLETE仍必需。仅launcher `_stopped_window_kind`对这一窄组合兼容，原INCOMPLETE/FACT_INCOMPLETE合法分支保留，不为任意COMPLETE或混故障放行。原exit/audit/零reserve/无unresolved/loss/现金/当前风险/双读/发送门、None正控/三原反控及来源绑定反控全部保留；受影响新普通候选/真实.d/manifest与candidate/source union/公配/attempt按D6.5.4重绑，旧v3不覆盖不冒用。当前M2未通过，后续实现及最终独验仍必需，不造缺数/现金/FINAL，不回退开放过期行情场景。唯一已批expected例外仅BOT `tools/predictfun/tests/test_btc5m_launch.py::test_rr27_public_cash_pending_current_entry` 原1716行：四参数None/mixed_reason/forced_cleanup/missing_accounting均先核真实原流、后注入故障，故共用断言精确改为accounting.status=COMPLETE且reason=NONE，不用宽泛or容纳不确定估值；其它expected不改、不删/放宽/skip断言。独立保留/新增旧合法INCOMPLETE/FACT_INCOMPLETE分支回归，不修改历史run018四case/旧结果。S有序seed前缀、完整D恰4、两个sign和POST独立账册、三原反控及所有现金/pending/ended/审计/双exit/无signal/无forced_cleanup/风险断言全部保留。两旧v3真实.d均含live_events.rs，双ordinary实际均受本轮Rust投影影响，分别在最终源码fresh locked/offline真实构建并保真实.d，沿原recovery-m2-v1/create-new manifest/source union/公配/attempt/seed/A4闭包重绑；不得复用旧reader冒新候选，不覆盖v3、不填未构建SHA。
5. A/B/C离线核心、来源、写前及完整seed必须齐；旧manual269/公配/attempt等逐项按候选、输入、依赖、运行条件核适用性，只补受影响差量。最终独立Validate须在reviewer本人scratch构建必要test binary并执行最终候选原消费者/反例，不能由开发日志代签。
6. 分别交付“本次离线工程候选验收”“未证历史发布/回放兼容能力”“真实生产资格”。文档阶段只交分层候选待原Gate/主控；任何必需consumer/输入/绑定未定义仍阻Gate，不用WITH_OPEN_DECISIONS放行。Gate通过及主控签收精确未来范围后才续原Implement；核心CL1–5全部实际完成后才交独立Validate，最终fresh通过才称离线工程验收。A及旧R3/018精确历史成功仍逐能力UNPROVEN/本次不支持，不泛免通用核心；现实生产继续NOT_ESTABLISHED/NOT_AUTHORIZED/HOLD。本轮Docs完成仅交新三SHA；原Gate保持blocked，待主控核对本轮文件后单独绑定/解锁，原Implement待Gate，最终Validate待原实现及全部既有父边，不由文档自检放行。

20%/启动实测K0、旧风险/损失、预算/期限、账户/来源、锁/majority/CAS、双读/seed及发送门均不变。not-found权威、事故现实终态、403 jurisdiction/历史出口与Pascal另次启动批准独立未闭；离线fixture不产生现实许可。

<a id="r27-limited-decisions-2026-12-11"></a>
### R27.4d 两项限域决定：v6 同 ELF 双 manifest 唯一选择与离线 Unknown 注入（2026-12-11）

来源为原 Implement t_c28bdd07 comment4993/4996 的真实阻塞与 Pascal 同日两项明确批准。[SPEC R27.4d](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r27-v6pair-manifest-and-unknown-injection) 保留原判定，[Design 双manifest选择与注入叶](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md#r27-dual-manifest-and-unknown-injection) 仅为当时的实现顺序与写范围，不叠加至 R27.4f。既有到期必停、直接续跑、身份/锁/CAS、双读/seed/发送门及全部历史结果不变；工程 INCOMPLETE_NOT_FOR_RELEASE、账户 NOT_ESTABLISHED、生产 NOT_AUTHORIZED / HOLD。

1. **v6/v6b 原组（历史范围，仍作回归）。** `controlled.rs` cfg(test) 三行改变两 ordinary 真实 `.d` 的 raw 输入而 ELF 不变（live `44d077d714afe171a2b55890eec021019ee8b9a3de853560d8ab15aaea919d97`、reader `c3f46d6f2bd522e436e4187aaeb27b50a4ac034d4a1fbd395e785d29898564f5`）。该组仍恰两份只读 manifest，按双目标实测 `.d` 路径集与原始 SHA/Cargo 唯一选择。原组不得追加第三项；跨组仅按 R27.4f 接纳一个预固定 v6c。零/多匹配、缺输入、单目标、漂移、混搭及未知组拒；ELF/path/mode/nlink/producer/因果/child argv/严格 A3/A4 保留。不按调用者、历史自称或目录扫描选取；默认 `control.LIVE_*` 与 `local_signer.RECONCILE_*` 不改；D5.4 同键冲突 STOP 对其它情形继续有效。
2. **仅离线测试叶的真实 Unknown 注入。** 公开 fixture 原运输只允许原成功 POST，无法经原 adapter 产生未知订单的完整计划到期否决证据。现仅授权离线测试 `PublicCashTransport::rest` 与同测试叶必要装配：在指定 case 一次真实委派 synthetic POST 成功后丢弃回应并返回 Err，由原 adapter 形成 `Submission::Unknown`，再经真实到期与完整 finish 检查不得成为正常前驱（不产生 `NORMAL_COMPLETE`，严格判定维持接管/未闭合）。禁止手填 Unknown、改生产 transport、联网或扩授权范围；原 fault 行为、既有真实结果与 HOLD 保留。该注入叶不属两 ordinary 真实 `.d` 输入（实现时须实测复核），不触发普通制品重建或新 manifest。

<a id="r26-reusable-restart"></a>
## R26：原入口有界、可复用的显式新轮启动（2026-12-08）

下述人工 /3 无需 N/E 的权限是 R26 当时的合同，不适用于当前 R27；旧批准和旧验收不迁移。

### R26.1 目标、来源与优先级

用户目标是今后经原入口人工批准新轮不再逐run改源码，且0942同形历史缺证/旧路径不能单独堵住这一能力。来源为[最新收敛评估§0](../../../data/reports/2026-12-08-btc5m-incident-takeover-assessment/report.md)及Pascal已明确批准的研发方向；该报告后文第三类事故leaf/凭证和8–14小时只是历史候选。[SPEC R26](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r26-reusable-restart)为可执行合同，Design V1.59已承接原最小接线，run4489已在其候选范围离线验收；旧R27由T2 Design V1.60承接并因B-PROJECTION-01阻塞；原T1.x RFC V1.52/SPEC V1.53已修订最小B绑定合同并完成仅文档独审与主控签收；修前Design V1.63承接并同步获批L1/L2边界，由run4500静态核准。当前RFC V1.63/SPEC V1.64/Design V1.75承R27.4c分层及已批M2差量同步：A固定历史成功不支持且UNPROVEN，B共用安全段/C当前原入口完整链和M2完整构造分别验；已落盘v3身份闭包只读，待fresh独立静态Gate与主控签收后续原Implement，不以旧Gate或作者自检放行。显式`startup_equity_percent_v1`且严格`btc5m-manual-restart/3`的人工新轮不再以旧审计完整、完整child argv/退出捕获、旧路径符合新规范或N/E为统一前置；本节同时取代下文旧固定`1d6a`/`4d0577`及“仅一次另批后继”限制。未选择的旧严格`/2`及legacy不附带放宽，也不能在人工校验失败后降级。

严格历史证明仍只承认N（正常完成）/E（严格交易前早退），但它不再是人工/3新轮的统一入口闸门。人工新轮以既有有来源、有效、绑定该尝试的有限确认和当次机器安全事实合取准入，证明强度与N/E不同；不新增第三类事故资格、事故凭证或通用恢复平台。历史缺证本身与具体当前Unknown分开：机器反证/账差/未决发送、真实LOSS_LATCH及其他保护硬停仍拒绝；每次新身份/批准、账户锁/持久化屏障、双读/seed均保持。研发批准、工程PASS、当次账户准入、实际启动是不同结论，不自动重试、清闩或派发交易。

### R26.2 已核事实、既有基线与真正缺口

只读基线ROOT HEAD=`8d43df86426412f5c255e7f5efc2e5c40f2855a6`、BOT HEAD=`618b99d74540dc2f4f219eb58137d055c4f8d701`；共享树既有dirty不是本卡新增。事故来源为`data/reports/2026-12-08-btc5m-approved-supervised-start-0942/report.md`及同目录`recovery-assessment.md`。0942已发布activation/轮换guard，child随后`CONTROLLED_MODE: LIVE_CONTEXT_PATH` exit1；事故时Python允许自定义evidence-root而Rust固定要求`<PROJECT_ROOT>/data/reports/{date}-btc5m-controlled-paper/evidence/{run_id}/live-context.json`（PROJECT_ROOT是主项目根，不是BOT），新轮路径写前纠偏现已属run4479离线基线。保存终态仍为`PROCESS_FAILED / AUDIT_UNAVAILABLE`，audit/cash/execution=false、takeover_required=true；0事件不能推出零交易、完整账务或零盈亏。历史禁网原消费者返回`HISTORY_IDENTITY`，17:34预检还因旧路径首拒；均非本卡账户观察。保存guard只是快照，当前实际guard/账户未重新读取。

上轮R26定向源码事实（历史行号，非当前待办）：原`btc5m_launch.py:1921–1926`将S3=/3强制接N/E，原attempt及激活前复核亦耦合资格。该三接缝及后继消费者解耦已属run4489候选离线基线；当前`_read_predecessor_protection`及`_recheck_manual_inputs`保留共同独立保护，不重建解耦功能。`_current_history_record`继续沿A3/Q1、首读、dispatch、旧guard/activation摘要验证直接前驱Current record，后继不递归索取祖先N/E。本轮真正差量仅见R27。

`btc5m_startup_equity.py::_scope`已对S3=/3、A3=/3接受动态旧身份；Rust `manual_restart_1d6a/current_takeover.rs::bind/matches_predecessor`已绑定动态五元组，`percent.rs`严格路由Current与旧证明。`runtime_claims.rs::read_runtime_account_observation`及其`current_takeover::qualify`、`startup_history.rs::reconcile_account_history`保留真实账户各腿、完整分页、声明/终态/份额和Q1核验；这不是只看函数名的Python-only结论。既有动态身份、新轮路径与R26最小接线已存在，原Design的planned仅为当时状态；run4489原候选验收不覆盖R27，也不证明232827当前账户终态。新轮native规范路径终检、原controller及`for_native`不放宽。

容量（完整声明派生边界）、RPC脱敏、亏损率/B/模式/时长参数化是已验收基线，不列待实现；共享启动判定当前已有源码，受影响部分只定向接线/回归，不重写。真实RPC固定块可用性等原独立阻塞仍在其授权范围内另验，不因本次离线重启合同自动解决。

### R26.3 严格历史证明与人工新轮分域

- N/E是严格历史证明域，不是人工/3通用前置。正常完成N沿原完整审计回放、终态、空占用及无保护停机规则；不是任意child exit0或有ended即可取得N。
- 早退只在绑定原run/二进制/配置/activation/完整进程退出与原始输出后，依据该候选真实调用顺序证明拒绝发生在任何交易逻辑/发送可达之前；任意stderr加0 events不是证明。本轮唯一受支持因果族冻结为`CONTROL_CHANNEL_BEFORE_NATIVE_CONTEXT_READ`（资格投影`PRE_NATIVE_CONTROL_CHANNEL_EXIT`）：原producer给定完整正确argv、canonical manifest及真实stdin PIPE，native路径检查已通过，但其进程环境的`/proc/self/fd/0`不可访问时，`require_control_pipe`的metadata失败仍直接终止。该环境事实不是路径值错误，不以关闭写前门制造正例；只接受同release受核源码/普通ELF/真实collector所得固定输出与原生退出，精确字段及证据界限见SPEC R26.3 / Design D4。缺procfs仅用于证明此分支可达，不新增生产环境自动修复。原`LIVE_CONTEXT_PATH`不再是R26合格E族，旧事故因果与失败事实保留。
- 0942在严格历史证明域仍为`EVIDENCE_INSUFFICIENT / HISTORY_REQUIRES_TAKEOVER`，其LIVE_CONTEXT_PATH不属于E，三complete=false/PnL未知不改。人工/3则不因这些历史缺口单独拒绝，不补N/E、退出回执、旧seed或零损益，不移/复制旧证据求绿；当前账户能否准入须另核，仍NOT_ESTABLISHED。
- 原 R26 人工只有限承担资金归属与已知入口不并发；当前现金/Gas、完整挂单/持仓/必要分页、声明和已知未决/在途义务沿机器核验，不新增全局无隐藏writer证明或全链重扫。缺旧退出捕获不能自动等同当前并发，但具体仍活跃入口/未知发送不能由人工布尔值覆盖。R28 另须确证退出，人工增量仅见 R28.1。
- `ARMED`是原账户互斥记录，诊断报告HOLD是结论，历史takeover_required是旧审计状态，真实LOSS_LATCH/其他硬停是保护事实，分别判定；前面三者不能仅凭标签判成亏损锁存或用来单独否决人工新轮，真实保护则不得清除或绕过。人工材料中的old_loss_latched=false/other_hard_stop=false不能压过具体机器反证。
- 共同安全材料必须在锁内首检及激活前再次完整核验：同账户/chain/deployment、真实直接前驱五元组、旧activation、声明、有限确认/批准时效、来源字节/hash/原资源界限及屏障读回；与可选N/E对象是否存在无关。attempt/verified SHA/FINAL/历史Current解码须同源，不能以空资格、伪造N/E或祖先递归作为兼容办法。
- 每次接管绑定当下真实guard/activation所指直接前驱与新候选；已用、过期、错账户、错身份、错候选、错前驱的批准拒绝。原锁、CAS及单账户屏障保留，任何竞争/写结果不明STOP，不重试续窗。
- 新轮K0是原新鲜首读现金，经第二独立读/seed精确复核才生效；B独立、当前2000bps，R的整数截断、资金双门及运行期核对沿R25。它是累计净损益的sticky停新增触线，不保证最终损失20%硬封顶；不重取基准、自动授额或填旧U=0，不以新身份抹除真实LOSS_LATCH/保护停机。

### R26.4 写前路径、稳定用法与验收边界

四层唯一合同为：`PROJECT_ROOT=/home/pascal/workspace/yquant-investment`；`report_root=<PROJECT_ROOT>/data/reports/{date}-btc5m-controlled-paper`；CLI `evidence_root=<report_root>/evidence`；`context=<evidence_root>/{run_id}/live-context.json`。BOT仅是`<PROJECT_ROOT>/skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits`代码目录，不能把BOT相对源码路径当运行证据根。`--evidence-root`省略或显式等价输入均指第三层（含`/evidence`），不是report_root；安全解析后只接受同一规范位置并向下游传规范绝对路径，拒绝其它位置及原规则禁止的符号链接，不迁移/复制历史证据。

`date`只取同次最终冻结`started_at`的Asia/Shanghai（UTC+08:00）日期，不取launcher入口日历或controller交接时钟。入口到冻结、冻结到交接跨日均不能偷换日期，也不得挪动started_at/延长deadline凑路径。原入口须在activation发布、guard轮换/CAS和attempt预留等任何业务durable写前，核对实际controller调用的evidence_root与native child `--controlled-live-manifest`值、context的run/start/deadline/deployment绑定同源；已知非法形状在首个可判定点拒绝，不为已知非法值先取账户读/启动child。T未冻结时先作可判定检查，冻结后在上述写前终核日期和实际路径。路径拒绝须非零、activation/guard/attempt及既有证据不变、controller派发和交易child/交易调用为0。控制器/native固定路径终检、原子创建/不覆盖及符号链接安全保持，不改Rust检查器接纳任意root；精确层级、真实接线及跨日静态示例见SPEC R26.2。

上述新轮写前合同不追溯要求旧0942运行根合规；旧路径错误可被只读引用，不能单独拒绝人工/3。操作者仍用原公开意图/候选、逐轮新身份与明确批准/完整声明，经原入口双读及FINAL物化，不另设scratch主入口或逐run修补。同一实现须支持人工A→B，再在B正常结束后原入口B→C；每次新批准/attempt/K0，C只认直接B，不向祖先0942追讨N/E。旧批准、已用attempt、祖先替代、并发、当前机器反证与真硬停拒绝。输出分别报告工程PASS、当次账户准入、实际启动；最小消费者及反例见SPEC RR26-01..14。

**验收底线：** run4479只证明旧N/E离线范围已实现；0942同形缺审计/缺child退出捕获/旧路径的合成前驱，在有限确认及机器事实合格时经原入口、实际Python/Rust消费者到seed，是R26原验收要求，run4489仅在其候选范围签收。不mock资格、不改真实0942原件，不把离线数据称当次账户。若仍只因同一历史门拒绝即R26目标未闭合；N/E严格正反控按受影响范围复用，旧run4470 REVISE等历史不改判。Design V1.59及旧验收不覆盖R27；本次新增差量NOT_RUN，无停后账户核查或启动结果。

### R26.5 契约变更ledger与最小交付

| 处置 | 契约与来源 | 本次边界 / 可证伪条款 |
|---|---|---|
| 沿用、已实现离线 | R25.3c有限接管及既有S3/F2/A3/Q1、容量、参数化、共享启动判定；run4479旧R26独验 | 不重建机器资金核验、动态身份、路径/发送门；受影响消费者回归，不能把旧PASS授给新政策 |
| 解除人工统一前置 | 最新评估§0及Pascal批准；旧RFC V1.46 R26.1/.3和SPEC V1.47 R26.3/.6的所有/3必须Q+N/E | 人工/3不强索旧完整审计、child argv/退出捕获、旧规范路径或N/E；RR26-13正控不得仍仅因历史门拒绝 |
| 严格保留历史证明 | 原N/E、CONTROL_CHANNEL唯一E族及其真实producer/collector/普通ELF/有限回执 | 0942不补为N/E，旧三complete=false/PnL未知、原FAIL/NO-GO不改；RR26-03/07回归 |
| 仍保留共同安全与身份 | R25 Current三槽、原账户锁/guard/activation/create-once/CAS；本次要求C | 安全首检与激活前复核不依赖资格字段；当前Unknown/硬停/并发仍拒绝；RR26-05/06/08..11/14 |
| 仍保留新轮路径与风险 | R26.2写前四层/最终T/真实argv及R25资金/期限 | 不追溯改旧证据；新轮K0/R/B/2000bps、有限期限/值守、运行期发送门保持；RR26-01/11/12 |
| 替代范围与验收 | R26原可复用目标及本次要求E/F | 人工A→B、B正常后B→C，每轮另批且只认直接前驱；RR26-04/13/14。旧固定run/单次后继、旧7+7/4/行数及工量不作为本次最低投入 |

**R26历史最小差量（已在run4489候选离线签收）：** 现有launcher已解除人工/3与N/E强耦合并保留独立共同复核，同步attempt/verified摘要及后继Current历史解码；原权益、control身份和Rust消费者按当时受影响范围核验。Design V1.59原闭包与旧5文件初估、7生产+7测试+4制品及行数/8–14小时均非R27新allowlist或工量下限；本次最小候选只见SPEC R27.6，不据旧planned重建、不削安全，也不给无源码依据的新工时承诺。

**非目标：** 第三类事故资格模块/事故凭证、新服务/自动重试或自动修复、registry/新DB/schema、新CLI平台/旁路入口、已验容量/脱敏/参数化重做、旧付款普查/全链重扫/隐藏writer全集证明、清闩/续窗/自动授额。新轮仍受规范路径和原native检查；历史缺证不变成当前机器事实的豁免。不开账户访问、生产配置或交易授权。

**交接：** T1 t_7fc0d9be/run4480历史放行及T2 t_492c3e40复用；t_4c79fba6/run4482裁定REVISE，R26-MANUAL-GATE-01由t_d48add72的Design V1.59补既有保护读取闭包，本RFC仅来源/阶段同步，不改T1业务语义。三层当前版本一致，待新的独立Gate；不把本卡done或旧run4479 PASS当新Gate，不创建Implement。后续实现、独立Validate与真实账户准入分别取证。

<a id="startup-equity-percent-r25"></a>
## R25：启动实测资金百分比止损及值守期限配置化（2026-12-03）

> 历史与现行复用边界：本节资金/期限/严格解析继续复用；人工/3按R26解除统一N/E历史前置及固定旧run/单次后继范围，仍逐轮批准和核当前事实。下文当时待建状态是历史，不据此重建已验能力或改变旧验收。

**原T1版本与源码基线补充（历史来源，不代表run4379）：** 本节基于已验合法基线的开工字节快照（RFC V1.32 / SPEC V1.33 / Design V1.45，全部在开工时已 dirty，不把 HEAD 累计 diff 归本轮）；ROOT HEAD `810d27a264456a55826769e609575609d5b3677e`，BOT main `e27dd72d116bfc1d7bc3c424025773ebbcdf2d42`。作者为本 run 的 YQuant Principal；本 run 实际模型 provenance 见本次 Kanban 交接（主模型 `gpt-6.1-sol`/`openai-codex` 发生传输中断后经 `zai/glm-5.3-flash` 429 失败转 `deepseek-flash`/`deepseek`），不以任务 override 名义冒充整 run 签名。

### R25.1 决策、来源与有限取代

本节及 R25.3c 的原机器终态要求和人工范围适用于原路径；仅 R28 的 H/A 改按整批封存与当轮有限承接。历史 UNKNOWN 仍留档，不等于发现当次未决；一旦有当前未决、冲突或硬停仍拒绝。R25 的资金算法、旧款不重计及运行期整批拒绝继续适用。

目标是最小恢复既有 BTC5m：对一次明确批准的新风险窗口，以同账户/链/资产在启动过程中新鲜、完整、空仓空挂单且旧占用核清的实测现金 K0 为损益基准；新轮累计净亏损达到 K0 的批准比例即停止新增风险。比例、值守模式及期限在启动前配置并冻结，默认不热改、不续期、不自动重启。用户本次请求比例为20%；有人值守21600秒/6h只是本轮 DRAFT，不是已签启动许可。

原R25来源为Pascal在t_04a20f7d/t_dbf0157b的指示：启动实测K0/2000bps/可配值守期限，并批准取消逐笔旧付款完整proof启动前置。不重选政策。显式新政策取代R24旧L−U、固定B校验及先填K/U顺序，并按R25.3c取代旧付款三读绑定；原固定目标/单次后继仅为历史范围，现人工/3可按R26逐轮另批，不再统一要求N/E。B仍独立，不授权自动提高预算；R23全链/检查点/权限全集不恢复。legacy/普通runtime及严格证明功能不附带放宽。

[R24 独立验收 run4370](../../../data/reports/2026-12-03-btc5m-manual-restart/prelaunch-validation.md)原结论保持：offline candidate PASS/0 open；旧 U=9.9805 USDT 上界 EVIDENCE_INSUFFICIENT，原继承路线生产 NO-GO。已知6.9382 USDT扣款不是全部旧风险上界，精确6.93不能封顶该扣款；旧 probe 输入的人为 U/安全断言及 reader exit0不是新模式原入口双读证据。本次不继续补旧 U，也不把历史失败改判通过。

**风险授权改变的是窗口和有限准入信任，不是历史事实。** 旧账/亏损/FAIL保留，新R不声称与旧窗共用原20 USDT。旧U不参与新R，也不填0。当前未知旧单、在途提交、未核必要终态、可兑付/待结算风险、未知占用、资金归属歧义、实际loss latch及其他硬停仍拒绝。R25原解除已结束13笔完整付款区块重放前置，R26再解除人工/3统一N/E历史前置；两者均不豁免具体当前反证。不能把claimed当现金到账，也不能把不明资金义务藏进K0；人工确认不能覆盖机器反证。

### R25.2 资金、亏损与停止含义

- K0 是**当次原双读中的首读实测值**，在第二独立读及原 controller seed 精确复核后才成为获准启动基准。三处同账户/链/有效资产路由、有序声明、完整业务事实必须一致；现金差±1 atom、未知或输入漂移即拒绝。不得硬编码87、用旧87.6445快照、以净差/派彩反推或自由配置 K0。启动前已到账旧 claim 留在 K0，不计新窗收益。
- 比例采用 `controlled_run.max_loss_bps` 整数基点，合法1–10000（含端点，即0.01%–100%），本次2000=20%；需与 `loss_policy="startup_equity_percent_v1"` 成对显式声明。配置范围不是任意额度生产授权，每次仍需对应批准。USDT为18位 collateral atoms；R按已有微USDT精度 `q=10^12 atoms` 向下：`R=q*floor(K0*bps/(10000*q))`，checked整数算术，无二进制浮点配平。
- B 是独立的交易预算，不是 K0 或止损阈值。默认继续 `66872000000000000002 atoms`，不能随 K0 自动变为87或全现金。要求 `0<B≤K0`、`0<R≤K0`，R还须在已有公开金额可表达范围；**不要求 R≤B，也不取 min(R,B)、min(R,20 USDT)**。B限制可使用资金，R限制本轮净亏损；其他既有单笔/逐市场/总敞口/策略值及更早硬停保持。B的变更须明确批准，缺参不从账户补出。
- 新轮净损益P复用原Broker实际净现金/库存、已建模费用、fresh mark/官方结果与精确claim核销：`P=本轮已确认收入−本轮实际净支出+本轮剩余库存可核价值`，不是亏损单相加、逐单额度或高水位回撤。原预算账`cash_B=B−支出+收入`、`net_pnl=cash_B+value−B`保持；完整有效账户满足`cash_account=K0−D+I`、`P=账户权益−K0`。运行期不新增外部流X记账通道；不满足原精确等式即停止新增并人工核对，不能先记成功收益再减去旧款。SPEC R25.3给唯一映射。
- 当完整有效账务满足 `P≤−R`（等号即触发）时，沿原 sticky LOSS_LATCH 与发送门禁止新风险。已有 latch不因利润反弹、改配置或新窗口请求自动清除。mark失效/事实未知仍沿原拒绝/降级/停止，不当零、不制造触线。停止新增≠保证最终损失不越限，也≠已自动撤单、平仓、redeem或到账。
- 已有现金费及净份额费通过账务计入，不重扣；未建模的Gas/外部成本不编造USDT估值，Gas仍走原BNB预算/余额独立保护。本政策不是包括全部外部成本的经济收益承诺；无法解释的现金/资金归属变化继续拒绝，不靠排除成本掩盖账差。

静态算例（不是生产余额）：`K0=87644512986227323800 atoms`，`bps=2000`；精确乘积为 `17528902597245464760 atoms`，向下得 `R=17528902000000000000 atoms=17.528902 USDT`，不是四舍五入。等号停止；低1 atom只是不触此损失门，仍须所有其他准入通过。

### R25.3 单一配置权威、读取及冻结顺序

最小新增输入只有政策选择与整数亏损率；`controlled_run.{budget_usdt,operations_mode,duration_seconds}`沿已有字段。supervised为 `1..21600` 整数秒，unattended为 `1..86400`；不用72h、不增加自动续期或值守平台。公配为唯一意图权威，显式 argv 若存在必须一致；activation、controller/native options、started/deadline读回须绑定同一最终配置及窗口。不能由CLI默认unattended覆盖配置supervised，缺mode/duration或冲突在任何交易/activation/CAS前拒绝。

百分比路径的 `strategies.limits.max_loss_usd` 不再是可自由调整的第二输入：首读前意图不含此键；K0取得后只生成等于 R 的派生数值，最终严格公配、原 RunParameters.loss、public_config_identity.max_loss_usd及审计读回均须相等，差1 atom拒绝，不择宽松值。无百分比字段的旧公配保持绝对金额旧路径，不自动授予20%新额度；部分新字段、版本不支持或目标缺批准均拒绝，不降级legacy。旧历史可读不意味着旧批准可重放为R25批准。

**原两槽、一个最终批准，不加第三次 native reconcile。** 在未来已获准的同一次原账户锁内，先固定候选/旧guard·activation/声明/新ID、B/bps/mode/duration及操作者对当前已知入口/硬停/占用的核对，形成有限的一次性政策意图。首个原 native 只读以该意图采集、核清原全部当前事实，输出实测 K0及完整证据；尚不具有“已批准K”或可交易资格，不能为满足旧现金公式/旧U公式预填快照或放行exit4。随后才从首读派生 R，按已批准的算法在原受控目录物化唯一最终公配和一次性批准，冻结证据及K0/R/版本/B/mode/duration/时间；第二个原 native 独立读取严格核同一数值与业务事实。通过后才沿原preflight→activation发布读回→guard CAS→至多一次controller交接；原seed启动读再核同一K0并开账。没有额外授权token、占位批准轮转、第二manifest或第三reconcile。

首读对当前事实及必要有限历史的核清不等于最终批准成立；“K0等于批准值”比较仍在第二读及seed执行。首读须核必要订单归属/终态、当前可兑付或未结算风险、空仓空挂单、身份/路由/来源及人工接管确认，不能仅凭余额等式置explained=true。完整性按R25.3c的新信任边界解释，不再要求已结束13笔付款archive。原时限/新鲜度不放宽，首读失败不做次读；未知即STOP，不重取K0/换ID/重放。物化不产生人类授权，真实执行另批。

**历史冷付款准入（t_025181c7/run4379，本轮已被R25.3c取代）。** 以下两段只保留旧严格证明路径的来源与强度，不再作为本轮启动条件。执行该证明功能时，正兑付仍需原native官方结果、净量、redemption/销毁/USDT腿及左右真实历史余额；应付额、零余额、burn、path/SHA或人工签认均不代付款。零兑付不伪造付款或将零余额称burn。

证据在原安全事实输入、首槽stdin和唯一最终v2批准内显式承载；原两独立冷槽及原seed各自重验同一集合，旧到账只作启动资格、留在K0，不进新I。读取仅指定付款块的 `(b−1,b]`，不从旧块扫到当前、不切96块无限扩张；集合/累计条数、字节、RPC/块/收据/日志/时间的硬上限及unknown拒绝以SPEC R25.2a为唯一数值合同。此项新增历史读取不改变运行期当轮核验，不增加第三reconcile或刷新旧历史；启动成功后沿原历史基线复用政策。真实locator缺失、超限、档案状态不可读、unsupported route或未到账一律拒绝，未来生产输入未知不妨碍本次离线设计完成。

<a id="r25-batch-redemption"></a>
### R25.3a 批量代理兑付：唯一归属而非整笔单例（2026-12-04）

**历史阶段及保留功能。** 本节T1/R2取证、RED、“剩余6/待实现/待Gate”均为历史时点。当前direct/helper及四pin已独立落地；本节严格证明语义继续保留，但三读全旧付款启动前置已由R25.3c取代。以下旧实施/验收要求不是本轮待办，不重复开工。

**来源与有限取代。** Pascal确认先修已找到的真实收据，再补其余定位；本T1仅离线复现/规格。冻结ROOT main `df72cdc0af2f1b852d4410353b382dc8747546bb`、BOT main `99bc3f18f59cb269f90ff383a4a38ab560f170bc`。`t_e3ea5a7f/run4393`是当时本地落地PASS，不是生产GO；新增反例不改写该历史结论。已落地K0/bps/B、原两槽+seed、有限历史集合/schema、累计请求/块/收据/日志/字节/时间预算全部复用，不重做系统。

[真实收据审查索引](../../../data/reports/2026-12-04-btc5m-r25-payment-locators/evidence/receipt-local-review.json) SHA-256 `49640eae7b8b444effb5beb3ea4651f75804173e59e291fda37211df6ebca018`；[locator-index](../../../data/reports/2026-12-04-btc5m-r25-payment-locators/evidence/locator-index.json) SHA-256 `7633c89f5e097573d51faef801cdc8e4b0b0af31f049602ce5d77bcae3dd734a`。13条claims中仅7条已有定位，非13条到账证明。完整raw、pointer与SHA见SPEC R25.2b，缺的6条本卡不搜索/补造。

**已复现的真实缺口。** 原private `account/runtime_claims.rs::redemption_leg`（606–657，源SHA-256 `b3087b4800b35e3dd378a37193e3842e4275dd97248b14dedf8c1c651aa9e929`）把整个receipt的sent/burn/paid/funded要求各一条；7份完整receipt实际为1/(22..27)/30/1。当前profile scratch逐字抽取原函数、ABI、数据类型和解析器，使用原Cargo.toml/lock，bwrap禁网、独立target、locked/offline，7个Rust测试均返回`Conflict("REDEMPTION_LEGS")`，native exit101、0 passed/7 failed；这是原函数级RED，不是完整`prove_cash`、真实账户准入或候选GREEN。[原生命令及边界](../../../data/reports/2026-12-04-btc5m-r25-batch-redemption/evidence/t1-4394/native-command.json)、[原始输出](../../../data/reports/2026-12-04-btc5m-r25-batch-redemption/evidence/t1-4394/native-output.log)及[输入/逐字抽取manifest](../../../data/reports/2026-12-04-btc5m-r25-batch-redemption/evidence/t1-4394/input-manifest.json)保留，不把初次linker setup失败当RED。

**冻结行为。** 只为R25未commit冷启动的有限付款集合修正归属判定：完整receipt上保留全部用户、condition、token、route及竞争腿，目标五腿先按官方condition/有序token对/份额/结果和真实合约绑定形成候选，再在完整竞争约束下证明目标归属唯一、资产/数量/现金守恒、每个事件身份至多核销一次。不是将长度条件改为非空、按相邻/等额挑腿或先过滤他人。日志数组位置不是身份；规范logIndex及原tx/block/canonical核验保持。无法证明、同额多解、缺腿/冲突/溢出/重复均拒绝；原owner逐腿现金核对及左右真实余额不得省。完整方法要求与正负矩阵以SPEC R25.2b为准，算法落点和可证明性论证交独立Design。

**T1可证明边界（历史，后续补证见下段）。** 7份raw各有局部等额五腿，整笔route USDT与目标token净额为0；同receipt仍有重复金额和不含owner的burn/CTF付款/redemption事件。这些观察只证明存在候选，不等于已证明全局唯一归属。Design必须交目标在所有合法竞争解释中的唯一性证据及native验证计划；若receipt字段不足，逐条标为不可证明，列最少缺少的调用/事件绑定证据，不能强制7条全绿或用人工签认替代。其余6条缺locator及当前账户/生产准入仍是明确未完成项，不是可放宽的资金门。

**R2真实合约语义补证与有限取代（t_11c5250f/run4396）。** Pascal明确允许先核真实合约语义；主控一次性公共取证26请求/1753346字节已结束，本卡禁网独立复验本地原件。chain56的helper `0xfca64d34859b120c36426d41f941e708ea47cbec`与direct CTF的Sourcify全源码/重编译runtime（helper应用25处immutable）逐字匹配7个付款历史块代码，全部metadata源hash吻合；不是本机运行solc。[来源请求账](../../../data/reports/2026-12-04-btc5m-r25-batch-redemption/evidence/contract-semantics/requests.jsonl)及[本轮独立复核](../../../data/reports/2026-12-04-btc5m-r25-batch-redemption/evidence/t2-r2-4396/audit.json)只作为语义证据，不冒充Rust GREEN。

helper的`CTFAutoRedemptionHelper__PayoutRedemption`显式绑定原owner、flags、condition/indexSet、转入数量和逐condition payout；已核源码串行处理请求，按本次redeem前后collateral余额差计payout，再把该请求totalPayout付给owner，最后发此事件。故允许以**经代码绑定的终结事件和完整请求段语法**证明经济归属，不要求追踪可互换资产原子的标签。仍须五腿、owner事件、完整竞争、唯一投影、不可复用及原owner现金/census/余额检查全部成立；裸邻接、等额和净额0仍不充分。上一轮自由储备反模型不再是此真实语义下另一种经济归属，R1 BLOCK及旧证据不改判。7份目标均具此owner事件且各有完整六腿的可行路径；是否完整native通过由Implement及独立Validate实际验证。

最小生产读取差量仅未来获准执行时，在原未commit冷proof内对指定付款历史块读helper/CTF的`eth_getCode`并核固定runtime；最多每目标交易2次、每冷消费者32次，**包含而非追加于**原2400请求/32MiB/60s硬预算。无trace、无运行期交易输入读取、无新schema/端点/第三reconcile；不支持语义或代码漂移拒绝。精确闭包与负例见SPEC R25.2c、Design R25.C。该窄条款只取代先前“无新增RPC方法”的这一个cold code核验限制，普通runtime/R16/R22不获新能力。

<a id="r25-direct-ctf"></a>
### R25.3b 标准direct CTF兑付窄补（2026-12-04）

**历史来源及保留功能。** 本节为run4406 direct修复合同及RED记录；后续已独立落地见R25.4，不是当前实施缺口。其严格receipt/cash证明功能保持，以下三冷读同旧付款集合的启动义务仅对历史路径解释，本轮由R25.3c取代。父`t_42906144/run4405`全13定位不是完整cash proof；4694431为标准CTF直付owner：tx `0x534e0123169ef4cb6636d688443d93686debcca1985991c54b7a4f8b6b95a4e4`、块135097932、txIndex85、完整5 logs。不重开B-01/U/整体架构。

**真实RED，不是源码推测。** [run4406命令/范围](../../../data/reports/2026-12-04-btc5m-direct-ctf/evidence/design-4406/native-command.json)、[原生输出](../../../data/reports/2026-12-04-btc5m-direct-ctf/evidence/design-4406/native-output.log)、[逐字抽取manifest](../../../data/reports/2026-12-04-btc5m-direct-ctf/evidence/design-4406/input-manifest.json)：当前正式原`redemption_leg`/ABI/parser/type逐字抽取，完整http-029 `/result`及真实http-030块头；禁网clearenv/private HOME/TMP/独立target，cargo `--locked --offline`，native exit101、0 passed/1 failed，实际`Ok(None)`而非预期`Some((349,1))`。parser active查询仅作明确scaffold，异步cold wrapper未执行；静态已核无helper分支确实调用此函数。不是原全crate/full prove_cash、真实余额/derive或账户准入，D2仍须最终crate同一反例红→绿。

**唯一新增支持形状。** 仅R25 active未commit冷核验，固定chain56/原USDT/标准CTF，真实owner的B=`TransferSingle(operator=owner,from=owner,to=ZERO,token,Q)`、C/F=`USDT Transfer(CTF→owner,P)`、R=`CTF PayoutRedemption(redeemer=owner,USDT,parent=0,condition,[indexSet],P)`，顺序B<C/F<R且每项exact唯一；Q/P来自原历史Final净量/官方Confirmed，indexSet=1或2、token仍独立derive。C/F是一个付款资源同时承担direct收款含义，不复制成两跳，不伪造S/H。真实index为348/349/350，Q=P=1723596491228070176 atoms USDT，期望cashIndex349/indexSet1。

完整receipt仍保留EntryPoint前后日志347/351及所有竞争用户，不以外层tx.to认定CTF redeemer、付款来源或新信任根；不审计/保证账户抽象平台安全。按已核CTF源码276–322的“烧msg.sender当前余额→正额付msg.sender→emit R”有限语法封闭三腿因果及资源容量，不按邻接/金额择腿。重复/错owner、token、condition、indexSet、数量、支付、资产、parent、emitter、缺腿、竞争不封闭或同资源给多个target均拒绝。原完整付款块census/双路收据、owner逐腿现金、other空、allSome/locator exact、真实左右余额、原token派生及canonical后验全部合取，不以三腿代全证明。

**code与范围闭合。** direct必须在付款历史块只读一次固定CTF code并核原CTF runtime SHA `2616346bc0ddba69ac455ba7b2e404b659e1022b3309ea471bcf777efea09ba1`；不读helper/EntryPoint/钱包code，不新增HTTP/trace/calldata/端点或schema。仍在原每tx≤2、scope≤16个code核验tx/≤32 code请求以及2400请求/32MiB/60s内计费，direct每tx1次，helper原2次；失败不退款、inactive禁该方法。普通runtime/R16/R22的原`redemption_leg`和旧cold singleton不变，新direct失败不能降级旧函数，unknown代理不因此获能力；mixed helper/direct目标不扩支持，相关冲突安全拒绝。精确调用闭包/allowlist/G3及DCT25矩阵以SPEC R25.2d、Design R25.D为准。

**run4406历史阶段结论：** 当时设计open=0仅说明可实现/可证伪，新6原生GREEN/13完整cash proof为NOT_RUN；只交三文档和指定离线证据，D2/D3沿既有HOLD。当前direct/helper及四pin已独立本地PASS见R25.4，但13完整cash proof、当次账户核清/启动资格不能由本地成果推出；生产保持HOLD。

<a id="r25-current-terminal-takeover"></a>
### R25.3c 当次资金终态与有限人工接管（2026-12-04，本轮优先）

**明确取代项。** 本轮不再以13笔已结束历史付款的完整区块/双路收据/archive余额/code证明为启动硬前置；R25.3的旧集合三读、SPEC R25.2a的旧集合必填/付款facts SHA/三次重验、R25.2d第6项及其验收中“无旧完整proof即拒绝”均被有限取代。不得用空entries、伪造paid、沿旧v2强填摘要、删除全部对账或强设explained=true伪装兼容。证明器本身及legacy/普通runtime/helper/direct严格性不变，旧失败不变PASS。

**准入信任。** 机器沿原首读、第二独立reconcile、seed核同账户/链/资产/部署、实际现金/Gas、完整当次挂单/持仓及必要分页、已知订单归属/终态、未决/在途提交、当前可兑付/待结算资产和不明占用。操作者另以有来源、当前有效、绑定本尝试的人工接管确认承担资金归属和已知入口不并发的有限信任责任；不得编造真实签认或以程序默认安全。两类事实分别标注，机器Unknown/冲突、当前风险不清、真实latch或其他硬停仍拒绝。没有证明停机期间全链或全局writer，也不保证免除所有必要历史读取；已结束旧款缺archive不是当前风险本身，但当前应收/欠付不明不能借K0吞掉。

**跨窗现金（本次获批收敛）。** 启动前已在真实现金中的旧款仅留K0，P初值0、opening_claim_cash=0；首读后到seed前现金变动仍拒绝本尝试。seed后正常本轮成交及原严格验证通过的本轮claim按原逻辑继续、计一次且重复幂等；不能被本轮已验证交易/claim解释的现金变化（包括迟到旧款）沿原账户核对失败/发送门停止新增并人工核对。失败在成功account_read/claim credit之前，不记新收益、不提高B/R/caps/剩余损失空间、不热调K0、不自动恢复/重启、不清真实latch。保留Unknown/预占/tombstone/晚fill；不添加撤单/强平/付款。撤销的是旧N25-04自动唯一归属后继续运行要求，不证明B-N25-01旧producer已具备，也不是“任何现金变化都停”。不建设X分类器、现金平台或新增数据能力。

**执行链不变。** 原首读→一次final批准→第二读→原preflight/activation读回/guard CAS→单次controller→原seed→原发送门。K0新鲜实测、R整数向下/等号停止、B独立、模式/期限/身份/声明/防重放/实际latch全部保持。schema必须严格可区分新信任与旧证明路径，不能把新政策裸意图当批准；T2同源同步后才能实施，当前并无新候选GREEN或账户GO。

<a id="r25-current-declared-capacity"></a>
### R25.3d Current容量仅由本次完整声明推导（2026-12-06，局部优先）

**2026-12-07基线对齐：** 下列“当前两处32/真实delta/待T2→T4”仅记录2026-12-06原T1时点，不再是待实施清单。[容量独立验收](../../../data/reports/2026-12-06-btc5m-declared-token-capacity/validation.md)已给出OFFLINE_DECLARED_CAPACITY_AND_LOCAL_ARTIFACTS_PASS、开放问题0，配套Design V1.53及本地双制品/四selector已验证；不等于真实账户准入。本次仅R25.3e为新工程差量，不重建容量或旧13付款普查。

Pascal已确认不把历史token上限从32改成40或其它固定常量。设D为本尝试同一已绑定、完整且按原规则无重复的S3.declared_orders的订单数；H为原归属/完整成交/终态核验后按token净额汇总、去重且非零的历史token集合。Current每槽须满足`len(H) ≤ D`；Q1的`settled_zero`与`retired_history_claims`分别有序、各自无重复且互不交叠，两数组合计恰覆盖H，故合计也须≤D。D在本小节仅是声明数量，非资金净支出D(t)；不是新增配置、独立容量开关或token白名单；声明逐项、官方终态及链份额核验全部保留，不能以数量合法代替成员归属。

**静态依据而非账户证明。** 当前BOT `startup_history.rs::reconcile_account_history`只接受声明内旧hash，逐单生成单token的`ProvenHistoryOrder`；原`read_order_execution_observed`将多笔own legs核为同一订单token，完整分页/账务及Final合取后才入汇总。买卖分别checked累计，同token买卖净额为零剔除，卖超或溢出拒绝；未成交终态订单贡献零，不新增H成员。每个H成员至少对应一份声明订单，且每单至多一个token，故该数量不变量成立；无关maker腿/双outcome市场不生成第二份历史token。精确源码链及可证伪验收见SPEC R25.2e.4；这是沿既有正确性/归属前提的静态论证，不是对任意坏输入的接受保证。

Rust须消费已验证Current请求中的同一声明容量，Python须消费绑定到F2/A3/Q1的同一S3容量，不能取命令行临时声明、数组自身长度或新常量。当前两处32拒绝（Rust `runtime_claims/current_takeover.rs::qualify`、Python `_validate_current_facts`）是本次真实delta；此前SPEC V1.41 R25.2e.2的Current固定32仅为历史范围。旧Strict `startup_settlement.rs::verify_inner`及SPEC R25.2a的32仍有效，非Current其它数字/预算不变。S3/F2/A3/Q1严格schema、canonical+LF/hash、声明顺序与exact绑定不变，不新增容量字段或版本混形降级。

数量放开不放开资源：原300s、Q1≤32768 / S3≤49152 / F2≤65536 / final≤131072字节及原适用读取预算、更严限额和fail-closed全保留；大声明即使满足数量关系，超字节/时间/读取预算仍拒绝，不承诺任意规模成功。不分页扩平台、不截断/删除声明、不检查点/自动清理。旧窗身份、S3人工确认、逐token链份额与官方终态、空仓空挂单、K0/R/独立B及20%、双读/seed、未知义务STOP均不变；不恢复旧13完整付款proof，不填真实输入或清HOLD/latch。

**已有与待做分开。** [Current独立验收及本地落地记录](../../../data/reports/2026-12-04-btc5m-current-takeover/validation.md)中t_05199ffd/run4429的PASS_OFFLINE_CURRENT_TAKEOVER和t_a154b15f/run4431的PASS_LOCAL_CURRENT_TAKEOVER_LANDING_ONLY保持原作用域；不是容量delta或真实账户通过。07-008的t_8db7c699/t_e122bbbc是reader诊断线，不作Current落地来源。上游t_1ad03916/run4445的50声明/40分类只是legacy投影，未执行Current。本文下方及SPEC原T1/T2“NOT_IMPLEMENTED/待Gate/新缺口”均保留其历史时点，不据此重开原能力；当前唯一新增工程缺口是声明容量接线及受影响验收。T1只冻结本条与SPEC矩阵，交既有T2→T3→独立T4；不改Design/代码/测试/pin/历史报告、不新增卡，不将计划或静态门禁写成业务PASS。

<a id="r25-current-final-start"></a>
### R25.3e 严格Current FINAL启动年龄与生产写前同判定（2026-12-07，局部优先）

**来源与范围。** Pascal听取A+B1后要求“请推进修复”；只授权现有bot启动接缝的本地研发。事实来源为[重启可行性报告](../../../data/reports/2026-12-07-btc5m-restart-feasibility/report.md)及[源码与时序证据](../../../data/reports/2026-12-07-btc5m-restart-feasibility/evidence/source-and-analysis.json)。公共RPC固定块状态约75秒后不可用与启动年龄冲突是两个独立阻塞；历史第二冷读144.416秒不是controller已实报DEADLINE。托管近期状态RPC未选定/实测，本卡不联网、不选provider。RPC资格不是启动准入，更不承诺交易、结算或复盘正常。

1. **只改已严格验证的Current FINAL。** 必须沿原`classify_public_run → parameters/validate_final → bind_controller`完整消费者链验证，且最终批准恰为`btc5m-manual-restart/3`（S3=/3，F2=/2，Q1=/1语义沿原链）。不能凭文件名、`loss_policy`或字段存在绕开年龄门。INTENT/半final/未知版本仍原拒绝，旧`/2`严格FINAL及其他原受120秒限制的参数化legacy不放宽；原无参数legacy行为也不另改。
2. **接受真实且有限的年龄放宽。** 对上述Current FINAL不再额外要求controller入口与冻结起点绝对差≤120秒，改由批准的`not_before ≤ now < expires_at`、`started_at ≤ now < deadline_at`、原mode/duration上限、原读取预算/reconciliation freshness和完整身份/资金/声明绑定共同约束。它确实允许更老的启动，不能说安全强度完全不变，也不添加新TTL、字段或全局300秒年龄上限。第二读超过120但仍在原300秒等预算及有效期内只是必要正例，不是任意慢启动必定成功。
3. **冻结时间与原三槽不动。** 首读→严格核验/唯一final→第二独立冷读→原seed保留；仍在首读完成后的原物化点按UTC毫秒向下截断冻结started_at，deadline等于该起点加原整数duration。冻结点以后准备/第二读/交接耗时消耗原期限；不把第二读结束当新起点、不重物化final或补满6h/24h。controller继续消费原`bind_controller`校正后的boot起点，保留双时钟期限与全部hard-stop。
4. **共享一份纯controller判定。** 从现有`run_live`抽取时间/参数/严格批准绑定判定：输入既有公开配置、实际controller参数、当次UTC/boot样本及公开候选身份，输出冻结起点/校正boot；不得I/O、读凭据/账户/activation、写guard或调用child。launcher在任何production activation写及guard轮转之前，用即将发出的同一argv值调用它；controller入场仍用自身样本再执行同一函数，不能用写前成功替代TOCTOU终检，也不能两端各抄近似规则。原launcher现金/身份/freshness等检查仍须通过，它们不搬成纯函数的新职责。
5. **副作用承诺精确限定。** 写前共享判定拒绝必须观察activation生产写=0、guard生产变更=0、controller dispatch=0；允许此前已有只读准备和本地attempt证据，不声称所有其它失败都无副作用。若时间在前置通过后到期，controller必须仍拒绝且零新增发送，但此时不能谎称此前activation/guard一定未写。原seed失败零新增发送且不安装成功baseline；不删除seed规避失败。

**不变与非目标。** K0首读/三处精确同值、独立B、R向下取整、2000bps/20% sticky stop、值守/期限上限、空仓空挂单、未知义务、身份/签名/授权/gas及其他hard-stop不变。原300秒reader调用/观测预算、900秒reconciliation freshness及更严native限额保持；不全局提高120，不将订单尾查等其它120秒规则混改。Rust reader、每次latest、延后pin、缓存/并发、跨进程证据复用、删双读/seed均不在本轮，不改Hermes/平台/依赖/调度。

**阶段与可证伪交接。** [SPEC V1.43](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md) R25.2e.5 / ST25-01..08给出可计算边界和错误优先级。T1仅两文档，Design V1.53只读未同步；主控先实质审计T1，再T2局部设计和主控Design Gate，随后才可T3与独立T4。不新增平行编号/平台，不自动派下游，不把本卡完成称三层一致或实现/生产PASS。建议T2优先核定两Python启动文件、原startup_equity/launcher单测及确受影响的身份测试闭包；函数名/精确allowlist/G3增长边界由T2按原消费者落实，超出限定bot接缝则STOP。账户NOT_ESTABLISHED、生产NOT_AUTHORIZED/HOLD，未准生产配置/RPC采用、账户读、activation/guard/实盘。

### R25.4 已有能力、真实缺口与风险

**当前基线优先级（t_dbf0157b）。** ROOT main `cd95fc943ee5d6a4633ed10683757e7cab7903e3` / BOT main `56b44f883a9796f151f305b5e4fbbeff9a2cdcad`，gitlink一致。[本地独立验收t_790f0866/run4410](../../../data/reports/2026-12-04-btc5m-direct-local-landing/validation.md)为PASS_LOCAL_DIRECT_CTF_LANDING_ONLY/0open；direct/helper、四pin、原receipt离线成果及K0/bps/B/双读链保留。新缺口是R25.3c接管严格分流和三槽资格，而非重做direct修复；运行期现金失败路径已有，本轮只补原消费者验收，不建设迟到旧款归属器。下面原T1表及旧阶段语句仅作历史接缝记录。

[有界调查t_ad1b2b65/run4411](../../../data/reports/2026-12-04-btc5m-real-cash-readonly/report.md)完整cash proof=0、PARTIAL=1、CAPABILITY_BLOCKED=12；当次native挂单/持仓/分页未观察，余额快照不是正式K0。调查done不代表付款或账户通过；不重做13完整proof调查，不以HTTP200空batch/fixture冒充能力。旧卡t_f8fc7e0c、t_de301abf、t_d793c100的SUPERSEDED/DO NOT DISPATCH保留，不重派。

历史原T1源码基线：ROOT `810d27a264456a55826769e609575609d5b3677e`，BOT `e27dd72d116bfc1d7bc3c424025773ebbcdf2d42`；路径相对BOT。以下为当时接缝/差量，不是当前待实现或新功能测试；本轮当前消费者见SPEC R25.5：

| 原接缝 | 已有/保留 | R25真实差量 |
|---|---|---|
| `tools/predictfun/btc5m_control.py::parameters`；`src/config/run_parameters.rs::{RunSettings,RunParameters::from_raw}` | budget/mode/duration/绝对loss及精确atoms解析已有，金额关系已有 | 加百分比单一权威及意图/最终配置分界；不能让通用live接受未物化loss |
| `btc5m_launch.py::{_restart_approval,prepare_account,preflight,identity_windows}` | 原双读、B/K分离、受控目录、原锁和单次发布/交接 | 旧固定RESTART_BUDGET、L−U及首读前要求K与R有冲突，须显式新版本分支；首读后物化，mode不被默认覆盖 |
| `account/manual_restart_1d6a.rs::{risk_allowance,for_native,for_live,seed_cash}`；`btc5m_reconcile.rs`；`main.rs` | 旧approved K typed传递及逐atom比较已有 | 不把U设零或调用旧risk_allowance冒充新公式；首槽仅只读观测与最终批准严格区分，最终批准到RunContext及ControlledLiveOptions两端 |
| `controlled_live.rs::OperationsMode`、`live.rs::seed_predict` | 6h/24h上限、原seed/current baseline、旧claim不重计 | 同最终配置绑定K0/R/mode/deadline；不新增模式框架，不把trader context当Broker可见 |
| `live_accounting.rs::project_window`→`live_control.rs::{refresh_live_risk,check_locked,with_send_permit}` | 累计净PnL、fresh mark、等号触线和sticky发送门已有 | 证明实际params.loss=派生R进入原Broker及发送门；预算PnL与K0基准等价，不另造第二账本/风险引擎 |

run4366业务PASS、run4368落地PASS及run4370入口55 passed/四pin候选仅作原条件仍适用的基线。`evidence/prelaunch-4369`精确patch未apply共享；landing-4367普通release不能在源码改变后冒充新R25制品。`account-read-20261203`的K与0pos/0open只是历史快照；本阶段未复测账户/网络故障或真实余额，不能称原事故已恢复。

风险接受边界：比例向下取整较名义20%更保守；净收益可抵随后亏损而非高水位追踪；已有更小资金/敞口/时间门可先停；行情跳变/未决提交可造成最终越限。只沿现有模型估值与人工接管信任边界，不保证任意外部抵消资金流可识别、收益或连续稳定时长。无新平台、调度、DB/schema、自动回收、参数优化或无界历史补证。

### R25.5 阶段与验收交接

历史T1 `t_dbf0157b/run4412`及run4413的RFC V1.39 / SPEC V1.40 / Design V1.51阻塞事实保留。Pascal批准comment4662后，本卡续接交RFC V1.40 / SPEC V1.41 / Design V1.52：退役旧N25-04继续运行义务及B-N25-01的本轮必需性，非补齐producer。严格版本、三槽和最小allowlist冻结于Design R25.N，待主控独立Gate；本卡不创建下游、不解锁旧卡、不修改源码/四pin/公配/guard/activation、不联网或启动。N25须有无13proof的原入口恰一次fake POST正例、正常本轮严格claim继续/幂等及无法解释现金在credit前失败且原门0新POST的反例。原Unknown/latch/K0±1atom/身份/schema/声明/过期重放保持；复用未变receipt/direct/风险证据，不把设计静态检查当业务PASS。

**历史阶段记录（不作为run4394当前待办）：** T1原RFC V1.33 / SPEC V1.34及run4372 Gate、run4373 Design V1.46签收保留；run4377已有局部五文件候选/开发自测，完整R25与独立Validate尚未完成。run4378因缺有限历史读取授权BLOCK，不追认为PASS。新授权后本次只更新RFC V1.34 / SPEC V1.35 / Design V1.47的冷证据闭包，待主控Gate，不凭本卡done派发实现或启动。旧公式、B/K分离、mode时钟、实际latch及旧失败不变；不重做已保全部分。精确候选、实测K0、付款locator、安全事实、值守人和起止时刻仍是未来生产输入，不伪填；缺失时拒绝真实启动，非本次开放需求项。

<a id="restart-only-1d6a"></a>
## R24：仅为重启的人工核对接管（2026-12-03）

目标只有：原策略、原账户在已知旧风险不被重置、期初现金正确且当前账户核清后，通过原入口启动一个另行获准的新窗口。不开恢复平台，不承诺长期无人值守或策略盈利。

**优先级：** 本节为R24历史继承政策；本次显式R25按R25.1/3c取代旧U剩余额度及完整已结束付款准入，不将下文旧风险未知条款重施于新R计算。当前未知风险/实际硬停及原执行保护仍有效。

采用当次真实场馆/必要链状态读取、已核旧单/风险、操作者对已知写入口的控制及原受控部署批准作为本次准入。明确不证明停机期间每个区块的完整历史，也不证明隐藏密钥副本/全局writer绝对不存在；这是用户已接受的信任边界，不可宣传为原R23证明强度。

最小工作只有：目标旧窗一次性人工接管、固定预算与实际现金基准分离、历史派彩不重计、复用原max_loss参数承接剩余额度，以及受影响测试和独立验收。旧risk U未知/越界、实际loss latch/其他硬停、未知提交/占用/账差仍拒绝；不得清guard硬启或把exit4当成功。

不做P→C全区块补扫、C/短尾根证明协议、全局权限全集回执、新增U运行时状态、native FD/OFD增强或第二启动器。不以旧WIP工作量决定合并范围。原锁/guard、activation发布读回、既有CAS/单次派发及结果未知停手保留；如已复现实质缺陷，只做所需最小修复。

仅批准离线实现/验证。真实材料、生产pin/配置、账户/DB/guard写入、发布/实盘仍须另行明确授权；无自动重启、自动重试或新资金操作。


## R19：第③项原请求出口观测与共享配额调度（2026-11-26，需求冻结）

### R19.1 已验基线、目标与非目标

本节及SPEC §R19只冻结③需求，优先替代本文旧阶段状态及R18中“②③④尚未冻结”的时点描述，不重写R18及①②已验行为。[①最新签收](../../../data/reports/2026-11-26-btc5m-rest-quota-part-1/report.md)为t_a9dea389/run4143及主控Closeout，11目标fixture账户普通REST每观察24→2、部分资格24→4；[②最新签收](../../../data/reports/2026-11-26-btc5m-rest-quota-part-2/report.md)为t_3c4556a5/run4146及主控Closeout，同5系列fixture发现冷6→2、热1，两页目录冷3、热1。均为离线且未部署；不以旧分析中的未实现措辞重开①②，不冒充生产配额实测。

③目标是在原PredictFun REST出口真实观测每次HTTP尝试及其归因，并在同一进程的全部该出口消费者间共享配额准入，消费当前服务端APP反馈、限制自身发量、遇429在reset前阻止同桶继续发送。不能仅打印日志、仅给单调用sleep或全拒绝后签收。保留①同run历史免读、②目标路由/300秒目录、所有当前账户/全分页matches与本run结算读取；不通过删必要读、延长poll/freshness或故障预算换取降耗。

非目标：未知外部进程/主机的配额协调、APP控制台/密钥管理、Redis/分布式限额/独立服务、新HTTP客户端/runner、全WebSocket、自动重试写请求，以及④任何实现。原Closed+Accepted/本run结算扫描仍按既有基线，不借本项结束其轮询。原fixed deadline、R17生命周期、R16现金等待、120s账户/执行/结算读失败预算、行情自身failed_ticks政策、10s发送freshness、≤5s工程目标、资金/签名/ACK/未知提交保护均不变；≤5s不因配额等待改为新的宽松门禁，也不保证配额不足时可交易。

### R19.2 配额事实、权威性与边界

事实来源是[既有只读分析](../../../data/reports/2026-11-26-btc5m-rest-quota-analysis/report.md)§1/2/5及其三份`evidence/headers-*.json`，本卡不访问真实API/控制台/账户/凭据。保存的公共目录、rounds及实际`/v1/markets/orderbooks?ids=…`均为250/60s；后者不得套单市场orderbook的500。官方限额文档当时说明APP内key共享、固定窗口、429和相对秒数RateLimit-Reset；普通旧key240/60s、新APP普通250/60s、交易500/60s、search120/60s是来源边界，不是本key额度的当前证明。相同Remaining=249及s-maxage=3不证明每route独立、缓存请求免费或服务端失效。

配额scope覆盖同进程、同固定API部署的原出口，不能按caller、route、JWT、账户、key实例或client克隆分裂预算。没有公开APP身份可核时，同部署客户端保守共用，不读取/散列/落盘秘密来识别APP；不同部署隔离。路由按实际路径及明确规则归桶，服务端数字反馈约束对应桶，`rpm`等标签不独立证明跨桶同一身份；未知路由不得另领一份可能与已知桶重叠的信用，按SPEC保守同时约束其可能共享桶，不推定它真实归属。原生HTTP交接尝试数是本进程可证事实，不证明socket已发字节或服务端已扣额；Remaining是可能受APP外部请求/缓存/并发影响的服务端反馈，不可相减伪算本程序消耗。

本项必须同时有本地发送上界与服务端剩余额度约束。缺头、坏头、缓存/乱序响应不能补回已经消耗的额度；未取得可信反馈时使用明确保守预算，不无限放行，也不要求先人为打出429。可解释多窗全部同时满足，不能挑最大窗口；无法安全解释的更强政策拒绝受影响准入，不能静默丢掉。具体可计算规则、未知/失效输出见SPEC §R19.2–R19.5。

### R19.3 发送、失败与观测要求

1. 观测必须区分固定method/规范化route/bucket/caller、HTTP attempt与逻辑读、分页/批次/401刷新/冷auth、RPC/其它服务及audit事件。每次实际REST交接只计一次，成功/429/其它HTTP/transport/取消分别可见；排队或本地拒绝不是已发HTTP。不记录URL/query、cursor/ids列表、body、账户地址、key/JWT/signature、raw headers/错误链；沿原脱敏log，不扩live审计wire/schema，不建新sink。
2. 所有原出口请求均须预算准入，含auth、分页和写请求；同桶429对所有优先级生效，普通桶冷却不凭空冻结独立交易桶，依赖未完成则仍不能新交易。优先保证已发生风险的账户/执行/结算核验及原已授权取消，再是当前决策/发送准备，最后目录发现/后台读取；优先级不是额度豁免，不抢占已交接请求。取消/deadline/父失联必须及时终止等待、无额度泄漏；不得持Broker/发送锁跨异步排队。
3. 配额等待计入原观察请求年龄及所属读失败时钟，不能把等待当成功读、刷新receipt/generation或重新给120s。无额度在相应既有错误出口产生安全typed失败；当前读确实完整成功才按原规则清对应失败，不清其他streak、硬stop或deadline。429不在helper内部自动重试；后续原tick/同hash只读可在准入允许后继续。
4. `controlled_write`仍须在`with_send_permit`内第一次poll唯一request future。任何可等待的额度获取在原最终同步许可前完成；许可内重新同步确认额度、stop/身份/receipt/generation/freshness/expiry及原FINAL_SEND条件后，紧邻首次transport poll。若资格被并发429/预算变化撤销且尚未交接，必须0POST并走原明确未发送拒绝/自身预占处理，不在已消费原子许可后sleep或以排队Pending冒充已交接；旧candidate不得获额后直接重放。第一次真正交接后Pending/超时/401/429/响应坏均不重POST、不重新签名或释放未知风险。429官方“不处理”不自动推翻原本地MayHaveSubmitted/Unknown保护。

### R19.4 收益、验收与阶段交接

①②节省已经实现，③不得重复报功。③在相同业务输入/成功请求序列、无节流的离线正例中，不新增REST/RPC、不删当前必要读且健康路径能到原fake发送；饱和/429反例必须实际减少reset前原会继续发出的尝试，同桶并发不得超配，恢复后继续原消费者，不能只测limiter helper。目标是可审计的本进程配额遵守和减少已知冷却期无效请求，不保证服务端零429、固定生产降耗百分比或24小时稳定；服务端外部竞争/新事实/分页/认证成本逐项披露，不把这个边界当作降低①②或发送freshness目标。

必需验收为SPEC D19-01–08：真实原出口→adapter/account/Broker/drive与受控发送，离线替换transport/clock，涵盖冷/热auth、分页/批次、缓存/坏/多窗头、并发/乱序/取消/reset、发送前后边界、原120s/deadline/strict reader和①②组合。原生计数、等待与发送时点、命令/native exit/最终source身份及未测项分列，不用公式/旧报告冒充本项业务PASS。

RFC/SPEC阶段只修改两文档至V1.18；R19需求closed，无需新增平台或额外阶段。内部函数/状态/锁顺序/精确allowlist/G3/fixture与身份闭包由独立Design阶段落实，不在需求阶段抢写。阶段指针同步：Design现为V1.18 §R19.1–R19.9（t_edbfef11），主控仍须核三文档及可执行边界后另放既有Implement行政HOLD，不能凭parent done自动跳阶段。③业务实现/验收/真实配额/部署/交易均未做，④后续未冻结/未实现；后续必要证据仅用`data/reports/2026-11-26-btc5m-rest-quota-part-3/`，不另写任务镜像。

## R18：第①项已核清历史基线免重复读取（2026-11-26，需求冻结）

### R18.1 目标、范围与事实边界

目标是将启动时经原完整核验、已最终结算且现金账务已核清的旧记录，冻结为同次运行的内存历史基线；在原消费者后续完整账户观察及跨BTC5m策略轮次时，实际免除这些旧记录订单详情及官方market/category解释的逐条重复请求。启动前原双fresh与完整审计继续，不得仅拿旧文件或本地Closed作为资格；R28 另验历史前缀。仅第①项，②③④均为后续未冻结/未实现；本节不预设后项接口、参数或实现。原R17、发送前edge及其他既有契约不变。

来源为[只读调查](../../../data/reports/2026-11-26-btc5m-rest-quota-analysis/report.md)及其 `evidence/historical-proof-load.json`、`offline-native-counts.json`。旧保存输出有5条 claimed_win、6条 settled_zero、11个独立 market/token；这些数量不是可跨轮复用资格。调查的热态单页模型为每次账户普通 REST 24 次，其中22次为历史结果；全部具备资格时才有24→2、5秒情景288→24/min的上限收益。该数字是条件需求模型，不是旧运行 HTTP 总量，也不是本项实现后实测。

复用前轮定位并定向核实的原消费者输入（路径相对BOT；不是新实现）：

- `src/service/predict_fun/account.rs:461–505,531–576`：`explain_positions_mode`比较历史净量与当前持仓，缺失token经`official_settlement`的完整market/category、round及有序token pair得到Confirmed的零/正兑付解释；启动正claim还须原`claimed_cash_matches`的逐atoms现金等式。不能仅以总现金拟合代替历史/官方事实核验。
- `account.rs:628–816`：`reconcile_account_history`从第一页走完账户matches分页，未知hash仍拒绝；`history_proven`已有订单Final且账务完整后的净贡献复用。它不单独证明官方结算/到账已核清，本项不得重建增量历史管道或把已有节省重复报为新增收益。
- `account/runtime_claims.rs:8–46,54–119`及`src/bot/runtime/live.rs:648–766,938–964`：原账户读包含positions/history、open orders、账户身份与链余额；`seed_predict`在完整性、精确现金/预算、身份、挂单和持仓一致性检查后才设原账户baseline。运行时本run的bound claim仍核身份、execution generation、链库存及官方结果，不因本项成为旧历史。
- `src/service/predict_fun.rs:929–951`的严格market/category读取及`src/bot/runtime/live_accounting.rs:669–723`的本run逐市场结算、发布后fresh账户/现金复验保留；本项只豁免已核清启动历史解释，不修改通用`settlement_market`、本轮Final或`revised_result`比较规则。

权威性边界：基线保存的是原严格消费者已成功核清的历史事实与账务解释，依据是Pascal明确批准的运行期免轮询政策，不是远端全部字段永久不变的证明。此前取得的[官方 Resolution](https://dev.predict.fun/concepts/resolution)与[Markets and categories](https://dev.predict.fun/concepts/markets)概述不作为精确部署的合约审计结论。已核清基线不再主动轮询字段修订，因此未读取的远端价格/状态/payout修订或重组不能声称被检测；若当前读取已发现矛盾，仍须原硬保护。旧block/run/研究与拒绝事实保留在Kanban历史，不再作为本节待决门槛。

### R18.2 启动资格、有效范围与安全要求

下列命中与未命中规则只管原运行内缓存。R28 的 H/A 另按整批封存和事故核对消费，不靠缓存资格免读，也不因未命中回到逐笔详情；普通记录和 T 的原资格与拒绝不变。

1. 资格须同时具有启动原双fresh/完整账户与历史核验成功、绑定订单Final且账务完整的净贡献、原严格官方结果Confirmed、结算与到账解释已核清、身份/路由一致且无已知冲突。沿原赢/零/半兑付和现金等式，不新发明finality状态或证明协议；本地Closed、声明、空仓、总现金吻合或旧proof文件存在均不足。完整round/provider附加要求仅决定能否免重复读取，不强化原启动准入或通用结算器；仅附加元数据不合格的目标不纳入基线，继续原严格读取，可形成空/部分合格成员集。原有身份/账务/结果冲突、未到账等拒绝保持，合格正例必须真实减少请求，不能以全部不命中签收。
2. 仅绑定必要的account/run/deployment/chain及资产合约route、market、有序YES/NO token pair、目标token/side、历史订单hash/净贡献及原结算/到账解释。基线只在原启动全部核验成功后生效，不回写旧proof/运行证据；启动失败不得部分激活。R18 缓存仅同run内存有效，跨重启/换run/换account不沿用；重新完整启动核验时仅 R28 可另证同账户历史前缀。

   > 修订指针（t_7fe32a05，2026-12-21）：跨重启保留持久历史证明不属本句既有许可；若经 Pascal 对 [RFC-07-009](RFC-07-009-btc5m-archived-history-reconciliation.md) 的放行，仅按 RFC-07-009 §6/§10 的合取资格在同 account/chain/deployment/资产 route 下跨重启复用，换 account/deployment/资产 route 仍不继承；未获放行前本句原文继续有效。

3. 同scope下符合资格的启动历史必须跨tick/策略轮次实际复用，不再按tick、固定60秒或其他TTL重读旧订单详情及官方market/category；无后台刷新。正常generation推进、跨市场及缓存访问不自动使全部基线失效，也不更新历史证据的观察时间来伪造fresh。当前观察receipt/generation仍来自实际当前读取。
4. 当前余额、gas/allowance、positions、open orders、全量账户matches、新执行/费用、未结算/未到账claim及结果发布后fresh账户/现金核验仍沿原路径。matches仍每次从第一页走完整分页，缺页/失败不得解释成无新历史；不为降耗省略此扫描。
5. 当前读发现新未知hash/token、历史净贡献/费用/持仓或身份/route不一致时，基线不得遮蔽，受影响对象沿原必要证明/typed失败处理；已知结果/身份冲突沿原硬停，保留旧证据与风险，不降级miss吞冲突。无资格对象原严格读取失败不得回退旧成功。真实scope变化不继承旧资格，不能与普通轮次/generation推进混淆。
6. 启动已核清正claim的现金已计入原baseline，不能再次记为本run收益/现金；零兑付不造现金，半兑付及±1atom拒绝不变。本run新增事项不纳入启动基线，继续原Final/结算/到账与R16核销；原fixed deadline、120秒读失败预算、sticky stop、未知提交和所有签名/交易阈值不变。

### R18.3 收益、验收与阶段边界

已核清启动历史在后续观察不再产生其逐条订单详情和官方解释请求，是本项必须达到的行为；全miss、同观察内去重或保留全部原读取不能签收。旧11条保存输出不被本卡追认资格，Design/Implement须从原启动成功输入得到资格，并以synthetic transport经原消费者形成正例，而不是新增“所有REST字段永不修订”的前提。

后续按SPEC §R18.4的D18-01–06，以同输入原adapter→account→Broker连续观察及原producer→严格reader证明普通REST净减少；单列原启动成本、已有history_proven收益、新增资格/冲突处理成本与RPC，不用公式或helper计数冒充原消费者实测。反例包括启动未核清/未到账、缺页、新hash/token、净量/route/身份变化、已观测冲突、重启、跨60秒及当前generation推进；未读到的远端修订明确为不检测，而非伪称硬停覆盖。

需求决策已闭合：Pascal批准的启动已核清历史免轮询，取代未实施60秒TTL建议及旧草案的永久不可修订/逐轮全字段修订检测前提；不引入TTL、后台服务、DB、WebSocket或finality平台。这里只冻结目标、资格/失效和验收，具体接缝、函数、文件范围及回归方法交原Design阶段。主控核两份文件一致性后解除既有Design卡行政HOLD；本卡done本身不构成实现/Validate/生产许可，也不允许启动后项。

> 修订指针（t_7fe32a05，2026-12-21）：持久历史证明的载体边界由 [RFC-07-009](RFC-07-009-btc5m-archived-history-reconciliation.md) §7 显式修订；仍不引入 TTL、后台服务、DB/生产数据库写入、WebSocket 或 finality 平台，仅允许其推荐的本地追加式带摘要链证明文件，且须另行授权。

## 发送前保守 edge 预检与候选级拒绝增补（2026-11-25，Pascal明确授权）

本节为用户本次“两个事情一并优化，由主控接手”的窄行为增补，优先于历史将所有SIGNED_BOUND_UNPROVEN笼统硬停的表述，不重开R17/结算/接管工程，不修改最坏资金或份额证明。分开“证明缺失/矛盾”与“已证明约束下经济性不合格”。本节不是已测试或生产放行结论。

1. 仅受控PredictFun live候选进入原下单准备时，在本候选RESERVE/sign/POST之前，用已有冻结gross数量Q、候选fee_rate_bps、candidate.fair、候选限价下原reservation现金A与原min_edge，按最终保守检查相同整数公式预检。N_min=Q-floor(Q*b/10000)；V=floor(N_min*fair)沿原exact_floor_mul；所需利润原子量沿原cash_at_limit_atoms(Q,min_edge)。仅V-A>=所需利润才继续；经济性不通过跳过候选、无attempt/预占/签名/POST，不停止窗口。预检是原live Broker准入，不修改共享core/paper模型输出及初筛fee模型，也不保证之后账户/时效/真实签名检查通过。
2. 原guard所有身份/hash/数量/fee/route/签名/receipt/generation/风险检查必须先通过；已证明且正的N_min下，仅经济性不合格、阶段仍为发送许可前的Candidate且原attempt仍Prepared/NotSubmitted时，使用原typed CandidateRefused/封闭INPUT_CHANGED，诊断保留EDGE_BELOW_MIN。沿原release_not_submitted仅释放自身预占、保留hash/tombstone及审计，清本候选，不stop、不takeover，下一原tick产生新candidate再评估；不重试旧candidate。
3. 在Window/send-permit或may-have-submitted/unknown/已发阶段，不扩大软拒绝；无法证明bound、零/非法数量、fee/route/identity/hash不符、算术或取时错误、账户异常、ACK/输出/父失联、loss latch等继续原硬保护。不能仅凭NOT_SUBMITTED或字符串包含edge把其他错误降级。不撤销已有stop，不重启旧run。
4. 共享小函数只复用已存在的minimum_net_shares/exact_floor_mul/cash_at_limit_atoms整数规则，预检和最终guard共用经济性判断；费率签名域原cap、min_edge=0.03、min_secs_left=30、10s新鲜度、预算/敞口/损失阈值、allowance、R17等待/Final、结算及接管均不改。
5. 原生回归分别证明：真实core合格但保守不足的历史参数候选在原Broker预检0sign/POST/RESERVE且运行继续；原guard已准备场景的纯经济性拒绝为typed候选级，Window/真实无证明仍硬错；拒绝后同一Broker/adapter/core下一新候选正常单次fake POST，旧候选不可复用。保留等号/±1atom、零数量/坏费率/身份/bound/未知发送反例，并通过原producer→Python严格reader消费。公式回算不是native RED；必须先原生RED再GREEN。

实现限定BOT原controlled.rs（小经济性helper）、taker.rs（仅准备前预检）、live_control.rs（仅已证明经济性分级）、原live004_regression.rs回归。必要原fixture最小参数化可用tests.rs/controlled/r16_fixture.rs，不新增平台/runner/schema。live_control.rs已1201–2400受控，本次仅替换原check_locked分支、职责不增，不继续堆无关逻辑；共享算法放controlled.rs以保持父职责。两binary重建至本主题新candidate-edge目录，旧制品不覆盖；原control selector及signer reader pin机械绑定、完整source身份新冻结。原shell/生产activation/guard不改，代码绑定不等于启动许可。本次Light Implement→独立Validate，0open才能离线签收，无真实账户/交易/生产写。

## R17：accepted 订单生命周期等待窄修订（2026-11-24）

### R17.1 事实、基线与有限替代

事实源为[根因报告](../../../data/reports/2026-11-24-btc5m-unproven-root-cause/report.md)及其 `evidence/causal-ledger.json`。订单8882120994/8942043150分别107/105次完整零成交读取，五现金/费用/库存字段KNOWN、分页完整，却在accepted后121.792/123.679s以FACT_INCOMPLETE停止，距签名expiry仍有176.432/174.151s。已定位等待分类缺陷，不宣称解释未成交原因。原raw REST status未记录；key-only GET403不证明认证根因，历史eth_call失败不证明当时链状态；到期后原生六声明对账闭合是后来观察，不能追认停机时Final。

当前 R16、冷历史及旧窗口接管均为已有实现基线，不重开其开发或已关闭门禁；接管独立结论 t_84db8f46 为 PASS_OFFLINE_PRELAUNCH_ONLY。旧§R16及下文 Draft、缺口、候选路径、待下一阶段叙述均只保留各自历史含义，不是本轮待办或新授权。R17仅替代“完整零成交仍一律按unread 120s终止”的行为及对应历史补注；R16现金等待600s、原Final/账务/风险/冷启动保护均不变。

历史归因以根因报告§6为准：300s TTL原已存在；R5前run010在完整零成交OPEN后下一候选被拦时约0.77s即FACT_INCOMPLETE。R5 t_74460a41于2026-11-22 16:41–17:11（Asia/Shanghai）把UNKNOWN/0合并为120s有界重读，任务及验收本身要求always-empty到点停机；commit `4b6420f6a11eb5303d1a94949037f52b866d24c3` 的2026-11-23 03:31为自动归档时间，不是首次编码时间。因此是旧过早停机未修完整、R5留下当前生命周期分类缺口，不是今天launcher/reader引入，也不简单归因开发者违约；不重开旧卡。正常已知零成交是成功取得当前数量/账务事实、只是未证明Final，与UNKNOWN/读取缺失不是同一事实类别。

### R17.2 冻结业务决定

1. 仅唯一已知accepted、精确attempt/hash/venue ID/账户/market/token/side绑定、当前完整分页/数量/账务且无冲突的未闭合订单，可以保留原保守预占，持续原execution读取至其已验证签名expiration，再用原120s上限尾查。寿命不来自市场轮次结束、轮询时间或重新构造now+300；MARKET_ORDER_TTL_SECS=300只是当前签名政策，不是新的等待常量。
2. 正常pending不等于Final、不解锁风险。完整零成交可等待；OPEN仍为Open；未知status沿原Unknown处理，不获宽限；部分/晚到成交继续原累计账务/费用/generation/估值消费者，非Final不得释放剩余预占或产生下一单。当前读真正缺失/失败、未知提交仍保留原120s保护，不能全局改为600s。完整定义、双时钟唯一算法、故障交错及同tick优先级见SPEC §R17.1–3。
3. 等待期间0新增订单/RESERVE/重签/重发/自动撤单，保留同hash/tombstone，无风险恢复；原run deadline、loss、identity/事实冲突、父失联、输出及其它硬stop优先。只有实际Final且原完整账务/风险/mark/receipt/generation通过才可清本订单等待，下一tick重新采集输入，经原发送门继续同run；不是复用过期candidate或自动重启。
4. 到期不自动Final；到期后仍无权威关闭证明，最迟在固定expiry+120s（或原窗口/硬stop更早）沿原错误终止并保留未决风险。首次pending的双时钟上限不被成功读、重复快照、轮次切换、调度暂停、回拨或重新进入helper重置。关闭证明保持原ChainRead::closed的严格条件，不能将零持仓/市场结束/REST终态任一单项当成Final。
5. 诊断仅原平台status封闭分类、签名expiry、固定区块时间与关闭分支；复用既有脱敏log，不改事件schema/type、资金恒等式或reader。自由status一律UNRECOGNIZED，不记录原响应、JWT、签名或异常文本；精确落点及不改wire的证明见Design §R17.4。

### R17.3 代价与交接

资金可保守占用至expiry及有界尾查，机会吞吐可能下降；不保证成交、收益、真实延迟或24h稳定。仅一次受限Implement与独立Validate，必需回归见SPEC §R17.4；不新建平台、服务、配置或Full阶段。此卡仅原三文档增量与静态检查，业务实现/测试/构建/真实签名或交易均NOT_EXECUTED；旧工程PASS不代表本缺陷已修复，也不增加部署或启动授权。

## R16：本轮生效增量（2026-11-23）

本节与 SPEC §R16 V1.15 成对生效；仅替代下文旧阶段状态、已完成能力的待办表述、WAIT_CASH 立即结束及“已精确回收仍不能在本 run 继续”的解释。参数化、同 core、实际账本、原 reason、10s 门禁、所有风险限额与冷启动拒绝不变。Design 当前至 R15 的映射不是 R16 已实现证据；下阶段只补本节真实缺口，不重做平台或原账本。

### R16.1 已验基线与真实差量

基于 [2026-11-23 只读诊断](../../../data/reports/2026-11-23-btc5m-live-diagnostic/report.md)、t_239d0c0c 独立交接及本轮源码静态核对；本文不重跑其业务测试。

| 分类 | 事实 / 定位（路径相对 BOT，符号优先于行号） | 本轮处置 |
|---|---|---|
| 已验离线 R15 | `live_control.rs::check_locked` 在 facts/ACK/permit 仍校验 receipt 完整性、identity、generation、attempt 和 10s；`account.rs::read_account_snapshot` 五腿并发、`reconcile_account_history` 闭合历史记忆化；`fills.rs::place_controlled_tracked` 复用 tick 账户读及独立读并发 | 保留，不重复实现。reviewer run4022：lib638 passed/0 failed/4 ignored，集成15/2/2/4；属上游证据复用，不是本卡新测试 |
| 性能证据边界 | 固定170ms、9次合成：24 calls，book→facts p50约0.860s、旧 end_to_end p50约2.234s；fixture 无历史 hash；before 重复 key/旧标签 | 不能称同版严格前后比，也不能称生产≤5s；按 SPEC §R16.3 修复测量与报告，旧制品原字节保留 |
| R15 三 minor 未闭合 | before JSON 重复 key/旧标签；并发 history 的 `market_for_token` 可能早于 `read_positions` 的 `remember_market`；balances/authorize 双故障优先级缺反例 | 本轮承接闭合，不改 t_239d0c0c 历史 PASS；验证未通过不得以该 PASS 上线 |
| R13 已有局部恢复 | `live_control.rs::credit_claim` / `promote_pending_claim`、严格 reader 的 CASH_CONFIRMED 撤销 CASH_PENDING 已有实现 | 保留精确 atoms 与其他 stop 不可清的规则；已有局部单测不证明 drive 续跑 |
| R16 缺口 A | `live_control.rs::RunControl::must_end`（当前230）将 WaitCash 视为结束；`paper.rs::wait_controlled_stop` → `runtime.rs::drive`（1609–1611）即 finish/return | 区分临时停新增与终止，原 drive 在有界等待读取、精确恢复后继续同 run；不新建 runtime |
| R16 缺口 B | `account.rs::reconcile_account_history`（761–764）跳过 bound_orders；`live.rs::claimed_payouts`（1058–1095）只消费 snapshot.claimed_win，后接 `check_runtime_account` / `credit_claim` | 补本 run 已闭合实际库存的兑付证据接缝，区分启动历史 claim 与本 run 回收，保留唯一账本与旧累计去重 |
| 生产激活缺口 | run018 绑定 R14 SHA256 `96a7ed059eb13253f36c8dd6bd8abf42a803574b7b8171bfa698b1aad7b1e1b7`；上游核验 R15 候选 `bcb5a8c0841df89a403dd4606f951f9f7965ecfe55f58e1bbb33e31f38b75d5c` 未部署 | 不切 selector、不重新授权、不新开 live/paper run；未来另行明确授权 |

run018 是 PredictFun/BSC，不是 Polymarket/Polygon；35 attempts 中34次 NOT_SUBMITTED/INPUT_CHANGED、1次成交，非34次交易所拒单。按 order wall 近似有14次拒绝时 spot/book request age 均≤10s，不能全部归因过期。09:55:06.275 CST CASH_PENDING 后5.407s现金增加2.0384 USDT且持仓空，但原 seq1092 reconciliation 不完整、reader INCOMPLETE/FACT_INCOMPLETE、没有 CASH_CONFIRMED；停机后独立对账不能追认原 run 闭环。mark_time 的缓存最小时间与暂时 generation 失配不另扩为本轮根因。

### R16.2 冻结决策与边界

1. 拒绝按事实区分：无机会/经济规则的正常拒绝；首次可能发送前的本地门禁拒绝；确有权威终态证据的交易所拒单；可能发送后结果未知。只有明确未提交才释放该 attempt 未用预占；Unknown 不清 tombstone/余量、不重发。诊断只在既有 decision/order 流兼容增加有界 stage/detail/检查时钟及 age，不改变 reason、不新建 stop 词汇、不记录 raw 响应/凭据；具体封闭字段见 SPEC §R16.2。
2. 本 run claim 只来自本 run 实际闭合 attempt 的同账户/市场/token/净份额，官方结果与原绑定一致；按 atoms 核对库存减少及现金全量等式，两项缺一不入现金。交易增量与claim现金/库存变动在等式中互斥单列，启动前历史 claim 已在开仓 baseline 中，不再算本 run 收益。现金或官方结果先被不同消费者看到均可暂存证据；账户适配器已证明同目标官方兑付/库存移除/精确现金但runtime尚未消费结果时也立即停新增并进入同一有界等待，最后用同一规则核销一次；不能直接 mock claimed_win 代替适配器完整证据链。
3. 精确恢复还要求：所有正 claim 已核销、剩余经济持仓/挂单/预占/在飞为零，费用与当前 generation 账实闭合、receipt 新鲜；没有其他 stop/loss/degraded/父失联/输出故障且原 deadline 未到。旧现金等待不能遮蔽等待中新增的硬终止；保留原 CASH_PENDING 事件及后来终止证据，不能因首因记录为 CASH_PENDING 就清除后来保护。
4. 等待上界复用现行 SPEC §4.6 的600s只读上限（现有 `live_accounting.rs::LIVE_TAIL_BUDGET`），逻辑名为 CASH_WAIT_BUDGET=600s，而非 R14 READ_FAILURE_BUDGET=120s。从首次可归属正 claim 的 CASH_PENDING 进入时起（含账户适配器先有证明而runtime结果稍后消费的顺序），以包含暂停的双时钟、600s或原 deadline 任一先到为上界；重复结果、部分回收、成功读或读失败均不重置。等待内0新增风险，只复用原只读账户/订单/官方结果消费者；不触发自动 redeem/SELL/提款/approve，也不延长授权。准确触发、清除与终止规则见 SPEC §R16.5。
5. 选择600s是沿用已批准只读上限、避免新调参/调度或猜测兑付SLA的最小政策，不是延迟分位数推导。5.407s仅单次观测，真实领取/到账延迟分布未验证；等待可超时而保持未闭环，不保证人工会在600s内操作。终止后只做原安全收尾，绝不重新开放风险。
6. ≤5s定位为工程目标，不增加或放宽发送准入阈值：主指标从本 tick 首次账户采集请求发起到原子发送许可最后检查完成；另列决策盘口 receipt→同一检查的时长，账户/spot/盘口 receipt age 和 spot/盘口 request age 分列。旧探针 facts 前区间及未含账户读的 end_to_end 不可代替这个目标；尚未做真实目标环境实测。

这里的“同 run 恢复”是已授权风险窗口内、人工或场馆既有机制完成资金回收后的精确事实消费，不是新增资金动作授权、自动赎回系统或冷启动自动恢复。除本节指明的恢复接线与证据缺口外，不改金额、min_edge/min_secs_left、allowance/预算/敞口/止损、签名/ACK/首次发送原子门、身份/generation/unknown 保护、paper 账本或经济模型。

### R16.3 验收与阶段交接

必须按 SPEC §R16.6 的 D16-01–D16-10 逐项覆盖 R15 三 minor、拒绝归因、两种到账顺序、逐 atoms 反例、恢复续驱动、其他 stop/deadline/读失败及 paper/live 配对。Design 冻结 source/wire/consumer 的最小映射和精确 allowlist；实施与独立 Validate 分离。新正式验收仅使用 `data/reports/2026-11-23-btc5m-r16-integrated-validation/report.md` 与其 `evidence/`，不覆盖历史报告/探针/run/candidate、不创建任务镜像；本阶段不写结果报告。T1 只验证两文档实体/版本/互引/契约与 scoped diff-check；R16 业务测试、真实环境性能、部署及资金动作均 NOT_EXECUTED。

## 既有生效契约：公开 run JSON 参数化（2026-11-22）

来源：t_298e36df 与 Pascal 本轮已授权 Light 决定。下文旧 100/2/2、98/1/1/10/20 及历史算术、FAIL、原始 bytes 均保留为历史示例；本节替代其“唯一合法数值”含义，不追认旧运行。新入口显式要求 `controlled_run={budget_usdt,duration_seconds,operations_mode}`，资金仅复用 `strategies.btc_arb.order_usd` 和 `strategies.limits.{max_order_usd,max_market_usd,max_total_usd,max_loss_usd}`。缺省时旧 paper/legacy/replay 行为不变；同一候选 binary 与通用 launcher 从一份公开 JSON 冻结全 run 参数及 config SHA，不从账户现金自动推预算，不换 config 复用 activation。

参数关系为 target≤order≤market≤total≤budget；各金额必须有限、正数、非 bool、无溢出，最多六位 USDT 小数且≤1,000,000,000 USDT（限定到微 USDT，保证现有 f64 DecisionCore 输入的公开十进制往返唯一；风险 atoms 从原始 JSON 数字 token 精确解析，不从 f64 反算；budget_usdt 另可为≤18 位小数的十进制字符串（按 atoms 精确映射，不截断、不四舍五入、不容差），使 C0 能逐 atoms 等于观察到的 collateral，其余金额仍限六位小数）。loss 独立为正，不要求 loss<exposure；原 0.5 USDT dust floor 保留，不自动缩单。当前公开示例 budget=97、target/order/market=1、total=10、loss=20、duration=86400、unattended，仅示例。预算 B=C0+R−K、NAV=C0+net_pnl 的 C0 与 loss/各 cap 全部取本 run 冻结值，原账户现金单独保留。实际 exposure≥total 沿原黏性停止，不重启。

新 controller 从配置 duration 生成 deadline；若显式 CLI deadline/mode 存在须相同否则拒绝。native options/run/context/runtime 与现有双时钟一致；supervised 0<duration≤21600、unattended≤86400，旧 unsigned 6/72h 与旧 signed 6h 不变。started/final/ended 与严格 reader 使用同份 frozen 配置，禁止通过任意预算常数放宽检查；旧 run007..011 只读兼容、不回写。

定向消费者：config.StrictJson/load_controlled → native options → Broker LiveState；arbitrage 原 order_usd→DecisionCore target→attempt；live.seed_predict 预算准入；taker 预占/可用额/check_caps；live_control FINAL_SEND/total stop；live_accounting project_window 预算与 loss；Python control 固定值/started/deadline 与 live_events 首写、关系索引、ended/reader。超大文件仅原位接线，参数解析与新测试放小模块，不扩既有 tests.rs；本次修改仍须由独立 reviewer Validate。

Canonical `tools/predictfun/btc5m_launch.py` 仅机械归位获准旧 wrapper 步骤，复用 control/live_guard/reconcile 事实及 lazy PortfolioMongoLoader。import/参数检查/默认预检无执行副作用。run/window/auth、声明订单 hashes、精确旧 ARMED 目标显式输入；完整新鲜≤900s、同账户/config 的 reconcile、positions/history、无挂单、外部流及 gas、现金≥budget 的资格检查先于 activation 改动、旧 ARMED 轮换、arm、秘密读取及 child。失败上述副作用为零；成功仍需显式执行授权；精确匹配一条旧 ARMED、不通配删除、不重试，保存旧记录及 activation 原 bytes。原 child 再核账户/预算；本轮仅 fake collection/activation/child 离线验证。

## 1. 执行摘要

把现有 phase1_net_shares 决策契约贯通到既有 signed live Broker/适配器，输出可审计的实际执行、现金、净份额、费用及未决风险；不再让 signed 继续 legacy 决策而借用 paper 验收。复用现有 signer、账户门禁、SDK 与 supervisor，增加最小单实例和崩溃后停新风险机制；本轮选择“有界单次无人值守 + fail-closed 冷启动 + 人工回收资金”，不建设自动恢复/OMS 平台。

当前仅批准研发和离线验证。工程 PASS 只能支持以后申请具体真实动作，不证明 alpha、真实余额/权限、链上到账或无人值守部署资格。

本次t_0661b7ef续接摘要增量：有限当前终态/人工接管替代旧13付款proof前置，K0/20%/独立B及原执行门不变；按Pascal批准，正常本轮交易/严格claim继续，无法解释现金在成功account_read/credit前原门停新增且不增收益/额度，不做旧款自动归属或X。direct/helper本地成果保留，Design V1.52已冻结待主控Gate，账户及实盘均未通过。

## 2. 背景、基线与三类矩阵

BOT=`skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits`；下文 src/、tools/ 相对 BOT。本卡只读源码，不重跑既有业务测试；“已验收”注明复用来源，并非本卡重新签收。

入场主仓 HEAD=`9e06cdac513cd7ec616ee4f7877913330195fcf2`，BOT HEAD=`8f5dcba5b0334623bb0faf5c861fc342c1fe514e`。共享 dirty 含 07-006 三文档、pipeline skill、BOT observer/control/test 的既有修复，不属于本卡增量。

### 2.1 已验证离线基线：保留，不重新立项

| 能力 | 当前源码 / 独立证据 | 限度 |
|---|---|---|
| live 数量/核算/终态分离、实际增量、unknown 闭锁 | src/service/venue.rs:89–237；src/bot/runtime.rs:710–766；runtime/live.rs:115–252；[07-002 closeout](../../../data/reports/2026-11-13-predictfun-live-foundation/closeout.md) | 已有 execution snapshot 应用，不再声称 unknown 回填计划量的旧缺陷仍在；未证明真实场馆 |
| 账户启动/运行对账、分页与预算声明 | runtime/live.rs:281–360 及原 account reader | 已有 fail-closed；内存基线不等于跨重启恢复 |
| 固定 signed child、安全 keyring、SDK lazy pipe/API key | tools/predictfun/btc5m_control.py:1624–1671；cli.py:145–182；sdk_ops.py:409–423 | 不重建 signer/钱包/认证器/资金 SDK；历史认证不证明本轮余额 |
| phase1 净份额 EV、因果时钟、候选重验 | src/bot/arbitrage/phase1.rs；runtime/paper.rs:880–952；07-005 已验一期及后续修复 | 现只绑定 unsigned paper，不可外推 signed |
| observer 因果水位与 72h 固定候选接线 | t_3cfa9034/run3874 PASS_OFFLINE_REPAIR；t_655f69cf/run3876 PASS_LAUNCH_WIRING；当前 control SHA=5590892add29593d71d5233e5c14d831da06bad0bee32822e41b966bcd8250f8 | 复用已闭合证据，不重做 observer，也不扩 live observer |

### 2.2 真实工程缺口：本轮差量

| 缺口 | 现状定位 | 本轮最小目标 / SPEC 验收 |
|---|---|---|
| signed 没进入 phase1 | arbitrage.rs:69–73 依 broker.is_phase1；paper.rs:641–673 要求 PaperCash | 策略契约与执行模式解耦，同 DecisionCore；A-001–004 |
| paper 的同步 take_candidate 不能直接承担 live await | paper.rs:880–920；predict_fun/fills.rs:95–208 中有账户/盘口/授权/认证等待 | 原 Broker 薄适配，最终发送前重验；晚到真实成交必须入账，不因超时丢弃；A-003–006 |
| signed 公开输出只有 null final | control.py:1059–1064、1690–1698 | 独立分版 live 白名单及真实 producer→supervisor→首次 write→reader，非 paper 虚拟账；A-007–011 |
| attempt/tombstone/loss 在内存，run_id 独占不是账户互斥 | runtime/live.rs:19–44；control.py:1610–1614 | 同 host/账户单实例、持久拒绝屏障、冷启动停新增；A-012–016 |
| 故障与现金回收缺运行级闭合契约 | 既有 halt/cancel/SDK 在，但不足以签无人值守 | 复用停止管道，人工接管、未知不释放、到期待兑付不当现金；A-017–022 |

### 2.3 生产授权/真实验证缺口：不是离线实现失败，也不自动放行

| 对象 | 以后必须明确 / 验证 | 当前状态 |
|---|---|---|
| 认证、私有 API/RPC、账户身份/余额/挂单/持仓/Gas/route | 账户、链、版本、只读动作及时间；同目标完整读回 | NOT_AUTHORIZED / NOT_EXECUTED；不能用历史 100 USDT / BNB 快照 |
| 首笔、自动策略 pilot、无人值守 | 分别给金额/次数/期限/退出/取消/停手与接管责任；外部执行及风控确认 | 三者独立递进，不因前项通过自动启后项 |
| allowance/operator、卖出/赎回/其他资金动作 | 指定 market/route/合约、有限 ERC20 额度；ERC1155 合约级权限单列 | SDK 能力已有，但不是全路线批准；不自动 approve |
| 外部告警、长期调度、生产 Mongo/schema | 指定目标和副作用，另行确认 | 本轮均不执行；本地故障信号不冒充外部已送达 |
| alpha | 与执行成本相称的独立研究证据 | NOT_PROVEN；本项目不是收益改进实验 |

## 3. 目标与非目标

### 3.1 必须目标

1. 同样已批准的 BTC5m 输入、状态、时钟与参数，在允许来源的公共子域中，paper/live 的概率、方向选择、净 EV、重验及拒绝同义。成交路径不同，不要求真实成交量/费用等于 paper 模拟量。
2. 原执行器实际 gross/net/cash/fees、已签 hash、未决剩余、账户对账与 final 可逐事实审计；明确 accepted、matched、settled 与已赎回现金不是一回事。
3. 有人值守可做受限工程首单或策略 pilot；无人值守必须再覆盖互斥、故障、冷启动屏障、告警/接管及资金回收暂停。不能只做一个永远拒绝 live 的 stub。
4. 原 100 USDT 本金方案、2 USDT 单笔及单市场、10 USDT 总成本/未决预占、20 USDT 停新增保留。窗口、浮亏、Gas、未兑付和未知分别可解释；20 不是保证最大损失。
5. 独立 Validate 仅离线；以后真实小资金验证单独授权、单独记结果。

### 3.2 非目标

不做混合模型、动量、OBI、校准/参数/fee 公式优化、主动退出新策略、maker、Kelly、杠杆、第二 core/Broker/账本/OMS/runner、钱包或认证改造、自动重新签名/补单/解锁、无限恢复、跨主机 active-active、自动全路线 approve、自动赎回平台。当前不做认证/私有查询/链上刷新/真实签名/下撤单/资金/生产 DB/schema/服务/调度/权限/profile/依赖变更或 commit/push。

### 3.3 有限替代关系

本轮获采纳且实现验收后，仅对显式 07-007 候选：替代 07-005 §2/§4.7 的“phase1 仅 unsigned / signed legacy”，替代 07-004 及 07-005 的“signed final-only/null”，扩展 07-002 §4.5 与 §4.bis、07-004 §4.7 的“无跨进程运行保护”到可检验的冷启动拒绝屏障。不是追认旧合同能力，不改判旧 FAIL，不迁移或回填旧事件。

其余经济模型、单轮一次、资金/时间/官方结算、signer 安全、SDK 语义继续继承。07-006 observer 仍 unsigned-only、默认 OFF；v1/v2 历史语义及当前 run 不改。旧文档不批量回写；本节是显式增量优先级。

## 4. 整体方案与最小依赖决策

唯一链仍为固定 control → 原 Rust RoundTaker/DecisionCore → 原 Broker → PredictFunTrader；SDK 只做原资金工具，不进入策略热路径。新事件是 Broker 原状态的投影，reader 只审计，不能产生可交易余额。phase1 状态不得继续以 PaperCash 是否存在作为 live 准入依据，也不能给 live 注入虚拟 100 现金。

持久化默认 Mongo，已定向核实依赖：BOT Cargo.toml及tools/predictfun/requirements.lock无Mongo driver，BOT专用venv的pymongo元数据为NOT_INSTALLED；但项目`.venv/bin/python`已有pymongo 4.17.0、eth-account 0.14.0、jeepney 0.9.0。以上仅importlib.metadata读取，不导入业务模块/凭据、不连接数据库。项目MongoWriter虽有pymongo，却import即load_dotenv、默认写portfolio_position，普通upsert不提供运行fencing/交易前写障碍；LocalMongoAdapter限定03_data_ud_*且catch-and-log，不可直接套用资金安全存储。

据本任务允许明确fail-closed冷启动，本轮选择recovery_policy=COLD_START_REFUSE：原launcher复用已有项目Python依赖，单host OS互斥 + Mongo中同账户一次性ARMED拒绝屏障，非订单恢复账本。屏障在signer/child前以唯一scope主键创建、取得持久写确认并同目标读回；崩溃后连新run_id也拒绝，正常结束也不自动解除。同进程继续使用原LiveState和完整事件审计，不从文件/Mongo重建可交易余额或自动续跑。不新增SQLite、driver、包、服务；SDK资金工具仍沿其原专用环境。当前Mongo仅设计及fake存储消费者，不做生产连接/写入/schema操作。

T2须冻结原launcher的最小lazy存储接缝、项目解释器与原signer兼容验证、单文档唯一/耐久/读回语义及人工接管。未来实际库/集合绑定必须明确批准，本文的逻辑LiveRunGuard不是声称现网有同名集合；不用portfolio/UD集合、不擅自建生产集合/索引。缺连接绑定、driver、持久写确认或一致读回均拒绝live，不fallback文件/易失内存；不因缺条件自行安装或改变Mongo部署。若以后要求自动跨重启恢复，再对Mongo扩展必要恢复合同，不把当前屏障冒充完整恢复层。无需把已可收敛的方法选择退回用户。

## 5. 业务决策

### 5.1 经济 parity 与授权隔离

继承 07-005 的净份额 EV / gross 分母、模型/参数、20 returns、source epoch、5/10 秒时效和30秒入场界限。unsigned 仍可 Coinbase 降级；signed 仍 Binance-only，并标明预测源并非官方结算流。只在共同允许输入域比较经济 parity；Coinbase 在 live 被拒不是模型漂移。

live 在等待账户/盘口/授权/签名/认证之后、第一次可能 POST 前，以现有 core 对最终签名约束和最新检查时钟再验，按[普通末检](#ordinary-delta)分判期限与实际停止，旧候选不得跨步复用。交易已经可能发送后，仍消费同 hash 的全部实际事实，不用 EV 或30秒门槛拒记晚到成交。未知闭锁与费用事实保留优先于漂亮报表。

### 5.2 风险窗口与现金

窗口绑定一次明确授权实验的 risk_window_id，不按 UTC 日、换轮、退出/重启或 run_id 重置；开始即固定本 run 冻结的 C0 分配预算（受控 run 取 `controlled_run.budget_usdt`；无该字段的历史/legacy 记录为 98 USDT，早期 V1.0 示例 100 仅作历史），真实可用额必须另读证实（仅 R28 原生不可观察部分按专项承接，不虚报全额可用，不放松发送门）。没有充值/提款自动扩大预算。R+U 的 USDT 口径含实际交易费及浮亏；mark 无效/费用或未决现金未知即停新增，不能以零填绿灯。净额已含费不再扣一次。

原生 Gas 用 BNB 原子量单列，未知不是0；20 USDT 不含未获币种转换依据的 BNB，不宣称全成本损失封顶。以后真实授权须明确 Gas 支付地址、可消耗 BNB 预算/停止条件；不能临时猜汇率把 BNB 加 USDT。官方赢/平价确认可产生兑付权，但未读回实际 USDT 到账不成为可用现金，不拿 paper 结算回款证明 live 周转。

### 5.3 有人/无人值守与恢复

有人值守首单只要求该单原消费者事实和预批准退出闭合，不以前置自动赎回或无人值守全能力阻塞。有人策略 pilot 要求本轮经济 parity 和完整 live 输出；有人在场不能用 null final 签通过。现行 activation 时长按同一 mode-aware 判定：`supervised` 为 `0 < duration <= 6h`，`unattended` 为 `0 < duration <= 24h`；等号允许、超限及未知 mode 拒绝，controller、guard、metadata 三入口一致。

现行总敞口是已存在的成本加未闭合预占：`cost + reserved >= 10 USDT`（含等号）即复用黏性 stop → 有界安全收尾 → 原 drive 返回，不空转、不自动重启；仅拟新增单会使合计超限时只拒该候选，不把尚未产生的订单算成实际敞口。沿既有安全 reason/detail 表达 `MANUAL_STOP / TOTAL_CAP`，保留原先停止原因、20 USDT loss latch、在飞/未知订单、unresolved 与接管信息，不宣称退出就是平仓。paper 交易语义与现行 98/1/1/10/20/allowance100 不变。

启动完整核验及无R18基线资格对象的严格解释中，history-only 仓位仅在最新官方结果明确包含目标 token、Yes/No token 对与历史 known 市场的侧别绑定一致，且沿原 settlement 判定得到 RESOLVED/CLOSED、非 contested、payout=0 时解释归零。同 market id 不足以证明身份；缺失、替换、互换或重复/额外 outcome 均 fail-closed，且不得污染后续读取的已知 token 绑定。平局与正兑付只在官方结果已确认、且该 token 的 claim 按 inventory×payout（1e6/5e5）逐 atoms 与持仓精确相等、budget+Σclaim 逐 atoms 等于观测 collateral 时可解释为已收到；未确认、矛盾、未结算、额外持仓、数量不符或任一 atom 差异仍拒绝解释，不新增请求种类或客户端。启动已完整核清且仍满足R18资格的旧记录在同run后续观察复用原解释，不再重读其官方结果或重计旧claim；当前账户事实及本run新claim继续原fresh读取与现金核销。

无人值守本轮定义为“获限额限时的一次进程内运行，异常停新风险、无人自动重启”。成功首启和至少两轮不同市场的离线正路径必须可走；无风险后健康进程可继续，不能用全拒绝满足验收。异常/断网/关键输出失败/父失联/期限均停新增（仅[普通末检](#ordinary-delta)列举项分判）；允许有界同订单查询和已授权取消，不自动卖出/approve/转账。冷启动永不自动恢复；人工必须核对全部未知 hash/风险窗口损失及官方资金事实，新 run 不能抹掉旧 latch。

资金回收选择 MANUAL_PAUSE：首个需要回收的已结算持仓进入 WAIT_CASH，停止新增并告警，保留待兑付资产；人工另按原 SDK 或官网确认现金回读。不支持自动连续复投，不能把此能力命名为全天候自动赎回系统。未来如明确批准自动回收，仅可按既有 SDK 限定 route/target 承接，须另有可验证合同。

### 5.4 告警与证据

使用现有 supervisor 输出本地、固定 code 的停手/人工接管事件与非健康退出；无自由异常/raw响应/secret。告警投递失败也停新增。当前只离线 fake 告警接收者；未来无人值守实测须明确由谁在何处收到并接管，外部发送需另授权。拒绝屏障/缺结束证据保留异常，不靠告警成功代替账户对账。

## 5.bis 持久化、隐私与回退

| 数据 | 介质 / 边界 | 生命周期 / 恢复 |
|---|---|---|
| 受控启动/实际执行/结束证据 | 原新 run 目录的严格分版 JSON；只选白名单事实 | exclusive-create / 校验后追加，无 TTL/覆盖/补造/自动迁移；不是恢复可交易账本 |
| 同账户 live 拒绝屏障及 OS 锁 | 默认Mongo逻辑LiveRunGuard，同账户scope唯一主键；实际库/集合绑定以后批准，OS锁由T2冻结本host精确路径 | 启动前持久创建/读回，不按退出自动删除；无金融快照恢复；人工核对后另授权轮转，原屏障留档 |
| 风险、订单状态 | 唯一 Broker 内存；公开投影到上述事件 | 崩溃后 UNKNOWN/RECONCILIATION_REQUIRED，不重建100、不续签 |
| 未来完整恢复 | 默认Mongo；当前只有拒绝屏障契约，非自动恢复账 | 若需要再最小授权；本轮无DDL/DML/连接，不替用portfolio或UD集合 |
| secret | 仅原 keyring/内存/匿名管道 | 私钥/API/JWT/签名字节/RPC敏感URL/环境不进事件、屏障、报告或任务 |

chain/account 的固定公开绑定只记录其工程公开身份（L1）；官方公开行情 L0，与交易关联按 L1 管理。最小订单 hash/金额为授权范围内 L1 受控工程证据，不批量导出账户隐私。无 L3 落盘。data 被忽略不等于远程备份；回退是停止候选新增并保留原事实，不删除屏障/unknown/latch，不恢复旧 live binary 继续同预算。

## 6. 实现与正在运行候选隔离

当前 btc5m-baseline72-002：2026-11-19 12:12:10 至 2026-11-22 12:12:10 Asia/Shanghai；launcher56913/child56964，session proc_92911e09ac5f。受保护 binary=`data/reports/2026-11-19-btc5m-observer-runtime-fix/evidence/validate-v11/cargo-target/debug/polymarket-toolkits`，SHA256=`09ac37334c644c354c5565e5da3e3836815c14bb03161c44386966efaf91eca0`；control/observer/publiccfg 身份沿卡面原运行值保留。

T2 必须先区分已加载 Rust binary 与可能被当前 supervisor 以后动态导入的 Python 源码。优先在原 fork 源码工作、所有构建显式独立 target-dir，离线测试使用候选隔离配置/证据。会被当前 run 动态加载的源码在 paper 完成前不得编辑；必要等待，不改其加载行为、不用重启解冲突。不覆盖旧 target/binary/evidence，不变更当前环境/期限/配置/进程，也不重复启动 paper。旧14日 M0/M1/M2low/M3joint 冻结清单、参数、原研究制品逐项保护，不看中途评分。

本卡只新增两份文档。T2 才给原 BOT 内精确 allowlist、G3、最终源码映射与隔离验证命令；module 单测 colocated，主仓 tests 仅集成。禁止全仓重构、修改模板、依赖升级或 git destructive 操作。runtime 安全拒绝停动作及依赖分支，不换包装/工具/worker重放；可选诊断 OMITTED 不代替必需验收。

## 7. 风险与应对

| 风险 / 不确定性 | 应对 / 停止边界 |
|---|---|
| paper/live 相同模型不保证实盘成交和收益 | 同 core 对拍经济决策；实际成交单独核算；alpha 未证 |
| accepted/FILLED/settled 名称误当现金 | 数量、核算、链结算、兑付和提现现金分别证明 |
| cancel locked 或 late fill | removing 风险持续，原订单同 hash 查询；取消成功不释放至零 |
| 输出写失败、进程死于 hash/POST 边界 | 已持久拒绝屏障使冷启动停手；当前事实未知保留，不自动重签 |
| OS 锁只保护本 host 合作消费者 | 不宣称分布式/同UID安全隔离；真实授权指定账户独占，其他 host/非受控客户端不在可保证范围 |
| Gas、跳价、已发订单继续成交 | 单列费用与未决；20 是停止新增阈值，不能保证亏损封顶 |
| 人工回收慢、告警不达 | WAIT_CASH/STOP_NEW_RISK；不拿未兑付占用继续复投，无限恢复非目标 |
| 当前 paper 动态加载被污染 | 设计先隔离；不能隔离就等待到期，不动当前消费者 |

## 8. 备选方案

- 复制 paper core 到 live / 用 Python 决策下单：不选；违反唯一 Rust 模型与执行链。
- 直接令 live=true 或把 live 当 paper 现金：不选；绕过真实净额与未知风险。
- 给BOT专用venv增Mongo包、Rust driver、SQLite journal或新服务：不选；项目venv已有必要包可复用，本轮Mongo单文档拒绝屏障已满足最小冷启动模式，无须自动恢复账本。
- 全自动跨重启恢复/持续赎回：后续明确需求再做；不作为有人首单前置，也不冒称本轮已实现。
- 完全禁 live 然后宣布安全完成：不选；必须有离线可走的健康正路径及故障负路径。

## 9. 验收标准

按 SPEC §5 A-001–A-024 执行。核心是同核心决策、最终可能发送前重验、原实际执行增量、严格 live writer→supervisor→首次持久化→reader、互斥/冷启动/故障/人工回收。所有测试为离线 synthetic/fake transport/clock，不能以 fixture 冒充真实成交；不以盈利/成交数/新在线时长作为工程门槛。只重测本轮受影响路径，仍适用旧独立证据绑定身份后复用。

## 10. 落地与交接

T1 两文档静态一致性/引用/范围/hash → 主控 Gate → T2 独立 Design → Implement → 独立 Validate → 主控 Closeout。三独立文件到 Design Gate 必须齐备，但本阶段不得提前写 Design。唯一后续验收报告为 `data/reports/2026-11-19-btc5m-live-parity-and-operations/report.md`，必要原始 evidence/；本卡不写结果报告或任务镜像。之后主控分别申请有人工程首单、有人策略 pilot、无人小额验证；本卡不创建或启动任何真实阶段。

## 11. 开放问题

业务契约无须猜测的未决项。复用项目已有pymongo并选择“Mongo拒绝屏障、不自动恢复”，不要求用户为此选包。Design必须落实锁路径、Mongo逻辑映射/待批准部署绑定及耐久顺序、最终发送检查hook、typed live wire/schema与原字段映射、准确文件范围/G3、人工核对入口、隔离动态加载及可执行测试。真实账户/Gas预算/期限/告警接管/退出及生产Mongo部署授权是未来启动输入，缺失时live不启动，不阻塞本卡离线文档交付。

## 12. 来源

- [07-002 SPEC](../../spec/07_trading/SPEC-07-002-predictfun-live-foundation.md)、[Design](../../design/07_trading/DESIGN-07-002-predictfun-live-foundation.md)：actual facts、unknown、SDK。
- [07-003 SPEC](../../spec/07_trading/SPEC-07-003-predictfun-wsl-nonexport-signer.md)、[Design](../../design/07_trading/DESIGN-07-003-predictfun-wsl-nonexport-signer.md)：安全 keyring / 固定消费者。
- [07-004 SPEC](../../spec/07_trading/SPEC-07-004-btc5m-controlled-paper.md)、[Design](../../design/07_trading/DESIGN-07-004-btc5m-controlled-paper.md)：资金、期限、监督、SDK接线。
- [07-005 SPEC](../../spec/07_trading/SPEC-07-005-btc5m-phase1-correctness.md)、[Design](../../design/07_trading/DESIGN-07-005-btc5m-phase1-correctness.md)：phase1经济/clock/候选及v2。
- [07-006 SPEC](../../spec/07_trading/SPEC-07-006-btc5m-post-entry-observer.md)、[Design](../../design/07_trading/DESIGN-07-006-btc5m-post-entry-observer.md)：只读观察与水位，不扩 live。
- [当前源码线索评估](../../../data/reports/2026-11-19-btc5m-live-and-hybrid-assessment/report.md)：含2026-11-19官方公开规则链接；本卡重新静态定位源码，不把报告当实现答案。
- skills/data/data_interface/mongo_writer.py:9–21,31–53,69–109；skills/data/unified_data/local_mongo_adapter.py:8–33：只读核对依赖/职责，不导入、不读取凭据、不连接数据库。

历史参数化修订 V1.2：t_298e36df / Pascal Light；其参数化契约继续优先于历史固定示例。本轮RFC/SPEC V1.18 §R19仅冻结③需求；①②按R19.1复用已验未部署基线。R18及旧阶段状态保留各自历史时点含义，不覆盖本轮元数据；R17及既有行为不变，③无实现/验收或生产放行。

## 版本记录

| 版本 | 日期 | 内容 |
|---|---|---|
| V1.85 | 2026-12-28 | 配 SPEC V1.86 / Design V1.92；仅同步 07-010 V1.4 [普通末检差量](#ordinary-delta)，候审未生效，不改 R28-T15 或历史。 |
| V1.84 | 2026-12-27 | #6131 配 SPEC V1.85 / Design V1.91（R28-T15）。R28.1、R28.4 按消费者裁定历史相关性；无净移出。Run 5029 仅审 #6101 修订后、#6131 修订前的三件（t_912aeaf3），不覆盖本版。 |
| V1.83 | 2026-12-27 | #6101 配 SPEC V1.84 / Design V1.90（R28-T14）。R28.1、R28.4 仅修订 10/05/07/09 取证，替代单入口必达指定码解释，不改资格、资金、拒绝顺序或旧裁定。 |
| V1.82 | 2026-12-24 | 仅管理同步 SPEC V1.83 / Design V1.89，政策正文不变。run4935 PASS 仅及原两件政策，本件原 V1.81 SHA256 `da9365273e69f4bfd414e5f30248cae5ce7079d9965255ba3eb21abda76c7676`；不覆盖新字节或设计。 |
| V1.81 | 2026-12-24 | #5818 配 SPEC V1.82，Design V1.88 待同步。仅 232827 封存、实测开账及有限读面；保留已知反证、新窗严格核账与 #5787。待独审。 |
| V1.80 | 2026-12-23 | #5787 配 SPEC V1.81 / Design V1.88；仅将实际接入和 API 交易权限核验后移至上线前，不改运行拒绝和生产授权边界。 |
| V1.79 | 2026-12-23 | #5782 配 SPEC V1.80 / Design V1.87；仅管理性同步，不改 run4906 所审 R28 政策，不改判 run4908。 |
| V1.78 | 2026-12-23 | #5780 配 SPEC V1.79 / Design V1.86；仅管理性同步，R28 与 run4906 所审 V1.77 语义不变，非实施许可。 |
| V1.77 | 2026-12-23 | #5778 配 SPEC V1.78；R28 限直接 232827 一次有人接管，独验历史整批、当窗核绑定和反证，取消后继继承。Design V1.85 待 T2 对齐，未放行。 |
| V1.76 | 2026-12-22 | #5772 仅改 R28 专项来源并集件数；配 SPEC V1.77 / Design V1.85，未独审。 |
| V1.75 | 2026-12-22 | 仅管理同步 SPEC V1.76 / Design V1.84；不改 run4901 所审政策，不代表新字节或 Design 已审。R28.2 的待独审是提审时记录。 |
| V1.74 | 2026-12-22 | #5767 配 SPEC V1.75；R28 仅 232827 专项以一次声明与有限承接替代页面证明，机器与发送门不减。Design V1.83 待同步；旧独审不覆盖本版。 |
| V1.73 | 2026-12-22 | 仅管理性同步 SPEC V1.74 / Design V1.83；不改 run4897 独审的 RFC V1.72 / SPEC V1.73 语义。R28.2 的待独审为提审时记录，不代表 Design 已审。 |
| V1.72 | 2026-12-22 | #5760 政策修订配 SPEC V1.73；仅 232827 历史整批封存、当次核验与有限人工承接。Design V1.82 待同步，不是当轮签认或放行。 |
| V1.71 | 2026-12-22 | 仅管理同步 SPEC V1.72、Design V1.82 及接管 HOLD；不改变 #5756 签收的 V1.70 政策，不放行实施。 |
| V1.70 | 2026-12-22 | R28 配 SPEC V1.71；限域修订 R18/R27 历史取证与事故核验入口，承接本次人工废单，保留缺证 HOLD。Design 未同步，非实现或授权。 |
| V1.69 | 2026-12-21 | R18 边界最小指向修订（不改 R18 现行语义）：t_7fe32a05 仅在 §R18.2.2/§R18.3 追加 RFC-07-009 指针；跨重启持久证明与持久化载体仍须该修订单独获 Pascal 放行。配 SPEC V1.70；仅文档，无实现/验收/生产变更。 |
| V1.68 | 2026-12-12 | #5100 R27.4f：仅同次 SEED 取证、单一 v6c 与 G6 差量；配 SPEC V1.69 / Design V1.81。旧失败和独验不变。 |
| V1.67 | 2026-12-11 | #5008 仅同步受限分层与探针接线授权；配 SPEC V1.68 / Design V1.79。36原node计划30入口＋6真实组件，等强未证不删；本卡仅文档，block交主控，不complete。 |
| V1.66 | 2026-12-11 | t_c28bdd07 principal 限域增补：仅 v6 同 ELF 对按完整实测输入唯一选择预固定旧/新 manifest；仅测试叶一次真实委派 synthetic POST 后经原 adapter 形成 Unknown 并到期必拒。配 SPEC V1.67 / Design V1.78；仅文档，生产 HOLD 不变。 |
| V1.65 | 2026-12-11 | 计划到期立即停新增，仅原生完整核清才可正常封存；后继仍独立批准。配 SPEC V1.66 / Design V1.77，run4554 不改判。 |
| V1.64 | 2026-12-11 | 当前 R27 只准严格直接 E/N；故障接管成功预期退役。见 SPEC V1.65 / Design V1.76，未实施、未验收。 |
| V1.63 | 2026-12-10 | 配SPEC V1.64/Design V1.75，仅同步Pascal已批公开test_rr27_public_cash_pending_current_entry四参数共用单条COMPLETE/NONE精确断言例外，另保旧合法INCOMPLETE分支回归及全部原保护；双ordinary均受live_events.rs影响，按原recovery-m2-v1 fresh/create-new重绑。run4539 REVISE/open0/1/0及comment4944保历史；仅静态契约同步，工程INCOMPLETE_NOT_FOR_RELEASE、生产HOLD。 |
| V1.62 | 2026-12-10 | 已批M2差量同步，配SPEC V1.63/Design V1.74：统一末次对账/FINAL持仓且保零赔原始审计；完整估值COMPLETE/NONE不等于cash_complete，launcher只兼容严格CASH_PENDING组合。原11路径加live_events.rs、受影响create-new普通候选及真实.d/manifest/身份重绑；原会计/严格reader不改。run4537墙钟超时、41PASS/1FAIL开发子集及旧失败保留；仅三文档，非Gate/动态PASS或生产许可。 |
| V1.61 | 2026-12-10 | Pascal确认下仅M1/M2集中修正，配SPEC V1.62/Design V1.73。人工回源G0–G7/ordinary原字段、reason、发布/CAS/读回/dispatch阶段与新增控制分列；冻结cfg(test) PredictFunTrader关联构造器完整类型与bot调用，不扩未来文件/生产可见性。D6.5唯一ledger保CL1–6及静态设计/动态NOT_RUN/历史未证三栏，run4525候选/run4526 REVISE与所有旧结果保留；仅三文档候选，非Gate PASS/开发或生产许可。 |
| V1.60 | 2026-12-10 | 按Pascal已批准分层收敛，配SPEC V1.61/Design V1.72：A固定历史成功不支持且UNPROVEN，B原wrapper共用段与C当前真实E→N→直接后继分验；M2合法S2＋原两发送A2、共同raw/原writer/原ACK及完整CASH_PENDING四case选定为planned。D6.5唯一ledger/G0–G7原断言保留、精确未来范围待原独立Gate/主控签收；本卡仅三文档，无实现/制品/业务实测。旧结果、四卡依赖及生产NOT_AUTHORIZED / HOLD不改。 |
| V1.59 | 2026-12-10 | Pascal“同意纠偏和修改”下集中纠偏，配SPEC V1.60/Design V1.71；校正CASH_PENDING真实原因域/接管字段，原finalizer结束步骤及store/reader投影；公开basis路由与history-only transport反证收窄M1/M2缺口。未完成全正链设计，保存增量并blocked，非Gate候选；旧finding计数、FAIL/ERROR/NOT_RUN及所有安全边界保留。 |
| V1.58 | 2026-12-10 | 同卡有界续修，配SPEC V1.59/Design V1.70。Pascal“同意 继续”/comment4906选择不读私密历史payload；补M1逐参数原断言/consumer/公开producer止点，独立ordinary manifest；纠正M2合法seed与本轮accepted有序合并D恰4而非四新发送。M1/M2未定不再done交候选，记CLOSURE_DOCS_BLOCKED_M1_M2；旧run4521、run4522 REVISE及原FAIL/ERROR/NOT_RUN保留，图/源码/制品/生产权限不扩。 |
| V1.57 | 2026-12-10 | t_22f51117按Pascal“好的 请尽快完成”/comment4900一次性收敛R27.4c六项验收/安全材料合同；配SPEC V1.58/Design V1.69。更新当前范围/来源/已落盘基线，不重做hook/v3；冻结loader原node仍NOT_RUN，retry同生产消费者替代及R3/018通用命题映射不代签历史回放。公开输入不足/等强度未证逐项DECISION_REQUIRED；仅三文档候选，held Gate待主控核候选，非实现/独验/业务/生产PASS。 |
| V1.56 | 2026-12-10 | t_ad10b739依comment4888已知情授权同步R27.4b：receipt后原stage前单次cfg(test)hook、非test零行为差量证明、5源码路径及固定recovery-v3五制品闭包；配SPEC V1.57/Design V1.67。旧24路径/两Python测试/单叶阶段不累加，v2/v1及旧失败只读；已有自测与剩余必需验收分列，待fresh独立静态Gate/主控签收，不构建、不解锁、账户/生产HOLD不变。 |
| V1.55 | 2026-12-09 | t_9390954d依Pascal comment4867批准，R27.4a同步恢复槽失败原子性、有限release重复消费者及recovery-v2双制品闭包；配SPEC V1.56/Design V1.64。仅原23路径加必要recovery，原断言/业务/风险及未完验收不减；旧run4500仅修前PASS，当前待独立delta Gate，本卡动态NOT_RUN、账户/生产HOLD不变。 |
| V1.54 | 2026-12-09 | t_afe924aa依Pascal重锚授权同步R27.3b：L1固定单hash归档完整入口/完整D与入口exact负控，L2多未决原始约束及实际消费者/明确止点，非等价覆盖；澄清旧无LF/新单LF与来源身份，配SPEC V1.55/Design V1.63。业务终态/风控/生产权限不变；新候选待独立Gate，旧REVISE不改判。 |
| V1.53 | 2026-12-09 | t_29b1af2a T2管理性同步，配SPEC V1.54 / Design V1.61；仅版本/互引/阶段状态，已独审T1.x业务不改。工程设计READY_FOR_INDEPENDENT_GATE，非Gate/业务PASS；保留run4491阻塞历史，not-found/403/账户及生产HOLD。 |
| V1.52 | 2026-12-09 | t_19ec827e T1.x，配SPEC V1.53：R27.3a裁定在原native边界核旧accepted约束，最小机器结果/摘要绑定，不要求全snapshot贯穿、不预设Q1/全链升级；明确恢复专用严格表示/旧端fail-closed及正常路径兼容。not-found/403仍独立HOLD。旧Design V1.60只读未同步，旧阻塞/失败保留，仅待独立文档审查，非业务/生产PASS。 |
| V1.51 | 2026-12-09 | t_29b1af2a/run4491仅T2管理同步，配SPEC V1.52/Design V1.60；R27业务仍冻结于V1.50，旧历史保留。Design已承接A窄修、逐文件闭包与RR27映射，B成功投影/原约束传递及not-found能力阻断，不签完整Implement READY；业务NOT_RUN、账户NOT_ESTABLISHED、生产HOLD，不创建下游。 |
| V1.50 | 2026-12-09 | t_91b0e3ea仅T1 R27，配SPEC V1.51：冻结A严格UNKNOWN观测对、B精确hash机器当前核清/受限只读取证、C发布启动独立闭环；校准R26已验候选范围及真实接缝缺口。旧87帧/OUTPUT_INVALID/三false与403阻塞不改；Design V1.59未同步，业务NOT_RUN、账户NOT_ESTABLISHED、生产HOLD，仅交主控独立T1 Gate。 |
| V1.49 | 2026-12-08 | t_d48add72仅管理性同步：对应SPEC V1.50/Design V1.59；run4482 REVISE/R26-MANUAL-GATE-01转新独立Gate，Design补T1既有真实保护读取，不改T1业务/旧历史。人工差量planned/NOT_RUN，账户NOT_ESTABLISHED、生产NOT_AUTHORIZED / HOLD；最终SHA在Kanban。 |
| V1.48 | 2026-12-08 | t_492c3e40仅T2管理性同步：对应SPEC V1.49/Design V1.58，更新来源/阶段及交接，T1 V1.47业务语义保持，旧版本记录不重写；人工差量planned/NOT_RUN，待独立Design Gate，账户NOT_ESTABLISHED、无生产授权；最终SHA在Kanban。 |
| V1.47 | 2026-12-08 | t_7fc0d9be仅RFC/SPEC T1，配SPEC V1.48：按已批准评估§0解耦人工/3与统一N/E历史前置；冻结共同安全首检/激活前复核、attempt/后继一致、直接B及0942同形正控。N/E严格、当前机器反证/真实硬停、K0/R/B/路径/锁CAS不放宽；旧PASS仅旧范围，Design V1.57只读待T2，本差量planned、账户NOT_ESTABLISHED，无生产操作。 |
| V1.46 | 2026-12-08 | t_c837f5cf仅R26-GATE-01：保留写前路径门，改冻真实可达的CONTROL_CHANNEL_BEFORE_NATIVE_CONTEXT_READ及PRE_NATIVE_CONTROL_CHANNEL_EXIT；同步SPEC V1.47 / Design V1.57、原producer/普通ELF/collector→资格→新轮三槽正控。7+7/4及资金/保护边界不扩；0942缺证拒绝，run4470 REVISE保留，fresh独立Gate与业务验证planned，非实现/生产PASS。 |
| V1.45 | 2026-12-08 | 主控同步用户已确认的7生产+7测试最小闭包与Design V1.56状态/来源指针；配SPEC V1.46，原5文件与4–8小时仅初估历史。0942继续缺证拒绝；独立Design Gate待签收、Implement行政HOLD，非业务/生产通过。 |
| V1.44 | 2026-12-08 | t_ad11d771仅T1.x路径纠偏，配SPEC V1.45：澄清PROJECT_ROOT/report_root/CLI evidence_root/context四层，CLI默认与显式等价均含/evidence；冻结started_at的UTC+08日期、真实child manifest及durable写前拒绝/原终检。取代原R26路径含混表述，不改0942失败、账务、资格/风险或5文件/工时估算。Design V1.54仍只读待承接，独立路径复核及主控T1 Gate后才可考虑原T2；无实现/业务测试/账户/生产通过，原57/57仅历史。Asia/Shanghai（UTC+08:00）。 |
| V1.43 | 2026-12-08 | t_6c980347仅T1：R26按最新可重复重启目标取代固定旧run/单次后继范围，冻结正常/严格交易前早退、规范路径写前拒绝、每轮批准与防重放、K0/B和保护状态不变；配SPEC V1.44/RR26-01..12。按最新收敛要求给5个既有生产文件/170–310行及测试另计的初估，不建系统/平台。Design V1.54只读待T2，历史FAIL及0942未完整账务原样保留；未实现/业务测试/账户/生产通过。Asia/Shanghai（UTC+08:00）。 |
| V1.42 | 2026-12-07 | t_4421da0f仅T1：R25.3e冻结严格Current FINAL有限年龄放宽、生产写前/原controller同一纯判定及TOCTOU边界，配SPEC V1.43/ST25；对齐已验容量基线，旧失败/来源保留。Design V1.53只读待T2，本轮未实现/业务测试/账户或生产通过。日期时区Asia/Shanghai（UTC+08:00）。 |
| V1.41 | 2026-12-06 | t_16a6afba/run4446仅Current容量：R25.3d以已绑定完整声明推导非零去重历史token边界，配SPEC V1.42 R25.2e.4；保留旧Strict32、全部风险/资源预算及Current既有离线/本地通过。本次仅RFC/SPEC冻结，Design/实现/独立Validate待续，账户和生产HOLD不变。 |
| V1.40 | 2026-12-04 | t_0661b7ef/run4414续接：Pascal批准comment4662收敛，撤销旧款自动归属继续义务及B-N25-01本轮必需性，非producer补齐；正常本轮交易/严格claim继续，无法解释现金在成功credit前原门停新增、无X。配SPEC V1.41 / Design V1.52严格schema与最小闭包待主控Gate；无实现/业务测试/账户/生产通过。 |
| V1.39 | 2026-12-04 | 历史t_0661b7ef/run4413 T2仅同步状态/来源：SPEC V1.40 / Design V1.51记录B-N25-01旧窗到当次现金腿的权威producer缺口；新schema/allowlist未冻结，不能派Implement。T1已核收信任政策/K0/B/R、取消13完整proof前置及N25要求不变；无业务/账户/生产通过。 |
| V1.38 | 2026-12-04 | t_dbf0157b T1：R25.3c取消本轮旧13完整付款三读/批准/seed硬前置，改当次资金终态+有来源有限人工接管；迟到旧款不入新PnL/额度且不可归属停新增。SPEC V1.39同步，Design V1.50只读待后续；direct/helper/四pin本地PASS及旧FAIL保留，无实现/账户/生产通过。 |
| V1.37 | 2026-12-04 | t_72c25545/run4406：仅补R25.3b标准direct CTF三腿及原证明合取；真实4694431原函数级native RED为Ok(None)，非REDEMPTION_LEGS。SPEC V1.38 / Design V1.50同步；继承helper/四pin已落地，13定位齐但真实完整cash proof未做；仅active cold、code原预算内，不放生产。 |
| V1.36 | 2026-12-04 | t_11c5250f/run4396：纳入真实helper owner终结事件、串行请求及delta付款语义；经济归属不追物理atom标签，完整竞争/唯一/守恒不变。SPEC V1.37 / Design V1.49同步，B-01设计闭合；仅cold历史code核验方法窄增量且不增总预算，无候选Rust PASS/生产许可，R1及旧RED保留。 |
| V1.35 | 2026-12-04 | t_422ea9b6/run4394：真实7份完整receipt原private函数级native RED；R25.3a冻结批量归属唯一性/完整竞争/不可重复核销与不可证明边界，SPEC V1.36同步。原本地落地PASS保留，Design V1.47只读待T2；仅交Design，不放Implement/生产，不搜索其余6条。 |
| V1.34 | 2026-12-03 | t_025181c7/run4379：按Pascal新授权补指定付款块的有限历史核验、完整输入/三读绑定原则；SPEC V1.35 / Design V1.47同步。取代原冷证据取得缺口而非付款标准，不恢复U/全历史路线；run4378 BLOCK、run4377局部候选与旧模型来源保留，非业务PASS/生产许可。 |
| V1.33 Design指针/阶段同步 | 2026-12-03 | t_c2cc71e7/run4373：仅将Design来源指针同步V1.46 R25及真实阶段状态；T1独立Gate复用run4372，RFC/SPEC R25行为不变，旧草案fallback provenance不追认。Implement仍待主控Gate，生产NOT_AUTHORIZED。 |
| V1.33 | 2026-12-03 | R25：按Pascal新授权冻结启动实测K0的新轮百分比止损、整数bps与向下精度、B独立、mode/duration原框架复用、首读后一次物化及旧/新配置隔离；SPEC V1.34同步，Design V1.45未更新。只做RFC/SPEC及静态检查，旧失败不改判，实现NOT_RUN、生产NOT_AUTHORIZED。 |
| V1.18 Design指针同步 | 2026-11-26 | t_edbfef11仅把对应Design/阶段元数据机械同步为V1.18 §R19.1–R19.9；下方RFC/SPEC阶段历史记录保留，R19需求语义及D19验收不改，Implement仍须主控Gate。 |
| V1.18 | 2026-11-26 | R19仅③RFC/SPEC：复用①②已签收未部署基线；冻结原REST脱敏计数、显式route/bucket/caller、单进程APP共享预算/头部权威性、多窗/并发/取消/429reset、controlled首次poll同步准入和D19-01–08。Design仍V1.17 R18、③待下一阶段；不改代码/测试/阈值/生产状态，不冻结④。 |
| V1.17 | 2026-11-26 | R18仅第①项：依Pascal决策冻结启动完整核验、已最终结算且现金账务核清的同run内存历史基线，免周期重读旧订单详情及官方解释；保留fresh当前账户、全分页matches/已知冲突保护与本run结算。替代未实施TTL及永久不可修订/全字段逐轮修订检测前提，同步SPEC资格和D18验收；仅两文档，无代码/业务实测/生产变更。 |
| V1.16 | 2026-11-24 | R17 Light窄修订：已知accepted完整事实与真实缺失分责，签名expiry及固定双时钟120s尾查、保留原Final/风险与硬stop；仅三文档增量，无源码/业务运行/上线。 |
| V1.0 | 2026-11-19 | 冻结live经济parity、实际账务证据、两种值守及最小冷启动拒绝/资金回收边界；研发与真实动作分离，保护当前paper和冻结研究 |
| V1.1 | 2026-11-22 | R2 窄纠错：§5.3 明确 supervised≤6h/unattended≤24h 共用判定、实际 cost+reserved≥10u 黏性停止并原 drive 安全返回，以及最新官方/历史 token-side 严格一致后才解释零兑付；不改经济额度、paper、事件版本或运行授权。 |
| V1.2 | 2026-11-22 | 公开 run JSON 参数化（Light）：新受控入口以 controlled_run={budget_usdt,duration_seconds,operations_mode} 与本 run 的 order/limits 冻结全 run 金额与时限，C0/loss/caps 取本 run 值；legacy 缺省与历史记录保持原值。不新增经济授权、真实交易许可或恢复语义。 |
| V1.3 | 2026-11-22 | R7 Validate 文档校正（MINOR-1/2）：§5.2 C0 改为取本 run 冻结预算（legacy 98，早期 100 仅历史示例）；预算/caps 行号指针更新为 live.rs:746–754、taker.rs:419–436、live_control.rs:386–395；常量/上限指针一并校正为 live_accounting.rs:30（MIN_ORDER）、32（BUDGET_C0）、34（MAX_ORDER）、38（MAX_TOTAL）、40（MAX_LOSS），taker.rs:429–436；不改代码/额度/授权语义 |
| V1.4 | 2026-11-22 | R12 窄修订：预算须逐 atoms 等于启动时观察到的 collateral（budget_usdt 支持≤18 位小数的十进制字符串、按 atoms 精确映射，不截断、不容差；±1 atom 即启动前 CASH_BUDGET_MISMATCH 拒绝）；不改经济公式、额度、授权或运行语义 |
| V1.7 | 2026-11-23 | R13 窄修订：确认的正兑付 claim 在官方结果已确认后，按官方结果的 claim_value_atoms 与已兑付份额核对；claim 未确认前不入账为现金 |
| V1.8 | 2026-11-23 | R13b 窄修订：官方结算先到、精确 claim 后到的顺序下，本 run 内允许把该精确 claim 清回 READY；差 1 atom、结果未确认、foreign token 仍停窗 |
| V1.9 | 2026-11-23 | R13c 窄修订：claim 先判定后入账（账户读回只记为已证明待兑付，已确认官方结果逐 atoms 精确相等才入账为现金）；canonical reader 与 Rust 侧对同一合法流给出一致结论（已兑付持仓不进终态 positions、reader 观察 CASH_CONFIRMED 后不再视为停窗） |
| V1.10 | 2026-11-23 | R13d 窄修订：reader 收到 payout `CASH_CONFIRMED` 且该等待由 `CASH_PENDING` 造成时同步解除 `stopped`（其它原因停止仍黏性，并以 producer→reader 双用例覆盖续单与反例）；逐 atoms 预算门等指针改为符号锚定（`seed_predict` 的 `cash_matches_budget_and_claims` 不等即 bail `CASH_BUDGET_MISMATCH`，行号仅辅助）；移除 `live.rs` 未使用的 `cleared_waits`；不改经济、额度或授权语义 |
| V1.15 | 2026-11-23 | R16 T1：对齐 R15/R13/R14 已验基线；冻结兼容拒绝诊断、R15 三 minor 闭合、本 run 精确 claim 与600s/deadline有界 WAIT_CASH 续驱动及新测量/验收定义。仅 RFC/SPEC，不表示实现或部署；R15 原卡历史结论不变。 |
| V1.19 | 2026-11-26 | R20 RFC/SPEC按Pascal最新范围冻结：仅非原子现金逐腿floor候选与原settled逐atoms核对、双消费者及D20-01–02；撤回本卡未签收的expiry/市场终态新闭合分支；Design/实现/独立验收待下游，不授予重启。 |
| V1.20 | 2026-11-27 | R21 RFC/SPEC：冻结单一旧窗口的下单前异常退出证明、旧 C0 下两次新鲜完整原生只读、原 activation/全 guard CAS/单次交接与 D21-01–07；原证据不改，不授权运行或恢复实盘。 |
| V1.21 | 2026-11-28 | R22：仅对本 run 已闭合成交的精确 REST/链持仓差异增加 120s 只读复核；冻结逐 atom 恢复、硬停优先、R3/R16 不变及 D22-01–07。 |
| V1.23 | 2026-11-28 | 冻结最终恢复范围：保留原事故与已实测的 C 段单笔独立派彩；其余组合按原规则保护性停机。资金来源、时限、独立验收和实盘 HOLD 不变。 |
| V1.22 | 2026-11-28 | R19 第③项保持暂停。D22-05 以当前原请求路径的 typed HTTP 429 和原读失败计时验收，不要求共享额度、冷却或配额排队，不加重试、不延时、不凭缺证恢复。 |
| V1.24 | 2026-11-29 | R23：冻结可复用读中断旧窗资格、声明及逐笔来源、独立资金锚和原双读/guard 交接；锚例 discovery-only，不追认旧审计或实盘恢复。 |
| V1.25 | 2026-11-30 | §R23.4 DRAFT / NOT EFFECTIVE：仅 1d6a 一次性等风险准入；旧风险上界、旧单截止、原双读、独占交接和原发送门；通用 R23 与历史裁定不变。 |
| V1.26 | 2026-11-30 | §R23.4 仅纳入 Pascal 对 1d6a 的历史阈值裁定及其证明边界；风险承接、原预算、原准入仍须核验，NO-GO/HOLD 不变。 |
| V1.27 | 2026-11-30 | §R23.4 按 Pascal 批准替换仅 1d6a 的启动现金等式；原双读、预算、风险、其他窗口和历史裁定不变，DRAFT / NOT EFFECTIVE。 |
| V1.28 | 2026-11-30 | §R23.4 区分 1d6a 原读外围块和独立归档观察，明确最先缺失的现金锚覆盖；原判据及 NO-GO/HOLD 不变。 |
| V1.29 | 2026-11-30 | §R23.4 纳入 1d6a 历史启动锚的逐腿等价证据，区分封存前缀与未来逐槽取证；NO-GO/HOLD 不变。 |
| V1.30 | 2026-11-30 | §R23.4 仅 1d6a：计时外经独立验证的 finalized 检查点承接长段，在线双槽各验短尾；旧裁定、NO-GO/HOLD 不变。 |
| V1.31 | 2026-11-30 | §R23.4 仅同步 run 4273 的同槽计量与 native 接缝修订来源；未改证据、准入或风险判据。 |

## R20：冷启动 NON_ATOMIC_CASH 的最小现金计算修复（2026-11-26，需求冻结）

### R20.1 当前修订、事实与有限替代

本节及 [SPEC-07-007](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md) V1.19 §R20.1–R20.7为本次现行需求；旧尾注和旧版本行保留其历史阶段含义。对应 [DESIGN-07-007](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md) 当前仍V1.18 §R19，R20由既有下游t_0722b40a落实。本节按Pascal最新授权收窄本卡未签收的R20草稿：仅修cumulative及必要直接调用点，不重构/重命名/迁移，不新增模块、运行时、框架、配置或错误码族；不新增闭合证明分支。

事实源：[根因报告](../../../data/reports/2026-11-26-btc5m-history-not-closed-root-cause/report.md) 及同目录 `evidence/venue-order-matches.json`、`chain-orderfilled.json`、`root-cause-arithmetic.json`、`poststop-read-{1,2,3a}/summary.json`。run `btc5m-live-4d633f8696984a73` 的 Accepted 订单 `0x48a26f35ecf5651d1409958c7fc0aacd2f453c621ed9b0213bce6f6a2d06baef` 有两腿真实成交；现金 `999399999999999999`、gross shares `2629999999999999999`、share fee `52599999999999999`、net shares `2577400000000000000` 均为 atoms，现金币种 USDT。原声明移除后变为 UNEXPLAINED_HISTORY，不能删声明逃避该成交。

静态源码及保存的整数重放证明：两腿输入会在`fills.rs::cumulative`的非零余数拒绝分支失败，经`read_order_execution`错误降级进入`startup_history`的HISTORY_NOT_CLOSED/native exit 4。原生记录只捕获外层错误，未捕获原生细粒度NON_ATOMIC_CASH，故这是源码+数值定位，不是排除所有并存条件的运行追踪。同时，正确CTF Exchange的`getOrderStatus`为`(false,1)`，不是链上关闭；另一neg-risk路由`(false,0)`与本单无关。市场RESOLVED/CLOSED、任务给定签名已过期均不升级为Final证明。

数学措辞澄清：价格 `0.38` 本身可精确编码为 `p=380000000000000000`；不能整除的是份额 atoms 与价格 atoms 的乘积换算为现金 atoms 的结果。此澄清不改变已确诊的 NON_ATOMIC_CASH 故障链，不把有效成交认作非法小数。

R20只替代“非零余数本身即拒绝”的现金计算条件；原settled其余拒绝条件全部保留。SPEC §R17.3/D17-03、closure/Final、remaining=1、签名过期/nonce/市场状态的判定一律不改。主控已核实引入来自2026-11-13 commit `0b8b310`（07-002）；今日①仅抽取startup_history文件未改语义，本卡不重复追查归因。

### R20.2 权威金额与非原子成交决策

1. 订单实际 gross cash 的第一权威为正确 chain/deployment/exchange、该账户原订单的成功 canonical 回执中的完整 ABI `OrderFilled` 金额，并须被同回执 collateral/CTF 实际转账独立印证。BUY 取 makerAmountFilled 为现金、takerAmountFilled 为 gross shares；SELL 相反。事件资产 ID/owner/hash/token/side/market 均须正确；不是任意同 tx 事件或余额变化。topic0 `0xd0a08e8c` 仅是报告中的前缀，不能据此取代完整 ABI topic 校验。
2. 第二层为官方明确给出的逐原子结算金额：若存在，必须与上述链上事实精确相等；冲突即拒绝，不能按优先级静默覆盖。当前 `ApiLeg` 只有 amount/price/fee，没有独立现金字段，不虚构该字段、接口或新 provider。本次不增加无链证明的官方现金 fallback。
3. `q*p` 的整数商仅为报价导出的核对候选，不是支付事实。令 `S=10^18`，逐腿宽整数 `q_i*p_i=S*f_i+r_i`、`0<=r_i<S`；有成交时必须计算 `f_i=floor(q_i*p_i/S)`，保留余数含义，不用浮点、不四舍五入、不先合并余数再 floor。`r_i>0` 不是非法成交；`r_i=0` 也不能豁免链上证明。候选金额与实际金额必须分清来源，未验证候选不得以 Known 支付/可用余额对外使用。
4. 本次支持当前精确十进制报价及逐腿floor规则：原settled逐tx检查本单有效腿`sum(f_i)`与事件现金精确相等，gross shares/fee相等，并核对实际转账净额。全部通过后，数值已被权威实额印证，允许沿原字段/数据流记账；不要求新增事件金额存储、改变settled返回类型或重构数据流。无唯一腿对日志映射时沿原同tx完整集合比较，不虚造配对、不跨tx抵销。差任意1 atom仍拒绝；来源规则不符时不得反改候选求等。
5. 只允许“计算 floor 候选 → 原独立链核对 → 以链上实额记账”；禁止仅删 NON_ATOMIC_CASH 后把 floor 直接视为精确实额，禁止链上值同时充当唯一 expected/actual 而取消报价/数量/费用/转账的独立核对。缺 tx、receipt、fee、完整分页或数量稳定性时保持 Unknown/Unproven，冲突沿原拒绝路径；不得报零、完整或释放风险。正常完整零成交沿原零账务规则，不伪造空 OrderFilled。

真实两腿的 `(f,r)` 分别为 `(132822872628722271,600000000000000000)`、`(866577127371277728,20000000000000000)`，对应链上现金逐 tx 精确相等，因此不能仅因余数而拒绝。把任一 tx 现金增/减 1 atom、把 fee 或实际转账增/减 1 atom，都必须不完整/拒绝。另有合成边界：两腿各 `q=2,p=380000000000000000` 时逐腿 floor 合计 0，合并后 floor 为 1；只能取前者作候选，但这不宣称该微量交易获准实际下单。

### R20.3 闭合语义完全保留

Final 仍表示本单最终可记账成交数量已封闭且不能再产生新增执行，不表示“requested 全成”。实际历史接受仍须 `pages_complete && accounting_complete && closure==Final`；请求数量不补齐、净库存不抹零、未执行余量不记作成交。原完整 FILLED/终态+固定块过期/正确路由关闭或 nonce 失效的合法分支保留，不对一般订单新增市场终结前提。

不新增expiry+市场终态联合证明，不把OPEN过期、remaining=1、市场结束、零仓、min_net_shares达标或金额吻合变成Final。原`closed()`与`read_order_execution`的组合判定原样保留，精确分支复述见SPEC §R20.5；完整成交或原合法终态证明仍可按既有规则Final。算术修复后若原关闭证明不成立，历史读取仍以HISTORY_NOT_CLOSED拒绝，属于预期结果，不是放宽闭合的理由；OrderFilled成功只证明该部分成交，不证明整单或当前账户闭合。

### R20.4 双消费者、不变项与验收

`btc5m_reconcile` 和交易二进制共享原 crate：必须共同采用同一金额来源、floor 核对、费用/净额、closure 语义，并从同一候选源码重建两者；源文件/二进制身份、原 selector/pin 的一致性由 Design 落实。不得只修 reader、只修交易子进程或用旧 reader 配新交易 binary；未完成双消费者核验不能认为冷启动链修复已交付。

不得放宽 `settled()` 的回执成功、transactionHash、canonical block hash/number 与固定块界限、每条 log 的 removed/tx/block/logIndex 身份、完整 ABI topic/emitter、实际 USDT/CTF 转账、事件金额/资产/fee 及净额核对；身份/代币/市场/路由绑定、分页/数量稳定性、未知历史 hash、预算/损失/敞口、10s 新鲜度、Final/风险释放条件、sticky stop、fail-closed takeover 均保留。只读修复不签名、不下单、不撤单、不补余量、不 claim/转账、不写 DB/guard/activation、不变更长期调度。

可执行验收收窄为SPEC §R20.6 D20-01–02：至少一个非原子正例与一个链上现金错配反例，复用已有测试文件/Scenario，必要边界在同一用例参数化，不新增平行框架、不扩大套件时长；既有回归按受影响路径复用。正例必须区分结算通过与历史Final；不得强迫真实remaining=1历史成功。实现者自测与独立Validate分开；本卡只做文档静态核验，不声称Rust测试或账户修复PASS。

### R20.5 风险、阶段与授权分离

本次算术修复需求closed、范围内open为空；独立未决事项为真实历史单Final及旧窗口恢复资格，均不阻塞本次最小修复，也不授权实现者解决。Design只落实最小调用点、精确allowlist/G3、既有Scenario和双binary身份；如需新增模块或改closure才可实现目标，先停止报告缺口/最小选项，由Pascal裁定。需要重建两二进制时沿用原命令并保留`--locked --offline`，不覆盖已发布旧制品；本卡不构建。

旧窗口 OUTPUT_INVALID 已由独立事项修复验收，见 [报告 §12](../../../data/reports/2026-11-26-btc5m-execution-facts-output-fix/report.md)；不修改 Python 观察者或重做该问题。本卡/后续工程修复通过均不等于可重启：仍须原受控入口 fresh 双读、独立验收、主控明确核对；旧窗口恢复资格另行裁定，旧 stop/guard 不解除。Pascal 对修复的同意不变成交易/生产写入授权。本阶段无账户/API/凭据访问，无 Design/代码变更，无真实或模拟交易。

<a id="r21"></a>
## R21：指定窗口下单前异常退出的受限恢复（2026-11-27，需求冻结）

### R21.1 决策与范围

仅在操作者另获原授权、重新调用原固定 `scripts/start-btc5m-live.sh` → `tools/predictfun/btc5m_launch.py` 时，允许一个**已证明在业务/下单路径之前异常退出**的旧窗取得下一窗口的对账资格。旧 run 不回 READY。本条只适用于 `btc5m-live-4d0577d73dee4106` 与旧交易制品 SHA-256 `06954cb544d700c5c18933018aca949d897e67182c5a28668a2cb9b8834e8543` 及其完整冻结身份的交集，不是针对 `PROCESS_FAILED`、`LIVE_CONTEXT_PATH` 或空日志/空事件的通用规则。具体判据见 [SPEC V1.20 §R21](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r21)；R20 及更早条款的当时阶段说明保留，R21 不改其业务语义。

### R21.2 事实、证据与 NO-GO

[冻结 intake](../../../data/reports/2026-11-27-btc5m-fact-incomplete-stop/evidence/pre-send-exit-recovery-intake.json) SHA-256 `a98ce32fa6b45395ed79f1e46e7dbccfc95e8ce07099ffdf8f4ea2833456e729`：保存了 16 项本地交叉检查、原证据路径/摘要及原 `btc5m_launch._stopped_window` 离线重放结果（exit 4 / `HISTORY_IDENTITY`）。[旧窗口](../../../data/reports/2026-11-27-btc5m-controlled-paper/evidence/btc5m-live-4d0577d73dee4106/ended.json) 只留一条带 stderr 标签的 `LIVE_CONTEXT_PATH`、零事件与 `PROCESS_FAILED`（launcher/child 均 1、无 signal/forced cleanup），审计仍 `INCOMPLETE`。既有 `btc5m_payout_recovery.known_ended` 的 `OUTPUT_INVALID`/child 0 特例不覆盖它，也不得扩展该特例代替本条。

只在同一旧账户、run、风险窗、授权引用、candidate digest、全量来源和制品身份均能从原件交叉绑定，且能按**该旧制品**的原生执行顺序证明 `src/main.rs::main` → `src/config/controlled_live.rs::read_live_context` 在加载业务配置、业务账户处理、签名和发送之前即返回路径错误时，才继续验证旧启动尝试/轮转、seed、原 public C0、保存的两次完整原生读及完整声明。绑定的诊断摘要是索引，不是事实替代；单条 stderr、空事件、余额相符、无挂单、后来修好制品均不能证明未发送。缺、错、歧义、截断、可疑后续活动或不能证实控制流，结论均为 **NO-GO**，保留原拒绝/接管，不用人工回填历史、伪造 final/audit 或制造通用例外求绿。

[已修制品绑定](../../../data/reports/2026-11-27-btc5m-fact-incomplete-stop/evidence/context-root-production-binding.json) 和独立离线验收 `t_6b2c9b97` 只证明新制品的规范路径门禁及其绑定，不重做构建路径修复，不用新制品反证历史，也不代表旧窗口可启动或当前账户已核清。

### R21.3 新鲜证明与原交接

历史资格只授予原 `prepare_account` 的入口。原账户锁及 guard 保护中，原 pinned reconciler 从第一读就使用已证明不变的旧 C0 与同一份原完整声明；保存的历史两读不能抵扣。两次分别为新鲜、完整且原生 exit 0 的独立只读；任一失败立即拒绝，不重试。两次都要按 atom 核对 `collateral = C0 + Σ confirmed claimed_win.claim_atoms`、显式零挂单/零持仓、原 Gas 门槛、完整账户事实无漂移、两类历史派彩/零派彩完整多重集不变。新余额不得反推 C0、改声明或解释新增历史。

仅在全部通过后才进入原 activation 一致性校验与原子发布、全 guard 快照 CAS、原 controller 最多一次交接；不是跨文件和 DB 的原子事务。失败无自动重试，已有副作用按真实阶段如实保留。普通健康、既有受限恢复、未知提交/晚到成交、loss latch、风险阈值及 stop 语义不变。

### R21.4 非目标与交付门禁

不改外层 Shell，不增重启逻辑、CLI/公共参数、新 DB/schema、交易参数、服务、人工双轮对账、旁路入口或生产操作。Design 按既有 §6.3–6.5（尤其 §6.5 G3）冻结纯资格职责、原入口薄接线及身份清单，不能借机搬动无关分支。放行实现前须完成 T2 来源/版本同步与主控核对；后续独立 Validate 按 SPEC D21-01–07 离线验证原消费者路径，不能用 helper 通过或本阶段 `git diff --check` 代替。T1 只交付合同，不确认真实账户、guard/activation、生产或实盘重启，实际状态保持 HOLD。

<a id="r22"></a>

## R22：结算持仓差异限时复核（2026-11-28，需求冻结）

### R22.1 证据与边界

[只读归因报告 §1–3](../../../data/reports/2026-11-28-btc5m-inventory-reconciliation/report.md)：`btc5m-live-69c0493ebcb84f87` 的市场 `4846323`，订单执行已 `FINAL / MATCHED`，同 token 的 REST 仍为净份额 2.3324，固定 BSC 块 `136148795` 的链余额为 0，原路径以 `INVENTORY_MISMATCH` 硬停。停后 2.680s 取得下一次完整对账；之后同 token 的官方结算与已到账抵押差精确相符，记录 `CASH_CONFIRMED` 2.3324 USDT。2.680s 是两次观察间隔，不是测得的 API、缓存或索引延迟；不推断其他停机同因，也不追认该旧 run 可恢复。

原 `account.rs::ChainRead::position` 比的是 REST 数量和固定块 `balanceOf`，不是本地账；`account/runtime_claims.rs::read_runtime_account_observation` 在返回完整账户观察前拒绝；`runtime/live.rs::check_runtime_account` 原本将该非瞬时差异转硬停，尚未用 Broker 的完整持仓/抵押等式核销。该窄例外仅改变这一次差异的处置，不改变事实权威：官方执行证明归属和净份额，官方结果证明兑付，固定块链读及完整账户对账证明已落地持仓和抵押。

### R22.2 采纳的行为
**R22 最终范围（2026-11-28，按 Pascal 裁定）：** 只支持一个可唯一归属的目标结算恢复。允许保留一个已证实的组合：目标派彩在 A 段已证明，C 段最多另有一笔同批可独立核销的派彩，每笔有独立完整证据；已证且已应用的原成交现金腿仍逐笔核对。A 段出现独立新派彩、C 段超出这个组合、第二处结算持仓差异，或另有不同目标的 R16 现金等待与 R22 重叠，均不支持自动恢复：已确认超范围走原保护性硬停，不在本批做部分核销、不发可交易凭证、不新增风险；不可读、缺证及已有更早硬停仍走原分类和首因。原 R3 优先级和原 R16 单独行为不变。硬停后仅复用原安全收尾，能按原路径证实的事实可如实记账；未闭合则如实留作待对账，不新增停后恢复或补证流程。完成这一范围并经独立验收即收口，不再扩展结算组合。

1. 仅受控 live 的当前 run 可进入。对唯一、已知截止的市场及其同一账户、token、执行身份，当前完整且已全量应用的 Closed/Final 执行证明正净份额 `Q`；该 REST 仓仍精确等于 `Q`，同一观察的固定块对应链余额为 `0`。其余订单、资产、身份和账务事实须完整且无冲突或未知；不能用错误码、单一余额或订单 Final 代替该证明。候选观察不是成功对账、官方结果或已到账凭证。
2. 首次合格观察固定独立 120s，只观察、不新增风险。双时钟（UTC 与含暂停的单调经过时间）、原 run deadline 及其他既有硬停均取先到；等号即禁止恢复。未闭合不得重置、重建或续期。沿原运行 lane 串行复用原读，在预算和实际延迟允许时提供多次机会，不借正常 60s 结算 poll 等两跳、不改其周期；保留原超时与读失败预算。当前基线的 HTTP 429 按原读失败处理，不因 429 额外发读、延长截止或凭缺证恢复；R19 第③项仍暂停，未实现的共享额度、429 冷却及配额排队不是 R22 的前置或验收项。不是全局重试，也没有新可调配置。
3. 等待保留账本、预留、既有敞口与风控；不生成新入场、预占、签名、提交、赎回或凭信号/到点入账。只有当前绑定且新鲜完整的官方结果与同次完整账户证据逐 atom 解释持仓和抵押，沿原核销路径幂等应用，且其他阻断均已按自身契约解除时，才可恢复同一未停 run。真正或不确定的冲突、未知提交、不可绑定并发变化、已确认超范围和超界仍按原保护规则停；晚证据不得用于恢复交易。
4. R16 `CASH_PENDING`、已发布 R3 官方结果重试和读失败各自拥有原触发、截止和清除规则；不以先后切换排队延长 120s，不代替或额外消费 R3 原下一次 60s poll 的重试，不把其失败降级成等待；现存先到硬停黏性不变。最终准入、范围外拒绝、超时与反例见 [SPEC §R22](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r22)。

### R22.3 非目标与交接

不做更多结算组合、历史增量、水位或检查点，不改变启动、旧窗口接管、交易/风险参数或生产授权。原严格 producer/reader 与审计兼容不变，见 SPEC §R22.5；不放松 reader，不改写硬停，不复用旧 cash 信号。沿现有实现与独立验收卡完成本节的冻结边界，实盘仍 HOLD。

<a id="r23"></a>
## R23：可复用的读中断旧窗接管准入（2026-11-29，需求冻结）

### R23.1 决策：只增加历史资格，不恢复旧 run

仅在操作者另获原授权并再次调用 `scripts/start-btc5m-live.sh` 时，允许原 Python launcher 的 `--auto-prepare` 对可信 `READ_UNAVAILABLE` 停窗判定下一独立窗口的接管资格。Shell 仍只派发一次，返回 0 不是启动成功。条件按证据而非 run、二进制或订单数量白名单判定；旧制品和来源仍须各自验证身份完整性。旧 run 保持停止、原首因和原不完整审计维度不变。不开新入口、服务、恢复触发或自动重启，认证恢复也不会触发 launcher。

现有 `btc5m_account_recovery.known_read_unavailable` 只认可信正常退出的窄 envelope，`qualify_read_unavailable` 则是带旧制品 pin、只认零成交的既有分支；该分支及其他已发布特例仍保留。R23 不以错误名、当前空仓或余额相符扩大资格：严格、不改写的全窗历史与原认证原生只读必须共同证明**每笔订单的真实终态与成交、全部适用结算、正派彩已实际到账及逐 atom 的资金守恒**。未知提交、未知终态、读以外的先发停因、已有硬停或 loss latch，不得借本条解除。不能完整绑定的历史价款、费用、Gas 或外部资金变化不能填零、净额相抵或重置亏损预算。

### R23.2 锚例不是放行证据

`btc5m-live-1d6a37813fbe4b7e` 的[脱敏 receipt](../../../data/reports/2026-11-29-btc5m-controlled-paper/evidence/post-stop-read-1d6a3781-01/sanitized-receipt.json)（SHA-256 `f152eaa3b274b4f057af36abb8491e1218f54a323aded3144150730255a08a1b`）记录原生 exit 4、无独立资金锚，`positions_match_history=false`、`reconciliation_complete=false`、`restart_qualified=false`。只保留 50 条声明、7 条当窗结算匹配这一投影事实，不证明声明全集、逐单明细、到账归属或历史完整。50/7 只用于复述/测试此证据，不做规则常量。公共链发现、历史 sample、计数、fixture 和旧 receipt 都不能替代新的认证原生证据；当前空仓或相对末次完整快照现金净差为零也不能证明历史。

### R23.3 放行边界与后续阶段

从第一读就固定有来源的现金锚和完整有序声明，复用原两次独立、新鲜、完整的 native exit 0 只读、原账户锁、新鲜度和双读一致性。两次都通过逐项及逐 atom 证明，才有资格进入原 preflight、activation 验证/发布、全 guard 快照 CAS 和至多一次 controller 交接；任何缺证、矛盾、未到账、差 1 atom、输入替换或未解释账目立即拒绝，不自动补读、重试或回滚。状态与副作用按实际阶段记录，不把本地发布、guard 与 controller 称作一个原子事务。

权威边界、整数等式、正反例和未决项见 [SPEC V1.25 §R23](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r23)。锚例能否在**当前**原生只读及已有等价权威内闭合仍待证。若 Python 消费端没有足够的权威输入，后续 Design 必须止于最小缺项及拒绝，不得把 exit 4 当成功、声称此窗可接管或扩大到 Rust producer、读边界、策略/限额、持久风险屏障、未发布 R22。部分成交修复和指定旧窗的受限接管原样保留。Design、实现与独立验收各自另行开展；本阶段不改变制品、生产状态或操作授权。

<a id="r23-1d6a"></a>
### R23.4 历史：1d6a 全证据接管草案（本次已由 R24 取代，不再执行）

**本节只定义可供 Design 审查的条件，不改变当前裁定。** `btc5m-live-1d6a37813fbe4b7e` 仍为 `DISCOVERY_ONLY / HISTORY_REQUIRES_TAKEOVER / NO-GO`，原 `INCOMPLETE`、run 4264 `EXACT_BLOCKER`、父审查 4263 `REVISE` 原样保留，实盘 `HOLD`。仅在另行授权后讨论用冻结业务证据覆盖本窗接管所需风险，不把它们认作同期原件封存证明，不补旧档、重扫历史或重查三单；不是通用 R23 的新证明方式。账户、链/合约、资金、策略、预算、限额和唯一入口 `scripts/start-btc5m-live.sh` 不变；无旁路、自动恢复或第二入口。

**历史裁定与接管风险是两件事。** Pascal 在 `t_a6bbc90e` 本轮正文裁定：仅 `btc5m-live-1d6a37813fbe4b7e` 未触及旧启动所绑定的 20 USDT 硬止损。把该裁定作为有来源的操作者历史输入，不重查历史是否触线，不称作链上或日志独立证明。它不覆盖实际发现的锁存或矛盾证据，也不证明没有其他硬停、挂单、未结算或其他 writer。

**旧风险仍必须可证并计入原发送门。** 选有完整归属、费用和适用尾段覆盖的非零保守上界。6.9382 USDT 扣款和 9.9805 USDT 签单 max-cash 仅是候选；不得采用 4.6646 USDT 净差、以派彩抵减、清零或从「未触线」反推任一可用额度。上界须严格低于 20 USDT；实际锁存、其他未解除硬停、矛盾证据、未知资金或占用仍按原门拒绝。原生首单和持续发送均消费同一已核 `U_old`，到等号即拒绝；保留原硬停及现金、预留、Gas、单笔/逐市场/总敞口和预算门，不在现金或预算重复扣旧损失。

**仅本窗以原启动可信现金锚加净流水替换启动现金等式。** 两次锁内原生读各自独立满足 `cash_i = A_start + Σ Δ_cash`（整数 atoms）；每腿须在证明绑定的锚之后、截至本次余额同一可信 finalized 块，已核实、唯一且可归属。`A_start` 取下述等价路线绑定的 `92.3091129862273238 USDT`，不倒推期初，不把锚前历史派彩或已计的锚后派彩再计一次。仅本窗的 native reconcile、launcher 两槽/preflight 和 native controller 启动消费同一绑定，不再叠加 `budget + claims`；固定原预算仍是支出、限额和新窗损益基准，禁止用 `cash − claims` 改预算。保留真实账户资金、Gas、预留及持续运行的账务差分门，其他窗及正常启动完全不变。

**历史锚仅走候选范围等价路线。** [主控已验的 start-anchor bridge](../../../data/reports/2026-11-29-btc5m-takeover-evidence-sample/evidence/public-bsc-1d6a-start-anchor-bridge-01.json)（SHA-256 `1e95ec6f9720f7c9f50c7a2e4575564b9da08d4a382fcaa5ac8e86379fdd43ce`）补齐 `(136404915,136405132]` 的同账户同 BSC USDT 逐腿覆盖；区间相关 Transfer 为零。与固定块 `136405132` 的归档 `92309112986227323800` atoms 合用，支持 `[136404915,136405019]`、`[136405031,136405132]` 两个原槽的全部可信候选余额及账腿边界等价。不是仅凭端点同额，不声称取得历史内层 exact block、finalized 回执或状态 trie proof。只接续既有覆盖到封存前缀末端 `136428933`，不覆盖未来任一槽的尾段、当次账户事实或 `U_old` 全窗资格；此证据进入设计及独立复审，不触发取证或接管。

**只替换长段验证的位置，不替换覆盖要求。** 沿用历史桥及封存前缀 `P=136428933`；废止 run 4271 所评估的每槽在线普查 `(P,F_i]`，保留其历史阻塞判断。仅在原启动计时外以现有只读取证算法一次性补齐 `(P,C]` 至近期 finalized 检查点 `C`，由独立核验者验证逐腿全集、余额和风险，再由原部署授权边界固定证据 SHA、账户/链/资产、原窗及 guard/activation、前缀/截止、逐腿/余额/非零 `U_old` 和本次唯一尝试。启动只核查该不可替换的批准与证据绑定，不重扫长段；原两槽各自验证 `(C,F_i]` 完整逐腿及同一哈希的余额，并做原场馆核验。`F_i` 不要求相同；摘要、同余额和空 RPC 响应不证明完整。固定来源、可拒绝的短尾上限和过期刷新按 [SPEC V1.32 §R23.8](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r23-1d6a) / [Design V1.40 §R23.11](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md#r23-1d6a)（含 run 4273 两项复审的同槽计量及原生接缝修订）。不改变生产 RPC 配置、不增运行入口、第三槽、长尾循环或长期服务。

**两次锁内原生只读通过后，才可能一次性交接。** 保留逐单终态/签单截止、当次无未结算或未知占用、当次独占、连续账户锁、全 guard 匹配 CAS/读回和一次性防重放。首读失败不做次读；不添第三次原生对账。缺输入、错窗、证据漂移、未归属或相抵流水、差 1 atom、仍可执行、写入未知或触限/锁存均拒绝；短尾超界仅可在启动外只读刷新 `C`，如需重开须以另批未消费身份显式开始，不自动重试。现金和风险是独立判据，`U_old` 不因检查点刷新而在启动中重算。本轮不取生产读、不实现、不发布、不启动。

<a id="ordinary-delta"></a>
## 普通末检差量（独立于上述专项，候审未生效）

仅未来采用 [RFC-07-010 V1.4 §5.4](RFC-07-010-btc5m-risk-stop-durability.md#step-rule) 的普通 SUPERVISED / UNATTENDED，合取 Pascal #6168、#6173、#6176、#6179；下称“普通末检”。只承认列举项各自同步正证后不离最终临界段的本步残余，时长无已证上界，不延授权、阈值、签单或任何等待预算；可迟至轮次或签单过期才首发，浮亏可扩大。未证并发笔数及资金界禁用。原专项、旧判、R28/S4、N/E 资格和封存不改；①②不重开，③暂停，④未冻结。以下行号及左引是 HEAD `9fd99fe06c2244ea70341a112202fbd60dcadfe2` 的逐字片段，右引是本版替换或增文；不采用本约的路径仍依原句。

- 本 RFC V1.84:168 “到期即禁止新增预占、签名、发送和重试” → “到期即禁止新通过及重试，仅容[普通末检](#ordinary-delta)已通过的本步残余”；:750 “不让旧候选穿越期限/停止边界” → “按[普通末检](#ordinary-delta)分判期限与实际停止，旧候选不得跨步复用”；:766 “异常/断网/关键输出失败/父失联/期限均停新增”后加“（仅[普通末检](#ordinary-delta)列举项分判）”。:748 “5/10 秒时效和30秒入场界限”保留。
- [SPEC-07-007 V1.85 前像，现 V1.86](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#ordinary-checks):197 “UTC 或 elapsed 任一达到原截止即停旧窗新增” → “UTC 或 elapsed 任一达到原截止即禁止新通过，仅容普通末检本步残余”；:208 “截止及之后均为零” → “末检恰到或晚于截止均为零，另计此前通过后被抢占的本步残余和原在途”。:199–206 “绝不重新开放发送”与真到期、全清不改。
- 同 SPEC:1013 “先合法候选后触线/硬stop/mark失效仍拒绝” → “先合法候选后触线/硬stop仍拒绝，mark 按普通末检完整估值判”；:1386 “过期/换源/身份变更不发送” → “普通末检过期或换源/身份变更不发送”；:1420 “每次重新取合法CheckTime”保留，增该行普通末检定义；:1422 “终止发生在发送许可前必须0POST”不变，增“许可不代首 poll 末检。”
- 同 SPEC:1512 “可经同core候选初始发送” → “按普通末检逐步通过才可经同core候选初始发送”；:1516 “立即关闭下一发送许可” → “立即关闭下一发送许可，按普通末检分判本步”；:1523 “每次可能POST前重检。”后加“普通末检须正证监督和通信，不等 reader。” :1612 “父EOF后不得POST” → “末检前父EOF均不得POST；另验普通末检后残余”；:1626 “child下一可能POST前停手” → “child按普通末检停手，集合外零新增”。:1418–1424 其余经济、签单与迟成交原义不变。
- [DESIGN-07-007 V1.91 + R28-T15 前像，现 V1.92](../../design/07_trading/DESIGN-07-007-btc5m-live-parity-and-operations.md#ordinary-order):296 “未收到 D 或已有排队 permit 也不能在到期后预占、进入新签名或交出 POST。” → “未收到 D 或已有排队 permit 也须各步重验，任一钟到界拒；仅容普通末检本步残余。” :292–294 原范围与正常双到界不改。:2325 “先候选后触线/硬停/mark失效拒” → “触线/硬停拒，mark 按普通末检完整估值判”。
- 同 Design:3261 “核新CheckTime/停止/loss/上下文/账户检查epoch/ACK/signed bound”扩为该行普通末检全文；:3263 “发送区间先取得锁则此单已是in-flight” → “先取得锁不是交付，实际首次 poll 才按可能在途保护”；“验收线性化的是本机观察到stop与首次交付transport” → “本机 stop 排序不替代逐项正证，普通末检另判突亡与独立断管”。:3616 “首poll前stop0POST”指实际 stop，:3630 “stop不可越过许可”不使许可替代末检。原主动撤回、实际止损、硬停、预算等先胜仍零新增。
