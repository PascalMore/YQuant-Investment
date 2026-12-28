# DESIGN-07-007: BTC5m live parity 与有界无人值守运行

## 元数据

| 项 | 值 |
|---|---|
| 状态 / 版本 | V1.92（[普通末检](#ordinary-order)候审未生效） + [R28-T1](#r28-t1) + [R28-T2](#r28-t2) + [R28-T3](#r28-t3) + [R28-T4](#r28-t4) + [R28-T5](#r28-t5) + [R28-T6](#r28-t6) + [R28-T7](#r28-t7) + [R28-T8](#r28-t8) + [R28-T9](#r28-t9) + [R28-T10](#r28-t10) + [R28-T11](#r28-t11) + [R28-T12](#r28-t12) + [R28-T13](#r28-t13) + [R28-T14](#r28-t14) + [R28-T15](#r28-t15)；[R28 单次有人接管](#r28-reachability) #5818 有限读面与快照开账；#5787 仅 232827 离线研发，交易资格待上线前核验；V1.89 基线 run4937 已过设计门，T1 测试、T2 最小拒绝及测试修正与 T3/T4/T5/T6/T7 离线测试修正待原独立 Validate；T8 为测试证据判据，T9 #6023 仅旧静态门及局部自测；T10 #6039 仅 D28-10 止损保护组件第二阶段离线例外，run5008 仅过静态门；T11 #6062 延迟导入与 #6066 同文件兼容重导出，run5016 仅原设计独立静审 PASS，5017/5018 仅局部开发自测；#6077 取消 R28 工时约束，不重授、不放行；T12 #6080 仅原 I4 的 07/09 新合成测试与定向自测、05/10 只读核对及 T11 静态评估，run5021 仅过原静态门；T13 #6088 仅 T11 签名依赖隔离、原入口提前拒绝与定向回归；5025 与 5027 仅各自开发自测。T14 #6101 仅四项验收修订，Run 5029 仅过原静态门；T15 #6131 来源分工待主控核对及独立静审；工程 INCOMPLETE_NOT_FOR_RELEASE；账户 NOT_ESTABLISHED；生产 NOT_AUTHORIZED / HOLD。 |
| R27 版本（保留原记录） | V1.81 + E1 + E2 + E3 + E4 + E5 + E6 + E6a + [E7](#r27-f22-f27-e7) + [E8](#r27-5245-exact-refusals) + [E9](#r27-f20-machine-protection) + [E10](#r27-post-e9-delta) + [E11](#r27-current-zero-e11)（含 [E5 离线批次与 Unknown 分轨](#r27-5194-e5)、[E6 单回执收尾](#r27-5225-e6)、[E6a 跨日取件](#r27-5229-e6a)）；#5100 仅 D6g 的被动测试取证、一个离线身份和差量。工程 INCOMPLETE_NOT_FOR_RELEASE；账户 NOT_ESTABLISHED；生产 NOT_AUTHORIZED / HOLD。下行旧双 HEAD、四常量许可不继承。 |
| V1.75 候选附注（保留原记录） | 配RFC V1.63 / SPEC V1.64；run4541签收的V1.75冻结M2四case共用单条COMPLETE/NONE断言及双ordinary规则。2026-12-11候选身份附注（仅原Implement/Validate离线续接，取代下文以旧双HEAD作当前值及十二路径排除此例外的限制）：ROOT `15a8a52c85f51768779e6bc94e3890bd5f07a9e7`，BOT `22035d86e70e5c74e29509cbe34a39fc884d67f3`。Pascal明确批准仅替换BOT `tools/predictfun/tests/test_btc5m_control.py:508–509` 和 `tools/predictfun/tests/test_btc5m_startup_equity.py:1104–1105` 四个旧HEAD常量，后者仅此两行新增例外；保留严格相等，不用动态自等或伪造Git。以新身份生成本轮公开测试输入、公配/attempt并复验受影响用例；旧HEAD仍绑定原证据，m2-v1普通制品和历史清单不覆盖，不据旧身份PASS签新候选。其余范围、现金/风险语义、独立验收及生产HOLD不变；不扩为自动滚动基线。 |
| 作者 / 更新 | YQuant Principal，#5818 受限修约 t_c5d6727d，2026-12-24；YQuant 据 Pascal 批准更新 R28-T4、R28-T5、R28-T6、R28-T7，2026-12-25；YQuant Principal，R28-T8、R28-T9、[R28-T10](#r28-t10)、[R28-T11](#r28-t11)，2026-12-26；YQuant Principal，#6077 工时与基线同步、#6080 [R28-T12](#r28-t12)、#6088 [R28-T13](#r28-t13)、#6101 [R28-T14](#r28-t14)、#6131 R28-T15 t_161aa582，2026-12-27；普通末检 t_256f8a3b，2026-12-28，Asia/Shanghai。 |
| 来源 RFC | [RFC V1.85 普通差量](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#ordinary-delta)；[R28 决策与替换清单](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r28-decision)，[R28.4 验收分工](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r28-evidence) |
| 来源 SPEC | [SPEC V1.86 普通末检](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#ordinary-checks)；[R28.1–6，验收见 R28.5](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r28-contract) |
| R27 作者 / 更新 | YQuant Principal，t_907b9a66，2026-12-12，Asia/Shanghai；YQuant 据 Pascal 批准补记 E1（#5120，2026-12-12）、E2（#5126 后，2026-12-13）、[E3](#r27-5147-e3)（#5147 后，2026-12-13）；YQuant 补记 E10、E11（2026-12-15）。旧失败不改判。 |
| R27 来源 RFC | [RFC V1.68：同次消费与单一离线身份](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r27-5100-decision) |
| R27 来源 SPEC | [SPEC V1.69：三槽证据与唯一匹配](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r27-5100-acceptance)；不扩生产 wire 或批准格式。 |
| ROOT / BOT | /home/pascal/workspace/yquant-investment；BOT为其skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits |
| 历史 | V1.44及旧候选保留，不整体合并；本窗旧宽范围和未跑矩阵不再执行 |

<a id="r28-reachability"></a>
## R28：原 MANUAL_RESTART 仅一次有人接管 232827（2026-12-24）

**唯一差量：独验核旧批一次，原启动链核批准与当前事实。** 只接受直接事故 `btc5m-live-20261208-232827`。锁内取证选路 → observe → 本人一次声明及承接 → 另次准启 → 唯一 FINAL → verify → 连续交接 → 同 broker seed → 本窗核账。无第二次尝试，不给后继传任何资格或历史快照。依 #5787，历史 403、根因未明及特定环境/API 交易资格未实测均不阻塞本案离线实施、构建、自测和独立离线验收。这不是修复 403；用户转述的账户确认不证明 403 已解除。实际合规接入及 API 交易权限仍须上线前核验，不试单、不规避。运行中 403/404、缺页、未接仍拒绝，不得归为原生不可见。D3 所列外部覆盖待核，不据缺证断言接口不可用，也不据设计放行账户。

run4895、4899、4902、4903 各自 NOT_IMPLEMENTABLE/HOLD，4898 限流非业务结论；旧提案及估算不沿用。run4906 PASS 只及 run4905 RFC V1.77 / SPEC V1.78；run4935 PASS 只及两份上游履历所列 #5818 修前政策 SHA，当时的管理同步不含 #6101。①②不重开，③暂停、④未冻结；D1–4 原基线见 SPEC R28.6，T14 按 :4467 双 main 的当前工作树；下文未更新的旧行号是原实现定位，以同名消费者为准。Python 相对 BOT `tools/predictfun/`，账户和交易适配相对 `src/service/predict_fun/`，运行端相对 `src/bot/runtime/`；报告前缀为 ROOT `data/reports/2026-12-22-btc5m-`。`restart-minimal-scope/report.md:7–32` 仅取路径与历史观察。

### R28.D1 原入口首检与唯一选路

- **已处置，不是输入开关。** `51-balance-once/report.md:5–23` 与 Pascal 决定：#51 已按历史废单核销，无需再确认、客服回执或逐单终态完成处置。已结束进程的 0.9983 USDT 预占无活动项可释放，不结转占款、损失、信用或可用额；不冲销、不改 UNKNOWN、不推定未建单、零成交或 FINAL。同余额不是通则。相反成交、费用、冻结或迟到履行一经发现即停，保留原审计。
- **先于 Reader 的硬停（D28-04）。** SPEC R28.6 所述安全材料后先调 `_qualify_predecessor`、尚无专项分支是修前基线。现 `btc5m_launch.py:2662–2679,2703–2710` 在 INTENT 下区分 S4 与普通；锁定 232827 且非 S4 先拒，不进 E/N。S4 已有查重、交付和 `_incident_read_gate`，不能据此宣称已获受信批准或能脱离原件。见 T15；下列 D1–4 的旧源码现状与待接线描述均指原设计时点，验收效果仍须实证。
- **前移而非放宽。** 在 `main → _main:2623–2713` 保留 AccountLock、primary/majority 原 guard、旧 activation raw、存储及部署核对。`_read_startup_safety` 从原 takeover_ref 读 D3 容器，S4 只标明待验分支，独立交付并通过直接资格才可取证；只有非 232827 的普通 INTENT 按原 `_qualify_predecessor` 判 E/N。错版、夹带、旧 FINAL 或任一路失败不转轨。专项要求 `supervised`，核新旧五元组（旧 run/window/auth/candidate/activation，新 run/window/auth/attempt/主程序身份）、D3 前置身份摘要、账户/签名/链/部署/资产路线、INTENT、Reader、期限、独立 B、D 与旧批绑定。只准取证，不要求 K0/R，不取新 `candidate_digest`。冻住选择、输入字节和属性；`_recheck_manual_inputs:2087–2116` 对同一前像重做所选谓词，活动屏障另按 D4 阶段比，不调用普通资格重裁事故，不填假 `predecessor_qualification`。
- **直接资格不外包。** 将 `_read_predecessor_protection:1644–1780` 的原保护与 `btc5m_live_events.archived_unknown_constraints:789–872`、`recovery_declaration` 接到该分支。锁、原退出记录及受控进程结束相合；核完整五件、生产者、真实锁存/硬停与冲突、已接受 87 帧末 SEND_PERMIT/NONE、紧接被拒 88 POST/SUBMISSION_UNKNOWN 的同一 attempt、签单、UNKNOWN 和经济约束，仅按原规则还原脱敏字段作隔离比较。退出因果须为 OUTPUT_INVALID、三 complete=false、takeover_required、无 final_accounting。按原公配及 accepted PREPARED/许可重建 D 和唯一未决 A，拒帧不入账。`account/manual_restart_1d6a/current_takeover.rs:215–356,730–865` 复用核源、派生与相等检查。其余保护未知、真实锁存、进程未退、0942、其它故障或多一未决都早拒；不是新 N/E reason。

### R28.D2 历史整批与本窗可见集（D28-01/02）

1. **成立到历史批次。** `snapshot-feasibility/report.md:7–23`、`evidence/coverage.json:1–126` 记录旧双读区间不同，首读原始摘要入 attempt，次读业务值合批准且规范化后合 reconciliation，有当时独立留存摘要。旧 `618b99d` 与候选、编译输入均有差异；`1dc3383` 才匹配相应 110、83 项。`btc5m_launch.py:946–1017` 可核旧批准、attempt、首读及调度，**不是**完整复验第二原件及两端实物；`btc5m_startup_equity.py:73–105` 的有限旧生产者识别也不能代替。两读均已过本轮时效，末次完整核账帧 82 早于 87。只认经旧版整批核验、同身份同路线且逐项同序无重的 `H = D[0:len(H)]`；前 50 是候选，不按数量截取，D 仍为 51，#51 在外。
2. **角色固定，按阶段使用。** #5772 脱敏字节数不是本轮实取。相对 `data/reports/2026-12-08-btc5m-controlled-paper/evidence/`，R=`btc5m-live-20261208-232827`，L=`launch-attempts/R`，U 为本次输入 `evidence_root/takeover_ref`。08 不在历史实测内。

| 位 | 原路径（按列举顺序） | bytes / 用途（旧批独验与直接资格有交集） |
|---|---|---|
| 01–07 | R 下 `started.json,public-config.json,live-context.json,ended.json,events.jsonl,stop-output.json`；根下 `232827-root-cause-reviewed-source-pins.json` | 13212、12662、967、421、157784、1704、1139。D1；pins 仅索引 |
| 08 | U 下 `old-activation.json` | 待取 ≤65536；与锁内事故代原字节比，连同该代 guard 摘要及五元组固定于本次批准。绝不用 L 的上一代替代 |
| 09–13 | L 下 `account-read-config.json,reconciliation-pass-1.json,attempt-reserved.json,reconciliation-pass-2.json,reconciliation.json` | 2415、49501、1155、49416、38107。只取 L 原件，不读 takeover 同名副本 |
| 14–15 | `R-takeover/monitor-153204624408.json`；相对 reports 的 `2026-12-08-btc5m-reusable-restart/evidence/artifacts.json` | 4253、18720。独立留存与实际发布清单；至此除 08 为 14 件 351456 B |
| 16–19 | L 下 `launch-dispatch.json,barrier-before-rotation.json,superseded-activation.json,barrier-rotation.json` | 5835、628、1068、130。除 08 为 18 件 359117 B |
| 20–22 | U 下 `operator.json`、首读后 `confirmation.json`、再后 `launch-permission.json` | 待取，各 ≤1 MiB，合计仍受总限；分别为取证责任来源、一次确认和另次许可，非三个确认。批准不自引 |

**独立 Validate 一次核 01–07、09–19 的旧批消费；仅 09–19 不在专项运行端重开。** `verified_evidence_sha256` 只绑定 attempt；独验沿 `btc5m_launch._current_history_record:946–1017` 核当时轮换的上一代 guard canonical 无 LF、activation raw（17、18，见 :974–990，18 不是事故代 08）、CAS 一条且读回缺席、dispatch 单次/禁重试、全序声明、配置路径及身份。L 的公配路径只核 argv 字符串，实际消费核 R 公配，不另取 L 公配；不重判再上一代资格。以下两段也仅属独验。

   **消费链。** 14、15 分别固定 SHA256 `586d46d31b8a1eb20940d6cbb2f528a403c9ba0cd667a2281e1a12736fedbe9d`、`d37bcc7890cf362becd47b45bf11685ce802a3afce96e77a9515b6d0e963ef5d`，不用 caller 的值作根。沿 `btc5m_pre_send_exit_recovery.py:365–369,468,561–575` 的受核清单选择，同时验两制品条目及各自完整输入；以 #5772 核过的 `1dc3383c48d718dceb300f433abd8fea7c321970` 的 launch/control/local_signer 三文件原始摘要对 started.files 逐一固定，不能动态取 HEAD。旧 launch:1691,1712–1714,1767–1772,1786 两次调用同一 local_signer:29–31,588–608，执行前核实物 SHA=`btc5m_reconcile` 条目；主程序条目与 started、批准及实际派发一致。旧实物、清单对照见上引报告，不能只比 started 子集；不是独立进程签章。

   按旧版 `bind_observation → verify_preparation` 重建首帧，首读 raw→attempt→批准；次读核公配、verified 与 Q1 摘要，按旧规则补 finished_at 后核规范化 reconciliation 原字节。monitor.native_reads 两槽分别核 raw SHA、observation、完整性及身份；各验当时时效、顺序、只读、全页、历史与仓位解释、空挂单/活动仓、现金和 Gas。两 Q1 同值，`_bind_zero/_account_facts` 仅对允许乱序的 claimed_win/settled_zero 保重排序。沿 `btc5m_control.py:2146–2172` 对应的旧消费语义核 R 公配 canonical 无 LF、started/context、候选 digest、activation 和已接受启动核账与该批准同户同窗同批相合，不能以启动之后的余额代替。只据此认整批，不反推 GET 或旧腿。

**交付面。** 独验在原验收交接中固定旧批 `batch`，不发通用证书。其键限定为 `old_target,producer,account_identity,deployment_id,asset,route,sources,reads,H,contributions,cut,D,A`。`batch.old_target` 严格仅 `old_run_id,old_risk_window_id,old_authorization_ref,old_candidate_digest`，从 01–07 内事故代 started、实用公配与 context 交叉核定；历史 18 件不含 08，批内不取、不留空第五键，也不从 18 或本次批准补证。其余依次取旧候选与 Reader/主程序及输入清单摘要、原账户及路线、上述有序 18 行 `{role,path,bytes,sha256}`、两槽各自区间及 raw/业务摘要、旧批准原序声明、Q1 的 `settled_zero,retired_history_claims` 两组完整行、分段约束、原公配和 accepted 重建的有序全声明及 A 原约束。沿 `account/manual_restart_1d6a/current_takeover.rs:258–290 check_review_binding`，`reads` 各留区间、原字节及业务与贡献摘要，`cut` 仍精确为 `read_finished_at`（旧次读结束）、`accepted_seq=82,event_time,accounting`（05 的 82 实投）；不合并截止，不补逐腿水位。独验核两 Q1 现金同 02 中旧 `manual_restart_1d6a.cash_atoms`、Q1 摘要同旧批准；各端从受绑 02 取该旧实测值，从贡献行取当时链余量，不拿预算或 82 推造双读。独验按 `btc5m_startup_equity.py:625–662` 逐 token 数值序、无重复，核市场/condition/有序 token、净量、结果、链余量、原领取等式；13 已领、27 零赔付，另 10 无正库存不证零成交，1、2、17 局部 ZERO 不覆盖同键库存。冻结批摘要、候选及适用范围，交有权者逐项对读后嵌入 20；不由 launcher 从待验材料生成期望值。

**原件分工与容量。** 09–19 仅独验开，01–07 同时是直接资格必读。`btc5m_launch.py:1591–1632,1659–1682,1755–1816` 首检、复核及 Rust `account/runtime_claims/current_takeover.rs:98–158` 三槽都开 01–08、20，按阶段另开 21、22；核批准中独验清单及原字节摘要，不重开 09–19。`20.read_approval.old_target`、S 顶层、`I.predecessor` 和直接资格仍核完整 `OLD_KEYS`（`btc5m_startup_equity.py:26`，上述四键加 `old_activation_sha256`），五键逐项相等，前四键还须与 batch 及 01–07 相等。launcher 在 AccountLock 内独取事故代 activation 与 guard（`btc5m_launch.py:1603–1607,1762–1763,2215–2219`），08 须逐字节等于该 activation，raw SHA256 等于第五键，核窗、授权、候选及账户；另验该代 guard 与事故 run 等身份，原 canonical 摘要须等于 `I.predecessor` 和批准中的 `old_guard_sha256`。后续按 D4 核冻结前像和阶段屏障，不以新发布值替旧值。各端从 02 中旧批准实际声明、05 已接受约束重导 H、D、A，按原行规则从 20 重建贡献，重算 batch 并比 D3 受信值；同户、旧程序及直接来源逐项交叉，日后发现任何原件反证仍停。运行用同一不可变绑定及独立当期观察，不复跑归档。

按 SPEC R28.2 对实开与仅绑定的来源共用一张并集：首检 01–20 ≤20（#5772 首检上界 1473229 B，非实取），首读后顺序纳入 21、22，完整 ≤22。原资格、独立 S3、普通联合各 ≤16，不相加。每端按 reports 下规范相对路径（≤240）去重，同路径同 SHA 且长度一致取严，异摘要拒，异路径同内容分计；每件 ≤1 MiB，按冻结长度和实际 raw 长度 checked 累计 ≤4 MiB。保留 INTENT、公配及清单各 ≤128 KiB、清单各 ≤128 输入、机器 attempt、轮换派发、context/ended、08 各 ≤64 KiB、events ≤16384 行且帧 ≤64 KiB 和原更严限。各实开件核 owner、普通单链接、逐级无 symlink、同 fd 前后及路径 uid/dev/inode/nlink/size/mtime/ctime、长度与 raw SHA，冻结后不刷新。审批容器、自产槽、锁屏障及构建输入守原限，转来源即计；缺件、附件、混版、越界拒，不拆批。

**已接分区，不重建。** `account/startup_history.rs:785–972 reconcile_account_history → read_partition` 已在详情循环前分支；冷槽取 `account/runtime_claims/current_takeover.rs:223–240 verified_sources`，运行取同 scope 的 committed。逐行核 D 恰为原序 H（50）加唯一 A，T 必空；拒增删、重复、混入。保留 signerAddress 从第一页至游标终止、重复及外来腿拒绝，不能因空 T 免读。运行另核 `bound_orders` 的本窗腿，命中 hash 不算经济核验。专项不调会拒事故的 `verified_recovery_request`、全 D proven 计数或逐未决 FINAL 投影，不给 `history_proven` 注入假单。`HistoryRead.totals` 只投一次 H 的逐 token 净量，A 无贡献项。

**分段裁决（#5818）。** `check_recovery_sources` 在原 02、05 已解码处提取约束随 `IncidentHistory` 传递，非新增来源。独验只封存两读当时相合的事实；随后按 accepted 顺序交叉核每个已知事件、账务及实际 `reconciliation` 投影至 87（88 只验失败因果）。82 只约束其时点实有字段；按 `btc5m_live_events.py:237–282` 区分实测 collateral、账面 cash、预占和损益，账内先验原等式，只在同一实际覆盖上对账。缺投影不是零，不将 82 当作 H 截止或停机余额，87 的预占不是资金划出。直接来源已矛盾在首检拒，依赖当前事实的最迟首读拒。

1. `startup_history.rs:147–241,845–972` 已对 `EconomicLeg` 分本人/对手、按 D 含空行保重排序，验费用、时间和贡献。保留实际交易关联、签单、角色、市场/路线、token、方向、量价、费种及费额逐项对照。先查可比原记录和执行期，再按 token 验有覆盖的净量与退休状态；可见买量扣实际份额费、卖量扣库存，不能按净额抹掉单项冲突。无腿不推零；无正库存声明也须核归属，不凭同 token 借用其它单贡献。相容旧腿首次重见、无旧逐腿底稿本身不拒，不追造旧费或计入标记。已知修订、越界、新增、贡献回退、A 有腿、外来或影响不清即停。旧读完成非披露水位；保留 `:217–223` 对已越首读覆盖、两读之间及以后执行的拒绝，读内重叠不能只凭早于结束就纳入，须有实际覆盖依据，否则拒；不得以 82 或页序补证。
2. 首读把旧双读、随后已知事实、停机线索与本槽 D3 读数按账户、路线、资产/token、单位及经济口径分组，按实际时点检查相同事实一致和**每对相邻可比实测**。先逐项核已知变动及其是否确已反映，再以区间内唯一归属且已反映的带符号净影响之和核右值减左值（现金、各份额分开）；跨界不清、缺依据、重复、相抵中任一项不成立或残差 1 atom 均拒。不可比项保留覆盖差别，不能跳过中间反证；无已知变化且无差异不补扫历史。此为差异检查，不从旧值递推 K0；相容历史结算和已反映划转均不再加减。首读只冻结本槽实测、解释及可见集，不等 21 补账。
3. verify、seed 独立全页重算 `visible_sha` 与稳定事实，重分页同经济内容可过；新增变化即使能解释也拒。复用 `:295–358,420–500 begin_history/stage_history/commit_history` 已有 pending/committed 的 incident 与全 D 腿，补同次 D4 稳定范围和已核变化绑定，不依赖仅含 eligible token 的缓存。运行账户及 claim 先 `check_history_legs`，连无库存与原空腿一起比，H/A 增删改即停；仅本窗已证增量走 D4。失效、丢绑定不得退为详情全扫，重启丢弃；普通 R18 不变。

### R28.D3 可核执行边界、当前事实与不可见尾险（D28-02/03/07/08）

- **只有 T 走原严格证明。** 本例 T 空，A 不得改归 H 或 T。每冷槽构造及执行前后详情的唯一键均限 T、实际重数按路径核；H/A 三槽及运行期均零详情尝试，不伪造 `history_proven`。原严格链仍经 `account/startup_history.rs:975 起`、`fills/history_execution.rs:18–32,71–192` 的 BoundOrder、全页、累计与经济腿、固定块 settled/closed、CheckTriple、Closure::Final 及原约束。`current-read-scope/evidence/checks.json:25–69` 的三次 legacy 首错 5、15、45 均无账户投影；非 A 查无，不因 403/404 分流。
- **A 有执行期来源，不是终态。** `fills.rs:389–390,429–471,856–868` 的签单与 bound 共用 expiration，`live_control.rs:1033,1206` 将秒值转 UTC，removal 为 None；须以受核旧生产者和实际 accepted 原件为准。`account/manual_restart_1d6a/current_takeover.rs:242–255,1230–1256` 保留 PREPARED 与 SEND_PERMIT 交叉核、同一签单及 G/C/M、expiry、removal、已知执行与账务。每槽重验路线和新鲜固定块时间严格晚于原正值签单到期（等号不算），本例 removal 必须原 null，不补；原件缺失、精度冲突、仍可执行、待撤或已知在途均拒。不传假 closed 状态。未复验本例原值；过界不排除先前执行迟到披露。

| 必要事实 | 已有生产者及可补部位 | 当前证据边界与首拒 |
|---|---|---|
| 认证、资金和挂单 | `account/runtime_claims.rs:774–803` 已核历史、A 边界、块、认证地址、现金/Gas，冷读另验 OPEN、A 路线及退休。`account.rs:218–304,318–368,429–542` 同块核交易户 USDT（18 位）、签名者 BNB Gas、owner/授权对象；`account/runtime_claims/current_takeover.rs:244–261` 已按 A 市场、实际 token 与正 B 调 `ChainRead::authorize` | 保留原 Gas 及逐笔 required 门；从 authorize 原 allowance 比较点保留同次实值而非仅 `Ok(())`，同适用 owner/资产/spender 去重，漏路线拒。OPEN 全页，冷槽必须空，运行逐项与本窗已证挂单和实际占用核。总额、allowance、reservedBalancePolicy 均非可用额 |
| 持仓、库存和结算 | `account.rs:384 position_pages(true)` 已送 includeLost、includeHidden；后者只扩 Predict neg-risk，非全覆盖。OPEN/positions 各每页 100、至多 20 页，验游标终止和重复。复用 `account/runtime_claims/current_takeover.rs:272–348 check_incident_retirements` 实查每个贡献的 market、condition、有序 token、官方结果、token_identity、同块链余量，原地返回核过的退休行和官方对象 | REST 可见量须同链，缺行非零读数；排除未核、活动外来仓、待领取/收付或未决拒。已领链余零；零赔付链余只准零或原净量且无价值/义务。先分离已核退休行，再以活动视图对 `live.rs:752–767` 独立 positions，不能用两开关、空表或热缓存代证。运行分出本窗项另核，不套开窗空仓门 |
| 全页成交及适用回执 | D2 全页实际逐腿核 `transactionHash,executedAt,fee.amount`（wei）、`fee.type`，与交易户、订单、token、maker/taker、方向、数量、价格交叉。沿 `check_incident_fee` 验原单位、角色及界限，再对可比事实和适用回执核实际费用及归属；报价、费率、限额不是实付 | 交易内保留对手腿但不记入本人；未知 orderHashes 可能被忽略，未命中不证未建单。已知在途、迟到履行、费用不合、归属或实际占用不明即拒，不因空 T、相抵或无分项放行 |
| 可用、冻结、划转、待结算等账户分项 | 据 SPEC R28.3 的公开 REST v1（info 1.0.0）定义，在下述适用范围内 AccountData 不直供这些金额，balanceOf 不分冻结，盘口 settlementsPending 非账户列。仅此类不直供分项及不可穷尽的隐性或迟到尾险按项记未知、范围、依据、影响，无金额、不推定可支用；不要求证明全平台或未公开接口不存在 | 适用定义直供则每槽及运行相关读必须实接实核。能力不明、未接、权限不足、403/404、超时、缺字段或页、游标循环、解码失败、超限均在首个依赖点拒并报字段、来源、时点和缺口。单响应缺字段不是定义依据；已知冻结、待撤、异常待结算、实质矛盾或无法解释的差异不能列未知 |

**先固定适用读面，不能按请求成败选协议。** 以 SPEC:70–77 为本案定义依据，在原 reader 内固定各项对象、单位、截至语义、范围和排除项。每次用实际 `identity()` 的模式、交易户、签名者/验证人对认证 `/account` 地址、S、20、旧身份及本轮 context；核 client 的 API base、部署与 `incident_route`（`account/manual_restart_1d6a/current_takeover.rs:222–230`），实取 chainId，对 market 的 neg-risk/yield 属性选择 exchange、collateral、CTF、adapter，再以链上资产、token 和授权对象反核。部署表不证明协议。按 A、旧贡献及实际涉及市场 ID 取官方市场，沿 `src/service/predict_fun.rs:901–924 read_market` 以实际 category_slug 回查 `/categories/{slug}`，核返回类别身份、市场归属和官方协议标识对受核版本。`:329–332 ApiCategory` 现只留 tags；只在原响应解码处为专项保留定义中的类别及协议判别实值，不推造字段，不以标签、时间、样本 `btc-updown-5m-1797986100` 或缓存选 LEGACY。无归属线索不伪造 token；必要身份/版本不明、覆盖不合或需换协议即停。

**只补有对象的证据。** 目标确属 LEGACY 才采用该语义的 `/v1/orders/matches`（实核 signerAddress 与交易户口径）及认证 `/account/activity`。后者沿原 authed GET 在 `account/runtime_claims.rs` 补取定义覆盖的相关操作、已知订单状态及在途线索，按实际时段完整分页，排他毫秒边界不得漏项；地址版不含订单，断线 WS 不回放，均不能代替。不假定 activity 列出所有划转。每槽从 05、全页及适用活动的实际关联定位需核交易；有停机现金差但缺定位时，只在原块数/时限内用同链 USDT 的 Transfer 日志按户双向定位（原 RPC、固定块向前有界，非全段证明），后槽重核首读已定位交易及新反证，不能由差额猜一笔或由 21 供首读依据。

沿 `account/runtime_claims.rs:74–120,230–268,614` 复用回执身份和日志解码，对影响本次的收付、成交、领取、费用和划转，用实际 tx 查成功回执并验同链规范块号/哈希、时间不晚于本槽锚、合约、双方、资产/份额、方向、实量、费用及状态；逐交易逐日志索引唯一归属，核关联订单与适用结算/库存日志，重复来源合并不重复入账。有差异须以对应区间实测、回执及 D2 分项合计证明已反映，未决、无法分腿、漏项或与既知状态相反即拒。撮合不代结算，不为相容 H 追造旧收据或扫无关流水，不扩 `cash_census` 的 96 块。无显示或仅舍入不单独拒，不要求截图，不设金额容差。以上均是接线要求，不声称目标或权限已证。

**一次确认，两部分同源。** 在 `btc5m_launch.py:1843–1854` 读完并验证首槽原字节后、生成 reserved 与唯一 FINAL 前，同锁向原责任人呈示已核事实。仅此时由本人一次给出以下两部分，分别校验但不分签：

1. 自封存至确认的全部已知交易、充提、转账、领取和其它操作，无则明确无；有则按时间、方向、资产、金额和适用回执逐项对照首读及可得机器事实，不能事后解释首槽账差。声明无已知异常冻结、未决、在途或其它义务。无并发贯穿全程；遗漏、冲突、待处理或确认后并行操作即停。
2. 按首读所绑适用读面和逐项依据，明列本账户及该批次不可观察的可用额差异、未展示冻结/待结算与 H/A 迟到成交、费用、结算的适用范围和影响，仅本窗承担，无法穷尽，损失可能非零；预占和止损不保证损失上限，有反证停新增转人工。不承接未知对象、已知冲突或读取失败。

**受信交付边界（R28.1、R28.3，待接线）。** 信任根仍是 Pascal 指定的原 MANUAL_RESTART 有人批准流程，不是材料目录。主控在该流程核本人、权限、原指令、独验交付的批摘要与旧候选，按本次获准实物固定前置身份摘要、INTENT 和 Reader 各自的 SHA，核历史未用及唯一 `authorization_ref`，按事故身份只交付这一次。逐阶段由获授操作人从该独立批准记录对读本阶段主体、用途、绑定及原件 SHA，在同一受控前台会话向 `launch.main` 直接交付期望摘要（首段为审批容器、20 及 batch，其后各为 21、22）；仅进程内持有，禁止从待验目录、argv、环境或配置回填，重定向、失联或无法核实该会话即拒。此为人工信任边界，不声称程序能从终端、owner 或字符串鉴别人；不发证、不另签历史。每端用受信固定值核实物，不接受请求同时自报内容和期望；Reader 经原受控父进程交付的首帧或冻结 FINAL 取该绑定，child 还须原控制接通，旁路直接进 controller 不受理。

- **只消费一次。** 以事故为键在原批准流程交付时标记已投，不等成功；早拒、崩溃或状态不明也不再交付。固定唯一 U（批准所指定原 `live_paths` 输入根及 `takeover_ref`），同锁核 08、20、容器、全新 run/window/auth（`attempt_id=run_id`），沿 `btc5m_launch.py:2151–2165` 跨日查重并核同事故其它 U/已用标识，不因换引用、根、批准或窗重置。首检时后段件、首槽输入/输出及机器 attempt 必须缺席，随后 `:1837–1842` 排他创建首读输入即本地消费痕迹，禁止删除续跑；最终目录按唯一 started_at 的上海日期推导，不复制其它 U。首检本身不加生产写。
- **私有输入。** U 的 `attempt-reserved.json` 是取证审批容器而非机器 attempt。`btc5m-restart-safety-facts/4`（下称 S）严格沿 `CURRENT_SAFETY_KEYS`，只把 `operator_confirmation` 换为 `read_approval`，`source_evidence_sha256` 只列 08、20。20 严格为 `{read_approval,batch}`；`read_approval` 键为 `subject,authority_ref,scope,binding,old_target,old_guard_sha256,account_identity,deployment_id,asset,source_root,intent_sha256,pre_read_identity_sha256,reader_sha256,batch_sha256,budget_atoms,operations_mode,duration_seconds,not_before,expires_at`，scope 固定为本事故一次只读取证。核两处完全一致及 D1 全绑定；资金归属、无并发和保护仍按原 S3 责任及直接实证核，不沿用旧终态 scope。20 不含自身或容器摘要。
- `_prepare_startup_equity:1843–1855` 完整首读并重开原件后才呈示本轮事实，保留账户独占，不持 broker/发送锁等待。在原期限内按预定路径依次排他交付 21、22，逐步核将交付件及后段件缺席，禁止覆盖。21 严格为 `subject,authority_ref,binding,input_sha256,first_read_sha256,facts_sha256,cash_atoms,budget_atoms,loss_policy,known_operations,no_known_obligations,accepted_risks,confirmed_at,expires_at`；空数组须本人明确无，非空按上列逐行核；风险逐项核范围、影响、仅本窗、不可穷尽、可能非零损失与反证即停。22 由有权者**另次明确准启**，严格为 `subject,authority_ref,binding,input_sha256,first_read_sha256,confirmation_sha256,scope,not_before,expires_at`，只准同次 FINAL、verify 及一窗一次派发，绑定首读及 21 raw SHA。首读及 21 不含未来件摘要。缺任一仅留原已准输入、首读和诊断，不建机器 attempt、不改件重试。

`binding` 沿 `BIND_KEYS`（其中候选只含主程序 `binary_sha256`）。前置域 C 只取 `btc5m_control.py:636–674 public_identity` 的 live 实测对象 `{main_head,bot_head,binary_sha256,files}`，含完整路径→原字节 SHA256 映射，不裁子集。`pre_read_identity_sha256 = SHA256(canonical(C))`，小写十六进制；canonical 沿 `btc5m_live_events.py:102–105`，递归按键 Unicode 码点升序、紧凑 `,`/`:`、Python JSON `ensure_ascii=True,allow_nan=False`、UTF-8、无 BOM、无尾 LF。launcher 锁内首检及复核各自重测对受信 20 与 S，另以 INTENT 原字节、实际 Reader 二进制分别核 `intent_sha256,reader_sha256`；不预填 K0、max_loss、未来批准或最终摘要。S 的 `occupancy_known_clear` 仅核除明确隔离 A 外其余已知占用均清，且无已知 A 反证；真值不证 A 终态、机器核清或资金全部可用。旧版布尔语义不变。21、22 的 `authority_ref` 分别核有权主体及所授范围，不要求三项权限属于一人。准入核真实先后及 `not_before ≤ 首读完成 ≤ 确认 ≤ 使用 < expires_at`，原新鲜度取严；确认自确认时含起生效，使用严格早于确认截止，FINAL 冻结后还须早于本窗 deadline。准入期限不是运行期限。仅同批一窗一次派发，预签、倒签、变更、重放、撤回或状态不可核均失效；后续逐门复核同一确认，不重签。

### R28.D4 原消费者接线、停止次序与验收

- **D28-04/05/08：** 首检拒绝则首读配置、reader、新 attempt/run、发布、CAS、派发均零。`src/bin/btc5m_reconcile.rs:751–766` 整批才写投影；首槽失败只留原允许输入/诊断。`btc5m_launch.py:1819–1875` 物化前须同锁复核选路、资格、原件、保护、时效、首读字节和一次确认的两部分，另验覆盖本次的启动许可；缺一仅留已准证据，无 FINAL、新 launch-attempt 或次读。唯一 FINAL 后 `:1890–1934` 每次创建前和 verify 调用前、回执返回时验同一批仍有效；失败可留已建 create-once attempt，不发布。各槽失败不提交部分历史或新基线。
- **只分一支，不添平行协议。** 原 INTENT、`local_signer.reconcile_account`、公配载体、CLI、子进程参数、审计和控制帧不变。仅私有严格对象辨版：`btc5m_startup_equity.py:304,402–488,503–531,561–625,665–713` 的 `validate_safety/bind_observation/verify_preparation/materialize_final/validate_final/bind_controller`，`btc5m_launch.py:219–234,299,402,1476–1509,1543–1578,1819–1934` 与 `btc5m_control.py:2083–2107` 同步 `src/config/run_parameters.rs:72–93,169`、`account/manual_restart_1d6a/{observation.rs:41–64,percent.rs:48–79,current_takeover.rs:93–250,363–407}`。只准下述成套版本；缺键、额外键、重复键、未知值、降级、缺回执或摘要漂移拒。旧版本不收新键，不把新 FINAL 加入 `_current_history_record` 的可继承集合。
- **输入 I。** `btc5m-startup-observation/4` 沿 /3 精确键集，S 用 D3，`recovery_input` 仍为原 /1 九键八角色（`_read_predecessor_protection:1770–1779`），只将其 `schema_version` 改为 `btc5m-unknown-recovery-input/2`。`safety_facts_sha256` 锁定 S（含 20、batch 和 INTENT 的摘要），不重复塞历史包。Python 组帧、Rust `bind_recovery → check_recovery_sources` 及后续各槽从实收 `I.candidate_identity` 按 D3 重算前置摘要，比 `S.read_approval` 及重开 20 的同名值；核 `I.binding` 与 S、20 同绑且主程序摘要等于 C 对应项，首帧另核实收 INTENT，父端每次调 Reader 前另核其路径及实物摘要。再核原 guard 摘要、直接八角色、accepted_seq 和唯一 unresolved，交叉核 D2；guard 的 DB 真值由锁内 Python 核，Rust 不假称读 DB。`input_sha256` 为 I 的 SHA256。新对象沿 `recovery_canonical:620–633`（键排序、紧凑、ASCII 转义、无浮数、atoms 十进制串、单 LF）；文件取 raw，旧候选、guard 和不含批准的公配身份沿原无 LF。S ≤49152，I、Q1、业务及观测各 ≤32768，结果 ≤4096，首帧、preparation 和机器 attempt 各 ≤65536，公配 ≤131072 字节，实际编码逐件验，超限即停。
- **先打通真实入口。** `src/config/run_parameters.rs:80–103,179`、`account/manual_restart_1d6a/{observation.rs:46–76,percent.rs:48–81}` 已辨首帧 /4、S4、I2（输入 /2）、FINAL /5，不重写。`observation.rs:180–205 observe/read_for_reconcile` 接 `account.rs:313–315 → read_runtime_account_observation(None)`，当前不似测试 `:1707` 显式建 scope；仅专项在这两处新 reader 安装 context 后、读前按 `context_request` 核同 run/window，调用 `begin_history` 初始化一次，否则 `startup_history.rs:261–265` 可先拒。不得重置已用实例。seed 沿 `fills.rs:66–67` 原入口初始化，运行绝不重置。
- **替换判据而非删除门。** `account/runtime_claims.rs:774–807` 现冷、热均恒拒 `R28_SLOT_MATCHES_FEES_ASOF_COVERAGE_UNKNOWN`。在该分支保留实际首错，前移 D3 目标协议识别到采用对应查询语义前；一次收齐 D2 历史、同块身份资金、OPEN、适用读面、持仓退休和已知变化，逐项核齐才成功。该码仅留给确实不能确定成交、费或截至覆盖的输入，具体读错仍按原因拒。专项与普通在 `:809–839` 分开生产局部值，复用 `:840–1022` 账户快照、claim、generation、lag、现金及清理路径，不跌入普通二次读取、旧逐单 `qualify/recovery_facts` 或旧付款证明。冷槽由实测和已核退休行构造解释及 Q1（`ValidatedCurrentTakeover::facts:904–917`），不靠旧 claimed_cash_matches 或 K0 自比；原 claimed_win 仅兼容投影。运行用同批退休解释分离本窗仓和 claim，不能靠旧 `cleared_history` 有 H 的 proven 行。`fills.rs:770–771 → account.rs:369` 的独立复查也须在专项按同 scope 取完整视图对退休明细后仅返活动项。
- **同次结果。** 在 `account/runtime_claims/current_takeover.rs` 的现有 `RECEIPT` 路径只为本案保留 Q1、`business_facts,observation_evidence` 及 result 实值。先核完两对象、版本、长度、摘要及本槽末门再交付。`capture:449–470` 现在只装 preparation /1；按核过的版本组装 `btc5m-unknown-recovery-{business,observation,result,preparation}/2`，沿 /1 仅 preparation 增上述两实值，保留 phase 必备键、Q1 和 `approval_cash_checked`（仅 OBSERVATION 为 false），result 仍为 `schema_version,input_sha256,business_facts_sha256,current_takeover_facts_sha256,observation_evidence_sha256`，再核自身摘要。`src/bin/btc5m_reconcile.rs:751–766` 仍须快照及首尾链头通过才 attach、输出；两次 Reader 不安装历史，离开作用域清待装值。seed 无须靠 capture 激活：同一判据在 stage 前原位核同两对象，仅 seed 留同代 pending 至末门。任一失败或取消由 `RecoveryGuard` 等原 scope 清理 receipt 及 pending，不留半成功。
- **稳定域。** business 以 `partition_sha256,contributions_sha256,incident,visible_sha256,coverage,changes` 替代 `orders`；按 `account/manual_restart_1d6a/current_takeover.rs:785–862` 核原序分区、贡献、A 约束摘要和已过界/核销仍 UNKNOWN、含空行的规范经济集，绑定 I 及 Q1。`coverage` 精确分 `scope,measured,unknown`：scope 绑定目标类别/协议版本、户与模式、部署路线和 D3 逐项定义（对象、单位、时点口径、范围、排除）；measured 按项及对象给实值（Q1 已有项引用同一投影，另列 allowance、适用直供项和状态）；unknown 仅列不直供分项和尾险的对象、范围、依据及影响，不带数。按项和对象排序、互斥无重、与适用清单精确相符。`changes` 仅为封存后已知且已核操作，逐项留来源关联键、实际时间、种类、主体、资产、方向、数量、费用及单位、结算和已反映依据，按时间与唯一关联键排序，非旧腿清单。`IncidentHistory` 在 `:234–238,724` 唯一构造处携带 D2 可比约束；`reopen_incident_final:150–209` 另保留首读已核定位与稳定绑定，不能拿它替代当槽读取。
- **逐槽域。** observation 用 `interval,block,requests,watermarks,sources` 替代 `orders`，沿原 schema、phase、I 和业务摘要，分别绑定实际读区间、固定块号/哈希/时间、请求顺序与分页终止、各源实际截至及来源摘要；在发起、解码和结束处采集，核在外层观察区间与链头范围内。无披露水位不造值；摘要仅压缩已有明细，不代取证。时间、块、分页轨迹及原始 SHA 各自验，不跨槽判等；共同输入和稳定域含精确现金、Gas、可见集、已核变化、读面及未知界线则三槽完全一致。
- **严解码和呈示。** `btc5m_startup_equity.py:32,530–532,594–615,665–713` 的 `FINAL_SCHEMAS` 仍止于 /4，须只为专项接 /5 并按上列成套分流。Rust `check_first_preparation/check_recovery_facts` 和 Python 同核嵌套范围、类型、去重、实际值与原投影、阶段、来源及规范摘要，非空对象、仅数组或只回显不够。首读整批通过只出待确认回执，先向本人呈示实测、未知、已核变化与依据。21 的 `known_operations` 与 changes 逐项精确一致（无则本人明确空），`accepted_risks` 沿 `:735–781 check_confirmation` 核同批同窗、范围及影响，并以 facts 摘要绑定逐项未知，越界拒。Python 先以首读、I、S、原风险和独立许可核两件，不要求未来 FINAL；Rust 仅在 FINAL 已形成后重开比对。运行复用冻结绑定核承接仍覆盖，不能用旧确认补当期缺读。
- **唯一 FINAL。** `_restart_fresh → _verify_current_preparation/_verify_recovery_result → _bind_zero` 核回执、Q1 和原账户投影，21 的 `facts_sha256` 取首读 `business_facts_sha256`。`record.restart_preparation` 沿 :1855–1872 的 recovery 键，另加 `confirmation_sha256,launch_permission_sha256`（21、22 raw）及 `confirmation_file`（21 的 `dev,ino`，供父子核同一短锁对象），保留首读 raw、context、I、业务和 result 摘要。`btc5m-manual-restart/5` 沿 /4 精确键集只加前两摘要键，嵌 S 与 I，`verified_evidence_sha256` 锁机器 attempt；无未来值、自指或第二 FINAL。仅首读得 K0 后可按原 bps 推导 loss；21、22 均通过才按 `btc5m_startup_equity.py:576–621` 物化 `max_loss_usd` 和唯一批准。此后才算新 `candidate_digest = SHA256(canonical({"candidate_identity":C,"public_config_identity":P}))`（D3 无 LF、小写十六进制；`btc5m_live_events.py:783–786`、`btc5m_launch.py:339–352,372–376,411–421`）。P 的 `sha256` 取**含完整 FINAL 批准**的实收公配 canonical 摘要，`initial_cash` 取 `controlled_run.budget_usdt`，`max_order_usd,max_market_usd,max_total_usd,max_loss_usd` 原值取 `strategies.limits`；不是批准内去批准的 `public_config_sha256`，不回填 20、S、I 或 FINAL。launcher 重测 C 对 I、从冻结最终公配重建 P，锁定结果对待发 activation，发布读回及派发前再比实发值；controller 在建 run/设新 guard 前从实测 C 与实收完整公配重算，核 I、已发布 activation 和拟写 context（`btc5m_control.py:2146–2172`）。child 在 `src/config/controlled_live.rs:423–432,496–508` 读 context 时、seed 前，从实际加载的同份完整公配保留未裁剪 JSON（含批准内 I 的 C，核 D3 绑定及本进程实物），按 Python 原数值及转义规则重建 P 和最终摘要，分别比已发布 activation、实收 context；现有两者互比不足。只在内部传值，不改公共协议；重算不可得或不符即拒当道及后续。verify、seed 按 FINAL started_at 和 run_id 定位 `launch-attempts` 下机器 attempt 及首读副本，按 I 的 08 所在 U 核首读原件与副本逐字相等，重开本端同批来源，核签认、许可、时序与原公配，逐槽新算 I、业务、Q1 及账户经济值对批准，时段、块、请求、水位和原始 SHA 各自核。verify 另冻实际次读文件及规范化件，随原 `startup_verified_files` 复核；seed 在同一 broker 原读内消费，不以成功回执替代、不增加 launcher 读。
- **各写前：** `btc5m_launch.py:1790–1816,1912–1934,2285–2327` 复用冻结文件和 recheck；同锁核原选择、资格、批准与确认仍有效、候选/来源、保护、双槽与时效。不只在 activate/rotate 入口检查：保存前像、写 pending、原子发布前均核旧 activation/旧 guard，发布读回后核新字节与旧 guard，CAS 前同核、只删相同记录且恰一条，读回核缺席及有效性，派发前核新字节与 guard 缺席，原锁交接一次。失效拒当道及以后；部分写或结果未知保留实际状态、屏障语义和审计，必要读回不省，转人工，不重试、不刷新前像、不自动回退到普通路径。
- **seed 只在末尾发布（D28-05/08）。** 现 `live.rs:782–798` 先写 inherited、成功读、baseline，后 flush 和 commit，不能沿用此顺序。专项 `seed_predict:676–805` 持原 operation lane；控制就绪且实核同一批准、21/22、来源后，在同 broker `begin_startup_history → account_snapshot → seed_cash → positions` 独立核齐。将 `live_control.rs:1583–1600` 拆为可失败的纯校验、构造 `LiveAccountRead` 与无失败安装；inherited、快照、开账值先只在局部。用候选值准备原 STARTUP 核对事件，锁外 flush（只证明该次观察，不表示安装成功）；期间无 baseline、成功读或可发资格。回 State 重验同代、无本地风险、完整性与时效；在下述末门内调原 `commit_startup_history`，仅 `startup_history.rs:317–358 commit_history` 同 scope、无冲突且 pending 快照相等才转 committed，专项用非阻塞写锁，争用即拒。其后同临界区只移动已备值，一并安装 inherited、读回执（含 FINISH_ACCOUNT_READ）、baseline、`P=0`、`opening_claim_cash=0`，再报 gate 成功。此前失败/取消由 scope 清理守卫经原 `begin_startup_history` 清空本次未提交缓存（仅持有该代独占时；否则废弃该实例），不重读；保留已刷事件和失败原因，停新增，无装账、预占、签名或 POST。
- **运行先验整批（D28-02/09）。** `live.rs:972–1043 → live/claims.rs:read_runtime_batch/resolve_batch` 读前核同代控制；`account/runtime_claims.rs:771–802,937–954` 每条正常、等待及 claim 路径均先完成 D2 全页及 D3 适用读，按本窗 committed 对照逐笔核 H/A、旧款与已证本窗交易、费用、领取；`cash_census:286–338,533–543,701–728` 仅在原可用锚及 96 块限内作证，不扩扫。未解释、读失败或旧项变化先返回错误，不能在 lag 合法分支消失。将当次通过的明细校验结果限于同一 read 调用、身份、快照、closed 与 generation；不用全局成功位。沿 `applied_deltas/runtime_payouts`、现金和库存等式核可归属增量，不要求运行仍空仓或同 K0。仅净额相合不够。
- `live.rs:1042–1071` 在 State 与 `with_runtime_claim_read_fence` 内重核上述整批对应、版本、原 R22 边界及确认，预检所有官方结果、成功读和待记 claim（含幂等、金额及冲突），过末门才可执行**第一项** `commit_r22_official`，再安装读、promote/credit 一次。不能等到信用处才判反证；同读合法款或净额相抵均不救，整批拒绝不动官方状态、账、成功读或锚。原已提交账不撤销。`:1096–1101` 事件刷出后 `promote_cash_anchor` 在原版本围栏内另验末门；失效不推进。失效/反证清新增资格、废未用 permit、留审计转人工；提交后 I/O 异常保留真实进度停新增，不重放。必要尾查独立保留，不拿失败读续时。
- **资金（D28-10）。** `btc5m_startup_equity.py:331–338,582–589`、`account/manual_restart_1d6a/percent.rs:92–117`、`live_control.rs:1689–1710` 沿原精确算法。K0 仅首读实测正现金，不是可支用额，verify/seed 差 1 atom 拒；独立 B 不得大于 K0。R 取 K0 的 2000 bps 向下整至微 USDT，原溢出、零值及不可表示拒；净亏损 ≥ R 即停新增并锁存。逐笔现金/预占、剩余预算、期限及失败预算各自有效，不能核足不发。换窗、核销或换 K0 不清真实 LOSS_LATCH、不再授额。
- **落实到真实交接。** `btc5m_launch.py:474–486,2285–2327` 在 `os.replace`、`delete_one(record)`、写 launch-dispatch 和实际 dispatch 各自紧前复核，CAS 后核读回及有效性；禁止用一次外层检查覆盖多个写。现在 `dispatch` 先 `lock.close()`、`control.run` 后在 `btc5m_control.py:2169` 重取，不能把注释当无缝交接。专项由同进程 `control.run` 接管原已持 AccountLock 实例（核身份、模式、作用域、锁仍有效；不得重锁或提前 close），同一停止状态贯穿到 `arm_live_guard` 紧前、读回新 guard、`LiveEventStore` 和 `popen` 紧前，最后按原清理唯一释放。原公配字节、绑定及有效期随固定 child argv 的公配交付，child 独立重开原件，未接管控制或失联不允许 seed。无新 CLI、授权服务或继承 fd。
- **停止入口（R28.4.7–8）。** 启动进程从首检起接原有人停止信号、会话失联及撤回，绑定本次 attempt，形成后同时绑定 21/22。单一控制线程串行处理停、交付、每道写授权和 ACK；信号处理只唤醒并置不可复位请求，不在处理器中重入写或等锁。每次不可逆调用紧前先处理待停、验时；调用中进停按已可能写处理，返回先停、做必要读回。监督时沿 `btc5m_control.py:940–962,1028–1057` 禁 ACK、关闭唯一控制管道写端并沿原信号清理，保留首因，不伪造 deadline 帧或 OUTPUT_INVALID。child 沿 `live_control.rs:1930 → live_control/channel.rs:329–388`，唯一 reader 就绪后才可 seed；EOF、期限、异常进原 State 停新增、作废未用 permit。ACK 不续权，发信号不是已停回执。
- **跨进程末门。** State 不能锁父端 close，异步 EOF 也可能排在 ACK 后。仅本例在已核 21 同一 inode 上用 Linux 本地 `flock` 排序，不写内容、不添文件、不拿 AccountLock 充当短锁。父子各自在锁外独立只读打开并钉住，核同一冻结对象；父端在 `popen` 前持排他，完成管道、独占和停止检查后才放开（child 启动同步在 State 外限时等待，断管即拒）。监督期撤回由父端取得排他并保持到关管，不能先报生效再异步关管。child 各不可逆点在 State 及原必要锁内**最后**非阻塞取共享，争用即停；同时对原 stdin 管道零等待 `poll` 查 HUP/ERR/NVAL，即使有残留 ACK 也拒，不读走字节。再验同代、未停、确认范围与适用期限、原双时钟，等号失效。带锁直接提交或进首次 poll，返回才释放；不跨 await、刷盘、等 ACK 或等网络。父端不申请 State，子端不等父锁。读前只验不跨读持短锁，读中停由提交门截断。原件重核在临界区外，不能改件恢复；原独占、同 inode、管道唯一写端或平台能力无法核实即拒。
- **竞争裁决。** 协作撤回先获排他、State 已停、末检见失联或超时，均不得提交；并发且末门先获准，则该不可分交接先于撤回，关管不得插入。异常退出不遵守锁，取内核断管检查作存活判定点，检查前已断必拒，检查后突失联须保守当可能已交接，绝不宣称能原子撤回在途网络动作。父端保留原账户锁至 child 退出和清理，异常退出仍有已读回 ARMED 屏障；无法排序不给新许可。锁/管道异常锁存，原必要尾查不停。
- **发送落点。** `taker.rs:222–270` 分配与预占前、`fills.rs:429–433 → live_control.rs:894–896` 签名前、`live_control.rs:1106–1131` 消耗 permit 前分别验，不能把短锁从 permit 持到等 AccountGate。`:1142–1167` 的 `last_clock_check` 在原 State → handle → AccountGate 内做末检，诊断准备后紧贴返回重验时钟、10 秒新鲜度、同代及原全部策略、额度、锁存、幂等门。共享锁守卫留在外层 `with_send_permit` 栈上，跨 `account/controlled.rs:133–142` 标记及 `request.rs:169–177` **真实**首次 poll；不得在 check 闭包返回时释放。已耗不归还；进入后即停、Pending 或立即错均只认原请求，保留可能在途、UNKNOWN、预占与尾查，不再新增。

**按 SPEC:103–120 落到原夹具，不另立通过口径。** 以下均待验。共用一组隔离来源，冻结独立期望后单变，逐端记录实际首拒、公开原因、native exit、请求与副作用次数、未抵达段；旧归档成功断言不是正控。不得直接注入成功回执；仅模拟外部边界，不能把夹具结果报为真实账户或历史原件签收。

- **D28-01/04/05**：扩 `tests/test_btc5m_reusable_restart.py:35–52,1969,2115–2149` 与 `tests/test_btc5m_rr27_restart_refusals.py:47,590,682,737,990`。独验换旧次读/监控/Reader/轮换派发，交付后换批、贡献、A 或自算重签分别拒。按 D2 验 20/22、各 16 子限、单件/合计和更严限恰满与超一，路径复用、异摘要及同字节换 inode。以下均待验：隔离 08 仍能独验 18 件并导出四键批，夹第五键拒交付；直接资格另给事故代 08 与 guard，合法无 K0、无 max_loss、无未来件的前置批准只准首读。缺 08、以 18 代 08、同义 JSON 换 08 字节、guard 错代、批四键任一错、最终摘要冒充前置、同二进制换 `files`、S3、缺帧或锁存均在首检拒，零首读配置/Reader、机器 attempt、run、发布、CAS、派发。首读后换 I 与 S 的绑定，物化前拒，无 FINAL 或次读。反向以前置摘要冒充最终值或同 C 换 FINAL（仅改批准、其余公配不变），分别注入 launcher 发布前、controller 建 run 前、child 读 context 时：依次断言无发布/CAS/派发、无新 guard/run/子进程、即使 activation 与 context 同错也无 seed/签名/POST，保留既成现场。合法 H+A 走双读、一次派发、同 broker seed，B≠K0；各写前换件、CAS 错数/未知、读回失败按阶段断言。另进程在交接前中后真实争抢同账户锁，至清理前均不得取得；断锁不得派发。`live_control/tests/startup_history/startup_equity/current_takeover.rs:90–124` 补错槽、±1 atom、flush/commit 失败及读中失效，查无残留读、历史或 baseline。
- **D28-02/03/07 → 08 → 05 共用正链。** `account/runtime_claims/current_takeover/tests.rs:1676–1892 r28_native_history_consumes_every_page_without_detail_or_partial_receipt` 的 `:1871–1874` 目前只断言恒拒、无回执，#5817 自测不证明可达。保留现有失败注入和实数请求断言，按 D3 新增实读调整轨迹；原末例明确抽成缺截至覆盖单变，精确拒该码，另以完整协议响应、原始页和链证据走 `ReadOnlyRestartReader::observe`（不用手建 scope、`capture(...,{})` 代替），干净分支只准成功。连同 `account/startup_history_tests.rs` 测全 51、T 空、无旧逐腿表、相容 H 与同交易对手、原空腿、已领及零赔付、A 已严格过界，构造和前后详情零尝试但 matches 全页。实核费用、冻结金额按适用定义未知，分别断言值和无数值的依据；无图或舍入不挡。首读必有 /2 实值回执、无 FINAL/启动/授信。再以有成功回执且已反映的停机划转使新现金不同旧值，核 changes 只列一次、K0 恰为实测。两例均由原投影及 attach 经 Python 消费，接本人一次两部分（无或逐项）、另次许可、唯一 FINAL、verify 与同 broker seed，B 小于 K0，换时段/块/页序仍同稳定结果，不重复入账。实测各段，不以手填回执或全拒代正控。
- **同链单变。** 独验换旧双读一项、82 可比冲突、两读间新增却在 82 前；首槽变费用、A 腿/到期等号、假 FINAL、未知 token、冻结、待撤、在途、迟到、缺回执、相抵一项无据或同显差 1 atom；另变目标协议不明、仅样本、未接、403/404、超时、缺字段/页、循环、解码、持仓排除、漏真实占用、Gas 或 allowance。保持其它前置合法，各在首次可知处拒，不等 21；晚槽再改单项稳定事实、已核变化或未知依据，拒重开。沿 `:1826–1862` 保留末个退休项失败、无回执/部分 stage、proven 或安装；核原 D28-05/08 逐阶段副作用。仅缺现实来源时标未证，不把条件夹具作实际准入。
- **D28-06**：原 Python 两组普通 E→N2→N3、九早拒及合法前置晚拒；保留上述 Rust 原全 D GET、查无与存在零量分判、严格终态、旧 1d6a 绑定/错用、R18 冷热、UNKNOWN、到期与发送反控，不改成二选一。
- **D28-08**：前述 launcher 夹具走本人明确无/有操作、缺一部分、预签、缺许可、并发与跨窗复投；复用 `live_control/tests.rs:3119` 真锁与首次 poll 探针，配真实管道和独立打开的 21，逐门插撤回、失联、到期等号。阻塞 watcher，残 ACK 关管、耗 permit 后末检前停、已进首次 poll 再停分别见 0/0/1 次；在末检临界区反向争排他不得插队。验停后零新增与在途尾查。
- **D28-09/10**：上述运行 `current_takeover.rs:322–354` 的 N25 正常重复与同读现金差只作起点，避开先撞 `LOCAL_ACCOUNTING_UNPROVEN` 的无效反例。先证同读可新装结果及非空 fresh，实装入账一次、重见幂等；原空腿变化、旧款、未知费用单独/同读/相抵及撤回，逐一量首笔提交入口、成功读、信用、锚、首次 poll 均不增。沿 `live_accounting.rs:1419` 和原受控发送夹具验 R 下 1 atom、等于、超过及独立现金/B/剩余额度不足、真实锁存；低于只过止损项，等于即锁。按 T8 与 T14 同源分证入口拒重授和保护拒因。

**候选绑定与回退。** 限上述原入口、私有辨版与消费、现况核对、停止/提交和夹具；复用原订单、控制帧、策略、公共协议与依赖。依 #5787 可离线实施并构建双制品：在 BOT 原锁文件、工具链及同一离线候选下 `cargo build --locked --offline --release --bin btc5m_reconcile --bin polymarket-toolkits`，隔离 target；记录双 HEAD、实际工作树输入清单、构建参数、两件路径及 raw SHA。按新实物分别固定 `local_signer.py:29–31` 的 `RECONCILE_BINARY/RECONCILE_SHA256` 与 `btc5m_control.py:55–58` 的 `LIVE_BINARY/LIVE_BINARY_SHA256`，核 `LIVE_PATHS` 和包装器实物，先以 D3 前置身份、INTENT、Reader 分别对取证批准，首读及 21/22 后才以同一候选和含唯一 FINAL 的完整公配重算最终摘要，核发布、派发和 child 实收一致；两域不可替代。不以当前诊断 Reader 或 recovery-v3 旧 pin 代签。独验对最终同一候选复核制品输入及实际消费，换件拒；离线测试用例须实命中，隔离真实 data、DB、签名和网络。未发布只弃候选；已写按上文保留现场，不自动复原或重启。

**剩余差量与止点。** Pascal #6077（2026-12-27）取消 R28 历次总人时、阶段上限、I4 累计、独验预留及返修/复验额度，不再因实际或预计工时停工；#5780、#5997 等旧工时安排及 I2 余时仅作历史。平台单次防挂死超时与重试限制仍有效，不是累计预算，不恢复任何已用许可。仅在主控核对及独立 Design Gate 后由主控另裁续接：I2 优先复用已有分区、费用、A、路线和退休核对，先补实际冷入口 scope、协议适用性与已知变动取证，再以真判据贯通原生 /2 回执和共用正反控，保持热读整批拒绝；Python 逐端消费、连续交接、提交/发送、双制品和独验仍按原分工，未验不减项。若需换协议、建平台、改政策、必要接口证实不满足或有可信的非工时超限风险即停报最小缺口。D3 外部覆盖、403 所涉交易资格（上线前核验）、故障防复发、真实材料和当窗授权、实物与独验均未据此通过。

<a id="r27-5100-wiring"></a>
### R27.D6g — #5100 同次 SEED 与单一离线身份（2026-12-12）

依据 Pascal 在 `t_c28bdd07` 的 #5099→#5100、`data/reports/2026-12-12-btc5m-r27-selftest-convergence/report.md` §16:46。以下 EVD=`data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence`，gNNNN 指其 `expiry-v6b-checkpoint-gNNNN`。事实基线为 g5096 `development-delta.md` 与 g5056 `g6-seven-propositions.json`，非新候选成绩。主控核对三层、独立契约审查通过并明确原卡续接范围后才实施；不解除最终 `t_c28bdd07→t_633f0946` 依赖。

#### 1．后续差量白名单（相对 BOT，不叠加旧许可）

| 路径 | 仅限以下接线 |
|---|---|
| `src/service/predict_fun/account/runtime_claims/current_takeover.rs` | 唯一 ordinary 输入变化；仅 `#[cfg(test)]` 独立任务局部槽、极小测试访问方法和原 `qualify` 相位、`qualify_business` 成功点旁观。不得改已有表达式、入参、返回、错误、await、清理或生产可见性。 |
| `src/service/predict_fun/account/manual_restart_1d6a/current_takeover/capacity_tests/rr27_cash_pending.rs` | 现有测试叶的 `PredictFunTrader` 缓存快照、`PublicCashTransport` 按槽聚合与隔离负控；原正例委派、余额及 Unknown 路由不变。 |
| `src/bot/runtime/live_control/tests/startup_history/startup_equity/rr27_cash_pending.rs` | `rr27_public_account_pair_probe` 两读、`rr27_public_cash_pending_history_probe` 真 child 的同次测量和测试回执、同叶独立原生负控；不触及生产时钟或其它场景。 |
| `tools/predictfun/btc5m_pre_send_exit_recovery.py`、`tools/predictfun/btc5m_launch.py` | 仅有限登记、`_v6_pair_inputs` 同规则双测量、`_release_selector` 和 `_reusable_exit_window` 对选中组复核。`qualify_reusable_pre_send→_reusable_bound` 原二次选择和资格算法不改，g5096 普通 `/3` 首读登记不动。 |
| `tools/predictfun/tests/test_btc5m_pre_send_exit_recovery.py` | `test_rr27_v6_pair_unique_manifest` 保九参数，补 v6c、混搭、唯一性及同叶 G6 采集/来源反例；复用真实输入读取边界。 |
| `tools/predictfun/tests/test_btc5m_rr27_restart_refusals.py` | `test_rr27_rotation_legal_public_chain::measured_next`（内嵌函数，非子 node）、同叶 v6c 身份断言与必要差量；只用模块别名复用，不复制装配。 |

<a id="r27-5120-e1"></a>**E1 · 一次性测试定位勘误（#5120，2026-12-12）。** 仅 `tools/predictfun/tests/test_btc5m_reusable_restart.py::test_rr27_public_nine_early_refusals` 第 2087–2090 行允许更正 traceback 行号：`symlink` 1014→1026、`hardlink` 1021→1033（`_read_direct_source` 的软链及单链接检查），`dispatch-extra`、`dispatch-duplicate` 各 1065→1077（`_reusable_exit_window` 的完整向量比较）。仅适用 `btc5m_launch.py` SHA256 `036f154bb6d845feea48547eac073fb3ab24f4bb9eeb6b2cbf56e3877fc78f75`，由 D6f 修前原件改至 SHA256 `7e277dc5cef1579ff3df955402c59133e159155acd97d06333469760ba71b78b` 后重新锁定；2384 行不增，其余字节、用例、注入、函数名、拒因及无副作用断言不变。重核公开身份及受影响反例，保留原失败；已证两窗正链按适用性复用，不重编、不重登记、不继承执行许可。除本勘误外，`startup_history.rs`、`runtime_claims.rs`、`live.rs`、`capacity_tests.rs`、控制器、签名器、生产 pin/LIVE_PATHS、Cargo、其它源码/测试均只读。第 3 节列出的旧常量若需改写，须另有针对本候选具体行和值的批准，否则不能改。G3 按原档执行：launcher 修前 2380 行，仅收束原条件复核，复用选择器不堆分支；测试叶只承载本职责，触档或需新模块即停，不借旧特例越档。无新 CLI/env、生产 hook、通用框架或外部动作。

<a id="r27-5158-e4"></a>**D6g E4 · #5158 后 Pascal 批准的两项离线验收调整（2026-12-13，YQuant）。** 仅下列范围替代第 1 节、步骤 7–8 与历史 #5000/D6e/D6f 的相应装配限制。RFC V1.68、SPEC V1.69（尤其指定 Unknown 到期必拒）、E2 双 HEAD、E3 修后叶和生产规则不变。原 Gate、旧执行包与历史结果不向本次转授。

- **A，原消费者不改。** 仅 `tools/predictfun/tests/test_btc5m_control.py::ControlledLiveSupervisorTests` 的 `test_current_candidate_identity_reaches_signed_dispatch` 和 `test_current_public_identity_covers_upstream_and_loaded_files` 允许在原 159 槽上增补真实 `native_stream` 必需的只读 lib-test 源/公开 fixture、已安装工具链及按 Cargo.lock 限定的离线依赖；逐项固化来源、目标、身份、模式和用途。保留原 `cargo test --locked --offline`、精确 selector、帧和 120 秒超时；可同输入私有 fresh target 预编译 lib-test，不用替身、旧制品或直接调 lib 代证。禁整 HOME、.cargo、registry/缓存及所有工具链泛挂；不读凭据或宿主私有配置。
- **B，仅两处测试叶。** `src/bot/runtime/live_control/tests/startup_history/startup_equity/rr27_cash_pending.rs`（修前 782 行）仅给 `rr27_public_cash_pending_history_probe` / `rr27_public_cash_pending_history_case` 接入既有 `expiry-unknown` 指定情景：复用原 Unknown fixture、同次 writer 及实派输入，受监督分支走原 `watch_broker`/stdin ACK，不并用 `ack_next`；保留独测进程内 ACK 和其余场景。`tools/predictfun/tests/test_btc5m_rr27_restart_refusals.py`（修前 1073 行）仅追加同链拒绝用例，复用 `restart.rr27_test_timeline`、已有 `RR27_EXPIRY_TEST_CASE`→`bootstrap_public_history`→`BTC5M_RR27_FIXTURE_CASE` 与原 child，不新增故障转发、环境协议或 selector。两叶各 ≤1200 行，不改 account transport、既有 Python helper 或生产文件。
- **实证边界。** 原 synthetic POST 委派成功后一次丢回应，由原 adapter 产生 Unknown；核预占保留、无重投、双钟到期、首因与 DEADLINE 分层、原完整 finish 和终态。核同次真实监督、ACK、账册、严格 `read_live_run`、store/ended 和 launcher 对前驱的精确拒因与阶段，不得以提前失败、人工帧、旧私密输入或独测结果代证。保留原正常对照。按新两叶重锁受影响账册及布局，重编独立 lib-test；两 ordinary 依赖不变才复用，不重登记。B 运行保持 159 槽；独立 lib-test 构建仅取经核的原构建输入差量和上述最小工具链闭包。按步骤 7 分别核准构建与动态原件，禁网、清环境、私有目录与原 Git 限制不变。漂移、越界或首错即停，保留失败和未证项。

<a id="r27-5194-e5"></a>**D6g E5 · #5194 后 Pascal 批准的离线批次与 Unknown 分轨（2026-12-13，YQuant）。** 仅替代本次 E4 A/B 的分段准入方式及 B 测试装配冲突处，不改公开语义。依据 RFC V1.68:30、SPEC V1.69:59、292：丢回应不等于最终未决，提交标志不是成交闭合证明。Run 4635 正常对照仅 `NORMAL_COMPLETE`；同单 9/10 UNKNOWN → 12 FULL/MATCHED/FINAL → 13 RELEASE → 15 零增量重读 → 17 HANDOFF → 18 STOPPED，后因原测试误要求仍为正预占而 panic，`PROCESS_FAILED` 不证明前驱拒绝。#5191 及更早许可已消费或失效，原 RED 和未测项保留。

- **仅测试差量。** 只准 E4 B 的 Rust probe/case、Python 末段监督反例及第 1 节 `capacity_tests/rr27_cash_pending.rs` 中该离线 fixture 的最小分流。保留原 `expiry-unknown` 丢响应且成交可核实路径、独测 ACK、正常对照及其它场景；另在同一测试 case 通道中隔离一个未决值，仅作用于本单成功委派、一次丢回应后的成交证据可见性，不污染历史/seed、其它订单或账户读取。不得伪造零成交、写终态、改真实 transport、生产实现、原 helper、协议、依赖或新增原生 selector。优先复用同一 Python 函数及共同断言；该叶原 1199 行，仅两情景差异及其同次证据可越 1200（上限 1300，独立审查；再扩场景前拆分），两 Rust 叶各 ≤1200。
- **两种终态分别验。** 沿 E4 原桥、原 writer、受监督 child 与父 stdin ACK，各自新窗，真实 adapter 产生 Unknown、单签单投，核同 hash、到期仍正预占、双钟、首因与入口停机分层、完整 finish 与末次订单执行查询。原指定 `expiry-unknown` 已核实组须有停后双钟匹配的权威新账户回执及完整权威成交、足额闭合才释放、重读不重复入账，执行可闭合，现金仍不完整且需接管；未核实组须实证缺少充分成交依据、正预占未释放、UNPROVEN、执行未闭合，不将缺证推为零成交。两组均须正常收尾、原严格 reader/store/ended 一致、非正常前驱，原 launcher 分类与首次拒绝位置逐组按源码锁定，拒后无新派发或后继写；区分事件 run_status、会计状态和 reader 结果，不以崩溃、提前失败或任意同码代证。不得删减未决组原证明义务；若实际路径与契约不符，留证退回，不绕保护门。
- **#5197 末次读回分层。** 新增未决负控不是原指定 case 的替代。必须核同单到期后原 `sync_predict` 实际消费缺证快照，非硬错误早退，baseline 存在、attempt 未 Closed，结合 `live.rs:978–987,1253` 证明 `check_runtime_account(false)` 在账户读取前返回。以同次执行事件、finish 前后回执身份/双钟（缺失或原旧值）及账户专属调用或对账事件差量交叉验证，严格断言无新账户回执、无正常封存、无预占释放且仍须接管。不得把执行查询块头、旧读、无回执单一事实当成新账户读或跳读证明；不得人为禁用账户接口、补调、改参数、改终态或放宽原指定组末读。不能证明则未通过。仅此新增负控核原路径跳读，不抵扣 SPEC:292 或任何正常前驱的权威末读要求。
- **一次核准，按依赖执行。** 原 Validate 卡在主控核修后差量、确定候选及有界清单后一次准入。仅本批允许以固定模板、输入与输出派生规则事前核准，reviewer 在本人新 scratch 按步骤 7 逐段展开并封存精确身份与 argv 后才执行，不再逐段报批。先静态预检全部源/依赖、链接器及 cc 链、挂载与新路径；fresh lib-test build-only → 由同次成功构建的唯一 ELF/.d 核输入闭包并锁身份 → 四原生精确列表、原 Python 入口精确收集 → 正常对照及两 Unknown → A 两原例各私有同输入预编译及原 Cargo 消费（120 秒不变）。派生仅限该批次既定上游制品和隔离输出，不容许刷新外部输入或自选新命令；普通制品只在两 `.d` 输入未变时复用。除列明差量外 E4、步骤 7–8 隔离、只读、五 Git、身份、停止和证据要求不变。成功阶段用原卡进度记录，不 block；首次真实失败、必需依赖被拒、身份漂移、越界或需要新决策即停，保留同次原件及未执行项，不重试。其它矩阵、旧包与生产动作未获准；批次通过不等于整体验收通过。

#### 2．S1/S2 接线及可达性（行号均为修前）

1. 真实 child `:308–355,385–433` 已读取本次公开 FINAL、原 manifest 和实派参数，`for_live→install_restart_entry_context→r25_seed_broker` 后同一 trader 进入 broker，原 `check_window` 和时间构造保留。只在指定普通 N2/N3 的原 `:389` 调用外，以测试专用 `PredictFunTrader` 的 `pub(crate)` 关联方法把**原 future 一次**放入独立 Tokio task-local scope。方法在第一行白名单文件内定义，避免从 bot 直访 `runtime_claims.rs:5` 限域模块。入槽记该 trader 实例标识（只在内存比较）、上下文、批准与空 baseline；不设 `RECEIPT`，不包 `cap25_measure/capture(true,…)`，不另调 seed，不改变原 task 或钟。
2. `live.rs:676–800` 新 baseline 分支的 `account_snapshot→runtime_claims.rs:934–951` 在非已闭路径调 `qualify`。在其 `:172–176` 读既算 phase（普通 recovery=None 时元组并不传 phase），只向已开测试槽记次数和实例；在 `qualify_business:254–255` 原身份、声明、预算 bind、`request.facts`、recovery 校验均成功后、原 RECEIPT 写入前，借用复制本次 facts、声明、预算和相位判据。观测不得反向参与结果，零/多次均在外层失败，不在业务中 unwrap 或返回新错；scope 退出、取消、错误均丢弃，无全局最后值。要求同实例、一次 SEED、无 restart_observation、无 RECEIPT、无 recovery。仅外层在真实 seed 返回 Ok、原 `record_account_read`、baseline、开窗记账及适用的 history commit 成功后认领。用原 `startup_settlement::canonical_lf` 与 `sha256_hex` 从这份局部值生成测试 `seed_preparation` 的 `current_takeover_facts` / `current_takeover_facts_sha256`；不是新生产 receipt，也不是批准反填。
3. 冷读 `:156–205` 的元数据 fixture 已丢弃，不计入。每行另建 fixture；`n25_fault_trader` 经 `startup_history_tests.rs:1115–1119` 新建冷 trader、沿用原运输后才是实际对象。observe 在移入 `from_fixture` 前（`observation.rs:131–140,163–168` 只换上下文，原对象执行读），verify 在 `read_for_reconcile` 前，child 在 `seed_predict` 前（`startup_equity.rs:147–169` 同一 Arc 安装到 broker），由 account 后代测试叶方法读实际对象 `bound_orders` 与 `history_proven` 的键集（`predict_fun.rs:1252,1258`），要求初始空、与 D 交集空；不清缓存，不以 source 或元数据实例代证。每槽独立计量原 future；保两读既有 `cap25_measure`，绝不把桥接 `operation=seed` 分支当第三冷读。
4. 在 `PublicCashTransport::rest/rpc` 外边界按实际请求/成功返回累计 REST、RPC、POST、全局与按 hash 的 matches 页、订单详情及必要市场查询；分开标注 `pages` 内委派和既有 live `facts.*_calls` 增量，不能漏掉 history 分流或把内外相加。用内存频数表核成功 GET 键及重数，另核已知 fixture 经济腿/净库存与 market、condition、pair、链读对应，输出仅计数、集合核对和稳定 Q1，禁逐单时序/路径日志。`startup_history.rs:647,670–726,738–766` 先按事件防重、合并 D，再遍历 HashSet；非 recovery 的 bound 跳过与 proven 复用均不会执行该键初读。要求成功详情键恰 D、每键初读及 `:875→fills/history_execution.rs:18–21,151–155` 前后读各一，另有完整分页、闭合与 `:914–936` 入账。以实测重数和空前态、同一轮唯一遍历共同证明 `history_orders` 和零跳过/复用；市场资料同槽复用不是历史缓存命中。不能由 D 长度或总量倒推。若计数丢失、额外读取无法分段、实例不明，报槽与缺列，不增生产钩子。
5. 两读沿原 `reusable_slot` 提供实测汇总，child 在原 create-new `config.parent()/rr27-seed-consumption.json` 补同次证据（测试版本与读取端同步，`unobserved` 仅移除已补项）。`measured_next` 在原调用返回后按本次实际 config 定位，核原 `native_requests/native_receipts` 仅 observe、verify，两完成先于发布、CAS 读回、单派发和 child 完成；绑定原首读 bytes、reserved、FINAL、次读/投影及 child，逐窗执行 S2 全表。`current_takeover.rs:194–219` Q1 按数值 token 排序，零赔链库存须为零或等于历史量；基线六字段按唯一 token 多重集对照，不能把 HashSet 遍历当声明序。核实际签名、POST、attempt、预占、claims、holdings/resting、opening_claim_cash 为零或空。保原 guard 查询/效果顺序、N3 只-consume-N2、前驱保护并集逐件 bytes/属性不变；g5096 的 16/12 和冷读 13/8 仅是旧实测，不作新数据。

#### 3．I：一次性身份与验证顺序（任何一步失败停止，不改旧件）

1. <a id="r27-5126-e2"></a>**E2 · 本轮独立离线验收一次性固定** ROOT `b600cb49e7ae0346858f08611583b0baf27a7d93`、BOT `405fb3879053e043193dce2a4acecab0fdd5967d`；#5033 的 ROOT `3b1d2977ec70493bc1bd7d04f81638fe25cf7ee3`、BOT `a0695e11c59c9e76551a1732082477b5598d07f2` 仅绑定历史证据。再漂移即停，不动态跟随。核原件、两目标 manifest/ELF/depfile、源码与 runner 的 SHA/inode/mode。第 2–5 步的开发构建、封存和登记已完成，不重复；旁观前原文件 `EVD/expiry-v6c-checkpoint-g5100/before/src/service/predict_fun/account/runtime_claims/current_takeover.rs`（`ed1f7a293243761e200e8d7c37e1d29e1db5245a5a3725f026b441410692ae81`）仅作旧选择器组件回归。预固定下述路径和唯一 label/nodeid、权限及读写边界；路径占用、需额外挂载或原卡未含精确许可先停。
2. 完成全部 Rust 测试差量，再按原工具链与构建配置在全新隔离 target 用 `cargo build --locked --offline --bin polymarket-toolkits --bin btc5m_reconcile`，原 profile/flags 保持；另隔离 `cargo test --locked --offline --lib --no-run`，lib-test 独立绑定，不充 ordinary，不改生产参数。记录实际 argv、exit、ELF/原生成 `.d` 原字节 SHA、输入和工具链；核 `.d` 首规则的目标与实际产物，BOT 相对化输入加 Cargo.toml/lock，拒绝漏项、越界、歧义及超限。各自路径集同 v6b 各 83 项，仅上述旁观文件 raw SHA 改变，两个测试叶均不得进入；原始字节逐项重算，非 Git blob 或剔除测试行。任一不符 STOP。
3. 分别比对原 live 与 reader（R27.4d）。双同仍用新路径与新输入；任一不同，停在 scratch，提交实测双 SHA、差异原因和构建闭包，未经明确批准不登记、不改断言。异 live 不得碰其它已占键；仅 reader 异仍按同 live 键。符合后只准 create-new `EVD/artifacts/recovery-expiry-v6c/{polymarket-toolkits,polymarket-toolkits.d,btc5m_reconcile,btc5m_reconcile.d}` 及 `EVD/artifacts-recovery-expiry-v6c.json`，从真实产物逐字节核回；manifest 沿原两目标各 `path`（新绝对路径）、`sha256`、`depfile_inputs`，不含自身、Python、runner 或 lib-test。算定原件 SHA 后才在 Python 一次登记，含双 ELF、双 `.d` 摘要与新旁观输入 pin；无预填、无运行时更新、无读旧件当新构建。部分落盘或冲突只保留并停用，禁覆盖、另换后缀或恢复旧源混跑。
4. 原 `:404–458` 保 `_V6_MANIFESTS` 恰两份；另设 v6c 单项常量，不把新值写入旧键覆盖旧值。仅异 live 时同步追加 `REUSABLE_RELEASES` 和 `_REUSABLE_RELEASE_PATHS` 同一新键，必须在原非 `_V6_PAIR` 快返**之前**处理。对受控键按实测 BOT 旁观输入区分不相交组：旧两份均须绑定上述原 SHA，新组须绑定唯一且不同的新 SHA；live 键与组不符、未知、登记重叠或数量错均拒。此分组只排除不可能匹配项，不构成认证。按组固定目录读取两 ELF/`.d`，旧组用 `recovery-expiry-v6`，新组用 `recovery-expiry-v6c`，核完整双目标映射、manifest raw SHA 与路径，恰一命中才返回原 `(path, digest)`。保真实受限读取、普通文件无链接、owner、0500、nlink=1、ELF ≤268435456、清单和各 `.d` ≤131072、每目标 1–128 输入且累计 ≤4194304。启动器 `:1081–1124` 从同一选择结果复测该组双目标、实读 live 映射与所选 inputs 相等并重选相同 tuple，再按原实测 path 构造 child、producer 和 evidence；`_reusable_bound:521–578` 仍重新选择、验证因果源码、Cargo、生产者、唯一 E、退出和完整 A3/A4。不得只扩字典、凭同 ELF 混路径或以历史自称选组。
5. `test_rr27_v6_pair_unique_manifest` 旧九参仅在其 `_read_file` 测试边界供应已核旁观前原字节，old 再用原 controlled 修前件、current 用 v6b；其余负控逐一保留，禁止覆盖真实树。新正控不替换输入；增加旧/新路径、单目标、另一组 reader/depfile、源漂移、缺件、超限、未知键、零/多匹配及二次选择漂移反例，核原拒因及未发生效果。旧 `test_rr27_actual_public_identity_and_ordinary_binaries:640–656` 只认 v6b，保历史原断言，不作新正控；新叶 `test_rr27_v6c_public_identity` 严格核新清单路径/摘要、两 R25 二进制实值与固定路径，再调原 `bind_current_ordinary_candidate`、`public_identity` 和原候选消费者，核两真实 HEAD、独立预固账册、五路径及双 `--help`，不以 binder 自算值自证。
6. E2 仅准开发在 BOT `tools/predictfun/tests/test_btc5m_control.py:508–509` 和 `tools/predictfun/tests/test_btc5m_startup_equity.py:1104–1105` 分别将 #5033 两个字面量按 ROOT、BOT 顺序替换为第 1 步新定值，恰四处、行数不变、逆替逐字复原。保留精确相等、前者 :510–511 live 摘要、后者 :1116 自身不在 identity.files 的断言；生产 pin、制品和旧清单不变。独验在新文件中预固双 HEAD 及两处 ref、两测试文件的身份差量；公开 identity.files 只更新前者，candidate_identity.files 更新两者，ordinary_inputs 不变，独立五路径另核。按原文件重核 `rr27-identity-ledger.json`，同路径只认一个 SHA，分列其它测试输入、lib-test 和 runner，对照实际 `public_identity/candidate_identity`、本窗公配、attempt、批准、实派 child，禁止循环纳入账册自身。仅复用输入和运行条件仍适用的独立构建与测试；旧包不得执行，新包仍按第 7 步另核准后复验受影响消费者及反例。
7. 必须在执行前单独核准原卡本次精确 runner（开发 scratch `rr27-g5100-runner.py`，不改旧 runner）：固定解释器、绝对路径、源/测试/ELF/两 `.d`/清单/runner 的 SHA、inode、mode、完整 argv、每例新 label 与 create-new 输出；原 159 项逐项只读校验，变更槽显式旧→新对照，不增删挂载、借目录或用运行值刷新。五 Git 真文件只读、双 HEAD、bwrap 禁网、私有 HOME/TMP、逐例隔离保留，ordinary E 内层 no-procfs 不加 Git。若旧组件原件与新制品不能在各自批准的 159 项布局内分例绑定，列出具体冲突停，不扩大挂载。原 g5096 runner、旧例外和被拒操作均不自动获准。
8. 先核 lib-test `--list` 与 pytest 完整 nodeid/参数一一命中。原桥、原 child 由正链按 `bot::runtime::live_control::startup_history::startup_equity::rr27_cash_pending::` 加 `rr27_public_account_pair_probe` 或 `rr27_public_cash_pending_history_probe` 精确 `--exact --ignored` 调用，不空跑。先核选择/身份正反控，再于 `tools/predictfun/tests/test_btc5m_rr27_restart_refusals.py::test_rr27_rotation_legal_public_chain` **一次**执行 D6g.2 全部断言，合取下文 G6 表必要差量。无匹配、native exit 非预期、JUnit 缺失/skip、首个同因失败即停；不换同义入口再跑。只在原主题追加新身份证据；回退仅停用候选，保留旧件和真失败。

<a id="r27-5147-e3"></a>**D6g E3 · 一次性离线测试协议修正（#5146–5147 后 Pascal 批准）。** 仅解除 E1、D6f 对 BOT `tools/predictfun/tests/test_btc5m_reusable_restart.py` 下列四段的冻结（修前 E1 SHA `7e277dc5cef1579ff3df955402c59133e159155acd97d06333469760ba71b78b`，2384 行）。在 :1722–1727 仅对真实显式 `refused` 复用 `finish_refusal()` 关闭 stdin，核测试子进程正常退出 0 和成功摘要再清理；不能仅凭回执不足推定拒绝，双成功、其它中止与异常清理原样保留。仅校准 :1780–1781、:1842–1845、:1924–1929 的相应异常和退出预期，按各自真实门核精确原生拒因、时点、回执及零下游效果；原公开拒绝仍 exit 1，verify 恰到期必须实际 `ApprovalExpired`，原生测试正常完成不代表批准成功。禁接受 -9、放宽异常、删退出检查或修改时钟、业务与 Rust。其余字节不变，仅必要收尾与断言可增行，仍须 ≤2400 行，不新增职责，触档即停。固定 E2 双 HEAD，修后重新冻结该叶及 `identity.files`，不改普通构建输入或旧账册。原独验仅复验受影响时钟和公开身份，执行按第 7 步另核；已证项按适用性复用，不重放旧包，不改判历史。<a id="r27-5018-restart-refusals-leaf"></a>
### R27.D6f — #5018 单一续跑反例测试叶（历史阶段；沿用装配与冻结边界，#5100 写范围仅 D6g）

Pascal 已批准仅新增 BOT `tools/predictfun/tests/test_btc5m_rr27_restart_refusals.py` 承载当前未闭的 R27 续跑反例，首项为下列 G7 真实入口验证。本节只替代 D6e 及旧 D6.5.4 对这一新增叶的禁止、要求在旧文件追加反例的冲突限制；不累加旧生产/测试写权限，不改 RFC V1.67 / SPEC V1.68 的业务、分层或验收语义。当前 Principal 仅修改本 Design；实现由原开发者续原卡，同范围无需再次请示。

<a id="r27-5225-e6"></a>**D6g E6 · 单成功回执后由 Python 拒绝的离线收尾（#5225 后 Pascal 同意，2026-12-13，YQuant）。** 仅补 E3 明示保留的这一中止分支，不扩大显式 `refused` 的定义。RFC、SPEC、生产实现、Rust、锁/CAS、资金与风险要求、原拒因和既有失败记录不变。Run4646 `D2-rechecks-01` 的 `[-9]` 是待修复证据，不是可接受退出。

- **写范围与不变量。** 仅 BOT `tools/predictfun/tests/test_btc5m_reusable_restart.py`（修前 SHA256 `f6e42b43bcc5fea3926603a831368dc98e6a660a0262733b2d4354f6300cc36f`，2389 行）的 `rr27_public_next` 修前 :1722–1726 和 `test_rr27_public_direct_drift_after_cold_read` :2128–2138 可补收尾与断言。只针对该测试真实成功 `observe` 后前驱漂移被 Python 拒绝、未发生 `verify` 的路径，关闭当前桥 stdin，核有界等待正常退出 0 和原生成功摘要，再走原清理；不能仅按回执数推断拒绝，不伪造 `refusal`、不调用 `finish_refusal()` 代证、不补读。保留显式拒绝、双成功、其它中止、异常和超时清理，禁止接受信号退出、改公开输出或修改通用 helper。职责不扩，≤2400 行；需扩大范围或拆分时停在实现前交回。
- **验收。** 原 `[observe]`、`[verify]` 分别核精确的请求/成功回执序列、桥退出 `[0]` 与成功摘要、公开 1 / `REFUSED_NO_RETRY` / `HISTORY_REQUIRES_TAKEOVER`、原首门、1/2 次冷读及原 guard/activation 守恒、零发布/CAS/controller/新 run。按 D6g 第 7–8 步另核新候选账册、真实身份和受影响入口；原件、已消费许可不得重用为新结果。按输入与消费者逐项判定复用，不为日志重跑。将跨窗现金差异与同窗独立预算、旧风险锁、LOSS_LATCH 及其余未证反例集中核对，列出真实未覆盖的最小输入/断言差量；不得以本修正关闭这些义务或改写历史。

<a id="r27-5229-e6a"></a>**D6g E6a · 跨日结果绑定（#5229 后 Pascal 同意，2026-12-13，YQuant）。** 仅对 E6 修后 BOT `tools/predictfun/tests/test_btc5m_reusable_restart.py`（SHA256 `082d4870d5a5e49e191502fab38af361a7cbc6e30fcf8a5c44f7ab54e7e1a624`）的 `test_rr27_future_python_clock_is_not_native_clock` 放开两行等行替换：:1779 保存同一个 `env` 而非起点 `env.root`，:1786 在原调用返回并捕获预期断言后以 `observed.pop('env').root` 取本次实际根。原结果名、证明名、取样、时钟、拒因与全部断言不变；禁止推算日期、搜索目录、跨次取件或 fallback。仍为 2400 行，逆替须逐字恢复。E6 其余写许可不重开。

- **独立复验。** Run4650 第三例 `FileNotFoundError` 保留为 FAIL；前两例 observe/verify 核无关差量后沿用，不重跑。按 D6g 第 7–8 步另核新包，仅依次跑修后 Python 单钟反例（公开 1、一次冷读、`NATIVE_REFUSED:RESTART_APPROVAL_EXPIRED`、controller 0、无下游效果）和既有 `test_rr27_scoped_clock_public_next` 共享测试钟正控（原入口、正常前驱、公开 0、双读成功、controller 1）；均核桥 `[0]` 和成功摘要、同次确切原件。原第四例裸墙钟入口仍为 NOT_RUN，正控不替其背书。#5228 已耗尽，旧结果和其余验收义务不变；不改 RFC、SPEC、Rust、生产或风控。

<a id="r27-f22-f27-e7"></a>**D6g E7 · Pascal 2026-12-14 批准的一次性版本更新及 F22/F27 离线补测。** 仅本次按步骤 1、6 的 E2 规则把旧 E2 双值分别换为 ROOT `f8b6615675ad083381cc50e6ff561a9d73e20a5d`、BOT 与两 gitlink `0a1a3ec602ab4364cad92a962fa3361639af5188`，只替换 `test_btc5m_control.py:508–509`、`test_btc5m_startup_equity.py:1104–1105` 四个字面量。不扩 G3 职责、不增行、不放宽严格比较，禁止自动滚动；再漂移即停。旧值、回执与已耗许可只属历史。

在 §1 两个 `rr27_cash_pending.rs` 测试叶与 `test_btc5m_rr27_restart_refusals.py` 原合法 E→N2→N3 链内，唯一余额例外是该补测 N3 的合成余额源。保 N2 的 98 USDT 对照，N3 使用不同且合法的启动现金 K0，预算 B 由原配置独立给出，B<K0。用同窗两冷读、批准、实派测试 child 与 SEED、费用和账本交叉核对；按各窗实测 K0 独算 20% 限额及规定取整，核双钟、期限与不沿袭。不得改回执、伪造账本、用 ±1 拒绝代证或影响其它场景；保留原完整断言和反例。`test_btc5m_reusable_restart.py`、R16、生产与公用接口只读。

按步骤 6–8 由原独验核受影响身份、反例及资金链：新账册独立绑定候选与隔离新建 lib-test，双 ordinary 仅完整输入等价时复用。精确执行包须另经主控核准；不重放旧包，不外联、不接账户或生产。本例外不改 RFC/SPEC 和其它冻结、未闭义务，不构成放行。

<a id="r27-e7-g3-5240"></a>**E7 行数例外（#5240 后，Pascal 2026-12-14 批准）。** 仅对 BOT `tools/predictfun/tests/test_btc5m_rr27_restart_refusals.py` 当前 1327 行且 SHA256 为 `16c5d856be3f08392d1c97f08cf6e16cda051e023e133e9e4f45e19a7a1322df` 的版本，允许保留原合法链上 F22/F27 资金、时钟及账本断言，特例优先于 E5 的 1300 行上限和下文一般行数约束。不得再增长；文件内容或行数变化即不适用，不上调通用上限，不授权新增场景或免除拆分要求。保留 Run4664 原裁定；原 Validate 独立核验本例外及剩余义务，不授予动态执行或生产许可。

<a id="r27-5245-exact-refusals"></a>**D6g E8 · #5245 后 Pascal 2026-12-14 批准，YQuant：仅补 clock13 和 M2 三故障的末端精确首拒断言。** 沿用 RFC V1.68 / SPEC V1.69（含 :272）及 D6.5.4 原语义和全部既有期望；仅本次在原测试叠加判别，取代下文及旧阶段对以下两处测试的写冻结，不重新开放会计单条例外、E7 或其它路径。相对 BOT `tools/predictfun/tests/`，修前行号及 SHA256：

- `test_btc5m_reusable_restart.py`（`bab275710d6d0007467d23ed29f031ffbf9eff705b8d3454da61850bf1976ca3`）仅 `test_rr27_planned_expiry_native_veto` :1824–1826 最后一次 `_qualify_predecessor` 的异常断言，原 13 参数、调用及此前的终态和首因断言不变；保持 2400 行和后续行号。
- `test_btc5m_launch.py`（`dbb496e51916df6a8db3c5e951a6e99cac7b6d9d6c3747dc13b9825e54e6b4c5`）仅 `test_rr27_public_cash_pending_current_entry` :1773–1774 最后一次 `history_for_window` 的异常断言，及两处如需复用的私有测试断言（仅本文件，沿用已有模块引用）。保留原四参、故障前合法 D、防线与全部期望，分别核 `mixed_reason`、`forced_cleanup`、`missing_accounting`。2383 行起，仅原拒绝检查职责可增，≤2400；需扩职责或越档先停，不挤行、不拆迁、不增公共模块。

从未改动的消费者、真实前态和守卫顺序先推导每参唯一的异常类型、精确原因及首个拒绝位置，再对同次原调用断言；区分同码异门及内部异常与外层投影，不按实测倒填，不换入口、打桩、重调、改原数据或输出整栈/局部变量。原 Validate 独审 G3、候选和反例，按步骤 6–8 另核新包，仅复验受影响身份及原 clock13、同钟 M2 三故障（各自先走原正控），原 None 与其它既证项按适用性复用；不重放 E7、旧执行包或改判历史。其它冻结和生产 HOLD 不变。

<a id="r27-f20-machine-protection"></a>**D6g E9 · F20 机器保护离线补证（#5269 后 Pascal 2026-12-14 批准，YQuant）。** 仅为现有 RR27-10 和下文保护判定补反例，例外只准新增 BOT `tools/predictfun/tests/test_btc5m_rr27_machine_protection.py` 一叶；不改原叶、生产、RFC/SPEC、风险优先级或公开错误映射。按 `reviewer-5210-d0/assertion-map.json` 的 F20 与 `test_rr26_manual_machine_protection` 逐参数对应，29 类 × 5 时点是断言索引，不是重跑指令。复用适用证据；不能拿旧入口、组件直调、S3 布尔或同码早退代替当前链。

- **入口与扫描分别取证。** 从真实合法 Current 前驱、原 S3 和公开 `launch.main` 起步。保留入口前变异，区分 helper 预检与真实 `_main` 首拒；资格先拒不证明保护已扫描。首检另在原资格、绑定及直接来源冻结成功后、首次保护读取前变异，随后四处分别在 verify 成功后、发布前、轮换前、交接前独立变异。只改变本例风险及必需的关联字段，保持该门所需格式及事件/终态关系；不伪造资格、不跳过检查或替换判定。先从原消费者推导内部首拒点、异常类型、完整原因及公开投影，再对同次调用精确断言。不可达或冲突逐项交回，不用截断或放宽来补齐。
- **必验。** 每时点六类 `LOSS_LATCH`、其余 23 类 `RESTART_OCCUPANCY_UNKNOWN` 对应原保护判定，区分显式锁、会计锁、早真后假、冲突和其它硬停，核原件与安全输入、实际冷读回执、发布、轮换、交接和 seed。首检冷读 0，其余 2；仅轮换前和交接前已发布，仅交接前已轮换；拒绝后无后续效果。原 Validate 按 D6g 第 6–8 步单独核新叶身份、装配和选择器，主控核准新包后仅隔网补缺，首错即停；不重跑既验项、不重放旧包，不扩大挂载或读权。其余冻结、历史结论与生产 HOLD 不变。

<a id="r27-post-e9-delta"></a>**D6g E10 · 剩余独验差量（#5301，2026-12-15，YQuant）。** 仅就原 G0–G7、CL5 与 D0 尚缺证明补一次测试接线。保留 E9/F20 分轮 174/174 及其它独验证据的原签收范围；按最终候选、输入、依赖、运行条件、消费者、实际阶段、首拒与持久结果复核适用性。只补缺失或失效项，历史专属未证仍未证，不恢复旧私密材料。下列为第 1 节和 D6f 的局部测试例外，不继承旧写权、执行包或挂载权，不改 RFC V1.68、SPEC V1.69 或既定验收条件。

- 仅按需新增 BOT `tools/predictfun/tests/test_btc5m_rr27_handoff.py`（G5）、`tools/predictfun/tests/test_btc5m_rr27_account_reads.py`（G3/G4）、`tools/predictfun/tests/test_btc5m_rr27_input_binding.py`（当前合法前驱、F21 等材料与 G6 安全公开输入），用模块别名复用旧装配。旧 Python、E9、注册父项、公共框架和生产字节不改。不新设故障转发协议、CLI、环境变量、wire 或控制平台。
- 仅当既有公开装配不能产生所需原槽事实时，可在 §1 两个同名 `rr27_cash_pending.rs` 测试叶内增补：`startup_equity` 的 `rr27_public_account_pair_probe` 同槽测试输入选择与被动观察，`capacity_tests` 的 `rr27_public_cash_fixture_for_fault` / `PublicCashTransport` 合成读取事实及必需私有测试接线。只用已有测试通道，原默认行为、旧场景和断言、发送/签名、计时、计量、资格和判定不动。不得伪造成功回执、改下游输出代替原始输入或以组件代入口。保留双冷读原槽、精确首拒、真实非空账本及重排正控。
- G5 各项须在同一次原公开调用中核内部首拒、公开退出与状态和原持久后果；不能拼接不同调用。F21 只在输入、读序、阶段及后果等价时合并；G6 按原命题，不额外要求整链。发送门先核 #5125 安全公开选择器与适用性。不可达、冲突或不具安全输入者留缺，不降低资金、锁存或发送标准。原 Validate 独立核差量、测试身份和受影响依赖；改动 Rust 测试输入须独立新建受影响 lib-test，ordinary 仅完整输入等价才复用。依 D6g 步骤 6–8 由主控另核新包、分批隔网、首错即停。其它冻结与生产 HOLD 不变。
- **#5302 后原槽边界澄清（2026-12-15，不增路径或降低义务）。** G3 的 1/4 是 `reconcile_account` 传输故障输入，和 lib-test 进程实际退出分列；仅在新账户测试叶、原公开入口对应冷读的传输交付点单槽注入，保留真实 native 读取和原始回执。缺键/null/false 等拒绝输入限定在同源测试 producer 对指定槽首次构造交付件时，以真实冷读为基线、单变异、首次原子交付；不得在已落件或消费者结果上补改，不碰批准、摘要、成功判定或伪造成功。传输拒绝只证明原消费者，不等同于 Rust 拒绝；真实上游故障仍从原始合成事实注入。未抵达、错误首门或意外放行不得算过。
- G4 的 B 保留 `claimed_win` 两正及非空零赔多重集。C 按 SPEC 的 Q1：仅以真实原始历史、零链库存和原消费者证明 `retired_history_claims`，不转作 `claimed_win` 或开窗现金；可在既有测试叶内用独立 mixed 历史输入，须贯穿同源前驱、原声明、各冷槽和真实后果。Q1 原顺序和摘要不变，合法重排限原合同允许的集合或等价原始来源排列。既有零赔正控及断言不变。非同义、无法绑定或无真实入口的原义务逐项留缺，不以 B、混合历史或负控代签 G0/G4。

<a id="r27-current-zero-e11"></a>**D6g E11 · Current 逐读零赔付核对（2026-12-15，#5309–5311，YQuant）。** 仅落实 SPEC V1.69 原始消费和投影、G4 已有历史拒绝，不改变 RFC V1.68、公开字段、账户权威或风险策略。以下仅就本次修复替代 §1、D6f、E10 生产冻结与 E7 身份旧值；E10 历史测试授权不重开。BOT 写域仅如下五个 Python 文件，无 Rust、配置、生产 pin 或 Git 写权。

- `tools/predictfun/btc5m_launch.py` 仅在 `_restart_fresh` 的 OBSERVATION 和 `_prepare_startup_equity` 的 FINAL 原校验成功后接线，`tools/predictfun/btc5m_startup_equity.py` 仅在原职责内补纯比较。只对 Current（含其原 recovery 变体），以该槽原 `verify_preparation` 已认证的 Q1 为准，核实同槽交付 `account.settled_zero`。严格类型、完整、逐唯一 token 一一配对，比较 token、market_id、oracle_status、trading_status、outcome_status、payout_millionths 六共有字段，保重数，外层合法排列等价；不得以 Python 数值宽等、集合去重或默认空表吞掉错误。Q1 原顺序、摘要、有序 D、既有跨槽核对、两次冷读、现金、预算、时钟、锁存、SEED 与发送不变；不改非 Current。launcher ≤2400，不挤行，保留不相关拒绝点的冻结行号。
- 按原拒绝词表：结构缺失、null、错误容器或字段类型等为 `RECONCILIATION_FACTS`；形状合法但记录少、重、多、未知 token 或投影值不符为 `HISTORY_REQUIRES_TAKEOVER`。均 `Refused` → `REFUSED_NO_RETRY`、exit 1。保留前置拒绝；首读不符止于 FINAL、attempt 物化前；次读不符保留已有 attempt 与原读件，止于跨槽比较和 `reconciliation.json` 写入前。均不得发布、CAS、派发或签发。`tools/predictfun/tests/test_btc5m_rr27_account_reads.py` 仅补直接回归及校准以上新首拒：`unseen-2` 不再等到跨槽 drift、`null-history` 不再等到跨槽结构检查。保留持续少/重、重放、精确首点、同次公开后果、未受影响拒因及全部原输入；测试侧拦截不是产品拒绝。
- 一次性依 §3 步骤 1、6 固定 ROOT `3f26a5704ab0c6bb1d87fd3c1ffcce1919054902`、BOT 与两 gitlink `6cc292f8df8d8807c9acec8c2511393d718a286b`。`tools/predictfun/tests/test_btc5m_control.py:508–509`、`tools/predictfun/tests/test_btc5m_startup_equity.py:1104–1105` 只替换 E7 四个字面量，逆替复原，不增行、不改严格相等。再漂移停。按修后实物重新核源码、公开及候选身份差量；旧包、旧清单、旧结论不覆盖。原独验按 §3 步骤 6–8 另核新包后隔网验证合法对照、双槽同错及受影响项；仅复用仍适用的独证，E9 不整体重跑，未闭仍未闭，生产 HOLD。

**职责与 G3。** 旧 `test_btc5m_reusable_restart.py` 保留原用例、helper 与装配，E1 修前 2384 行、SHA `14db8f8ca8bb1d03dbc055aff5eee8eefb4ec42bc9c5e40a9f6a9ded24b0d830`；仅 D6g 的 [E1](#r27-5120-e1) 四处数字、[E3](#r27-5147-e3) 及 [E6](#r27-5225-e6) 限定收尾与断言、[E6a](#r27-5229-e6a) 两行取件例外以及 [E8](#r27-5245-exact-refusals) 的等行拒绝检查，其余字节不变、不增长，不搬迁/复制旧测试或另抽公共模块。新叶只写 R27 续跑反例与必要局部输入/观测，不扩公共框架、conftest、注册父项或生产文件；不是行数豁免。沿根 G3 实测新叶行数，触及新职责或下一档先停止扩张；独立审查沿原 Validate，不增阶段。旧 D6.5.4 的行数触发约束继续有效；本节选择新增小叶而非让旧文件越过 2400，不授权未来大拆分或迁移。

**可直接复用的装配（静态核对位置，非运行通过）。** 新叶以模块别名 `import test_btc5m_reusable_restart as restart` 调用原对象；不把旧 `test_*` 导入为新叶全局可收集函数，不复制 fixture 或手调 pytest fixture。旧模块 `rr27_public_ordinary_e:1937–1953` 已经原 `bootstrap_public_history:659–771`、真实 ordinary/no-procfs child 及原 qualifier 产生 `PRE_NATIVE_CONTROL_CHANNEL_EXIT` 的 E；`rr27_public_next:1607–1740` 提供公开 `launch.main→_main`、独立冷读计数、发布/CAS/controller 观测及 `before_main`。原 `rr27_test_timeline:597–609`、`bind_current_ordinary_candidate:612–637`、`NativeBridge:774–841`、`put:29–32` 原样调用。时间沿该独立 anchor 推进至 E 后的新窗，不从批准倒推；二进制/manifest 和原 source union 仍由原 binder/identity 消费。新叶自身 raw SHA、实际隔离挂载与 nodeid 必须入本次候选/回执；如需加入测试候选 files，仅在新叶局部扩原测试 `control.LIVE_PATHS` 集合后调用原算法，原 binder 保留该集合并集，不改旧 helper 或生产 LIVE_PATHS/pin。

**G7 最先执行的入口与测量。** 新叶入口固定为 `test_rr27_public_cross_window_refusals`，参数 `wrong-window`、`wrong-guard`，各自 fresh sandbox 从真实 E 独立起步。复用 `rr27_public_next(..., before_main=...)`：该 helper 在回调前有一次合法前驱资格预检，变异必须在回调中、实际公开 main 前发生；不能让 helper 预检抛错冒 main 拒绝。原 E 的 started/public/context/ended/events/log/attempt/dispatch 原件不改，保留其摘要与原资格；复制仅限当前 sandbox 的真实 E run 目录，不改名内部身份或手填成功 E/N。

| 参数 | 仅在 main 前变异的局部输入 | 必须命中的原消费者/止点 |
|---|---|---|
| `wrong-window` | 将真实 E run 目录逐字节复制到不同合法 run 名；synthetic collection 的 guard.run_id 指该副本，新请求局部 S3 的 old_run_id 同步指该副本以免较早 S3 漂移遮盖目标，其他 guard/activation、原件内部身份不改 | 原 `_main→_qualify_predecessor→_stopped_window` 以 guard.run_id 定位复制目录，再以原 started/ended.run_id 不同拒 `HISTORY_IDENTITY`（launch:1154–1159）；必须记录实际到达该身份谓词，不以 missing/ambiguous、S3 早拒或 known_window 组件代证。 |
| `wrong-guard` | 保持真实 E 目录、run_id 与 activation 原字节，仅将 synthetic guard.risk_window_id 改成另一合法非本窗值；不修 activation 或其绑定来绕门 | 原锁内 `_old_activation` 对 guard/activation 的风险窗不等拒 `UNEXPECTED_ACTIVATION`（launch:558–566；调用在:2190）；与错窗历史身份拒绝分列，不用同一错误名或较晚门混计。 |

每参数保存公开 exit/status/reason、实际 `_main` 到达与异常栈/谓词、cold_reads、native_requests/receipts、发布 effects、CAS 尝试/实际 delete、controller/新增 child 数、guard 和 activation 读回、新 run/attempt 是否存在。要求公开 exit1、status=`REFUSED_NO_RETRY` 且精确 reason（原 main:2346–2362）；两冷读、native seed、发布、CAS 尝试与删除、controller/新增 child、该请求签名/POST/新增预占全为零；原 activation bytes 不变，guard **相对注入后的快照**不变（错窗仍指 other，错 guard 仍为注入风险窗），新 run/attempt 不存在。有限 operator/S3/intent 和复制目录是测试输入，不冒称整个 sandbox 零写；起点阶段已有 native/ordinary child 不计为被拒请求的新 child。用原实测调用/计数与未创建 reader/child 的路径证据，不能手填零统计。若先被另一门拒，保存首止点并标目标未证，不改生产/删门求绿。正确同窗正控引用原 `test_rr27_public_e_n2_n3` 的适用证据，不为本交接重跑或冒签最终身份。

**离线与交回。** 原 bwrap 禁网、private HOME/TMP/逐 case 隔离、冻结源禁读及五 Git 原文件只读规则全保；新叶只读复用旧模块，不能新增 Python fault 转发、CLI/env 协议、生产 pin、运输框架、数据库/真实账户/网络/交易动作，不能覆盖老用例/失败原件。开发先 collect 核新叶恰上述两参数、无旧 test 重收集，再逐参数记录真实 native exit/首止点并回原卡；静态可复用不等于已 collect/运行。续原 g5015 剩余 delta，#5014 的30入口/6组件、已闭 Unknown/28/9 不为进度重跑，606/503不是全跑清单。原报告仅追加/create-new证据，G/fullseed/CL5 未闭不 complete；本次 Principal 留位置/SHA 后 block 交主控回派原 developer，t_633f0946 原依赖不动，生产 HOLD。

<a id="r27-5008-probe-and-order"></a>
### R27.D6e — #5008 受控测试探针与两诊断＋两验证（历史批次，非 #5100 重跑或写入指令）

本节覆盖旧逐参数强制 E2E、D6「两Python仅selector断言」及仅Python的冲突限制，仅在下列差量内有效；不累加其它历史写权限。36 node 权威映射仅见 SPEC R27.4e，本节不再复制账册。基线取原 `expiry-v6b-checkpoint-g5004/`，不是重跑 Unknown/28/9 的旧起点。

**#5008 阶段写范围（BOT；当前新增反例只按 D6f，新叶不反向扩旧文件）**：`tools/predictfun/tests/test_btc5m_reusable_restart.py` 的既有 public-origin/helper/原H、C及正链测试装配、对应降层与断言接线；`src/bot/runtime/live_control/tests/startup_history/startup_equity/rr27_cash_pending.rs::rr27_public_account_pair_probe` 及为其必须的同叶测试接线。后者全在 cfg(test) 测试叶，不能改 cash-target/Unknown 等无关场景或生产。旧 runtime `startup_equity/current_takeover.rs` 与 account `manual_restart_1d6a/current_takeover/{tests,capacity_tests}.rs` 及其叶可读/调用、不改。不新增CLI、生产env/wire、Python故障转发、平台、测试框架、路径许可或生产代码；不补退役archive、不换旧reader求绿。

**#5004 时点缺口与 #5008 原接线设计**（下列状态、可写文件和次序仅指当时；现有两读探针保留，原 cap25_measure 不可用于 D6g 真实 child）：

1. 当前 public probe 在本叶 :156 起只有 projection/restart_preparation，并在 :195 `read_for_reconcile(...).await.unwrap()` 处把真实 Err 变成 native101/EOF；不读取原 request.fault，也不产 reusable_slot。这分别是 #5004 replace/fsync/cas-unknown 的 KeyError 与 identity-verify 的非原生拒绝根因，不是业务门待放宽。
2. 沿原 `startup_equity/current_takeover.rs` 测试协议接线：保 request.operation 的 observe/verify/seed、config/frame/output；合法来源仍用现有 `rr27_public_cash_fixture` / 原 r25_apply_public_identity 与正常直接E声明。读前/读后用现成 `restart::cap25_measure` 复位及读取真实 stats；保留本fixture真实 calls、signed、posted 增量和原 read 输出/prepare_for_run 收据，不能以容量fixture或旧archive替换公开事实。
3. 在本叶接收**原 request.fault**，仅调用为 SPEC 原参数必须的既有 `restart::n25_fault_trader` 等 raw DTO/运输包装，复用原错误处理；不是新故障协议。只包装合法public源，不回到 archived/current-recovery 条件；不改旧实现。observe 原 read_for_reconcile、verify 原带config的同读、seed 原 `r25_seed_broker`＋`live::seed_predict` 必须分别执行（唯一例外：SPEC R27.4e 声明行的 verify/seed 前置失配须在原 `for_live` 内的有序声明绑定门拒绝，下游不得执行）；合法 seed 仍不能用 for_live_config 代替；保实际 seed 后 baseline/stage/只读Opening等原断言。首次真实拒绝按原 reader 的 `R25_RESPONSE={"refused":"<原error格式串>"}` 通道原样报真实 error（旧 current_takeover.rs :155–166，格式化 {error:#}），Python仍原 NATIVE_REFUSED＋细因；禁止用 panic、EOF、空文件或成功blob冒拒绝。
4. `reusable_slot` 只是测试回执兼容，不是生产 schema。operation/cash_atoms、stats/transport、签名/POST 和原预占/attempt 必须实测，不能填零。现行公开链只从它取两冷读；SEED 从 D6g 同次成功局部事实和 broker 取证。history_orders/cache_hits/cold ordinal 按 D6g.2 由实测汇总、集合、空前态和因果顺序证明，不采逐单 trace，不用声明长度或早拒假计量。
5. Python保持原阶段注入/错误和 H 的读回/持久状态/证据断言。正常链共用现有 `test_rr27_public_e_n2_n3`，把旧 P 的有效 trace/count/ordinals、两次新批准/各双读/预算/seed/CAS/单派发断言放到这一次实际 E→N2→N3，不另跑打印器链；该正链原有 independent ledger 无 signed/posted、NORMAL_COMPLETE资格、直接前驱、readback_absent和每轮controller_invocations=1等断言全保。六项降层仍保原字段输入反控及真实测量，按 SPEC 声明行的两项例外取首个有序声明绑定门，其余取同阶段原消费者；均和对应 identity 入口证据逐列配对；等强未证则回到原入口，不凑30。

**执行顺序（均复用既有离线隔离；四项原完整node成功即可计入后续账册）**：

| 次序 | 既有 test_btc5m_reusable_restart.py::完整后缀 | 先交付的最小实测，不混计层级 |
|---|---|---|
| 诊断① | test_rr27_current_handoff_stage_effects[replace] | 真实public normal-origin→E→两读；RR27_INJECTED_REPLACE、未发布/0CAS/guard留存/controller0及原reusable_slot计量均成立，消除KeyError；若不成立报首止点。 |
| 诊断② | test_rr27_current_native_cold_safety[identity-verify] | 第一读真成功、第二读独立触原RESTART_APPROVAL_DRIFT，经原R25_RESPONSE refused字段到Python NATIVE_REFUSED；非panic/EOF。保真实到达阶段/读数与零运行断言。 |
| 验证①（前两项成功后） | test_rr27_current_handoff_stage_effects[fsync] | 原RR27_INJECTED_FSYNC；replace已发布、CAS0、旧guard在，原计量/读回/controller/child断言全保，不复用replace结果。 |
| 验证②（随后） | test_rr27_current_handoff_stage_effects[cas-unknown] | 原RR27_INJECTED_CAS_UNKNOWN；CAS确已调用1且guard实际不存在，原rotation/dispatch证据止点与controller0全保，不复用fsync结果。 |

然后一次集中补 SPEC 的30入口＋6组件义务及现成 CL5 差量，三早拒若有适用性证据即可复用；这不是强制重复运行已成功的前四项。当前3PASS/4FAIL、计划降层6未证和实际节省0分开报告。报告只追加原主题，create-new回执保留旧失败/原参数索引及old→new映射；不新建报告/卡/阶段。27 fresh入口只是三早拒全可复用且降层成立时的义务结余，不是已测数；不估计未经测量的时间。

**候选/复用边界**：#5008 当时仅测试叶、不另建 manifest、原卡 block 交回。#5100 已知两个 ordinary 输入均受影响，只按 D6g 重建双 ordinary 和独立 lib-test；Unknown sibling、28/9 未受影响则按调用闭包举证复用，不以旧 SHA 签新候选。完整 seed 等缺项仍 OPEN；不提升旧 605/606，不取消独验或 HOLD。

### V1.73-A1：Pascal批准的两项测试例外（2026-12-10）

本增补由YQuant主控依据Pascal本轮“批准”登记，基础仍为RFC V1.61 / SPEC V1.62 / Design V1.73；不另起设计链、不改变生产行为或验收要求。run4528静态PASS只适用于增补前的三文档，本增补不冒称已被该Gate审查，交既有独立Validate核对精确diff。run4535的67 PASS / 1 FAIL仅为开发者公开子集，整体仍INCOMPLETE_NOT_FOR_RELEASE。

1. **CL2路径例外。** 仅增加BOT `src/bot/runtime/live_control/tests/startup_history/startup_equity/current_takeover.rs::n25_entry_native_probe` 原202–207行的proof断言适用性修正。`current-recovery`标识运输fixture，不单独证明本次请求含恢复输入：必须从实际请求/原解析结果区分恢复后继与正常Current后继；恢复场景保留原 `recovery_result.business_facts_sha256` 严格断言，正常后继验证其原Current准备证明。原冷读/RPC/REST非零、零签名/POST/预占、observe/verify/seed顺序及原资格/来源/资金/发送门不变，不以“字段不存在就跳过”替代场景判定。D6.5.2原“需改该probe即另申请”对本精确差量已履行授权，其余生产消费者仍只读。
2. **M2 Gas例外。** 仅在已准 `capacity_tests/rr27_cash_pending.rs` 新cfg(test)公开场景提供固定初始Gas `3000000000000000` atoms（满足而不降低既有MIN_GAS_ATOMS），不修改旧R16 fixture/生产门槛/真实余额。D6.5.4中Gas一律原live返回的要求，对本测试场景的原始 `eth_getBalance` 响应作唯一例外；保留原请求校验与错误，全部现金 `balanceOf`、份额、receipt、sign/POST及同一live/facts/trace委派不变，不加现金或抹去支出/应付，不引入可绕门开关。需有独立Gas初值断言及不足值原门拒绝对照。

本A1为历史测试例外，两个例外的精确语义继续有效；当时十加一条路径/Design恢复只读的阶段限制由V1.74已批M2差量取代，当前唯一十二路径及生产Rust仅投影限制见D6.5.4，不累加其它历史授权。dispatch所依赖的native cleanup断言失败仍未闭；`src/bot/runtime/live_control/tests.rs`不在新增写范围，可在原已准测试caller内选择并验证满足完整退出/collector条件的原场景，不能吞失败或改只读断言。修复这两项不代表其余C/G0–G7/ordinary/CL5/M2覆盖已完成；沿原Implement→独立Validate续剩余delta，旧证据不改判、固定v3不重建、生产NOT_AUTHORIZED/HOLD。

<a id="r27-unknown-takeover"></a>
## R27：UNKNOWN 窄修与严格直接续跑

<a id="r27-planned-expiry"></a>
### 计划到期终态：事实在哪一层产生

[run4554 原报告，§direct-origin-m2-v1](../../../data/reports/2026-12-09-btc5m-r27-offline-candidate/report.md)：5 帧、退出码 0、三项 complete，但首次 Deadline 无到期证明，FINAL 与 ended 均需接管；readiness `1 failed` 是有效结果。改变的是**后续新运行的原生生产者**，不是 Python 对旧字节的解释。以下是原实现卡将来需要的精确差量，不是本次写许可。路径相对 BOT，`RT` = `src/bot/runtime`。

**1．窗口和时钟。** 只服务当前 R27 Current 型启动权益窗口，不由 mode 字符串、金额、`takeover_ref` 或测试环境选择。`src/service/predict_fun/account/manual_restart_1d6a.rs` 只在 `RestartApproval` 加只读 crate 内判别：已解析 `current_takeover()` 存在、不是历史 recovery 输入；从同一已验证对象取绑定，保留原 `check_window(mode,duration,started_at,deadline_at,params)` 精确比较。不能只用 `check_window().is_ok()`（legacy 分支也会返回 Ok）。只认原 seed 成功的本 run/window/auth、账户及基线；不在截止后重新执行授予权限的批准检查，不改启动时的 `ApprovalExpired`。纸面、legacy/旧严格模式、事故接管、无批准或未 seed 均无此例外。

`RT/live_control.rs::ControlledLiveState::new` 已由 `phase1.clock.now()` 和原 `options.deadline_at` 推导 `run_deadline_elapsed_ms`；正常资格须有初始化成功且未溢出的正剩余期，不能拿错误回退的 0 当到期。保留这次原时钟样本与固定截止，不从 finish 重算期限。`RT/live_control/cash_wait.rs::observe_budget` 是原生到期观察点，`RT/paper.rs::stop_entries(Deadline)` 也是控制 D / 本地停止的汇合点。两者进入同一私有截止判定：在首次 stop 的锁域内读取本窗时钟，任一界已到或时钟不可判即封新增；作正常候选则须原 UTC、elapsed 均到各自边界且无倒退/无效起点。仅一钟越界仍停但不授 N，不在收尾补等另一钟。正常运行未到两界的提前 D 仍立即停、永久无候选。`live/order_wait.rs`、settlement recheck、W0 等等待本身到顶不是正常时钟来源；有未决 wait 一律无候选。无 stop 进入 finish 仍是 `MANUAL_STOP,true`。

`RT/taker.rs::check_live_entry` 的原预占前检查与 `RT/live_control.rs::LiveCandidateGuard` 的 `check_preparation`、`check_locked`、`with_send_permit` 最后 first-poll 回调现有 `in_window(now.utc)`；在本作用域共用**同一时钟样本**增核 elapsed 截止，保留原 UTC、ACK、候选/哈希/账户、预算和一次性许可原序。未收到 D 或已有排队 permit 也须各步重验，任一钟到界拒；仅容普通末检本步残余。截止前已交出的请求仍须读执行结果，不能凭截止推定未发。

**2．保留首因，另记否决。** 在 `RT/live_control.rs::RunControl::new/stop/stop_with_detail` 的原锁内维护仅本次判定用的私有小状态：未见计划停、已见本窗实证计划停、已否决；否决不可逆。受核的截止入口记录首次样本并执行原 `StopNewRisk`；普通 `stop`（含直接锁内调用）、带 detail 的截止/保护停不得自行置「已见」。同一已到期窗口的重复原生到期通知只幂等，不更新样本。每次停因在原 first-stop/`replace_wait` 逻辑**之前**参与否决，原 reason、detail、时间、STOP 帧及 `takeover_required=true` 原样保留。故障先于到期、`WaitCash` 曾被替换、或到期后 `ParentLost/ControlChannel/FACT_CONFLICT/LOSS_LATCH` 等，即使首因仍显示 DEADLINE 也不出 N。`ControlledLiveState::note_failure` 于停后收到原读取/执行/估值失败同样置否决，不以稍后 clear_failure 清除；不改变运行中原有短时降级恢复政策。`channel.rs` 的真实 Broker watcher 已汇到同一 `stop_entries`，无需改 D 帧或另起监听器。

**3．完整 finish 才能封存。** `RT/live_accounting.rs::finish_controlled_live_with` 保留原 cleanup 30s、tail 上限 600s 和已有 W0 双钟剩余预算最小值；只 `sync_live`、`settle_live_results(data,false)`，不用 cleanup 续 W0。保留 `timeout` 的内外两层结果；现有 tail `select!` 把 emergency / ctrl-C / timeout 或内部 Err 丢成 `()`，须分别记失败；只有无待收尾义务无需 tail 或所需 tail 正常 `Ok(Ok(()))` 才算收尾完成。区分「确实无待办」与「被零预算跳过」；未知仍拒。末次 `sync_predict → check_runtime_account(false)` 必须是本轮停后成功的完整权威执行/账户读取，不是 seed 留下的旧收据；若 settle/tail 使其陈旧或世代漂移则不出 N，不为求绿续预算。原操作 lane 内重新取 State，以现在的账本、同账户的 gate 状态及 RunControl 核验；快照后若发生否决不得先发健康 FINAL。按既有 State→handle/账户门与控制锁次序取样，不在锁内 await 或重入 `state_accounting` 的 control 锁。最终消费否决与决定封存须有同一线性化点；封存后输出/进程结果另由 supervisor 裁决。

`RT/live_events.rs::prepare_final` 复用 `risk_exposure`、`settled_holding`、`window_positions`、`state_accounting`，不维护平行现金表。逐 attempt 排除 `Submission::Unknown`、非 Closed、缺关联、执行/预占水位未闭；原风险 `Some` 且 `cost=reserved=0`，残余非零库存必须逐项有原零赔/已收款凭证；孤立经济记录、未解释账户持仓、未付 claim 或 open_orders 非空不行。必须有 baseline、同身份 `LiveAccountRead::matches`（世代、next attempt、完整快照、UTC 与 elapsed 均 `0..=10_000ms`），无 foreign/conflict、pending candidate/ACK/订单及现金等待、无 halted/loss latch、退化或账户 gate 的风险阻断。历史已严格解释的零赔持仓不是未解释持仓。复用末次对账的持仓投影、执行/现金 complete 与估值 `COMPLETE/NONE`，不以估值替代到账。只有上述全真、emitter 无毒化、且持有**只能由本窗完整 finish 产生的一次性内部收尾结果**时，FINAL 计算才免除本次已证明计划 stop 那一项接管原因；其它 takeover 项继续作或。保留普通 `prepare_final(state, cleanup_complete)` 调用的旧行为，单独传 true 不产生该结果；不改 STOP、不伪造/重发 FINAL。prepare/flush（包括部分写）、collector append/fsync/读回或进程结束失败都无可消费的 N；emitter.finished 只说明 prepare 已结束。`btc5m_control.py`、`btc5m_live_events.py::read_live_run`、`btc5m_launch.py::_stopped_window_kind` 的严格关系、信号、forced、exit、ended/FINAL 一致性全部只读。

**停后读回的归属。** 在上述完整 finish 开始后，对本次 cleanup 的 `sync_live` 在原异步调用范围内绑定一个私有、默认空的读回槽；只在 `live_control.rs::record_account_read` 成功安装同窗 `LiveAccountRead` 后记本次实际收据。进入必要 tail 时同法取最后一次成功收据。最终比对当前收据的身份、快照、代际及双时钟并复核 freshness；调用跳过读取返回 Ok、停前缓存或仅时间戳相等均不充数。未成功 flush 的对账没有审计证明。`Broker.gate` 必须存在并以同一 identity 同时核 `budget_confirmed` 与 `allows_new_orders` 的原风险状态；这只是排除既有风险锁，不能用来恢复本窗的 `may_add_risk`。

**4．离线证明及写范围。** 以上源码仅 `manual_restart_1d6a.rs`、`RT/{live_control.rs,live_control/cash_wait.rs,paper.rs,taker.rs,live_accounting.rs,live_events.rs}` 的所列符号。`RT/live.rs`、`RT/live/order_wait.rs`、`RT/live_control/channel.rs` 是事实来源，不授权改其读写/协议。长文件 `live_control.rs`、`paper.rs`、`live_accounting.rs` 只在原生命周期/收尾职责作上述内聚增量，不追加测试框架；达到 G3 下一档或需要新职责即停交主控，不借此重构。另保留下节既定三 Python 路径；后继启动只在 `btc5m_launch.py` 原锁内实施直接准入，不准去掉 takeover 检查。新增测试集中在既有 `RT/live_control/tests/startup_history/startup_equity/rr27_cash_pending.rs` 与 `tools/predictfun/tests/test_btc5m_reusable_restart.py`；`test_btc5m_launch.py` 的 M2 原回归仍独立。无全局 CLI 开关、协议、网关、DB 或服务变更。

- `rr27_public_cash_pending_history_probe` 的 `normal-origin` 以及 N2/N3 的公开 child 使用各自**原 dispatch argv、原公配/manifest、新批准、完整 seed**；复用相同原生生产者与隔离 transport。`r25_seed_broker` 源自 `risk_fixture`，不能只替换 `run.options.deadline_at` 而留下旧 elapsed 截止。测试叶须在 seed 前用同一 fixture clock、批准的 started/deadline、原构造算法初始化窗口，校验 mode/期限/预算与候选绑定，seed 时仍在窗内；随后仅推进原 `FixtureClock` 的 UTC 与 elapsed 到该截止，在 `wait_controlled_stop → observe_budget` 触发真实判定、执行完整原 finish，并取得停后原账户读回。不得缩短原审批的 21600s 输入、改系统时钟、mock 成功回执或调用 `prepare_final(...,true)`；受测的是冻结计划上的原生到期，不声称真实交易运行了六小时。`cash-target` 与旧失败分支保留独立输入，不因同一叶改正常场景而变为正控。
- 到期前一刻、恰边界、之后及单钟漂移，测试不得在锁后排队再发送；从 cutoff 前已就绪的候选实测预占/签名/POST 增量与原拒点。用相同 origin 输入仅变提前 D（再推进至过期）、MANUAL、未知订单/待现金、loss、父失联/坏通道先后两序、尾段读错/超时、不可耐久输出。核 stop 原因未洗、最终不能分类 N；到不了 collector 则以缺完整原件拒绝，不手填失败 FINAL。`test_rr27_direct_origin_readiness` 的严格资格断言保留。隔离时钟/运输若不能经原消费者取得新鲜同代收据即在该层报告实际拒因，不伪造时间或 seed。
- `bootstrap_public_history` 只是有限 origin，不是入口覆盖。其后每跳走公开 `main(argv)→_main`；普通 E 必须 dispatch 真实 ordinary（原隔离无 procfs），收集真实发送前退出；N2/N3 恢复原测试运输，用该窗真实子进程完成 seed、到期、完整 finish 与 stdout，不用 `run_successor` 的打印器重放事件作原生产者。逐跳读取 guard/activation、两冷读、写前、发布/CAS、controller/child 和新原件；严格 reader 对 N3 再分类，不启动第四窗。缺新批准/重放祖先批准/已有故障都在首读前拒绝。九项、G0–G7 及原 M2 合法交叠/重复 ACCEPTED、CL5 按完整 nodeid 的适用性与受影响 fresh、独立 Validate 保留；前层没过不得登记后层通过。

**5．两份 ordinary 与身份（本段及下段仅为 expiry-v1 历史规则，路径、断言例外不延续至 D6g）。** 原两份 `.d` 各 83 输入且均含生产 `live_events.rs`，因此两目标均受影响。仅在未来离线卡用最终 Rust、原工具链 `--locked --offline` 分别 fresh 构建 `polymarket-toolkits`、`btc5m_reconcile` 及独立 fresh lib-test；逐件记录真实 argv、native exit、ELF SHA 和原生成 `.d` 的全体输入/Cargo 清单，不把测试 ELF 当普通制品。新制品仅 create-new 于原报告主题 `evidence/artifacts/recovery-expiry-v1/{polymarket-toolkits,polymarket-toolkits.d,btc5m_reconcile,btc5m_reconcile.d}`，双目标共用新 `evidence/artifacts-recovery-expiry-v1.json`；旧 `recovery-m2-v1` 和 run4554 失败 manifest 永不覆盖。`tools/predictfun/btc5m_pre_send_exit_recovery.py` 仅为实测新 live ELF 向 `REUSABLE_RELEASES`、`_REUSABLE_RELEASE_PATHS` 成对追加唯一 manifest SHA/固定路径；不改资格算法或两个旧因果源码 pin。`tools/predictfun/tests/test_btc5m_control.py::_rr27_expected_identity` 仅原 510–511 的本候选 ordinary SHA 断言按实测值精确绑定，双 HEAD 断言不动，不用实际值等于自身。此为三 Python 之外仅有的两处 Python 制品例外，不改线上默认制品路径或 local_signer。

顺序：最终 Rust → 双 ordinary 及各自 `.d` → 固定 manifest → 有限登记与测试 pin → `bind_current_ordinary_candidate` 由两 `.d` 加本轮所改公开路径取并集、同名只认一个 raw SHA → 原 `public_identity/candidate_identity` → 本 attempt 公配、批准、seed、实际 child 身份相符。按原 R25 测试槽绑定二进制，保留原大小/输入上限；旧 ELF 配新源、实际 manifest/depfile 缺失、路径已占用、同 ELF 键冲突、HEAD 漂移或需要白名单外修改，均停止该分支回报，不伪造身份、改 Git、换旧件求绿。回退仅弃用未签收新候选，保留全部失败和旧证据。本卡不执行构建或上述验收。

<a id="r27-direct-only"></a>
### 入口差量（V1.76 保留；不含上述原生终态及制品差量）：先证明直接前驱，再做账户冷读

**落点**（以下路径相对 BOT）。本轮入口修复仅需生产 `tools/predictfun/btc5m_launch.py`；`tools/predictfun/btc5m_pre_send_exit_recovery.py::qualify_reusable_pre_send` 是复用的普通 E 证明消费者，不改成新策略。测试装配/入口断言在 `tools/predictfun/tests/test_btc5m_reusable_restart.py`，M2 现有 `tools/predictfun/tests/test_btc5m_launch.py` 的估值与原入口回归继续适用；前次报告的 `evidence/l2-final-m2-v1/test_rr27_g_extra.py::test_rr27_current_g1_extra` 只读对照，不改其期待或覆盖报告。本次不需改 Rust、数据库、全局 reader 或历史制品；源码变化须重绑实际受影响的公开身份/公配，不覆盖旧 manifest。此前独立 M2/CL5 义务不并入本修复的源码范围。

1. 在 `main → _main` 当前 R27 INTENT 续跑路径（run4551 定位 2142–2169），同一账户独占锁内取 majority guard、旧 activation bytes、账户/部署；沿原检查取得本轮 INTENT 与 `_read_startup_safety` 的 S3，禁止重放 FINAL。以实际 `existing, account, old_bytes, now` 调 `_qualify_predecessor`；不接受调用者提供的资格、历史对象或布尔。缺批准、形状/时效/账户错均按原拒因早退；换引用/模式/旧 schema 不能使当前请求跳过资格门。其他历史入口不在本改动内。
2. 返回结构是 `{orders, qualification}`，不是一个“未抛错即可”的判定。`qualification.predecessor` 必须等于锁内 run/window/auth/candidate 四值加旧 activation SHA，且与 S3 旧五元组相同，`orders` 有序等于 S3 完整声明及任何显式 caller 声明。来源非空且原上限 ≤16；验实际源，不能只比较自述摘要。`_stopped_window` 只有以下两种结果可承接：
   - `HEALTHY` 且有实际 `source_sha256` → `NORMAL_COMPLETE`：保留 `_stopped_window_kind` 对退出码、信号/清理、无 latch、零 reserve、空未决、审计/执行/现金全部完成、无 takeover、账务 `COMPLETE/NONE` 的判断；必须核历史 seed、dispatch、事件及元数据来源，不以 ended 独判。待收现金即使估值完整，也不是 N。
   - `_reusable_exit_window → qualify_reusable_pre_send` 的普通 E → `PRE_NATIVE_CONTROL_CHANNEL_EXIT`：唯一 run/attempt、当前记录、受认证普通 binary/模式/manifest 及 depfile 源实测、完整有序 controller 向量和 child 因果一致，严格 collector 退出/双流 EOF/字节、空事件与精确完整日志，无发送。固定旧 `PRE_SEND_EXIT` 不等于该 kind，`MANUAL_RESTART`、事故、部分闭合或其它对象皆不准入。不能用单一非零退出或 `takeover_required` 代证。
3. E 的当前读点在 `_reusable_exit_window` 的 `run-log.txt`：用不跟随链接的有界原件读取、同一 fd 在读前/后验常规文件、owner、`st_nlink == 1`、元数据稳定及路径仍指该对象；不能先 `stat` 后另开路径或仅 hash。原 protection 所查五件不含此日志。dispatch 应先以重建的**完整列表**精确比较（额外或重复参数均拒），再作必要解析，不让 parser 退出替代 `main` 的公开拒绝。资格例外 `Refused`/`Rejected.reason` 走原公开失败，无资格为 `HISTORY_REQUIRES_TAKEOVER`，错源身份/绑定按 `HISTORY_IDENTITY` 或原更具体原因，订单不等为 `DECLARED_ORDERS_MISMATCH`；不 catch 后回人工。未通过不得进入 `_prepare_startup_equity`、写首读输入或建 attempt。
4. 合格后继续原 `_read_predecessor_protection` 和 `_recheck_manual_inputs`（函数名不授人工例外）。把严格资格、来源、声明、本次 S3/INTENT、新四元组及全候选同旧 guard/activation 锁内冻结。复用现有本地复核回调：首读后、次槽及每道写前比较同一资格、来源 bytes/属性、声明与批准快照；用原旧 bytes 复算旧资格，按发布/轮换实际时点分别验当前 activation/guard，不要求已轮换后仍为旧值。任何删除、替换、过期或冲突在该道停止，绝不刷新基准或追加第三次账户冷读。资格仅作内存准入/复核，不需改 S3、FINAL 或严格 seed 的键集。保持两独立冷读、写前时效、20%/实测 K0/独立预算与期限、majority/CAS 原值与读回、单 controller dispatch、完整 seed 及 FINAL_SEND；拒绝保留已发生的本地证据，写结果未知不重试。

**正控起点（取代旧 D6.5.2 的归档启动）：** 复用 `bootstrap_public_history` 的公开 `normal-origin` 原 writer、native probe 与 supervisor 生成一组有限的完整 N 原件；这个 fixture 边界不是已通过 `_main` 的启动记录。D6g 外层只调一次原 `test_rr27_public_e_n2_n3`，经 `rr27_public_next` 用真实 `launch.main` 消费该 N 和新批准，普通制品和隔离 no-procfs 运输产生真实 E/collector；恢复正常运输后，再两次 `launch.main` 各用自己的新身份/批准依次消费 E→N2、N2→N3。不直接拿归档正控或打印器启动，不手写 E/N、成功回执或 qualifier。观测实际 `_main`、原 dispatch/child；单验 qualifier 不计入口。上条两冷读不含派发后的独立 SEED；按 D6g.2 核每窗三槽真实消费、一次发布/一次 CAS/读回/一次调度，无额外签名/POST/预占，N3 不重取祖先许可。任一跳或原件不能真实产生即报告该跳 NOT_PROVEN。

**反控与核账：** 在合法 E 的独立副本对 SPEC 九行逐个注入；记录 `main` status/exit、原 reason、是否真正到目标检查、冷读调用/回执、发布、CAS 尝试/结果、controller、child、guard/activation 前后及新目录。对已过首检的后置变异按 D4 实记首次不准继续的阶段。run4551 的新增组是 15 PASS / 9 FAILURE，九项实际各两冷读、发布、CAS 删除一条并读回不存在、一次调度、新 run/attempt、exit 0；非生产动作。详见[原离线报告](../../../data/reports/2026-12-09-btc5m-r27-offline-candidate/report.md)。本卡未重跑，也不宣称九项或正控已修复。

<a id="r27-dual-manifest-and-unknown-injection"></a>
### 双 manifest 唯一选择与离线 Unknown 注入：历史 v6b 实现顺序与写范围（2026-12-11；以下至本节末不授 #5100 权限）

承接 [RFC R27.4d](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r27-limited-decisions-2026-12-11) 与 [SPEC R27.4d](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r27-v6pair-manifest-and-unknown-injection)。本节是唯一实现顺序与写范围；本卡仅三文档，本节不是代码授权，动工须主控核对三 SHA 后切回原 Implement。开工前实测（2026-12-11 17:24 +08:00）：ROOT HEAD=`15a8a52c85f51768779e6bc94e3890bd5f07a9e7`、BOT HEAD=`22035d86e70e5c74e29509cbe34a39fc884d67f3`；当前树 `src/service/predict_fun/controlled.rs` raw SHA=`9f74f83d1781d60b3b3c24faae3eeb531465ceecc07761d6d0d352d176b29f1c`，旧 v6 manifest 两目标记录=`33cec117af64be0e8677ee7e3ffdec63e532edd88e93bf612e03604bca1f197a`；对原件 live `44d077d7…`/reader `c3f46d6f…`、旧 manifest raw SHA `daec096a…` 及其双目标 `{path, sha256, depfile_inputs}`（各 83 输入）已核；两份原件 `.d` 输入路径集相同且均不含 `capacity_tests`（实测 0 命中）。selector 真实调用者穷举：`tools/predictfun/btc5m_pre_send_exit_recovery.py::_release_selector`（`_reusable_bound`）与 `btc5m_launch.py::_reusable_exit_window`，测试 `tests/test_btc5m_pre_send_exit_recovery.py:802`、`tests/test_btc5m_reusable_restart.py:576/1116`；锁内输入来源仅为资格前驱 `started.json.candidate_identity.binary_sha256` 与当前树实测，不接受调用者传入。

**v6b 历史写范围（当时无第 6 路径；v6c 唯一清单见 D6g.1、D6g.3）。** 以下源码均相对 BOT：

| 路径 | 唯一差量 |
|---|---|
| `tools/predictfun/btc5m_pre_send_exit_recovery.py` | 仅对该一键从单 manifest 改为恰两候选的有限表与按 SPEC R27.4d 判定的选择实现；其余键、qualifier、因果、业务算法不动 |
| `tools/predictfun/btc5m_launch.py` | 仅 `_reusable_exit_window` 内为双候选测量与 `.d` 路径集核对的最小扩展；argv[0] 仍为认证原件路径 |
| `tools/predictfun/tests/test_btc5m_pre_send_exit_recovery.py`、`tools/predictfun/tests/test_btc5m_reusable_restart.py` | 仅受影响 selector 断言适配双候选现实；原拒绝/正控断言不删不放宽 |
| `src/service/predict_fun/account/manual_restart_1d6a/current_takeover/capacity_tests/rr27_cash_pending.rs` | 仅 cfg(test)：env 白名单恰扩一值、`PublicCashTransport::rest` 注入分支、新测试 node 与同叶装配；生产区、其余 fault、原断言不动 |
| `data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/artifacts-recovery-expiry-v6b.json` | 唯一 create-new 新 manifest；两目标 `path`/`sha256` 逐字节抄自旧 v6 原件（同一原件对），仅 `depfile_inputs` 为实测；排序键、缩进与旧件同形；不含自身 SHA |

当时除 `controlled.rs` 外禁止 ordinary 输入变化，禁止第三 manifest。现仍不许扩原组，只在 D6g 对独立 v6c 一次例外；旧 pair/manifest 漂移即停，生产 pin、身份算法、LIVE_PATHS 与 Cargo 不变。

**v6b 历史无环顺序（不重放）。** 当时核双 `.d` 全输入、旧 pair、旧清单 → create-new v6b（同原件路径与 ELF，仅新输入）→ 登记实测 SHA → selector/qualifier → 注入叶 fresh lib-test 与 `.d` 复核（当时不重建 ordinary）→ 原 public/candidate identity → 公配/attempt/A4。v6c 不得抄旧件。验签/发与交易语义零改动；原独立 Validate、G0–G7、M2、CL5 及九项义务不减。

**最小验证命令。** `sha256sum`（pair 两 ELF、旧/新 manifest、`controlled.rs` 与改动源）；只读候选匹配核验脚本限本人 scratch；受影响 pytest selector 与 Rust node 按既有隔离（bwrap 禁网/private HOME/TMP、逐 case sandbox、`--list` 精确命中、native exit 记录）。验收=SPEC R27.4d 两判定逐条成立；任何一条不成立即保留真实红灯并按原拒绝词表报告，不为求绿放宽。

### R27.D1 结论、真实基线及范围层次

本节承接已独审并由主控签收的RFC V1.52 / SPEC V1.53 R27.3a–e，以及V1.54/V1.55/V1.63经run4500核准的测试来源/分层。RFC V1.55 / SPEC V1.56及Design V1.64落实Pascal comment4867批准的两项最小离线delta及制品闭包，业务/风控终态不改；Design V1.65登记D5.2两份测试前提，V1.66登记D5.3单份Rust运行时补测；上述均为历史阶段，写入清单不累加，前一实施阶段24路径的原归属与静态Gate范围保留。RFC V1.56 / SPEC V1.57 / Design V1.67的D5.4/D5.1固定recovery-v3阶段已获t_7deca518/run4518静态PASS及主控签收，run4519增量已落盘但整体未完成；V1.68/D5.5两常量及精确1passed/native0亦已落盘；当前V1.75与RFC V1.63/SPEC V1.64的D6.5只同步已批M2公开单条断言例外及双ordinary fresh实例，原投影/估值现金分域不重议，原V1.72分层裁定不扩：A旧固定成功UNPROVEN/不支持，B原wrapper共用安全段、C当前真实E→N→直接后继分别验；M2完整raw/原writer/原ACK/CASH_PENDING构造已有开发尝试但尚失败，不把本卡未运行当历史未运行。文档待原独立Gate，业务未通过，任何未定义核心接缝仍REVISE，本卡三文档权限不开放任何源码写入，D5.4五源码/五制品与D5.5测试只读、不累加旧阶段范围，最终Validate仍受原父边门控。A沿用V1.60，B-PROJECTION-01工程缺口由D3a–e的最小绑定设计承接，可送重锚后的独立Design Gate；未声称代码已实现或业务已验。not-found缺权威来源只冻结该分支及依赖它的本事故/生产，C仍NOT_AUTHORIZED / HOLD。下方R26是当时设计档案，其planned/待新增/旧文件数不再描述当前实施状态。当前`_read_predecessor_protection`、`_recheck_manual_inputs`及人工/3三处解耦已在源码，run4489仅签其候选的人工/3；305 fresh+181适用旧结果不是本轮486全跑。容量、脱敏、参数化、锁/guard/CAS、双读/FINAL/seed与一次性发送门均复用，不重建。

原R27入站只读身份（历史，不作为D5.2续接的当前HEAD等值要求）：ROOT main HEAD=`0be0ff62b303b5b7884e0d10139cc0d1fb379b3d`；BOT main HEAD=`1dc3383c48d718dceb300f433abd8fea7c321970`。本轮入站Design V1.63 SHA=`c713c08bad1a643ae3493144633ce0b245e3fd58ba88227ffa4bc7e47b024cdd`；历史V1.62 SHA=`3ef7d57d932e34ec5df14a54b89c6de80f632cb748cffc48a8488f085d02b66d`；此前V1.60 SHA=`43d3e7e1d898279560602d7f7188e4a8a334fe9b184cd311b8e483f7fd920de3`及最初V1.59/run4491三文档SHA保留原Kanban记录。行号均为本次开工定位，以符号与最终字节为准；源码存在仅证明静态实现，不证明当次账户能力。原事故以[报告](../../../data/reports/2026-12-08-btc5m-controlled-paper/live-stop-232827.md)及其原件索引为准：87 accepted、seq88 OUTPUT_INVALID、三个complete=false、takeover_required=true、无FINAL，attempt3的`998300000000000000` atoms=0.9983 USDT仅未决预占上界；不改旧原件，不补旧FINAL，不把403/expiry/空列表当零成交。

**历史V1.62修订说明（承接run4495；随后run4497仍REVISE，非本轮闭合裁定）。** 独立Gate的两项MAJOR均经主控回源复核成立：①`232827-root-cause-reviewed-source-pins.json`只是8条path+布尔、没有任何digest的**推理索引**，不能升级为producer证明，且8条不含`src/service/predict_fun/controlled.rs`与`src/bot/runtime/live_accounting.rs`；而`started.json`实际内含完整`candidate_identity`（`bot_head/main_head/binary_sha256`及110条逐文件摘要）。②D6原稿要求B的I来自"修复后A流中真实旧OUTPUT_INVALID"，与RR27-01"合法对不得再触发OUTPUT_INVALID"互斥；02b又一边写bin"生产0 delta"一边要求bin原路径实际执行P1投影，缺已定义接缝。本次**只改Design**：D3a.1冻结旧候选域与受支持旧producer的有限识别；D3a.2定义与A正控分列的归档旧拒绝输入、严格重建规则与同一I判据；D2/D5/D6/RR27-01/07/08/09/12及D7一次改齐。

**历史V1.63范围与替代关系（run4500仅修前静态PASS，非当前delta放行）。** run4497两项MAJOR回源成立：01a旧摘要域误带LF、01b索引全称量词缺冻结映射、02a混用0942代际/确认/声明且原native身份未接好。01a以D3a.1/D3c双域唯一公式闭合；01b唯一选择三测试path仅存在性索引、7语义严格摘要/blob核验；02a以D3a.2与D6.1–3冻结7归档+1fixture、232827 activation/guard、新S3有限确认、完整声明及L1/L2实际消费者接缝。RFC V1.54/SPEC V1.55必要同步的是**用户已批准的公共测试来源及分层合同**，不是纯指针升级，也不改变生产全部exact/Unknown拒绝、S3/Q1/总v2、F3/P1/A4键集或A/R25/R26风控；不另建T1。历史V1.62的“本次不改RFC/SPEC”“S3由reader计算”“8项全归档”已被本轮相应正文替代，不是当前指令；旧独审PASS仅覆盖原候选，当前候选仍待独立Gate。

- **现行合同必需：** SPEC R27.2严格观测对；R27.3逐hash机器闭合及当前义务；R27.4写前合取；RR27-01..12；R25/R26原资金、期限、完整声明和安全边界。
- **当前目标直接必要：** A原producer完整流跨schema/关系/耐久reader/supervisor的测试；B识别只授读取的接缝、逐字段可行性检查和阻断清单；最终候选身份及分阶段副作用取证。
- **未选增强：** 通用事故协议/registry/runtime/DB、全链扫描、第三类资格、自动解除/重试/换出口、重写容量/脱敏/调参；不进入allowlist或额外门禁。本卡不创建下游，不构建、不运行矩阵、不认证/查账户/联网/签名/交易，不写任何运行attempt/activation/guard。

### R27.D2 A：原producer兼容性与consumer最小delta

以下均为BOT相对路径。真实链为`Broker::take_live_candidate`（`src/bot/runtime/taker.rs`）→原adapter/guard→`LiveCandidateGuard::with_send_permit`（`live_control.rs:1070–1193`）→`emit_order_result:593–612`→`live_events::prepare_order:237–265`→原stdout→`btc5m_control.supervise`→`LiveEventStore.append`→`LiveRelations.stage/_apply`→`read_live_run`。不修改生产Rust链。

| 实测/静态核查点 | producer实际字段及兼容性结论 |
|---|---|
| 首条`with_send_permit:1169–1182` | 从实际handle取phase/submission/hash/venue/request，bound取max_cash/min_net/expiration；handoff成功reason=NONE，SEND_PERMIT/NONE。removal_locked_until=None。原FINAL_SEND及耐久PREPARED ACK先行 |
| 后条`emit_order_result`→`prepare_order` | 同一handle和bound；`prepare_order:247–250`先核account/market/token/hash/request；POST未知路径reason=FACT_INCOMPLETE、POST/SUBMISSION_UNKNOWN，无成功metadata则removal锁仍null。PREPARED未发、已接受有venue、其它诊断均不属于本例外 |
| 两次accounting | 两者均调用`live_events::state_accounting:140–174`。它读取真实账本、read receipt、marks及stop，非缓存恒等；首发前预留已使相关投影未知，原seq85/87可见同一INCOMPLETE、mark_time、reserved与null。POST未知本身不产生execution/reserve释放，静态上可产生同值；但并发mark/stop/read变化可能不同，必须按合同拒绝，不冻结producer假装恒等，不放宽accounting谓词 |
| 证据强度 | 历史replay只证明schema PASS及原relations在489拒绝，不证明完整新流或逐字段正控。本次未执行producer，未把两次调用同函数当运行恒等。若未来403/timeout原流accounting或tick实际不满足合取，停止对应正控、带原字段差异回报契约冲突，不删诊断/改发送/改合同求绿 |

**唯一生产delta在`tools/predictfun/btc5m_live_events.py`。** 保留`transitions`原集合，不加入通用MAY_HAVE_SUBMITTED自循环。在现有order分支原转换拒绝前增加严格一次例外；原schema、`_bind`/hash唯一性、candidate/ACK/FINAL_SEND、预留floor/执行水位校验仍全部执行。内部索引增加有限观测状态，不是wire/schema/ledger：每attempt保存最近已接受order的冻结envelope身份、payload、accounting、event_time、diagnostic及当时remaining/execution/applied/watermark；增加`unknown_pair_used`和经济变更代数。每个reserve/release/execution/stop/latch、任何中间accounting变化都令旧对失效（即使后来值恢复）；无经济变化的其它帧不要求与两条order全流紧邻。

接第二条必须完整满足SPEC R27.2，逐项实现：

1. 最近order是MAY_HAVE_SUBMITTED/UNKNOWN、reason NONE、SEND_PERMIT/NONE；本条同phase/submission、FACT_INCOMPLETE、POST/SUBMISSION_UNKNOWN，diagnostic均存在，未使用例外、无execution；不以phase相同跳过其它检查。
2. envelope run/window/market/token，payload candidate/attempt及非空signed_hash完全一致；venue两次均null；原hash索引不能迁到第二attempt。账户/chain/side/route来自已冻结run metadata与原producer bound，不从wire缺字段虚构第二份账户证明。
3. request_gross_atoms/max_cash_atoms/min_net_shares_atoms/expires_at/removal_locked_until逐字段全等（含null）；accounting全部字段全等，且与当前已接受账务水位无中间漂移；remaining/execution/applied/watermark及经济代数全等，send_observed保持true。不补缺字段、不延expiry、不改1 atom、不释放reserve、不生成PnL或提升complete。
4. event_time、diagnostic.checked_at、checked_elapsed_ms均不回退；tick_started_elapsed_ms相同；其它age仍由原schema检查。未stop/latched/FINAL，当前硬冲突不得以观测对压过。保留原合法尾查execution/FINAL，不把stop后清算一概禁掉。
5. 成功只更新最近诊断、标记一次已用及seq；第三次同态、反序、其它stage/detail均无例外。后条不满足仍OUTPUT_INVALID；ACK仍仅原PREPARED条件触发，UNKNOWN对ACK数必须0。

**状态与拒绝原子性：** `stage:407–415`在deepcopy上应用并返回staged；调用者原索引不能提前写。`append:870–898`先validate/stage再写一次、flush/fsync/耐久读回，最后赋`relations=staged`；校验拒绝使store.failed=true，但索引/seq/事件文件/ACK不变。I/O失败可能已写部分字节，不能承诺回滚或文件不变；沿原AUDIT_UNAVAILABLE/fail-stop，不提交索引、不ACK、不重试。新内部快照只随同一staged提交；不能在原对象上提前消费`unknown_pair_used`。

**A与B的流不得共用。** 修复后A的合法对必须被原路径接受，`ended`不出现OUTPUT_INVALID，分类器对该流**不返回**`recovery_input`（否则RR27-01即失败）。B所需的"旧拒绝"是**归档的旧producer输出**，只能按D3a.2从既有旧原件读取与重建，不得由修复后流派生，也不得把A流改写/重放成旧拒绝。

### R27.D3 B：真实传递链、工程delta与局部分支HOLD

**现有成功链（静态核到，不等于232827成功）：**

```text
旧guard/activation + started/public/context/ended/events原件
  -> launcher::_read_predecessor_protection（锁内独立真实保护、不可变快照）
  -> _read_startup_safety（S3=/3 + 完整declared_orders + 来源hash）
  -> _prepare_startup_equity::bind_observation（当前在保护首检之后）
  -> local_signer::reconcile_account（正式reader二进制及SHA pin）
  -> btc5m_reconcile::project + restart_preparation
     native account_snapshot / startup_history::reconcile_account_history
     -> 精确GET /orders/{hash}构造BoundOrder
     -> fills::history_execution::read_order_execution_observed
        前后Q + 全分页matches + 固定块链上事实 + CheckTriple全部true
     -> history_proven{hash -> token,side,net_inventory} / HistoryRead{totals,legs}
     -> runtime_claims/current_takeover::qualify/capture
        Q1 current_takeover_facts + canonical_lf SHA
  -> Python _restart_fresh / equity.verify_preparation(OBSERVE)
  -> 唯一 materialize_final(K0,首读SHA,Q1SHA,attempt SHA)
  -> attempt落盘 -> 第二独立native读/verify_preparation(FINAL)
  -> _account_facts与current_takeover_facts全等 + 共同材料复核
  -> 原activation发布 -> guard CAS rotate -> dispatch
  -> main/read_live_context -> live::seed_predict -> OpeningCash::bind/check
  -> 原Current冷读/同Q1 + K0及风险上下文 -> 第一笔FINAL_SEND
```

| 链段/当前符号 | 已有真实事实 / 实际缺口与拒绝 |
|---|---|
| `_read_predecessor_protection:1560–1669` | 当前五原件各限额、总4MiB、owner/regular/no-symlink/nlink/stat及hash快照均已有；扫描真实loss_latched/LOSS_LATCH、CONFLICT/FACT_CONFLICT。`allowed:1663`不含OUTPUT_INVALID，因此本事故在reader前RESTART_OCCUPANCY_UNKNOWN。不能只把reason加白名单；现有扫描逐行schema，不等于R27完整关系同形识别 |
| 同形读取许可（待接，不是资格） | 仅原人工/3内，原锁/guard/activation/候选/S3共同首检成立后，从唯一直接前驱原前缀按schema+LiveRelations完整重放；读原supervisor保存的首个stop-output及来源pin，核连续被拒seq与最近order的D2全部谓词。只有已记录唯一公开token可从同attempt/hash恢复作比较；其它缺失/脱敏无法核、错来源、其它OUTPUT_INVALID立即拒绝。旧原件及被拒帧不写回索引/旧events |
| 分类的安全含义 | 保留旧OUTPUT_INVALID/三false/Unknown及完整待证hash集合。LOSS_LATCH、CONFLICT/账差、其它未决/foreign/真实硬停先拒绝，不等待求证后清闩。分类仅解开原reader之前的读取停点，不返回occupancy_known_clear、不授activation/rotate/dispatch/N/E，不新增持久化资格/人工bool。stop-output新增读取必须在原有界来源及总预算内；不能读无界run-log或整链 |
| 精确存在订单reader | `startup_history:718–821`须真实contract/token/side/maker/taker/expiration，失败为FACT_INCOMPLETE族；`history_execution:18–21`先真实GET且bound.validate，后续错误除身份硬错外保留Unproven。`startup_history:830`要求pages_complete/accounting_complete/closure_final全部成立，再向`history_proven:842`仅保留token/side/net_inventory。此为已支持的存在订单终态证明逻辑，未证明本hash可达 |
| 无单/不可读 | 无已证not-found闭合分支。403、404/缺订单、权限/网络失败，或仅expiry/空matches/空挂单/新余额，均不能产生权威不再可成交/无晚到执行/义务结清事实；维持Unknown、reserve待证和原拒绝。所缺来源是同账户/chain/原hash/原签名约束下的权威否定证明及reader消费映射；本Design不创造该来源或NOT_SUBMITTED政策 |
| `btc5m_reconcile::project:468–542` | 成功v2只有account collateral/gas/positions/open_orders/settled_zero/claimed_win/pagination、reconciliation declared_orders/positions_match_history/complete及observation块区间；没有逐hash成功CheckTriple/Q/经济bound/现金费用细目。错误`history_closure_diagnostic`不是成功回执，不可复用为成功证书 |
| Current Q1 | `runtime_claims/current_takeover.rs:77–98`携带collateral/gas、空当前positions/orders、settled_zero/retired_history_claims；其行是token聚合。`manual_restart_1d6a/current_takeover::facts/check_facts`严格键集，绑定new/old/account/declaration摘要及资金确认，但不携带每hash成功终态、原经济约束、逐hashnet_cash/fee；declare摘要只证明声明一致，不证明这些缺失事实 |
| 原FINAL/seed写前消费者 | `_prepare_startup_equity:1722–1774`把Q1SHA经record及FINAL绑定，两槽比较同Q1；seed重做Current及金额约束。此链保留的是现有聚合Q1，不能凭摘要把未输出的逐hash事实“补出来”，也没有原UNKNOWN hash经济约束与当前BoundOrder逐项比较入口 |

**B-PROJECTION-01的历史与当前裁定。** run4491/V1.60确实缺合同，不改判。此后Pascal批准最小修订，t_19ec827e给出RFC V1.52 / SPEC V1.53，t_c084f48a/run4493仅静态文档独审PASS，主控在本卡签收并授权局部T2。以下D3a–e用原native核验边界＋必要输入/稳定结果摘要补齐工程设计，不再要求每层输出完整逐hash snapshot，也不升级Q1/S3/总v2。实现及业务证据仍缺；not-found权威来源与403是外部HOLD，不阻断存在订单且原reader能证FINAL的离线设计正路径，不承诺232827能恢复。

#### R27.D3a 恢复输入I：有界原件到实际native输入

`btc5m_launch._read_predecessor_protection`保留原五原件扫描/真实保护，返回的冻结快照不改成safe。其OUTPUT_INVALID分支只有在`btc5m_live_events.LiveRelations`完整stage重放接受前缀、再在隔离stage验证D2唯一观测对、ended与首stop-output因果及源码身份均匹配时，返回仅进程内的`recovery_input`，不是持久化资格。只恢复已记录的唯一公开token用于诊断比较，不把被拒帧纳入accepted边界。正常/其它OUTPUT_INVALID分支不构造该对象；异常不catch降级。纯提取/集合/字段映射放原live_events/equity模块，launcher只做原件I/O、不可变快照和接线，不增加collector或新文件。

精确JSON对象I的键集为`schema_version, safety_facts_sha256, binding, candidate_identity, predecessor, source_root, sources, accepted_seq, unresolved`；`schema_version="btc5m-unknown-recovery-input/1"`。binding严格沿原五键及binary-only candidate子对象；`candidate_identity`**只表示当前恢复候选**（HEAD/files/binary的现行键集，必须等于`control.public_identity({},live=True)`且binary等于binding），不得以旧前驱候选填充；旧前驱候选另按D3a.1从旧原件读取，两域不得互相替代。原`public_identity`/源码manifest/写前复核继续验证真实字节，不用输入自报候选代替。predecessor严格为原OLD五键加`old_guard_sha256`，值取锁内原majority读与旧activation字节，旧guard摘要沿原canonical无LF规则，不改变CAS语义。account/deployment/asset、declared_orders exact原顺序、有限确认/有效期由`safety_facts_sha256=H(S3)`绑定，native同时取得原S3而非只得到其hash。accepted_seq为实际前缀最后序号，不能写死87。

source_root是原takeover目录相对项目`data/reports`的路径；sources每行严格`role,path,sha256`，path相对同一reports根，禁止绝对路径、反斜杠、空段、`.`/`..`、NUL，≤240字符。role固定为`started,public_config,live_context,ended,events,stop_output,source_pins,old_activation`；每role恰一。前五角色绑定唯一直接前驱目录，stop_output及source_pins取D3a.2固定归档，old_activation绑定S3来源中冻结的**232827代际**旧activation副本，不读轮换后的当前activation自比。L1这8角色中**7项是只读归档原字节，1项old_activation仅为隔离synthetic fixture**；真实运行第8项必须是实际直接前驱activation，不以构造物顶替。0942 superseded-activation不在这8角色中，仅历史对照。`source_pins`是8条path+布尔、无digest的记录索引；每条path须在`started.candidate_identity.files`存在，与D3a.1的7条语义表重叠的path受冻结摘要/blob比较，`btc5m_control.py`只登记包装器原摘要，其余3条测试path只作存在性/记录索引；`run_pinned/sha_match/old_validator_run_pinned`不承担证明，不能凭布尔补摘要或当前树顶旧身份。原S3其它来源仍核；上述来源按实际文件去重，与S3来源机制合并计算≤16份、单份≤1MiB，live_context/ended/old_activation≤64KiB、合计≤4MiB、events≤16384行且单帧≤64KiB。stop-output仅用固定有限文件；角色不足/歧义/资源超限即拒绝，不补写原件或扩大预算。S3责任文档与旧activation可为已披露fixture，不因此将旧accepted约束或机器核清结果变为人工输入。

unresolved每行精确键为`candidate_id,attempt_id,signed_hash,market_id,token,prepared_seq,send_permit_seq,request_gross_atoms,max_cash_atoms,min_net_shares_atoms,expires_at,removal_locked_until,accounting,known_execution`；前两seq标原已接受PREPARED及最近SEND_PERMIT，accounting为该SEND_PERMIT的完整原accounting对象，known_execution为该attempt在accepted边界内的原execution完整事件数组（没有则[]，不把Unknown数值补0）。行按signed_hash原字节升序；hash先用原合法格式校验、再用原case-insensitive身份比较查重复，不修复/改写原token。集合必须非空、恰等于整个前缀导出的所有未决hash，各hash唯一绑定一个attempt且属于完整声明；遗漏/多出/重用均拒绝。各atom沿原十进制字符串，expiry为原合法UTC值，removal保留原null；无salt/nonce/签名feeRateBps新字段。原PREPARED/SEND_PERMIT已知约束必须一致；其余声明继续原完整历史核验，不把未决子集当全部声明。

I的accepted约束只由原件提取，不能由S3 bool或人工表赋值；L1旧activation的fixture来源披露不改变此边界。**完整声明来源等式是生产消费者检查，不只是fixture helper断言：**新同形分类分支在`_read_predecessor_protection`读取的旧public-config中取原`manual_restart_1d6a.declared_orders`为H，先核其原完整identity/candidate/public_config绑定及数组合法性；以纯equity helper按完整accepted前缀取全部非空hash的首次seq序列A，D=H原序＋A中首次未出现项（原case-insensitive比较，保留字节，冲突拒绝）。要求本次S3.declared_orders逐值逐序**恰等于D**，不是仅U⊆声明；H/事故新增/全部U的关系见D6.1。native用同组旧public_config/events字节重导D并比本次完整declaration；额外无来源hash、漏事故hash、重复或错来源/错序均fail-closed，原正常无恢复/人工3分支不加该来源等式。测试provenance副本只是H额外交叉对照，不成为新的生产必需role或隐藏第9个I来源。native按D6.3在history wrapper开始前及原Current qualify处，以同一account内部源核验函数、只读文件描述符重开这组有界来源，核owner/regular/no-symlink/nlink=1及读前后stat/path identity与原SHA，从实际字节复核旧身份/接受边界/逐行seq和各PREPARED/SEND_PERMIT/已知execution对应关系并重导全未决集合，与I逐字段一致后才能用；同时按D3a.1从`started`字节重算`candidate_digest(started)`（现有`candidate_digest`函数）并要求等于`live_context.candidate_digest`与S3 `old_candidate_digest`，逐条重核受支持旧producer摘要，并按D3a.2重做旧拒绝帧的重建与D2谓词比较。Python完整schema/关系接受判定不被native局部抽取代替，也不在Rust复制一套通用LiveRelations。Rust只读source核验放`runtime_claims/current_takeover.rs`，纯表示/比较放`manual_restart_1d6a/current_takeover.rs`，保持原纯leaf不读文件/网络。OBSERVE、FINAL及seed均重核同输入来源；源不可读/漂移即原ApprovalDrift/UnknownOccupancy拒绝，不凭首槽cache签成功。native不查询生产guard，旧guard摘要由原锁/CAS各写前负责核，不能假称其文件hash是独立DB事实。

#### R27.D3a.1 旧候选域、受支持旧producer与source_pins降级（R27-GATE-01）

**两个候选域必须分列，不得互相替代。** 旧前驱候选是**归档事实**，只从既有旧原件读取；当前恢复候选是**本次新构建**，只由当前`public_identity`/manifest/写前复核证明。`I.candidate_identity`只承载后者。

| 域 / 精确字段名 | 唯一来源 | 必须成立的连接；任一不成立即拒绝 |
|---|---|---|
| 旧 `candidate_identity.main_head/bot_head/binary_sha256/files` | `started.json`（原schema既有键，`check_metadata`已按这四键exact校验） | `files`共110条path→sha256；本次记录的期望值：`bot_head=618b99d74540dc2f4f219eb58137d055c4f8d701`、`main_head=8d43df86426412f5c255e7f5efc2e5c40f2855a6`、`binary_sha256=660e28a8d3ad83d6dbc60092f96fdf931ad05921f6a4e4a283a736dd936455db` |
| 旧 `public_config_identity` | `started.json` | `sha256=79b2c0360d9cc83fbc3f2ce679869d9e1cac305ac52aef600dae8e453171b118`；以原`launch.public_config_identity(归档公配,control.parameters(归档公配))`核对象相等。公配原件raw SHA另为`87f6fc72…8a89`，**两种摘要不相等也不可互代** |
| 旧候选摘要 | `live-context.json.candidate_digest` | 唯一公式为 `SHA256(canonical_no_LF({"candidate_identity":started["candidate_identity"],"public_config_identity":started["public_config_identity"]}))`，即原 `btc5m_live_events.candidate_digest(started):741–744`；`canonical_no_LF`严格沿`:102–105`的`json.dumps(sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("utf-8")`，末尾**无LF**。不调用新域H、不对canonical字节再canonical/hash。现有`_read_predecessor_protection:1608`继续要求此值等于context、guard和S3 `old_candidate_digest`；记录值仍为`c3d5f7c8263c93c96e56dba7806954280baf772dab2acebb38531de99c9f1d48` |
| 旧 run/window/auth | `started`＋guard记录＋S3 | 现有`:1606–1607` 三方相等`started[key]==existing[key]==safety["old_"+key]`（`run_id`/`risk_window_id`/`authorization_ref`）；`ended["run_id"]==started["run_id"]`（`:922`）；本次值`btc5m-live-20261208-232827` / `btc5m-live-20261208-232827-window` / `btc5m-live-20261208-232827-auth` |
| 232827的直接前驱activation输入 | L1隔离根的`<takeover_ref>/old-activation.json`，由D6.1构造；真实运行仍须实际232827 activation原字节 | 旧归档`launch-attempts/btc5m-live-20261208-232827/superseded-activation.json`属于0942→232827，**仅历史对照**，不能充作232827→新轮的`old_bytes`。fixture的SHA是构造物身份，不是历史实际activation证明；新轮轮换后的activation也不得自比 |
| 当前候选 | `control.public_identity({},live=True)`＋`I.candidate_identity`＋写前manifest | 逐键相等且binary等于binding；当前ROOT/BOT HEAD与旧值不同，旧候选不得填入此处 |

**受支持旧producer是有限白名单，不是"同形假设"。** 识别先核上表旧HEAD/binary/旧candidate无LF等式，再核下表**7条语义path**均在`started.files`且摘要等于冻结值，并与旧`bot_head`同path blob核对；当前树不能顶替旧blob。表末2条包装器只登记旧记录值，不证明算法。上述旧blob双核是冻结识别表建立及独立Gate的静态取证：须用旧commit同path真实blob确认冻结digest对应算法；运行时Python/native比较归档started中7个digest与该有限冻结表，不启动Git、读当前源码或新增第9个source角色。不得把“当前树恰好同字节”单独当旧blob证明。索引中的另3条测试path只核存在性，具体规则在表后冻结，不要求Implement选择或补hash。

| path（BOT相对） | 冻结sha256 | 语义角色 / 可复核性 |
|---|---|---|
| `src/service/predict_fun/controlled.rs` | `eb85d5a4a5b44ab078c09864d9b6ca9da0238708dc606b9ae4669b7e8eb96abc` | `prove_buy_bound:143–179`：side=Buy；`order.feeRateBps==market.fee_rate_bps`且≤`MAX_SIGNED_FEE_BPS`；`request_gross=order.takerAmount`(G)；`max_cash=controlled_buy_max_cash(order.makerAmount)`(C，无费用uplift)；`min_net=minimum_net_shares(G,rate)`；与`bot_head`同path blob一致 |
| `src/bot/runtime/live_accounting.rs` | `b2913ddf83dd52c4494f3215a9ffe8f777af501f9281f9a9f8d5e1ff443e4a89` | `minimum_net_shares:280–283`＝G−floor(G·rate/10000)，费用从份额扣；与blob一致 |
| `src/bot/runtime/live_control.rs` | `a2b657ab92bea5472807ddde5987f70b1a3050734ed31c3f38e71479e80422b8` | 同一公式的现行消费者`check_locked:658–678`已重算M并与bound比较；与blob一致 |
| `src/bot/runtime/live_events.rs` | `eac8542874744704b12d365d5188c8f578bc2e7cbcb022176f7a36dd56f85521` | order/accounting投影；与blob一致 |
| `src/bot/runtime/live/order_wait.rs` | `2999aea83f287678661e5e2e9a8300fba9e64e17a25480a39fcae3174ea84214` | 有界尾查/Unknown；与blob一致 |
| `src/bin/btc5m_reconcile.rs` | `03b0443f91400f9544a0ac13942df4b51cab9b1fd0d1f0a96ed2c94dd3d55c5f` | 消费端projection；与blob一致 |
| `tools/predictfun/btc5m_live_events.py` | `3f6364c6ba1f78746e44b7fcdac956b285f977664c98055afee5dab77a11bc66` | 旧validator/supervisor（`_apply:489`/`require:73`拒绝点）；与blob一致 |
| `tools/predictfun/btc5m_control.py` | `48ef5d62ff5614811241dc016097008faca008ff61a80f3b74dd4e5310e62be3` | 旧launcher包装（stop-output捕获）；**与`bot_head`同path blob不同**（`25ede062…`，旧运行使用工作树字节）：仅登记记录值，不用于语义复核 |
| `tools/predictfun/btc5m_launch.py` | `6b11f58b6190e18c27537e90076161c54d3f67cd9787fc413c8c3f8f45f6b5a1` | 旧分类器；**blob不同**（`b5f39a54…`），同上只登记记录值 |

规则唯一如下：7条语义path按上表冻结digest及旧blob双核；2条包装器登记原摘要但不承担算法证明。`source_pins.files`的8条只作记录索引：其中与7条语义表重叠的path仍受该表严格摘要规则，`tools/predictfun/btc5m_control.py`仅按包装器登记原摘要；另3条精确为`src/bot/runtime/live_control/tests.rs`、`src/bot/runtime/live_control/tests/r16_diagnostics.rs`、`tools/predictfun/tests/test_btc5m_r16_integrated.py`，仅要求在原`started.candidate_identity.files`中存在合法digest并记录其值，**不作冻结值/blob相等或语义证明**，因此不补造三条期望digest。索引path缺失、重复或冲突均拒绝，布尔永不补值；索引没有的`controlled.rs`/`live_accounting.rs`仍必须独立按7条表核。必需语义path/旧HEAD/binary/摘要/无LF等式任一缺失、冲突或不识别→`UNRECOGNIZED_OLD_PRODUCER`直接拒绝，无人工回退、不补原件。旧V1.62所谓“索引8条是本表子集/逐条冻结/另3条已相等”不再是有效规则。

#### R27.D3a.2 旧拒绝输入接缝与同一RECOVERY_INPUT（R27-GATE-02a）

**A流不产生旧拒绝，B只用归档旧输出。** 修复后A（RR27-01）的合法对必须被接受，`ended`不得出现OUTPUT_INVALID、分类器不得返回`recovery_input`。B所需的"旧拒绝"只能来自**已归档的232827旧producer输出**，不得由修复后流派生，也不得手改`ended`/reason、伪造两帧、跳过分类器或手写I。

**来源与权威绑定。** 下表8个角色即`I.sources`全集；前7项为只读归档原字节，复制至隔离ROOT后仍核以下实测SHA；第8项是未来TEST_FIXTURE构造物，不能填历史SHA。D6.1另列其唯一构造/验证等式。这里的真实原件权威仅及accepted约束/诊断，不及当前安全事实。

| role | 归档文件（`evidence/`相对） | 冻结SHA-256 |
|---|---|---|
| started | `btc5m-live-20261208-232827/started.json` | `53f50322cfd9872e553419f268d1bd5d4a76c92bd0ebb2e47fcefe616274b76b` |
| live_context | `btc5m-live-20261208-232827/live-context.json` | `2c1141a02376940584b118a3a1649cb2e9805577118672bbd3e0f931a773d9aa` |
| public_config | `btc5m-live-20261208-232827/public-config.json` | `87f6fc727b63ea622b00106d922d7551122812c6a80a1bc9e1c6ad6b2af58a89` |
| ended | `btc5m-live-20261208-232827/ended.json` | `1fe065e0db2d3565029a43a8376cdc5d0c9e1c0f31b9ea89247b4cfea310381b` |
| events | `btc5m-live-20261208-232827/events.jsonl`（87行，seq 1..87连续） | `d730e7f254462826f0099d7044ac6ca09df99fc027528b49e70f773e8ee7ddde` |
| stop_output | `btc5m-live-20261208-232827/stop-output.json` | `0e47ad4795d2c0924c41aff4a03b557ea92e5546ee509eda4bab50bea740f8ff` |
| source_pins | `232827-root-cause-reviewed-source-pins.json` | `b46296c8f1745b0528fb00eb3b9a24de32fff98f0705a1e7dd4428cf4c0bffe6` |
| old_activation | **仅隔离synthetic fixture**：本次evidence根`<takeover_ref>/old-activation.json`；同字节先写隔离`guard.ACTIVATION_PATH` | 未来生成后的`SHA256(raw)`，与本次S3 `old_activation_sha256`及I前驱字段相等；不是历史实际activation证明，不预填digest |

历史对照单列、**不进入I.sources**：`launch-attempts/btc5m-live-20261208-232827/superseded-activation.json`原SHA=`2b89fb777e90c1e6b8a934e5dead7c6583bb01399c8f4740ea858220cb10ab7f`，属于0942→232827。该轮旧`attempt-reserved.json`与`predecessor-provenance.json`也保留原字节，只可读其已核历史声明，不可拿旧S3、缺失bool或0942身份构造本次确认。8角色中“7归档+1fixture”不包含S3责任文档，合并来源预算仍逐实际文件核。真实运行若缺实际直接前驱activation或有效确认仍HOLD；离线正控的有限合成输入则依D6.1明确构造，不以现实缺证取消正控。

**完整链（producer→耐久采集→旧拒绝→新_main分类→I→三槽）：** 旧producer（`binary_sha256`）→原supervisor `LiveEventStore`把seq1..87耐久提交（`events.jsonl`）→seq88被旧`LiveRelations._apply`以`OUTPUT_INVALID`拒绝（`stop-output.json`脱敏渲染＋`ended`裁定）→新`_read_predecessor_protection`→新分类分支→`recovery_input`（仅进程内）→F3/P1/A4三槽绑定（键集不变，见D3d）。

**旧拒绝帧的严格重建规则（唯一允许的"恢复"）。** 归档`stop-output.json`是**脱敏渲染**而非原始字节流：`text`内唯一`<REDACTED>`替代token，`bytes=1400`为脱敏前长度、`len(text)=1331`，故：

1. `stream=stdout`、`truncated=false`、`newline_terminated=true`；`text`以`BTC5M_EVENT `开头、恰一个尾随LF；`<REDACTED>`全文恰出现1次且位于帧顶层`token`值位置。
2. token只从同run/window/market/attempt/非空`signed_hash`的**已接受前缀唯一**恢复（本例seq87），不唯一即拒绝。
3. 替换后必须能被原严格schema解析，且`event_seq == accepted_count+1`（本例88；规则不写死数字或run号）。
4. 字节账：`bytes == len("BTC5M_EVENT ")+len(恢复后帧体)+1`（本例1318+69+12+1=1400），证明除token外无其它改动；`bytes`不得参与别的相等判断。
5. 帧必须与最近已接受order构成SPEC R27.2/D2的全部谓词：run/window/market/token、candidate/attempt、非空hash、G/C/M/expires/removal、accounting全等且venue均null；phase同为`MAY_HAVE_SUBMITTED`/`UNKNOWN`；前条`SEND_PERMIT`/`NONE`，本条`POST`/`FACT_INCOMPLETE`/`SUBMISSION_UNKNOWN`；时间/时序/tick不回退。
6. `ended`必须恰为`incomplete_reason=AUDIT_UNAVAILABLE`、`audit_complete/cash_complete/execution_complete=false`、`final_accounting/final_event_seq=null`、`incomplete_detail=null`、`takeover_required=true`，且`exit_facts`内`stop_reason=OUTPUT_INVALID`、`launcher_exit=1`、`child_returncode=0`、`child_signal=null`、`forced_cleanup=false`；前缀按新stage完整接受，无stop/latch/final/conflict。
7. 被拒帧只用于隔离stage的谓词判定，**绝不**写入accepted边界、events文件或store；旧目录与旧原件全程不改。

**L1同一I的期望值（夹具判据，不是硬编码逻辑）：** `accepted_seq=87`；`unresolved`恰1行：`candidate_id=34`、`attempt_id=3`、`signed_hash=0x45c5c72b98369eed7e392d60a99ff5685b04eab5d13c825038cb187d3bf20ddf`、`market_id=5099909`、`token=`seq87 envelope的77位十进制唯一值、`prepared_seq=85`、`send_permit_seq=87`、`request_gross_atoms=1490000000000000000`、`max_cash_atoms=998300000000000000`、`min_net_shares_atoms=1460200000000000000`、`expires_at=2026-12-08T15:40:26.000Z`、`removal_locked_until=null`、`accounting=`seq87完整accounting、`known_execution=[]`；唯一费率r=200满足`min_net=G−floor(G·r/10000)`。其它OUTPUT_INVALID来源（第二个被拒帧、stop/final事件带OUTPUT_INVALID、ended其它reason、前缀未完整接受、谓词不成立、token不唯一、字节账不符）一律**拒绝分类**，不返回I。

#### R27.D3b native有限比较、原终态与cache隔离

在`startup_history::reconcile_account_history`取得当前请求的I后，先复核I，再在原BoundOrder构建处、调用原`read_order_execution_observed`之前核旧精确约束。**先决条件：**只有在D3a.1识别为受支持旧producer（binary+必需path摘要+`candidate_digest`等式全成立）后才进入本比较；识别失败即`UNRECOGNIZED_OLD_PRODUCER`拒绝，不做"同形推定"。受核producer仅proven controlled BUY：market/token/hash/account/chain/side与原context、market pair/condition/route可证部分相等，REST requested=taker=G，maker=C；expiry按原UTC秒精度核bound.expiration，removal原null不变为0，非空值必须有原可核metadata/闭合事实而不能推断解锁。此处不声称事件含account/side/condition，也不要求恢复原salt/签名字节。原`MarketBinding::matches_known`对已由market/receipt核明、但官方response允许省略的optional condition保持原匹配语义，不把这种合法省略误判为漂移；S保存本次原核验实际采用的绑定值，不能用null掩已知冲突。另核I行(G,C,M)存在**唯一**r∈[0,`MAX_SIGNED_FEE_BPS`]使`minimum_net_shares(G,r)==M`，且C等于原signed maker现金（`controlled_buy_max_cash`恒等、无费用uplift）；不存在或不唯一说明该行不是被识别算法产生，一并拒绝。缺原G/C/M/expiry、producer语义无法证明、身份/route冲突或金额差1 atom都拒绝，不从当前费率补旧输入。

调用共享history_execution后仍要求原`CheckTriple::complete`、完整accounting及Closure::Final，前后Q及accounting_gross_q均与最终Q一致且0≤Q≤G。gross_cash/collateral_fee/share_fee/net_cash/net_inventory必须是Known并按原BUY算法逐atoms成立，现金义务不得越原C；旧已知执行的Q/已知现金费用腿必须被当前完整记录覆盖，不允许累计回退。Q=0只有在存在订单且原链settled/closed已证、五个现金/费用/净份额字段均0时可正控；空matches本身不够。Q=G要求net_inventory≥M；0<Q<G不与全量M硬比，只在原保存约束/已证费用能支持对应数量判定时接受，否则该局部分支HOLD。原removal非空缺证同样局部HOLD，不妨碍原null且充分终态正控。Current仍要求账户完整历史/空当前orders与positions/退休凭据及K0，外来风险、未履行claim/现金义务/硬停均拒绝，不生成新的not-found或通用FINAL政策。

最小内部载体在现有`HistoryRead`加恢复专用的私有有界已核记录（仅I覆盖hash，未请求时为空），在压缩为`ProvenHistoryOrder`之前取当前bound、snapshot、原EconomicLeg多重集与I比较结果。**不扩大ProvenHistoryOrder、不写跨进程凭证cache。** 当存在恢复请求且startup proof未commit时，全部声明均绕过history_proven旧快捷路径；本次未决hash若误走bound_orders运行态shortcut亦拒绝/强制冷读，不能跳过任一hash。每槽重建记录，任何失败不发布结果、不commit cleared_history；原EconomicLeg和正常/R18 cache语义保持。将HistoryRead的恢复记录按引用交到`runtime_claims::current_takeover::qualify`（`runtime_claims.rs:936`直接调用处改传参），只在原Current资格及全部声明账户核验之后形成恢复结果。seed也经同一Current check_facts核预期摘要，先核完才允许原baseline commit；成功后的正常runtime不重新开事故读取或新增资格门。

#### R27.D3b.1 resumed10失败原子性的最小non-test补丁边界

**根因链（当前源码定位，不冒充执行）：** `startup_history.rs:596–615`的生产wrapper已核source，但L2同主体接收待核约束；`:896–918`先整批发布`recovery_proven`，再返回HistoryRead。`qualify_business:207–218`之后才核传入约束与原F3绑定/完整R，故missing_row可晚拒；`runtime_claims.rs:788–801/936–939/952–967`还有并发其它腿、来源重核、Current、settlement及stage失败；`:992`原`discard_pending_history`只清pending（`startup_history.rs:343–345`），不清proven。真实下游`stage_history:298–324`读取proven组装ClearedHistory，不能简单删cache发布、削成功cache断言、只提前missing_row或搬stage/commit来求绿。

**选定方案＝入口exact绑定＋恢复槽限定的失败清理；不是全缓存重写。** 保留history现有成功发布点，使原history正控/第二槽冷读及stage消费者行为不变；发布只代表该槽暂存，不授Current/receipt/baseline成功。仅在下述恢复冷槽内建立同文件私有、借用当前trader的RAII清理guard（定义在`runtime_claims/current_takeover.rs`，account内部可见，无wire/公共API/新模块）：

1. `reconcile_recovery_constraints(Some(...))`在任何读取/缓存写前，将context中若存在的原F3/A4 `binding.constraints`与参数exact比较，缺/多/重复/换行/顺序或值冲突拒绝，完整声明原检查仍在；纯组件夹具无恢复绑定时不凭空强索I，Some仍核其原始约束/全D。原生产wrapper的source复核绝不下沉成可跳过flag。入口失败要清本恢复冷槽的预热cache，不保留外槽成功副本。history局部guard在成功完整HistoryRead返回时解除；任何中途Err/取消Drop执行清理，不改变None路径。
2. 原`qualify`的source门及`qualify_business`各在首次可能失败之前覆盖恢复槽guard；业务函数的成功尾部仍是原`explanation.explained`/RECEIPT赋值，所有核验先完成再解除本层guard。来源门失败、业务核验晚失败/取消均清理，不能因L2直接调business就缺少失败清理。只对`request.recovery().is_some()`或本次实际Some原始恢复参数启用，不给正常Current附带新cache政策。
3. `runtime_claims.rs::read_runtime_account_observation`在原并发读取**之前**为冷恢复请求设置外层guard（不做第二读取/不新开history scope）；跨越原join、错误映射、Current/settlement、lag分支、`stage_history`直到该槽返回Ok。只在stage成功、所有fallible账户读步骤完成后的原Ok返回处解除。`CashObservationPending`/`PositionLag`等Err不因原日志特例漏清，取消同样清；嵌套guard的清理须幂等。原join/stage/commit、错误优先级、正常lag/settlement/运行态逻辑顺序全不动。此行是D5原“仅传参”边界的**本次已批准最小增量**，不扩其它runtime逻辑。
4. Drop同步清理且不持锁跨await：guard只借用trader并捕获原run/window/account/deployment scope；`startup_history.rs`同文件新增account内部可见的窄清理方法，在原owner内比较scope及未commit状态后清理（不让兄弟模块访问其私有字段）。仅本trader当前未commit恢复scope的`history_proven`、pending cleared history和task-local RECEIPT（若存在）被清理；不写磁盘、网络、runtime order、generation或baseline，不清历史committed/正常runtime cache、不抹错误/失败证据、不restore旧cache使它成为本槽证明。恢复槽沿原独占/每槽begin_history与scope绑定，无新增并行reader；scope已变/已commit不能借清理去删另一槽或既有基线，按原冲突/拒绝路径处理。正控/反控必须证明scope归属及无错清；不能只在测试末尾清cache制造断言成立。
5. `capture`保持原签名/生产调用；它自身不把泛型T认成Result。真实读取失败必须由上述guard在返回`capture`前清空RECEIPT；否则`:237–249`会取出旧成功receipt，仍属缺陷。success解除只表示本层成功，不取消更外层guard；例如Current已设receipt但stage失败，外层仍清receipt/cache/pending。成功reader首槽在下一独立槽失败时不“回滚”已保存审计/attempt，跨槽/写前仍按D4真实副作用计数；完整seed失败baseline=0，不能把组件成功称完整seed。

上述guard是有限恢复临时状态的失败收束，不是新cache容器/transaction平台，不搬算法或改`HistoryRead`/`ProvenHistoryOrder`公共表示。必须保留原34控制及五断言、history正控`history_proven.len()==2`、冷重读generation增长、完整D/正常None路径；补D6.4早/晚失败和取消反控后才可能证明方案有效，本卡不声称已修复。

#### R27.D3c 精确canonical域、稳定事实S与观测E

精确区分三种摘要：①旧candidate唯一用D3a.1的`SHA256(canonical_no_LF(对象))`，旧guard亦沿原`SHA256(canonical_no_LF(guard))`；原public_config identity仍调用既有函数，不把其文件SHA与规范对象摘要混用。②新I/S/E/R及各旧约束行、EconomicLeg数组的`H(X)=SHA256(canonical_no_LF(X)+b"\n")`，输入X始终是对象/数组，**只canonical一次、加一个LF、hash一次**；不能写成H(canonical_lf(X))或先hash后再H。S3/Q1沿既有`equity._sha`的单LF规则，不升级键集。③`sources[].sha256`/old_activation/首读/attempt等文件SHA只hash原raw bytes，保留文件本身有无LF，不解析重写后求值。`canonical_no_LF`沿原Python `sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False`与UTF-8；Rust新域须输出完全相同的ASCII escape字节（包括非BMP代理对），不能把serde默认Unicode直出误作同字节。严格JSON/无重复或未知键/NaN，整数保留原JSON整数类型、atoms为无前导零十进制字符串、null与0不同；身份比较不改原token字节。未来跨语言向量分列旧无LF/新单LF/原文件三域：同一含null、bool、Unicode及18位atoms的对象分别核原bytes、长度、SHA，含末LF缺失/重复、重复canonical或重复hash负控；旧started对象向量还须命中记录旧candidate值，不能移动旧context/guard/S3的旧值求绿。当前向量NOT_RUN。

S精确顶层键为`schema_version,input_sha256,orders,current_takeover_facts_sha256`，版本`btc5m-unknown-recovery-business/1`。orders按I原hash顺序，每行精确为`signed_hash,old_constraint_sha256,identity,bound,quantity,accounting,closure,economic_legs_sha256,obligations`。old_constraint_sha256=H(I中该完整unresolved行)。identity精确`account_identity,market_id,token,side`，取实际snapshot/context核验结果，side="BUY"；bound精确`requested_atoms,maker_amount_atoms,taker_amount_atoms,expiration,market_binding`，前三为原bound整数十进制字符串、expiration为原秒整数，market_binding精确`market_id,condition_id,yes_token,no_token,neg_risk,yield_bearing`，由原market/部署实际核得，缺必要值拒绝，不拿缺值假造通过。quantity精确`gross_q_before,gross_q_after,accounting_gross_q,final_gross_q,pages_complete,accounting_complete`；Q均十进制Known值，两个complete均true。accounting精确`gross_cash,collateral_fee,share_fee,net_cash,net_inventory`，均已证atoms；不额外要求零成交VWAP非空。closure精确`kind,proof_kind,final_gross_q`，值FINAL、RPC_FIXED_BLOCK及实际final Q；原`Closure::Final.evidence="RPC_FIXED_BLOCK:<block>"`里的动态块号不进S。obligations精确`orders_clear,positions_explained,terminal_obligations_clear`，只能由原完整Current及终态实际核得，全true才产生S，非输入bool回显。S绑定原Q1的H，旧约束完整值由old_constraint_sha256承诺且native已实比；不把只hash一串true当业务摘要。

EconomicLeg摘要只在native内部生成：每行精确`market_binding,hash,signer,token,quote,amount,price,fee,transaction,executed,maker`，对应现有EconomicLeg原字段；fee原None保持null，有值为严格`type,amount`，金额精确字符串，transaction原null保留。按这些canonical行字节排序，保留重复项的多重性，H(排序数组)，不能去重掩盖成交；现有经济多重集与原current/account历史一致性核验继续。原始完整snapshot/matches不要求透传每层，S/上述记录只在native该槽内有界暂存；序列化S≤32KiB，超出拒绝，不截断集合。

E精确顶层为`schema_version,input_sha256,business_facts_sha256,phase,orders`，版本`btc5m-unknown-recovery-observation/1`；phase为实际OBSERVATION/FINAL/SEED。orders同hash顺序，每行精确`signed_hash,generation,source,observed_at,tx_hash,closure_evidence`，保留当前snapshot原值（特别是RPC_FIXED_BLOCK的真实块号），不冻结旧时间/旧代数。该槽外层原projection.observation保存真实started/finished/chain/block_before/block_after，receipt所在文件SHA把它与E摘要及结果一起绑定；seed沿原ChainRead/receipt与原seed审计记录绑定实际块/时间。E≤32KiB，不跨槽比较H(E)。没有额外网络读取、第三reconcile、全量明细侧车或通用凭证表。

#### R27.D3d 严格载体与旧新拒绝矩阵

| 载体 | 当前与本次唯一必要表示 | 精确差量 / 直接读写端 / 上限 |
|---|---|---|
| S3 / Q1 / 总v2 | 均保留原版本、键集和业务/摘要语义 | S3只承有限确认及来源，Q1继续原聚合Current；总v2的account/reconciliation/observation不加恢复optional字段。原native在`btc5m_reconcile.rs:697–698`先`project()`、再把`prepared.preparation()`原样附加；本次只允许把这两行组装提取为**同文件私有函数**并由原调用点调用（行为与输出字节不变，见D5），不改`project()`本身 |
| F3首读请求 | `kind="btc5m-startup-observation/3"` | 键恰为原F2五键`kind,intent_sha256,safety_facts_sha256,safety_facts,binding`加`recovery_input`=I；I≤32KiB，整帧≤65536，原public config≤131072。equity.bind_observation显式选择恢复形状→local_signer固定stdin能力→Rust RestartObservation::from_frame纯解码→ValidatedCurrentTakeover；原F1/F2形状不变 |
| P1恢复preparation | `schema_version="btc5m-unknown-recovery-preparation/1"` | 原Current preparation所有键加`schema_version,recovery_result,recovery_result_sha256`，无其它键。原公共键精确为`phase,approval_cash_checked,current_takeover_facts,current_takeover_facts_sha256`；OBSERVATION再加`intent_sha256,context_sha256,safety_facts_sha256`，FINAL再加`verified_evidence_sha256,public_config_sha256`；不混用两phase附加键。新增R为严格`schema_version,input_sha256,business_facts_sha256,current_takeover_facts_sha256,observation_evidence_sha256`，版本`btc5m-unknown-recovery-result/1`；五个值只有schema是文本版本，其余为H(I)/H(S)/H(Q1)/H(E)。recovery_result_sha256=H(R)。R≤4096，整个preparation≤65536且projection文件≤1MiB；生产者Current capture在完整核验后组装，Python verify_preparation消费；seed内部核同I/S/Q1而非只回显R |
| A4唯一FINAL批准 | `schema_version="btc5m-manual-restart/4"` | 键为原A3精确BASE_KEYS并CURRENT_NEW_KEYS的集合，加`recovery_input,recovery_input_sha256,recovery_facts_sha256`；I原值、H(I)、预期H(S)，保留原current_takeover_evidence及Q1SHA、verified_evidence_sha256。无R/E全文重复、无新资金字段。equity.materialize_final/validate_final→control.parameters/bind_controller→Rust run_parameters::check_percent_parameters、percent::parse_basis、Current bind/OpeningCash/seed；ApprovalWire原flatten risk接住新增三键后由percent严格版本分支验，不扩大通用未知键许可。公配总≤131072，缺任一恢复键/错sha拒绝 |
| attempt与历史 | 原create-once attempt记录内restart_preparation恢复分支新增`schema_version,recovery_input_sha256,recovery_facts_sha256,recovery_result_sha256` | schema_version同P1；首读文件SHA、intent/context/safety/Q1SHA、完整候选及旧guard/activation原绑定都保留，record≤65536。verified_evidence_sha256仍hash整个该record（不是R或projection）；首读文件SHA已覆盖首读R与独立观测。launcher._current_history_record按前驱A4显式解码并用A4内I重建F3，在历史T做纯结构/hash验证；只读取直接前驱已有记录，不重开其祖先事故来源、不要求下一轮携带祖先I |

`verify_preparation`必须先选择调用者所期待的F3/A4分支，再检P1/R精确键与版本、H(I)/H(R)/Q1/该槽context和外层原projection observation时限；首槽生成唯一A4后不重新物化。次槽真正冷核I/全部hash/S，要求H(I)、H(S)、H(Q1)等于A4及首读已验值；观测E和整文件SHA分别保存、不作跨槽全等。native `ValidatedCurrentTakeover`增加私有恢复绑定及预期事实sha，`facts/check_facts`在恢复分支检查H(S)后才返回原Q1；无恢复请求仍原行为，不给Q1增加optional键。seed冷读按A4重新核来源/输入/实际S/Q1/OpeningCash，任何失败不提交baseline。

严格兼容：旧native收F3必非零拒绝；旧Python收P1多键拒绝；新恢复consumer收旧聚合成功（即使exit0/Q1相同）拒绝；旧Rust收A4由版本/严格risk拒绝；新A4缺键/多键/错canonical/摘要/未知版本均拒绝，不能捕获失败改发F2或把A4去键改A3。无同形恢复时正常新轮、原人工/3、严格N/E、旧/2、legacy继续原显式版本/拒绝，不索事故材料。launcher中的`_restart_approval/prepare/_stopped_window/_reusable_exit_window/_current_history_record`和control.validate_live_start里所有现有/3识别，只在Current明确集合中加入/4；不统一放宽any version。直接后继若已是正常A3，只承前驱记录，不递归其A4祖先；前驱A4失败/证据不完整仍拒绝。

#### R27.D3e 最小性、能力边界与风险

工程缺口的闭合方式是I→原startup旧约束比较→私有HistoryRead已核记录→Current产生H(S)/H(E)/R→P1→首读record/A4→次读/各写门→seed重核，不是逐hash明细跨S3/Q1/A4/所有层复制。F3/P1/A4是原严格载体无法承载恢复保证的必要显式分支；I/S/E/R不是registry或运行服务。正常历史算法、资金、20%/K0/独立B/mode/duration不变，副作用时序见D4；超预算/旧费约束不足/非空removal缺证等均局部分支HOLD。

外部缺口另列：not-found、403/404、只expiry、空matches/挂单/余额不能给存在订单原FINAL；没有同账户/chain/hash/旧约束下的权威不再可成交及无晚到/经济义务事实来源及reader映射，依赖该分支的本事故B/生产仍Unknown/HOLD。地区403/历史实际出口、当次事故账户结论均NOT_ESTABLISHED；不规避、不实盘重试。离线零成交/全量终态正控只证明已支持事实条件的路径可达，不把本事故当这些正控，不清原Unknown或0.9983 USDT预占、不伪造旧FINAL。当前工程设计可送独立Gate，任何实现/业务PASS仍须真实执行，不由本节签收。

### R27.D4 B写前顺序与真实副作用

以下是现有时序及未来B接缝的约束，不是当前获准操作；本T2不进入运行。各写前必须消费同一已验I/H(S)/Q1、首/次读文件SHA及A4/attempt绑定，不能只消费人工safe或reader exit0。

| 边界/符号 | 已可能写入 | 此处失败后禁止的后续副作用 |
|---|---|---|
| `_main:2025–2070`锁/majority guard/activation/路径/候选/S3/保护及同形分类 | AccountLock本地锁元数据可有；本次launch-attempt尚无；输入S3本已存在，不算本次新attempt | reader0、运行attempt0、activation0、guard轮换0、dispatch0、签名/POST0；真实硬停不得为了求证延后 |
| `_prepare_startup_equity:1709–1721`首读 | 原输入takeover_ref目录可已写account-read-config及首读projection；尚无本次launch-attempt | 原拒绝则不materialize/落本次attempt，不activation/rotate/dispatch；不可称全阶段零文件写 |
| 首读合格→`materialize_final:1736`→路径检查→`:1757–1764` | FINAL先内存生成；随后mkdir及attempt-reserved、首读副本、FINAL config落盘并读回。故第二读失败时attempt已经存在 | 第二读/事实漂移拒绝：activation0、rotate0、dispatch0、签名/POST0；保留失败attempt，不删记录换身份重试 |
| 第二读`:1766–1786`、`launch/preflight`与`activate:2116–2135` | 可有两读及reconciliation证据；activate复核必须先于superseded/next-activation及原子发布 | 该写前拒绝：activation0、rotate0、dispatch0；一旦发布结果未知按原屏障停机，不自动回滚 |
| `rotate:2143–2151` | activation可已发布；原guard CAS尚未删，写前重核原件/批准/候选/账户机器闭合、锁及预期新activation | 此处拒绝rotate0/dispatch0；CAS未知或部分写不能报告全零或重试 |
| `dispatch:2153–2158` | activation可已发、旧guard可已CAS删除；同一锁尚未交接 | dispatch前复核拒绝则dispatch0，但此前写如实保留；复核通过才close锁交原controller |
| 原native seed及首次FINAL_SEND | dispatch可已1，attempt/激活/轮换可已有 | seed不合格时baseline不提交，新增RESERVE/签名/POST0；首发送门拒绝不重发Unknown。不得以seed后签名0推此前无写 |

当前`_recheck_manual_inputs:1672`已经比较原guard、冻结S3、candidate、activation和五原件快照；`args.recheck_manual`首读后/次读后/activate、`recheck_written`在rotate/dispatch前均已有。B新增的进程内已验绑定只在次槽完整verify后建立：冻结I/H(S)/Q1、首/次读真实文件SHA、唯一A4公配及attempt SHA、原候选/保护快照。activate前要求双槽已验且源/首读/次读/A4/record字节仍同冻结值；rotate与dispatch的recheck_written继续核同绑定并分别要求预期新activation/旧guard或已轮换结果。各门只重核既有文件/时效/锁/真实保护，不做第三账户读，不重hash后刷新基准自比。原F2/A3/Q1与新F3/A4/P1均沿原时限、金额1 atom、锁/CAS未知STOP及无自动重试。seed即使已dispatch也必须冷核I/S/Q1和OpeningCash，原发送门仍逐笔独立成立，不把恢复结果当发送许可。

### R27.D5 历史24路径归属、制品与G3（不授当前写权限）

本表是**V1.64/旧实施阶段精确24路径的历史归属记录，不是当前可恢复的allowlist**。原22路径＋已特准live_events测试＋必要recovery，共24既有源码/测试路径；新增源码文件0；A四文件子集与原闭包保留。下列“本次/允许/必要”均描述当时差量，不授当前写权限；V1.67当时的D5.4五源码和D5.1五制品现已落盘只读；当前本卡仅三文档，后续范围须按D6.5.6签收，不恢复此历史allowlist。SPEC R27.6是阅读候选，不要求全改；不把旧测试或字段载体隐式纳入。

| 精确BOT相对路径 | 分类 / 允许的最小变化 |
|---|---|
| `tools/predictfun/btc5m_live_events.py` | A必要生产delta：D2内部观测快照、一次合取及经济变更失效；B只增复用同stage的纯accepted约束提取与**旧拒绝帧的严格重建/唯一token恢复纯函数**（bytes→frame，无I/O，不写store），不动wire、store提交/ACK语义 |
| `tools/predictfun/tests/test_btc5m_r16_integrated.py` | A必要测试delta：原完整producer流经supervisor/store/read，RR27-01..07反控，非手写pair正控 |
| `src/bot/runtime/live_control/tests/r16_diagnostics.rs` | A必要test-only：真实channel/耐久ACK驱动的403与timeout完整流，原生产emitter/收尾不改 |
| `src/service/predict_fun/controlled.rs` | A仅cfg(test) SyntheticTransport新增FORBIDDEN公开形状；其余原synthetic，不改生产adapter/分类/发送 |
| `tools/predictfun/btc5m_launch.py` | B必要：保留既有分类/I/F3/P1/A4/各写前与显式/4直接后继；本次仅D5.1有限release选择/测量/同一manifest键及历史child argv的受信路径绑定，不改锁/CAS顺序、不加平台 |
| `tools/predictfun/btc5m_startup_equity.py` | B必要：I/P1/R/A4严格键与canonical、SHA/稳定事实比较、物化/validate/bind_controller；**旧拒绝重建后的canonical/字节账与D2谓词比较、旧producer摘要白名单比较**等纯提取放此，不扩大launcher |
| `tools/predictfun/btc5m_control.py` | B必要但极窄：原`parameters/validate_live_start`显式认A4，必要LIVE_PATHS直接身份及新正式live制品pin；同线条件变更，不新增控制流平台 |
| `tools/predictfun/local_signer.py` | B生产pin直接消费者：新reader固定RECONCILE_BINARY/RECONCILE_SHA256；原stdin限长/exit处理已通用，不改认证/网络或自动选择制品 |
| `src/config/run_parameters.rs` | B必要：check_percent_parameters显式/4并保留原资金/预算/时长校验，不能靠其它schema fallback |
| `src/service/predict_fun/account/manual_restart_1d6a/percent.rs` | B必要：A4风险精确键集与I/预期H(S)解析，原/2/3不变 |
| `src/service/predict_fun/account/manual_restart_1d6a/observation.rs` | B必要：from_frame增加F3恰六键与有界I，原F1/F2拒绝新键不变 |
| `src/service/predict_fun/account/manual_restart_1d6a/current_takeover.rs` | B必要：私有I/R/S/E定义与canonical、Current恢复绑定/预期H(S)校验、P1 capture；原S3/Q1严格键不变，pure leaf不读文件/网络 |
| `src/service/predict_fun/account/startup_history.rs` | B原主体/完整D/冷核/HistoryRead记录不重建；本次D3b.1在现有共用入口exact核F3绑定及恢复槽局部失败清理，保留成功发布及stage原消费者。wrapper真实source核不省，不接ChainRead、不加第二reader、不改共享history_execution |
| `src/service/predict_fun/account/runtime_claims.rs` | B原qualify传参保留；本次只补D3b.1恢复槽外层guard，覆盖join前至原stage后Ok/所有Err与取消。原join/stage/commit及错误优先级不挪，无恢复/已commit正常runtime不变 |
| `src/service/predict_fun/account/runtime_claims/current_takeover.rs` | B原source/qualify/qualify_business/capture复用；本次同文件私有恢复槽guard及来源门/business失败清理，晚失败无成功receipt。L2仍不覆盖来源门；正常无恢复行为不变，不改公共capture接口或源权威 |
| `tools/predictfun/tests/test_btc5m_reusable_restart.py` | B/C必要集成：原_main双读/各写门/seed/后继真实consumer，NativeBridge透传F3/A4/P1，无手写成功projection |
| `tools/predictfun/tests/test_btc5m_startup_equity.py` | B必要单测：跨语言canonical/严格旧新键/摘要/时间漂移与1atom/ref拒绝，原/2/3矩阵回归 |
| `src/service/predict_fun/account/manual_restart_1d6a/current_takeover/tests.rs` | B必要fixture/单测：D6.2 L1归档公开账户的test-only signer身份模型＋完整D逐hash raw transport；D6.3 L2多未决原始约束/响应，各槽冷读、原transport计数；不读真实key、不签名/POST，不改生产身份或允许文件外helper |
| `src/service/predict_fun/account/runtime_claims/current_takeover/tests.rs` | B必要单测：完整存在订单终态/冷读cache/部分缺证及not-found负控，资格/seed实际核H(S) |
| `src/config/run_parameters/tests.rs` | B必要：原参数消费者A4及旧版本拒绝/预算/K0/期限回归 |
| `src/bot/runtime/live_control/tests/startup_history/startup_equity/current_takeover.rs` | B必要test-only：原n25_entry_native_probe observe/verify/seed扩恢复case、计量，不更换生产Current/OpeningCash |
| `src/bin/btc5m_reconcile.rs` | **允许的最小生产delta（仅结构化，输出字节不变）：**把`:697–698`的"`project()`后原样附加`prepared.preparation()`"提取为同文件私有`fn attach_restart_preparation(projection: Value, preparation: Option<Value>) -> Value`，`run()`原调用点改为`attach_restart_preparation(projection, prepared.map(|p| p.preparation().clone()))`；不新增projection层/公共接口/默认reader，不改`project()`。现有`cfg(test)`模块新增：①直接调用该生产函数断言"原样附加、其余键不变、`None`不建键"；②严格P1帧键集/大小/拒绝。测试**不得**复制attach逻辑、重写一行attach、或用bridge造shape冒充原路径 |
| `tools/predictfun/tests/test_btc5m_live_events.py` | 已特准的第23路径：仅原A观测对/拒绝/兼容断言，不借本次扩大旧测试或fixture范围 |
| `tools/predictfun/btc5m_pre_send_exit_recovery.py` | 本次唯一新增的第24路径：仅D5.1原有限release选择及`qualify_reusable_pre_send/_reusable_bound`重复绑定接缝；旧legacy `qualify/_qualify_bound`事故固定证明及E因果不改，无任意路径/未知release/自报成功 |

**只读候选输入/复用：** `src/bot/runtime/live_control.rs`、`src/bot/runtime/live_events.rs`、`src/bot/runtime/live/order_wait.rs`、`src/bot/runtime/live_control/tests.rs`、`src/service/predict_fun/fills/history_execution.rs`、`src/service/venue.rs`、`src/service/predict_fun/account/manual_restart_1d6a.rs`、`src/config/controlled_live.rs`、`src/config/startup_observation.rs`、`src/bot/runtime/live.rs`、`src/service/predict_fun/account/startup_history_tests.rs`、`src/service/predict_fun/account/manual_restart_1d6a/current_takeover/capacity_tests.rs`及未在上表单列的旧测试/脚本/配置。原fields/公开trait/默认reader及经济终态不扩张；若发现上表外确切必要改动，先回报最小闭包差异，不静默扩权。

**G3：** 本卡定向`wc -l`实测launcher=2285、control=2391、controlled=1184、startup_history=922、runtime_claims=1159、pure Current=940、runtime Current=253、runtime Current tests=783、recovery Python=531；旧2211/865/188/102是修前设计定位，不当当前值。launcher职责仍参数/路径、材料、双读物化、生命周期锁交接；增长只为D3/D4原链接线，纯比较放已列原equity/live_events。launcher≤2400且独立Review核职责、增长行与反例；若估计触及2401，停止扩张并回Principal给出材料读取/准备与发布生命周期的具体拆分、原序迁移及逐写回归，经独立Gate再实施，不删断言压行。control仅同线显式版本/pin及必要source manifest列项，≤2400；只剩9行空间，不能在其内堆新validator，超过同样先取拆分Design/Gate。controlled的403分支只在原test-only method内最小增加，若跨1200须独立Review核其职责/增长；非test runtime_claims本次只加恢复外层guard及保留原传参，过1200同样受控。纯数据及历史核验仍各在现有owner，不以拆层为名新增文件。

**制品直接闭包：** A不改生产Rust输入，独立A候选可复用原正式普通ELF及reader pin；test-only需重建实际lib test binary，与普通ELF分记。完整B的run_parameters/percent/observation/Current/startup_history/runtime_claims均是同Cargo库非test输入，实际影响`btc5m-reconcile-account`与普通`polymarket-toolkits`共享live ELF，故完整B必须同最终源码构建两制品并独验，不能沿用旧正式live字节。直接消费者为`local_signer.RECONCILE_BINARY/RECONCILE_SHA256`、`control.LIVE_BINARY/LIVE_BINARY_SHA256/LIVE_PATHS/public_identity`、原candidate_digest/launcher公配及attempt/A4候选绑定；原LIVE_PATHS已有多数直接源，新增缺失的runtime Current与实际受影响test路径，不改身份规则。精确版本/路径/实际SHA须由最终制品确定，不在Design发明pin。原阶段使用recovery-v2；当前未来制品仅规划D5.1固定recovery-v3 create-once布局（v2/v1、旧报告/原ELF只读不覆盖），交主控核准最终候选/制品清单；这是交付制品不是新增源码层。本卡不构建、不写pin/制品；未来不得仅更新pin冒充独验，也不得更换reader却保留旧pin。`src/bin`仅上述结构化提取（同一表达式、同字节输出），`project()`无改；reader重建的原因是其库闭包变化而非预设投影升级。

#### R27.D5.2 历史：resumed11后两份既有测试的阶段专属前提修正（2026-12-10）

Pascal对主控所提最小测试范围明确回复“同意”。此为新测试修复阶段，不扩写前一阶段D5/RFC R27.4a/SPEC R27.4a的24路径主表；仅以本节**精确2路径、无第3路径**取代这两份旧测试在前一阶段“未列即只读”的限制，其他未列测试仍只读。业务字段、状态、风险、release与验收语义均不变，RFC/SPEC无需重开；原Gate不外推为本轮测试已通过。

| 精确BOT相对路径 | 只允许的前提差量；原断言不减 |
|---|---|
| `tools/predictfun/tests/test_btc5m_launch.py` | calendar/default的受控时钟与fixture armed_at保持合法先后；run018只用公开、无认证的最小fixture前提使原业务/拒绝分支可达。禁止读取可能含认证的历史controller_argv、伪造历史账户终态或mock整条成功链；缺安全材料则保留未完成 |
| `tools/predictfun/tests/test_btc5m_control.py` | 原临时evidence_root与canonical live_paths的隔离fixture前提对齐；旧R3/release身份仍锁原合法release语义，保留精确相等与原负控，不以当前v2、动态自等或放宽生产身份门求绿 |

仅此test-only修复，不改生产逻辑、pin、Rust/Cargo输入或普通ELF；原24路径作为resumed11候选输入保留，额外生产缺陷须回报而非顺手修。两文件修前分别2177/2621行；控制器测试已处G3架构例外区，本轮不增加职责/功能、不重构或新增测试框架，不删断言挤行；需要实质功能扩展则停止并另报设计。旧release正控缺原材料、完整runtime晚stage/取消及None取消、manual未取得完整native终态、敏感legacy必需NOT_RUN各自保留，不被这两份fixture修正消除。敏感loader继续FROZEN_NOT_RUN，禁止再读/hash/扫描/导入/挂载/转换或假替代。

2026-12-10 06:40 CST主控实测：既有03:30自动提交已推进ROOT至`6fda516e2b8fa5d0e3b4574276d4c7efc646346a`、BOT至`b3d4c66c9ba9d16451ec84a85278f96f5e634bee`；三文档修前及resumed11报告/manifest/coverage SHA保持原交付值。旧HEAD与manifest不改写；新候选记录实际HEAD和输入，不能把Git提交推进误作重新构建或独验。原t_c28bdd07承载修复，t_633f0946继续等待；保留旧FAIL/NOT_RUN，分批原生结果按完整参数nodeid及最终候选适用性记账，不称一次全绿。账户及生产HOLD不变。

#### R27.D5.3 历史：resumed12后单份Rust运行时测试补测（2026-12-10）

Pascal在确认表单明确选择“批准这一份 Rust 测试文件的最小补测”（submitted/answered）。本阶段只开放BOT相对路径 `src/service/predict_fun/account/runtime_claims/current_takeover/tests.rs`，修前SHA256=`3a763221591143656a835d2f7df92743efe69b771f243955abc0b6963d875ed1`、887行；**精确1路径，无第2路径**。此前D5.2两份Python测试已落盘结果保留，本阶段恢复为只读；D5.2“精确2路径、其它测试只读”仅对本阶段这一Rust测试叶的禁改限制被取代，不叠成三文件写入范围。D5原24路径仍仅为历史实现归属，不重新授权生产修改。

唯一delta是补齐原D3b.1/D6.4 RR27-11的完整 `read_runtime_account_observation` 链晚stage真实拒绝、可控raw transport等待点取消，以及正常None/committed和scope隔离对照；复用本文件已有fixture、真实history/Current/capture和生产guard，不mock资格成功、不手填receipt/P1或末尾主动清状态。原 `rr27_recovery_late_failures_and_cancellation_clear_only_owned_scope` 组件结果保留且不冒充完整runtime。保留已有测试、参数与业务/负控断言，不新增源码/测试文件或框架；仅此测试叶内可增最小helper/用例。如不改生产或其它文件便无法形成真正完整链，停止该分支并给出精确接缝，不擅自扩大范围。

本历史阶段生产逻辑、Cargo.toml/Cargo.lock、其它Rust源、pin、普通ELF/.d/manifest及两份Python测试只读；只允许本人scratch的 `--locked --offline` test构建与禁网canonical overlay执行，记录真实selector、命中数、argv/cwd/native exit和完整结果。该测试叶不在现存两份普通v2 depfile内（主控定向检索未命中）；当时发现普通输入影响即STOP的限制由新D5.4对已知`runtime_claims.rs`差量及D5.1固定v3闭包精确取代，不能与新阶段并列作为相反指令。v2不覆盖和禁止自行分配版本仍有效；test binary身份变化另记，不赋给普通制品。

本阶段沿原t_c28bdd07续接、原t_633f0946独立验收仍等待，不重建图；只补这一项不要求worker反复探索其余冻结分支。resumed12的calendar/控制器前提和269 manual完整native终态已闭合，不为日志整理重跑。严格旧R3正控、run018无认证完整声明、敏感loader及精确legacy必需NOT_RUN、当前身份下旧A4/公配/attempt适用性仍开放；本次授权不豁免它们，所有必需项未齐仍不得complete/释放最终独验。敏感loader唯一FROZEN_NOT_RUN，旧被拒动作仍NOT_EXECUTED/OMITTED，不重放。旧Gate只覆盖V1.64，不冒签本阶段；RFC V1.55/SPEC V1.56字段/终态/风险/验收语义不变，不重开三文档链。账户NOT_ESTABLISHED、生产NOT_AUTHORIZED/HOLD不变。

#### R27.D5.4 历史实施阶段：单次cfg(test)hook与身份最小闭包（2026-12-10）

**A–E适用/授权。** t_ad10b739仅同步三份文档，不写代码/测试/pin/ELF/`.d`/manifest或旧报告，不构建、不跑测试；comment4888内Pascal已知情批准的delta仅接缝和相应身份闭包。未来须fresh独立静态Gate及主控签收后沿原t_c28bdd07续接，原t_633f0946最终独验不替换/不提前释放；旧t_48e8d374/run4513只覆盖V1.64。本节精确替代D5旧24路径、D5.2两测试及D5.3单叶作为当前写权限的指令，不累加，历史成果/断言/失败保留。

**A / 接缝事实与私有接口。** 开工源码`runtime_claims.rs`1161行、SHA=`8a49ec5e3105a0da6b8734502ede43aaeafe8a2697073a4a5b1719504c92228c`；同叶tests 1070行、SHA=`5fbe97117cb06bcb550abf13d506866bac1078c2e064e5e6da3ef5f7c922f10d`。Current `qualify_business`在`current_takeover.rs:253–256`同步写RECEIPT并解除内层guard；runtime `:937–940`先真实qualify再settlement，无settlements时实际`runtime_claims/startup_settlement.rs:543–561`直接返回，原`:967–968`stage前无可控raw await。只在该`closed.is_none()`分支的原stage调用紧前增加一条`current_takeover::tests::before_history_stage(self).await;`，其独立前一行属性固定`#[cfg(test)]`（精确两物理行）；原stage表达式及Err、guard disarm、外层错误映射/清pending/后续commit均逐字保留，不搬join/qualify/settlement或原stage。

私有接口契约（以下是伪代码/调用顺序，不是可执行stub）：`before_history_stage(&PredictFunTrader)`为test-only async、返回unit、可见性仅account内部；实现和注册全部放既有tests.rs。同叶`tokio::task_local`槽持`RefCell<Option<StageHook>>`，StageHook仅一次同步`FnOnce(&PredictFunTrader) + Send`动作及可选oneshot等待receiver，维持原future所需Send边界；测试通过task-local scope包住原capture/read，取消例在原capture内部poll并drop read，再从仍有效的原RECEIPT槽核清理，capture随后返回不产P1；不spawn竞争线程、不建全局registry或环境开关。hook先`try_with + take`取出Option；不存在/已消费即返回，取出后立刻结束RefCell借用；动作检查真实RECEIPT/proof并发送reached，动作返回后若有receiver才await，恢复后直接走原stage。hook不返回Result、不代造Err/receipt/P1/history，不跨await持任何锁或RefCell借用；receiver关闭也不伪造stage错误。scope退出/取消自然销毁本槽，下一调用不继承；同task第二次读也因take不能复用。具体实测尚未运行。

**A / 原stage真实拒绝可达（无第6源码路径）。** 原stage_history唯一Err入口为`startup_history.rs:289`的`check_history_scope()`，`:206–217`消费scope/conflict；只改declared/approval或snapshot.complete并不会在这里制造Err，不能把这些“漂移”当有效反控。`StartupHistory`私有scope/pending/committed/conflict不能由兄弟test模块直接写，禁止加字段setter或unsafe穿透。采用同叶测试内最小**opaque状态移交**：先用真实完整恢复runtime成功预热pending但不commit；第二次原完整runtime到hook时确认RECEIPT非空及同scope真实proof/声明generation。准备一个独立synthetic peer trader（不同公开account identity，仅测试模型、不读真实key）；在hook同步动作内以两次`std::mem::swap`把owner的整个`StartupHistory`临时移给peer，调用原`peer.check_history_scope()`使原owner状态因peer身份不符真实锁存conflict，再交换原状态回owner；两个交换之间无await/无并发/无测试断言或`?`提前退出，保存结果后回到owner再断言。不复制/合成私有字段，不改owner账户/run/window/deployment，不换最终scope，不清pending/proven、不调用stage或discard；peer仅暂借opaque状态，原锁存conflict随原状态回owner，peer恢复原状态。`PredictFunTrader`为上层模块owner、test后代可访问startup_history锁和既有`check_history_scope`，移动整个值不需访问`StartupHistory`私有字段；无源码扩权。

随后hook正常返回，**原runtime实际stage**的原`check_history_scope`消费conflict并拒绝`STARTUP_HISTORY_CONFLICT`（外层仍按原错误映射）；原恢复guard看到原scope一致且未commit，真实`discard_recovery_history`清proof/pending/RECEIPT但保留conflict硬停。capture须无P1，bound_orders不增、无baseline；不在测试尾清状态。不能用commit失败单独证明pending已清：conflict本身也会拒commit，故还需下面**无冲突取消**用例的前次pending复用反控，避免假证明。

**A / receipt后取消与成功对照。** 独立用例先真实完整runtime成功stage、保存snapshot不commit；第二次read在hook内核真实RECEIPT/proof并发reached，只等待尚未release的oneshot（不加冲突/不切scope）。测试同task poll完整future得到Pending、确认reached和原始读取计数后drop read；原guard清proof/RECEIPT，capture不产P1，原snapshot再`commit_history`必须因`STARTUP_AUDIT`而拒，证明真实旧pending被清而非预置None或冲突遮挡。对照中release receiver让原stage实际成功，capture取得真实P1，再用原snapshot commit证明hook未替代/阻断stage；还核第二次hook不重复消费。所有等待在test-only，生产non-test不增加await。resumed13原三项取消/None/committed/other-scope测试保持原字节和断言，不以新测试重命名顶替；其它scope/committed保护按原用例与最终候选适用性核验。

**B/D / 当前未来源码矩阵：精确5既有路径，无第6路径。** 下表不是本卡代码授权；两Rust加三个Python owner，无新增源码文件。D5旧表/旧测试阶段只读，若下面不足就停相关分支并报具体符号/路径，不借旧24路径扩权。

| 精确BOT相对路径 | 未来唯一最小差量 / 只读边界 |
|---|---|
| `src/service/predict_fun/account/runtime_claims.rs` | 仅原closed-none stage前的一条cfg(test)调用；non-test业务/错误/清理/顺序零差量 |
| `src/service/predict_fun/account/runtime_claims/current_takeover/tests.rs` | 仅上述task-local单次hook与stage拒绝/receipt后取消/放行对照及必要最小helper；旧1070行全部既有测试/断言不改 |
| `tools/predictfun/btc5m_control.py` | 仅LIVE_BINARY/LIVE_BINARY_SHA256改指实测v3；LIVE_PATHS常量仅补既有清单缺失的runtime Current及本测试叶两精确路径，不改public_identity/身份算法/validator |
| `tools/predictfun/local_signer.py` | 仅RECONCILE_BINARY/RECONCILE_SHA256实测v3双常量，不改stdin/认证/网络/启动代码 |
| `tools/predictfun/btc5m_pre_send_exit_recovery.py` | 仅REUSABLE_RELEASES与_REUSABLE_RELEASE_PATHS同键追加实测v3 live→manifest SHA/固定路径；旧两项保留，不改selector/qualifier/因果/业务算法 |

**D / 为什么没有launcher及其它写路径。** 当前control `:55–57`/local_signer `:29–31`为直接双pin；control `LIVE_PATHS:58–122`已列runtime_claims、launcher、recovery和local_signer，未列`src/service/predict_fun/account/runtime_claims/current_takeover.rs`及`src/service/predict_fun/account/runtime_claims/current_takeover/tests.rs`，仅把这两精确常量项补入，原public_identity `:634–672`算法不变。recovery `:355–367`原两有限表已有旧release和v2；launcher `:1025–1058`已调同`_release_selector`、核manifest、取认证历史binary path写argv[0]并传同files到纯qualifier，故无需再改launcher/其它Python源码或Python测试；仅以最终身份运行受影响原消费者。实际源码与契约不符或需其它path时STOP。Cargo.toml/Cargo.lock/依赖、Current生产owner/startup_history等其它Rust、D5.2两Python测试均只读。

**B/C / 非test零行为变化≠普通输入身份不变。** 未来对runtime_claims修前副本作限定差量，机械移除唯一新增cfg(test)属性/调用两行后全文件bytes须精确等于修前SHA；test叶全部新内容由已有cfg(test)模块包围，无生产imports/helper/config。独立审查核原调用图、错误优先级和Drop生存期不变；再同最终源码真实`--locked --offline`构建两个普通目标/保存真实`.d`并逐输入raw SHA，test binary另记。即使普通ELF字节偶然相同也不能认证旧manifest的新输入；不要求ELF新旧SHA必异，若有限表同binary键会冲突不同manifest则STOP报告，不能覆盖旧登记/自增版本/删depfile或构造hash固定点。这里是静态证明方法，不是本卡已编译/动态通过。

**E / 已有与待补、门禁和G3。** resumed13报告382–419行：完整同叶selector（排除需专用harness的`rr27_l2_python_consumers_probe`）19 passed/native0，含3新取消/None/committed/scope及16旧同叶；桥接本轮NOT_EXECUTED，receipt后stage拒绝/取消NOT_COVERED。resumed12 calendar/控制器前提和manual269/native0保留，不重做；本轮不改旧报告或把这些自测升级独验。新测试后同叶完整selector需--list核真实命中、实际argv/cwd/native exit及原断言，桥接在原专用harness单列；普通C及受影响RR26见D6.4。控制器当前2391行，只加常量行且不扩职责；runtime1161/tests1070是修前计数，未来测最终行数，超1200按G3受控扩张/独立Review，触2401须先报具体拆分/范围，不压行削断言。原24路径G3计数只属历史，非当前测量。

#### R27.D5.5 历史已落盘：既有只读身份测试的两处冻结HEAD前提修正（2026-12-10）

**授权及唯一写范围。** Pascal在主控表单明确选择“批准这两处测试常量修正，按最小范围续接原卡”，见原Implement comment4896。本阶段仅开放BOT相对 `tools/predictfun/tests/test_btc5m_startup_equity.py`，修前SHA256=`13a60ecfb02b22ee4ec1fcd1eb42b180f88b10d31c57e2e04b17f23561ee157f`；仅改 `test_r25_actual_public_identity_and_ordinary_binaries` 原1104–1105两处字符串：ROOT `0be0ff62b303b5b7884e0d10139cc0d1fb379b3d` → `6fda516e2b8fa5d0e3b4574276d4c7efc646346a`，BOT `1dc3383c48d718dceb300f433abd8fea7c321970` → `b3d4c66c9ba9d16451ec84a85278f96f5e634bee`。保留两条严格相等、全部其它测试/参数/业务与负控断言；禁止改成动态自等、删断言、expected放宽、skip或另增源码路径。若当前HEAD再次推进或修前bytes不符，停相关分支报告，不更新Git或擅自追随新HEAD。

这是D5.4实施后**另一个test-only维护阶段**，精确1路径、无第2路径；取代D5.4“无第6路径”对本测试文件的禁改限制，不把历史五源码/24路径/D5.2两测试/D5.3单叶累加为当前权限。D5.4五源码、launcher、其它测试、Cargo/依赖及全部普通制品/manifest/pin均只读；已有v3五目标只读保留，不重建、不覆盖、不自增v4。主控已核本测试不在最终 `candidate_identity.files` 或两v3 `depfile_inputs`，此两常量维护不改变普通制品身份。RFC V1.56 / SPEC V1.57 R27.4b五源码/五制品合同保留为hook/v3阶段归属，公共业务、风控、身份算法及验收条件不变；不为该测试前提维护重开RFC/SPEC或新任务图。

**事实、定向验证与停止条件。** run4519/resumed14已交付单次hook、真实stage拒绝/receipt后取消测试和固定v3身份闭包；开发者同叶21/native0、2项RED→GREEN及最终687PASS/2FAIL/117ERROR（806个nodeid、分批非全绿）仅是自测。原native权益结果首失败于上述ROOT旧HEAD等式，BOT旧等式因前者早停未执行，不把它冒称第二个已RED。先collect精确nodeid、保留原RED证据，替换两常量后在已验证禁网canonical overlay、private HOME/TMP、最小公开只读挂载中执行原完整 `tools/predictfun/tests/test_btc5m_startup_equity.py::test_r25_actual_public_identity_and_ordinary_binaries`；记录真实argv/cwd/时间时区/native exit/完整结果与最终测试SHA，并反向替换两新字面量后机械核原文件SHA全等。若后续其它原断言失败，保留真实失败并报告具体符号，不在本阶段扩大源码、改公配/候选/身份/认证前提求绿。证据用resumed15新文件，旧原件只读，原report仅追加。

**不豁免其它缺口。** 原pre-send 117ERROR/1FAIL的 `BTC5M_TEST_PROJECT_ROOT` 缺失属于runner前提，旧fixture随即会读取INTAKE源码表及复制历史材料；本次不授权以补环境变量为由扩大公开挂载、更不授权读/hash/导入/转换/替代敏感loader。A4前驱E资格及7负控自测已落盘，但直接后继probe仍有 `RESTART_APPROVAL_DRIFT`；旧R3严格正控、run018四参数无认证完整声明、loader唯一FROZEN_NOT_RUN与必需legacy NOT_RUN、当前身份下历史manual/公配/attempt适用性及最终独验均保留。不得把本测试通过升级成全候选通过；原t_c28bdd07续接，原t_633f0946仍todo/parent门控；全部必需未齐则保存增量后INCOMPLETE_NOT_FOR_RELEASE并block，不complete或提前释放独验。not-found/403/真实账户及另次启动批准独立未闭，生产HOLD不变。

#### R27.D5.1 历史已交付：有限release、固定recovery-v3布局与重复消费者闭包

**范围裁定。** 原`test_rr26_early_exit_and_0942:466–478`当前ordinary ELF产E再消费同E及旧固定release拒绝是历史根因，原接线已在当前源码（D5.4定位）。本阶段只按D5.4三个Python owner同步双pin/有限表/必要身份常量，不重做launcher接线或扩大业务算法；recovery原`qualify/_qualify_bound`固定事故证明、严格旧身份及R26唯一E因果不改，无新公共API、CLI/模式/registry。

**固定布局（路径均相对PROJECT_ROOT，精确五路径；仅为这次已知raw输入差量预先选定recovery-v3，不是自动版本分配权，fresh静态Gate及主控签收后的未来构建才写；本卡不创建、不填假SHA）：**

| create-once目标 | 唯一内容 / 校验 |
|---|---|
| `data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/artifacts/recovery-v3/btc5m_reconcile` | 同最终源码字节`--locked --offline`构建的普通reader ELF；mode=0500，实际raw SHA待构建，不是lib-test/probe |
| `data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/artifacts/recovery-v3/polymarket-toolkits` | 同最终源码/构建条件的普通live ELF；mode=0500，实际raw SHA待构建 |
| `data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/artifacts/recovery-v3/btc5m_reconcile.d` | 该次reader实际构建depfile原字节，不手写依赖清单 |
| `data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/artifacts/recovery-v3/polymarket-toolkits.d` | 该次普通live实际构建depfile原字节 |
| `data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/artifacts-recovery-v3.json` | 固定manifest，沿旧两项布局，顶层仅`btc5m_reconcile,polymarket-toolkits`；各项仅`path,sha256,depfile_inputs`，path为上列对应ELF的规范绝对路径，sha256为该ELF实测raw SHA，depfile_inputs为真实`.d`导出全部项目内相对输入及Cargo.toml/Cargo.lock的实测raw SHA |

manifest沿原严格JSON/≤131072、每份depfile输入1..128/总source bytes≤4194304及ELF≤268435456限制；每项路径/摘要都须实测，不填“待定”字符串冒充机器有效manifest，不复制旧depfile/截掉输入。四制品/manifest均原create-once/owner-stat/nlink=1/无symlink/不覆盖；目录已存在不等于允许覆盖目标。旧`evidence/artifacts/recovery-v2/`与`recovery-v1/`、两旧`.d`/旧manifest/归档/失败证据只读不覆盖；D5.3发现已知runtime_claims输入变化即STOP及原v2唯一身份约束只由本次固定v3规划精确替代，不保留冲突禁令。若精确v3任一目标已有或之后候选变化需另次发布，STOP回报，不覆盖、不自增v4。五目标create-once若部分失败保留真实状态并STOP，不重试覆盖。本表仅交付制品范围，不扩大D5.4五源码路径，不授权本卡构建/发布或升级依赖。

**有限表与选择。** 保留`REUSABLE_RELEASE`旧路径别名与`REUSABLE_RELEASES`旧binary→manifest raw SHA登记：`660e28a8d3ad83d6dbc60092f96fdf931ad05921f6a4e4a283a736dd936455db`→`d37bcc7890cf362becd47b45bf11685ce802a3afce96e77a9515b6d0e963ef5d`，其路径仍`data/reports/2026-12-08-btc5m-reusable-restart/evidence/artifacts.json`。现有私有固定路径映射`_REUSABLE_RELEASE_PATHS`与`REUSABLE_RELEASES`保留该最早旧项及既有v2项（live SHA=`c0dcd935faebcbd14c6ac6297a577faef448184eeacd31f26707c687f0156cf0`，manifest raw SHA=`2feaf3a010ac7efd324af757e65833cd0d2b3729e2843c2d84e307e14352d05c`，固定旧路径=`data/reports/2026-12-09-btc5m-r27-offline-candidate/evidence/artifacts-recovery-v2.json`），仅追加最终v3普通live实测SHA→本表manifest路径/实测raw SHA。两映射键集须相等、冲突即拒绝；不登记当前中间recovery-v1以凑测试、不从S3/operator/CLI/environment或manifest自身获取信任根。既有模块内私有selector `_release_selector(binary_sha)`只按该有限键返回`(relative_path,expected_raw_sha)`，缺失/错型/未知均原HISTORY_REQUIRES_TAKEOVER，无fallback；launcher读取与纯qualifier各自行使选择，不接受调用方成功标志。

| 原链边界 | 既有接线保留 / 当前只验证身份适用性，不重开算法修改 |
|---|---|
| 普通ELF→原controller producer/collector | 最终`control.LIVE_BINARY/LIVE_BINARY_SHA256`指v3，原真实`live_child_arguments`与child-exit-evidence/1由同候选实际产生；旧stdout/stderr/exit与唯一E调用顺序条件不变。不能手造成功E或用lib-test/probe顶普通制品 |
| launcher `_reusable_exit_window` | 从前驱started binary SHA选有限项，再读该固定manifest并核raw SHA；files以**所选manifest实际相对路径**为键。只测量所选已认证manifest固定ELF路径，不能拿当前control pin替代旧release路径，也不能用未认证manifest路径打开任意文件。全部原path/stat/owner/nlink/mode0500/rawSHA、depfile与Cargo逐项测量及producer_sources核验保留 |
| 历史child argv重复绑定 | 原dispatcher/controller参数等式保持。原`control.live_child_arguments`以当前pin构造的argv用于历史核验时，只能在launcher历史资格分支把可执行文件项绑定到**同一有限release已认证ELF路径**，其它元素/规范context路径仍逐项exact；当前真实dispatch的control pin/argv生成不改。该窄变换不是接纳调用方任意argv/路径，也不读取真实认证argv材料 |
| recovery `qualify_reusable_pre_send`→`_reusable_bound:418–437` | 同started digest重新选同manifest键/路径/raw SHA；独立重核manifest ELF path、identity binary SHA、artifacts二进制/path/mode、depfile输入/源总量、`REUSABLE_CAUSAL_SOURCES`两原因果源码与identity/Cargo，以及恰control/recovery两producer摘要。原退出回执/attempt/activation/新鲜度/完整argv/stdio/零事件均保留，不因launcher已验而删重复谓词。当前`:472–477`已显式识别既有A3/A4并调用`equity.validate_final(public)`，沿既有历史时刻绑定和原严格分支核全部A4键/I/摘要；这是待最终身份回归的既有接线，不是当前须再改的算法，也不只加版本集合后跳键；原approval run/window/attempt/candidate/public-config/verified_evidence等式保留，恢复A4记录与F3/P1仍由原`_current_history_record`重复核。A2/未知/错型/混去A4键不得进入该Current历史分支，旧legacy qualifier不改 |
| 下游N及直接后继 | 资格source_sha256包含所选manifest键及实际raw bytes，绑定原attempt/public-config/candidate；原E→N→正常后继按R26严格消费者再验。没有改变N/E的业务意义，也不给0942补E或绕开A4/Q1/保护/写前门 |

**旧兼容的精确含义。** 原有限旧项不删、不改其manifest/SHA/因果及producer谓词；具有原匹配材料、真实源/制品测量及原身份前提的旧正例仍可由同selector/qualifier识别。当前安装源或producer已变化的旧例、缺旧材料的0942仍必须拒绝，不能为“兼容”改用started自报hash、造旧源码快照、跳source读或复制/搬运历史。旧合法正控及源漂移拒绝均须独验；这不是承诺任意旧run在任意新安装上无条件成功。新v3原controller产E及同E消费正控必须真实跑通，不能只证明未知release拒绝。

**无环冻结与C闭包顺序。** 先冻结全部Rust生产delta/真实构建输入及Cargo锁，同一最终源码构建普通reader/live，保存两`.d`并实测两ELF；再create-once生成仅绑定这两制品/实际depfile的manifest，取得其raw SHA。然后在已准原Python文件同步双pin及有限release登记，冻结`control/recovery/local_signer/launcher`等实际source identity；manifest不内嵌包含自身pin的Python producer摘要，避免manifest↔recovery登记自引用。Python producer摘要由最终started.candidate_identity.files及launcher实际测量原等式绑定；若Python实际进入某构建depfile则必须先回报该真实环/依赖，不假称无环或忽略输入。最后按原`public_identity/candidate_digest`生成候选/公配/attempt/A4，重核双pin/source/public-config/verified_evidence/首次与次槽/seed同候选；原LIVE_PATHS已有recovery的身份列项不得移除，仅D5.4明确的control原LIVE_PATHS两缺项补齐且守G3，其余不改。新release登记不改变其它schema或批准语义，不用修改无关历史测试求绿。最终独立Validate前对实际文件重算身份；改任一非test构建输入则两制品及其manifest/最终候选不再有效，不把resumed10旧普通ELF或lib-test SHA授给新候选。

原selector/guard已在既有owner中，本阶段不再增加或改其算法；control只替换既有pin/path及必要identity列项，不放新validator；不预期触2401，不以估计当实测。若launcher或control候选实测触及2401，停止：提出launcher材料准备/历史资格测量与原发布生命周期分离的精确提取清单、迁移顺序和原_main逐写门/真实child argv回归；若control也触及则单列其纯identity职责边界。新文件路径/allowlist差异必须交主控确认并独立Gate，不能在D5.4当前五源码路径外自行拆文件、压行/削断言或自称豁免。

### R27.D6 RR27逐项测试设计（本卡动态NOT_RUN，历史开发自测按候选适用性复用）

所有测试都只能在未来获准Implement/独立Validate离线执行；本T2不运行cargo/pytest/lib binary/launcher。现有完整selector前缀为`bot::runtime::live_control::r16_diagnostics::`；原timeout selector尾为`a_post_failure_is_unknown_not_a_retryable_local_candidate_refusal`。未来新增403 probe置同模块，完整selector须由最终test binary `--list`核实，不能用零匹配exit0当PASS。

**A夹具与替换边界：** 复用`candidate_tests::sending_fixture_with_trace`、controlled synthetic trader、FixtureClock及原Broker/adapter/permit/emitter；原`ack_next`仅留原native诊断单测，完整supervisor正控不用它预先伪ACK。test-only probe在r16_diagnostics内从`broker.state.lock().live.controlled...channel`取原channel，调用原`channel::watch_control_channel(channel, broker.clone())`独占stdin，由supervisor真实耐久ACK驱动原permit；仅合成REST/RPC/签名外设（断言真实网络/真实账户0）。timeout和403分别独立运行，不合并多run流；原broker有界停止/尾查/FINAL应实际执行，完整新流保留，不拼改正控帧。Python沿`test_btc5m_r16_integrated.py::metadata`建立匹配公开夹具，控制进程/pipe使用隔离test child，经`control.supervise`真实stdin ACK/store observer；输出原frame到store、fsync/readback、finish_live_evidence、read_live_run全部实际执行。可复用同Python文件`_R22_PIPE_CHILD`对完整新原流的耐久ACK重放作额外反控，但不能代替原native stdin联接正控；不允许把第二UNKNOWN再ACK；须由耐久PREPARED ACK才继续原发送门。生产Mongo/账户锁/输出目录只在scratch/temp fixture替换，不mock关系层/append/reader/原producer。现有`test_native_adapter_rejection_details_are_strict_valid_projections`只validate，不满足此要求，必须升级。

**B分层与替换边界（2026-12-09 Pascal重锚授权）。** L1保留232827固定归档**一个**未决hash的原_main完整入口；L2测试多个未决的实际判定/集合/摘要消费者，但不经过真实历史来源入口。明确撤除旧“同一232827归档产多个未决并全入口正控”的要求，**不是等价覆盖**，也不推出producer永不可能产生多个。`rr26_manual_environment/run_successor/NativeBridge`只是复用技术接缝，不能直接拿其会改ended/清events/重建N的`manual_environment/bootstrap_normal`制作本事故。native原selector=`bot::runtime::live_control::startup_history::startup_equity::current_takeover::n25_entry_native_probe`，未来同probe增test-only恢复case；真实源码存在不等于本轮执行，以下全为NOT_RUN。

#### R27.D6.1 L1 根、代际输入与有限确认的原构造（历史；故障根现只作入口拒绝/组件输入）

**隔离根及文件布局。** 沿R26.D8禁网/clearenv的canonical overlay：宿主真实ROOT/BOT只读，公开reports/activation/locks是各case独立scratch overlay，native编译期PROJECT_ROOT看到同一绝对路径；不只改Python ROOT而让Rust读宿主。Python `launch.ROOT`、`control.ROOT`及guard路径在overlay内一致，`guard.ACTIVATION_PATH=<overlay BOT>/tools/predictfun/btc5m-live-activation.json`、`guard.LOCK_DIRECTORY=<overlay ROOT>/data/runtime/btc5m-live/locks`；真实目录不得写。D3a.2前7个归档角色逐字节复制到`ROOT/data/reports/2026-12-08-btc5m-controlled-paper/evidence`相同相对位置并核SHA；五原件只有一个直接前驱目录。0942 superseded-activation仅只读历史对照。fixture新输入根取原`btc5m_pre_send_exit_recovery.live_paths`核定的本次日期evidence根；旧归档日不平移。新身份固定`run_id=rr27-l1-next`、`authorization_ref=rr27-l1-next-auth`、`risk_window_id=rr27-l1-next-window`、`takeover_ref=rr27-l1-next-safety`、`deployment_id=r27-fixture-dep`，各参数化case独立全新overlay，不复用失败attempt。

下表来源类别互斥；只在未来测试helper中构造，不增加生产schema字段或开关。`n25_safety(now)`是真实存在的**operator字典helper**，`bootstrap_normal:145–166`的activation/guard也是内联dict而非独立生产API；本次只复用其逐字段构造行为和`put`原canonical写入，不调用其生成新N/FINAL的业务过程。不得杜撰`build_activation`等现有符号。

| 输入 / 类别 / 路径 | 字段来源与构造者 | 唯一读取/验证符号与必须成立的等式、时间 |
|---|---|---|
| 旧上下文与身份：只读归档原字节 | started/public-config/live-context/ended/events＋stop-output/source_pins；D3a.2实测SHA不变 | `live.check_metadata`、`LiveRelations.stage`、`launch._read_predecessor_protection`及native源复核；旧三元组/旧candidate用原无LF等式，I当前候选取真实`control.public_identity`，不混代 |
| 232827旧activation：仅隔离synthetic fixture；本次`<takeover_ref>/old-activation.json`及隔离固定ACTIVATION_PATH同raw | helper按`bootstrap_normal`内联dict exact形状：`schema_version=btc5m-live-activation/1`；auth/window/mode/account/deadline/candidate_digest/gas_policy逐值取**232827 context**；`not_before=context.started_at`；`takeover_ref=rr27-l1-predecessor`为有限synthetic值；storage_binding为`deployment_id=r27-fixture-dep,database=tradingagents,collection=07_trading_btc5m_live_guard,credential_env=guard.CREDENTIAL_ENV,endpoint_id={scheme:mongodb,hosts:[127.0.0.1:27017],replica_set:null,tls:false}`，仅stub存储，不连接 | `put`=`live._create_file(canonical_no_LF(value)+LF)`；`_old_activation`先匹配guard/account；`guard.validate_activation(value,context,timestamp(started.started_at))`实际调用。原start=`2026-12-08T15:30:02.221Z`、deadline=`2026-12-08T21:30:02.221Z`不动；用历史start验证旧窗口，不把旧activation当当前有效授权。raw文件SHA绑定S3/I；生成物SHA绝不标为历史实际activationSHA |
| 232827旧guard：仅隔离synthetic fixture；原Collection.record | 按`bootstrap_normal:164–166`dict形状：`_id=guard.scope_id(context.account_identity)`、schema=GUARD_SCHEMA、scope=原account加`host=rr27-fixture`、state=ARMED；run/window/auth/candidate逐字段取232827 started/context；`armed_at=started.started_at`。无生产guard查询 | 原`AccountLock.acquire`仍真文件锁；`_barrier_collection`/Mongo driver替换为隔离Collection，必须断言`with_options(w=majority,j=True)`语义和逐次find/CAS查询，不能忽略kwargs求绿；`_check_old_guard`/`_old_activation`实际验，S3 old_*==guard==started；`old_guard_sha256=SHA256(canonical_no_LF(record))`；各写前保留锁/原record相等及CAS计数 |
| 完整声明：归档历史数组＋accepted前缀派生；新S3的operator输入 | 先读232827归档public-config原`manual_restart_1d6a.declared_orders`为有序H，并与已核`btc5m-live-20261208-232827-takeover/predecessor-provenance.json.declared_orders`逐值核对，不把其`declared_count`当新数量。按完整accepted前缀导出全部非空hash（第一次出现seq升序）为A，校验格式/同hash不绑第二attempt。D为H原顺序＋A中按原case-insensitive身份尚不在H的首次项；H本身若重复/错格式即拒绝，不能先去重修复错误输入。保留原hash字节，不猜固定51或强制旧50字节相同 | 本case未决U由分类器从85/87导出，恰含事故`0x45c5c72b98369eed7e392d60a99ff5685b04eab5d13c825038cb187d3bf20ddf`；U⊆A⊆D，H⊆D，但D中的多历史订单**不是**多个U。S3.declared_orders与CLI/native context逐值同序；native原完整历史核D，原预算/容量不扩张。fixture helper先计算D再构造输入，**实际生产`_read_predecessor_protection`及native来源复核重新计算D**并比较；漏事故hash、额外无来源hash、重复、H错来源/错序均由L1入口消费者拒绝，不能靠fixture helper或全部下沉L2 |
| 新S3：仅隔离synthetic operator输入；本次`<takeover_ref>/attempt-reserved.json` | helper以`n25_safety(Tfixture)`的exact键集构造，覆盖全部旧五元组为232827 started/context＋上述old_activation raw SHA；account逐值取context.account_identity；asset明确为`{chain_id:context.account_identity.chain_id,collateral_symbol:context.asset_units.collateral_symbol,collateral_decimals:context.asset_units.collateral_decimals}`，deployment/takeover取上述有限值，declared_orders=D。`not_before=Tfixture−1min,expires_at=Tfixture+5min`；`known_entrances_not_concurrent=true,occupancy_known_clear=true,funds_ownership_confirmed=true,old_loss_latched=false,other_hard_stop=false`是**明确synthetic有限确认**，非从reservation/0942档案推算。operator_confirmation=`subject=rr27-fixture-operator,confirmed_at=Tfixture毫秒UTC,scope=CURRENT_FUNDS_KNOWN_ENTRANCES_TERMINAL_OBLIGATIONS` | 先原`equity.validate_safety`，再原`_read_startup_safety`实际读验canonical/owner/来源/时效及旧绑定；后者**不计算bool或真实确认**。Tfixture为本次测试时钟，与旧started_at分离；若到expiry按原规则拒绝，不刷新旧对象或移动归档时钟。S3不放run/auth/window新键，它们由CLI及F3.binding绑定；资金金额不由S3赋值，来自native冷读 |
| S3有限来源：fixture operator.json/old-activation.json；只读归档副本historical-declaration.json | operator.json只声明上述subject/有限责任，写入前在**外部测试manifest/测试名/结论**标TEST_FIXTURE；historical-declaration.json逐字节复制上述predecessor-provenance，SHA核对原raw；source_evidence_sha256以本takeover根三文件相对path及实际raw SHA构造，不能c*64占位 | `_read_startup_safety`核每源owner/stat/regular/no-symlink/字节及≤16份/≤4MiB；与I.sources合并按实际文件去重且旧activation只计同一副本。TEST_FIXTURE不硬塞S3/I exact schema；当前source/pin/binary/原件缺失或资源超限仍拒绝 |
| 订单、账户、chain各腿：机器新读事实（输入transport为synthetic，输出非现实实证） | D6.2 raw DTO/RPC产生当前bound、分页matches、固定块settled/closed/余额/Gas；S3不预填terminal/现金/Current成功 | 原`read_order_execution_observed/history_execution`→完整Current→capture才产S/E/R/P1；每槽独立冷读，不stub结果，任一Unknown/latch/1atom差拒绝，不允许有限确认覆盖机器反证 |

#### R27.D6.2 L1 原消费者可达性与测试接缝（事故入口成功预期退役；见 D6.5.2）

现有`current_group_fixture()`只生成1000..1010市场和固定synthetic账户，`r25_cold_entry_trader`又会重建原synthetic signer；**直接复用不匹配归档**。未来只在D5既有允许的`manual_restart_1d6a/current_takeover/tests.rs`扩一个`r27_archived_fixture`（新test-only helper，非声称现有API）：复用`current_group_fixture`的client/transport装配行为，但订单/market/owner/hash/G/C/M/expiry取L1实际D及I；每次冷读都新建其trader而非走会丢身份的r25 helper。只给synthetic transport提供原始REST/RPC响应，不返回AccountSnapshot、Current/P1或Closure成功对象。

归档身份不能改字节，也不能读取真实key：在该test-only模块取得原public 0x11…11测试signer的`credential().clone()`，用**锁定alloy-signer-local 0.5.4的现有`PrivateKeySigner::new_with_credential(credential, archived_signer_address, Some(56))`**构造只供读取的synthetic signer身份，并设`trader.account=Some(archived_trading_address)`；无生产identity override，无新字段/白名单。此API及`credential/address`已只读核本机锁定依赖源码`src/lib.rs:131–164`，不是猜API；它**不证明私钥属于该地址**。所有sign/POST在transport中拒绝并计数0，不得调用该错配测试credential作真实或离线订单签名；网络namespace禁网，JWT仅synthetic。原`PredictFunTrader::identity()`、`check_identity`、`ConfirmationSlot.claim_context`、`ReadOnlyRestartReader::from_fixture`不mock；`current_group_fixture`构造、observe reader、原probe verify的冷trader和seed读的trader都必须调用同一新test-only身份工厂，各槽断言`identity()==归档context.account_identity`，不得在verify/seed又落回默认r25 cold helper；只重建client/缓存/时钟而保留同公开identity。Python公开身份常量与native metadata均保持归档account，不能改归档后重新hash。test helper位于predict_fun后代测试模块可访问原字段，不改`predict_fun.rs`或只读`startup_history_tests.rs`。

raw transport在同一允许测试文件装配，复用现有`SyntheticTransport`、GroupTransport/SyntheticRpc处理方式；按D中每个hash提供GET order前/后、分页matches及其market/chain数据。事故hash的Buy maker=C、taker=G、expiry、token/market严格取I；其余H逐单提供互相一致的合成历史原始DTO/终态，不声称历史核验结果归档有这些当前值。零成交正控使用**存在**订单、Q前后0、完整分页及原settled/closed证明，不用not-found；全成交及可证部分成交分别独立case，share fee/net按被识别r和原算法，不能手填已核会计/退休凭证。当前collateral/Gas沿原有限synthetic fixtures足以满足独立B/K0/20%/mode/duration；金额均由原reader求出并核，超过原资源预算失败。每槽记录D全量GET/分页/chain消费，历史cache及bound_orders快捷命中必须为0。

**L1原_main顺序推导（下列符号均实际调用）。** 原`build_parser`构造`--config=<本次evidence>/rr27-l1-next-intent.json --auto-prepare --run-id rr27-l1-next --authorization-ref rr27-l1-next-auth --risk-window-id rr27-l1-next-window --takeover-ref rr27-l1-next-safety --operations-mode supervised --evidence-root <本次规范evidence绝对路径>`（声明由S3带D，若显式传`--declared-order`则对D逐项重复参数、同序，原2094–2097仍exact比）；intent沿原`intent()`/公配构造，不携A3/A4成功值。`_main`先原路径/重复身份/候选检查→真实隔离AccountLock→stub存储majority读旧232827 guard→`_check_old_guard/_old_activation`→原`_read_startup_safety`取得有限S3→`_read_predecessor_protection`保留1606–1611全部等式/历史时点activation验证及D3a分类，实际产生唯一I（不得手写）→`_prepare_startup_equity`/`equity.bind_observation`产F3→Bridge observe使用原`RestartObservation::from_frame/ReadOnlyRestartReader::from_fixture`及冷history_execution/Current/capture产首P1→Python verify_preparation核R及Q1，原materialize_final只一次产A4→原create-once attempt/读回→Bridge verify原`for_live/read_for_reconcile`冷核同I/S/Q1→原preflight/activate/rotate/dispatch各写前复核与CAS→原control.run/supervisor消费native seed原事件，seed实际`live::seed_predict`经OpeningCash及Current重核后才commit baseline。Bridge只替换本地进程/transport/存储外设；不替换分类器、source reader、verify_preparation或任一成功判定。

原guard在新controller arm时仍用原验证器核新context/activation的**本次**时间/窗口；旧activation仅在旧started_at验，不能把旧expiry绕过当新授权。严格stat/owner/nlink/majority/锁/CAS、双读/FINAL/seed和各写前时点均不省；首读/次读/写前漂移按D4实记此前副作用。正控最终activation/rotate/dispatch各1、seed baseline1，新增reserve/签名/POST0；真实归档及真实运行目录写0。B正常结束后的独立后继只认B、不重索232827祖先来源。

必需L1负控逐项走同_main：误用0942 superseded-activation（旧auth/window不符）、旧S3/旧takeover_ref/旧activation SHA、过期/未来确认、漏事故hash/额外无来源hash/重复/错H来源、旧candidate加LF、source_pins缺项/语义digest错/以bool冒充、归档stat/字节漂移、Unknown/latch/现金1atom/foreign。声明/旧绑定早拒时reader0；native或写前才拒则按D4保留前态，不能统称全0。被拒88帧永不写accepted，A新合法pair仍须接受，两者分列。

#### R27.D6.3 L2多未决原始约束与实际判定层（不含历史来源入口）

**允许且必须的分界。** 232827的87帧只能导出一个U；L2不得复制/修改它来伪造第二attempt、手填“已验证I”、P1或producer证明。L2原始测试数据是同D3a.unresolved键/类型的**未验证约束集合**及synthetic S3/binding/当前raw DTO/RPC，标签置测试名、外部manifest及结论，来源入口明确`NOT_COVERED`。计划纯内部`RecoveryConstraints`只表示待核约束，不是资格/成功载体；不建立新wire/schema/运行模式。各L2 case固定两行：取现有current_group_fixture市场1000与1001的Buy raw形状，index依次为0、1；各独立hash按`GroupTransport::hash(index,false)`，`candidate_id=attempt_id=index+1,prepared_seq=4*index+1,send_permit_seq=4*index+3,known_execution=[]`，market/token/expiry/G/C逐值取该raw order与market对应Buy原始字段，M按D3a.1原fee公式生成且可识别费率唯一。`removal_locked_until=null`；accounting仅借seq87的原键集形状、不复制事故数值：`cost="0",reserved=两行C之和的十进制字符串,status=INCOMPLETE,reason=FACT_INCOMPLETE,gas_status=NOT_MEASURED,loss_latched=false,mark_time=fixture冷读前的合法毫秒UTC`，`available/cash/gas_paid_atoms/nav/net_pnl/pending_claim_value/realized/unrealized`均null；保留Unknown而不填零终态。所有字段再由同一生产输入校验拒绝矛盾；这不是r25_raw已有accounting，不杜撰helper。这些全是显式synthetic待核输入，不称accepted来源证明。完整声明仍包含fixture的其它历史Buy/Sell hash；行按原hash排序，先验证输入重复/一hash多attempt即拒绝，不去重救绿。每次新建source、冷缓存、时钟/观测槽，不借L1的成功记录。

**冻结最小共用接缝（均未来planned，不增加生产旁路）。** D3b的`startup_history.rs::reconcile_account_history`保留为生产wrapper：原`check_history_scope`和恢复请求的D3a来源复核必须先完成，再调用同文件私有`reconcile_recovery_constraints`（planned）。后者承接**完整原历史读取主体**（完整declared、matches分页/经济腿、逐hash bound→read_order_execution_observed→终态/经济比较→totals及新增已核恢复记录），参数为`&PredictFunTrader`及`Option<&RecoveryConstraints>`，完整声明仍从该trader原run_context取得并与约束请求核对，返回完整原`HistoryRead`连同新增私有恢复记录；不是只查U的独立第二次历史读取。没有恢复请求时传None仍走同一原主体，不改变正常/R18 cache语义。`RecoveryConstraints`不接收已核结果，生产Some只由wrapper在来源复核后从I提取；L2只经cfg(test)直接调用同主体并注入未验证原始约束。原`:read_runtime_account_observation`在`runtime_claims.rs:773–786`并发读取position/history与ChainRead，故此history函数**不要求尚未取得的ChainRead参数、不重排原tokio::join!或stage/commit**；订单终态的RPC仍由原read_order_execution_observed取得。D3a有界文件源复核的唯一实现放`runtime_claims/current_takeover.rs`，开放account内部可见供history wrapper调用；每槽history开始前先核一次，在原qualify处再重核同冻结输入，失败即拒绝，不增加账户reconcile/外部读。第二个共用接缝是`runtime_claims/current_takeover.rs::qualify_business`（planned私有提取）：将原`qualify:29–80`的身份/empty positions-orders/Gas、完整history退休义务、前后context/声明/批准、facts/receipt及新增恢复结果核验全部保留在此；生产原`qualify`先执行必需的来源重核，再实际调用同函数，不改原调用顺序/返回。L2仅cfg(test) wrapper在已允许`runtime_claims/current_takeover/tests.rs`直接给共用history函数**原始约束**，由原raw读链取得HistoryRead及真实账户/chain腿后，调用同`qualify_business`和原`capture`，再由`ValidatedCurrentTakeover::facts/check_facts`及Python原消费者产/核S/E/R/P1。明确L2不经过外层来源门`qualify`的文件重开/旧producer判定，不把局部调用写成全Current入口；原身份/账户/终态业务判定一项也不省。test driver只注待核约束、原始F3/I请求digest和同一raw response源，不手填HistoryRead已核记录、Q1/AccountSnapshot/receipt或“已核来源/终态/Current成功”位、不写生产config。两个共用函数均在D5已有允许的源码内，属于既定核验段的有界同文件提取而非新平台/运行模式；参数/类型定义放D5已有current_takeover纯leaf，函数在account范围可见，不新增模块。任何缺少/多出/重复终态输出与约束exact不符均由同一生产函数拒绝，而非测试自己复刻等式。若实现发现原ChainRead/Current还需新接缝，须回报精确最小缺口，不用mock成功或扩大协议补绿。

**L2逐项断言与止点。** 两行都经真实history_execution/Current成功才能生成S/R；任一Unknown/身份或G/C/M/expiry差1atom/缺终态/超界即整次Err且capture无P1，不能已成功一项就输出部分结果。少一行/多一行/重复hash/一hash二attempt、声明漏项/多项由实际集合检查拒绝；各输入逐项独立。observe/verify组件槽分别冷读得实际P1，再以原Python verify_preparation/materialize_final/validate_final及Rust check_facts消费者核同H(I输入域)/H(S)/H(Q1)与跨语言bytes；原始输入按F3/I键形状做strict decode/canonical时只算**未验证请求**，其source slots为明确synthetic定位，不调用/宣称D3a来源识别成功。注任一槽稳定事实漂移但Q1聚合相同也拒绝，观测时间/块变但S相同正控；seed侧用实际`check_facts`核预期摘要的组件测试，不能称完整seed baseline执行。L2不经过_main/归档LiveRelations/旧producer识别/源文件权威/真实activation或写前/CAS/dispatch/完整seed；这些只由L1覆盖，L2不能补称多未决来源全入口，也不能替代L1漏/多/重复/错来源声明负控。


生产持久化仅替换原guard collection/activation path至隔离实现并计数，真实Python `_main/_prepare_startup_equity/activate/rotate/dispatch`与Rust Current/OpeningCash/seed不mock；原`reconcile_account`封装可替换其启动外设为本地最终lib-test probe，**成功projection必须来自实际native capture**。**bin原路径覆盖与允许delta（R27-GATE-02b）。** 离线可达的最小接缝是D5的`attach_restart_preparation`：它是`run()`实际调用的同一生产函数，`cfg(test)`直接以`project()`真实输出＋严格P1值/`None`调用它，断言原样附加、其余键不变、`None`不建键，并覆盖P1键集/大小/拒绝。覆盖必须分列，不得混同：①**bin组装点**＝该函数的原样附加/拒绝（本节）；②**真实native capture产生P1**＝库层`current_takeover::capture`在n25 probe的实际执行（RR27-08）；③**原v2 writer/reader**＝`project`/`write_projection`与严格v2 reader现有及新增用例；④**严格帧**＝P1/帧键集/≤65536/canonical。`run()`的完整网络路径（凭据reader、`reqwest`、`ChainHead`、stdin）**离线不可达**，明确记`NOT_RUN`，由未来隔离环境/独立验收覆盖，不得用bridge造shape、手写一行attach或复制attach逻辑冒充。实际账户/网络/生产DB/真实签名POST始终0。每槽计数按hash记录GET前/后、分页及chain终态消费，证实全部声明被读且未复用首槽/旧cache。下表均为未来待实现/独验设计，当前NOT_RUN。

| RR编号 | 实际入口/fixture与逐项输入 | 必须执行消费者、断言与副作用 |
|---|---|---|
| RR27-01 | 原timeout selector及同模块新增403 probe；上述A夹具，各完整新流 | 原producer→supervise→schema→stage→append耐久读回→reader；pair两条存在且全等谓词成立，signs/posts各1，reserve1、PREPARED ACK1、第二UNKNOWN ACK0、重试/release0。Unknown与reserve保持，无OUTPUT_INVALID由合法pair触发，无PnL/complete伪造；原收尾按真实事实不保证全run COMPLETE。**分类器对该ended不得返回`recovery_input`**（A不产生I）；旧拒绝另见RR27-07，两夹具与期望互斥 |
| RR27-02 | 以RR27-01有效流前缀，逐项单改hash/attempt/candidate/run/window/market/token、跨attempt复用hash | 原stage+store拒绝，seq/索引/事件文件/ACK不变；不得只assert schema。元数据账户/chain/route错配走原绑定拒绝，不给wire补字段 |
| RR27-03 | 同前缀逐项gross/max_cash/min_net/expiry/removal/venue/accounting每一atom/null/status/mark_time变化 | 实际关系层拒绝；accepted经济快照/remaining/applied/watermark不变；含中间accounting变化后恢复仍拒绝 |
| RR27-04 | 原流复制reserve、第三次UNKNOWN、反序/缺diagnostic/错stage/detail、seq重/跳、双时钟回退/换tick逐项 | 各次单独store实例；拒绝不提交、不ACK、不增reserve/release；I/O写/读回注入失败走AUDIT_UNAVAILABLE且不提交、不重试，不能断言部分I/O文件必未变 |
| RR27-05 | 第二观测前分别插原stop/loss_latch/execution/经济变化，FINAL后再帧 | 窄例外拒绝，首硬停不被覆盖；原合法tail execution/FINAL另做回归。执行stage/store，不仅测试名 |
| RR27-06 | 403/timeout后造NOT_SUBMITTED/CLOSED、释放reserve、零PnL/完整FINAL反控 | 原执行闭合/账务/关系消费者拒绝；无权释放，无Unknown降级；真实终态充足时原路径另行正控，不能把伪FINAL写入正控 |
| RR27-07 | **L1归档旧拒绝正控（D3a.2/D6.1）：**I的8角色=7份只读归档原字节＋1份明确synthetic的232827 old_activation；0942 activation只历史对照；guard/新S3有限确认与完整D另按D6.1隔离构造。7语义path冻结digest/blob双核、2包装器只登记、3索引测试path仅存在性记录；重建被拒帧、字节账1400、D2谓词、ended裁定 | 真`_main/_read_predecessor_protection`保留1606–1611/原activation校验及新分类实际产I；accepted_seq=87、U恰事故单hash，逐字段同D3a.2。被拒帧不写accepted；7归档raw SHA不变，fixture activation SHA只证明构造物，0942归档SHA也不变。offline-stop-replay只对照、真实目录写0；静态Git摘要取证与未来运行结果分列 |
| RR27-08 | **L1：**原_main＋同native probe observe/verify/seed；I唯一来自07、U单hash但D全量历史核验，存在订单完整零成交/全成交/可证部分成交分case。**L2：**D6.3两条未验证约束＋raw REST/RPC；来源入口NOT_COVERED，不称同事故多hash全入口 | L1实际I→F3→冷history_execution/Current→capture P1→A4/attempt→独立次槽/FINAL→各写前→OpeningCash/seed；G/C/expiry/null精确、M原边界及现金/费用/旧腿核。各槽冷读D全量、cache0，I/S/Q1同且允许E时块不同；activation/rotate/dispatch各1、seed baseline1、新RESERVE/签名/POST0。L2实际共用`reconcile_recovery_constraints`/qualify_business/capture及Python验证和Rust check_facts，全部多未决通过才产结果；不含_main/来源权威/写前/CAS/完整seed，**非等价覆盖**。原正常B→后继只认B、无I/人工3/严格N-E兼容另验；均非现实事故恢复证明 |
| RR27-09 | **L1入口保留：**误用0942 activation/旧S3、漏事故hash/额外无来源hash/重复/错H来源，旧candidate错误加LF、旧当前混用、旧来源/字节/stat/producer识别各错；7语义缺/错digest或blob、索引path缺/冲突、以bool作证。**L1 native及L2实际判定：**逐项hash/attempt/account/chain/route/bound/G/C/M/expiry/removal/known legs差、缺/多/重复及一项Unknown | L1源/声明等式在真实入口拒绝，早拒reader0；native真实逐值/集合比较和history_execution/Current拒绝。L2测试原始约束不假称来源成功；一项失败整次拒绝且不产部分P1，不能替代L1声明负控。旧candidate唯一无LF，新I/S/E/R单LF，识别缺失/冲突为UNRECOGNIZED_OLD_PRODUCER，无当前树/布尔/人工回退。not-found/403/404/空列表/余额/仅expiry、缺页/Q漂移/settled未证各负控；原S3确认不覆盖独立机器反证，各槽按D4实记此前副作用，不能统称全0 |
| RR27-10 | `test_rr26_manual_machine_protection`夹具保持S3安全，原件/机器分别注loss/conflict/1atom/foreign/其它未决 | 原保护及Current真实消费，LOSS_LATCH或原Unknown/漂移原因；读前反证则reader0，写前反证则后续写0，不因同形分类吞反证 |
| RR27-11 | 原pre_activation_drift/CAS夹具扩首槽后、A4/attempt后、次槽/activation/rotate/dispatch/seed各前；I/S/Q1/源/记录/candidate/guard/锁逐一漂移 | 实际verify_preparation/validate_final/原各回调/seed按D4拒绝，不能只改本地文件SHA。预热history_proven、全量声明重读、前后slot仅观测变而S不变正控、稳定业务变而Q1聚合相同反控均实跑；逐项记录attempt/activation/轮换/dispatch/baseline/发送计数，seed拒绝可已dispatch1但baseline/新签名POST0，无第三reconcile、不刷冻结基准 |
| RR27-12 | 最终源码/reader/live pin错、无账户/另次授权；F3/P1/A4与旧F2/A3混形/缺多键/错版；**双域向量：**旧candidate/guard无LF、新I/S/E/R单LF（Unicode含非BMP UTF-16转义、null/布尔/十进制atoms、嵌套排序、非法重复键/NaN/二次LF/二次hash），raw文件SHA独立；正常及旧严格路径；bin None/原样附加/其余键不变/旧字节同值/严格P1拒绝；旧拒绝token不唯一/错脱敏位/字节账/seq负控 | Python/Rust exact decoder和D3c向量实跑才算通过；本卡未运行。L1所有实际输入均由分类/验证产生，L2严格decode/canonical只算未验证请求，绝不预填成功I/P1。`attach_restart_preparation`同生产run调用、真实native capture、原v2 writer-reader及严格帧四层分列，run网络路径NOT_RUN；bridge shape/手写attach不算覆盖。正常无I/人工3/严格N-E/旧2/legacy原策略不改；来源/输出白名单旁路不能过08/10；403/历史出口/真实授权独立HOLD |

受影响RR26必须fresh（未来）：RR26-04/09/13/14原人工首检、真实保护、写前复核及无资格attempt/直接后继；资金/seed漂移RR26相关用例、严格N/E与/2/legacy拒绝按变更影响执行。复用现有`test_rr26_manual_0942_shape_original_consumers`、`test_rr26_manual_two_successors_same_code`、`test_rr26_manual_pre_activation_drift`、`test_rr26_manual_machine_protection`、`test_rr26_equity_and_seed`、`test_rr26_cas_and_write_unknown`，须记录具体参数nodeid、最终候选/夹具/依赖适用性及native exit；不凭这些名称宣称已覆盖。A还须保留原无pair流、stop/latch/尾查/FINAL、ACK与durable故障反控。305+181只逐项适用性复用，任何受影响项必须最终候选fresh独验。

#### R27.D6.4 已批准delta反控、兼容与未完成项

本节补充、**不替代**D6.1–3及RR27-01..12/既有RR26。`resumed10-l2-negative-matrix`两行×17控制/native101保留为RED，原34控制与五断言全部保留、不改期望；最终候选须fresh精确selector、--list真实命中、原生exit及每个控制原始结果，不能把旧日志搬成重放。

| 增补映射 | 真实消费者 / 必须观察 |
|---|---|
| RR27-09 / missing_row及原34控制 | 仍走同`reconcile_recovery_constraints→qualify_business→capture`，两行各漏约束时原F3不变，入口exact早拒；全部五断言true。不因为早拒新增门就删原raw终态比较测试：同步合法请求与约束、只改raw G/C/M/expiry/market/token/页/终态的反控仍实际进入共享history_execution后拒绝 |
| RR27-09/11 / history局部成功后的失败 | 用原完整D raw source取得成功history，再分别在原source复核、chain/余额/Gas、原解释、Current身份/事实/预期摘要、settlement与stage冲突处注入单一真实失败。经实际生产`qualify`/`read_runtime_account_observation`/capture的适当层观察Err、无P1/receipt、proven/pending清空、无runtime order/baseline；不mock资格成功、不在测试末尾清状态。L2来源仍NOT_COVERED，source失败必须用L1/生产外层，不能以L2补称覆盖 |
| RR27-11 / 成功receipt之后晚失败及取消 | D5.4单次hook中只以原check_history_scope锁存真实冲突，再让原runtime stage实际拒绝；外层guard Drop使capture无P1，不能手写stage Err。receipt后暂停/drop及放行成功对照新增；receipt前可控raw transport取消/None/committed/other-scope已有三测试原样保留，层级不得混签。冷generation/原len=2断言保持，无第二reader/顺序迁移；均须最终候选实测，不把旧19 PASS外推 |
| RR26 E→N / 新旧有限release | 原`test_rr26_early_exit_and_0942`用最终普通v3 ELF实际产E、正常proc消费同E、再经原N及直接后继；同代码无临时白名单。另由既有集成夹具实际产A4前驱E、经原历史记录核验后接N/正常A3后继，A4缺恢复键/错I/H(S)/record/公配/attempt必须拒绝，不能只跑A3正例。旧release完整原材料正控仍按原规则，缺/错producer/depfile/path/rawSHA/mode/nlink/owner/symlink、未知binary、错manifest或混新旧release、伪E输出/退出、argv错一项均拒绝；launcher选新而qualifier偷读旧及反向混配必须失败。旧材料缺失/源漂移拒绝保留，不把任意旧例称回归 |
| RR27-12 / 制品及身份 | 普通reader/live必须同最终源码及各真实depfile，lib-test单列；双pin任一错、source/public-config/attempt/A4不同候选、伪造构建SHA、错制品路径/复用v1或v2认证新输入、修改旧manifest或重写已存在v3目标均拒绝/STOP；v2/v1目标始终只读。精确清单及真实native exit由未来Implement/独验产出，不由文档填绿 |

**实质剩余项必须保留：** 同Q1聚合但S漂移的raw专项（不是只改本地SHA）、D6.2完整_main的误activation/旧S3/漏多重复错来源/producer等负控、RR26 E→N/独立后继、兼容fixture/规范路径前提裁定及C最终双制品/pin/source/public-config/attempt/A4闭包。resumed9 Current14/L1九参数和resumed10 L2三冷槽正控可逐项适用复用，不重做正确基础；其L2来源/activation/写前/CAS/dispatch/完整seed仍NOT_COVERED。六文件1013 nodeid的904/107/2是多轮合并账本，非一次全绿/独验；release建立后95项依赖失败也须逐项到达真实目标门重验，不推定全消失。保留full_logs_persisted=false及拒绝搬运未重放，不为整理重跑。

敏感loader唯一FROZEN_NOT_RUN，禁止读/hash/AST/扫描/挂载/导入或shape/v1/v2/v3/fake替代；精确legacy `test_m123_rotation_client_explicitly_disables_driver_retries`仍NOT_RUN。原“该node必须精确运行才可整卡done”的条件由D6.5.3逐断言等强度替代明确取代，retry消费者安全命题仍必需；替代未完成则原Implement仍不能交接，不补原node PASS。既有被拒源码操作/搬运/缩减动作保持NOT_EXECUTED/OMITTED，不换工具或执行者重放。该冻结不阻止本卡交文档，也不转化成动态通过。

#### R27.D6.5 当前closure ledger：公开输入、替代关系与完成条件

V1.76 适用性：本节、D3–4、D6.1–4 和后文 R26 的故障前驱成功流程仅记录旧口径；执行清单以[直接续跑](#r27-direct-only)和 SPEC 逐项替代表为准。D6.5.1a 的 G0–G7 对应真实入口/共用组件的区分、ordinary 限额/来源、CL3、M2 及 CL5 仍须逐项验，不因停用故障接管而豁免。

**共同边界及版本记录（CL1–CL6）。** 本节A/B/C仅为本次覆盖分层标签，不重命名既有R27.A事件wire、R27.B恢复投影或原生产结论域。本V1.75配RFC V1.63/SPEC V1.64仅同步已批M2公开单条断言例外及双ordinary fresh规则实例，原run4539 REVISE/open0/1/0及comment4944不改判；run4525候选、run4526 REVISE/open0/2/0及V1.73-A1保留历史。原Implement run4537 dispatcher原始error=`elapsed 4548s > limit 4500s`，是墙钟超时而非迭代耗尽；final-source完整参数case子集41PASS/1FAIL（36 Current＋5归档回归通过，M2 None失败），不是一次全套绿或独验。原M2 native exit1、child0/launcher1/OUTPUT_INVALID/38events/33discarded及原native回执保留，E→N2→N3正链通过但全反控未齐。candidate-manifest-resumed18.json SHA256=6d56afe01828c3e191ac66dfb7eb021415f5b99352ecb6d488870eb18c2edefd，coverage-resumed18.json SHA256=5895400ecaf7f8374f9b98674ce476be0f2cb49dd836c14d95c10d114dc0efc1；11源码/原三文档与该历史manifest相符是主控已核事实，本轮不重跑、不回写旧证据。原Gate在本卡完成后核新三SHA，Implement待Gate、Validate待原父边。Pascal A/B/C分层裁定不变：A旧固定成功UNPROVEN/本次不支持，B共用安全段与C当前原入口全链分验；M2完整raw运输/原writer/原ACK/CASH_PENDING已尝试但未闭，以下旧planned段保设计接线、不冒充现行动态通过；本轮只在D6.5.4原位同步唯一已批公开断言例外与双ordinary受影响fresh实例，原两个冲突设计不重做，文档候选待原独立Gate，旧run4521/run4522/run4524裁定保留，实际未定义核心接缝仍阻Gate。同步的是验收执行路径，不变更20%/启动实测K0、旧风险/损失、预算/期限、账户身份、源证明、锁/majority/CAS、双读/seed/发送门。D5.4/D5.5/D5.1的未来时态只记原阶段构建/授权，不是当前命令；resumed14已交五源码、hook完整runtime21/native0与v3五制品，resumed15仅原测试1104–1105两HEAD常量及精确1passed/native0，冻结复用、均非独验。报告及candidate-manifest/coverage-resumed14/15保留原bytes/分类；687PASS/2FAIL/117ERROR不是一次全绿。ROOT=6fda516e2b8fa5d0e3b4574276d4c7efc646346a、BOT=b3d4c66c9ba9d16451ec84a85278f96f5e634bee是该证据身份，不强行更新其旧HEAD。所有下列planned符号/测试是待主控签收的最小后续路径，本卡源码/测试/runner/制品写0、动态NOT_RUN；本卡三文档write allowlist不缩减整卡acceptance obligations。元数据迁移保留旧来源SHA：RFC V1.54=7d42cfc93d86e7094cb332356f49b5079e387db420036354b74453644518119f、V1.53=fdd454aab9e7e43cd7f5b3d393343cdb0057838221b9d306dfc6c759115701eb、T1.x V1.52=d69ae5ca01a838002d7c2d599b3e0ae5f4531b04465dd95f3a1e1763d15381c7；SPEC V1.55=8c7ba9762128fd4fe11bd79c7194d3ed565ed3eb0cf013de3cee2481076f539f、V1.54=1817d4509adf941a9b46af5020f07c8ddc5e66bd44d2bcc7db9144caaa237292、T1.x V1.53=0b655db3f12ed10a44e12c1779f55a81852806c8ffc879f77c8e5456ccd252ed；仅旧版本身份，不用于新候选。

##### R27.D6.5.1 CL1 / M1：A固定历史不支持、B共用安全段、C当前通用完整链

**consumer/命题/证据。** BOT `tools/predictfun/tests/test_btc5m_pre_send_exit_recovery.py::frozen:61–99`先读`BTC5M_TEST_PROJECT_ROOT`，随后INTAKE固定SHA、`source_sha256`全表、EXTRA及三个固定Git对象；`test_btc5m_launch.py::native_main:575–702`有源目录/.git symlink及R25_LIVE_BINARY前提；recovery测试`:675–709`独立测普通双ELF及真实.d。授权公开日志`native-resumed14/resumed14-recovery-control.stdout:7–28,2581–2603,2721`证117个setup ERROR与另1个call FAIL=`tools/predictfun/tests/test_btc5m_pre_send_exit_recovery.py::test_rr26_ordinary_release_manifest_candidate`均最早缺env；FAIL不并入ERROR。该次92passed/2deselected/681subtests仅原回执，不与coverage账本加总；缺env尚不证明之后源/身份/产品谓词会过。

**完整公开runner输入合同（未来，只在本人scratch）。** clearenv，固定项目可用解释器/既有依赖，不安装；cwd=canonical BOT，PYTHONPATH仅该候选tools/predictfun及tests，PYTHONDONTWRITEBYTECODE=1、pytest禁cache写源码，private HOME/TMPDIR/pytest basetemp/CARGO_TARGET_DIR均本人scratch。`BTC5M_TEST_PROJECT_ROOT`为canonical ROOT的隔离可见根，`R25_LIVE_BINARY/R25_RECONCILE_BINARY`指D6.5.4本候选双fresh普通ELF（两旧v3真实.d均含live_events.rs，本轮不复用旧reader）且同目录可见其**原真实.d**；`R24_NATIVE_TEST_BINARY`供所选R24原main-chain case（test_btc5m_launch.py:390–415）原probe，native_main自身并不读取此变量；`R25_NATIVE_TEST_BINARY`供NativeBridge，均用本候选必要test build实测路径，不与普通ELF混用。case开关逐需回源确认；已有`RR26_NO_PROCFS`只用于原E因果case，不全局套用。使用既有可用的禁网namespace与精确只读文件隔离，不建设/安装新平台；隔离能力未建立即STOP。不得暴露凭据/宿主HOME/.env/loader/原始敏感档案；显式selectors逐node collect并保存参数ID、argv/cwd/native exit，零命中不算PASS。

**本轮选择已变，不再申请私密历史闭包。** Pascal选择公开输入替代，故不运行原`frozen`、不读INTAKE/source表成员/WRAPPER，不获取该fixture的三个固定历史Git对象补原fixture；原源码列出的路径与SHA仅为历史限定能力的公开描述，不是读取许可。公开替代runner仅取已授权公开源码/测试、按D6.5.4绑定的当前普通双ELF/两真实.d/新manifest及必要test binary和其安全输入，不挂原历史档案；任何未知文件、loader/.env/私密argv均STOP。原件不可读的node状态保留；不再写“未来拿安全清单便可完成全部核心项”，也不以脱敏副本冒原SHA。每个通用命题必须按下节追到同一真实consumer，不能用安全分类消掉核心义务。

未来公开runner的copy/mount只用每case新scratch overlay，canonical ROOT/BOT与native编译期根相符；源文件逐件只读，禁止整ROOT/skills/data/报告根/.git宽挂载、follow未知symlink、mount或fake冻结loader。原`.d`绝对输入路径以相同canonical只读文件满足，不改depfile求绿。原frozen会解除scratch/src链接再写历史src，该fixture本轮不运行，更不解除/写宿主链接。ordinary manifest独立node仅在scratch写rr26-readonly-release和rr26-ordinary-manifest.json，mode/rawSHA/全输入/上限断言照旧；记录的restart-v1目标path不是发布权，不写已有制品/manifest。未知输入分支STOP，不setenv后让fixture自动发现/copy。

**node/替代/退出。** Pascal于2026-12-10明确选择“同意分层收敛：旧历史专用成功路径保留未证，完成当前通用重启及安全覆盖”。下节G0–G7逐原断言保留，但其当前归属是A/B/C而非要求新run穿固定旧分支。原117 setup ERROR、ordinary manifest独立call FAIL、run4522 REVISE/open0/2/0及run4524 CLOSURE_DOCS_BLOCKED_M1_M2永久保留；新覆盖不得回填旧node PASS/skip。A成功路径历史UNPROVEN且不支持；B/C按原设计映射承接，当前开发子集及未齐反控以本节共同边界为准，不将下述旧planned时态当最新运行状态；必需命题没有真实输入或consumer接线仍属finding。自动node提取/完整性探针及末尾看板提取均NOT_EXECUTED，不重放，也不把后者增加为业务前置；人工映射不宣称机械全量PASS。

###### R27.D6.5.1a 原node / 原断言 / A–C现行覆盖止点

**node记法与来源。** 所有下列原node前缀均是`tools/predictfun/tests/test_btc5m_pre_send_exit_recovery.py::`；组内用完整函数名接各行方括号参数构成原nodeid，无省略参数范围。来源仅公开测试和已授权`native-resumed14/resumed14-recovery-control.stdout:2603–2720`，不读测试所指历史原件。表中“通用”仍属离线核心；“固定历史”仅指RUN/PREVIOUS/C0/固定摘要/release及原bytes精确一致，不把整组归历史。

**A / 固定历史层，历史UNPROVEN且本次不支持。** `qualify:500–507`先`_bound_digests`，再`_qualify_bound:510–554`：metadata→`_causal_binding:261–291`→seed/dispatch/WRAPPER与25声明→`_invocation:294–320`→`_window:230–258`→固定空events/精确LIVE_CONTEXT_PATH日志→rotation/旧guard→prior_seed/proof/双公配→`_old_reads:323–352`。`launch._stopped_window:1087–1088`仅固定RUN调用`_pre_send_window`；其旧PRE_SEND_EXIT basis才进入anchored/`_pre_send_fresh:1446–1474`。全部固定RUN/bytes/release/25与17+8/旧C0/因果绑定及拒绝谓词不变；不将新E改标、不补C0、不mock资格/P1/receipt/proof、不授该旧入口成功或重启许可。撤除的是本次支持矩阵内的固定旧成功回放要求，不是固定入口代码或通用安全断言。账户、来源、风险、guard/latch、双读、seed、写前、CAS与发送门绝不归入A豁免。

**B / 共用安全核验层，保留原精确提取合同（不是最新运行结论）。** 仅在原`btc5m_pre_send_exit_recovery.py`新增私有`_check_account_read_pair(first, second, *, orders, account, expected_history, cash_anchor_atoms, earliest, reserve, max_age)`，入参为两个原始dict、已由caller独立冻结的有序声明/list、账户/dict、原`history(...)`产生的multiset、正整数atoms和原datetime/age；返回同一expected_history，不返回资格或新basis。机械迁移`_old_reads:330–352`的完整循环/异常映射/最终稳定事实比较，唯一参数替换为`C0→cash_anchor_atoms`及`expected→expected_history`；保持sample的earliest逐槽更新、account规范化、read_only、reconciliation exact、完整分页/仓位解释、Gas、history multiplicity、collateral=anchor+claims及非history字段相等，禁止另写宽松算法。原`_old_reads:326–329`的summary/proof旧PRIOR/C0/两rawSHA先原样执行，然后必须真实调用此helper；旧wrapper的先后、参数、返回及拒因完全不变。独立公开正输入明确选择同Python测试文件的私有`public_account_read_pair_case`组件wire fixture：调用前冻结一份公开合成账户/有序三hash、两条不同且各自大于1 atom的claim_atoms的claimed_win及一条settled_zero、独立现金锚/Gas/时点账册；先据账册构造expected_history，再各自独立生成两个原sample schema dict，非复制首个返回或运行结果。collateral按anchor+sum(claims)构造、完整scope/空positions/open_orders与两个不重复合法递增采样时点显式填写；这些只是该helper接受的组件输入，不声称原native资格、seed/receipt、wrapper或任何真实账户输出。两条claimed_win使G4 equal-sum±1/合法逆序正控有非退化输入；M2只有两条zero的raw fixture不得冒充该覆盖。期望来自预置账册，不以被测返回投影自比；C及M2另行经真实原raw/account reader/原writer，不用该组件fixture替代。计划新测试`test_public_account_read_pair_contract`直接执行该真实helper，覆盖G2仅旧双读循环内的通用样本断言及G3/G4/G6明确归B的逐字段反控（缺/多/重复/同总额异记录、时序/账户/分页/Gas/现金±1、跨槽不稳及合法历史list逆序）；G2/G6旧wrapper独有summary/proof有序rawSHA、固定身份/预算及配置/dispatch不在helper签名中，不能说B动态覆盖这些前置，A固定部分未证、C当前对应绑定由其实际consumer独立验。原`sample/history/fresh_history_matches`可直接以同组公开raw输入测试，旧`_pre_send_fresh`仍保raw==projection/sample/现金差额全门。组件止点是该共同段/上述原函数，不覆盖旧固定qualify/anchored完整链；静态核原`_old_reads`唯一调用、同表达式/顺序及旧固定前置未变，动态trace只核组件测试实际执行该helper，不据此声称旧固定wrapper全链已动态通过。来源/guard/latch/CAS/写前/seed/发送门由C及CL2/CL5真实消费者承担，不因B只测共同段而免验。

**C / 当前支持的完整重启层，计划实施及动态义务。** 复用CL2的原`run_successor/NativeBridge`、原_main及原Current/native消费者。每轮新run/window/批准，以同账户、同独立预算B/值守期限和20%政策、每轮启动实测K0为输入；N0由公开raw历史与原启动生成，E1经原_main＋D6.5.4当前认证ordinary ELF在既定`RR26_NO_PROCFS=1`产生真实CONTROL_CHANNEL退出，由原collector完整采集，再原`_reusable_exit_window→qualify_reusable_pre_send:387–497`核验；输出必须仍是`PRE_NATIVE_CONTROL_CHANNEL_EXIT`（predecessor/source_sha256），不产生PRE_SEND_EXIT旧basis。恢复既定正常传输条件，原_main经`_restart_fresh:1477–1510`、Current原observe→P1→materialize_final→verify→各写前→seed产生N2，再同一实现以N2为直接前驱产生N3；同一套源码不逐轮改常量。来源union/同path SHA、guard/activation/当前风险与真实LOSS_LATCH、双槽、seed、majority/CAS、单dispatch/发送门反控分别到CL2/CL5所列原consumer；原G0/G1/G2/G3/G5中通用副作用、身份、时序、完整性断言必须在此链对应阶段执行，错误token按当前路由真实拒因而不是强求旧固定token。7负控不替代这条实际成功链。B成功不代C，C成功不代A；新公开E不需也不得伪装固定旧资格。该C链原A4直接后继RESTART_APPROVAL_DRIFT仍保留历史FAIL；resumed18 E→N2→N3正链通过但全反控未齐，新身份按D6.5.4核受影响fresh，不回写旧FAIL或重做无影响基础。下列G0–G7当前映射为明确A/B/C目标，不是新结果或旧node PASS。

**G0：`test_frozen_window_reaches_original_main_once`（测试:189–214；fixture观测:124–184）。** 原`launch.main`返回0、status=ORIGINAL_CONTROLLER_RETURNED_INSPECT_FINAL；calls精确为`read1,read2,publish,activation-readback,cas,delete,dispatch,arm,child`，published_bytes与activation_readbacks均恰含新activation实际bytes，CAS query恰原old，guard读回前3项`[RUN,RUN,None]`。两reader入参各为`(C0,原有序orders,本attempt/reconciliation-pass-i.json)`，完整声明恰25且唯一；superseded-activation bytes等old_bytes，barrier-rotation.readback_absent=true，pre-send-exit-recovery.fresh_read_sha256等两个真实输出SHA，launch-dispatch.controller_invocations=1；唯一child argv的controlled-live-manifest绑定新run/live-context，started候选digest等新activation且candidate_identity等真实public_identity，旧ended.audit_complete仍false且全部历史hash原值不变。这里C0/25/旧proof/固定archive属于A未证且本次不支持；B只测共同历史/现金核验，不代副作用。C用CL2 planned `test_rr27_a4_e_normal_direct_successor`及原run_successor/NativeBridge、原_main/collector/Current/verify/原writer/seed执行当前普通E→N→直接后继，正控先按当前路由逐阶段保同类真实读数/发布/CAS/单dispatch/child与批准/K0/完整声明、原件不变断言；当前N不要求旧固定proof或25而是本轮完整D，不把“省旧固定身份”解释为放宽完整性。原A4 FAIL保历史，当前C开发正链及未齐反控见共同边界；A/B/C不交叉签收。

**G1：`test_refuses_changed_window_or_exit_before_reads`（测试:257–322；共同refuse:217–240）。** 原每行调用`launch.main(env.argv)`，status1及精确reason、reads0/CAS尝试0/children0/dispatch0、未发布activation、guard仍对应原run、无launch-dispatch/新run目录；:322还要求attempt不存在。A仅固定RUN/摘要/旧因果bytes成功未证；C从原_main/普通E producer与collector生成合法当前前驱，分别在原CLI绑定/guard scope、元数据定位、普通制品/源码、原流/路径读取处注入同类变异，经`_main`旧绑定门、`_reusable_exit_window/qualify_reusable_pre_send/check_metadata`拒绝并核原阶段止点，不用B代入口。旧固定token只约束A；C逐项记录实际当前拒因及零新读/发布/CAS/dispatch。表内是原真实变异；新增child-exit/child_argv/controlled_live.rs检查仍属C的额外因果反控，不可冒称下列原node。

| 原参数 / 测试file:line（同本节前缀） | 原真实对象/变异与断言 → A / B / C及边界 |
|---|---|
| `[run]`、`[risk]`、`[auth]`、`[digest]` :278–281 | CLI分别追加`--old-run/--old-risk-window/--old-authorization-ref/--old-digest`与64个0，reason=UNEXPECTED_BARRIER；不是改ended或started。A固定身份未证；C在原_main相同CLI绑定门用本轮原guard/activation正控及逐flag错值反控，B不覆盖 |
| `[account]` :282–284 | `guard.scope.chain_id=1`，LAUNCH_PREPARATION_FAILED；A固定账户未证，C原guard账户门真实拒绝，不替换为地址变异 |
| `[missing]`、`[duplicate]` :285–293 | 删除原`started.json`或复制到另一报告/evidence/同RUN/started.json，HISTORY_MISSING_OR_AMBIGUOUS；C原历史定位唯一性同门，A固定路径未证 |
| `[binary]`、`[source]` :294–303 | 分别真实旧ordinary ELF、`src/main.rs`首byte xor1，暂改0600后恢复原mode；C用每case scratch副本的当前普通ELF/src/main.rs做同类raw变异，原identity/causal consumer拒绝，绝不改固定v3/宿主源码；A旧固定bytes未证 |
| `[truncated]`、`[extra_log]` :304–307 | `run-log.txt`删末byte或追加`b'extra\n'`；A精确LIVE_CONTEXT_PATH日志未证，C原collector/完整流核验拒绝（不只手改流计数） |
| `[event]`、`[permit]`、`[ack]`、`[unknown]`、`[late_fill]` :249–254,319–320 | `events.jsonl`分别写原raw dict：event_kind=reconciliation/permit/ack，或order且submission=UNKNOWN，或fill；不是声称这些最小dict本身就是完整有效BTC5M_EVENT。C原新完整流/零交易动作资格门逐类拒绝；额外合法schema交易帧反控保留但另列，A旧bytes未证 |
| `[signal]`、`[forced]` :308–310 | `ended.exit_facts.child_signal=15`或`forced_cleanup=True`；C原退出事实/资格核验拒绝，A固定退出未证 |
| `[symlink]`、`[hardlink]` :311–318 | `run-log.txt`改名log-copy后原路径symlink或hardlink；C原安全文件读取/no-symlink/nlink门拒绝，非child-exit路径变异 |
| `[missing-events]` :263–277 | 先核唯一started/attempt-reserved位置及events原为空，再删events；HISTORY_IDENTITY、attempt不存在，原archive其余每成员SHA集合完全不变、无新Final。C当前原入口同类缺流及其它原件不变负控；A固定archive未证 |

**G2：`test_refuses_changed_seed_and_historical_reads_before_reads`（测试:325–369）。** 每行经原`launch.main/refuse:217–240`，reads0、CAS尝试0、children/dispatch0、未发布activation、原guard保留、无新run/dispatch且attempt不存在；默认reason=HISTORY_IDENTITY，caller三项=DECLARED_ORDERS_MISMATCH，missing/duplicate-seed=HISTORY_MISSING_OR_AMBIGUOUS。A仅固定rotation旧身份/prior17＋window8/旧proof字节成功未证。C从真实当前原writer/Current observe/verify/seed、`_current_history_record`生成完整D/公配/seed，再逐项注入到原_main及写前绑定门，保各阶段实际副作用；B只经原`_old_reads→_check_account_read_pair`的共有样本/历史/现金/时间段，不代seed/rotation/入口整链。下表是完整原参数，不以新增控制替代。

| 原参数 / 测试file:line | 原真实对象/字段/变异 → B/C consumer及边界 |
|---|---|
| `[rotation-old]`、`[rotation-new]` :326–327 | barrier-rotation.previous_run_id/new_run_id='wrong'；C原rotation身份绑定，A固定值未证 |
| `[rotation-delete]`、`[rotation-readback]` :328–329 | 同文件deleted_count=0/readback_absent=False；C原轮换结果/读回门，非deleted布尔或final_readback_null |
| `[dispatch-argv]`、`[dispatch-repeat]`、`[dispatch-retry]` :330–332 | launch-dispatch.controller_argv=[]/controller_invocations=2/automatic_retry=True；C原dispatch/单次控制器门 |
| `[seed-cash]` :333 | attempt-reserved.committed_budget_atoms=1；C原writer后预算绑定拒绝，不是cash_anchor_atoms；G6另有+1且不混同 |
| `[seed-sha]`、`[seed-orders]` :334–335 | 同seed.reconciliation_sha256=64个0/declared_orders=[]；C原seed对账与完整有序D绑定 |
| `[proof-hashes]` :336,365–367 | account-read-recovery.fresh_read_sha256逆序；A旧wrapper精确有序hash门未证，B不覆盖此字段；C当前两输出/record/原seed真实绑定按G6对应消费者独验，不要求当前schema具有旧proof字段 |
| `[summary-time]` :337 | reconciliation.finished_at='2026-01-01T00:00:00.000Z'；A旧summary门未证，B不冒此wrapper字段；C原_restart_fresh/Current真实observation时序及原writer摘要绑定独验，不替换为summary start |
| `[old-read-time]`、`[old-read-declarations]` :338–339 | pass2.observation={} / pass1.reconciliation={}；B原sample/有序声明/完整schema门，C原observe/verify每槽另验 |
| `[first-config]`、`[second-config]` :340–341 | account-read-config/public-config的controlled_run整体换`{'budget_usdt':'0'}`；C原公配/批准预算及双配置绑定，不是cash_anchor_atoms/fingerprint |
| `[missing-seed]`、`[duplicate-seed]` :345–363 | 删除原attempt-reserved.json或复制到data/reports/dup/evidence/launch-attempts/同RUN/attempt-reserved.json；C原seed唯一定位门，A精确旧路径未证 |
| `[caller-order]`、`[caller-reordered]`、`[caller-duplicated]` :350–354 | CLI逐`--declared-order`传orders[:-1]/orders[::-1]/orders+orders[:1]；三者均原DECLARED_ORDERS_MISMATCH，原有序比较不放宽。C原caller声明绑定保三类负控；历史multiset合法逆序不代此门 |

**G3：`test_each_fresh_read_fails_closed`（测试:372–425）。** 每个case分别boundary=1/2，仅该槽变异；原refuse逐项reason、status1、reads恰boundary、CAS尝试0、children/dispatch0、未发布/原guard/无新run及无pre-send-exit-recovery.json全部保留（共同:217–240）。A固定旧样本/stale原bytes未证；B由原sample/共同`_check_account_read_pair`与独立raw ledger，逐槽覆盖共有schema/账户/声明/分页/Gas/现金/时间；C用原Main→Current observe/verify冷槽与原`_restart_fresh/verify_preparation/read_for_reconcile`，从公开同源raw producer逐项注入真实schema故障，保当前实际拒因及达到的读数/写前止点。native退出码是传输返回值；B纯函数不假称执行了native失败。固定旧stale envelope在C改用真正已过期/重放的公开前轮envelope，不读旧archive。B组件无launcher副作用计数，C入口计数独验，不能互代。

| 完整参数ID（原case×boundary）/测试file:line | 原真实变异 / 原reason |
|---|---|
| `[native1-1]`、`[native1-2]` :392–393 | 返回native exit1；RECONCILIATION_NOT_COMPLETE |
| `[native4-1]`、`[native4-2]` :392–393 | 返回native exit4；RECONCILIATION_NOT_COMPLETE |
| `[incomplete-1]`、`[incomplete-2]` :394–395 | reconciliation.complete=False；RECONCILIATION_NOT_COMPLETE |
| `[unexplained-1]`、`[unexplained-2]` :398–399 | account.positions_explained=False；RECONCILIATION_NOT_COMPLETE |
| `[history-open-1]`、`[history-open-2]` :396–397 | reconciliation.positions_match_history=False；RECONCILIATION_NOT_COMPLETE |
| `[stale-1]`、`[stale-2]` :400–401 | observation整体替原旧pass1.observation，非sampled_at−30秒；STALE_RECONCILIATION |
| `[account-1]`、`[account-2]` :402–403 | account_identity.chain_id=1；RECONCILIATION_FACTS |
| `[declarations-1]`、`[declarations-2]` :404–405 | reconciliation.declared_orders.reverse()；RECONCILIATION_FACTS |
| `[pagination-1]`、`[pagination-2]` :406–407 | account.pagination_complete=False；RECONCILIATION_FACTS |
| `[not-read-only-1]`、`[not-read-only-2]` :408–409 | 顶层read_only=False；RECONCILIATION_FACTS |
| `[positions-nonempty-1]`、`[positions-nonempty-2]` :415–420 | account.positions=[{}]；RECONCILIATION_FACTS |
| `[positions-missing-1]`、`[positions-missing-2]` :415–420 | account.pop('positions')；RECONCILIATION_FACTS |
| `[positions-null-1]`、`[positions-null-2]` :415–420 | account.positions=None；RECONCILIATION_FACTS |
| `[open_orders-nonempty-1]`、`[open_orders-nonempty-2]` :415–420 | account.open_orders=[{}]；RECONCILIATION_FACTS |
| `[open_orders-missing-1]`、`[open_orders-missing-2]` :415–420 | account.pop('open_orders')；RECONCILIATION_FACTS |
| `[open_orders-null-1]`、`[open_orders-null-2]` :415–420 | account.open_orders=None；RECONCILIATION_FACTS |
| `[gas-1]`、`[gas-2]` :410–411 | account.gas_atoms='1999999999999999'；CASH_OR_GAS_UNAVAILABLE |
| `[cash-plus-1]`、`[cash-plus-2]` :412–414 | collateral_atoms增1；CASH_BUDGET_MISMATCH |
| `[cash-minus-1]`、`[cash-minus-2]` :412–414 | collateral_atoms减1；CASH_BUDGET_MISMATCH |

**G4：`test_exact_fresh_history_and_account_drift`（测试:428–473）。** 原参数三元/reason全保；mutate在index≥boundary生效，合法reordered直接复用G0所有成功断言，其余复用refuse且reads恰boundary/未发布/CAS尝试0/children与dispatch0/原guard保留。A仅旧PRE_SEND_EXIT专属basis及固定成功未证；B以独立两正claim＋一zero raw ledger经同`history/fresh_history_matches/_check_account_read_pair`测完整multiset与第二读账户全量一致性；C以原公开前驱/冷读生成后，在原_main的Current observe/verify及真实账户/历史消费者注入同类原字段故障，实际拒因和副作用逐阶段验，不称C命中旧basis。equal-sum与逆序只证明各自性质，不替代removed/duplicate/unseen/inventory_atoms/缺key/null/Gas/重放各义务；caller声明仍有序。

| 完整参数ID / 测试file:line | 原真实变异 / 原断言 |
|---|---|
| `[gas-drift-2-RECONCILIATION_DRIFT]` :442–443 | 第二读account.gas_atoms增1 |
| `[duplicate-read-2-STALE_RECONCILIATION]` :444–446 | 第二读clear后整体复用第一读started_reads[0] envelope |
| `[removed-1-HISTORY_REQUIRES_TAKEOVER]` :447–448 | account.settled_zero.pop()，不是删claimed_win |
| `[duplicate-1-HISTORY_REQUIRES_TAKEOVER]` :449–450 | settled_zero追加第一条，multiplicity变化 |
| `[unseen-2-HISTORY_REQUIRES_TAKEOVER]` :451–452 | settled_zero追加第一条的token='99'副本 |
| `[changed-record-2-HISTORY_REQUIRES_TAKEOVER]` :453–454 | claimed_win[0].inventory_atoms='1'，不是claim_atoms |
| `[equal-sum-1-HISTORY_REQUIRES_TAKEOVER]`、`[equal-sum-2-HISTORY_REQUIRES_TAKEOVER]` :455–457 | 前两正claim的claim_atoms分别+1/−1、总和不变仍拒绝 |
| `[missing-history-1-RECONCILIATION_FACTS]` :458–459 | account.pop('claimed_win') |
| `[null-history-2-RECONCILIATION_FACTS]` :460–461 | account.settled_zero=None |
| `[reordered-1-None]` :462–471 | 第一读zero.reverse()、第二读claims.reverse()，完整multiplicity不变；原G0完整正控必须成功而非只测比较函数True |

**G5：`test_original_handoff_failures_report_reached_side_effects`（测试HANDOFF:476–494，注入/断言:497–586；生产launch:469–490）。** 原tuple准确为`(reason,reads,published,cas,guard_state)`，不是rotation/删除/controller四元。每行原status1，LAUNCH_PREPARATION_FAILED对应STOPPED_NO_RETRY、其它对应REFUSED_NO_RETRY；`children=[]`、`'dispatch' not in calls`、`launch-dispatch.json`与新run目录均不存在，**controller_calls=0**。A仅固定旧资格成功未证；此组通用副作用在C原_main锁/两冷读/发布/majority-CAS/证据写入传输边界逐项测，B纯核验不覆盖。C先合法正控，再在相同原阶段故障；当前路由reason单列实际值，不能强制全reads2或零写。原guard的RUN在C绑定实际直接前驱，不伪装旧固定RUN。

| 原参数 / 测试file:line | 原`reason / reads / published / CAS尝试 / guard_state` | 原CAS结果、读回、持久化与止点（各字段不得混计） |
|---|---|---|
| `[lock]` :477,504–507 | ALREADY_RUNNING / 0 / False / 0 / RUN | host AccountLock持有即拒；无发布/无CAS |
| `[guard]` :478,508–509 | UNEXPECTED_BARRIER / 0 / False / 0 / None | guard不存在，非“非ARMED”泛化；无发布/无CAS |
| `[activation]` :479,510–512 | UNEXPECTED_ACTIVATION / 0 / False / 0 / RUN | activation.authorization_ref='different'，old_bytes更新为该bytes作比较基线；无发布 |
| `[host-drift]` :480,513–521 | BARRIER_DRIFT / 2 / False / 0 / RUN | 第二槽guard.scope.host='other-host'，不是lock文件变化 |
| `[armed-drift]` :481,513–521 | BARRIER_DRIFT / 2 / False / 0 / RUN | 第二槽guard.armed_at改原指定时间，非state=CLOSED |
| `[activation-drift]` :482,527–536 | ACTIVATION_DRIFT / 2 / False / 0 / RUN | 两读后activation原read bytes追加LF返回，未rename发布 |
| `[pending-readback]` :483,522–526 | ACTIVATION_WRITE / 2 / False / 0 / RUN | next-activation.json create时多LF，staged读回不等，未replace |
| `[replace]` :484,537–540 | LAUNCH_PREPARATION_FAILED / 2 / False / 0 / RUN | os.replace目标activation时OSError，未发布 |
| `[fsync]` :485,541–547 | LAUNCH_PREPARATION_FAILED / 2 / True / 0 / RUN | 已rename并记录publish，目录fsync失败；activation已换bytes，尚无activation读回，不是零写 |
| `[activation-readback]` :486,527–536 | ACTIVATION_WRITE / 2 / True / 0 / RUN | 已rename/真实activation读回成功并留trace，其后注入返回bytes+LF，核验失败；真实读回不可记0 |
| `[before-cas]` :487,548–553 | LAUNCH_PREPARATION_FAILED / 2 / True / 0 / RUN | 已发布/读回，写barrier-before-rotation.json失败，CAS未尝试 |
| `[cas-miss]` :488,556–561,579–580 | BARRIER_ROTATION / 2 / True / 1 / RUN | query恰old，返回deleted_count=0，未调用真实delete；guard读回恰[RUN,RUN]，无CAS后读回 |
| `[cas-unknown]` :489,562–564,579–580 | LAUNCH_PREPARATION_FAILED / 2 / True / 1 / None | 已执行原delete并去guard，随后OSError使结果不交消费者；guard读回恰[RUN,RUN]，不得称读回已absent或CAS未发生 |
| `[cas-readback-present]` :490,565–566,581–582 | BARRIER_ROTATION / 2 / True / 1 / RUN | 原delete后又恢复old record，读回恰[RUN,RUN,RUN]；删除发生但最终非absent，非“deleted=1即成功轮换” |
| `[cas-readback-error]` :491,568–571,583–584 | LAUNCH_PREPARATION_FAILED / 2 / True / 1 / None | 原delete后读回OSError，读回trace恰[RUN,RUN,'error']；最终测试record None不等已确认absent |
| `[rotation-evidence]` :492,548–553,585–586 | LAUNCH_PREPARATION_FAILED / 2 / True / 1 / None | 原delete+读回absent，trace[RUN,RUN,None]，写barrier-rotation.json失败，轮换证据未持久化 |
| `[dispatch-evidence]` :493,548–553,585–586 | LAUNCH_PREPARATION_FAILED / 2 / True / 1 / None | 原delete+读回absent，trace[RUN,RUN,None]，前项轮换证据已写；launch-dispatch.json create失败在controller前，children/dispatch/controller_calls全0，不能要求1 |

**逐行共同事件顺序/attempt断言。** 原`refuse:224–240`精确核inputs数及cas数，activation bytes改变恰published；published_bytes恰新activation实际bytes单元素或空。activation_readbacks在fsync行空，其余恰published_bytes，activation-readback故障保真实原读回（不是注入后返回值）；published时新risk_window_id=NEW。`calls`剔除`delete`后恰`read1…readN`＋（若published则publish，再除fsync外activation-readback）＋`cas`重复CAS尝试次数；不剔除/隐去其它事件。cas>0时query列表恰[old]；只有cas-miss不执行原delete，其余CAS行原delete事件保留。guard读回额外精确列表仅上表后六行是原显式断言，早期行不虚构统一列表。原G5并未统一断言attempt不存在：lock/guard/activation早拒与两读后可有attempt的阶段分开记录，所有行只共同断言无launch-dispatch/无新run，不能把“无新start”写成“零持久化”。生产:469–478先构造并create-new写launch-dispatch证据（实际_create_file在:478）、:479–483注册controller_invocations后:486才controller调用，:489仅将调用异常包装为DISPATCH_FAILED_UNKNOWN；因此dispatch证据故障既不调用controller也不产生child。C保这些真实先后/证据边界，不能用成功G0的一次dispatch覆盖负控。

**G6：`test_semantic_checks_after_frozen_digest_gate`（测试:589–629）。** 原是纯`_qualify_bound`：先取原hashes/evidence/old等，直接调用一次正控，再只变内存evidence并直接第二次调用，assert `Rejected.reason`恰原reason；**没有重算EXTRA/hash，没有launch.main、reads/发布/CAS/controller计数断言**，也不执行字节摘要门。A保固定旧资格的这两个调用及原七项语义命题UNPROVEN；B/C下列通用等强控制必须各自执行实际consumer而非宣称重跑同固定资格。不能以摘要先错遮盖目标语义门，不能改常量求绿。

| 完整参数ID / 测试file:line | 原真实变异 / A专属与B、C实际命题/consumer |
|---|---|
| `[stderr-HISTORY_IDENTITY]` :602–603 | run-log.txt改为仅单LF的`b'[stderr] Error: CONTROLLED_MODE: LIVE_CONTEXT_PATH\n'`，未重算流摘要。A精确诊断bytes未证；C原ChildExitCapture/collector→qualify_reusable_pre_send完整流核验用真实受损/截断流反控，不声称当前CONTROL_CHANNEL等同固定诊断 |
| `[exit-type-HISTORY_IDENTITY]` :611,616–617 | ended.exit_facts.launcher_exit=True；C原check_ended/qualify_reusable_pre_send类型语义门，合法int正控＋bool负控；B不覆盖 |
| `[dispatch-extra-HISTORY_IDENTITY]` :611,618–619 | launch-dispatch.controller_argv追加['--mode','signed-future-live']；C原当前dispatch/_reusable_exit_window的argv/候选完整绑定，合法原command正控及额外/重复flag负控；B不覆盖 |
| `[proof-order-HISTORY_REQUIRES_TAKEOVER]` :612,620–621 | account-read-recovery.fresh_read_sha256.reverse()；旧两rawSHA在_old_reads:326–329的精确proof有序绑定属A未证，不冒称_check_account_read_pair已校此hash。C用原local_signer两输出→原_restart_fresh的raw==projection、Current原observe→verify_preparation/record及原seed.reconciliation_sha256实际绑定测跨槽替换/重放；其真实字节/时序和各批准摘要必须对应独立预期，不要求当前schema有旧proof字段 |
| `[seed-budget-HISTORY_REQUIRES_TAKEOVER]` :612,622–623 | attempt-reserved.committed_budget_atoms+=1；A固定C0精确比较未证；B真实helper现金锚与collateral/claims±1对照只覆盖资金等式，C原writer产seed后经原seed_predict/批准预算门作单atom偏离拒绝，不把组件当seed资格 |
| `[history-set-HISTORY_REQUIRES_TAKEOVER]` :613,624–625 | account-read-recovery.expected_history.settled_zero.pop()；A原proof期待集绑定未证；B从独立raw ledger得expected_history，经同history/fresh_history_matches/_check_account_read_pair测少zero/多/重复/非history字段变化；C原Current history/record/seed消费者以原reader合法S与完整D检验，均不伪造固定proof |
| `[old-canonical-probe-reason-HISTORY_IDENTITY]` :604–609 | BINDING的native_probe.cases.old_canonical原恰{'native_exit':1,'reason':'LIVE_CONTEXT_PATH'}，只将reason改CONTROL_CHANNEL；A固定旧probe的因果解释未证，B不覆盖；C原ordinary E producer、因果candidate/source/collector及qualify_reusable_pre_send的CONTROL_CHANNEL证据独立正反控，不宣称同一old_canonical成功 |

**#5100 G6 逐项验法与证据上限（承接上表原变异，不替换 A）。** C 的合法对照取 D6g 同一候选实际产物；按 `rr26_causal_copy_refused:829–847` 的方式在当前合法 E 的原调用边界保留独立内存副本，不读旧私密材料，不落派发向量。每例只改一个输入，记录首门、原拒因及原件不变。直接 qualifier 反例仅证明组件；凡主张入口均须真实 `launch.main`，核零新增读/发布/CAS/派发或逐项列明已发生效果。更早拒绝只证早门，后门 OPEN，不绕摘要或重签求绿。

| 命题 | 已有层级 → 当前必要差量 |
|---|---|
| stderr | g5096 普通 E 正控为 stdout 0、stderr 40 字节、原固定 SHA、两 EOF、无 overflow，child/launcher 各 1。独立受损 E 在测试 `ordinary_child` 所调真实 Popen 返回后、原 `supervise` 读取前，仅在该子进程 stderr 管道转接时流式扣掉固定公开诊断末一字节，传真实 EOF，保原进程、stdout、返回码与 `os.read→ChildExitCapture.feed→receipt`。核原采集器字节数少一、摘要变、退出不变，原 `_reusable_bound:573–575` 比日志更早拒 `HISTORY_REQUIRES_TAKEOVER`；若先被其它门挡，报实测并留缺。只留脱敏摘要/计数/退出与原合规证据，不保存未脱敏原流，不改日志或造 receipt。 |
| exit-type | g5018 `check_ended` 仅局部；int 1 正控，独立副本仅 `ended.exit_facts.launcher_exit=True`，核严格类型首拒。若先到 `check_ended`，不冒称已达 `:568–572`。 |
| dispatch-extra | g5018 向量、g5033 早资格仅局部；核当前公开测试向量额外/重复 flag 分例在 `_reusable_exit_window` 重建精确比较处拒，保原无重试与一次派发；不以 parser 更晚错误代签。 |
| proof-order | g5052 raw-only / raw-and-projection 仅对应列；保原 `_restart_fresh`、`verify_preparation`、`_current_history_record:946–979`，核换槽/重放、首读原字节→`restart_preparation.first_read_sha256`、reserved 原字节→批准 `verified_evidence_sha256`、次读真实文件与投影。上表 `seed.reconciliation_sha256` 只适用实际有该字段的旧分支，不给普通 `/3` 补字段。 |
| seed-budget | g5008 现金 ±1、g5052 零 REST/RPC 且无 runtime_states 只证子断言。普通 `/3` 无旧 `committed_budget_atoms`。隔离原生负控取 `btc5m_launch.py:1854–1936` 真实 writer 的 reserved、FINAL、双读及实派输入，原 `for_live`、context、broker、`check_window` 和构造通过后，只改未 seed 的 `state.live.controlled` 中 `run.options.params.budget`，trader context 的 B、K0、批准、D 不变。原模板 `:687,771,1631` 与冷读 `:241` 的 B=K0 须分别实测；此时原方向 B+1 atom 在 `bind:468–469` 先拒 `CASH_BUDGET_MISMATCH`，不得称已验风险预算。另取 B−1 atom（仍正且由现金覆盖）验 `bind:471–472→percent.rs:100–106` 精确拒 `RESTART_RISK_NOT_EXPRESSIBLE`。两例都核真实 REST/RPC、`live.rs:711–737→seed_cash→opening_cash→RestartApproval::bind` 的实际拒因和无 baseline、无成功回执、无新增风险。改配置先触 `public_digest/for_native` 或改 context 先触 `qualify_business:230` 均不算该门。 |
| history-set | g5052 Python 多重集只证 B。C 保真实 writer、D、批准及原时限；以同叶隔离测试 transport 对原始 matches 分例：少一指定历史成交（仅该 hash 的执行分页删一非零腿，原累计不变，核 cumulative 不闭及 `startup_history.rs:891`），多一合法同账户未声明 hash（全局页，核 `:727–731`），完全重复一事件（全局页，核 `:671–673`）。核实际原生 read/seed 拒因、未安装和零新增效果。仅删全局页一项不够，`:726` 会补 D；这三种早门不等于 Q1 集合拒绝。另以合法原输出的独立副本对 `account_facts.settled_zero` 少/多/重复逐一送原 `ValidatedCurrentTakeover::facts` 的 Final 比较（同一真实批准的期望 SHA，不改输入绑定），核 `:414–416` ApprovalDrift，单列原生组件，不称公开晚拒。 |
| old-canonical-probe-reason | 旧 `LIVE_CONTEXT_PATH` 不适用当前 E，A 仍未证。C `CONTROL_CHANNEL` 正控保两因果源、双目标、producer、退出与唯一性；只在合法 E 的 `artifact_facts.producer_sources` 副本中单变 `tools/predictfun/btc5m_pre_send_exit_recovery.py` 对应摘要，保原候选和 receipt，真 `qualify_reusable_pre_send→_reusable_bound:537–540` 拒 `HISTORY_REQUIRES_TAKEOVER`，不改真实文件或把旧诊断换名。 |

原生负控用 bot 同叶独立 ignored 测试，沿既有 child 的公开测试输入槽和原有效时段，复用本次 writer 的公开原件、原 `:309–357` 装配；不得重跑整条正链、重放生产授权或续期。各例单独实例、label 和输出；历史变异只在测试叶 `PublicCashTransport:115–130` 分页前对委派所得 rows 操作，禁改成功夹具或用第二余额源。Q1 组件由 account 同叶测试方法经 `approval.current_takeover()` 取原 Final 对象，先送未改的 `account_facts` 作正控再各验单变，不能直接构造私有 Phase。失败只认实测到达点，不产成功 SEED 证明。需超白名单、私密归档、新生产入口、输入过期、无法隔离或无法到达均精确报缺口停。

**有限退出。** g5091 首例 native 1、九项 NOT_RUN 保留。g5096 十个写前漂移和一次正控仅以原 SHA、输入、调用闭包、时钟、阶段效果及退出适用性复用，不重放整批；两 declaration 仍按首门勘误。开发仅补上述影响项及 CL1–5 核心（正链、首拒与风险、锁/majority/guard/CAS、身份与单派发、实际消费者与索引），保 G0–G7、M2、Unknown、28/9 原层级。独验本人按最终候选独立冻结构建，逐完整 nodeid（含参数）核 606 索引和新增差量，不以索引作重跑数。仅严格直接续跑，故障不续、每窗新批、不自动续期；K0 实测、独立 B、期限、20%、旧风险、LOSS_LATCH、资金/订单/审计/预占/最后发送门不减。原拒绝的分类搬运、run4523/4524 提取仍 NOT_EXECUTED/OMITTED，不等价重试；必需未证即停。

**G7：`test_presend_branch_does_not_claim_other_windows`（测试:632–638）。** 原不是known_window组件测试：复制原R整run目录到different-window，guard.run_id=该other，经原launch.main/refuse拒HISTORY_IDENTITY，reads0/未发布/CAS尝试0/children与dispatch0、guard仍other且attempt不存在。A固定旧run材料成功未证；C须从公开producer生成另run，再真实复制/错绑guard跨窗，经当前原_main前驱/候选/来源绑定门拒绝并保同早期止点；正确同run正控是C完整链，不能用B代入口。**另列新增**`test_presend_other_window_without_frozen`仅直接原`known_window:224–227`对固定RUN True/其它run False，零业务副作用，是路由组件正反控；C还核E.kind仍PRE_NATIVE_CONTROL_CHANNEL_EXIT不误路由旧分支。新增组件不替代原G7入口拒绝，原node仍setup ERROR。

**独立ordinary manifest原node（测试:675–709，非上述frozen组）。** `test_rr26_ordinary_release_manifest_candidate(tmp_path)`只有tmp_path参数，**不依赖frozen/native_main**；函数体直接读BTC5M_TEST_PROJECT_ROOT/R25_LIVE_BINARY/R25_RECONCILE_BINARY/TMPDIR。模块现有导入不等于使用native_main fixture，不增加敏感历史或自动node提取前置。未来只读绑定现有固定v3普通双ELF及各自原真实.d；完整原selector单独执行，其call FAIL保持历史，不能被B/C或额外检查改判。

- **原:681–689 ordinary副本。** 两个env binary分别是polymarket-toolkits、btc5m_reconcile；仅在`Path(TMPDIR).parent/rr26-readonly-release/<name>`不存在时以`open('xb')`写binary真实bytes并chmod0500，随后无论新建或已存在均断言副本bytes==binary bytes且mode恰0500。不是原reader0755检查，也不执行ELF。
- **原:690–698 全量真实输入。** 读取每个binary相邻`with_suffix('.d')`，取首依赖行全部位于BOT之内的路径，加BOT/Cargo.toml与Cargo.lock；集合非空、每项真实普通文件且非symlink，逐项raw SHA并以BOT-relative路径登记；成员≤128且sum(st_size)≤4194304。原depfile解析与筛选行为原样记，不声称测试已核出圈输入；CL5原真实.d全闭包及遇额外输入STOP义务独立保留，不能通过删依赖求绿。result每binary记录固定restart-v1字符串path、真实binary SHA及depfile_inputs；该字符串不是复制/发布目标许可，不改为v3 path伪称原断言。
- **原:699–709 manifest。** `json.dumps(result,sort_keys=True,indent=2).encode()+b'\n'`，len≤131072；destination=`Path(TMPDIR).parent/rr26-ordinary-manifest.json`，不存在才`open('xb')`写，已存在则bytes再次完全相等。输出原RR26_RELEASE_MANIFEST路径、RR26_RELEASE_MANIFEST_SHA256（manifest真实bytes）及RR26_ORDINARY_SHA256（按name排序的两binary SHA JSON）。原未通过create-once helper，也未assert读取manifest的SHA==返回对象；不虚构这些为旧断言。
- **另列已批准新增检查（planned，非原node既有断言）。** 保普通ELF magic、reader SHA/manifest版本与payload完整相等、原create-once helper及其scratch manifest读回/返回摘要一致、`max_bytes=1`拒绝。reader0755是另一个scratch mode案例，按相应真实reader/release consumer的0755权限契约独立验；不能把原0500 readonly副本改0755以替代旧断言或称原node已检查0755。新增调用只针对合法公开scratch文件/manifest，成功及拒绝边界分别登记，不改固定v3原件，不冒test binary为普通ELF。这些额外检查不证明G0–G7、不解除原call FAIL，更不调用launcher或发布制品。

##### R27.D6.5.2 CL2：合法 E/N 直接后继是核心离线必需

**consumer/file:line。** `tools/predictfun/tests/test_btc5m_reusable_restart.py::run_successor:422–467`从直接guard/activation构造新S3、source operator及intent，经原`launch._main`；NativeBridge`:218–235`实际调用`bot::runtime::live_control::startup_history::startup_equity::current_takeover::n25_entry_native_probe`。`src/config/run_parameters.rs::public_run_phase:72–103`及RunParameters严格解析先判外层run_context；`manual_restart_1d6a.rs::for_live:579–585`及`percent.rs::parse_basis:37–82`以exact键和Current bind消费A3/A4；`runtime_claims/current_takeover.rs::reopen_recovery_sources:98–141`对I.sources与S3根相对source组成同路径同SHA union（≤16/总≤4MiB），`verified_recovery_request:144–158`重开后调用真实来源核验；`manual_restart_1d6a/current_takeover.rs::check_recovery_sources:215起`在:232–303校旧producer/身份/activation/期限、:305–357核原目录/old_activation必须在S3源中/完整声明。Python `btc5m_startup_equity.py::materialize_final:576–609`、`bind_controller:561–573`核对应候选、身份、时序/声明；`local_signer.py:63–99`只传有限错误token，不产生资格。

**现证及归因。** `native-resumed14/resumed14-l1-a4-e-next-final.stderr`为原probe在run_context报InvalidInput/RESTART_APPROVAL_DRIFT，0passed/1failed/native101；此前E资格及7负控只证明其各自层。该token可来自多个exact/资金/时间/身份/source绑定点，不能从文本断言“只是fixture”或“产品bug”。先用公开scratch输入比较原parser实际操作数：A4/P1/record/I/Q1、started/public/context/attempt、guard/activation及S3 source union逐域列实值摘要与相等谓词（不含凭据）；比较不替代真正执行原parser，不能修改期待成功或给批准补字段。

**合法正反控。** CL2 的 E→N2→N3 改用页首有限正常起点；不再要求从 232827 故障接管产 A4。通用来源/身份、旧批准/祖先 guard、写前及 seed 漂移在合法起点测试；仅存在于恢复 I/P1/A4 的字段与来源验证在原组件测试，既有 A4 材料不改写、不声称支持新故障恢复。次读前失败可有 attempt；seed 拒绝可已 dispatch 一次，但不得有新 baseline/签名/POST。

**最小未来范围/退出。** 优先只在本人scratch runner的TEST_FIXTURE输入构造修正，不替换`for_live/parse_basis/check_recovery_sources/_main/verify_preparation`成功或改source gate。若固定测试helper是根因，需授权的唯一路径为`tools/predictfun/tests/test_btc5m_reusable_restart.py::run_successor/NativeBridge`中公开输入装配；若原native probe丢身份/请求，最小候选为`src/bot/runtime/live_control/tests/startup_history/startup_equity/current_takeover.rs::n25_entry_native_probe`中运输接线；V1.73-A1已批准其中原202–207行proof断言适用性差量，其它运输接线仍需实证缺口及授权。若是真实消费者缺陷，只报告上述consumer中精确失败谓词/必要路径供主控授权，不预授生产修复或默认改已闭五源码/重建v3。原失败probe没有pytest原node，不虚构nodeid；未来`test_rr27_a4_e_normal_direct_successor`为planned公开测试或本人scratch同名harness标签，不冒称原已收集。真实正控＋漂移/缺源/各写前反控最终候选通过才CL2闭合；任一核心步未达仍INCOMPLETE，绝不移到生产HOLD。

##### R27.D6.5.3 CL3：retry原断言的等强度最小接缝

**硬冲突及公开证据。** 原node=`tools/predictfun/tests/test_btc5m_launch.py::test_m123_rotation_client_explicitly_disables_driver_retries:1639–1670`调用真实`btc5m_launch._barrier_collection:491–537`；后者`:502`导入冻结loader且`:509`读.env。原node即使monkeypatch MongoClient仍会导入loader，不得运行、AST抽取loader或注入fake loader。公开生产`:533–537`实际负责唯一MongoClient(uri,retryWrites=False,connect=False,三超时5000)、get_database(tradingagents,ReadConcern(majority))及原返回tuple，这才是原测试全部options断言的消费者；该事实不需读loader；helper需用的guard模块`btc5m_live_guard.py:1–23`是无dotenv/签名/child的lazy原模块，禁止为了接缝调用其生产锁/存储动作。

**planned最小生产/测试差量（需主控签收，当前不实施）。** 精确BOT `tools/predictfun/btc5m_launch.py`同文件提取私有`_rotation_client(uri)`：仅把原`:533–537`构造/get_database/返回段原表达式原顺序迁入，helper内局部import既有guard/pymongo/ReadConcern/WriteConcern；原`_barrier_collection`的既有import（含loader）及其先后、真实配置/库名校验、URI生成全保留，仅原尾部改`return _rotation_client(uri)`，重复局部import复用已加载模块，不将loader移入helper或改变其成功条件。不加可选loader参数/默认假配置/资格开关，不改变返回tuple、driver重试/majority、CAS/生命周期或其他loader消费者。helper只做连接对象构造，绝不自己核资格。精确测试路径为`tools/predictfun/tests/test_btc5m_launch.py`新增planned `test_m123_rotation_client_options_without_loader`，调用**实际生产helper**，输入显式synthetic URI；在原传输边界拦截pymongo.MongoClient以记录构造及get_database参数，不连接、不读.env、不导入loader，不给任何资格成功返回。

**原断言→替代断言一对一。** 原`:1664–1670`的len(constructors)==1、retryWrites is False、connect is False、0<serverSelectionTimeoutMS/connectTimeoutMS/socketTimeoutMS≤5000、database read_concern.document=={level:majority}全部保持；加URI传递/库名/原tuple成员及构造异常原样上抛对照。静态只读**公开launcher** AST/定向diff验证helper段与修前原表达式一致、_barrier_collection原loader/配置/URI拒绝完整且只直接调用此helper，无第二client/fallback/额外副作用；动态trace证明测试消费的就是该生产helper，不能在测试复制选项常量或仅assert源码文本。此组合覆盖原client选项命题、与原mock-driver断言同强度；不证明loader解析、真实配置、生产连通或真实轮换资格。原test/冻结loader原样保留，原node仍NOT_RUN，新node结果单列，不改称原legacy PASS。

helper未获授权/实现/独验即CL3 OPEN、离线retry能力未证；若无法保持上述同表达式/原接线且不读冻结件，记DECISION_REQUIRED并不声称等强度或全功能完成。该最小Python差量仍会影响source/public-config/attempt身份，按CL5重核；仅实际进入普通.d的输入变化才触构建问题，v3仍不覆盖/不自增v4。严禁用新helper替代或模拟loader资格检查成功。

##### R27.D6.5.4 CL4：历史字节回放与通用兼容命题分别签收

**旧R3原node/consumer。** `tools/predictfun/tests/test_btc5m_control.py::ControlledLiveSupervisorTests::test_deployed_identity_reaches_original_signed_dispatch_and_fixed_manifest:498–557`与`::test_actual_live_public_identity_covers_upstream_and_loaded_files:666起`均经`_assert_r3_identity:454–496`锁R3 release SHA、R21及其它旧修理基线的固定文件集合/增删改关系和原loaded-source。历史2FAIL保留。代码中的`data/reports/2026-11-27-btc5m-data-unavailable-stop/evidence/release-r3-4194`及R21 started等只是**已知历史路径，不是已获准读取/齐备的安全材料**；本轮没有已确认合法的完整旧release＋loaded-source输入，不追档案、不以当前v3/当前树SHA冒充旧身份，历史精确回放/该旧发布可用性及两node内其它固定修理基线比较均UNPROVEN/DECISION_REQUIRED，不由当前候选通用测试覆盖。

**R3通用命题等强度新测试。** planned同测试文件`test_current_candidate_identity_reaches_signed_dispatch`覆盖原真实`control.run/public_identity/live_child_arguments/candidate_digest`：当前冻结候选、只替换原存储/secret/child传输，无资格/identity mock，严格核普通ELF路径/SHA、真实.d全输入/Cargo及全部LIVE_PATHS的独立冻结清单；逐file raw SHA、loaded module.__file__规范来源、上游ROOT/BOT HEAD、public-config/started/context/argv一一相同。继承原单dispatch/单manifest参数/mode/cwd/shell=False及duplicate-run零新增dispatch/storage断言。另planned `test_current_public_identity_covers_upstream_and_loaded_files`覆盖原第二node的来源/摘要跨consumer一致；额外逐一漏source/错rawSHA、错ELF/depfile/HEAD、loaded module来自另一根、候选自报hash/公配或argv错配均由原消费者拒绝。期待值来自运行前冻结并独立校验的制品manifest/公开源码清单，不是被测返回值与自身相等。两新测试覆盖的是**当前候选通用身份/dispatch契约**，不声称原R3固定SHA/99文件旧树回放或任意历史release兼容。原R3断言不删、不改成动态自等；历史有限release真材料门及拒绝仍必须保留，当前v3两端selector/qualifier/E正控由CL2/CL5另验。

**run018原node/缺口。** `tools/predictfun/tests/test_btc5m_launch.py::test_m123_frozen_run018_cash_pending_is_not_blanket_rejected[None/mixed_reason/forced_cleanup/missing_accounting]:1688–1723`（完整参数ID未来collect核实，不把None拼成未经核对的pytest ID）从私密launch-dispatch.controller_argv取seed，现无已确认无凭据且绑定原run的完整声明，原NOT_RUN/缺证保持。已知路径只可作为来源定位，禁止读取该argv、从部分events猜seed或制造run018 attempt。历史018四订单/原声明字节回放UNPROVEN；合法原声明的新增来源/权限须由主控另行明确，当前不发明安全材料路径。

**M2集合合同及选定构造（保留原合同；开发M2仍未通过）。** 原`test_m123_frozen_run018_cash_pending_is_not_blanket_rejected:1718–1723`的完整D恰4是合法有序seed S与本run最终ACCEPTED A的原序合并，不是本轮必须新发4单。S固定选独立raw历史两成员（两个不同market的零赔终态），A选原R16两路由实际新增两成员；四者两两不同。`btc5m_launch.py:1120–1129/:1148/:1337–1339`保持不变：先原schema/声明唯一性及来源/账户/窗口/receipt核合法S，再`list(dict.fromkeys(S))`，按`latest`首次插入顺序追加最终ACCEPTED且尚未出现的hash。独立期待值账册在native运行前冻结S的raw历史请求/回应脚本与账户/市场/token/数量/终态；运行时只追加原sign/POST传输trace实际产生的两个hash，先核sign=POST=ACCEPTED的身份一致，再形成`expected_D=[s0,s1,a0,a1]`，不以history_for_window返回值自证。交叠与同hash多生命周期事件另用合法独立输入测保序不多计；不得借原去重吞非法重复seed，凑不成4即正控失败。

**原两路由与完整终态的具体构造（保留原接线合同；开发尝试未通过）。** 唯一目标runtime selector采用下述startup_equity新叶，不再向1449行`r16_cash_drive.rs`叠加另一selector。一个子进程只建一个broker/emitter、一个run：①由原批准/真实`seed_predict`安装启动账本；②同一DecisionCore先后对market1、2执行原`evaluate_live_round_with_core→emit_phase1_evaluation→take_live_candidate→sync_predict`，复用send_round的编排而不复用其测试`ack_next`线程：目标子进程须由原`channel::watch_control_channel`接收原supervisor耐久append后发出的真实ACK，不能内部自ACK；两笔均在任何结算停机前完成原prepare/sign/POST/sync；③原trace取得hash，核实际接受/声明/账户/候选一致；facts.round(`r16_cash_drive::resolved(market1,0.0)`)、facts.round(`resolved(market2,1.0)`)，原`broker.settle_resolved(r16_fixture::data(&trader))`消费官方结果，保留正应付且绝不调用facts.pay；④原`apply_official_result`生成零赔CONFIRMED和未支付CASH_PENDING并锁存首次stop，直接原`finish_controlled_live`执行cleanup→operation lane→prepare_final→flush，不改成DEADLINE、不强置cleanup_complete。必须核cleanup成功、emitter finished、stop仍CASH_PENDING、两sign/POST无新增、closed execution及reserve归零；任何混原因/账差/cleanup失败均使正控失败。旧original_drive_cash_recovery的最终付款/DEADLINE及adapter_fixture手装baseline均不替代该完整启动链。

**共同raw运输的精确接缝与可调用API（planned）。** 不改`CapacityTransport`原history-only sign panic/GET哨兵，不直接把`capacity_fixture`交发送。仅在已准`capacity_tests/rr27_cash_pending.rs`新叶实现，原`capacity_tests.rs`只注册私有`mod rr27_cash_pending;`；不把整个新模块pub(crate)当作穿透祖先的办法。原`manual_restart_1d6a.rs:25–28`的current_takeover限pub(super)、`current_takeover.rs:938–940`的tests限pub(super)、`tests.rs:2–4`的capacity_tests即使pub(crate)也不能解除祖先限制。采用`capacity_tests.rs:8–19`已有`impl PredictFunTrader { pub(crate) async fn cap25_measure... }`模式，以下**完整签名仅冻结Markdown设计，不是已新增源码/编译证据**：

```rust
// capacity_tests/rr27_cash_pending.rs：仅cfg(test)叶内，模块自身可保持私有。
use std::sync::Arc;
use crate::service::predict_fun::PredictFunTrader;
use crate::service::predict_fun::controlled::{r16_fixture, ControlledSyntheticTrace};
use crate::service::predict_fun::controlled::r16_fixture::Facts;
use crate::service::predict_fun::account::SyntheticTransport;
use super::CapacityTransport;

#[cfg(test)]
impl PredictFunTrader {
    pub(crate) async fn rr27_public_cash_fixture() -> (
        PredictFunTrader,
        Arc<Facts>,
        Arc<ControlledSyntheticTrace>,
        Vec<String>,
    ) {
        // planned实现；此处仅接口合同，不创建源码stub。
        // 依下文原history_fixture + 原r16_fixture::trader组合并返回。
    }
}
```

该方法无参数，固定S2/原R16两路由场景；不添加可开关核验/生产网络/任意故障成功参数。tuple顺序冻结为`(trader,facts,trace,seed_orders)`；完整具体返回类型分别为`crate::service::predict_fun::PredictFunTrader`、`std::sync::Arc<crate::service::predict_fun::controlled::r16_fixture::Facts>`、`std::sync::Arc<crate::service::predict_fun::controlled::ControlledSyntheticTrace>`、`std::vec::Vec<std::string::String>`。依据`predict_fun.rs:95`的pub(crate) controlled、`controlled.rs:418–438,466–467`的pub(crate) Trace/r16_fixture、`r16_fixture.rs:9–32`的pub(crate) Facts及`predict_fun.rs:108`的原trader，bot侧均可直接命名；不向签名泄漏CapacityTransport/PublicCashTransport/SyntheticRpc或受限current_takeover路径。Facts/Trace的既有可见性不修改，Trace.signed/posted为`std::sync::Mutex<Vec<serde_json::Value>>`，caller从**返回的同一trace**读sign/POST，不另造trace副本。

方法内部精确沿`capacity_tests.rs:228–231`先await原`crate::service::predict_fun::account::startup_history_tests::history_fixture("history_claimed_win")`取得`history/originals`，再调用原`r16_fixture::trader()`；原callee `r16_fixture.rs:459–474`真实返回顺序是`(PredictFunTrader,Arc<SyntheticRpc>,Arc<ControlledSyntheticTrace>,Arc<Facts>)`，故必须绑定`(mut trader,_rpc,trace,facts)`后返回时重排为上列公开tuple，不凭空换Facts/Trace。取该trader原client.synthetic为唯一`live`；构造原`CapacityTransport{history,live:live.clone(),originals,declared:2,tokens:2,class:"zero".into(),fault:"".into(),calls:Default::default()}`，外包私有`PublicCashTransport{history:Arc<CapacityTransport>,live:Arc<dyn SyntheticTransport>}`；唯一组合字面量在此方法内。S按`CapacityTransport::hash(0),hash(1)`原序产生，返回的seed_orders与写入原RunContext.reconciled_orders的Vec逐byte同序，保原六字段RunContext；trader.client.synthetic仅换为该wrapper。外层live及CapacityTransport.live均Arc::ptr_eq于**同一**原R16Transport，其facts/trace为原trader调用所得Arc，不重新调用r16_fixture::trader补返回对象。无生产类型/字段增加，不改既有capacity_fixture实例。

**全部实际caller路径与每槽实例关系（planned）。** 唯一跨模块caller是已准bot新叶`src/bot/runtime/live_control/tests/startup_history/startup_equity/rr27_cash_pending.rs`；该叶显式`use crate::service::predict_fun::PredictFunTrader; use crate::service::predict_fun::controlled::{r16_fixture,ControlledSyntheticTrace}; use crate::service::predict_fun::controlled::r16_fixture::Facts; use std::sync::Arc;`。其`rr27_public_account_pair_probe`的每个observe或verify独立调用`let (trader,facts,trace,seed_orders) = PredictFunTrader::rr27_public_cash_fixture().await;`，每槽全新client/raw cache/history ledger；`rr27_public_cash_pending_history_probe`在每次normal-origin或cash-target子进程开始仅调用同一表达式**一次**，同一返回trader交原broker/seed，facts用于该run官方结果，trace用于该runsign/POST独立账册，seed_orders为该run合法S。origin、目标及两冷槽不共享可变实例/已核cache；它们独立构造相同账户/同一原始现金锚参数，单run内整个发送/结算/cleanup始终使用该次实例。后续新增raw反控只能在此已准叶内用同关联方法构造后于原运输边界注入，不另造受限模块函数caller。Python两selector只调用bot叶进程/NativeBridge，不尝试Rust模块路径；bot绝不调用`...manual_restart_1d6a::current_takeover::tests::capacity_tests::rr27_cash_pending::public_cash_fixture`。不新增manual_restart_1d6a.rs/current_takeover/tests.rs重导、不修改生产可见性；仍只有原两个注册父项及两新叶。

`PublicCashTransport`只组合原始响应，不实现qualification/accounting：auth/sign及POST/取消（若被原cleanup调用）委派同一live；GET `/orders/{s0|s1}`、`/markets/{2000|2001}`、`/categories/capacity-{0|1}`委派history，live的两个market/token/order及orderbook委派live。matches按原query的orderHashes分流；无hash的全账户查询将双方完整raw pages按历史→live连接，再按8项/数字cursor有界分页，保留所有记录、字段和重复，未知cursor/hash拒绝，不先去重/汇总。RPC历史tx范围`[200000,200020)`及历史registry token1000..1003委派history，其余（含live receipt、全部现金balanceOf及当前份额）委派live；Gas仅本新cfg(test)场景按V1.73-A1提供合法固定初值并保原请求校验/错误，旧R16场景不变。**不能**调用CapacityTransport的collateral分支：其`:126–129`有独立+49.5现金偏移；新wrapper全部现金只取原R16 `98*WEI-spent_cash+paid_cash±cash_offset`同一锚，不用底层BookTransport的100锚、不人为topup/抵销已付历史。历史零赔只证明应付0、不宣称旧赢款已支付。新wrapper断言两历史raw owner=live identity、token/tx命名空间与两新路由不交叠；参数化反控错owner/token/页/收据/未知hash必须由原reader拒绝。所有冷槽重新构造该原始fixture，不带已核cache/ledger；运行槽只有同一live facts/trace实例，历史快照不随新发送改写。

**合法S→原writer→前驱→目标run的接线。** 在`tools/predictfun/tests/test_btc5m_reusable_restart.py`新增私有`bootstrap_public_history`，不改旧bootstrap_normal也不把其手填record当新来源。它仅提供有限初始TEST_FIXTURE guard/activation/确认及raw历史响应，使用原`launch._prepare_startup_equity`的真实observe→`_restart_fresh`→record/canonical-LF→`materialize_final`→verify与原`_create_file`/读回来产生初始origin的attempt/public-config/seed；初始fixture的来源文件、旧guard/activation和候选绑定须真实传入原`_read_startup_safety`，不得设总返回成功的recheck/资格mock。然后由原`launch.launch`（validate=原guard.validate_activation，controller=原control.run，仅存储/secret/进程传输替换）写原activation/dispatch并启动origin的真实seed/finalizer无发送正常N；其控制器退出事实取实际子进程returncode/完整collector，不手填exit0。origin仅为有限初始化fixture，不冒称经原_main完成，也不证明现实批准；它的S/对账/receipt是原writer产出且同账户/run/window/候选绑定。目标cash run必须再经**原_main**从该真实origin读取S/正常前驱，以独立新批准执行原两冷读、所有写前、原seed writer及唯一controller；其声明仍S，不手填attempt-reserved/receipt，也不复用bootstrap_normal:302–319手造record。历史集合/raw账册和目标origin/run/window/source关系在调用前冻结；任何原writer拒绝即真实失败，不退回手工补对象。

**native与原broker的调用点。** 新增`src/bot/runtime/live_control/tests/startup_history/startup_equity/rr27_cash_pending.rs`，在230行`startup_equity.rs`只注册cfg(test)子模块；两个ignored selector的共同前缀为`bot::runtime::live_control::startup_history::startup_equity::rr27_cash_pending::`，后缀为`rr27_public_account_pair_probe`及`rr27_public_cash_pending_history_probe`。前者沿现有NativeBridge observe/verify消息wire执行原`RestartObservation::from_frame/ReadOnlyRestartReader::observe`、`for_live/install_restart_entry_context/read_for_reconcile`并create-new写真实projection，供Python原writer；B独立组件wire输入不冒称由此zero-history reader覆盖equal-sum，不复制核验算法。每槽全新PredictFunTrader::rr27_public_cash_fixture().await/原六字段RunContext，历史及raw现金同源。后者为真实runtime子进程，不再从stdin读prepare JSON：启动时由Python test-only Popen transport从原**已验证的child command**取得本次公开config/manifest/context/run/window/auth/deadline/有序声明参数：lib-test进程argv仅`<test-binary> <完整selector> --exact --ignored --nocapture`，不把业务flag追加给libtest。仅该子进程的env副本显式设置`BTC5M_RR27_PUBLIC_CHILD_ARGV_JSON`（上述当前公开argv的JSON array）及`BTC5M_RR27_FIXTURE_CASE`（严格`normal-origin`或`cash-target`），不写平台/长期配置、不读取历史私密controller_argv、不传真实secret或记录值。Rust测试叶只解析该受限当前参数，未知flag、非法重复标量、重复订单声明、缺失或错run拒绝（原允许的逐订单重复flag仍按有序列表解析），并重新`for_live`读取同一final config；测试case与selector不得影响原控制器候选、metadata或命令校验。原`r25_seed_broker`设baseline=None，再`seed_predict`。stdin只交原`watch_control_channel`，绝不与NativeBridge/read JSON争读；ACK只由原supervisor耐久append后发送，不能沿旧run_successor:450–457先产流再打印文件的兼容传输。原control.run/build args/metadata/public_identity/完整supervise/store/exit采集不替换，Popen仅把测试native传输定位到该lib-test selector，并保真实cwd/stdio/shell=False/进程returncode。test binary不是普通ELF，此M2测试不主张普通main/生产账户执行；C的真实普通E仍独立完成。

runtime仅两种显式fixture case：`normal-origin`在真实seed后原DEADLINE/finish生成无新发送N；`cash-target`同一broker/原approved run/window/auth/params/emitter/gas/started/deadline，走上述原两发送与原finalizer。原`r16_cash_drive::resolved`及`candidate_tests::evaluate_live_round_with_core`直接只读复用；不调用send_round内部ack_next。启动时显式替换risk_fixture的默认身份、baseline、期限及phase1 clock；原资金/单笔/预算参数取该config不取测试默认。相位核心预热允许fixture原始历史行情，但不得把授权时钟推进未来：单独warmup FixtureClock从实际now−21秒到now喂原DecisionCore一次，第一笔再核当前真实UTC；第二笔复用已预热core、warm=false及更新到实际now的独立观测。原broker clock始终在批准started/deadline区间，pre-submit/最终发送门仍原样执行；不靠过期/未来时钟绕门或把两个市场初始时间随意改成另一轮。任何真实拒绝仍为失败。B pair/raw来源账册与M2完整流各自输出分开，均不产生旧PRE_SEND_EXIT basis；现有n25“seed后直接DEADLINE/attempts空”仅是正常origin模式，不是目标cash成功。

**同store/reader投影及禁止的捷径。** 当前公开Python node为`tools/predictfun/tests/test_btc5m_launch.py::test_rr27_public_cash_pending_current_entry`（原1677–1738，替换旧planned名），调用上述公开bootstrap及原_main，原control.run/supervise经隔离的真实native test子进程收完整目标run seq1→唯一FINAL，原validate/LiveRelations.stage/LiveEventStore.append耐久读回，原`finish_live_evidence:2024–2064`从实际退出和原final生成ended，再`read_live_run/check_ended/history_for_window`。NativeBridge负责prepare消息及完整进程回执，controller传输须转发完整原事件及ACK，不截取其中一段/不拼两个run；origin与目标分别独立进程/store。禁止用native_stream遇第二run便break、ended_from_native手填exit0或风险默认身份改名补流。Python期待D来自独立raw/sign/POST账册而非返回值；两次原seed读取与对应原文件SHA均真实消费。本段保留原接线合同而非声称方法尚未创建；已有resumed18开发M2失败记录见D6.5共同边界，完整链尚未通过，本Docs卡未运行。

**终态/审计的不可替代断言（V1.74替换原强制INCOMPLETE冲突句）。** 原两路由send_round实际ACCEPTED后，两market均有可信官方resolved结果（一零赔、一正应付），正应付未付款；原broker.settle_resolved/Facts、WAIT_CASH/CASH_PENDING与原cleanup/finalizer不换。FINAL必须`stop_reason=CASH_PENDING/stop_detail=None`、`takeover_required=true/cash_complete=false`、`unresolved=[]/audit_complete=true`；ended必须`incomplete_reason=FACT_INCOMPLETE/incomplete_detail=None`，其final_accounting与FINAL accounting精确相等。accounting估值域允许原真实`COMPLETE/NONE`且`pending_claim_value>0`，不再强制`INCOMPLETE/FACT_INCOMPLETE`；后者作为原合法分支保留。主控给定末次真实USDT atoms：pending=`2475000000000000000`、cash=`96000000000000000000`、cost=`1000000000000000000`、nav=`98475000000000000000`、reserved=`0`，只说明官方估值可知而现金未付，不是到账/无风险；这些是历史观察，严禁在fixture/事件中硬填为期望产出。原会计的official_claim/pending/COMPLETE逻辑不改，pending不得加进cash，不改cash_complete/takeover公式或ended事实域。共同门保留loss_latched=false、reserved='0'、正常cleanup、真实launcher/child双exit0、无signal/forced_cleanup及原完整audit；原history_for_window仍先执行read_live_run/check_ended/LiveRelations，唯一FINAL、末次对账相等及final-accounting等于ended.final_accounting仍严格执行。只改分类器不能代完整原生流；不截断/拼接run、不自ACK、不手造receipt/FINAL/exit、不facts.pay、不开放过期行情场景求绿。

**M2唯一差量closure ledger（仅两个已锚定冲突；既有CL1–6是承接义务，不新增finding/阶段）。**

| 冲突 / 原事实定位 | 既有必需 / 用户已批必要差量 | 不采纳的额外建议 / 闭合证据 |
|---|---|---|
| M2-PROJECTION；live_events.rs prepare_reconciliation:318–343保market1+2，prepare_final:439–465退休官方零赔只保market2，严格reader:550因此拒绝 | 既有必需：同run末次reconciliation.positions与FINAL.positions精确相等、保原始份额审计和全部未知风险。已批差量：只在live_events.rs抽取共用持仓投影，两个producer同一规则/分组/排序/成本，不改reader或会计；实现边界见下段 | 不采纳：放宽相等、丢末次对账/FINAL、去掉原零赔审计或按market号硬编码过滤。原两发送/官方结果→cleanup→唯一FINAL→原ACK/store/严格reader的完整正流与零赔/未知/外来/未确认反控实际通过才动态闭合；本卡仅静态定义 |
| M2-VALUATION；本段修前强制accounting INCOMPLETE，原live_accounting.rs:448–502在完整官方结果下实际COMPLETE/NONE；launcher:614–615只收旧tuple | 既有必需：现金未付仍pending>0、cash_complete=false、takeover=true、ended FACT_INCOMPLETE及全部原exit/audit/loss/reserve门。原已批launcher窄资格和旧合法INCOMPLETE分支继续；Pascal“同意 请继续”本次唯一追加为公开test_rr27_public_cash_pending_current_entry四参数共用原1716行精确COMPLETE/NONE断言，完整限制见下段 | run4539 REVISE/open0/1/0及comment4944唯一MAJOR是该共用断言仍强制INCOMPLETE，与完整官方结果真实COMPLETE/NONE冲突；本V1.75原位同步用户决定闭合其设计契约，不改旧Gate裁定。不采纳任意改expected/宽泛or/skip、改会计造缺数/现金、COMPLETE一概HEALTHY或混故障放行。None正控/三原反控、独立旧合法INCOMPLETE分支回归及全部安全反控仍须原消费者实际运行才动态闭合；本卡未运行，旧失败不回写 |

**投影的精确最小接线。** 只改BOT `src/bot/runtime/live_events.rs::prepare_reconciliation/prepare_final`持仓构造及同文件私有共用helper/必要测试；复用现有`settled_holding(inventory,credit,outcome)`，不另实现结算/会计。共用视图为尚未结清的本窗风险持仓，按market/token确定归属、同token聚合原成本并按原market/token排序；两producer均由同一locked ledger及对应权威account snapshot产生该视图，FINAL不能复制缓存事件数组或捏造一次新对账。对账侧仅在该token全部归属记录已Closed且原有效reserved为零、与权威数量逐atom相符、同账户/market/token的原官方结果已确认且满足原settled_holding条件时退休已结清数量；零赔须是原官方零赔而非价格0/缺结果，正款仅原精确claimed到账可退休。聚合不全/数量不符/来源未知时不得减去该份额或把foreign/positions_explained变真；保留原拒绝/不完整/foreign标志，不把多record的首项结清当整token结清。FINAL侧保留原未结清ledger持仓及原claimed_win精确解释规则（不能因snapshot空就删local风险）；与对账共用相同判定、分组/成本/排序，若两来源真不一致应真实拒绝，不能强求表面相等。保留原execution、官方payout/CONFIRMED中的原始position_net_atoms、claim_value及支出审计；原net_inventory/net_cash/claims/attempt_outcomes、原始snapshot均不回写清零，不增wire字段/新event。不改unresolved、risk_exposure、cleanup、execution_complete/cash_complete/audit_complete/takeover或控制状态公式。M2结果必须两视图同为仍未付款的market2，market1零赔原始份额在原审计可追；同文件测试/原已准叶覆盖零赔保审计、无官方结果不退休、foreign不被吞、多record数量不符不退休，以及现有claimed精确核销不回归，严格reader保持只读。

**launcher窄资格的精确布尔差量。** `_stopped_window_kind:598–617`先保原共用拒绝（loss/audit/双exit/signal/forced_cleanup）、settled=`reserved=='0' and unresolved==[]`、原HEALTHY及其它分支顺序不动。CASH_PENDING的stop/detail、takeover/cash_complete、ended reason/detail及_atoms(pending)>0合取全部原样保留；仅把accounting旧tuple要求替换为`(status=='INCOMPLETE' and reason=='FACT_INCOMPLETE') or (status=='COMPLETE' and reason=='NONE' and final['execution_complete'])`并以括号纳入该CASH_PENDING合取，不让or越过前置。新增COMPLETE支路仅服务经原严格reader与完整原生官方结果证据验证的估值完整/现金未付组合；不能绕过check_ended/来源或用分类器单独证明官方可信。COMPLETE/FACT_INCOMPLETE、INCOMPLETE/NONE、CONFLICT、未知或缺accounting、pending为空/零、cash_complete=true、takeover=false、执行未完整的COMPLETE、其它stop/detail/ended故障及原混故障均不得获此资格。测试在原已准Python文件和Rust叶内补差量；唯一已批expected例外仅当前公开node `tools/predictfun/tests/test_btc5m_launch.py::test_rr27_public_cash_pending_current_entry` 原1716行改为精确 `assert accounting['status']=='COMPLETE' and accounting['reason']=='NONE'`。四参数None/mixed_reason/forced_cleanup/missing_accounting均在各自1731行故障注入前核同一完整可信官方原流，故同一例外适用于全部参数，不用宽泛or让不确定估值过关；其它expected一律不改、不删除/放宽/skip。独立保留/新增旧合法INCOMPLETE/FACT_INCOMPLETE分支回归，不能靠制造缺数据/改现金/FINAL将本公开场景凑回旧expected；原会计COMPLETE逻辑及严格reader不动。原历史run018四case和旧失败原样保留，不执行其私密argv读取。新分域反控不是放松资金/当前风险/双冷读/完整seed/最后发送门。

**原四case及新增拒绝义务。** None正控必须核原consumer返回S有序前缀、完整D恰4及与独立账册精确相等；其余三case分别只变incomplete_reason=OUTPUT_INVALID（mixed_reason）、forced_cleanup=True、移除final_accounting，必须由原consumer拒绝。再逐一缺成员、多未知成员、重复声明、错合法来源/SHA、账户/候选/代际或run错配拒绝；覆盖S/A交叠保序和重复ACCEPTED不多计的独立对照，不用拆多个run的事件拼成目标完整run、截流或选取部分流冒正控。旧run018私密argv/历史seed永不由新公开夹具补造，旧精确回放仍UNPROVEN。

**当前唯一源码allowlist（原11＋live_events.rs，交原Gate裁定）。** 以下十二条均为BOT相对路径，取代旧数量/只读限制但不叠加历史阶段范围；本Docs卡仍只能写原三正式文档。未来原Implement生产差量仅原两Python加live_events.rs投影，测试必要差量优先既有已准叶及同文件测试，不新增第十三路径/平行运行时：

| # | BOT相对路径 | 本次职责边界 |
|---|---|---|
| 1 | tools/predictfun/btc5m_pre_send_exit_recovery.py | 原B共用段/固定资格不变；新普通候选必要有限selector/manifest绑定 |
| 2 | tools/predictfun/btc5m_launch.py | 原CL3构造段；仅上述CASH_PENDING窄资格及新普通候选必要有限绑定 |
| 3 | tools/predictfun/tests/test_btc5m_pre_send_exit_recovery.py | 原B/ordinary断言及本候选输入绑定 |
| 4 | tools/predictfun/tests/test_btc5m_launch.py | 原CL3/M2完整四case及最小分域/制品反控；仅本公开node原1716行精确COMPLETE/NONE已批例外，其余expected不改/不skip，独立保旧合法INCOMPLETE分支回归 |
| 5 | tools/predictfun/tests/test_btc5m_control.py | 原CL4当前身份两node及必要候选绑定，不扩大控制职责 |
| 6 | tools/predictfun/tests/test_btc5m_reusable_restart.py | 原C/origin/NativeBridge/Popen及新普通候选隔离fixture绑定 |
| 7 | src/service/predict_fun/account/manual_restart_1d6a/current_takeover/capacity_tests.rs | 原注册父项，不新增注册/职责 |
| 8 | src/service/predict_fun/account/manual_restart_1d6a/current_takeover/capacity_tests/rr27_cash_pending.rs | 既有cfg(test)共同raw运输/同facts/trace和A1 Gas边界 |
| 9 | src/bot/runtime/live_control/tests/startup_history/startup_equity.rs | 原注册父项，不新增注册/职责 |
| 10 | src/bot/runtime/live_control/tests/startup_history/startup_equity/rr27_cash_pending.rs | 既有两个selector/原两发送/官方结果/cleanup完整原流及差量反控 |
| 11 | src/bot/runtime/live_control/tests/startup_history/startup_equity/current_takeover.rs | A1 n25_entry_native_probe原proof适用性精确测试例外不扩 |
| 12 | src/bot/runtime/live_events.rs | 新增权限仅上述共用持仓投影/同文件必要测试，不改会计/控制/现金/退出门 |

生产只这两Python与一个Rust投影；`live_accounting.rs`、`btc5m_live_events.py`（尤其FINAL等于末次reconciliation）、`btc5m_control.py`、`local_signer.py`及控制核心均只读。原两个注册父项/两个测试叶/RunContext六字段/无重导及CapacityTransport history-only哨兵不变，不读冻结loader/未知私密源。G3基线按卡面已知launcher2301、test_launch2285、reusable_restart1454为1201–2400受控扩张：只沿各自既有分类/fixture/运输职责增加本差量，不扩框架；达到2401或下一次实质扩展触及新职责前触发另行拆分Design/独立审查，本卡不拆。test_control2727沿既有架构例外，仅原身份断言/候选绑定，不增加业务职责；触发新控制职责/跨测试公共框架或继续实质增长须另获拆分/迁移设计，不以既有例外无限追加。live_events当前700仅投影内聚，不能顺带重构控制/会计。原独立Gate核最小差量与G3边界，最终Validate仍独立，不新增Gate或借G3开重构。

**普通候选create-new及公开身份闭包（替换“无条件复用v3”的旧决定）。** live_events.rs是生产Rust投影变更，不因函数小/测试通过而沿用旧普通ELF认证；逐目标以实际真实.d完整输入判断影响，受影响目标必须在最终Rust源码上原工具链`--locked --offline`真实构建，保真实构建argv/native exit/target/ELF与原生成.d，禁止只换SHA冒新build、删depfile输入或伪造manifest。只按公开明确输入（最终源raw bytes、Cargo.toml/Cargo.lock及真实.d所列原允许输入）取证，不用冻结loader/私密历史/source表成员补依赖；未知/禁止输入是该分支STOP，不挂载/fake/转换，不能为了.done绕过。

create-new命名仍固定在唯一原报告主题`data/reports/2026-12-09-btc5m-r27-offline-candidate/`下：主控本轮已核两旧v3真实.d均含live_events.rs，故两个ordinary实际均受影响，最终源码上分别fresh `--locked --offline`真实构建并保真实原生成.d；本轮不得复用旧reader冒新候选。四目标沿既有命名为`evidence/artifacts/recovery-m2-v1/{polymarket-toolkits,polymarket-toolkits.d,btc5m_reconcile,btc5m_reconcile.d}`，不新建m2-v2/v4/其它目录。新普通manifest仍唯一`evidence/artifacts-recovery-m2-v1.json`，同原真实schema/消费者，逐目标实测ELF/depfile/Cargo全输入绑定，均记fresh；构建依据放原证据而非擅扩manifest exact键。任何指定新目标已存在/半成品冲突即STOP报告，不覆盖v1/v2/v3/resumed18及以前原件。新ordinary与必要lib-test分列；test build不是普通ELF，不用lib-test的.d冒ordinary.d。未构建不填SHA；这是既有受影响fresh规则实例化，不扩大范围。

绑定顺序固定：最终Rust→双fresh ordinary ELF/真实.d（两目标实际均受影响，不复用旧reader）→新immutable manifest→仅上表两Python内必要有限selector/manifest登记及既有双causal pin核对（值未变不改）→最终十二路径/普通depfile公开输入的精确source union→原public_identity/candidate_identity→本attempt公配/批准/seed/A4与实际child binary/manifest。两Python自身raw SHA及新live_events.rs必须在当前candidate.files/source union按同canonical路径唯一登记；同路径不同SHA/新旧候选身份混用即拒绝，不更改source union算法或删旧来源。以原已准测试runner/fixture的既有R25_LIVE_BINARY/R25_RECONCILE_BINARY及按候选的控制/签名器测试绑定定位本候选，原public_identity照真实raw bytes运算；若既有测试LIVE_PATHS集合未列live_events.rs，仅在已准测试fixture候选输入集合显式加入该公开路径再调用原算法，不修改只读control/local_signer生产默认或造一个成功返回。新finite登记只收实测普通目标及唯一新manifest，不通配路径/SHA、不放宽旧有限release资格。普通输入若实际包含Python形成循环、需额外写路径或同binary键冲突不同manifest，立即STOP该分支交主控精确缺项，不构造固定点/改旧manifest；不以再取私密源“修好”。

新证据后缀固定`-m2-v1`（candidate-manifest-m2-v1.json、coverage-m2-v1.json及该attempt独立native/collector回执），按create-new记录源码/三文档raw SHA、双HEAD、完整参数nodeid、两ordinary均受影响fresh的依据、普通/测试制品、R25变量实际路径、source union、公配/candidate/attempt身份及真实native exit；本段不填尚未构建的任何摘要。原唯一report.md只追加该次索引/结论，旧正文/失败/回执及resumed18前证据不改，本Docs卡不写报告或制品。新身份下M2完整四case/投影与资格反控、受影响Current/来源/写前/seed及E→N→直接后继必须fresh；无影响历史结果逐候选/输入/依赖/条件才可复用，旧v3 E/N/A4不能改标为新身份。独立Validate按原职责复核新候选依赖与实际原消费者，不扩完整工程范围/长期服务。

**退出/范围。** 以上只同步已批M2最小差量及原可证伪义务，不重做既有fixture设计；开发M2仍失败，不是工程PASS。独立Gate仍要核原writer参数闭包、Popen/控制ACK实际接线、raw transport路由/共同现金锚及身份依赖；发现实际缺路由/绑定/必要文件或不相容制品即REVISE，不把未定义选择交Implement。实施后当前身份两node、完整CASH_PENDING四case和新增反控必须最终候选fresh通过；旧R3/018原FAIL/NOT_RUN及精确bytes能力UNPROVEN不变。来源/账户/当前风险/锁与发送门不是历史豁免。

##### R27.D6.5.5 CL5：核心恢复、复用适用性与最终独验

| 命题 / 当前consumer定位 | 已有证据与适用性 | 合法输入/原node映射及退出条件 |
|---|---|---|
| A原producer→supervise→LiveRelations/stage→append/read_live_run；D2/D6 RR27-01..06 | 旧事故87/88只证明旧拒绝，开发者A日志仅其候选；不是B恢复或独验 | 原r16_diagnostics timeout/403 probe＋`test_btc5m_r16_integrated.py`原消费者；最终候选完整新原流/耐久ACK及逐atom/顺序/经济幂等反控fresh，归档重放不顶替 |
| 原 B L1 的故障前驱→I/F3→A4→启动；D6.1/2、RR27-07..12 | resumed9、resumed14 证据各留原候选；故障接管成功不再支持 | 232827/0942 从原入口早拒。I/F3/P1/A4、旧订单、现金与来源核验保留组件止点；共有双读/写前、CAS、dispatch、完整 seed 另须在合法 E/N 上实测，不用入口早拒覆盖晚期风险门。 |
| L2多未决实际共用判定；D6.3/4 | resumed10两行×17/旧RED与后继结果保留，不能外推L1 | 原`reconcile_recovery_constraints/qualify_business/capture/check_facts`及专用`rr27_l2_python_consumers_probe`最终test binary运行，两行exact、缺/多/重复/单项Unknown/S漂移但Q1聚合同及清理反控；来源入口NOT_COVERED明确不变 |
| C最终source/双pin/真实.d/manifest/公配/attempt/A4/有限release | resumed14固定v3与resumed15单node1PASS；旧v1/v2/run4489只各候选，非新候选PASS | D6.5.4受影响ordinary/真实.d/新manifest与source/公配/attempt重绑，CL2两端selector/重复qualifier/原E→N/后继；本轮两ordinary均受影响而fresh，不复用旧v3 reader，不修改旧manifest/.d、不自动v4 |
| 旧manual269/公配/attempt；`test_rr26_manual_0942_shape_original_consumers/test_rr26_manual_two_successors_same_code/test_rr26_manual_pre_activation_drift/test_rr26_manual_machine_protection/test_rr26_equity_and_seed/test_rr26_cas_and_write_unknown` | manual269/native0是开发者旧候选记录，不是本轮全跑；旧公配/attempt不可迁移或改写成当前 | 每完整参数nodeid登记候选HEAD＋实际dirty SHA、普通/测试制品、输入/声明/批准/时钟、import/源/依赖条件、实际consumer与native exit。完全适用才复用；影响身份/来源/时点/写前/seed则fresh补该节点，参数映射未知仍OPEN，不按数量或测试名签收 |

最终Validate必须独立于开发者：reviewer在本人scratch以最终冻结源码`--locked --offline`构建**必要test binary**（lib及实际bin attach测试目标分列），记录实际输入/target/二进制SHA与`--list`精确selectors，再在CL1隔离根执行最终候选原消费者及反例；普通双ELF按D6.5.4本候选实际认证路径使用，本轮两真实.d均含live_events.rs，故两目标分别fresh真实build/真实.d；不拿旧v3 reader或live冒新候选。开发者21/1/269或多轮覆盖账本不代签；只复用仍适用历史基础，最终核心链及改变后的消费者须独立fresh。每参数保留原日志native exit/FAIL/ERROR/NOT_RUN，新结果只更新该映射，不把合并覆盖叫一次全套成功。`full_logs_persisted=false`及被拒日志搬运/缩减保持原记录，不为整理重跑被拒动作。

##### R27.D6.5.6 CL6：三类签收、decision-required与权限矩阵

下表为 V1.75 时点；本轮工程签收仅按上述直接续跑口径及仍适用的 CL1–5。固定历史和退役人工接管均不能签为可恢复；现实账户与生产单列 HOLD。主控读回本轮三文档/摘要后才可另行恢复原实现卡及其后独验，不新建或自动放行任何阶段。

| 结论域 / 相关ledger与consumer | 静态设计闭合栏（仅作者候选，待原独立Gate） | 待实施动态NOT_RUN栏 | 历史未证栏 / 不可推断 |
|---|---|---|---|
| 本次离线工程候选；RR27/RR26原_main/native/写前/seed及CL1–6 | CL1原G0–G7/ordinary及A/B/C实际consumer/公开正反控按D6.5.1/1a；CL2原A4/直接后继与差量定位按D6.5.2；CL3真实_rotation_client/原_barrier_collection接线按D6.5.3；CL4关联API/共同raw/原writer/真实ACK/完整CASH_PENDING按D6.5.4；CL5最终fresh独验按D6.5.5；CL6结论/权限/退出按本节。均为可执行设计候选，不是Gate PASS，任何实际未定义输入/consumer/绑定仍REVISE | B/C及M2既有开发证据只按候选/输入/依赖复用；resumed18子集41PASS/1FAIL及E→N2→N3正链不代全反控或独验，M2两冲突待最小实现/完整流fresh，CL5未独验。原Gate及主控签收精确范围后才续Implement，核心全部真实完成才交独验；最终fresh通过才离线工程验收。工程仍INCOMPLETE_NOT_FOR_RELEASE，文档M2_ASSERTION_DOCS_PENDING_GATE | 作者静态核对不代独立Gate/业务PASS；旧候选测试不自动适用于新候选，不把planned列为已实现或以生产HOLD免核心义务 |
| 未证历史发布/字节回放；A固定RUN/bytes/release/因果成功、R3原_assert_r3_identity、run018原声明 | A及旧精确成功本次不支持/UNPROVEN，不申请私密payload，严格资格/拒绝代码不变；B/C与CL4通用逐断言补齐，不整包豁免，不再将“未来获安全原件”设为核心唯一前提 | 新B/C/CL4对应覆盖仍须实施/最终候选fresh运行；不是重放被冻结的旧fixture，也不为其补运行状态 | 原R3 FAIL、run018 NOT_RUN、117 setup ERROR和ordinary独立FAIL不改判；B成功不代C/C成功不代A，旧精确bytes能力UNPROVEN |
| 真实生产资格；账户、事故hash终态/否定来源、地区及另次启动门 | 原账户机器事实/权威not-found/403 jurisdiction及实际历史出口/另次Pascal启动批准仍各自必须，不纳入本卡静态闭合承诺 | 本卡无查询/写入/签名/交易许可；生产动态NOT_RUN，此栏不构成未来自动执行授权 | NOT_ESTABLISHED / NOT_AUTHORIZED / HOLD；合成订单终态/finite operator fixture或离线工程PASS不能代签 |

**最小后续范围与顺序（不是本卡代码授权）。** 当前仅交三文档分层候选待主控绑定新三SHA、续原独立Gate；不新建卡/阶段、不自行解锁。原Gate仍须核整张CL1–6/G0–G7映射及实际consumer/输入/绑定，未定义即REVISE，不以planned掩盖finding。Gate通过且主控签收D6.5.4精确白名单后才续原Implement：安全scratch/两新Rust测试叶→CL2真实E/直接后继差量定位→B共同段/CL3同文件生产client最小提取及公开测试→M2共同raw运输/原writer/真实ACK完整流→身份/来源/公配/attempt及受影响旧node补测。CL2不预判fixture或产品归因，不为整理重做已完成D5。本轮两ordinary受影响fresh已按D6.5.4定义，无需为同一规则实例重复索权；仅额外未知/禁止输入、循环或冲突停止相关身份分支报精确缺项，固定v3不覆盖/自增v4。工程必需全部真实完成才交原独验，reviewer本人scratch必要test-build/fresh消费者与反例不省。原Gate保持blocked待主控核对本轮文件/新三SHA后单独绑定并解锁；不自行改Gate/Implement/Validate状态或依赖。

### R27.D7 实施顺序、回退与交接

1. 当前RFC V1.63/SPEC V1.64/Design V1.75为M2_ASSERTION_DOCS_PENDING_GATE精确同步候选：仅D6.5.4已批公开node单条断言例外及双ordinary实际受影响fresh实例，投影/现金分域/十二路径/G3不重议；run4539 REVISE/open0/1/0及comment4944保留。run4537墙钟超时、resumed18开发子集41PASS/1FAIL及旧run4525候选/run4526 REVISE保历史；A固定历史成功UNPROVEN/不支持，B共用安全段、C当前原_main完整链及全安全反控不减，M2未通过，本卡动态NOT_RUN不代工程或独验PASS。主控绑定新三SHA后续同一原独立Gate，不复用旧V1.67 PASS、不改run4522/4524历史裁定；未定义核心输入/绑定仍REVISE。D3a.1/D3c旧无LF/新单LF、7语义/2包装器/3索引、D3a.2/D6.1代际/8角色/有限确认/完整D来源、D6.2冷raw transport、D6.3 L2实际判定及止点、02b四层保留。不建卡/改图/自行解锁，不把not-found缺口写成事故已恢复。
2. 新Gate通过且主控签收原Implement精确续接契约后，沿原`t_c28bdd07`继续；只按D6.5.4在原11路径基础上增加live_events.rs投影差量、launcher窄资格及必要同文件/已准叶测试→受影响ordinary真实build/原.d/新manifest→精确source union/公配/attempt重绑→受影响原消费者/全安全反控fresh。已完成且仍适用的基础不重做，不把旧阶段24/5/11路径叠加；原live_accounting/严格reader/控制核心保持只读。live_events.rs及其实际ordinary依赖闭包已属本次明确批准范围，无需为同一差量再申请；额外必要写路径/未知私密输入/循环或同binary键不同manifest仍精确STOP该分支，不偷扩范围、造值、覆盖旧v3或自增v4。
3. 最终独立Validate按D6.5.5在reviewer本人scratch构建必要test binary并执行最终候选原消费者/反例，记HEAD+dirty SHA、test/普通制品及双pin、argv/cwd/native exit/每参数输入与未覆盖。作者静态自检/旧Gate/开发者日志均不代签；D5.4 stage/取消已有21自测及v3制品/身份证据只按其范围复用，不写仍全部NOT_RUN或全部PASS。核心必需齐全才能原Implement交接、独验fresh通过才可离线候选验收。
4. 发布候选/当次账户安全结论/地区资格及历史实际出口/另次Pascal启动授权四者独立。POST jurisdiction403未解决即HOLD，不能通过proxy/VPN/key/账户/endpoint规避，不实盘试403。无当前账户证据不准入，A通过不推B/C通过。
5. 回退仅指未来未发布候选停止使用；本卡及未来失败均不得reset/stash/clean/删旧证据、改旧ended/FINAL、清guard/latch或换身份重试。任何activation/CAS结果未知保持原屏障STOP；不自动恢复旧配置或交易。

修前V1.63交接为**DESIGN_READY_FOR_REANCHORED_GATE**，已由run4500仅静态核准；下述01a/01b/02a/02b仍是修前闭包及覆盖边界，不等于当前delta Gate/业务/账户PASS。01a→D3a.1/D3c及RR27-09/12统一旧canonical_no_LF、新H(X)单LF/raw文件三域，不改旧值；01b→D3a/D3a.1唯一7语义严格＋2包装器登记＋3测试path存在性索引，不造冻结digest/不信bool；02a→D3a.2/D6.1–3/RR27-07/08/09/12：7归档＋1fixture、0942仅对照、232827 guard/activation原验、operator S3有限合成、完整D生产来源等式、三槽原Current/history_execution/P1与原写前/seed、L1单hash全入口和L2多未决实际判定及明确止点。02b原attach/run调用及四层分列仅CLOSED_DESIGN_ONLY，完整网络run仍NOT_RUN。RFC V1.54/SPEC V1.55同步用户已批准测试边界，不称旧PASS覆盖本次。

**历史V1.64交接：DELTA_DOCS_READY_FOR_INDEPENDENT_GATE（不作为当前指令）。** 仅完成Pascal comment4867已批准局部契约修订；本卡未改源码/测试/配置/pin/旧制品、未构建/跑cargo/pytest/launcher或普通ELF。原Implement blocked、最终Validate不释放；待主控核最终三SHA及新独立delta Gate，不以作者自检代Gate。文档修订完成≠实现/独验/账户/生产完成；D6.4各未完项仍真实未闭合，历史resumed10 INCOMPLETE_NOT_FOR_RELEASE/native101与run4495/4497 REVISE不改判。

**仍未闭合/仍HOLD：**not-found权威否定来源、403 jurisdiction与历史实际出口、事故账户结论、现实operator/后继授权和真实账户能力；synthetic正控不是实证，232827可否恢复不作承诺。run4491 BLOCKED、run4495/4497 REVISE、历史comment4818来源裁决阻断与旧SHA全留；4818等待已被Pascal分层授权解除，不再作为当前阻塞。本卡未生成fixture/改实现/跑构建或业务/账户/网络，动态路径NOT_RUN，不抹去既有开发自测。作者定向静态检查/native exit及最终三SHA仅Kanban交接；V1.64当时泛Markdown checker OMITTED、旧exit1/35项残余未重验均属历史记录，本卡实际静态检查/残余归属见Kanban，不称全文ALL CLEAN。本卡无新下游、不复活SUPERSEDED旧图。

**历史V1.67交接：HOOK_DOCS_READY_FOR_INDEPENDENT_GATE（非当前指令；现行替代见D6.5/D7.1–3）。** 本卡只改三文档及本profile scratch静态材料；A–E分别见D5.4接缝与真实拒绝/取消、旧权限替代、D5.1固定v3五路径及双表、五源码矩阵/无环冻结、D6.4/D7现状与终态。主控核三SHA后fresh独立静态Gate并签收才续原Implement；本卡complete仅交文档，不解锁独审或原Implement，不重建任务图。旧R3两严格正控FAIL、run018四参数缺无认证且绑定原run完整声明、敏感loader FROZEN_NOT_RUN/精确legacy必需NOT_RUN、旧A4/公配/attempt/历史适用性及最终独立Validate仍开放；必需未齐原Implement不能complete。账户NOT_ESTABLISHED、生产NOT_AUTHORIZED/HOLD、20%/K0/预算/期限/锁/majority/CAS及not-found/403/历史出口/另次启动授权不变。

> R26以下保留历史设计。其planned、新增helper、1生产+2测试、待Gate等仅指当时版本；当前状态与权限以R27.D6.5/D7及页首为准，D5.4/D5.1是已交历史只读范围，既有run4489适用范围不被重写。

<a id="r26-reusable-restart"></a>
## R26：原入口可复用显式新轮的最小Design（2026-12-08）

本节系 R26 基线。当前 R27 不走以下以 S3 取代 N/E 资格的人工启动分支，也不以旧源码曾可接管视为现行许可。

### R26.D1 结论、删减与真实基线

本节承接RFC V1.49 / SPEC V1.50 R26（业务语义仍为T1 V1.47/V1.48）及[已批准评估§0](../../../data/reports/2026-12-08-btc5m-incident-takeover-assessment/report.md)。人工`startup_equity_percent_v1`、完整S3/F2/A3=/3复用原有限接管，不再统一要求旧Q/N/E、完整旧审计/child退出或旧路径追溯合规。不catch严格证明失败再降级，不补第三类kind/schema/凭证/许可，不把任意INCOMPLETE当自动安全。严格N/E的历史证明强度不变；0942在该域仍缺证、三个complete=false/PnL未知，人工新轮不能补旧账。

**当前已实现，只定向回归：** 最终T规范四层路径/真实child argv写前门、动态Current五元组、`validate_live_start`、容量/参数化/RPC脱敏、双读/seed与锁CAS。旧D1的“仍接受custom/入口now日期”、旧D2的“Python/Rust仍固定OLD”、新建collector/path helper和7+7/4已不再是本次待办。当前共享工作树与旧独验t_88df1a7f/run4479均只作为其适用的旧N/E离线基线，不签收本次人工差量。

继承基线ROOT HEAD=`8d43df86426412f5c255e7f5efc2e5c40f2855a6`、BOT HEAD=`618b99d74540dc2f4f219eb58137d055c4f8d701`。本卡开工RFC V1.48 / SPEC V1.49 / Design V1.58的SHA依次为`7e35cb189606cc6426eaf4b9c494d0c8104421b73007210bbbc8b6ffeae17f6f`、`44fe6193e9e43c98b1fd0f0b354c322ae759b1e2a25165fbdbe864d43b5a6fc3`、`c318de06d2cab8b1afe9efce8c5a622a67b0d38c68b28f1fdfba2f8004d63e73`，原字节留本profile scratch/t_d48add72-before；三目标开工即dirty，仅比较本卡前像，不把累计HEAD diff归本卡。旧run4470/4482 REVISE与历史FAIL保留；旧行政HOLD不是新实现主路径。修订交新的独立Gate，不复用run4482为通过，不创建Implement。

**真正实施缺口是launcher三处解耦及独立保护读取：** `_main:1921–1926`强制N/E；`_prepare_startup_equity:1592–1593`强写资格；`activate:1972–1979`把共同复核挂在资格属性。旧真实latch拒绝实际藏在`_stopped_window_kind:588–591`/`_stopped_window:1235–1241`；删N/E后不会自动保留。`_read_startup_safety:1500–1550`只检S3及来源hash，Rust Current:110–113只检人工bool，不能生产真实保护事实。本修订在同一launcher新增私有有界读取/比较（D3a），并接到首检、activation/rotate/dispatch各前门；仍1生产＋2测试，不改Rust或协议。`_current_history_record:934–986`已有不依赖资格字段的真实历史解码，不增加祖先递归。以下行号为开工定位，实施以符号为准。

### R26.D2 producer→consumer闭包与最小职责

| 通路/真实owner（以下源码均BOT相对） | 本次差量或复用依据 | 摘要/反例消费者 |
|---|---|---|
| `tools/predictfun/btc5m_launch.py::_main/_read_startup_safety`及planned私有`_read_predecessor_protection/_recheck_manual_inputs` | 改：人工不调用N/E；从真实guard/activation绑定的唯一直接前驱目录读D3a五原件，独立解析保护；S3来源校验仍保留，非事实替身 | 首检冻结原字节/身份，写前重读与原冻结值比；旧缺账正控与真实latch/硬停负控 |
| `_prepare_startup_equity`→`equity.bind_observation/materialize_final/validate_final` | 只改record资格写入；首读/Q1、唯一FINAL、第二独立读不改；整个实际reserved canonical+LF SHA绑定A3 | 无资格record、verified SHA、首读/context/safety/Q1及新候选/旧guard/activation摘要 |
| Rust `manual_restart_1d6a::{parse,for_live,check,check_attempt}`、`current_takeover::{bind,matches_predecessor}`、`percent/observation` | 不改：外层check:366–372已只对Current匹配同一动态OLD；其它variant仍固定OLD_RUN_ID；bind:89–155已有新旧ID/声明/账户/确认/时效校验，不消费Python资格标签 | S3/A3混形、动态OLD错配、金额/时效/新ID重放，严格/2不泛化 |
| `runtime_claims.rs::read_runtime_account_observation:934–939`→`runtime_claims/current_takeover.rs::qualify`及`startup_history.rs::reconcile_account_history:586–686` | 不改：机器当前现金/Gas、完整挂单/持仓/分页、完整已知声明及订单终态/份额/义务→原Q1 | 非空历史终态、Unknown/账差/未决或在途发送/未解释义务、重复/分页不全拒绝；人工不证明旧派彩到账 |
| `launch.activate/rotate/dispatch`→原`control.run/run_live/validate_live_start` | 改：三接缝各调用同一D3a私有复核，独立于qualification；原publish→CAS→dispatch顺序不改，只比较本阶段预期guard/activation转移 | 激活前注入拒绝三计数0；发布后/轮转后注入按已发生写分阶段STOP，不谎报零写，不回滚/重试 |
| `src/main.rs`→`config/controlled_live.rs::{for_native,read_live_context}`→RunContext→`bot/runtime/live.rs::seed_predict`→`manual_restart::seed_cash/OpeningCash::bind/check`→Current/Q1 | 不改：新规范路径/native终检、同一批准/账户/风险上下文到真实seed，成功才安装baseline | 第二读/seed精确K0；seed拒绝可已dispatch1，但新增RESERVE/签名/POST0、baseline未提交 |
| `_current_history_record`→严格`_stopped_window/_qualify_predecessor`与下一轮人工入口 | 不改：原A3/Q1/首读/dispatch/旧guard/activation及record原字节SHA已锚定，不读qualification、不追祖先A | B无资格record＋B原正常终态→C只认B；旧批准/已用attempt/祖先替代拒绝 |

真实producer是Rust `live_control.rs::refresh_live_risk:1630–1646`置sticky `run.loss_latched`/调用`run.stop`；`RunControl::stop:291–325`保存first-stop及detail；`live_events.rs::state_accounting:168`、`prepare_lifecycle:298–313`和`prepare_final:473–490`投影accounting/loss_latch/stop/final；Python `control.finish_live_evidence:2022–2062`把原final accounting/reason写入ended，不能发明缺失final。没有名为HOLD或other_hard_stop的原生持久化字段；它们只按D3a确有来源的stop判据解释，不读取报告标签当事实。由这些真实字节的现有schema可在launcher独立读取，故无需Rust变更；仍须后续跨语言实测。S3=/3动态身份和历史T解码复用；当前机器Unknown仍STOP，不新增隐藏writer全集证明/付款重扫。

### R26.D3 三处接线与共同安全独立复核

1. 只对原INTENT+`startup_equity_percent_v1`+完整S3=/3人工流程移除首次`_qualify_predecessor`、其orders比较及qualification缓存；声明仍来自已核S3，与CLI及原native完整结果比较。不先试N/E再catch降级；/2、legacy及独立严格helper不改。
2. `_read_startup_safety`仍读`input_root/takeover_ref/attempt-reserved.json`（≤49152字节、canonical+LF），核真实来源/owner/无symlink/路径/时效/确认/账户/chain/deployment/直接前驱五元组/旧activation/声明。最多16唯一来源、每源≤1048576、合计≤4194304字节。首检保留在账户锁内、reader之前；冻结独立的S3值、完整candidate identity、完整旧guard与activation原字节，不保存会被刷新覆盖的args引用。
3. 人工record省略**整个**`predecessor_qualification`键，不写null/空对象/伪N/E/事故kind。其余`reserved_utc/run_id/maximum_controller_invocations=1/automatic_retry=false/restart_preparation`保持原producer。先在内存构造reserved canonical+LF，对同一字节串求SHA给唯一`materialize_final`，落盘/读回必须逐字节相同；旧含真实N/E投影record不迁移/删字段重算。
4. 原首读后、第二读后已有共同材料/候选复核继续保留，native当前Unknown/账差/义务/真实保护异常不捕获吞掉。S3只承担既有资金归属/已知入口不并发责任，机器各腿及具体反证仍由原机器链实际核验，不把缺旧退出捕获自动当当前并发，也不以确认覆盖真实并发/保护。
5. 步骤2后立即独立调用D3a保护首检，先于首个reader；不可把S3 source_evidence_sha256列举当自动已读真实保护。`activate`在`guard._uri_matches`后、任何`superseded-activation/next-activation`写前调用D3a复核；原read1/read2后材料检查保留，并补同一保护冻结值比较，不新取基准。触发条件是完整startup_safety人工流程，非qualification存在；不新增第三账户读。
6. 原activation发布/读回→完整CAS rotate→dispatch顺序保持；rotate删除guard前、dispatch关闭账户锁前各按D3a再核。冻结值不随`_read_startup_safety`刷新args而重置，不能刷新后自比。锁交接、create-once、majority+j及未知STOP/no retry不变。新增的是同launcher私有读取，不新增“保护已通过”持久化证书或native许可。

#### R26.D3a 真实保护负面反证：唯一读取算法、错误与阶段

**来源与定位（planned；落实SPEC R26.3第2–4项/RR26-09，不是新增历史资格）。** 在账户锁内，先核完整existing guard、旧activation原字节及storage_binding/deployment与S3五元组。用其run_id（原PUBLIC_ID严格语法，不用CLI另给路径、不用S3任意source列表）定位`ROOT/data/reports/*/evidence/{run_id}/started.json`。仅枚举report根直接子目录，最多4096个条目（含非目录）；超限即拒绝，不截断选首个。只读这个run的匹配，0或多于1匹配均拒绝；复核也重做唯一性判定，防后加同run副本。report主题名/日期不要求符合新canonical路径；不读取其它run内容或祖先。

在唯一目录按`started.json`→`public-config.json`→`live-context.json`→`ended.json`→`events.jsonl`固定顺序读取五个**原producer**文件；started/public/events每份≤1048576，context/ended每份≤65536，五份合计≤4194304字节，events每行加EVENT_PREFIX≤65536、≤16384行。完整读至EOF，不tail/抽样/截断；launcher私有reader沿`live._read_file:817–825`的无symlink/REG/O_NOFOLLOW/O_NONBLOCK规则，在**同一个fd**补owner=当前uid、nlink=1及读取前后dev/ino/size/mtime_ns/ctime_ns一致检查，路径lstat仍同inode；不修改live_events.py。目录/所有祖先不得symlink。超限、缺文件、读错、类型错误、非原严格JSON、重复键、坏行/半行及无法稳定读均STOP；不创建/修补原件。这五文件的存在和身份可读是定位具体反证的最小输入，不要求旧完整audit回放/child捕获/付款证明。0942实际保有五文件（events为0bytes），不因无final/三false失败；若整个必要原件已丢失则是具体读取缺口，不以人工断言替代。

`live.check_metadata(started,public,context)`只核原schema/公配摘要/原窗口，不调用live_paths或新规范日期；started/context的run/window/auth/account/asset与guard/S3一致，`live.candidate_digest(started)`等于guard.candidate_digest及S3.old_candidate_digest，context同digest；用`guard.validate_activation(old_activation,context,live.timestamp(started["started_at"]))`核旧activation在**历史T**的原绑定，storage_binding.deployment_id与当前S3/已核binding一致。旧候选只按保存完整identity及原公配digest绑定，不拿当前新候选源码hash要求旧候选相同。ended严格ENDED_KEYS（沿原仅允许缺incomplete_detail时在内存补null）、schema/run及exit五键类型和reason域；不以exit0、健康终态或complete=true为前置。stop取payload.reason/stop_detail，final取payload.stop_reason/stop_detail，ended取exit_facts.stop_reason/**incomplete_detail**（exit_facts无stop_detail键），三处不能误读为同名字段。

逐行用`validate_live_event(EVENT_PREFIX+line, started.public_config_identity)`验证形状/原金额范围，核同run/window、event_time≥started_at且不晚于本次读取now、seq自1连续、至多一个final且final为最后一行；只建立上述有界序列/保护索引，**不调用LiveRelations.stage/check_ended/_stopped_window/_qualify_predecessor**，不要求旧订单会计全回放。ended.final_event_seq/final_accounting非null时必须对应所读final的seq/accounting，exit.stop_reason、incomplete_detail及四flags与该final一致；无final时两者必须均null（保留null，不转bool），ended.audit_complete=false/incomplete_reason为原非NONE原因。非空final_accounting使用`check_accounting`及原冻结窗口核验。存在可读却互相矛盾的原件必须拒绝，不择较宽值。

**保护判定（按以下顺序；任一来源为true即否决，后续false不能清除）：**

| 实际事实 | 原字段/确有producer的谓词 | 固定launcher Refused.reason |
|---|---|---|
| 实际LOSS_LATCH | 任一event.accounting.loss_latched或非null ended.final_accounting.loss_latched为true；或event_kind=loss_latch（原validator要求payload.latched=true）；或stop.payload.reason / final.payload.stop_reason / ended.exit_facts.stop_reason=LOSS_LATCH | `LOSS_LATCH` |
| 实际保护HOLD（不是名为HOLD的存储字段） | 原stop/final/ended.exit原因属于下述硬停集合，或任一accounting.status=CONFLICT / accounting.reason=FACT_CONFLICT；反映原run.stop/first-stop，不是incomplete_reason或报告结论 | `RESTART_OCCUPANCY_UNKNOWN`（固定沿用原公共拒因；原保护reason/detail仅在测试断言，不拼接原始内容） |
| other_hard_stop | 同一原stop/final中`MANUAL_STOP`且stop_detail=`TOTAL_CAP`，或ended.exit_facts.stop_reason=`MANUAL_STOP`且ended.incomplete_detail=`TOTAL_CAP`（原refresh_live_exposure:1664–1665）；原first-stop已停新增，不因换K0抹除 | `RESTART_OCCUPANCY_UNKNOWN` |
| 保护载体无法判定 | 定位/读取/权限/预算/schema/身份/序列/交叉绑定/未知reason/detail错误；MANUAL_STOP除null或TOTAL_CAP外的detail；明确保护状态互相冲突 | `RESTART_OCCUPANCY_UNKNOWN` |
| 首检后原件漂移 | 可完整解析且唯一匹配的五原件路径/原字节/SHA或其owner/dev/ino/nlink/size/mtime/ctime与首检冻结值不一致（含合法替换/迁移）；即使仍均false也拒绝。0/多匹配或缺必要文件先按上一行Unknown | `RESTART_APPROVAL_DRIFT`；若当前完整原件已给明确latch/硬停，先按上方保护reason拒绝 |

已核真实硬停集合精确为：`SOURCE_NOT_ALLOWED INPUT_CHANGED RECONCILIATION_REQUIRED FACT_INCOMPLETE FACT_CONFLICT READ_UNAVAILABLE DATA_UNAVAILABLE AUDIT_UNAVAILABLE PARENT_LOST CONTROL_CHANNEL`，分别见live_control:1742/1757、:1191、taker:383、live_control:1636/:1361/:1646/:1699、channel.rs::ChannelFailure映射→live_control::stop；其它原REASONS若出现在stop/final/exit原因位置，且不属下述非反证集合或LOSS_LATCH/MANUAL_STOP(TOTAL_CAP)，统一按**未支持的具体保护状态**拒绝`RESTART_OCCUPANCY_UNKNOWN`，不凭枚举名字杜撰真实producer。仅消费实际stop/final/exit位置（或明确accounting冲突）；普通decision/order诊断的同名reason不自动成为sticky stop。不得由Developer另挑集合或把reason!=NONE一律算锁存。非反证集合为`NONE/DEADLINE/MANUAL_STOP(null detail)/PROCESS_FAILED/CASH_PENDING/NOT_APPLICABLE`；CASH_PENDING原WaitCash并非sticky LOSS_LATCH，当前未清义务仍由三槽拒绝；PROCESS_FAILED只是通用退出，不倒推无交易。NONE/NOT_APPLICABLE用在原validator不允许的位置仍是schema错误。ARMED、诊断HOLD、takeover_required和ended.incomplete_reason=AUDIT_UNAVAILABLE / FACT_INCOMPLETE、三complete=false本身均不命中硬停集合；缺child-exit-evidence/run-log/旧付款proof完全不读取、不参与准入。`final_accounting=null`/0事件只表示没有该项历史机器反证，**不输出loss_latched=false、零PnL、历史已安全或N/E**；允许继续仅因既有当轮有限S3＋当前三槽，非新增事故资格。当前native Unknown独立保留，不能被此负面扫描放行。

**冻结/复核及唯一顺序。** 首检按guard→S3/来源/时效/声明→当前完整candidate→旧activation→上述五原件及保护判定；将S3深拷贝、guard完整值、activation原字节、candidate完整identity及五原件路径/原字节/SHA/文件身份保存到不可被args刷新覆盖的私有局部冻结值。它不是typed安全证明，不加attempt/S3字段、不注册新许可、不影响reserved原SHA。read1/read2后复用同一冻结值；activation/rotate/dispatch各前门都重读、重判、比较，不用前次复核结果替代本次读：

| 接缝（均同一账户锁持有时） | guard预期 / activation预期 | 失败副作用上界 |
|---|---|---|
| 锁内首检，首个reader前 | 原完整existing / 原old_bytes | 首读/attempt/新activation/rotate/dispatch均0 |
| activate内，任何superseded/next-activation文件及os.replace前 | 原完整existing / 原old_bytes | 可已有双读及attempt；新activation发布/rotate/dispatch0 |
| rotate内，barrier-before-rotation与delete_one前 | 原完整existing / 本次activate已发布并读回的**精确new_activation_bytes** | 新activation可能已发布1；guard删除/dispatch0，STOP不回滚 |
| dispatch内，lock.close及control.run前 | 按原rotate后预期absent（read_barrier不能继续硬比旧值） / 同一new_activation_bytes | 可已发布1、guard已删除1；dispatch0，STOP不重新插入/清除guard、不重试 |

每门先直接DB读本阶段guard预期（错误=`BARRIER_DRIFT`，读取未知沿原guard拒因）→用当前now重读S3/原来源/时效/声明并比首检值→当前完整candidate比首检→activation原字节比本阶段预期（`ACTIVATION_DRIFT`）→重新定位/读取五原件、按上表判定再与**首检**冻结值比较。`_read_startup_safety`始终传首检冻结的existing/old_bytes来核S3旧身份，不能传rotate后的absent或新activation；实际stage guard/activation另行比对。stage预期只因本次已确认写而转换，不能重采外部值作新基线。原S3错误沿`RESTART_APPROVAL_DRIFT/EXPIRED`和`DECLARED_ORDERS_MISMATCH`；保护读取异常统一映射上表，不抛裸异常/路径/endpoint。先完成有限解析/身份校验，解析失败固定Unknown；全套有效后先latch、再硬停、再字节漂移判定。首检时即机器latch或激活前注入时均在三种写前拒绝；发布后新漂移不得谎称发布0。没有无限重读/重试，锁只约束已知协作入口，不声称全局无外部writer或读取间隙绝对无竞态。

```text
# 仅Design伪代码；私有局部，不是持久化凭证/新业务schema
frozen = first_manual_inputs_under_lock(existing, old_bytes, S3, actual_candidate)
# 内部包含read_predecessor_protection；有反证/具体读失败立即Refused
observe_then_materialize_final_then_verify()  # 原两槽；材料复核比同一frozen
recheck_manual_inputs(frozen, guard=existing, activation=old_bytes)
publish_and_readback_original_activation_once()
new_activation_bytes = exact_bytes_just_published  # 不是重采外部基线
recheck_manual_inputs(frozen, guard=existing, activation=new_activation_bytes)
rotate_original_guard_once()
recheck_manual_inputs(frozen, guard=absent, activation=new_activation_bytes)
close_lock_and_dispatch_original_controller_once()  # 原seed第三槽/发送门不改
```

### R26.D4 严格历史证明与0942边界

严格N只接受完整原回放/HEALTHY；E仍仅`CONTROL_CHANNEL_BEFORE_NATIVE_CONTEXT_READ`、投影`PRE_NATIVE_CONTROL_CHANNEL_EXIT`。正确canonical argv/真实PIPE之后缺procfs导致原`require_control_pipe` metadata失败，经main `?`在context读/交易前退出；真实ELF/候选/源码/collector、精确流字节/hash/EOF及退出五键合取不放宽，stderr＋0events不是充分证明。下面V1.57历史档案保留严格E字段/固定输出、因果和原producer正控；其中旧统一Q+N/E、资格强写及旧实施清单已退役，不得用来约束本次人工路径。

0942的旧非规范路径、缺真实child argv/完整退出捕获仍不能取得N/E，三complete=false/PnL未知不改。人工/3只是**不因这些旧缺口单独拒绝**，仍需当轮有效S3/新批准/真实机器事实及共同门，不白名单0942、不补旧seed/退出回执/零PnL、不搬原件。当前账户NOT_ESTABLISHED，无真实启动结论。

### R26.D5 record/直接后继、资金与路径复用

无资格B的`restart_preparation`仍含intent/context/safety/Q1摘要、source_evidence_sha256、first_read_sha256、candidate最小binding、旧guard canonical SHA及旧activation SHA；整个record原字节SHA等于A3.verified_evidence_sha256。`_current_history_record`用历史T校验A3/F2/Q1、首读、真实dispatch及保存guard/activation，不读qualification；旧含资格和新无资格record各按其原SHA兼容。B由原producer正常结束后，严格N查询也只核B本轮记录/终态，不追A的N/E；C人工新轮只绑定当前guard/activation的B。

每轮新run/window/authorization/attempt/有限确认及批准，attempt_id=run_id；旧批准/已用attempt、换ID重用批准、祖先或并发均原拒绝，不加registry，不逐轮改源码。已发生只读及已预留attempt保留，不删后再试。K0仍当轮首读实测，第二独立读及seed精确相等；`R=floor(K0_atoms × bps / 10000 / 10^12) × 10^12`沿原checked整数算法。当前2000bps，B独立默认`66872000000000000002 atoms`，0<B≤K0、0<R≤K0，不加R≤B/不取min/不继承旧U或填0；本轮净PnL≤−R含等号触sticky LOSS_LATCH，20%是触线不是最终损失封顶。原mode/duration/bps/B边界/旧claim消费不重做、不热调/续期/重取K0。

新轮四层仍PROJECT_ROOT→`data/reports/{date}-btc5m-controlled-paper` report_root→CLI `evidence_root=report_root/evidence`→`evidence_root/{run_id}/live-context.json`；date仅最终冻结T转Asia/Shanghai UTC+08，不是入口now/交接时钟。复用`live_paths/live_child_arguments`和Rust终检，真实child `--controlled-live-manifest`同源规范绝对路径，attempt/activation/guard durable写前拒绝。已知形状错reader0；仅T后可判日期错允许首读1及新只读准备文件、attempt/activation/guard/dispatch0。旧前驱不追溯新路径合规，不搬旧证据。

### R26.D6 精确文件/候选/pin闭包与G3

后续allowlist严格为下列**1个生产＋2个既有colocated测试**；本卡仅文档，不授权代码写。无新leaf/CLI/schema/config，不叠加以下任何历史7+7/4或R25清单。

| BOT相对路径 | 开工行数 / 当前缺口 | 最小职责/测试 |
|---|---|---|
| `tools/predictfun/btc5m_launch.py` | 2061；D1三处焊接及原保护位于资格链 | D3解耦＋D3a私有有界五原件reader/冻结比较，接_main/activate/rotate/dispatch；约120–280行修改或新增，仅规模估算，非硬预算；不改live_events/guard/control |
| `tools/predictfun/tests/test_btc5m_launch.py` | 2070；缺无资格分阶段门断言 | 复用native_main，加`test_rr26_manual_common_rechecks`覆盖真实首检及三个写前接缝、发布后阶段计数；spy调用原材料函数/identity，不整体mock；约70–160行 |
| `tools/predictfun/tests/test_btc5m_reusable_restart.py` | 445；旧正例只有E→N→C且保护只改人工bool | 原环境/桥参数化独立人工A overlay，RR26-13/04/14及新`test_rr26_manual_machine_protection`（RR26-09）消费机器原件；约200–360行 |

**不改：** control.public_identity的LIVE_PATHS:82/107及公共paths已测到这3文件，无新身份成员，control无需改（2391行不增长）。equity已动态Current并严格FINAL；pre_send_exit_recovery严格E/collector不变；local_signer reader/argv不变。Rust manual_restart外层/current_takeover/percent/observation、runtime_claims/current_takeover/startup_history、main/controlled_live/live seed及原ignored probe所需字段/消费者已存在，均无业务/测试delta；其余容量/参数化/脱敏/guard/events仅只读定向复用。

**普通制品/pin零变化。** 本卡sha256sum只读测得原`PROJECT_ROOT/data/reports/2026-12-08-btc5m-reusable-restart/evidence/artifacts/restart-v1/polymarket-toolkits` SHA=`660e28a8d3ad83d6dbc60092f96fdf931ad05921f6a4e4a283a736dd936455db`、同目录`btc5m_reconcile` SHA=`9e7f0bcb10ceb7327bbc1063928081ab830e5bae31448522b656f0a831dd6350`，旧`evidence/artifacts.json` SHA=`d37bcc7890cf362becd47b45bf11685ce802a3afce96e77a9515b6d0e963ef5d`。control.LIVE_BINARY/LIVE_BINARY_SHA256与local_signer.RECONCILE_BINARY/RECONCILE_SHA256四赋值不动；Rust depfile/Cargo不改，不因Python源变化重build普通ELF。E的REUSABLE_RELEASE(S)/CAUSAL_SOURCES保留：`_reusable_exit_window:1039–1040`/`_reusable_bound:434–437`实测producer_sources严格只含control及pre_send_exit_recovery，二者均不改，manifest也不绑定launcher源，旧E信任锚无需刷新。

**候选仍变化：** public_identity.files内launcher/两测试真实SHA会变，完整identity/新run candidate_digest会变；binary SHA相同不等于整体候选相同。后续新候选清单唯一写路径为`PROJECT_ROOT/data/reports/2026-12-08-btc5m-reusable-restart/evidence/manual-v1/candidate.sha256`，沿已有清单格式绑定三修改源、原control/recovery/equity/local_signer、原Rust depfile/Cargo源及两普通ELF/manifest、实际native test binary SHA；不自引用，不覆盖旧清单/manifest/事故原件，不成为新运行时协议/许可/pin。本T2不产出此Implement制品。native test binary可同源复用，否则只离线编译测试ELF，非新普通live/reader。

G3：launcher/test_launch位于1201–2400受控区，owner分别为原锁内启动/交接和入口fixture，本次局部接线必须独立Gate及Validate；无新增恢复算法/服务。若实际到2401，先停扩张，由Principal明确拆分模块/迁移顺序/验证再Gate，不夹带大拆分；≥3600无具体豁免禁止增长。下次实质扩展出现新恢复协议/多owner即触发拆分评估。行数估算不是压安全预算，不沿用旧8–14小时最低投入；新实现＋独验条件性粗估3–6有效工程小时，排除排队/隔离依赖/账户/授权，非承诺。

### R26.D7 RR26最小可执行矩阵

全部后续planned/NOT_RUN。仅I/O使用synthetic transport、fake Mongo/公开activation、dummy secret、可控时钟；原CLI parser/_main、材料/资格/批准/身份/金额/FINAL/control及Rust outer/Current/Q1/seed不整体mock。允许测试桥拦普通交易child调用真实native test consumer，但不手拼账务/终态成功；无真实DB/RPC/venue、无真实或模拟交易，新增RESERVE/签名/POST/撤单/兑付计数0。

| SPEC ID | 精确pytest入口（除说明外均在test_btc5m_reusable_restart.py） | 必需断言 |
|---|---|---|
| RR26-01 | 既有`test_rr26_paths_original_entry`、`test_rr26_calendar_current_original_entry` | 原parser→最终T→control真实argv/native终检；默认/显式/跨日/错误最早阶段分计数，不重写路径 |
| RR26-02 | 既有`test_rr26_normal_original_consumers` | 显式原严格N查询NORMAL_COMPLETE，再原入口三槽，不能仅因新人工路由成功就声称N |
| RR26-03 | 既有`test_rr26_early_exit_and_0942` | 原普通ELF无procfs真实E→原资格→正常procfs后继三槽；真实0942只读严格反例非人工合成账户 |
| RR26-04 | 新`test_rr26_manual_two_successors_same_code` | 同候选先RR26-13人工A→B；B原native stop/prepare_final/flush_events→supervise/LiveEventStore/finish产生正常终态，再原入口B→C；两轮新批准/身份/attempt/双读/seed/K0，C只认B，不追A资格 |
| RR26-05 | 既有`test_rr26_identity_drift` | Python及Rust observe/verify/seed错账户/chain/部署/OLD candidate/activation/声明逐项拒绝 |
| RR26-06 | 既有`test_rr26_replay_and_expiry`＋新连续轮replay/ancestor反例 | 过期含等号、已用attempt、换ID重用批准、祖先替代均拒绝，无第二次交接/重采基准 |
| RR26-07 | 既有`test_rr26_causal_evidence_required` | 真实E正控有限副本逐项破坏；严格源/ELF/argv/流/退出合取不因人工解耦放宽 |
| RR26-08 | 既有`test_rr26_unknown_send_and_obligations`＋RR26-14 | 当前Unknown/账差/分页/未决及在途义务、已知入口并发，确认不能覆盖；记录原native拒因 |
| RR26-09 | 既有`test_rr26_protective_stop_not_restarted`＋新`test_rr26_manual_machine_protection`＋RR26-13标签正控 | 旧bool测试仅旧范围；新S3两bool及全部允许值/原字节保持不变，仅直接前驱原件出现loss_latched/loss_latch/stop/final/exit LOSS_LATCH或D3a硬停/TOTAL_CAP则原_main拒绝，固定reason及激活/轮转/dispatch0；诊断标签/不完整账本身仍正控 |
| RR26-10 | 既有`test_rr26_cas_and_write_unknown` | 原锁/完整CAS expected/读回未知，最多一次接受，未知STOP/no retry |
| RR26-11 | 既有`test_rr26_equity_and_seed`＋新连续轮K0断言 | 原独立B/R精度/2000bps/期限，第二读或seed现金±1atom、身份/facts漂移拒绝；seed拒绝可已dispatch1 |
| RR26-12 | 既有`test_rr26_audit_and_effect_stages` | 原RPC完整值脱敏、固定reason，旧证据/PnL不变，各阶段分别核副作用 |
| RR26-13 | 新`test_rr26_manual_0942_shape_original_consumers` | 独立A保有五原件且身份可核，旧非规范主题路径、0事件、PROCESS_FAILED/AUDIT_UNAVAILABLE、三complete=false/final_accounting=null/PnL未知、无child捕获/付款proof且无N/E；D3a真实扫描不强改null，实际三槽到seed；ARMED/诊断HOLD/takeover_required正控 |
| RR26-14 | 新`test_rr26_manual_pre_activation_drift`及`test_btc5m_launch.py::test_rr26_manual_common_rechecks` | 除原共同材料逐项漂移外，五原件每份缺失/不可读/错身份/预算/冲突/首检后漂移均按D3a reason拒绝；首检、双读后、激活前、发布后rotate前、rotate后dispatch前各实测；精确分阶段计数，不把后两阶段谎报成发布0 |

RR26-13不修改/搬/复制真实0942作为新可用证据。仅独立synthetic overlay按公开形状造A、合成账户/候选/旧activation/guard及完整**非空**声明；旧路径故意不规范、捕获保持缺失。S3/确认/时效本轮全新，只引自己的有限操作者来源，不补A complete。先独立原严格消费者证明A不能N/E；人工_main直接选原/3，不先试资格。public_identity真测字节，B真实reserved→verified SHA→FINAL/首读/第二读/seed receipt同源，新路径/实际controller_argv正确。标签对照只提供有限合成诊断值，不改真实保护。

RR26-09新增机器反控不改名冒充旧bool测试：各自独立fixture保持S3原字节（含`old_loss_latched=false/other_hard_stop=false`、来源hash及确认）完全不变，账户transport仍为空仓/现金/Gas/非空声明合格；机器五原件不必列入S3自选来源也必须被实际reader发现。用原原件schema的有限合成副本独立注入：(a) event.accounting.loss_latched=true、(b) loss_latch事件、(c) stop LOSS_LATCH、(d) final/ended accounting或stop_reason LOSS_LATCH、(e) D3a已核硬停集合每一原因、(f) MANUAL_STOP/TOTAL_CAP。原件之间绑定/字段/金额一致，先用原metadata/event/accounting validator核fixture不是坏schema；负控原件明确SYNTHETIC，不声称实际账户或原Rust曾产生该保护状态。原_main必须进入独立reader并固定拒绝，无N/E helper调用、无保护validator mock；首检反证时独立保护reader实际调用≥1，native账户reader/activation发布/guard删除/dispatch均0。各保护单源或同源多位置一致均拒绝，后续false不能清除先前true。RR26-13逐一保留诊断HOLD/ARMED/takeover_required及ended三false/旧audit缺失正控，以非保护标签不影响原_main到seed；不伪造native负控producer已实测。

RR26-04复用run_successor原桥：实际`n25_entry_native_probe:129–135`原stop/prepare_final/flush_events生成B的BTC5M_EVENT，原supervise/LiveEventStore/finish保存B ended。打印器只搬运已真实产生的事件，不手写RunFinalized/ended/HEALTHY，不能用bootstrap_normal手拼终态代替本B。原check_ended及独立严格N查询须在B本轮成功；B record无资格、原字节SHA吻合A3，C只填B五元组；B/C各observe/verify/seed一次（共6回执）、K0不同、源码身份集合全程不变。新测试须可单独运行，独立overlay，不依赖旧E测试顺序/持久fixture碰巧已有C。

RR26-14在真实首检返回后、第二读完成进入activate前、activate发布读回后进入rotate前、rotate成功后进入dispatch前各单次改有限副本；spy只观测/注入，不替换validator。冻结仍为首检副本，核`_read_startup_safety`刷新args后不能自比放行；不硬写总调用=2。对五原件每个分别测缺失/不可读/owner/symlink/nlink/超限/坏JSON/身份错配，及同run双目录、event坏序/未知原因、ended与final冲突，固定`RESTART_OCCUPANCY_UNKNOWN`。保持合法非保护值但变字节/mtime/inode/增加或删除唯一匹配则固定`RESTART_APPROVAL_DRIFT`（缺失导致无法读取优先Unknown）；新增合法latch或硬停按D3a优先reason，不只断言任意异常。首检后漂移分别验证双读后的检查，且另有仅activate最后门注入证明其实际调用；rotate/dispatch前也各测合法不漂移正控和单次漂移拒绝，符合D3a阶段计数。当前Unknown仍用原native verify transport反控，不能把旧final=null改叫当前Unknown；原共同材料/时效/guard/candidate/activation逐项沿旧reason断言。

### R26.D8 最小环境、完整selector及命中证据

后续先核已知禁网bwrap规范树前提：clearenv、不给真实HOME/keyring/.env/DB/socket；只读BOT/解释器/普通ELF/公开release及身份所需非敏感Git对象，不挂Git credentials/config/hooks。把worker scratch公开data/reports及activation overlay到**编译期PROJECT_ROOT同一绝对路径**，不是CLI传scratch根。RR26_CANONICAL_OVERLAY=1只是fixture标记，不替代隔离；新独立场景各新overlay。W为执行者scratch，target/日志仅W；隔离或离线依赖不可用则block，不联网/安装/改权限/skip。本T2不执行以下业务命令。

原native probe不改：同源test binary有Cargo/depfile/源码/SHA及selector证据可复用，否则仅离线构建测试ELF；普通ELF保持原pin。所有命令在上述隔离内、cwd=BOT：

```text
cargo test --locked --offline --target-dir W/native-target --lib --no-run --message-format=json
# compiler-artifact唯一kind=lib/profile.test=true/executable非空为NATIVE，记录SHA及输入。
NATIVE --ignored --exact bot::runtime::live_control::startup_history::startup_equity::current_takeover::n25_entry_native_probe --list
# --list唯一命中；Python NativeBridge实际再以--ignored --exact及--nocapture执行同一selector。
# 显式R25_NATIVE_TEST_BINARY=NATIVE；R25_LIVE_BINARY/R25_RECONCILE_BINARY为原restart-v1两普通ELF。
# 所有pytest显式RR26_CANONICAL_OVERLAY=1；每条另加独立--junitxml=W/对应子集.xml。
# 人工新五入口：正常/proc，各场景fixture绑定独立全新公开overlay，不依赖旧E顺序；机器反证不是旧bool测试改名。
ROOT/.venv/bin/python -B -m pytest --noconftest -p no:cacheprovider -q tools/predictfun/tests/test_btc5m_reusable_restart.py::test_rr26_manual_0942_shape_original_consumers tools/predictfun/tests/test_btc5m_reusable_restart.py::test_rr26_manual_two_successors_same_code tools/predictfun/tests/test_btc5m_reusable_restart.py::test_rr26_manual_pre_activation_drift tools/predictfun/tests/test_btc5m_reusable_restart.py::test_rr26_manual_machine_protection tools/predictfun/tests/test_btc5m_launch.py::test_rr26_manual_common_rechecks
# 严格E回归第一阶段：另一个全新E公开overlay，无/proc；只运行此nodeid，原普通ELF生成E。
RR26_NO_PROCFS=1 ROOT/.venv/bin/python -B -m pytest --noconftest -p no:cacheprovider -q tools/predictfun/tests/test_btc5m_reusable_restart.py::test_rr26_early_exit_and_0942
# 严格E回归第二阶段：同一E公开overlay/正常/proc，unset RR26_NO_PROCFS；按原文件顺序E→B→C及反控。
# 新人工节点仍各用自己的独立overlay，不能覆盖此E链的storage/fixture或借其已完成状态求绿。
ROOT/.venv/bin/python -B -m pytest --noconftest -p no:cacheprovider -q tools/predictfun/tests/test_btc5m_reusable_restart.py
ROOT/.venv/bin/python -B -m pytest --noconftest -p no:cacheprovider -q tools/predictfun/tests/test_btc5m_startup_equity.py -k 'st25 or actual_public_identity_and_ordinary_binaries'
ROOT/.venv/bin/python -B -m pytest --noconftest -p no:cacheprovider -q tools/predictfun/tests/test_btc5m_launch.py::test_main_rpc_audit_redacted_only_at_persistence tools/predictfun/tests/test_btc5m_declared_capacity.py::test_cap25_selectors_tamper_before_owned_secret
```

RR26-03/07不是省略环境先决条件后直接全文件跑：先RR26_NO_PROCFS=1、**无/proc**禁网overlay中原_main→run_live→受核普通ELF/真实collector形成E；再同公开overlay正常/proc环境核原严格资格并新身份后继三槽。可沿用run4479原E回执但必须逐项核普通ELF/control/recovery/manifest/因果源/输入/隔离仍适用，补跑本次改动launcher及新test源的受影响产生/消费者路径；旧PASS不代RR26-13/04/14。缺旧synthetic overlay或适用性证据即按原入口重跑，不补事故capture。E产生前驱可用本次人工有效S3，不追加祖先N前置，E自身证明不变。详细旧E两阶段夹具见下列历史D8，只复用严格E技术前提，不复活旧统一资格/新制品/行政HOLD。

记录实际cwd/argv/native exit/候选SHA/JUnit完整参数化nodeid，按nodeid去重，不把多轮适用结果合并写成一次全套成功。新增五入口各≥1实际非skip命中；RR26-09机器位置/硬停每原因、RR26-14每原件/阶段参数独立命中；RR26-13 observe/verify/seed各1实际回执，RR26-04 B/C共6回执；四selector篡改实际4项。ignored完整selector必须--list唯一命中且实际调用exit0、有seed Q1/baseline回执，零命中/skip/相邻单测/仅早拒不算全链成功。

副作用分阶段：首读拒绝无FINAL/第二读；第二读/激活前复核拒绝允许只读及本地attempt已发生，但新activation发布/guard轮转/dispatch0；发布后rotate前拒绝可activation1但guard删除/dispatch0，rotate后dispatch前拒绝可activation1/guard删除1但dispatch0；controller终检拒绝可dispatch1、交易child0；seed拒绝可dispatch1/child1与只读，必须baseline未提交及新增RESERVE/签名/POST/撤单/兑付0。CAS/写未知不声称零写，不回滚/自动重试。旧账/证据不改，SYNTHETIC工程证据不表示真实账户/durability通过。

### R26.D9 顺序、回滚与阶段交接

先两colocated测试RR26-13/14及RR26-09机器反证定向RED（旧资格门/漏共同复核或未读机器保护，非fixture错误）→同一launcher完成D3解耦＋D3a原件reader/各写前接缝→人工A→B→C及机器反证/分阶段漂移GREEN→受影响严格N/E/路径/身份/金额/保护/锁CAS回归→冻结候选清单及同源native证据→独立Validate。本卡只文档/静态，不运行build/业务测试/账户reader/启动器，不创建Implement；run4482 REVISE保留，由现有新独立Design Gate t_34c97b47审核本修订，主控再决定放行实现。旧run4470 REVISE及旧PASS归属保持。

回退仅授权源码/测试最小反向patch及离线复验，不Git reset/stash/clean，不删除attempt/旧证据，不回滚生产activation/guard/latch、不换ID/重用批准规避失败。真实RPC固定块可用性/原故障运维未被本次证明解决。当前账户NOT_ESTABLISHED；工程PASS、当次准入、实际启动分别裁定，研发不等于生产启动许可。最终三文档SHA在Kanban登记，无摘要互相自引用；全文脚本既有锚点误判/历史表格残余如实记录，不称ALL CLEAN。

**V1.59修订记录（2026-12-08，Asia/Shanghai UTC+08）**：t_d48add72针对run4482唯一MAJOR R26-MANUAL-GATE-01补D1/D2/D3a/D6/D7及伪代码/入口：真实sticky producer、guard绑定直接前驱五原件有界负面读取、固定reason/冻结值和三个写前阶段、S3不变机器反控；0942同形无final正控及同代码A→B→C不变。不建第三类资格/新凭证、不恢复N/E/完整旧账/退出捕获前置，1生产＋2测试、零Rust/普通ELF/pin差量；RFC V1.49/SPEC V1.50仅管理性同步。planned/NOT_RUN，交新独立Gate，非自签PASS。

**V1.58历史修订记录（2026-12-08，Asia/Shanghai UTC+08）**：t_492c3e40承接T1 t_7fc0d9be/run4480，校准D1/D2现树与行政状态，冻结人工三点解耦/共同两阶段复核/无资格record及直接B后继、1生产＋2测试/零普通制品pin差量，补RR26-13/04/14完整原消费者正反控。后由run4482指出保护读取缺口，本次V1.59修订；该版不曾取得新业务/生产PASS。

<details>
<summary>V1.57 D3–D9历史设计原文（非本次实施清单；保留严格E技术细节及历史决策）</summary>

> 以下原文记录当时统一Q+N/E、旧7+7/4范围及阶段状态，已由上方V1.59 D1–D9逐项校准；其旧“待新增/待实现/行政HOLD”不再是当前待办。严格E的原证据字段/固定输出/因果及无procfs技术前提仍由现行SPEC要求保留，0942仍只在严格域缺证；不能用本档案反向否决已满足共同条件的人工/3。

### V1.57历史 D3 四层路径、最终T与写前接线

单一规则沿SPEC R26.2：`PROJECT_ROOT=/home/pascal/workspace/yquant-investment`；BOT仅源码根；`report_root=PROJECT_ROOT/data/reports/{date}-btc5m-controlled-paper`；CLI `evidence_root=report_root/evidence`；native `context=evidence_root/run_id/live-context.json`。`date`只取最终冻结T转UTC+08日期。D=T+duration，T沿原毫秒截断；T/D不因第二读、交接或午夜重算。

纯路径计算归D2现有recovery叶，接口`live_paths(project_root, started_at, run_id, supplied_evidence_root)`返回规范report/evidence/context三绝对Path；不读时钟/文件/账户或创建目录。launcher先做输入的层级/主项目祖先/日期文法与原相对路径、无符号链接、无覆盖检查，拒绝少/多`evidence`、BOT误根、custom/scratch与symlink（即使最终指同处）。T未冻结只延期**日期相等**比较，不先接受错误形状，也不以入口now日期替代T。

写序最小调整如下，不引入新CLI或第三个账户读：

1. `_main`在加载凭据、账户读、reader child、创建本次attempt前做上述可判定检查。默认输入根可临时按入口UTC+08日定位**既有S3操作者资料**；显式规范形状日期留待T终核。保留`input_root`与最终`evidence_root`两个局部变量，不能覆盖前者后从新根重读错S3。
2. 原账户锁下，activation原字节+guard完整读回→D4的Q及N/E；CLI OLD只是期望值，不是前驱来源。`_read_startup_safety`仍读`input_root/takeover_ref/attempt-reserved.json`及其原有有限操作者sources，逐字节/owner/路径/摘要核验；这份**已存在输入S3**不是本次attempt的消费记录，不改写它。
3. 首槽的`account-read-config.json`与`reconciliation-pass-1.json`改在该已存在S3目录内排他创建；仍同父目录/原文件名/原报告根，符合`local_signer:562–585`和Rust `observation:30–35`。首槽是原只读观察，不先mkdir `launch-attempts/run`、不写本轮reserved、不发布activation/guard。文件已存在即拒绝，不清理后重读。只保存新产生的只读准备证据，不搬任何历史材料。
4. 首读完整校验后，**在内存**构造原record/reserved canonical bytes，追加D4资格投影；取得原物化点同一个时钟样本冻结T，调用一次`materialize_final`，以其A3.started_at为T终核路径与实际command所用root。此时即以计划的最终config绝对路径、FINAL字节/原参数及原controller parser，在内存构造同源controller/child argv，核最终evidence_root与真实manifest值；纯构造不得读尚不存在的FINAL文件。此处路径/argv终核早于步骤5的attempt预留，不是等步骤6才第一次核真实command。显式日期错即拒绝，内存record/final不落盘。默认若入口到T跨日，final根随T到新日期；S3/首读留原input_root，不能重采样或改T迎合显式日期。
5. 终核通过后才排他创建最终`evidence_root/launch-attempts/run_id`，保存reserved、唯一FINAL及首读原字节的当次证据副本（hash必须相同；这不是复制旧run伪造规范历史），再按原规则执行独立第二读。`args.config/reconciliation`指最终attempt目录；S3来源仍保留input_root局部定位。首读copy缺失/漂移或final/reserved读回不一致即STOP，不生成另一个FINAL。
6. 原`launch`在任何新activation、guard/CAS前，用真实`controller_arguments`→原parser→现有`validate_live_start`；同一次纯child argv构造器取最终root/context及固定live制品，做路径/时间/候选/metadata终核。最后锁内再核OLD activation/guard、S3/资格文件与candidate均未漂移，才沿原activate→rotate→dispatch。controller仍收到`control.run(command, ..., evidence_root=final_root)`，不是新增launcher manifest CLI。
7. `control.run_live`把现有`2139–2153`child command构造抽成纯helper并前移至`arm_live_guard/LiveEventStore`前，调用同一纯路径规则核其实际root及command；检查后的同一列表用于popen，不重建/改路径。launcher使用该helper检查将被原controller派发的命令。保留Rust固定`live_manifest_path/read_live_context`终检、所有no-symlink和排他创建；不放宽native接受custom根。

默认/显式等价均传同一规范绝对evidence_root。示例：入口`2026-12-08T15:59:59.999Z`、T=`2026-12-08T16:00:00.000Z`→`2026-12-09-btc5m-controlled-paper/evidence`；显式12-08根拒绝。T=`15:59:59.999Z`、交接过`16:00:00Z`→仍12-08根。少尾部`/evidence`两种情形都拒绝。路径错误`LIVE_CONTEXT_PATH`非零退出；业务durable写（本次attempt预留、activation、guard）全0、controller dispatch/交易child/交易动作全0。已知错误还须reader/账户读0；仅最终T才可判日期错允许原首槽1次及其新只读准备文件，但旧证据与输入S3字节不变，不能宣传“零一切I/O”。

### V1.57历史 D4 有界Q/N/E、候选因果与0942结论

**共同Q和正常N。** 锁内原真实activation/guard读回给出唯一直接前驱OLD；其身份/部署/账户/asset/有效期及process已结束、无signal/forced_cleanup、无LOSS_LATCH/other_hard_stop/HOLD/未知占用均核清。按原`_stopped_window`的**该直接run**定位（现有`reports/*/evidence/run/started.json`和同run attempt索引，唯一命中才读，不递归追祖先/读所有事件历史），校验metadata/candidate/activation摘要及完整声明。N只接受原完整回放/`check_ended`/正常谓词得到的`HEALTHY`，不能借exit0/单一complete字段、CASH_PENDING/其它恢复分类冒充。既有历史恢复仍走其旧分支。Current新路由不得因旧run字符串等于1d6a而跳过Q或直接信任S3人工布尔。

**正常Current的真实seed记录接缝也必须修改（同一launcher文件内）。** 现`_stopped_window:974`无条件取`seed["declared_orders"]`，但`_prepare_startup_equity:1408–1416`实际record只有`restart_preparation`，不会产生顶层declared_orders/committed_budget_atoms。因此不能原样调用它后声称A→B→C可用。对已完整判别的Current /3旧公配，先按原`validate_final(public, now=None)`在其历史T核形状/原内外绑定，不拿今天now把历史批准过期误当历史无效；摘要由started绑定的原公配作锚。声明取该已锚A3完整有序declared_orders，核真实dispatch/metadata，record的canonical+LF SHA必须等于原A3.verified_evidence_sha256，且其restart_preparation的candidate/old activation/首读摘要逐项与原A3/原件一致；再复用原事件回放/check_ended/HEALTHY判断和新增已知accepted订单的原声明合并规则。旧Strict/legacy record原解码与历史例外保持。旧B仅保留为旧公配/账务锚，不冒充旧K0或强制新B=旧B。E在已完整判别的失败元数据分支进入纯E谓词，必须早于旧`HISTORY_IDENTITY`的audit_complete门；未知INCOMPLETE不降级到N。此接缝与D3写序均计入launcher估算，RR26-02/04须真实消费此record形状。

**E只实现一个有证因果族`CONTROL_CHANNEL_BEFORE_NATIVE_CONTEXT_READ`，投影`PRE_NATIVE_CONTROL_CHANNEL_EXIT`，不是任意PROCESS_FAILED处理器。** 原`LIVE_CONTEXT_PATH_BEFORE_NATIVE_ADMISSION`被本次纠偏取代：其正例会被D3受支持producer的写前门先阻断，不能保留为另一现行方案。在现有recovery文件内追加纯函数`qualify_reusable_pre_send(evidence_bytes, artifact_facts, *, predecessor, activation_bytes, now)`；由launcher有界读取后调用，返回`{kind, predecessor, source_sha256}`内部投影或原`Rejected`。不I/O/执行binary、不修改原件、不返回可交易bool。具体合取/错误顺序：

- 先完整Q；元数据/公配各≤原1MiB，context/dispatch/seed/退出回执各≤64KiB，run-log≤64KiB；只读当前前驱的已知文件，唯一定位，owner/regular/no-symlink沿原读法。E原events必须确为0字节，ended形状/原退出事实必须匹配PROCESS_FAILED/AUDIT_UNAVAILABLE、三个complete=false、takeover_required=true、final=null；任何seed成功/发送/风险/后续继续迹象拒绝。空事件是必要交叉核验，不是证明来源。
- 原started、公配、context、dispatch、attempt及原activation/guard的run/window/auth/deployment/account/candidate摘要一致，声明与原seed/派发有序相同；不得以早退清空既有声明。公配排除批准摘要与全文件摘要按原算法分别校验，不能互换。E无需把旧K0/B拟合新余额。context取**实际canonical位置**原字节（绝非错路径），即使native在读它之前终止，父进程已按原规则保存，仍可用于Q/摘要核验；公配/activation亦无需删除或损坏。旧公配在其历史T验证、旧activation按原历史窗口绑定，当前新批准有效期另核，不能因保存早退就要求旧complete=true或用当前now重判旧批准。
- **绑定真正制品/源码族而非摘要自声明：** `artifact_facts`必须来自实际固定制品（regular/no-symlink/原只读权限/实际hash），与started.candidate_identity、dispatch和退出回执同一binary SHA相等；并核现有release `artifacts.json`的depfile源映射与经独立Gate接受的manifest SHA。build manifest每份≤128KiB、≤128输入、源码总≤4MiB，至少含main、controlled_live、Cargo.toml/lock的既有来源绑定；缺少的Cargo信息用该release已保存的候选清单核对，不从本次S3自声明。验证构建证据不是启动时重build/扫描全链。新release由原固定制品发布一次更新pin/manifest锚；日后run变化不更新它、不注册run白名单。
- 因果族仅支持经本Design与独立测试核过的`main`/`controlled_live`控制流版本，源码hash须等于release来源及受支持族；Python producer源亦须属于同一受核collector/argv构造版本，和原started.files记录一致。当前使用者不能把任意main文本/hash放入S3变成新族；未知候选或不能读回被核源码则拒绝。旧release只作为已保存来源，不从当前dirty HEAD推断旧ELF。受支持族随软件release而非run维护；无自动接受新源码。
- **真实argv/输出完整性必须有producer证据。** 原controller新增`run目录/child-exit-evidence.json`，≤65536字节、原create-once/canonical+LF，严格键集：`schema_version="btc5m-child-exit-evidence/1"`、`run_id`、`attempt_id`、`candidate_identity`（原完整公开身份）、`child_argv`（真实popen同一列表，仅RPC值恒`[REDACTED]`）、`context_sha256`、`public_config_file_sha256`、`stdout`、`stderr`、`exit_facts`。两个stream严格键为`bytes/sha256/eof/overflow`；exit_facts沿ended原五键，不扩events/guard schema。run_id=attempt_id；argv逐项与该受核producer+dispatch+metadata重构值一致，包含固定binary/config/controlled flags/同run时间/有序声明/实际manifest，不能只有一个expected_path字符串。
- 在原`supervise`的每个真实`os.read`数据块、丢弃/裁剪/脱敏之前，由该recovery纯leaf `ChildExitCapture`分别累加字节数/hash并记录EOF；计量不保留敏感原文，任一流超64KiB、读取/计量异常、未EOF、强清理或写回执失败均不得形成可接受E。controller原生命周期只调用collector并排他落盘，不改变策略/停止原因/交易权限；失败旧ended照原生成，缺回执只能以后拒绝，不能伪补。其资格所需字段不是操作者“safe=true”：必须由同候选真实producer的流数据、原始native退出与受核源码绑定，同时通过以下确定值校验。
- 此族E要求stdout为0字节/SHA256=`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`，stderr为**恰40字节**`Error: CONTROLLED_MODE: CONTROL_CHANNEL\n`，SHA256=`d35cce7ddc631ae3164b823d1b59046b56ebed41650c51f9ecef06922a2619ad`；两流eof=true/overflow=false。exit_facts五键精确为`{launcher_exit:1,child_returncode:1,child_signal:null,forced_cleanup:false,stop_reason:"PROCESS_FAILED"}`，与ended一致；ended须`final_event_seq/final_accounting=null`、`incomplete_reason="AUDIT_UNAVAILABLE"`、`incomplete_detail=null`及上述三complete=false/takeover_required=true。原run-log等于原redact/append完整投影`[stderr] Error: CONTROLLED_MODE: CONTROL_CHANNEL\n\n`（50字节，SHA256=`04ea1ff988e7fbf6d7cd15431090548902b85e89e1d0823fd0f089e2c2c74c12`）。任何额外输出（含tracing）、truncate/损坏/receipt与原件冲突均拒绝。以上长度/hash是固定字符串静态计算、待真实release正控复核，不是本卡native回执；不符时STOP，不为求绿放宽匹配。`stderr+0事件`即使同文本，缺受核producer回执/真实argv/build锚仍不能E。

**因果证明与可达性（静态源，不是本卡执行）。** `src/main.rs:147–186`先检查完整live group/venue/mode/command，`:212–215`传播`for_native/read_live_context(...)?`。`controlled_live.rs:455–462,496–499`按编译期PROJECT_ROOT/最终T/run核canonical manifest，**通过后**`:500`调用`require_control_pipe:466–474`。该函数在Unix对`/proc/self/fd/0`做metadata，失败`:471`或非FIFO`:474`只返回`CONTROLLED_MODE: CONTROL_CHANNEL`；整个受支持源中的该错误只有此函数两处，不接受晚期同名文本。原`control.run_live:2159–2162`确实以`stdin=PIPE`派发同已核argv；但PIPE不保证进程mount namespace有procfs。在不挂载`/proc`的离线环境，metadata仍失败，错误经`:500 ?`及main `?`直接以anyhow Error/exit1结束，早于`:501–504`的activation/context读取、main后续public/config/credentials及`:359–371` run安装/`bot::run`，因而交易动作不可达。这是D3后可达的真实native分支，不改路径/argv/pipe、不加native注入点。固定输出不能区分metadata失败的errno或非FIFO细因，资格不声称已确定这些更细事实；它只结合受核源/ELF/真实producer证明该函数终止阶段。缺procfs正控明确选择metadata失败，非FIFO不另立族或另设正例。

**Q/保存兼容与逐接缝闭包。** 仅native看不到procfs不影响父进程保存的canonical context/公配/activation；原`run_live:2080–2184`先终检/arm、保存started/context再supervise，receipt由该原监督器退出drain后排他落盘；`finish_live_evidence:1993–2022`按原规则形成PROCESS_FAILED/AUDIT_UNAVAILABLE，`LiveEventStore.finish/close:866–937`不写保护guard，`arm_live_guard:231–256`本来也已保存该run的ARMED身份。ARMED/执行失败不是自动LOSS_LATCH/HOLD豁免：Q仍独立拒绝任何真实保护/未知/占用。此E早于native run安装，没有RunFinalized事件；原0字节events、三complete=false/未知PnL与E不是互斥。随后`launch._stopped_window`必须在原audit_complete拒绝前识别该完整失败分支→有界读原始回执/argv/context/公配/ended/release→纯recovery资格→原新attempt的predecessor_qualification/verified SHA→S3→F2/A3→第二read→真实seed。重用D5全动态OLD和新批准，不替换Q，不由后继操作者声明“环境安全”。这里只修准入证据，不增加生产procfs探测/修复服务；后继环境未恢复可以再次同样早退，不承诺每次能交易。

**0942实际裁定：`EVIDENCE_INSUFFICIENT / HISTORY_REQUIRES_TAKEOVER`，不把它包装成可重启。** [事故报告](../../../data/reports/2026-12-08-btc5m-approved-supervised-start-0942/report.md)、[恢复评估](../../../data/reports/2026-12-08-btc5m-approved-supervised-start-0942/recovery-assessment.md)和原evidence只读：started SHA=`ccef6dbe1c9729bc97c589df0e12c4aca604020a22fb6681868bfb8b33530d38`；ended SHA=`2f99173305efcc79b2ac4bdf7fb606b1e06814a05d0924add16eee96dd95a23e`；run-log SHA=`d5eea03648f57cf59e5637ee4af0ee159eac5abe2ff335eb9a113456cc7680a4`，52字节；events空。实际ELF SHA=`c75796c1f14cb3ef774f0b43be60867362014054dea50b0161195066376a2736`与started/dispatch及容量release manifest一致；已核`artifacts.json` SHA=`1df87ec30b73f4462ccf5c92296b0867943a33992153194ed01d7cdf2ba80025`，其中main=`7d9e9b28c687a01357bd735d3a7f9c00d98d88a00582cd2dcb0f593718379088`、controlled_live=`e946ece11ca7687c3e9ba7c66b2a4c362ea20a9b551044d83a3043bfa00eeed6`与实际源/started相符。源码/固定制品因果族可核，不把未证部分一笔抹掉。

但保存的`launch-dispatch.json`只有controller_argv，**没有真实popen child_argv回执**；可从精确controller源码推导其应构造的argv，不能充当历史测得的exec argv。尤其`control.append_run_log:1974–1990`会截断单行、满预算静默丢弃并吞写错，52字节/`discarded=1`不能证明stdout/stderr完整；没有流原始计数/hash/EOF或等效的当时完整退出捕获。不能今天新造D4回执给0942补齐。即使另找到当时已存在的两项原件，也只允许另行审计历史因果：其LIVE_CONTEXT_PATH不属于本次唯一CONTROL_CHANNEL族，不能静默放宽本E合同。09:48保存guard/activation一致仅说明当时快照，不是当前Q/账户准入。三个complete仍false、旧PnL未知、旧NO-GO和原件不变；新实现即使通过全部离线测试也不自动让0942获准。

### V1.57历史 D5 最小承载、双端动态OLD与防重放

不新增批准版本/CLI。仅完整Current S3=`btc5m-restart-safety-facts/3`、F2=`btc5m-startup-observation/2`、A3=`btc5m-manual-restart/3`扩展合法动态前驱；沿既有严格键集及Q1/原摘要。`/2`、无新政策、未知/半final/混形不能落到宽松路由。原人工ownership/known entrances/operator_confirmation仍是其本义，不代替Q/N/E。

| 最小域/格式 | 来源与消费者绑定 |
|---|---|
| OLD五键：`old_run_id/old_risk_window_id/old_authorization_ref/old_candidate_digest/old_activation_sha256` | 实际guard/activation→Q/N/E→S3→F2→A3.current_takeover_evidence及A3外层；五者逐项相同；合法ID/64hex严格校验，不从任意CLI old_run建立可信来源 |
| BIND五键：`run_id/risk_window_id/authorization_ref/attempt_id/candidate_identity` | 每轮新身份，attempt_id=run_id；三个新ID分别不同于OLD对应值，候选最小承载仍`{binary_sha256}`。原public_identity完整files/binary、两种公配SHA、原candidate_digest另照原始算法核真实字节 |
| 资格投影（只加到本次原attempt-reserved record） | `predecessor_qualification={kind:"NORMAL_COMPLETE"或"PRE_NATIVE_CONTROL_CHANNEL_EXIT",predecessor:{OLD五键},source_sha256:{PROJECT_ROOT相对路径:实际SHA}}`；source路径无..、绝对路径或重复，≤16个证据定位（构建源集合压为已有release manifest摘要），沿≤4MiB输入/各文件原界限；不是供操作者提交的accept布尔。record仍≤65536字节 |
| 原verified/equity | `verified_evidence_sha256`绑定上述真实record字节；Q/N/E来源到写前再读回。A3仍完整携带S3/有序完整声明/参数/K0/R/B/T/D/候选/有效期和原Q1摘要，不新增native“忽略资格”字段 |

Python `_scope`改为显式从已完整判别的Current schema路由决定是否要求OLD_RUN常量；所有OLD字段仍严格检查。`validate_safety`/`validate_final`/`bind_observation`/`materialize_final`各调用必须同路由，不让FINAL有A3 /3而内层S3 /2混过。launcher Current准备阶段必须调用Q/N/E，移除现`_auto_prepare`针对固定旧run才执行的分支条件，但不改变legacy路径；FINAL直接提交也必须核同一record/OLD/guard与防重放，不能用先前资格缓存跳过。

Rust Current `bind`删去的只是`old_run_id==OLD_RUN_ID`，保留全部语法/内外OLD相等/账户asset/声明/时间/新旧ID不同。增加私有`matches_predecessor(old_run, old_window, old_authorization, old_digest, old_activation)`，只读bind已核的opaque safety。外层`RestartApproval.check`：`RiskBasis::StartupEquity{settlements:Current,..}`必须通过该匹配；其它variant仍`old_run_id==OLD_RUN_ID`。不是“只要是StartupEquity就放开”，Strict /2不能借此通过。`for_live→check_attempt/check_declaration→RiskBasis.check`、reader final与实际seed均走同一对象，现金±1atom/身份/过期仍失败，不安装baseline/clearance、不发送。

每轮锁内当前前驱与原CAS expected完全相同；完成A→B后guard/activation指B，B→C只认B。提供A祖先、重用B已消费批准/attempt、换run却沿B授权、过期或同attempt再交均按原reason拒绝，无自动换ID/续期/回滚。原attempt create-once及guard持久化屏障共同防重放；已durable接受/预留即视为已花费，后续失败不得删除证据再试。不新增全局ID registry；使用原输入身份/已存attempt/批准对象的一次性约束，不声称证明所有历史任意字符串永不相同。

K0为当轮首读实测正cash_atoms，第二冷读及seed精确相等；R沿原checked整数百分比向下至6位USDT小数，当前2000bps、R>0、原金额/时长上限。B独立，当前默认`"66.872000000000000002"`，不从K0/R推导B、不加R≤B、不取min。新净PnL从新K0起算；旧账不补、旧U不填0/继承/净额抵销。已有保护LOSS_LATCH/HOLD/other_hard_stop即拒绝，资格不授予清除权限。旧claim/迟到现金仍走原Current/现金一致性门，完整声明不因直接前驱空事件丢掉更早已知义务。

### V1.57历史 D6 稳定原入口与分阶段拒绝

下列是**实现及独立离线验收后、另获生产批准才可执行**的操作模板，本Design未运行，不构成现在的启动命令。无新run源码常量、无scratch主脚本；每轮只重新提交原配置/有界S3资料/身份与明确批准。公共INTENT从既有BTC5m公开配置沿用所有非本次字段，`controlled_run`仅五键：`budget_usdt`、`duration_seconds`、`operations_mode`、`loss_policy="startup_equity_percent_v1"`、`max_loss_bps=2000`；无人工K0、无max_loss_usd占位、无预填A3。模式/时长/B按原配置机制和本轮批准，不改CLI语义。

操作者在规范`input_root/takeover_ref/attempt-reserved.json`提供**完整原S3键集**：D5 OLD五键，加`schema_version/takeover_ref/account_identity/deployment_id/asset/declared_orders/not_before/expires_at/known_entrances_not_concurrent/old_loss_latched/other_hard_stop/occupancy_known_clear/funds_ownership_confirmed/source_evidence_sha256/operator_confirmation`。account仍原venue/chain/mode/trading/signer五键，asset为USDT/18/56，operator_confirmation为`subject/confirmed_at/scope`（原scope固定字符串）；sources为同目录已有操作者记录的`[{path,sha256}]`，原≤16/4MiB边界，不以复制旧审计充数。S3只表达人工责任，OLD/Q及N/E由原入口独立核原件。批准时间必须为本轮真实有效区间，不使用本例自动生成授权。

```bash
# cwd=BOT；变量均来自本轮获批输入，不是本卡赋予的生产值。
# INPUT_ROOT 是 PROJECT_ROOT/data/reports/${INPUT_DATE}-btc5m-controlled-paper/evidence。
# INPUT 是该主题内本轮公开startup-intent.json；ORDER_ARGS包含完整有序声明。
ORDER_ARGS=(--declared-order "$ORDER_1" --declared-order "$ORDER_2")
# 上行仅展示重复参数写法；实际须放入已核的全部声明，不能照抄为两单。
/home/pascal/workspace/yquant-investment/.venv/bin/python tools/predictfun/btc5m_launch.py \
  --config "$INPUT" --auto-prepare --rpc-url "$APPROVED_RPC_URL" \
  --run-id "$NEW_RUN" --deployment-id "$DEPLOYMENT" \
  --risk-window-id "$NEW_WINDOW" --authorization-ref "$NEW_AUTH" \
  --old-run "$GUARD_RUN" --old-risk-window "$GUARD_WINDOW" \
  --old-authorization-ref "$GUARD_AUTH" --old-digest "$GUARD_DIGEST" \
  --takeover-ref "$NEW_SAFETY_REF" "${ORDER_ARGS[@]}"
# 默认不传--evidence-root；显式等价时在同一调用末尾加 --evidence-root "$INPUT_ROOT"。
# 原RPC值绝不写入日志/文档；审计恒为[REDACTED]，不示例认证URL。
```

`NEW_*`与`NEW_SAFETY_REF`每轮重新批准，`GUARD_*`来自本轮锁内真实读回的期望值，不填上轮祖先常量；实际不符即拒绝。B结束后，用同一入口/同一已验代码重新准备C的INTENT/S3/新身份，OLD填B，无源码改动。输入位于何日由操作者资料定位，最终run根仍以T为准；显式根跨日错误拒绝、默认可随T选根。不能通过把历史0942目录作为evidence_root或复制其文件“修复”它。

| 最早失败阶段 | 对外非零reason族/动作 | 必须如实核的副作用 |
|---|---|---|
| 输入路径形状；或T后日期/实际manifest终核 | launcher固定`LIVE_CONTEXT_PATH`；controller沿`CONTROLLED_MODE/context/LIVE_CONTEXT_PATH`；native原错误保持 | 新attempt/activation/guard/dispatch/交易child/交易动作0；前者reader0，后者允许原首槽与新只读准备记录，不动旧字节 |
| Q/前驱/证据不足、未知因果/完整输出 | 身份/摘要漂移固定`HISTORY_IDENTITY`；定位缺失/非唯一固定`HISTORY_MISSING_OR_AMBIGUOUS`；E缺回执/argv/完整输出或非受支持因果固定`HISTORY_REQUIRES_TAKEOVER`，沿原reason结构，不输出任意路径/URL | 不发布activation、不轮转guard、dispatch0；人工只能补真实缺证/另批原处置，不允许safe=true重试 |
| 批准/有效期/已用attempt、漂移 | 原`RESTART_APPROVAL_DRIFT/EXPIRED/REPLAYED`，声明沿`DECLARED_ORDERS_MISMATCH`；混形不降legacy | 失败后不消费第二次；如此前已预留则保留已用记录；旧guard/activation不回滚 |
| LOSS_LATCH/HOLD/硬停、当前占用/未知发送 | 原`RESTART_OCCUPANCY_UNKNOWN`及guard/HISTORY/SUBMISSION_UNKNOWN族，原拒绝为准 | 不清闩、不自动解除HOLD、不换新ID绕过；不进入交易 |
| 第二读/写前最后核验 | 原facts/cash/gas/source/freshness及共享启动reason | attempt可能已预留，reader已执行；activation/guard新增变更0、dispatch0；不重采样修补FINAL |
| controller自身C终检/TOCTOU拒绝 | 原controller结构化reason；无自动重试 | dispatch=1，交易child=0；activation/guard可能已改，不谎报零副作用、不回滚 |
| 实际native seed拒绝 | 原`CASH_BUDGET_MISMATCH/RESTART_APPROVAL_*`或原Current/refusal | dispatch=1、交易child可为1、原生只读观察可已发生；新RESERVE/签名/POST/撤单/兑付0，无baseline提交；不称dispatch0 |
| CAS竞争/写确认未知 | 原`BARRIER_ROTATION`、`BARRIER_DRIFT`；未分类driver/写异常沿`STOPPED_NO_RETRY/LAUNCH_PREPARATION_FAILED` | 最多一个接收；未知写结果不得标未发生，不自动覆盖/删除/重试 |

公开reason为固定词汇，必须保留原`{status:"REFUSED_NO_RETRY",reason:固定码}`或原`STOPPED_NO_RETRY`结构/RPC脱敏，不把任意exception/stderr原文输出给用户。批准漂移/过期/重放分别为`RESTART_APPROVAL_DRIFT`、`RESTART_APPROVAL_EXPIRED`、`RESTART_APPROVAL_REPLAYED`；真实guard/activation不符沿`UNEXPECTED_BARRIER/ACTIVATION_DRIFT/BARRIER_DRIFT`，不替换为新成功状态。缺证的细项只写固定类别（candidate/argv/output/predecessor）的受限本次离线验收/诊断结论，CLI不新增任意文本/绕过flag或兼容unknown分支。

### V1.57历史 D7 精确实现提案allowlist、估算与G3

本次文档写路径**仅RFC/SPEC/Design三独立文件的R26受影响正文及版本互引/追加记录**；下表仍是主控Design Gate冻结的后续7生产+7测试/4制品最小实现提案，不是本卡代码写权限，不自行扩权。相比上游5文件初估，新增control为真实argv/流回执producer及live身份，local_signer只为链接了Rust /3的reader换pin；真实必要原因已在本卡comment4767报告。若主控不接受这两处，不能只改5文件却宣称消费者闭包成立。所有路径相对BOT，不叠加下方任何历史ST/CAP/N清单。

| 生产文件（7个，均既有） | 实测当前行数 | 预估修改/新增行（非净增） | 职责/总行数停止阈值 |
|---|---:|---:|---|
| `tools/predictfun/btc5m_launch.py` | 1834 | 140–230 | 路径/输入root与最终root分离、锁内资格、写序及record；≤2100 |
| `tools/predictfun/btc5m_pre_send_exit_recovery.py` | 341 | 200–280 | 保留旧qualify，追加纯E/纯路径与流计量leaf；≤650 |
| `tools/predictfun/btc5m_startup_equity.py` | 493 | 15–35 | 仅Current scope动态化；≤540 |
| `src/service/predict_fun/account/manual_restart_1d6a.rs` | 659 | 15–30 | 外层Current OLD对齐、Strict不放开；≤720 |
| `src/service/predict_fun/account/manual_restart_1d6a/current_takeover.rs` | 179 | 10–25 | 内层动态OLD/私有匹配；≤220 |
| `tools/predictfun/btc5m_control.py` | 2363 | 25–35 | 原child构造抽函数/写前复用，collector小接线、live两pin与identity缺项；总≤2400，净增≤37 |
| `tools/predictfun/local_signer.py` | 824 | 2–6 | 仅RECONCILE_BINARY/RECONCILE_SHA256两个Assign；其余字节不变，≤830 |

生产估算合计407–641行修改/新增，**不是必须写满或净增**；测试另计下表470–810行。剩余实现+独立离线验证初估8–14工程小时，排除排队/主控Gate、缺证、网络/账户/生产许可；取代5文件/170–310及4–8小时的粗估，不作为验收门槛或工期保证。T3先去掉可复用/重复代码，不为凑文件数忽略外层consumer。

| 测试文件（7个，最后一项新建） | 实测当前行数 | 预估修改/新增行 | 唯一职责/总行数停止阈值 |
|---|---:|---:|---|
| `tools/predictfun/tests/test_btc5m_launch.py` | 1886 | 40–90 | 原native_main fixture接新路径/计数边界，不抹继承dirty；≤2100 |
| `tools/predictfun/tests/test_btc5m_startup_equity.py` | 951 | 60–100 | 原三槽helper最小参数化run/OLD/现金/场景，真实当前身份清单；≤1100 |
| `tools/predictfun/tests/test_btc5m_pre_send_exit_recovery.py` | 611 | 60–100 | E计量/严格反例与旧qualify保留；≤800 |
| `src/service/predict_fun/account/manual_restart_1d6a/tests.rs` | 476 | 35–60 | 外层check/seed动态OLD及/2拒绝；≤560 |
| `src/service/predict_fun/account/manual_restart_1d6a/current_takeover/tests.rs` | 176 | 30–60 | 内外OLD漂移/新ID重放；≤250 |
| `src/bot/runtime/live_control/tests/startup_history/startup_equity/current_takeover.rs` | 555 | 45–80 | 原ignored probe可接不同轮现金/前驱并跑真实seed，不改生产入口；≤680 |
| `tools/predictfun/tests/test_btc5m_reusable_restart.py` | 0 | 200–320 | RR26矩阵/同一代码A→B→C、真实producer与原native消费者联通；≤450 |

**G3定向核定。** launcher1834/control2363及test_launch1886为1201–2400受控文件：owner分别是原锁内启动交接、controller生命周期、该入口fixture，不把资格算法/collector堆进它们。最小leaf已经是341行recovery模块，纯E/计量/路径归这里；先固定原parser/child argv回归→抽原child构造并移写前→接纯leaf→再接动态资格/双端匹配→定向复验，避免循环import（recovery只依赖live/stdlib，不反向import control/launch）。新矩阵归小测试叶，不扩951行startup helper为新平台。

本提案**不授权**任何文件达到2401。control若不能在≤2400内完成，或其它文件超表中阈值，先STOP交主控，本次不夹带大拆分。若确需架构例外，最小后续拆分边界已确定为`tools/predictfun/btc5m_live_start.py`仅承载现有纯启动/child路径构造（control facade不变），顺序为冻结原ST25/RR26时序/错误次序→迁移纯规则、消除反向import→补入真实identity→重跑相同legacy/Current/argv/seed闭包；该新文件/迁移**不在本次allowlist**，须明确修订Design/Gate，不能把治理决定留给实现者。≥3600无豁免不得扩张。Rust文件与其余测试均≤1200，不作无关重构；本长篇历史Design为文档，不借其长度豁免Python G3。

`control.public_identity`现LIVE_PATHS缺Current leaf/percent/observation等被编入ELF的细项；仅将**本次改动且当前缺失**的`src/service/predict_fun/account/manual_restart_1d6a/current_takeover.rs`及新`tools/predictfun/tests/test_btc5m_reusable_restart.py`纳入LIVE_PATHS，原其余缺项由普通制品depfile绑定，不借机全量重整身份列表。原顶层manual/equity/recovery及旧测试已在files；新unit/native测试与startup测试按最终候选SHA清单单独绑定，不虚报为runtime成员。若最小producer实际又依赖新文件，必须先报告，不让遗漏身份成员的测试通过。

两普通制品须由同一最终Rust源码/锁定依赖在隔网scratch target各构建一次，排他保存到**新的**root相对`data/reports/2026-12-08-btc5m-reusable-restart/evidence/artifacts/restart-v1/{polymarket-toolkits,btc5m_reconcile}`；同主题`evidence/artifacts.json`记录两ELF SHA/depfile输入，`evidence/candidate.sha256`绑定源码与Cargo.toml/lock。此为交付制品位置，不是run evidence_root或生产运行新持久化层；主控Gate须明确包括这些本地制品写路径。不覆盖capacity-v1或0942原件。四selector赋值仅绑定真实新制品；路径/hash未知前不能填假常量或用test binary替代。资格叶的release manifest锚以同一已核制品来源为准，不能让操作者sources任意指定信任锚。

### V1.57历史 D8 RR26最小离线验收与真实selector前提

以下全是后续计划，**本T2未运行任何业务/native测试、build或启动**。独立Validate必须在最终同候选上实际执行；旧容量/脱敏/ST25只定向回归，不机械重跑全矩阵。存储/时钟/secret/transport仅用原mock/synthetic，资格/严格parser/materialize/shared_start/native Current/read/seed不得整体mock；不接真实账户/RPC/DB，不执行真实或模拟venue交易。不同run/OLD/现金为参数而非逐run改源码/fixture常量。

| SPEC ID | 精确新增pytest入口（均在新`test_btc5m_reusable_restart.py`）/原消费者 | 必需观测 |
|---|---|---|
| RR26-01 | `test_rr26_paths_original_entry`，原_main→control纯child构造/真实parser→native context拒绝接缝 | 四层/默认显式/少多层/BOT/custom/symlink；入口→T及T→交接两种跨日；真实popen argv值和冻结T/D；分别核reader/attempt/activation/guard/dispatch/交易计数 |
| RR26-02 | `test_rr26_normal_original_consumers`，原_stopped_window正常回放→三槽 | 非1d6a的HEALTHY真实资格→Python S3/A3→Rust外层/Current→seed；旧账字节不变 |
| RR26-03 | `test_rr26_early_exit_and_0942`，原launcher→run_live/普通ELF/supervise→原资格→原入口三槽 | 下述无procfs完整正控必须先真实产出E、原始流/exit/EOF回执及保存原件；恢复正常procfs隔离环境后新身份三槽实际消费；0942缺证/非本族拒绝，ELF/源/argv实绑，不补capture/complete |
| RR26-04 | `test_rr26_two_successors_same_code`，同一进程测试集固定实现A→B→C | B/C至少两个不同run/window/auth、独立S3/首读/FINAL/第二读/seed；守卫依次指B/C，各次K0不同；没有源码/历史fixture常量突变；第二次祖先A拒绝 |
| RR26-05 | `test_rr26_identity_drift`，Python及Rust原outer/Current/seed | 账户/chain/mode/地址/deployment、OLD candidate/activation、新candidate/公配/有序声明逐项漂移拒绝，不能仅断言任意异常 |
| RR26-06 | `test_rr26_replay_and_expiry`，原锁/attempt/CAS及native check_attempt | 等号过期、已用批准/attempt、改新ID沿旧批准、祖先均拒绝；保护/旧字节不变 |
| RR26-07 | `test_rr26_causal_evidence_required`，复用RR26-03实际生成E→原资格消费者及后继三槽 | 先核完整正控可E并走新轮；stderr+0事件、假printer/错ELF/源码/release/argv、缺receipt、额外输出、截断/溢出/无EOF、signal/forced cleanup/未知分支逐项坏时拒绝，不能只测人工拼receipt |
| RR26-08 | `test_rr26_unknown_send_and_obligations`，原Current三槽/seed | 即使同名stderr仍拒已发送/风险事件/未知发送；当前挂单/持仓/义务/身份不明不放过，完整声明不丢 |
| RR26-09 | `test_rr26_protective_stop_not_restarted`，原healthy分类/锁内门 | exit0但终态坏，LOSS_LATCH/other_hard_stop/HOLD拒绝；不因换K0/ID复位 |
| RR26-10 | `test_rr26_cas_and_write_unknown`，原guard mock/fake activation→真实launch顺序 | 竞争最多一次接受；锁/完整CAS expected/前驱字节漂移/读回未知保留STOP；不回滚/重试 |
| RR26-11 | `test_rr26_equity_and_seed`，首读/第二读/实际seed+原参数/期限 | 每轮新实测K0/独立B/原R精度/2000bps；现金±1atom、声明/identity/facts/期限漂移拒绝；seed可已dispatch1但新增发送0 |
| RR26-12 | `test_rr26_audit_and_effect_stages`，controller原supervise/finish/脱敏 | D6各阶段分别计数，旧ended/events/PnL不变；新receipt仅受信producer生成，敏感URL不进入argv审计/输出；稳定原入口可用、不依赖scratch主脚本 |

Rust增加`rr26_`前缀的outer/current colocated用例，至少`rr26_current_outer_dynamic_predecessor`、`rr26_strict_keeps_fixed_predecessor`、`rr26_current_inner_old_tuple_drift`；原native桥完整selector仍为`bot::runtime::live_control::startup_history::startup_equity::current_takeover::n25_entry_native_probe`（ignored），修改只使其按收到的本轮数据运行原消费者。桥每次重启冷trader/context，不能复用上轮receipt/clearance；记录observe/verify/seed三槽回执、真实拒因及baseline/RESERVE/签名/POST计数。A→B→C若只到Python或只有一轮seed、被skip/零命中，RR26-04不通过。

执行前提定向核实：ROOT `.venv/bin/python`本卡实查Python3.12.13、bwrap/unshare/cargo路径存在；仅工具存在不证明沙箱/离线依赖可用。本卡不安装、不改权限、不试网络。后续沿既有bwrap公开挂载/clearenv/禁网只写worker scratch，正式BOT源码和锁定依赖只读，禁止skills/.env、真实keyring/HOME/DB、宿主运行socket；TMPDIR/CARGO_TARGET_DIR在执行者scratch。若隔离或依赖不可用，必需验收block，不退回联网/不skip。不得只`unshare -n`后仍挂载真实凭据。

最小命令形状（**全部在上述隔离前缀内**，cwd=BOT，W为执行者scratch；不是本卡已执行命令）：

```text
cargo test --locked --offline --target-dir W/native-target --lib --no-run --message-format=json
# 从真实compiler-artifact选择kind=lib、profile.test=true、executable非空的唯一binary=NATIVE。
NATIVE --list
NATIVE rr26_ --nocapture
# Python会用实际NATIVE调用以下完整selector；先--list核该项唯一存在：
NATIVE --ignored --exact bot::runtime::live_control::startup_history::startup_equity::current_takeover::n25_entry_native_probe --list
cargo build --release --locked --offline --target-dir W/release-target --bin polymarket-toolkits --bin btc5m_reconcile
# 绑定R25_NATIVE_TEST_BINARY=NATIVE；R25_LIVE_BINARY/R25_RECONCILE_BINARY为本人新普通release，非测试ELF。
ROOT/.venv/bin/python -B -m pytest --noconftest -p no:cacheprovider -q tools/predictfun/tests/test_btc5m_reusable_restart.py
ROOT/.venv/bin/python -B -m pytest --noconftest -p no:cacheprovider -q tools/predictfun/tests/test_btc5m_startup_equity.py -k 'st25 or actual_public_identity_and_ordinary_binaries'
ROOT/.venv/bin/python -B -m pytest --noconftest -p no:cacheprovider -q tools/predictfun/tests/test_btc5m_pre_send_exit_recovery.py
ROOT/.venv/bin/python -B -m pytest --noconftest -p no:cacheprovider -q tools/predictfun/tests/test_btc5m_launch.py::test_main_rpc_audit_redacted_only_at_persistence
ROOT/.venv/bin/python -B -m pytest --noconftest -p no:cacheprovider -q tools/predictfun/tests/test_btc5m_declared_capacity.py::test_cap25_selectors_tamper_before_owned_secret
```

**RR26-03/07完整正控构造（已冻结，非留给Implement选族）：**

1. 固定D7同release普通`polymarket-toolkits` ELF、其reader、源码/depfile/候选清单/四pin和新producer；两测试复用同一参数化fixture，不能用cfg(test) ELF作E来源。沿原test_launch的secret/transport/clock/存储隔离接缝准备有效Current /3公配、另批run/window/auth、完整声明和真实通过原资格消费者的有限N前驱资料；Q、身份、严格解析、物化、路径和资格不mock。前置首读/第二读沿原native桥synthetic只读回执，不绕过原消费者。秘密loader只供dummy环境，不读取真实秘密。
2. 在bwrap私有mount/user/network namespace内运行原launcher `_main`及其原dispatch→`control.run/run_live`；禁网、clearenv（不带RUST_LOG/RUST_BACKTRACE）、不挂真实HOME/keyring/.env/socket，不挂载`/proc`，不存在`/proc/self/fd/0`。只读挂载明确的BOT源码/两普通ELF/release清单/解释器及其运行库、/usr/bin/git和身份所需非敏感HEAD/ref/object元数据（不挂Git config/credentials/hooks），隔离可写树全在worker scratch；以bind mount把scratch的公开activation/guard及`PROJECT_ROOT/data/reports`挂到**编译期同一绝对路径**，保持mode/owner/regular/no-symlink。绝非把scratch路径塞进evidence_root/manifest，不复制事故目录。producer做真实candidate hash/public_identity和全D3终核，实际popen对象仍是受核普通ELF且stdin/stdout/stderr=PIPE；不替换popen为printer，不改已检command，不直接调用supervise制造错manifest。保留原两个账户锁/屏障；dummy与synthetic只在原允许的secret/transport/测试存储接缝，不替代资格或identity。
3. 父进程可照常读写上述真实public资料，缺procfs不影响D3路径字符串相等或原metadata/public/activation验证。普通ELF在`read_live_context→require_control_pipe`因metadata缺失原生退出1。原supervise必须同时真实drain双流并记录EOF/完整hash/byte count；deadline应足够，若超时/signal/清理或输出不精确则该正控失败，不能放宽。`finish_live_evidence`先原样保存ended，**之后**从该原件有界读回五键exit_facts（其stop_reason把supervisor的None规范成PROCESS_FAILED），核child原生return/signal/cleanup相同后，由run_live排他写小回执；不得直接复制带elapsed_secs等附加键的raw facts或把receipt写在ended失败前。collector/写错只造成缺证，不修补ended或保护状态。核context/公配/dispatch/attempt/guard身份同一，events0/没有native seed/交易动作，旧三complete仍false/PnL未知。
4. 再在正常挂载procfs的同规格禁网隔离环境读取**同一scratch保存原件**，不重写旧run/context/ended/回执或修改release/pin/源码；用原launcher `_stopped_window`→纯recovery而非直调手拼资格，断言kind精确为`PRE_NATIVE_CONTROL_CHANNEL_EXIT`，并由新一轮原入口及新批准/新K0完成首读→FINAL/A3→第二reader→原native桥真实seed。后继普通live派发的native消费者仍使用既有测试桥拦在seed，发送sentinel为0；此正常路径不执行普通live交易。旧公配在历史T验证、当前授权在当前T验证。Q或义务/资金漂移仍拒绝；不能mock资格通绿或把旧失败ended改HEALTHY。
5. RR26-07由上述已实际生成完整正控取有限副本逐项破坏，保持其它项合法，再经原消费者拒绝；伪printer即使一模一样输出也因ELF/release/producer锚拒绝。RR26-04的A→B→C固定同候选，每步新批准/实测K0，允许A为本族E、B为原桥生成N，C绑定B；不逐run改源/fixture常量/信任锚。两测试的完整E正例和RR26-04三槽均必需非零命中。namespace不可用、无法在固定绝对路径作公开overlay或离线依赖缺失时必需验收block，不能改argv/开网/skip/给native加旁路。

上述是E的真实原controller/普通ELF执行边界，与后继正常路径的原controller→native test consumer接缝分开；全部业务发送合成且sentinel禁止，不接venue。四pin负控复用原选择器篡改测试，仅在scratch有限副本变更，候选原件不动；旧Strict回归和脱敏/路径计数用原test_launch/test_recovery定向nodeid。不得为绿灯删旧fixed-hash断言；仅把确属当前候选断言换成实捕新清单，历史断言/证据保持其适用范围。

每条命令保存原生exit、实际argv/cwd、binary/depfile/源码SHA、JUnit完整nodeid（执行时为上述pytest各加本轮独立`--junitxml=W/rr26-对应子集.xml`）；按`test_rr26_`完整nodeid去重核12个入口实际各≥1命中，参数化反例逐项覆盖；四selector篡改nodeid必须实际4项、RPC完整值脱敏必须命中所列原入口，Rust`rr26_`与ignored桥均须明确非零命中/成功回执。所列capacity文件只读复用1个nodeid，不加入修改allowlist/重开容量矩阵。tests exit0但0项/skip/仅--list不算执行。普通release身份与test binary分别记录，不能把cfg(test)桥当生产制品。T3自测不代独立Validate。离线成功仅OFFLINE/SYNTHETIC，不表示当前Q、0942资格或生产成功。

### V1.57历史 D9 Gate交接、上游指针与停止/回退

本次t_c837f5cf只编辑三层文档的R26受影响正文/互引/版本记录并静态核源码/路径/因果/输出字符串及文档质量；无业务测试/原生执行/构建、账户/网络/DB、真实配置/activation/guard变更。本卡不自签Design Gate或Implement解锁。需要真实证据不足、额外文件或受限命令不可执行时遵守动作级STOP/block，不换工具/形式重放。

现行版本为RFC V1.46 / SPEC V1.47 / Design V1.57，来源SHA以元数据为准。旧V1.45/V1.46/V1.56主控同步和run4470=REVISE保留时点与失败，不全文改写历史。本次取代不可达的唯一E族及旧投影，冻结CONTROL_CHANNEL因果/真实回执规范化顺序/无procfs正控；D3写前门、Q/N、D5动态OLD/新批准/资金、7生产+7测试/4制品不扩。容量/RPC脱敏/参数化/双读seed/锁CAS的已签收适用性复用；不能据作者自检改判旧Gate。fresh独立Gate t_ff810844按最终SHA复核本修订，原Implement t_a2de048d保持blocked、业务Validate t_88df1a7f保持原链，由主控另行冻结正文，不自行解锁。

**短closure ledger（仅静态设计闭合，不是业务通过）：** A＝D3四层/最终T/同源argv与D5风险资金保护保持；B＝D4的`:497路径通过→:500管道metadata失败→main ?直接退出`给受支持producer可达源；C＝D4/D8明确run_live→普通ELF→supervise计量→ended读回/小回执→原_stopped_window/纯资格→新attempt SHA→S3/F2/A3/第二read/seed，Q与保存原件兼容；D＝D8固定无procfs原producer完整正控及逐项反控、同候选A→B→C，不另选错误族；E＝三层现行互引/词表/投影/receipt/RR矩阵同步。**仍开放：** fresh独立Design Gate尚未签收；**未实现planned/NOT_RUN：** D2/D3/D4/D5差量、release/collector、全部RR26及普通ELF实际输出/三槽验证。其它run4470已闭合且本修订不影响的项目复用适用性，不重做历史全审。0942的缺证与不属本族保持拒绝，账户NOT_ESTABLISHED、生产NOT_AUTHORIZED/HOLD。

T3经Gate才按D7实施、保存前像到本人scratch并定向RED→GREEN，独立T4验最终同候选。任何E缺证（含0942）、LOSS_LATCH/HOLD、当前资金/义务或写结果未知均保留原失败/STOP，绝非自动恢复。回退限已授权源码/测试的最小反向patch与离线复验，不Git reset/stash/clean，不回退/删除activation/guard/attempt或新建批准重试。Gate如不接受新增回执/两selector文件，最小后果是本能力范围未闭合、Implement继续HOLD，而非删验收后放行。

本版本修订记录：**V1.55（2026-12-08）**新增D1–D9承接R26、四层路径/最终T写前门、严格E及0942缺证、Python/Rust外层/内层/seed动态前驱、原入口/阶段副作用、精确7生产+7测试提案与G3/离线验收；只读RFC/SPEC，保留V1.54以下全部历史记录，旧FAIL不变PASS。


主控版本同步记录：V1.56（2026-12-08，Asia/Shanghai UTC+08）仅承接用户已知情确认的7文件范围及上游状态/版本/SHA同步；V1.55详细算法与历史记录保留，待独立Design Gate，不是实现或实盘PASS。

本版本修订记录：**V1.57（2026-12-08，Asia/Shanghai UTC+08）**t_c837f5cf仅R26-GATE-01；配RFC V1.46 / SPEC V1.47，冻结CONTROL_CHANNEL_BEFORE_NATIVE_CONTEXT_READ / PRE_NATIVE_CONTROL_CHANNEL_EXIT，保留D3门，补原producer可达因果、真实固定流/exit规范化回执及RR26-03/07完整正控。7+7/4不扩，0942缺证拒绝，run4470 REVISE保留；fresh独立Gate及实现/业务均planned，不放行生产。

</details>

<a id="startup-equity-percent-r25"></a>
## R25：启动资金百分比止损与原运行参数的最小接线（2026-12-03）

<a id="r25-current-final-start"></a>
### R25.ST 严格Current FINAL启动接缝：唯一活动实现增量（2026-12-07）

#### R25.ST.1 局部优先与已验基线

本节落实元数据所引RFC R25.3e / SPEC R25.2e.5，不另定需求。仅替换严格Current FINAL额外120秒起点偏差，并使同一纯判定在production写前可达；下方CAP/N及其它历史allowlist不是本轮授权。原[Current验收](../../../data/reports/2026-12-04-btc5m-current-takeover/validation.md)、[声明容量独立验收](../../../data/reports/2026-12-06-btc5m-declared-token-capacity/validation.md)及本地落地PASS保持原作用域，容量delta已验，不重做旧13付款普查、direct landing、容量全矩阵或旧账。上游所写“Design V1.53只读尚未同步”为T1交接时点，本V1.54完成局部承接，不倒改只读RFC/SPEC。

[重启可行性报告](../../../data/reports/2026-12-07-btc5m-restart-feasibility/report.md)与[源码/时序证据](../../../data/reports/2026-12-07-btc5m-restart-feasibility/evidence/source-and-analysis.json)是调查而非生产签收。144.416秒是第二冷读耗时，不是controller已报deadline错误；公共固定块约75秒后状态不可用为独立阻塞，托管近期状态RPC未选定/实测。离线接缝修复不解决RPC资格，不表示账户成立或实盘获准，也不新增独立Activation平台/前置阶段。

以下符号行号以2026-12-07本卡只读源码为基准。真实缺口是`control.run_live:2050–2088`内嵌通用120秒及批准绑定、`launch.launch:462–464`先写activation/轮转guard后才构造controller argv；`parameters:472–487`、`equity.validate_final/bind_controller:251–310,373–385`及原三槽已存在，不能重写为另一套校验器。

#### R25.ST.2 单一纯函数、返回值及错误次序

唯一owner为`tools/predictfun/btc5m_control.py`，在`run_live`附近原地抽取`validate_live_start`。不新增模块、schema、开关或“已验证”bool；精确接口如下（类型中Optional等价于原代码的None联合类型，T3按现有风格书写）：

```python
def validate_live_start(
    args: argparse.Namespace, data: dict[str, Any], *,
    entry_utc: datetime.datetime, entry_boot: float, identity: dict[str, Any],
) -> tuple[datetime.datetime, Optional[dict[str, Any]], datetime.datetime, float]:
    # Return (deadline, frozen_parameters_or_None, effective_start, corrected_boot).
    # Raise the original Refused / live.LiveInvalid; never return partial acceptance.
    ...
```

`args`必须来自原`build_parser().parse_args(argv)`，不是手工Namespace；读取原run/window/authorization/mode/deadline/duration_supplied/有序声明。data是同一strict-JSON公开配置，identity是调用方原`public_identity(..., live=True)`公开输出，不读取其背后的文件。函数不修改args/data/identity，不I/O、不读env/凭据/账户/activation、不取时钟、不启动child/seed、不写证据/guard，也不承担原RPC语法、confirmation、现金或freshness职责。原UTC aware样本与有限boot来自调用方；冻结参数由原`parameters(data)`取得，不允许传“预验证参数”跳过它。

单义算法（同一行内顺序为错误优先级；所有接受均必须走到return）：

1. `deadline=live.timestamp(args.deadline_at)` → `frozen=parameters(data)` → frozen非None时原`duration_supplied / operations_mode`冲突拒`Refused(CONTROLLED_MODE,args,LIVE_CONTEXT)`。`parameters`保留`classify_public_run → validate_final(data)`严格形状/金额路径及原PUBLIC_CONFIG/INTENT拒绝；不能先看单schema字段或loss_policy便豁免。
2. 在parameters成功后，`phase=equity.classify_public_run(data)`；局部`current = phase == FINAL and approval.schema_version == btc5m-manual-restart/3`仅选择后续规则，**不是接受**。有frozen时算`effective_start=deadline−timedelta(seconds=frozen['duration'])`，否则沿entry_utc；boot初值沿entry_boot。非Current有frozen时先保留`abs(entry_utc−effective_start)>120s`拒`CONTROLLED_MODE/args/DEADLINE`，恰120不因本条件拒绝；无controlled_run的None分支不新增120门。
3. 非Current沿原`activation_window_allowed(mode, deadline−effective_start)`→window/authorization的`RUN_ID_PATTERN.fullmatch`→有序声明逐项`live._scalar(value,'hash')`→适用旧`/2` bind；Current沿原ID/声明语法→完整`equity.bind_controller`→同一`activation_window_allowed`，不执行通用120。语法拒绝分别保留`LIVE_CONTEXT/BAD_ARGUMENTS`，window门保留`DEADLINE`。不要复制一份window/ID/hash规则到launcher。
4. 适用`/2`或`/3`的bind参数精确为`run=args.run_id, window=args.risk_window_id, authorization=args.authorization_ref, mode=args.operations_mode, deadline=deadline, entry_utc=entry_utc, entry_boot=entry_boot, identity=identity, declared=list(args.predict_reconciled_order or ())`；原`ValueError/KeyError/TypeError`映射`Refused(RESTART_APPROVAL_DRIFT,config,LIVE_CONTEXT)`。Current须通过此步才可免额外120；`validate_final(data, entry_utc)`由bind执行，不能漏掉now或只做不带now的parameters。底层到期ValueError仍是原`RESTART_APPROVAL_EXPIRED`，不是新的controller公开错误码。
5. return `(deadline, frozen, effective_start, corrected_boot)`；完整Current绑定保证effective_start精确等于A3.started_at，非批准legacy沿原起点/boot。不把launcher输出作跨调用缓存；controller须把自己的返回值用于后续started记录、LiveEventStore及原supervise双时钟。

调用方前提与纯规则错误次序分开：controller的`run`早期CLI/config/confirmation/RPC语法检查留在原入口；`local_signer._check_environment(environment)`与`public_identity(environment, live=True)`仍由`run_live`负责，在调用共享函数前取得identity，其失败可先于纯规则出现，**纯函数不保证环境/身份取得失败时仍先报时间错**。这是I/O前提与纯规则分离，不引入第二套规则，不扩大legacy的时间接受域；环境/身份有效时上述legacy原纯规则次序严格保留。launcher继续用原`candidate_identity()`结果，不为时间预检调用环境/secret读取，也不执行controller。两端混合错误用相同有效调用方前提比较，不能拿环境失败遮掉ST25所需反例。

#### R25.ST.3 两个真实callsite、冻结argv与production写序

**L（launcher写前）**：`launch.launch`保留原preflight/fetch_account、资金/gas/身份/声明/freshness、activation/context校验、旧guard/CAS输入和reserved摘要检查。将原464行`controller_arguments(args, Path(args.config), windows, account)`前移至reserved检查/本地attempt证据之后、462行`write_activation`之前，恰构造一次command。紧接着走原`control.build_parser().parse_args(command)`，原`_Duration:179–184`及`set_defaults(duration_supplied=False):202`自然生效；不抄默认值、不另建Namespace、不为了参数预检调用`control.run`。

```python
command = controller_arguments(args, Path(args.config), windows, account)
controller_args = control.build_parser().parse_args(command)
entry_utc = dt.datetime.now(dt.timezone.utc)
entry_boot = control.boottime()
control.validate_live_start(controller_args, data, entry_utc=entry_utc,
                            entry_boot=entry_boot, identity=identity)
write_activation(activation)
rotate_barrier(existing)
# Existing launch-dispatch evidence and read_secret remain in their order.
facts = controller(command, environment=read_secret())
```

上例压缩了原dispatch证据语句，不允许删掉它。command是后续证据及dispatch的同一列表，检查后不得重建/追加/改windows/config路径或声明顺序；data沿本次preflight读到的同一公开配置。写后文件/身份漂移仍由controller重读/重算与原bind/context/seed拒绝，不能把launcher快照称文件锁定。`launch(..., now=...)`原注入值只供原准备步骤，新调用不得复用它；在最后写前独立采UTC/boot。无新增可注入“跳过检查”回调。

**C（controller终检）**：原`run:2185–2187`以自身`datetime.now(timezone.utc)`、`boottime()`采样并以同一`build_parser().parse_args(argv)`解析真实command；`run→run_live`在原try内完成环境检查/公开identity取得后调用上述同一函数，替换2050–2088原内嵌逻辑，不保留第二份120/bind规则。`entry_utc`仍保留原自身样本，不用launcher时间或第二读finished_at；四项返回替换`deadline/frozen/started_at/started_boot`后续变量，原supervisor收到校正boot，不重新补满运行时长。

L拒绝精确承诺production activation写=0、guard变更=0、controller dispatch=0；允许此前只读准备及本地attempt证据。L通过后仍沿`activate:1750–1765 → rotate:1767–1774 → dispatch:1776–1780`，原锁、读回、完整CAS及最多恰一次controller交接不改。C因TOCTOU到期拒绝：controller dispatch=1、交易child=0；此前activation/guard可能已改，不自动回滚/重试。seed失败：controller dispatch=1且可能已有交易child=1，但零新增RESERVE/签名/POST，不能把seed失败混算成dispatch=0，不清HOLD/LOSS_LATCH。

#### R25.ST.4 时间不变量与非目标

沿原物化点`launch._prepare_startup_equity:1412–1417 → equity.materialize_final:388–424`，首读后UTC向下截断至毫秒冻结T，D=T+d；第二读/准备/交接消耗该期限，禁止重写T/D、final字节或public_config摘要，禁止重取6h/24h。T/D仍精确三位小数与Z；N/E/confirmed_at沿原`equity._time`文法，不扩大或收紧。比较解析后的datetime，不字符串排序、不浮点取整/容差。

严格Current合取`N≤T<E, N≤now<E, T≤now<D, D=T+d, N≤confirmed_at≤now`；supervised `0<d≤21600`，unattended `0<d≤86400`。now=N或T可过时间下界，now=E或D必拒，未来T/未来确认拒绝。原bind返回`entry_boot−(now−T).total_seconds()`，boot非有限、elapsed负或大于entry_boot拒绝；校正boot对应冻结T而非新now。无其它全局启动TTL，尤其不新增300秒年龄上限。

原`local_signer.reconcile_account`300秒调用预算、`_restart_fresh:1280–1313`单槽≤300与earliest/finished/now顺序、`preflight:294–296`900秒freshness及更严native限制继续合取，second_start/首读finished/T的max不改。不改其它120秒尾查、seed、两读/三槽、延后pin、latest读取、缓存/并发或跨进程证据复用。首读K0、独立B、R向下精度、2000bps/20% sticky stop、空仓空挂单、未知义务、签名/授权/gas及原hard-stop均不变；pure-start成功不是整体准入。

#### R25.ST.5 精确T3修改allowlist、身份闭包与G3

**只允许以下5个BOT相对路径；不是要求每个都必须改，表内缺口以外不得扩展。** T2本卡仍仅修改当前Design。T3不得叠加CAP.3/N.6等历史源码/制品清单。

| BOT相对路径 | 真实缺口与允许的最小修改 | 对应验证 |
|---|---|---|
| `tools/predictfun/btc5m_control.py` | 原2050–2088内嵌120/参数/绑定，抽成ST.2唯一纯函数并以C接回；四返回值送原消费者，不改public_identity成员/四selector常量 | ST25-01..04/06/07 |
| `tools/predictfun/btc5m_launch.py` | 原462–464顺序在production写后才构造argv；前移同一command、原parser及L调用，保留原读写/CAS/dispatch | ST25-01..03/05/06 |
| `tools/predictfun/tests/test_btc5m_startup_equity.py` | 现有晚4秒bind正例不是慢第二读；在原三槽合成fixture内增加ST25时钟/拒绝/seed分支及真实新候选身份断言，不重跑全容量矩阵 | 下表ST25-01..03/05..08；修订611–627当前候选HEAD/所核文件，不改历史证据 |
| `tools/predictfun/tests/test_btc5m_launch.py` | 原native_main只有原时钟/存储/child边界；补L新鲜采样、真实argv/command不漂移、写前零副作用与TOCTOU调用计数，不mock共享判定 | ST25-02/03/06及原launcher定向回归 |
| `tools/predictfun/tests/test_btc5m_parameterization.py` | 原参数入口缺legacy恰120/+1ms及无参数对照；补原parser→共享函数/run_live的负控，不改原参数语义/摘要算法 | ST25-04/07 |

`test_btc5m_control.py`本轮**只读定向复用**：`LauncherTest::test_preparation_time_counts_against_deadline`（原通用期限消费补充对照）、`ControlledLiveSupervisorTests::test_deadline_window_cap_is_mode_bound_at_original_dispatch`与`ControlledLiveSupervisorTests::test_partial_opt_in_and_old_mode_new_flags_refuse_before_any_read`仍可证明受影响原边界。其历史fixed-hash对照在`test_actual_live_public_identity_covers_upstream_and_loaded_files:742,809–815`已将control/launch/launch-test/parameterization-test列为changed集合，新增改动没有新的身份成员，不因搜到大量历史SHA便重写2621行测试或旧候选；历史固定manifest/ELF不改判。本轮当前候选精确校验放原startup测试611入口，新ST25-08负控亦在该文件；若真实受影响断言必须在第6路径修改，先STOP交主控，不删除/跳过断言求绿。

真实`control.public_identity:632–670`基础成员已含control/test_control，`LIVE_PATHS:58–120`已含launch/test_launch/test_parameterization；不扩LIVE_PATHS。T3在首处修改前与候选完成后记录ROOT/BOT各真实HEAD、这5路径逐文件SHA及真实identity的完整files/binary摘要；T4核同一候选、输入和命令。`test_startup_equity`不在identity.files，由该候选清单单独绑定，不把它伪报成runtime身份成员。611入口旧HEAD是原候选常量，改为T3实际捕获的**精确新候选常量**，核control/launch及已纳入身份的受影响测试SHA逐个等于实字节；不删除断言、不用任意HEAD通配/任意digest/identity stub替代。历史HEAD/失败保留原报告，任何旧批准不能自动适配新候选。普通ELF路径/SHA/可执行性、四selector负控沿原真实消费者，在scratch副本篡改源码或selector必须拒绝；不得改候选原件作负控。

`btc5m_startup_equity.py`、`local_signer.py`、`btc5m_live_events.py`、Rust reader/seed、四selector与两普通ELF默认只读。未证明Rust输入变化，不构建新ELF、不切pin、不通过新Rust测试逃避Python真实consumer。已有native测试binary与普通release不是同一身份；native场景在scratch有限副本沿原测试接缝绑定其真实SHA，普通候选身份由611入口独立核，不把test binary当生产制品。

G3现状：control2355行、launch1827行；分别负责controller lifecycle与launcher锁内准备/交接，本轮增长仅为去重后的纯判定/一个调用和必要注释。优先删除被抽取的旧块避免净增长；T3交付逐文件行数/diff，control须≤2400、launch须≤2400。launch测试原1795行受控增长，同样≤2400；startup测试633、parameterization198，保持内聚，不借测试增长堆新平台。独立T4审查职责/增长及callsite。

如预计control达2401，**本窄修STOP，不继续叠加或夹入大重构**。后续架构例外的具体边界为`tools/predictfun/btc5m_live_start.py`承接ST.2纯规则，`control`留公共Refused/参数验证适配与run生命周期，`launch`仍经control facade调用，避免新模块反向import control环；迁移顺序为先冻结现有纯规则定向测试→明确无环参数/error注入边界→一次搬迁纯规则并纳入真实identity→重跑同一ST25/legacy/候选篡改闭包。该第6源码/身份成员需要主控另批并续修Design，本卡不授权实施；当前目标明确优先用两文件原地抽取完成。

#### R25.ST.6 ST25最小测试落点（计划，T2未运行）

新增入口命名如下，均在上述既有测试文件内；不要求新测试文件/通用harness。复用`test_r25_original_launcher_native_read_read_seed`现有observe→verify→seed进程协议/原native selector与`native_main`真实parser/files/lock/fake storage边界，局部提取带可选scenario的内部fixture供原测试与新入口调用，旧默认用例不变。只可替换外部存储/secret/transport/时钟和计数哨兵；共享判定可spy但必须转调真实实现，**不得mock掉parameters、validate_final、bind_controller、run_live或新判定**。

| SPEC编号 | 精确测试文件/新增入口及原消费者 | 必要观测与反例 |
|---|---|---|
| ST25-01 | startup测试`test_st25_slow_second_read_original_entry`，沿原三槽helper的Current分支→`launch._main/launch`→真实`controller_arguments/build_parser/control.run/run_live`→原Broker seed | 合成墙钟只在第二原native冷读调用期间推进150秒，不sleep；返回的native输出不伪造/重写，原观测预算检查照常另核。记录调用墙钟增量150、原槽≤300/新鲜度≤900，入口年龄>120；T/D/final原字节与摘要不重写、boot消耗150+真实合成交接差、K0/B/R/20%不变。至少一正例原native seed成功；修复前隔离源码快照由同一输入复现原120拒因，修复后到达seed，不能拿missing helper导入错误当RED |
| ST25-02 | startup测试`test_st25_current_time_edges`与launch测试`test_st25_prewrite_refusal_has_no_production_effects`；真实parser/共享函数/bind，加至少写前原launch路径 | 分别E<D且now=E、D<E且now=D、T>now，避免遮蔽；now=N或T及E/D前合法正控。构造时其余scope/confirmed_at/摘要均合法。时间拒绝在适用最早原门出现，L拒绝activation/guard/dispatch各0，保留本地attempt允许性 |
| ST25-03 | startup测试`test_st25_binding_and_error_precedence`、launch测试`test_st25_exact_controller_argv_prewrite`；同一data/真实parser输出在L及C进入真判定 | mode/duration显式供应/run/window/authorization/deadline/声明顺序，及配置d/loss/public_config摘要/候选身份逐项漂移。至少一项年龄>120并绑定错，观察原PUBLIC_CONFIG/原CLI/语法/RESTART_APPROVAL_DRIFT次序，不被通用120盖住；记录parser默认duration_supplied=False且显式6为True。command检查后字节/顺序不变、恰一次交接，无secret预检调用 |
| ST25-04 | parameterization测试`test_st25_legacy_start_skew_boundaries`；旧/2有效final及原configured入口→真实parser/共享函数/run_live；startup测试`test_st25_strict_phase_never_downgrades` | 分别120与120.001秒，恰120仅过偏差门、后续原门仍需合法，+1ms原DEADLINE；无参数None原行为对照。INTENT/半final/未知/混形沿parameters原拒绝，不按字段存在/loss_policy退legacy |
| ST25-05 | startup测试`test_st25_original_preparation_refusals`；复用原`_restart_fresh/preflight/verify_preparation`与source/identity漂移接缝 | 第二槽现金±1 atom、身份/声明、Q1/来源各漂移，槽300超限、freshness900超限、未来observation各有独立合法正控；记录真实最早错误。准备失败dispatch=0、生产写0，非把原账户读取成功stub当严格通过；不宽跑容量或旧历史矩阵 |
| ST25-06 | launch测试`test_st25_controller_entry_rechecks_after_prewrite`；startup测试`test_st25_native_seed_failure_has_no_new_send`→原`test_n25_current_final_rejections`的seed现金/identity fault | L合法后让C自身时钟到E或D，验证真共享函数两次不同样本，dispatch=1、交易child=0、RESERVE/签名/POST=0；activation/guard允许已变。原seed失败需dispatch=1、可交易child=1，不能安装成功baseline；沿native回执/真实拒因和发送计数证明零新增，保留Unknown/预占/失败证据，不用空日志当零 |
| ST25-07 | startup测试`test_st25_corrected_boot_reaches_original_supervisor`及原`test_r25_mode_duration_and_frozen_deadline`，parameterization边界正反控 | spy转调真实共享函数核L/C独立调用；controller四返回实际传给原supervise，T/D与剩余期限不补满。boot NaN/±inf/elapsed>entry_boot、未来T拒绝，supervised21600/+1与unattended86400/+1分别核。沿原Current-runtime分支的native回执/事件复用K0、独立B/R/2000bps/20% sticky LOSS_LATCH及更早hard-stop，不重写风控 |
| ST25-08 | startup测试`test_r25_actual_public_identity_and_ordinary_binaries`与新增`test_st25_candidate_tamper_refused` | 用真实public_identity和普通双制品SHA/--help，精确HEAD/文件/hash清单；scratch有限副本改control/launch字节或原selector，原identity/批准绑定拒绝，零生产写。不改LIVE_PATHS，不切pin，未绑定startup测试以候选清单核 |

ST25-01的合成时钟在Python调用第二槽期间推进，native回执仍是原消费者产生的字节，不把合成150秒说成实测网络耗时；native事件与Python最终记录须各沿原校验器可读。真实底层观测duration/freshness负控由ST25-05独立构造，不能伪造native“150秒观测已证”。原native子进程若只回read/verify而未完成seed或被skip，不得记ST25-01 PASS。Current-runtime分支可沿现有`current_takeover::n25_entry_native_probe`检查原B/R/latch事件，原Runtime/三槽已验能力只定向复用，不新增Rust故障/源码；若现有native入口不足以证明受影响项，保留缺口STOP，不改Rust越界。

#### R25.ST.7 隔离执行、交接与回退

T3先保存两源码的精确前像到执行者scratch、记录SHA，再最小实现并按上表定向测试；前像仅作离线RED对照，加载其原run_live及依赖于隔离合成fixture，不通过checkout/reset/stash/clean切共享树。先跑不需native的ST25时间/参数/写序用例，再串行跑ST25-01及所需seed/runtime子集、最后ST25-08普通身份；不机械重跑旧全部参数化矩阵。T4对最终同一候选独立执行受影响闭包及反例，不以开发者自测替代。

运行约束来源为本卡和SPEC ST25.D：cwd=BOT；解释器固定ROOT `.venv/bin/python`；`unshare -Urn`隔网，`env -u PYTHONPATH -u PYTHONHOME`，`PYTHONDONTWRITEBYTECODE=1`，TMPDIR/CARGO_TARGET_DIR均为执行者profile scratch绝对目录，`pytest --noconftest -p no:cacheprovider`。示例仅示参数形状，路径由执行者真实目录填入，不读取.env/真实keyring；现有测试路径与上表新增nodeid按需分批选择：

```text
unshare -Urn env -u PYTHONPATH -u PYTHONHOME PYTHONDONTWRITEBYTECODE=1 \
  TMPDIR=<executor-scratch>/tmp CARGO_TARGET_DIR=<executor-scratch>/target \
  <ROOT>/.venv/bin/python -m pytest --noconftest -p no:cacheprovider \
  tools/predictfun/tests/test_btc5m_startup_equity.py -k st25
```

native子集复用已知`R25_NATIVE_TEST_BINARY`的真实可执行路径/SHA和exact selector成功回执；其余身份入口沿原`R25_LIVE_BINARY/R25_RECONCILE_BINARY`提供现有普通制品路径。必需native制品缺失、隔离失败或指定工具拒绝时STOP记录，不回退联网、不skip求绿；普通Python子集不必Rust编译。确有必要补建既有测试制品只能沿原已核命令`--locked --offline`、独立scratch target且无Rust输入改动，不重建普通release/切pin；必要环境不能取得则报缺口，不推定可用。

T3/T4候选清单包含5路径SHA、原身份成员/两普通ELF/四selector、实际HEAD、测试argv/cwd/原生exit/三槽与dispatch/生产写/RESERVE/签名/POST计数、覆盖及未执行项；只保留一份正式验收与必要原始证据，不写任务镜像。合成storage/账户/secret与隔离native测试只支持OFFLINE/SYNTHETIC，不能称live E2E、账户证明或RPC准入。真实账户/生产仍NOT_ESTABLISHED / NOT_AUTHORIZED / HOLD。

回退仅在后续获准实现阶段做上述5路径的最小反向补丁及定向复验，禁止Git破坏性操作、自动回滚production或重试controller；任何已发布activation/guard由原STOP/人工检查处理。T2仅文档静态检查，ST25全部待实现/独立验收，旧失败不改PASS；发现需上游新语义或扩大bot接缝即STOP交主控。完成T2不等于APPROVE实现，主控Design Gate后才能创建T3，本卡不派下游。

<a id="r25-current-declared-capacity"></a>
### R25.CAP Current声明派生容量：已验差量的设计记录（2026-12-06）

#### R25.CAP.1 基线、优先级与数量不变量

本节以下为V1.53容量阶段冻结的设计记录，原待Gate/T3/T4与唯一范围等措辞均指该历史阶段；现已由ST.1所引独立容量验收承接，本轮仅ST.5允许实施，不重开CAP。原容量算法/边界未被本次时间差量改动。本节只承接RFC V1.41 R25.3d与SPEC V1.42 R25.2e.4，**不是重新实现Current，也不是容量/账户/生产PASS**。[原Current验收](../../../data/reports/2026-12-04-btc5m-current-takeover/validation.md)的t_05199ffd/run4429 `PASS_OFFLINE_CURRENT_TAKEOVER`、t_a154b15f/run4431 `PASS_LOCAL_CURRENT_TAKEOVER_LANDING_ONLY`保留；07-008诊断reader线不作Current来源。t_1ad03916/run4445的50声明/40分类仅legacy投影，不是本节正例。开工定位ROOT `27efd65151d76494d92c8e97d8fe1983804f39cf` / BOT `77bffbd073e12c6e0e399952e1a4112f786f43b0`不代替实际dirty字节归属。

下方R25.N的原阶段“待Gate/NOT_IMPLEMENTED”、旧实现清单及N25计划保留历史时点；除本节明确替换的Current数量门外，原schema/三槽/资金/风险/归属约束仍有效。**本次唯一源码/测试范围是CAP.3，不得叠加N.6或其它历史allowlist；唯一新增验收是CAP.4..6，不重跑原Current全矩阵。** RFC/SPEC所写“Design V1.52待T2”为冻结T1交接时点，本V1.53完成该局部承接；不倒改上游只读文件或旧结论。T2自查不代主控Design Gate，T3开工必须先读主控后续Gate结论；存在开放blocker/major/minor即STOP，不自行新建卡。

定义D=`len(validated_S3.declared_orders)`，声明必须完整、格式/去重已核、exact顺序与同attempt绑定；不是从数组重新去重后容忍坏声明，也不是资金净支出D(t)。H是原`HistoryRead.totals`中已证明、去重且非零的token集合。依据原`startup_history.rs::reconcile_account_history`：声明hash匹配→own legs/完整分页→`read_order_execution_observed`与`BoundOrder::validate`→每单一个`ProvenHistoryOrder.token`→按token checked买卖累计/净额→零净额剔除。`fills/history_execution.rs`拒同单own legs不同token/side，`fills.rs::BoundOrder::validate`核maker/signer/hash/token/market/数量，原execution snapshot再核Final；不把其它maker腿或双outcome市场计为第二token。每个H成员至少有一份声明订单，每单至多贡献一token，故`len(H)≤D`。同token多单/单单多fill、未成交Final及净额0只会减少H；卖超/溢出仍拒绝。若实现时出现反例须报告精确源码/输入并STOP，不强套公式或改变归属算法。

Q1的`settled_zero`和`retired_history_claims`各自数值升序、无重复、互不交叠，合计恰覆盖H；**联合合计≤D，不是两个数组各自≤D**。数量不是token成员证明；逐单成交/归属/终态和逐token官方状态/condition/ordered pair/route/链份额仍全部执行。原Strict `startup_settlement.rs::verify_inner`的32不变，禁止全局替换32或增加runtime固定40/50。

#### R25.CAP.2 同一S3的双端接线与原消费者

| 判定点 | 唯一必要修改 / 绑定来源 | 保留的拒绝与提交顺序 |
|---|---|---|
| Rust `ValidatedCurrentTakeover` | 新增`pub(in crate::service::predict_fun::account) fn declared_order_count(&self) -> usize`，仅返回bind时已完整核验的`self.safety["declared_orders"]`数组长度；不接受外部capacity参数、不增加存储字段/公共API | S3格式/唯一性、exact `check_declaration`、身份/时效仍由原bind/check负责；私有opaque不能由任意订单列表替代 |
| Rust `runtime_claims/current_takeover.rs::qualify` | 原`history.len() > 32`唯一替为`history.len() > request.declared_order_count()`，request仍来自原context且已check_identity | 超容量仍原`Refusal::UnknownOccupancy`，不跳逐token核验；await后相同request/cold_required及exact声明再次检查，Q1构造/限长/Final摘要与K0通过后才explained/receipt/stage |
| Python `_validate_current_facts` | 保持现签名的`safety`参数；原`count <= 32`唯一改为`count <= len(safety["declared_orders"])`，count仍累计两数组 | caller先validate_safety及F2/A3绑定，Q1的safety SHA/binding/old target/数组键集/数值顺序/零量/交叠校验照旧；失败原ValueError→原外层拒绝，不catch降legacy |
| OBSERVATION | Rust `RestartObservation::from_frame`→`ReadOnlyRestartReader::observe`→原read_account_snapshot/history/qualify→task-local Q1→`verify_preparation`→`_verify_current_preparation`→facts validator；D来自同F2内S3 | 不从argv临时orders取更大D，不从事实行数反推；原read_only/complete/锚/age也必须过；首槽无批准K比较许可 |
| 唯一final→第二槽 | `materialize_final`先再次verify首槽，完整同S3进入A3.current_takeover_evidence并带Q1 SHA→Rust `for_live/read_for_reconcile`全新冷读→Python FINAL严格validator；D来自该A3的同S3 | 不能另挑更长声明/只复制SHA。exact声明、S3来源读回及A3/Q1 SHA绑定全保留；失败无activation/CAS/controller交接 |
| seed | 同opaque批准进入RunContext及ControlledLiveOptions→原Broker `seed_predict`→新冷history/qualify/facts，再比同A3/Q1与K0 | 不复用首/第二槽热cleared；通过才baseline/commit，opening_claim_cash=0/P0；失败不commit且原新增签名/首次poll/POST=0；不启动真实controller |

S3/F2/A3/Q1版本、闭键集、canonical+LF/hash、原cash/gas/空仓空挂单/有限人工责任/旧窗与新窗身份均不变。300秒、Q1≤32768 / S3≤49152 / F2≤65536 / final≤131072原raw字节和适用读取/分页/响应/更严时间预算全部保持；数量合格不承诺任意规模成功，不截断/清历史/删声明/加分页平台/检查点/换RPC。20%、K0/R/独立B、防重放/真实latch/HOLD不变，无资金或发送算法delta。

#### R25.CAP.3 精确源码/测试allowlist及G3

下表路径**全部相对BOT**；仅T3后续实现授权，不是T2改代码许可。当前行数为本卡只读定位；上界是总行数，不要求用足；新测试不依赖真实账户/旧私密投影。除列明业务3处、4个selector赋值外，其余仅cfg(test)/测试。需要新增范围或超过上界先报主控，不删断言/注释求绿。

| 精确路径 | 当前→上界 | 唯一职责与可改span |
|---|---|---|
| `src/service/predict_fun/account/runtime_claims/current_takeover.rs` | 99→120 | CAP.2数量guard与cfg(test)注册下述同目录tests叶；不改token证明/receipt/stage |
| `src/service/predict_fun/account/manual_restart_1d6a/current_takeover.rs` | 175→190 | 仅上述私有`declared_order_count` accessor，不改bind/schema/资格分流 |
| `tools/predictfun/btc5m_startup_equity.py` | 493→510 | 仅facts联合数量门及直接说明，不改公式/其它schema/来源读回 |
| `src/service/predict_fun/account/runtime_claims/current_takeover/tests.rs`（新） | 0→500 | colocated数量map恶意D+1、原UnknownOccupancy及无receipt/explained/stage的接缝断言，`cap25_`前缀 |
| `src/service/predict_fun/account/manual_restart_1d6a/current_takeover/tests.rs` | 173→185 | 仅注册/导出下述capacity_tests叶，不改N25旧fixture或旧结论 |
| `src/service/predict_fun/account/manual_restart_1d6a/current_takeover/capacity_tests.rs`（新） | 0→1100 | test-only可变D/H的原raw REST/RPC fixture、相同订单多fill/净额及归属反例、绑定/字节边界；复用原SyntheticTransport/冷trader，不复制qualify/对账算法；测试名`cap25_` |
| `src/service/predict_fun/account/manual_restart_1d6a.rs` | 659→665 | 仅现cfg(test) helper re-export增`capacity_fixture`；无业务行为/数据结构修改 |
| `src/bot/runtime/live_control/tests/startup_history/startup_equity/current_takeover.rs` | 541→950 | 原`n25_entry_native_probe`增加capacity case并接上述raw fixture；保持observe/verify/seed真实路径、RPC/REST及副作用计数；只增定向case，不重写原runtime矩阵 |
| `tools/predictfun/tests/test_btc5m_startup_equity.py` | 607→680 | 原`test_r25_original_launcher_native_read_read_seed`最小接capacity route/参数或提取原同等helper供新测试调用；仅`test_r25_actual_public_identity_and_ordinary_binaries`中直接旧HEAD/pin断言同步当前实值，不改其它历史证据 |
| `tools/predictfun/tests/test_btc5m_declared_capacity.py`（新） | 0→1100 | CAP25联合数量/严格schema/资源/原launcher↔native全链/四pin定向回归；复用原prepare helper，`test_cap25_`前缀；缺必需native/release环境必须失败，不静默skip |
| `tools/predictfun/local_signer.py` | 824→830 | 仅顶层`RECONCILE_BINARY`及`RECONCILE_SHA256`两个赋值span，更新CAP.6新reader制品 |
| `tools/predictfun/btc5m_control.py` | 2355→2361 | 仅顶层`LIVE_BINARY`及`LIVE_BINARY_SHA256`两个赋值span，更新CAP.6新main制品；其它字节不变 |

raw容量fixture不扩`startup_history_tests.rs`的固定11组/22单，也不改其归属实现：在新test-only叶生成有声明对应的原order/matches/market及RPC响应，允许包装原transport；`capacity_fixture(declared_count: usize, token_count: usize, class: &str)`为async cfg(test) helper，class只用于`zero/retired/mixed`合成分类，返回`(PredictFunTrader, Arc<controlled::r16_fixture::Facts>, Vec<String>)`，最后一项为完整声明。由现cfg(test)导出供原probe用，非生产API。原probe在原`runtime`分支选择前识别`current-capacity-32/40/41/50`，调用同D=50/mixed fixture，不误落原固定22声明case；原R25_RESPONSE继续回传完整orders。新runtime tests由Current叶本地`#[cfg(test)]`注册；capacity_tests由现request tests用显式`#[path = "capacity_tests.rs"]`注册并重导出helper，不扩其它父模块。原native probe完整selector为`bot::runtime::live_control::startup_history::startup_equity::current_takeover::n25_entry_native_probe`，仍是ignored stdin bridge，不创建新runtime或新公开入口。

G3：三个业务叶及测试叶≤1200；659行父只增测试导出。2355行control属1201–2400受控区，本次只换两个赋值，无功能扩张/职责增长；下一实质扩展前仍需职责/增长/拆分说明及独立Review，本次不得越2400或改LIVE_PATHS。原大文件/算法均零增长。不修改`test_btc5m_control.py`（2621行，混含历史清单与旧pin）；必要当前身份回归已在上述607行叶中覆盖，旧审计原件/断言不批量重写。Rust全lib cfg(test)编译可只读覆盖其它叶，不授权其修改。RFC/SPEC、Cargo.toml/lock/依赖、Strict32、startup_history/fills、launch/guard/config/activation、所有旧ELF/manifest和范围外`skills/infra/design-gate-audit/SKILL.md`dirty均排除；不清理/不归因此链。

#### R25.CAP.4 CAP25原消费者/反例矩阵（计划，非实测结果）

新raw fixture固定同一完整D=50有序声明，用未成交已Final声明补足H=32/40/41；H=50边界每单各一token。测试中的50只是输入，不是runtime常量。选择短但合法的合成token/market/ID以保证完整Q1和final实际预算内；**必须记录四类raw实际字节数、耗时、原请求计数和每槽Q1 SHA**，不得缩字段/裁事实/抬预算。分类分别覆盖全settled_zero、全retired及混合；retired仅经济退休，不造paid或增加I。

| 编号 | 固定最窄测试接缝 / 真实消费者 | 断言与原拒绝归属 |
|---|---|---|
| CAP25-01 | 新`capacity_tests::cap25_` raw fixture→原read/history/qualify；新Python `test_cap25_`消费其真实Q1；同D=50的H=32/40/41/50 | 全合法且资源内四正例不得因32/40拒绝；至少H=41、H=D经原observe→verify_preparation/materialize_final→read2/FINAL→seed。数量D+1只在colocated恶意map / Python facts接缝注入，断言Rust UnknownOccupancy / Python ValueError，无部分成功 |
| CAP25-02 | 同fixture参数化两分类；Python在合法原Q1基础上恶意注入联合D+1（每数组各≤D） | 联合D成功，联合D+1拒绝，重复/跨数组交叠/数值乱序拒绝；数量接缝不是原成员归属全链正例 |
| CAP25-03 | 原raw同token多单/单单多fill，买卖相等/未成交Final/非零净额；卖超/溢出输入经原history聚合 | H只按非零净token计；零净额/未成交不出Q1行，但原逐单调用有计数。净负或溢出为原`HISTORICAL_INVENTORY_CONFLICT` / `HISTORICAL_INVENTORY_OVERFLOW`，不得以gross覆盖；原数值排序及Python乱序拒绝 |
| CAP25-04 | 原raw订单owner/hash/market/token/side/route/condition、未知旧单/未Final/缺页/同单多token；另S3重复/缺项/顺序/替换及Q1零量/重复/交叠 | 数量≤D也必须拒绝。BoundOrder错identity为原`ACCOUNT_MISMATCH/reconcile_order/ORDER_IDENTITY_MISMATCH`；own-leg冲突内层为`ACCOUNT_MISMATCH:LEG_IDENTITY_MISMATCH`，若原execution降为Unproven则外层原`RECONCILIATION_REQUIRED:HISTORY_NOT_CLOSED`，不改错误映射。未知旧单原`RECONCILIATION_REQUIRED:UNEXPLAINED_HISTORY`；市场/token对冲突原`TOKEN_MISMATCH`；声明/shape漂移ApprovalDrift，Q1零inventory原UnknownOccupancy / Python `ValueError(RESTART_APPROVAL_DRIFT)`。逐项按原生层/外包装分列，禁止只assert任意异常 |
| CAP25-05 | 同≤D合法机器事实，分别构造Q1/S3/F2/final原raw上限+1；原reader超时及必要读取预算/不全 | 各原限长消费者拒绝，不用未知键/schema错先失败代超字节。合法小正控后测超字节；Q1限长/绑定原ApprovalDrift，Python原ValueError；其它按原出口。超时复用只读`test_reconcile_failure.py::test_a_timeout_fails_closed_without_leaking`及`::test_the_reader_is_invoked_once_with_the_fixed_contract`，再在新capacity测试接同300秒参数验证一次超时→`LAUNCH_FAILED/reconcile/READ_FAILED`、无final/后续槽；仅替subprocess timeout，不伪装native完整链。必要读取不全经raw分页故障，原PAGE_CAP/FACT_INCOMPLETE等typed拒绝，禁止扩大预算或自建计时器 |
| CAP25-06 | 复用`test_r25_original_launcher_native_read_read_seed`及原ignored probe，新增current-capacity-41/current-capacity-50 route；只替raw transport/clock/合成凭据和fake controller | 两原reconcile槽与seed分别fresh trader/冷scope并真正读/qualify；三槽H/Q1逐项、canonical+LF SHA及K0相等，唯一final、P0/opening_claim_cash0、成功stage/commit。不能mock整个reconcile/qualify/seed或拼成功Q1；假的启动回调只调用原seed probe，不启动真实controller；容量测试无需任何fake交易POST正例 |
| CAP25-07 | 上述同一全链case分别在observe、Python物化前、verify、seed注入声明漂移（缺项/改序/换同长度列表）；容量+1接缝另记层级 | 首槽失败0物化/0次槽；Python final或read2失败0activation/CAS/controller；seed失败0baseline/commit/新签名/首次poll/POST，fake controller已到seed则真实记1。各槽原ApprovalDrift/UnknownOccupancy或Python封装拒绝；数量+1 map/facts层与完整链先归属失败分开。保留K0±1atom/过期/硬停/Strict32和缺proof拒绝的适用旧证据，不重跑无关N25/runtime组合，不将Current错误降为Strict |

**D+1分层。** 在已证明不变量下，不存在“全部订单归属合法且H=D+1”的完整链输入；不得为凑上界反例新增声明、绕过BoundOrder或把资源失败写成容量失败。map/facts数量门注入证明本guard拒超界；完整链额外foreign token/未知旧单证明原归属门更早拒绝，两份结果分别命名/报告覆盖。Python无独立token白名单，由同S3绑定及真实Rust producer原成员证明供给；不能把Python手造foreign行拒绝当原native归属证明。

#### R25.CAP.5 RED/GREEN定向命令与隔离前提

T3先用本人scratch保存**仅必要公开源码/测试的前像**，在隔离副本加入最窄CAP25测试取得首RED；不得回退共享源码、git checkout或借旧real账户投影。Rust固定32的RED应命中原UnknownOccupancy，Python旧32的RED应命中原facts数量检查；setup/编译/资源错不能算容量RED。然后共享树仅CAP.3最小修改→同用例GREEN→必要affected。T4审T3原RED输入/命令/拒绝位置，独立运行最终候选必要GREEN，不重复取RED或全量历史套件。

每个执行者以`ROOT=/home/pascal/workspace/yquant-investment`、`BOT=$ROOT/skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits`、`WORK=<本人scratch>/btc5m-capacity-<本task-id>`设置私有home/tmp；测试target为`$WORK/test-target`，release为**另一个新空**`$WORK/release-target`。以下每行是**单独原生调用的argv尾部**，cwd=正式BOT；不能把测试/构建拼进复杂shell/聚合审计runner。前像RED仅将源码只读挂载源改为本人副本，仍不写共享树；最终GREEN/release只读挂载正式源。cargo统一`--locked --offline`，Python统一ROOT/.venv/bin/python `-B`、清PYTHONPATH/PYTHONHOME、`PYTHONDONTWRITEBYTECODE=1`、禁pytest缓存。

固定bwrap前缀必须含`/usr/bin/bwrap --unshare-net --unshare-pid --die-with-parent --clearenv`，系统动态库只读、`/proc`及`/dev`；正式`BOT/src`、Cargo.toml/lock、既有Cargo bin/registry与Rust toolchain只读；仅本人WORK可写，`HOME=$WORK/home TMPDIR=$WORK/tmp CARGO_TARGET_DIR=<对应target> CARGO_HOME=/home/pascal/.cargo RUSTUP_HOME=/home/pascal/.rustup RUSTUP_TOOLCHAIN=stable PATH=/home/pascal/.cargo/bin:/usr/bin:/bin`，`--chdir "$BOT"`。Python消费者另只读挂载项目venv、必要公开.py/测试/原纸面fixture与public identity清单中的公开源/文档、当次两ELF；真实Git仅HEAD/ref/packed-refs/submodule指针及所需元数据只读以取真实HEAD，不挂config/index/hooks/凭据。**禁止整个ROOT/BOT/home/config目录无差别挂载，禁止真实.env/activation/keyring/socket/DB进入沙箱。** 使用既有隔离先例的最小公开挂载清单，执行前核可达性；隔离/离线依赖失败STOP，不联网安装或换RPC/工具绕过安全拒绝。记录展开后的exact argv/cwd/native exit而非只报告下面模板。

```text
/home/pascal/.cargo/bin/cargo test --locked --offline --target-dir "$WORK/test-target" --lib --no-run --message-format=json
/home/pascal/.cargo/bin/cargo test --locked --offline --target-dir "$WORK/test-target" --lib cap25_ -- --nocapture
"$ROOT/.venv/bin/python" -B -m pytest -q -p no:cacheprovider tools/predictfun/tests/test_btc5m_declared_capacity.py -k 'not selectors'
"$ROOT/.venv/bin/python" -B -m pytest -q -p no:cacheprovider tools/predictfun/tests/test_reconcile_failure.py::test_a_timeout_fails_closed_without_leaking tools/predictfun/tests/test_reconcile_failure.py::test_the_reader_is_invoked_once_with_the_fixed_contract
/home/pascal/.cargo/bin/cargo build --locked --offline --target-dir "$WORK/release-target" --release --bin btc5m_reconcile --bin polymarket-toolkits
"$ROOT/.venv/bin/python" -B -m pytest -q -p no:cacheprovider tools/predictfun/tests/test_btc5m_declared_capacity.py -k selectors
"$ROOT/.venv/bin/python" -B -m pytest -q -p no:cacheprovider tools/predictfun/tests/test_btc5m_startup_equity.py::test_r25_actual_public_identity_and_ordinary_binaries
```

上述新Python叶中只有四selector测试函数名含`selectors`；identity旧测试另一次独立执行，不被`-k selectors`过滤。首条Cargo JSON的`compiler-artifact`中target kind lib、profile.test=true、executable非空才可选为`R25_NATIVE_TEST_BINARY`，不可依赖test executable的通配/最新时间。Python capacity全链测试须使用该binary；原桥自行调用`--ignored --exact bot::runtime::live_control::startup_history::startup_equity::current_takeover::n25_entry_native_probe --nocapture`，由`N25_RUNTIME_CASE`仅选择合成case。release落地后`R25_LIVE_BINARY`/`R25_RECONCILE_BINARY`设为CAP.6新目的地，用真实新selector，不把cfg(test) executable称普通release。

测试filter必须实际命中新例、不得0 tests或全skip；按实际native输出分列计数。CAP25 timeout用例须同时assert调用timeout仍300和失败副作用，不能只静态搜索常量；Q1/S3/F2/final逐项超原raw上限1的用例须先确认原合法shape/hash、再进入对应限长判定，精确记录拒绝层。Strict32/原风险/direct/helper未改输入复用原独立证据，必要直接分流静态核对不冒称新执行。原通用Markdown工具已知fragment路径误报及SPEC durability表头4/数据5列旧问题保留披露，T1的165项仅T1自查；T2定向静态通过不等于全文ALL CLEAN或业务GREEN。

#### R25.CAP.6 双普通release、恰四selector与独立落地验收

顺序冻结：源码/测试GREEN→正式绝对BOT路径下只读源/禁网/clearenv/私有HOME/TMP/本人fresh release-target普通locked+offline构建→核编译期路径及原入口身份→排他复制两个新制品并核源/目标原生SHA→仅四赋值更新→真实消费者正/负控。新目录唯一为ROOT的`data/reports/2026-12-06-btc5m-declared-token-capacity/evidence/artifacts/capacity-v1/`，两个叶名分别`btc5m_reconcile`、`polymarket-toolkits`；若目的已存在/符号链接即STOP，不覆盖、不另起v2目录。SHA只能来自实际构建/文件工具，不预填；`cp --no-clobber`前后核普通文件/可执行/非symlink及源目标相同，不改权限/旧制品/历史manifest。

| selector所在文件 | 唯一赋值目标 | 必需真实消费者 |
|---|---|---|
| `tools/predictfun/local_signer.py` | `RECONCILE_BINARY`→上述新`btc5m_reconcile`绝对路径；`RECONCILE_SHA256`→该文件实际SHA256 | 原`reconcile_account`固定reader前门；路径/SHA分别负控，凭据加载/认证/dispatch均0，原`RECONCILIATION_INPUT`拒绝 |
| `tools/predictfun/btc5m_control.py` | `LIVE_BINARY`→上述新`polymarket-toolkits`绝对路径；`LIVE_BINARY_SHA256`→该文件实际SHA256 | 真实`public_identity({}, live=True)`/当前ROOT与BOT HEAD和公开files SHA；路径/SHA分别负控，原`CONTROLLED_MODE/identity/CANDIDATE_IDENTITY`拒绝 |

reader pin负控保留真实`reconcile_account`入口及真实pin校验，用本人scratch纸面公配/输出目录与合成`YQUANT_PREDICT_FUN_TOKEN`通过原环境前门；仅替REPORT_ROOT到该scratch及将`_read_owned`/child dispatch设置为一经调用即失败的计数sentinel，不真实加载凭据，不mock环境/公配/identity/pin检查。四负控分别进程隔离，确认不是缺env/公配错误提前挡住。保存修前两Python前像；精确定位顶层四Assign字节span，排除它们后其余字节必须相同，不能只用AST等价声称范围合规；不改LIVE_PATHS或identity算法求绿。双ELF各自`--help`应native0及原Usage标记，真实public identity不得stub。核新target产生的两depfile确实指向正式BOT/src/Cargo输入，不把scratch源码编译出来的可运行ELF称可部署；有错诚实标`BUILT_ISOLATED_NOT_DEPLOYABLE`并STOP本地绑定。仅核本次必要源/目标及编译期路径，不重放旧被拒聚合hash审计、不建设新审计平台；原生argv/cwd/native exit有效。

T4独立fresh沙箱读最终候选/两新ELF/真实新selector，复核原RED与最终GREEN绑定、CAP25原消费者和四selector逐项负控；空环境原reader应在真实凭据读取前沿原`ENV_CONFLICT/env/API_SOURCE`拒绝，不调用凭据加载器、不真实读取账户。不启动controller/服务，不认证/签名/交易/撤单/转账/兑付；测试替身仅合成。构建成功/帮助页/身份正控不等于账户资格。T3仅`IMPLEMENTED_PENDING_INDEPENDENT_VALIDATE`，T4只可裁离线容量/本地绑定范围；账户**NOT_ESTABLISHED**、生产**NOT_AUTHORIZED/HOLD**。源码回退、selector恢复、服务/生产动作均不自动执行；失败保留旧制品/四pin前像和HOLD，交主控裁定，不清历史。

本T2只改本Design局部及必要元数据/互引；不产重复报告或data/tasks镜像、不改上游/代码/测试/selector/制品/skill。管理与自查结果仅Kanban；后续必要结果仅本次`data/reports/2026-12-06-btc5m-declared-token-capacity/`，临时本人scratch。所有阶段禁止Git写/index/ref/checkout/reset/stash/clean/restore/commit/push/merge、其它项目尤其yq-yinglong、平台/Hermes/profile/fallback/权限/代理/凭据/调度/生产DB/schema变更；安全拒绝停止被拒动作和依赖分支，不换工具/解释器/执行者重现，必需缺口block。旧拒绝/失败不改判。

<a id="r25-current-terminal-takeover"></a>
### R25.N 本轮当前终态接管：获批收敛后的最小Design（2026-12-04）

#### R25.N.1 结论、范围与历史裁定

**历史run4414结论（原Current，非当前容量阶段）：本轮必需设计open=0，最小Design冻结，等待主控三层/Design Gate；不是实现或账户PASS。** Pascal已批准comment4662的收敛，主控19:26替换活动任务书。取消“seed后迟到旧款自动唯一归属后继续”要求；保留当前事实+有限人工接管，取消旧13付款proof硬前置、不清旧U/真实latch。正常本轮成交/严格claim继续且只计一次；无法解释现金在成功account_read/credit前沿原失败门停止新增、人工核对，不自动恢复/重启、不热改K0/B/R/额度，不擅增撤单/强平/付款。

run4413/comment4661的B-N25-01真实缺口保留：旧cleared经济结果、现金census及本轮closed owner不能独立给迟到旧款赋旧窗身份；新DTO不生产缺失事实。本次只撤销该自动继续能力的必需性，不证明旧producer已具备，不把旧blocked改为业务PASS。R25.N.4专存当时分析，不再是活动实施义务。

不再寻找旧归属producer，不加X通道/第二reader/全历史扫描/现金平台/全局无writer证明。首槽资格不同于final批准；机器当前账户/分页/必要终态/链份额/义务必须完整，有限人工只负责有来源的已知入口与归属责任，不能代Unknown或真实硬停。后续离线Implement仅按N.6，实际生产仍另批。

RFC V1.40 / SPEC V1.41同步本次唯一政策收敛与严格I/O；旧V1.39/V1.40/V1.51及作者/失败保留。SPEC原durability表格5列/表头4列既有缺陷保持披露未修，不宣称全文零缺陷。

#### R25.N.2 已验基线与当次未取得项

ROOT main `cd95fc943ee5d6a4633ed10683757e7cab7903e3`；BOT main `56b44f883a9796f151f305b5e4fbbeff9a2cdcad`，gitlink同源、BOT干净。源码完整路径相对BOT；表内`account/`缩写指`src/service/predict_fun/account/`，`account.rs`同属`src/service/predict_fun/`；`live/`、`live_control.rs`和`live_accounting.rs`同属`src/bot/runtime/`。run4410的direct/helper/四pin独立本地PASS见[validation](../../../data/reports/2026-12-04-btc5m-direct-local-landing/validation.md)，不重做receipt、整数、风险原算法。run4411[只读报告](../../../data/reports/2026-12-04-btc5m-real-cash-readonly/report.md)仅调查终结：完整proof 0、PARTIAL 1、CAPABILITY_BLOCKED 12；当前native挂单/持仓/分页NOT_OBSERVED，余额不是正式K0。其历史RPC方法缺口不能推论当前订单/持仓producer不存在，也不能被HTTP200空batch或fixture掩盖。

run4413写入前历史SHA：RFC V1.38=`12c5c2fcc51bbd2d99ff41abc08eb3fdaa3833da74cf4fee8be9069949c362c6`；SPEC V1.39=`bba1ecaa960d1711d55cd05ea9a1596ae043ed548432466bc0dd92fdfe528570`；Design V1.50=`8da831437b416bdde7c2d9909f77a77d5018945ac204f71d1dea5da5eefd0756`。旧144分支、t_f8fc7e0c/t_de301abf/t_d793c100的SUPERSEDED/DO NOT DISPATCH不动。没有新下游、没有解除旧卡。

#### R25.N.3 当前事实producer盘点：可复用不等于已实读

| 必需事实 | 实际函数/输入及当前成功判据 | 失败与本轮差量分类 |
|---|---|---|
| 账户/路由/现金/Gas | `runtime_claims.rs:762–800 read_runtime_account_observation`并发原四腿；`/account`地址核identity，`chain_read`固定链块，`balances`读USDT/BNB；位置再逐token链核 | 任一读错不产生完整snapshot；既有producer复用，不造余额reader；当前实读准入未成立 |
| 当前挂单全页 | `account.rs:315–362 read_open_orders`，`/orders?status=OPEN&first=100`、after；完整游标终止、order id唯一、原MAX_PAGES | 循环/重复/超页分别原FACT_INCOMPLETE/READ_UNAVAILABLE；空页只有在真实完整读成功时才可用 |
| 当前持仓全页 | `account.rs:366–410 read_positions`，`/positions?first=100`、after，market binding及decimal_to_wei_exact，token唯一 | 页/金额/market错误拒绝；`runtime_claims.rs:804–845`再核链上份额，不用REST空或零值单项核清 |
| 声明覆盖/必要订单终态 | `startup_history.rs::reconcile_account_history`原分页matches/有序声明、原read_order_execution、Final及完整净量；`explain_positions_mode:469–508`对缺失token取official_settlement | 未知hash/未Final/净量矛盾不能人工改成已结束；保持有限原覆盖，不恢复全链回放 |
| 应兑/已消化经济结果 | `startup_history.rs::official_settlement`和`OfficialSettlement::claimed_win`由旧净量Q与官方结果算P；`ClearedToken:90–94`存amount/binding/official | **只是应兑经济结果，不是现金到账producer**。新资格可复用链上token_identity/position_balance核当前义务，但不能由claimed标签推已付或无义务 |
| 未决/在途/占用 | 原当前挂单、必要声明的执行终态、known entrances人工责任核对、真实guard/latch/其他硬停；seed还核本地attempts/holdings/resting及独立positions | 原生只覆盖其账户与声明范围，不证明全局无writer；人工覆盖已知入口责任，不能覆盖机器Unknown/冲突或实际latch |
| stage/commit及历史去重 | `startup_history.rs:273–331 stage_history`仅完整explained快照暂存；`:157–194 commit_history`同scope及同snapshot后提交；`:336–357`保留amount/market与已核旧单经济腿一致性 | 原cleared数据有旧净量/official/订单legs，**没有到账tx/log、已付与待付分流或未来现金腿授权**；新字段不能靠这些值自证 |

上述producer对当前准入有可复用基础。首槽、第二槽、seed仍必须各自真正调用当前事实链；本稿没有把run4411未观察项变成0，也没有把全链能力缺失变成必须补13的门禁。

#### R25.N.4 历史run4413：旧继续运行契约的B-N25-01（整体退役，非活动要求）

以下表及至N.5前的反模型/解阻分析仅保留当时事实与裁定，**不是现在要补的能力或代码清单**。Pascal已撤销其必需性；尤其“应改上游producer”“先定位来源再冻结”“健康旧流继续正例”均只限旧契约，不得执行或复活。

| 接缝 | 现树真实行为 | 不能据此宣称的能力 |
|---|---|---|
| `runtime_claims.rs:285–362 cash_census` | 有限锚区间、至多96块；完整header/parent、batch+single receipt、canonical回查，返回完整现金候选及short标记 | 只能证发生、资源完整性，不能证明款属旧风险窗；且普通健康read不自动调用此证明 |
| `runtime_claims.rs:522–609 observe_cash/prove_cash` | 请求要求CashTarget(condition/token/Q/P)及known fills/claims；未归属owner现金报UNATTRIBUTED_CASH，逐腿守恒、derive及双端余额合取 | 不是“任意外部旧款”分类器；known other必须已有准确FillCashLeg来源，不能拿新余额差构造known other |
| `live/claims.rs:9–89 read_runtime_batch/lag_cash_target` | 正常capture_cash_evidence(None)仅取anchor；R22 target来自本轮run.traded、closed owner、applied_fill_cash与generation | 旧cleared token不是本轮Accepted/Closed owner，不能伪造attempt_id或注入run.traded以借用此路径 |
| `runtime_claims.rs:857–930`及`live/claims.rs:325–405 runtime_payouts` | bound_claims核本轮bound order handle/签名hash/venue id/official/generation；本轮closed_inventory唯一owner、market及已计claim精确匹配 | 不能把旧款塞成本轮claim后只在显示PnL减去；那会进入credit_claim/promote_pending_claim及预算 |
| `startup_settlement/batch_redemption.rs:562–607 cold_redemption_legs` | active cold scope限定；direct/helper的资源/代码/预算均严格；普通runtime不获此能力 | receipt三腿归属并不自动带旧run/window归属。不能直接在runtime开启cold scope来冒充原能力或复用旧13成功facts |
| `live/claims.rs:448–466 check_account_delta_with_claims` | 原positions内claim移除、严格cash=K0−D+I，不包含X；missing held token的claim会continue而非产生外部收入 | 只改该等式加X会丢失来源和资源冲突检测；把旧token插baseline又会伪造seed持仓 |
| `live.rs:1015–1078 check_runtime_account` | version/closed fence→完整等式→record_account_read→本轮credit；错误清account_read并沿原RECONCILIATION_REQUIRED/读降级出口 | 应改行为的位置确在此及上游producer，不是报告层；没有先得到可信分类，不能先commit或记录成功receipt |

具体反模型：取同样的旧ClearedToken(Q/official)、同样本轮交易delta和同样当前现金增量a。情形A是真正旧窗延迟付款，情形B是新的外部转账或与本轮claim共享/错误归属的现金资源。只比较当前余额、旧应兑P=a或时间邻接，两种情形都可能满足数值等式；现有cleared结构没有区分两者的付款资源。即使census列出了tx/log，也仍要由独立的旧归属关系判定A。原prove_cash可拒绝B，却没有“无本轮owner时从cleared自动得旧付款身份”的入口。尚未给出符合准入条件、可由原生产路径得到这层关系的健康A正例；不得用合成快照直接塞`old=true`来造它。

旧`EconomicLeg.transaction`保存的是已核订单成交来源，不是未来旧款付款腿；已定位13张历史receipt也不能授权seed后新出现的另一条现金腿。已确认的direct/helper合约burn与付款在同一交易内，不能拿seed时已在K0的那条旧付款资源再记X。现有严格receipt/prove_cash若能与有限旧claim来源合取，应优先复用，不需另设批准；但本稿尚无符合当前准入条件、又确能由这些原生产路径得到的seed后旧流正例。不能只把旧目标标为“已清”却又用同一份额未来赎回来造正例。

这不是证明世界上不存在任何可实现方案，也不是声称必需新endpoint；是**本卡授权范围内还不能证明可执行最小闭包**。需要先定位可复用的旧归属权威来源，证明其与原receipt能力的合取确能构成合法正例，再冻结字段/测试/allowlist。只有确需新增外部能力或资金归属信任根时才转主控授权；窄分支内的必要代码差量本身不另增政策门禁。不能以扩大active scope或给新DTO添一个人工归属bool取代来源证明。

#### R25.N.5 严格版本、三槽资格与原发送门（活动冻结）

| 阶段 | 来源→载体→核验→拒绝 | stage/commit及边界 |
|---|---|---|
| 首槽 | 原安全来源逐文件读回→S3/F2→RestartObservation opaque→read_scope Startup与原四腿/必要历史/官方结果/固定块链份额→新CurrentTerminal资格Q1。形状/来源/身份错DRIFT，过期EXPIRED，机器不全/未知/义务未清沿原typed拒绝；首槽没K0比较许可 | 原begin_startup_history实例scope；资格完整后才stage_history。ReadOnlyRestartReader::observe捕获当次Q1构成OBSERVATION回执，输出K0；无final/交易许可，无13 paid proof；无资格不stage、不物化 |
| 唯一final | 原Python verify_preparation核完整Q1与F2绑定→首读collateral一次得K0→整数R及同B/mode/time→A3→原attempt-reserved.json/verified_evidence摘要。S3来源/旧guard/activation/candidate物化前和read2后读回 | 原record只将settlement_set_sha256/settlement_facts_sha256替为safety_facts_sha256/current_takeover_facts_sha256（safety已有不重复键），保存完整首读SHA；一个final，非新manifest。public_config_sha256排批准对象不含LF；证据SHA含LF |
| 第二槽 | 同A3→RestartApproval::read_for_reconcile→全新原context/account四腿+必要历史/官方/链份额→同CurrentTerminal资格，bind现金==K0、Q1摘要==A3；Python核FINAL完整回执及原账户业务内容 | 各次链块/时间不同允许，不复制首读，不因摘要相同跳事实。失败0activation/CAS/controller；stage只属本次reader，不能偷用首槽热cleared；原preflight年龄/期限不延长 |
| seed | main读取同raw一次parse的RestartApproval clone同时入RunContext.restart_approval、ControlledLiveOptions.restart_approval→原Broker options→begin_startup_history→全新read/account/history/CurrentTerminal资格及A3期望Q1→seed_cash精确K0 | 原本地holdings/resting/attempts/身份/Gas/B/risk核验全部保留；完整qualification在stage前，seed成功才baseline/record与commit_history。baseline=K0、opening_claim_cash=0、P0；失败0新POST，controller已到此须如实记1，不谎称0controller |
| runtime/门 | closed Some不进入新cold资格；原read_runtime_batch/resolve_batch、applied_deltas/runtime_payouts→check_account_delta_with_claims→generation fence→原commit。正常成交与严格本轮claim改变现金但等式成立，应继续 | 不增加X来源/记账。无法解释现金作废account_read并原硬停，阻RESERVE/签名/许可首次poll/POST；保留Unknown/预占/tombstone/晚fill。账差不自动恢复，不添加撤单/强平/付款动作 |

冻结不变量：q=10^12atoms，R=q*floor(K0*bps/(10000*q))，checked整数/floor0/overflow/镜像漂移拒绝；bps=2000；B独立默认66872000000000000002atoms，不取min(R,B或20USDT)，不继承旧U。启动前旧款只在K0；首读后到seed前现金±1atom拒绝。运行有效账`cash_account=K0−D+I`，P=I−D+V=E−K0；无法解释现金读失败，不猜收益/扩额度，不增X。P≤−R等号sticky停，反弹不解锁。supervised 1..21600秒、unattended 1..86400秒、原双时钟/有效期/防重放/一次交接/硬停不变。首读→唯一final→独立read2→preflight/activation读回/guard CAS→至多一次controller→seed→门，不加第三reconcile。

#### R25.N.6 原Current历史Implement allowlist、真实判定点与G3（本容量阶段不执行）

以下是**后续离线Implement候选**唯一源码/测试范围，不是本卡代码授权；须先经主控Gate。路径相对BOT，`account/`缩写如N.2。每行“当前→上界”为总行数，不是要求用足；新叶不改外部API、不加依赖。一个串行实现卡即可，禁止多卡同时写这些接缝。直接/helper/receipt/四pin、公配/guard/activation、网络授权和真实账户仍不在此允许范围。

| 精确路径 | 当前→上界；决定表达式/现缺口→必要delta | 消费者验收 |
|---|---|---|
| `tools/predictfun/btc5m_startup_equity.py` | 392→950；SAFETY_KEYS/NEW_KEYS、validate_safety/validate_final/bind_observation/verify_preparation/materialize_final/bind_controller仍硬绑/2 proof→按S3/F2/A3/Q1封闭分流；旧键集/算法留原分支，来源读回/record/金额/身份同原语义 | Python原prepare的两槽、唯一final、控制器绑定；N25-01/03/07 |
| `tools/predictfun/btc5m_launch.py` | 1824→1884；preflight中schema==manual-restart/2的FINAL核验、_read_startup_safety/_prepare_startup_equity/_restart_fresh需识别新严格形状→仅同步版本/字段及原source/attempt-record读回，所有/3必经verify_preparation/validate_final，不可被if跳过 | 两槽独立/过期/篡改拒绝；N25-01/03 |
| `tools/predictfun/btc5m_control.py` | 2353→2373；_main约2078行schema==manual-restart/2才bind_controller→/3同样强制bind_controller，绝不当legacy；无controller/环境/锁/启动重构 | 同mode/deadline/started/B/R/身份到原child；N25-01/03 |
| `src/config/run_parameters.rs` | 408→438；public_run_phase及check_percent_parameters约93/169行仅认/2→白名单/2、/3为final，但具体混形交原strict parser及新叶拒绝；INTENT精确5键不变 | 原native入口不把/3降legacy；N25-01/03 |
| `account/manual_restart_1d6a.rs` | 646→696；parse共用ApprovalWire+flatten risk、check_window/startup_settlements/bind→parse_basis选择封闭资格、保留原共同身份/声明/时间/K0/B/R；加current_takeover只返回新opaque请求，startup_settlements只返回旧严格请求 | 同一RestartApproval实例clone到两个既有通道；N25-01/03/07 |
| `account/manual_restart_1d6a/percent.rs` | 118→168；StartupEquity.settlements固定旧类型及parse_basis精确旧risk集→改为封闭Qualification，Strict(ValidatedStartupSettlements)或Current(ValidatedCurrentTakeover)，risk的共同金额/时限字段与原allowance/check_budget/check/check_structure均复用 | 不新增RiskBasis分支而遗漏原风险检查；N25-01/06/07 |
| 新`account/manual_restart_1d6a/current_takeover.rs` | 0→550；仅私有叶：S3/A3精确键与类型/声明/来源描述/主体/scope/时效核验、ValidatedCurrentTakeover及Qualification/Phase::Observation或Final(expected_Q1_sha)；canonical/Q1结构验证/哈希复用现有函数 | 原safety/frame/final同源；未知键/混形/旧proof字段拒绝，无paid构造；N25-03 |
| `account/manual_restart_1d6a/observation.rs` | 164→244；RestartObservation.request改封闭Qualification，from_frame按frame/1+safety/2或frame/2+safety/3匹配，错配拒绝；settlements改Option旧分支；observe/read_for_reconcile按资格捕获对应当次回执，不再以startup_settlements().is_none()单独拒新形状 | 首槽opaque、FINAL true与OBSERVATION false、Q1每读独立；N25-01/02/03 |
| `account/startup_history.rs` | 853→883；explain_positions_mode约497–502旧cold_proof_required及claimed_cash_matches决定explained→Startup且新冷资格required时必须先false，仍产有限history/official经济材料；新叶完整核验后才置资格成功，禁止以余额==自身/人工true提前通过 | 新冷首读非空历史也可行；普通Startup/Runtime及旧strict不变；N25-01/02/07 |
| `account/runtime_claims.rs` | 1156→1196；约934–936 closed.is_none()只调旧qualify_cold_read→显式有新请求且原startup_scope未commit则调新叶，否则严格旧路径；新叶接gas与当次chain/history/explanation/positions/orders；stage_history约964仍在资格通过后 | 三槽都取得Q1；closed Some始终原claim路径；N25-01/02/04/05 |
| 新`account/runtime_claims/current_takeover.rs` | 0→600；原ChainRead当前块、token_identity/position_balance、history.official→verify_current_terminal/qualify/capture_receipt；context请求/声明/有效期前后复查、完整Q1及expected摘要相等后才置explained及当次task-local回执 | 不借热cleared/13付款proof、非空历史合法例；N25-01/02/03 |
| `account/runtime_claims/startup_settlement.rs` | 606→618；仅context_request约543–546将新Observation的Option accessor用and_then，只取Strict；cold_proof_required/verify_inner/prove_cash与预算本体不改，不给Current伪造Validated | 新分支不触旧proof，旧/2仍完整拒缺proof；N25-07 |
| `tools/predictfun/tests/test_btc5m_startup_equity.py` | 366→650；保留旧断言，仅注册新N25参数/同原_main两槽桥、exact raw/probe/clock；不得whole-native成功mock | 下表所有跨语言联通与拒绝阶段计数 |
| `src/config/run_parameters/tests.rs` | 125→165；/3 final及/2兼容、混形/未知/精度拒绝 | N25-03/06/07 |
| `account/manual_restart_1d6a/tests.rs` | 476→536；现有parse/bind/check_window/声明构造不改含义，补/3及混形拒绝；新fixture注册 | N25-03/07 |
| 新`account/manual_restart_1d6a/current_takeover/tests.rs` | 0→500；新严格parse/资格构造覆盖S3/F2/A3/Q1字段边界 | N25-02/03 |
| `src/bot/runtime/live_control/tests/startup_history/startup_equity.rs` | 227→247；保留r25_entry_native_probe/旧case，只注册新叶probe调用，无全函数替换 | 原lib-test bridge与新probe可并存 |
| 新`src/bot/runtime/live_control/tests/startup_history/startup_equity/current_takeover.rs` | 0→1000；原probe内使用真实Reader/Trader/Broker/seed/account/claim/risk/send消费者，沿原SyntheticTransport注raw及clock/fake signer，提供参数化n25_current_takeover_probe | 下表N25；真实函数不是重新实现的模型 |

**明确零delta接缝及理由：** `local_signer.py`731行的reconcile_account只验证opaque Python类型/原5键意图、限长stdin传frame，未硬编码frame版本，保持0增行；`src/bin/btc5m_reconcile.rs`1113行原from_frame/read_for_reconcile与project投影不另造新wire，回执来自原preparation Value；`src/main.rs`432行已把同RestartApproval给RunContext及ControlledLiveOptions，继续clone同opaque；`src/service/venue.rs`1098行的AccountSnapshot不加字段；`account.rs`2532行的RunContext也不加字段，新资格走原restart_observation/approval。`live.rs`2764行、`live/claims.rs`469行、`live_control.rs`2018行、`live_accounting.rs`1486行原seed/守恒/风险/失败门0业务delta，准确消费见N.8。不扩宽旧14接缝为修改许可；若实现发现必需判定点未覆盖，退回最小文档修订而非私改。

**cfg(test)/字面构造闭包：** 不扩公共RunContext/ControlledLiveOptions/AccountSnapshot/RestartApproval的字段；故account.rs 1287/1332/1913/2111/2121、main237、btc5m_reconcile603的RunContext字面量及order_executor507、venue295、account2196/2212/2236、runtime_claims939、btc5m_reconcile712、live2653、live_control/tests404等AccountSnapshot字面量均无新增字段机械初始化。唯一现存结构改型为私有RiskBasis::StartupEquity和RestartObservation.request：现树构造分别percent::parse_basis一处及observation::from_frame一处，均已列；旧startup_settlement::context_request为唯一跨叶settlements accessor使用，已列。新私有类型只由两个current_takeover叶构造，测试只经strict parser/probe取得，不造成功opaque字面量。测试模块整体编译仍必需，selector不能代编译；未列文件不因cfg(test)臆增许可。

**G3职责/增长/触发：** launcher1824/control2353只扩版本分流/原绑定，分别上界1884/2373，职责仍单一原入口；超过上界或需新业务算法时先移入已列startup_equity私有函数并重核Design，不堆到2401。runtime_claims1156仅注册/调度，≤1196；新资格算法全留原模块私有叶，任一叶含测试超1200前先拆职责。account.rs2532与live.rs2764属2401–3599架构例外：本次不实质扩展，已有账户HTTP/slot、seed/runtime资金提交仍原位，不做无关迁移；必要新模块先落两个私有current_takeover叶，再接Startup历史判定/dispatcher，再接Python原入口，最后联通probe。若不得不向该两父文件增加行为，触发重新Principal设计及拆分顺序，不能援本稿叠加。live_control2018/live_accounting1486仅复用、0增长；不存在≥3600文件新增扩张许可。所有受控/例外接缝由后续独立yquantreviewer核职责、实际行数与定向测试，不自签豁免。

#### R25.N.7 精确wire、原生资格算法与两端映射

权威逐字schema为SPEC V1.42 R25.2e.2（O/N/S3/F2/A3/Q1及OBSERVATION/FINAL完整闭键集），Current数量由R25.2e.4及本Design CAP.2替换旧32，其余逐字契约保持；本节直接引用而不复制第二套字段。Python常量/validator与Rust严格键集必须对同raw进行正反例比对：safety=`btc5m-restart-safety-facts/3`、frame kind=`btc5m-startup-observation/2`、final=`btc5m-manual-restart/3`、facts=`btc5m-current-takeover-facts/1`。原strict /2+/1+/2留原完整proof，不optional化、不删其原拒绝。A3的risk flatten集合仅把旧两proof字段替为current_takeover_evidence/current_takeover_facts_sha256；共同ApprovalWire与percent风控字段不损失。F2的5键不变但安全版本同配；未知/错配/混形/重复键先拒绝，不catch降级。S3人工主体/确认时间/scope/source_evidence与Q1机器事实分源；source文件仍由原Python受控目录逐字校SHA/owner/symlink/≤16项及1MiB单件、4MiB合计，Rust不另建文件reader，负责语法/绑定/时效与机器反证。总300秒/单读及原分页/age门均不增加。

`ValidatedCurrentTakeover`只含规范S3、O/N绑定、安全SHA、声明、Observation/Final(expected摘要)；不含热余额/13付款/人工机器资格。`Qualification::{Strict,Current}`作为原opaque内部封闭sum type，两个variant不会互换；同final实例穿Python final→native parse→main的两既有字段→Broker。K0=cash_atoms、R=remaining_loss_atoms、B=budget_atoms/RunParameters.budget、n=max_loss_bps、模式/时长/started/deadline沿原percent校验/Controller绑定/check_window同值。Q1为当次机器结果，不从S3填current facts。

原Current资格只在原Startup未commit scope执行，下列为保留算法（仅数量按CAP.2修订）；原Current已落地基线见CAP.1，不重新列为待实现：

```text
context_request := exact current opaque from observation XOR final approval
required := original startup_proof_required(N.run_id, N.risk_window_id)
if no current request: use unchanged strict branch; never fall back on current error
if current && required:
    check context/declaration/account/deployment/asset/validity; keep original Startup scope
    read original account/cash/gas/orders/positions + complete bounded necessary history
    history: original declared owner/order final/reconcile_economic_order, fee/net and checked totals
    observed must have no live positions/open orders; every residual history token has official terminal result
    D := len(the same validated and exact-bound S3.declared_orders)
    for each nonzero history token, sorted numerically, total_count<=D:
        original official_settlement + market_for_token; exact market/condition/yes/no/owner/route
        original ChainRead.token_identity and position_balance at this slot's fixed canonical block
        refuse unresolved, nonstandard route, unknown inventory, current unclaimed/owed/inflight obligation
        zero payout: chain amount is 0 or exact net quantity, no positive value/obligation
        positive payout: chain inventory is 0; official.claimed_win yields exact economic net amount
        S3 finite sourced responsibility confirms terminal known obligations, not receipt/paid/global writer proof
        output terminal economic rows to Q1; no call to 13-payment verifier or past cash census
    Q1 := exact bound safety SHA + current collateral/gas/empty live state + terminal rows
    canonical+LF size<=32768; compare expected Q1 SHA for Final, plus collateral==approved K0
    recheck identical context, declaration, scope still required and original validity after awaits
    only now explanation.explained=true; publish task-local Q1 receipt; original stage_history
    read2/observe consume their own receipt; seed original checks then record baseline/commit_history
else: original committed history and ordinary runtime semantics; do not re-qualify/read old payment history
```

官方结果+零链份额本身**不证明到账**；这里资格是T1已批准“机器当前终态+有来源有限人工接管”的合取，正历史仅经济退休、不叫paid。没有人工有效确认、真实当前义务/未知/反证则拒绝；不会由`retired`标签自动消除债务。每槽独立原四腿、分页、必要订单及每token当前官方/链份额，Q1排除可变块/时间但回执外层原锚/complete/read_only/age必须通过；首槽与read2/seed只比较Q1 SHA不能替读取。零历史也需全部当前机器门，不可凭空造完整空batch。

新资格失败类型沿原Refusal::{ApprovalDrift,ApprovalExpired,UnknownOccupancy,OpeningCash}及原RECONCILIATION_REQUIRED/READ_UNAVAILABLE typed出口；来源/形状/身份/摘要漂移=DRIFT，缺批准=REQUIRED，实际过期=EXPIRED，未知资金/安全bool冲突=OCCUPANCY_UNKNOWN，K差=CASH_BUDGET_MISMATCH；不造自由stop词。文件读取失败沿原Python EXIT/BAD_ARGUMENTS包装，不把它降为资格通过。成功后的原stage_history只暂存有限经济终态；原commit_history才移到cleared，既有cleared后续避免把启动前历史claim重credit。

#### R25.N.8 运行期原等式及失败门（无新资金通道）

已核真实顺序：`live.rs::check_runtime_account:1015–1078`经原snapshot完整性/现金核对，`:1039–1041`先`claims::check_account_delta_with_claims`；成功才`:1044–1054`在原version/closed generation fence提交成功account_read及credit_claim。`live/claims.rs:325–468 runtime_payouts/check_account_delta_with_claims`只接受本轮closed owner/执行generation/官方claim及资源去重，原baseline K0−D+I、逐token/fee核对不改；混有合法claim+额外旧款则账差，不先credit合法部分。由原异常分支`:1072–1077`清account_read并stop，typed `RECONCILIATION_REQUIRED:ACCOUNT_LEDGER_MISMATCH`；race仍`RECONCILIATION_REQUIRED:ACCOUNT_READ_RACE`，不是READ_UNAVAILABLE的可恢复瞬态。

原`live_control.rs::check_locked:621–715`在State锁内要求account_read、刷新风险、检查halt/stop/deadline/latch；RESERVE和签名/发送前许可均消费此状态。`with_send_permit:1070–1140`锁内复核receipt/generation/预算/风险直到首次poll，故失败后的新许可/新POST=0；已发/Unknown不倒改，原预占/tombstone/晚fill仍保留。`credit_claim/promote_pending_claim:1414–1477`的正常本轮claim幂等与CASH_PENDING→Ready恢复只限原合法claim，不成为账差自动恢复口；`project_window/refresh_live_risk`继续P=I−D+V、P≤−R sticky。本轮正常成交/合法claim核对成功仍可继续，不是任何现金变化都停。没有新X、旧款归属、账差配平或只报告层扣收益的实现工作。

#### R25.N.9 原N25历史定向验收与执行顺序（原阶段NOT_RUN，不是本容量重测清单）

| SPEC编号 | 冻结test/probe及真实消费者 | 精确可证伪预期 |
|---|---|---|
| N25-01 | Python `test_n25_current_takeover_prepare_native`调用原_main/prepare_account→原local_signer.reconcile_account固定槽；子进程走原lib-test `n25_current_takeover_probe`的真实RestartObservation/Reader、parse final/read_for_reconcile、Broker::seed_predict与原send门 | 非空旧终态/无13付款proof+合法S3，首读/独立read2/seed各独立raw请求；Q1与K0相等、baseline K0/opening_claim_cash0/P0，唯一final、恰一次fake controller与一次fake POST。原普通ELF/四pin不是这个测试产物，实读不是fixture |
| N25-02 | `n25_current_takeover_probe`参数化machine_unknown/pagination/latch/terminal_owner/inflight/redeemable；三个槽逐项命中原失败位置 | 首槽失败无final/read2；read2失败0activation/CAS/controller；seed失败已controller=1但0新POST。零余额/REST空/自填人工true不能救Unknown/正库存/义务未清 |
| N25-03 | Python `test_n25_current_takeover_rejections`+原生严格parse/Reader参数化±1atom、source/subject/scope/时间/Unknown键/重复键/混形/身份/声明/过期/重放/K0/B/R/mode/期限/镜像/race | 相应原closed出口精确断言；read2/seed每项独立变更事实拒绝，即使伪保留旧Q1 SHA也失败；无重采K0/续期/第三reconcile或legacy。原false INTENT/observe不能当final |
| N25-04 | `n25_current_takeover_probe`参数化normal_fill/normal_claim/duplicate_claim/late_old/normal_claim_plus_late_old，经过原runtime_batch→account/claims→风险/原send | 合法fill/严格claim只计一次/重复幂等、account_read有效且后续许可可达；额外现金±1atom/迟到旧款（含与合法claim同读）在成功read/credit前整次失败、0新增POST，P/B/R/预算/剩余空间不增、不解锁、不自动重启 |
| N25-05 | 同probe的account_race/claim_resource_conflict/observed_offsetting_conflict，在原version/closed generation及许可首次poll前注入 | 拒绝后account_read失效、新RESERVE/签名/首次poll/POST各0；无成功credit或部分提交，不丢Unknown/预占/tombstone/晚fill。相抵只测原census已能观察的反证，不新增全局不可观测writer侦测 |
| N25-06 | 同probe经project_window/refresh_live_risk/check_locked，配现有整数/等号sticky/mode/deadline测试证据 | 只补/3到实际风险门的连通；P恰−R锁定、后续合法反弹不解锁，非法现金不扩大损失空间；不第三遍重测未变风险算法 |
| N25-07 | 原/2 proof入口缺证仍拒绝、新/3错误不能回退；direct/helper/四pin及R16/R22适用旧证据引用run4410 | 旧三冷13proof启动硬断言本轮NOT_APPLICABLE，证明器严格拒绝本身仍有效；不修改HEAD/fixture去冒充旧候选，不重追archive/全矩阵 |

后续Implement先schema单元RED→GREEN，再当前资格原生RED→GREEN，再上述Python↔native全链联通；`cargo test --lib --no-run`覆盖受影响cfg(test)编译，随后仅本表selectors和必要旧分流回归，Python仅本文件受影响测试。真实原消费者中唯一替身是已有raw SyntheticTransport/clock/fake signer/controller，不得替换whole-native函数直接返回成功；准确断言账户请求/资格产生/回执/credit/发送计数及typed出口。使用既有offline/locked隔离执行约束，具体候选构建/四pin落地由主控Implement任务授权，不在本卡运行。独立yquantreviewer在最终候选复核新例与适用旧证据，不第三轮全测。主控Gate先核三层/本allowlist/G3；本卡不建下游，完成状态不等于账户或实盘GO。

本卡仅文档/公开源码读取与增量静态检查，无构建/pytest/cargo/账户/认证/发布/启动/交易，无源码/测试/ELF/四pin/公配/guard/activation/DB/调度/服务改动、无新下游。新接管NOT_IMPLEMENTED，账户NOT_ESTABLISHED，生产NOT_AUTHORIZED/HOLD；真实机器facts/S3签认仍未取得，不能用文档open=0改判。

**历史区边界：** 下列R25.D/C/B及R25.1–9保留原设计/实验/裁定来源。D/C的实现待办已由run4410本地落地取代；旧R25.1–9完整付款三冷准入/旧proof批准绑定已由T1 R25.2e取代，不是本轮任务、schema或allowlist。旧FAIL/BLOCK/当时open=0各限当时对象，均不转化为本轮T2通过。

<a id="r25-direct-ctf"></a>
### R25.D 历史direct CTF设计：原生RED后的实施闭包（已由run4410本地落地）

#### R25.D.1 基线、实证与有限取代

本节依RFC V1.37 R25.3b / SPEC V1.38 R25.2d；Pascal只批准最小离线候选修复/独立验收，不批准生产动作。ROOT main `89e0fd93ce2039a1a0c6072fda4df09787b17fc4`、BOT main `18c8bcaaa8ae208f7e811e7344a62e36ed529171`已核；helper批量归属、原7 native/落地/四pin PASS继承，不恢复B-01/U路线。父run4405全13定位齐；新5 helper待回归，唯一新增源码缺口是4694431标准direct。R25.C保留helper语义和历史证据，C.4及更早宽allowlist不授权本轮重做。

**先RED，后设计。** [native-command.json](../../../data/reports/2026-12-04-btc5m-direct-ctf/evidence/design-4406/native-command.json) / [native-output.log](../../../data/reports/2026-12-04-btc5m-direct-ctf/evidence/design-4406/native-output.log) / [input-manifest.json](../../../data/reports/2026-12-04-btc5m-direct-ctf/evidence/design-4406/input-manifest.json)实存。当前正式runtime_claims SHA `c5e042e66856c071b1c5080f7cef2084b60fc63fe1fba315ab3d4f4b8c74e42c`，原函数611–668及ABI/parser/types逐字抽取到本人scratch，完整http-029/result及真实http-030块头/完整tx列表，没有删logs/造余额；仅parser的active查询为明确scaffold。禁网bwrap、clearenv、private HOME/TMP、独立target、原Cargo.toml/lock，cargo test locked/offline真实exit101，0passed/1failed：`Ok(None) != Ok(Some((349,1)))`。异步cold wrapper及full prove_cash未跑；正式batch_redemption427–437无helper回此原函数为静态事实，不能把函数级实验冒充全crate或真实完整现金证明。D2必须在实际crate以同一完整反例取得旧分支RED→候选GREEN，并单点回退新direct分支在独立target再RED，不复用绿artifact。

**语义独立核验。** 本地`contract-semantics/26-sourcify-ctf.html`实为JSON，SHA `1fe65a7b3f537ac7b29b8e7c6ad09c38586dcd69ab03fb4e1e9f911c3ccb71f9`；本轮亲审[CTF276–322](../../../data/reports/2026-12-04-btc5m-direct-ctf/evidence/design-4406/ctf-redeem-source.txt)：由condition/indexSet派生position，烧`msg.sender`全部该余额，正totalPayout时USDT直接付`msg.sender`，随后emit R。Sourcify非proxy/exact_match、metadata源hash及重编译runtime逐字相同，并核run4405六个历史块CTF code；[input-audit.json](../../../data/reports/2026-12-04-btc5m-direct-ctf/evidence/design-4406/input-audit.json)保留68项离线检查和源SHA，不是Rust GREEN/本机solc/完整cash proof。固定CTF部署及SHA沿原值，不把EntryPoint外层to当redeemer/付款来源，不对钱包/账户抽象平台作安全审计承诺。

#### R25.D.2 生产算法只落既有batch叶，不改共享证明器

仍由原`verify_startup_settlements→verify_inner→prove_cash`在active未commit冷scope调用现有`cold_redemption_legs`一次/receipt、联合全部bindings。仅在`startup_settlement/batch_redemption.rs`增加私有`direct_involved`与`parse_direct`及该入口的有限分流/code地址列表；不新增生产模块、reader、DTO、公共开关或复制prove_cash。普通runtime/R16/R22及原`redemption_leg`逐字不变。错误沿原`CashProofError::{Conflict,Unavailable,Read}`/`REDEMPTION_BINDING`、原ABI/预算出口传播，不加stop词汇。

1. **先分流不降级。** 现有helper `involved`判断和helper解析保持。无helper涉及时，仅当完整receipt有固定CTF的owner R、固定CTF的owner→ZERO Single，或固定USDT的CTF→owner Transfer之一，选择新direct；用完整signature及indexed地址判定，ABI畸形须严格拒绝，不能靠decode失败变为“不相关”。有direct迹象后code/解析错误直接传播，不catch后回退原函数；无direct迹象仍原singleton fallback，不给旧路径扩能力。改owner/所有相关emitter导致不命中时，原allSome/locator必须拒绝缺款，不能以None当成功。mixed helper+direct目标不新增支持：现有helper相关流冲突/owner目标burn仍拒绝，不先剥离三腿拼绿。
2. **标准三腿的全流解析。** `parse_direct(tx,bindings,owner,usdt,ctf)->ProofResult<ColdRedemptions>`沿现有严格`decode`/数组界预检，先校status1/全receipt index唯一并按规范index扫描。纳入全部固定CTF的Single/Batch/R和USDT中from或to为CTF的Transfer，不能先筛owner/目标金额；其它USDT留给原owner现金循环，非CTF/USDT的EntryPoint347/351等日志保留但不赋资金权威。direct语法仅Single burn；CTF Batch、非burn份额事件或其它不可解释CTF事件拒绝，不扩多indexSet/代理。假emitter不能提供合法资源，缺真腿仍拒绝；未知非价值外部日志不成为信任根。
3. **以R结束每段，不按最近/金额选腿。** 全部相关流从首项至每个CTF R构成一个段；R必须collateral=USDT、parent=0、单indexSet1/2，redeemer不为0/CTF/helper。正payout段恰B→C→R：B是同CTF的Single、operator=from=R.redeemer、to=ZERO、value>0；C是USDT CTF→同redeemer、value=R.payout>0。零payout他人段只允许可选一个正burn再R，无C；目标绝不走零段。段边界、每项角色和相等值均由已绑定CTF源码约束，不能跨R借B/C；段前后无未消费相关项。其它user同token/condition/同额的独立标准段可通过，不读取/假定其初始余额或官方结果，不把他们强套helper六腿；不能解释的竞争直接拒绝。
4. **owner与资源联合绑定。** 对每个owner R按condition匹配bindings；匹配目标须B.id=token、B.value=Q>0、R.payout=C.value=P>0，单indexSet将交原derive复验。目标每receipt至多匹配一个段，重复owner+condition/多个可交换段/重复binding/任意B/C/R资源重用一律拒绝；全部targets联合返回精确C.index/indexSet。无该target的tx可返回该binding None，原整块/集合必需allSome不变。C同时扮演direct收款F但只算一个资源，不伪造S/第二C/H。两个独立targets各占三腿可成功，不允许一笔C既当direct收入又借给另一目标或原other成交。
5. **仍是原cash proof的一个输入。** 原`prove_cash` owner逐条Transfer/known-other互斥、UNATTRIBUTED_CASH、other空、claim max_extra/allSome、getCollectionId/getPositionId、完整块batch/single/canonical、真实左右余额及check_paid一行不重写。目标三腿成功但wrong ordered pair/合法另一个indexSet须derive层拒绝；额外owner现金即使相抵仍原拒绝。所有计数/累加checked，相关串O(L log L)规范化、至多O(L×T)扫描（T为bindings数、原上限16），动态ABI长度受现有data界/字节/时间预算约束，无金额子集搜索。

**充分性。** 正direct目标无中间账户：固定CTF代码使R.redeemer正是被烧份额主体与收到USDT的主体；单indexSet使本次唯一burn与同段C/R固定。完整相关串被R分段、每段全覆盖且资源唯一，任何符合此已核代码与日志的经济解释只能给目标同一B/C/R投影。不同user的相同金额不改变该投影；若额外流或多indexSet使前提不成立则拒绝，而非假定资金可任意路由。原独立官方结果/derive/整块owner现金和左右余额再合取，三腿本身不证明当前账户资格或全部13真实到账。

#### R25.D.3 direct code读取的一次性闭合

**必须读，且无需新增前门。** 已有`code_params`准固定helper/CTF，`allow_code_request`要求active及已登记付款块，现有原rpc负责不可退款请求/限长响应与code计数。本轮只让选中direct的`cold_redemption_legs`在相同`code_txs`预占后调用`eth_getCode(CTF,b)`一次，固定expected=`CTF_SHA` `2616346bc0ddba69ac455ba7b2e404b659e1022b3309ea471bcf777efea09ba1`；helper仍原两个地址/code读。复用`check_code`严格hex→bytes，不从fixture/输入自报expected，不查询helper/EntryPoint/owner代码，不加tx input/trace/endpoint/HTTP客户端。付款块canonical后验仍原执行。

scope最多16个helper+direct code核验tx、合计32 code请求；每tx direct1/helper2，均含在原2400请求、1MiB单响应、32MiB累计、60s集合/20s组及三读7200/96 code之内，不新建直连额度、不退款失败、不按target或块重置。选中direct但code空/漂移/读失败或超限即原typed拒绝，inactive方法仍拒绝。account.rs、startup_settlement.rs的预算/前门业务完全不改，故不需重新设计provider或扩大代理信任。

#### R25.D.4 exact Implement allowlist、G3及便携fixture

下表为D2**唯一**允许改变的BOT相对路径，且业务改动只在本人scratch隔离候选；正式BOT源码/现有ELF/四pin不动。无ROOT源码修改，三正式合同只读绑定最终SHA。本卡68项输入审计含每路径baseline SHA/行数。实际不需要的路径不修改，不允许借C.4旧范围添加文件。

| 精确BOT相对路径 | 当前→上界 / 唯一允许delta |
|---|---|
| `src/service/predict_fun/account/runtime_claims/startup_settlement/batch_redemption.rs` | 459→≤800；新增上述私有direct判定/严格解析，cold_redemption_legs分流与固定code地址数；helper parse/related语义不变、不全文件重排格式化 |
| `src/service/predict_fun/account/runtime_claims/startup_settlement/batch_redemption/tests.rs` | 985→≤1000；仅注册下述`tests/direct.rs`并cfg(test) re-export其d25工厂；既有b25用例/fixture不改不迁移 |
| `src/service/predict_fun/account/runtime_claims/startup_settlement/batch_redemption/tests/direct.rs` | NEW→≤1200；colocated direct原生矩阵/新6真实raw+真实header/原7回归、synthetic完整cash与三读factory/故障transport；仅test模块，不新测试框架 |
| `src/service/predict_fun/account/runtime_claims/startup_settlement.rs` | 604→≤606；只cfg(test)导出下述d25两工厂，所有生产语句/预算/schema/verify_inner不变 |
| `src/service/predict_fun/account/runtime_claims.rs` | 1154→≤1156；只cfg(test) re-export d25两工厂，生产prove_cash/redemption_leg/parser及普通runtime逐字不变 |
| `src/bot/runtime/live_control/tests/startup_history/startup_equity.rs` | 214→≤300；原r25_entry_native_probe及r25_one_read薄参数化factory/故障类型、另加ignored d25_entry_native_probe；保留原helper及seed/P=0/commit免读断言，不改Broker业务 |
| `tools/predictfun/tests/test_btc5m_startup_equity.py` | 364→≤390；仅原launcher native read/read/seed测试增加helper/direct参数和exact probe选择，22个failure×route组合；不改其它函数/生产代码/四pin/硬编码HEAD断言来追新main |

**精确新增fixture目录**：`src/service/predict_fun/account/runtime_claims/startup_settlement/fixtures/direct_ctf/`，唯一13个文件为`receipt-4694431.json`、`header-4694431.json`、`receipt-4709959.json`、`header-4709959.json`、`receipt-4767663.json`、`header-4767663.json`、`receipt-4821385.json`、`header-4821385.json`、`receipt-4821733.json`、`header-4821733.json`、`receipt-4829927.json`、`header-4829927.json`、`binding.json`。前12为下表run4405原响应`/result`完整值，统一UTF-8 `json.dumps(indent=2)+LF`，不得裁logs/交易列表/改index或伪造header/余额；binding记录各response/fixture/header的源相对路径、pointer、SHA及真实目标Q/P/token/condition/tx/block/index和期望cash/indexSet。精确SHA以本卡input-audit为准；runtime测试复用既有`fixtures/batch_redemption/binding.json`原固定bytes，旧8fixtures逐字只读。测试通过include_str携带，不依赖ignored data/本机绝对路径，不缺fixture skip。

| market / 路径形状 | 原receipt / 原header（均run4405，pointer=/result） | 完整logs / 期望cashIndex / indexSet |
|---|---|---|
| 4694431 direct | http-029.json / http-030.json；receipt SHA `c148e82878b34aca7ad09d2323029dbf9828130d8759e3ce88084e6f4601f534` | 5 / 349 / 1；B348、C349、R350，无S/H |
| 4709959 helper | http-024.json / http-025.json；receipt SHA `32bcaa029c7522c390594287b93b1cfea03ca3ee237a0dabe954e1be5136ffee` | 180 / 1865 / 2 |
| 4767663 helper | http-019.json / http-020.json；receipt SHA `53acf89272effbb97c4472d5ea64befbabb823c972b9860c5021088dc7e52b5d` | 177 / 2482 / 2 |
| 4821385 helper | http-014.json / http-015.json；receipt SHA `295b1ca6a15c34ae1a40b458dfe2a294fb0873659e5ecc393b16c050f3139dd8` | 177 / 769 / 2 |
| 4821733 helper | http-009.json / http-010.json；receipt SHA `a289e468484befdd75e9d00dad6ac88af6777093450d62c9f60c8fde31c8eafe` | 171 / 1533 / 2；与4821385同额但不合并 |
| 4829927 helper | http-004.json / http-005.json；receipt SHA `07fbe1c1716bc933e7649282c7258ae7fee8f6c7954f108014aa56cf4a65bcc1` | 180 / 2878 / 2 |

**G3和保护集。** 唯一生产算法文件459行尚有足够小叶空间；父runtime_claims1154接近1200且本轮仅test导出，不借机重构。新tests/direct单责≤1200、旧test仅注册，任一路径超本表上界先报告主控而非删断言/注释求行数。2532行account.rs、2353行control.py不改；原source identity已包含batch_redemption.rs，无新生产叶，无需改LIVE_PATHS。保护正式源码/全部旧fixtures、四pin、Cargo依赖/lock、公配、guard/activation、原ELF和外部dirty两skill，禁止commit/切分支/reset/stash/clean及其它项目；候选只做本表和13新fixture。不添加通用reader/DTO/新资金动作。

#### R25.D.5 测试桥、原消费者与最小执行矩阵

**唯一test-only桥。** `tests/direct.rs`定义`#[cfg(test)] pub(crate) async fn d25_entry_fixture()`，返回现有b25/r25_paid_entry_fixture同一tuple `(PredictFunTrader,Value,Arc<r16_fixture::Facts>,[String;2])`；由原`r25_paid_entry_fixture`取得REST/历史/真实原代码消费者的synthetic输入，仅在SyntheticTransport将付款receipt替换为显式synthetic B/C/R（所有原身份、完整batch/single一致、付款locator同步），返回原固定CTF code，仍走原RPC计数/解码；其它请求交原transport。不得把4694431真实receipt拼进伪余额/伪header来冒充真实全cash proof。`pub(crate) fn d25_fault_trader(source,orders,fault)`同原b25工厂签名，对两个收据出口独立缺B/C/R或坏code，不mock proof/Verified/account成功。两函数沿tests→startup_settlement→runtime_claims cfg(test)导出，不增加普通ELF能力。

`startup_equity.rs`新增ignored `d25_entry_native_probe`，复用原r25_entry_native_probe循环与r25_one_read/seed，内部显式route参数只选择上述测试工厂和故障组；现helper路径默认不变。Python原测试仅参数化`route=helper/direct`映射exact probe，沿原11个failure组合/原2槽+seed、原fake lock/storage/child，完整22组合，不新增公共CLI或成功mock。direct read2/seed缺B/C/R/code与现金±1仍通过真实原native读失败；helper H/code原反例继续。原nonce/Final/风险/额度不再重跑不相关全集。

| SPEC映射 / planned原生测试名 | 验证落点及必须断言 |
|---|---|
| DCT25-01 `d25_direct_real_4694431` | 完整新receipt+真实header→原parse_receipt→active cold_redemption_legs；旧分支断言失败Ok(None)，候选Some((349,1))，code仅CTF一次，无helper且所有5logs；D2实际crateRED/GREEN及单点回退RED |
| DCT25-02 `d25_new_six_full_receipts` + EXISTING `b25_real_full_receipts` | 六个新row参数化各自完整receipt/真实header，code direct1/helper2，五helper精确期望；旧7仍原portable来源/原测试，不改其历史scope描述。按market和tx去重6+7=13分列日志，不把多case总计误报独立目标数 |
| DCT25-03、DCT25-04 `d25_binding_mutations` / `d25_joint_resources` | 逐项错owner/operator/from/to/token/condition/单indexSet1↔2及3/ordered pair/USDT/CTF/parent/Q/P±1/0、缺/重复三腿、ABI非canonical/超长/截断；另其它user同tx同token同额、两个独立targets正控与资源共享/跨段交换/重复/数组重排/因果逆序反控。合法另一个indexSet与ordered pair错必须在原derive/official层拒绝，不以纯解析不拒误判 |
| DCT25-05 `d25_original_cash_proof` | 显式synthetic完整块/左右余额通过原verify_inner/prove_cash；再逐项污染owner现金/相抵外流、wrong derive/余额/缺archive/双路差/parent/reorg/removed/status0仍拒绝。target归属成功与全cash proof成功分别记；不能whole-proof mock |
| DCT25-06 `d25_code_budget_and_inactive` | CTF正确/空/漂移/不可读、错误地址/块/latest/未登记、16 direct或helper/direct混合code_txs及32总code边界/+1，所有原总预算先拒绝及失败不退款；无需扩大旧阈值、inactive不读code |
| DCT25-07 `d25_three_cold_reads` + ignored `d25_entry_native_probe` | 三独立冷scope非空direct事实/SHA相等、read2/seed独立B/C/R/code反例，原P初始0/K0/旧款不重计、commit后历史0；经原Python launcher真实probe22组合，read2拒绝0activation/CAS/controller、seed拒绝0新交易/补发 |
| DCT25-08 `d25_inactive_preserves_old_path` + EXISTING b25/r25_cold/census/R16/R22 | 同direct在active通过，ordinary原redemption_leg仍None/原full proof缺款拒绝且0code。helper、旧cold singleton、现金/超限/短读优先级不变；不把unknown代理加owner字段伪装direct |

**执行计划。** 只在隔离候选，用现有bwrap禁网/clearenv/private HOME/TMP/独立CARGO_TARGET_DIR与离线cache，cargo一律`--locked --offline`，不安装依赖，不映射env/keyring/真实账户/DB/socket。D2实际crate首先`cargo test --lib d25_direct_real_4694431 -- --nocapture`取得RED；新增分支后执行`cargo test --lib d25_ -- --nocapture`、`cargo test --lib b25_ -- --nocapture`及`r25_cold_`。再定向原`r22_adapter_cash_census_requires_both_complete_log_reads`、`only_complete_final_official_and_exact_cash_can_commit`、`r22_independent_c_cash_requires_its_own_redemption`、`r22_rejects_independent_c_cash_without_early_target_proof`、`r22_first_preserves_original_r3_retry_and_current_receipt_requirement`、`r22_active_proof_read_failure_preserves_original_streak`、`r16_cash_drive`，只补受影响面/记录fully-qualified实际命中，不准0tests/skip当绿。独立target单点回退cold direct分流再跑DCT25-01必须RED，不能变断言求红。

项目`.venv/bin/python -B -m pytest tools/predictfun/tests/test_btc5m_startup_equity.py -k original_launcher_native_read_read_seed`在相同禁网隔离候选执行全部22组合；清PYTHONPATH/PYTHONHOME，用本次native test binary，不能复制旧绿色binary。public_identity既有硬编码HEAD/生产pin测试不改、不在未更新pin的本候选里强行跑绿；真实HEAD/source SHA/两个普通release身份另作只读绑定检查，不重新枚举全部策略/原70lib。隔离`cargo build --locked --offline --release --bin polymarket-toolkits --bin btc5m_reconcile`必须真实成功，两个新ELF的hash/权限/最终source清单实存，但不覆盖正式ELF/四pin。完整真实13cash proof、账户准入及生产操作仍NOT_RUN。

#### R25.D.6 交接、完成与回退

本设计范围open=0，不存在交developer选择的新信任根/route/数据模型。planned implementation只按D.2–5，未实现/未验收不伪称PASS；D2 `t_0b44301c`已预建行政HOLD，D1 complete只交主控核版本/SHA/RED/allowlist，不自行unblock或新建卡，D3独立Validate沿既有依赖。D2候选归档仅本主题`evidence/implement-<run>/final/`，最终delta、source/fixture/ELF SHA、argv/cwd/nativeexit及全部真实13receipt结果留证，主控后继负责Gate。失败超allowlist/G3/原预算即保存最小缺口回主控，不变标准/加平台。回退只是停用未发布候选、保留旧证据/账务/latch；不回滚main/四pin/既有PASS，不清guard/activation或启动。

<a id="r25-batch-redemption"></a>
### R25.C 已落地helper基线及R2历史实施记录：固定owner终结事件与完整串行语法（2026-12-04）

**run4406效力说明。** 本节R2算法已实现并独立验收、本地落地；下列“NEW/拟定/NOT_RUN/行政HOLD/剩余6”及C.4 allowlist只记录run4396当时的计划和证据边界，不能作为本轮待办/宽授权。helper语义和B25反例义务仍有效，原裁定不回写；当前唯一新增范围及source/G3以R25.D为准，13定位已齐但真实完整cash proof未做，不复活B-01/U路线。

**结论/取代范围。** B-01在本次新证据下closed，当前设计open=0；不是把run4395改判PASS。下面R25.B保留为R1历史，`evidence/t2-4395/`原字节不动；其“缺语义、不可证明、allowlist不发布、必须block”仅代表当时输入，不再是本轮生效实施限制。R25.1–9仍为历史run4379设计，旧宽allowlist不复活；当前差量只按本节。K0/2000bps/独立B/两槽+seed/有限集合与13条一一证明、原schema/总预算/风险/旧latch、全部历史裁定原样保留。既有T3 `t_0f96c21e`行政HOLD由主控亲核三文档后处理，T4 `t_dcc0ceb2`独立验收；本卡不unblock、不建卡、不写业务/测试/生产配置。

#### R25.C.1 原件、源码亲审与B-01闭合依据

证据基址为ROOT `data/reports/2026-12-04-btc5m-r25-batch-redemption/evidence/`。主控一次性公共读取已结束：`contract-semantics/requests.jsonl`26请求/1753346字节，23/24为403，25/26虽后缀html实际为完整Sourcify JSON。本轮仅离线读原件，未消耗剩余请求额度。独立脚本/结果为[semantic_audit.py](../../../data/reports/2026-12-04-btc5m-r25-batch-redemption/evidence/t2-r2-4396/semantic_audit.py) / [audit.json](../../../data/reports/2026-12-04-btc5m-r25-batch-redemption/evidence/t2-r2-4396/audit.json)；这是Python语义复核，不是新Rust归属或完整cash proof通过。7份原raw/source SHA/pointer沿SPEC R25.2b/T1 manifest，不复制历史环境或剩余6条定位。

| 亲审对象 | 核验与直接语义 |
|---|---|
| `25-sourcify-route.html`，原件SHA `042f1d90836ebba53ccc1d24ad4779be77939447fb6b4b4e4923d2ebb876c4a2` | helper源码103–111的H绑定indexed user、flags、四数组；175–181串行请求；184–227每请求先转份额、redeem、付款后emit H；306–318有序balanceOfBatch/safeBatchTransferFrom；339–377逐condition以collateral余额差计算payout/总额，不任意消耗旧储备现金作payout。ERC1155Holder回调只返回selector，SafeERC20调用失败回滚；源码及其依赖metadata源hash全吻合。 |
| `26-sourcify-ctf.html`，原件SHA `1fe65a7b3f537ac7b29b8e7c6ad09c38586dcd69ab03fb4e1e9f911c3ccb71f9` | CTF276–322按condition/indexSet求position，烧调用者当前全部该token余额，正额先collateral.transfer(route)，最后emit R；不会从H.amount推定不存在route旧份额。 |
| runtime部署绑定 | chain56，helper/CTF均exact_match且非proxy；route重编译runtime应用25处immutableReferences/transformationValues后与onchainBytecode逐字同，CTF无patch直接同；再与7历史块各eth_getCode原bytes同。SHA固定为SPEC R25.2c两值；NON_YIELD_BEARING_CTF/USDT immutable与既有direct部署地址一致。只复核Sourcify重编译结果，不声称本机运行solc。 |
| 交易/完整receipt交叉 | 7笔selector `0x8639d3e0`的canonical calldata各与receipt tx/block/txIndex/to一致；全部请求按顺序与全部H的user/condition/indexSets/flags一一一致，H数26/30/28/27/30/27/27。不是只核目标H或主控自报true；运行期算法不需要新增calldata读取。 |

**B-01为何可闭合。** 旧反模型仅证明“自由流标签+未知储备”不能从金额推出调用归属；本次已核代码和H将经济义务固定为“本user转入这些位置→该次redeem的delta→付给该user”。旧现金储备在delta前后相消，不能成为另一种payout计算原因；目标B须等S=Q，CTF烧全部余额的语义排除把额外旧Q悄悄算给目标。可互换atom的标签不同不构成第二经济投影。仍保留全receipt竞争/事件资源互斥，未将等额或裸邻接升级为充分条件；需要以下全语法和原cash proof合取。

#### R25.C.2 唯一算法：一次完整receipt解析，所有请求都纳入

新增私有叶`runtime_claims/startup_settlement/batch_redemption.rs`（以下路径均相对BOT的`src/service/predict_fun/account/`，另标除外）。不做图匹配/搜索平台，不暴力枚举金额子集。内部拟定接口为`async cold_redemption_legs(chain, tx, bindings, owner, usdt, ctf) -> ProofResult<ColdRedemptions>`；bindings同时含主target和claims，返回仅含原`(cash_log_index,index_set)`映射及本次资源占用证明，不增公开DTO或wire。`ColdRedemptions`构造私有，无反序列化成功/任意bool bypass。只在原`verify_startup_settlements`实际建立的active scope、未commit冷读调用；`prove_cash`其余核对不迁移、不复制。

1. **完整性及候选分流先行。** 原cash_census保留batch/single完整一致、全块tx/log身份、removed/status、canonical、日志累计预算与冲突优先级。冷分支对单receipt全量日志校验logIndex唯一，按规范index规范化；若原census需要规范化数组，仅在active cold的`parse_receipt`末尾排序，不改inactive解码/优先级。以固定emitter和完整signature严格ABI解码，不以topic前缀/裸data解析。对H/Single/Batch/Transfer/R做decode→canonical re-encode相等，topics数量/地址零填充、offset/数组界/尾随字节均严格；索引身份不重写。先看完整相关事件，不能先删他人/condition/同额流。
2. **语义pin。** 拟走新helper的目标tx在其已核付款块b上各读一次`eth_getCode(helper,b)`和`eth_getCode(ctf,b)`，严格hex→bytes、非空、与固定SHA完全等；没有环境/JSON可选expected hash。原付款块canonical后验涵盖这两读，漂移拒绝。每个receipt只生成一次全部bindings的结果，不逐target重读或重复解析。错误helper地址、匹配签名但错emitter、H缺/坏/冲突均不能catch后走旧五腿。没有helper批量涉及时原cold singleton算法保留；有helper相关目标转出/付款或多用户竞争而H不可证明则拒绝，不能凭旧单例偶然吻合通过。
3. **相关资源全集。** H与同helper的ContractNotApprovedForAll为请求终结标识；保留所有helper日志，以及CTF中接触helper的Single/Batch/R和USDT中接触helper的Transfer。任何接触目标owner/目标token的其它日志仍完整保留，按明确地址/方向证明不能争用本资源后才可不参与本语法，原owner现金循环仍必消费它们。未知helper操作/相关emitter或尚可影响目标的流拒绝；真正不接触这些资源的日志可穿插，不能用它们改写index或掩盖相关腿。一个helper事务中未支持的yield/neg分支不猜语义，相关竞争不可封闭则拒绝；不扩通用代理或其它部署。
4. **请求段语法。** 按规范index从前到后扫描相关事件；每个H结束一个串行请求，段中不得另有终结标识。H四数组长度n>0且相等，flags=false/false；user不为0/helper/CTF，indexSets∈{1,2}，重复condition/position拒绝。本段首个份额事件是user→helper、operator=helper：n=1时TransferSingle，n>1时TransferBatch；ids/values按H数组次序一一对应，值精确等H.amounts，Batch元素身份为(完整log身份,元素下标)，不能去重或拆借。`_getPositionIds`源码保证此有序映射；目标token仍须原独立派生核验，不能靠别人数组推目标身份。
5. **逐condition消费。** 在转入后按j=0..n−1消费CTF burn B（余额>0才有，token=转入第j项，operator/from=helper、to=0）→正payout时恰一条USDT C(CTF→helper,p_j)→R(CTF emitter，redeemer=helper、collateral=USDT、parent=0、condition=H[j]、单indexSet=H[j]、payout=p_j)。零payout没有C但R仍有；零余额时B可缺，若存在必须为正。其他用户允许B数量≥该S元素，解释已有route份额由CTF一起烧毁，绝不假定期初0；目标必须n=1、B=S=Q>0、p_j=P>0。若S>0却无B，或B<S、跨condition/token错位、额外burn/C/R、次序不符均拒绝。R给出同condition的实际兑付，H给出同调用实际delta，二者须等；他人的官方兑付率未知不用目标rate替代。
6. **每请求结尾与全覆盖。** checked求`T=sum(H.payouts)`，T>0时在所有R之后恰一条F(helper→H.user,T)，再H；T=0没有F。目标n=1因而F=P，exact命中locator。H本身是第六个必需资源。未获approval分支只允许同helper的`ContractNotApprovedForAll(user,ctf)`及空价值段（固定direct CTF），不造S/B/C/R/F/H。最后一个终结标识之后不得剩余相关流。所有相关资源被且仅被一个请求/condition消费；额外/缺失/重用/同一Batch重复ID/未知相关事件一律无解拒绝。不要求物理相邻，不允许按最近H向后捡五腿。
7. **目标唯一与联合核销。** 全部请求语法通过后才匹配owner+condition：每target恰一个H及唯一array位置，且单condition形状、Q/P/token/indexSet与独立target全相等；零个不能伪成功，两个即重复/歧义拒绝。本receipt所有targets联合占用S/B/C/R/F/H及Batch元素，任一交叠拒绝；重复target/locator/receipt/log身份仍原拒绝。匹配之外的他人同额请求不借用，不因金额相同拒绝。既有目标单condition限制不阻断**他人**合法多condition/Batch。
8. **继续原证明。** cold结果仅替代`prove_cash`中redemption_leg的归属获取，原owner每条Transfer、known-other互斥、UNATTRIBUTED_CASH、other=[]、claims全Some/max_extra、getCollectionId/getPositionId、左右真实余额等式、付款block及最终canonical检查均原样。verify_inner::check_paid仍核每项tx/block/transactionIndex/cashIndex/金额，事实schema/SHA不加H字段。原三冷context独立重验，失败不stage/commit；旧款留K0、opening_claim_cash=0、不进新I。

**充分性/有限性。** 固定源码只在请求末尾发H且无其它直接价值路径可混入此支持语法；完整相关事件串的起点、首S与终结H确定请求边界。归纳每段：S数组和H一一确定n、user和有序资源；固定CTF顺序为每j唯一B/C/R，再唯一总F；下一段只能从下一个尚未消费的S或未approval终结开始。因而任何与此已核语义及全部日志一致的解释都只能使用同一六腿/元素投影；跨请求换等额C/R违反段语法与H的delta，不能形成另一个合法经济投影。相关未知/未覆盖使归纳前提失效即拒绝，不截掉竞争。排序O(L log L)、单次扫描/资源集合O(L+A)，L为完整日志数，A为受响应字节界约束的全部数组元素；n/所有累加checked、分配前检查剩余data words/长度及原deadline，不能按恶意U256长度直接alloc；无指数搜索、无限补证或新总预算。

#### R25.C.3 七份真实raw的预期路径（不是native GREEN）

独立离线复核确认全部请求H与calldata顺序一致，目标均n=1；他人多condition请求已在4770752/4822176/4846323/4870190/4876308出现，不能要求全receipt每个user都n=1。表中H是新增证明依据，前五腿沿T1原值、原始logs完整。

| market_id | 完整logs / H数 | 目标请求序号（从0） | S/B/C/R/F/H规范logIndex | 新归属预期 |
|---|---|---|---|---|
| 4770752 | 168 / 26 | 14 | 1151/1152/1153/1154/1155/1156 | 返回1155、indexSet=2 |
| 4772289 | 180 / 30 | 26 | 2283/2284/2285/2286/2287/2288 | 返回2287、indexSet=2 |
| 4822176 | 174 / 28 | 22 | 959/960/961/962/963/964 | 返回963、indexSet=1 |
| 4846323 | 171 / 27 | 8 | 653/654/655/656/657/658 | 返回657、indexSet=1 |
| 4869652 | 180 / 30 | 16 | 474/475/476/477/478/479 | 返回478、indexSet=2 |
| 4870190 | 171 / 27 | 10 | 3312/3313/3314/3315/3316/3317 | 返回3316、indexSet=1 |
| 4876308 | 171 / 27 | 16 | 658/659/660/661/662/663 | 返回662、indexSet=2 |

这里可证明的是有完整语义依据的目标归属路径；本卡没跑Rust新算法、独立header/全块census/真实左右余额，不能把表当7份完整prove_cash PASS。原native RED=0passed/7failed、REDEMPTION_LEGS、exit101的T1证据不改判。其余6条未搜索、全部13条及当前账户资格未闭合，仍不能上线。

#### R25.C.4 精确Implement allowlist、闭包与G3

本表是本轮唯一源码/测试授权上界，取代R1不发布和旧R25.7宽表；实际无需改的文件不为凑清单修改。BOT HEAD=`99bc3f18f59cb269f90ff383a4a38ab560f170bc`、ROOT=`df72cdc0af2f1b852d4410353b382dc8747546bb`；行数为run4396现树实数。没有其它ROOT源码修改，无依赖/公配/四pin/ELF/guard/activation更改。

| 精确BOT相对路径 | 现行行数 → 最终上界；仅允许内容 |
|---|---|
| `src/service/predict_fun/account/runtime_claims.rs` | 1143 → ≤1200；prove_cash对active cold按receipt一次调用新联合归属、inactive原redemption_leg不变；parse_receipt仅cold排序/重复身份校验接线。原cash_census/owner现金/derive/余额/错误优先级不重写；另仅cfg(test) re-export下述b25_entry_fixture。 |
| `src/service/predict_fun/account/runtime_claims/startup_settlement.rs` | 589 → ≤700；注册batch_redemption叶、内部typed委派及32次code子计数/明确付款块绑定；保持原schema/预算/qualify/事实输出/commit。算法放叶，不复制prove_cash。 |
| `src/service/predict_fun/account/runtime_claims/startup_settlement/batch_redemption.rs` | NEW → ≤800；上述固定ABI/runtime pin、严格完整段解析/资源表、code核验与cold联合结果，模块私有。不得新增通用交易/代理模型。 |
| `src/service/predict_fun/account.rs` | 2531 → ≤2540；仅原rpc方法前门允许active cold的固定helper/CTF历史`eth_getCode`，方法参数合法性委派叶；inactive拒该新方法。HTTP/client/凭据/RunContext/其它业务零改动。 |
| `tools/predictfun/btc5m_control.py` | 2352 → ≤2353；仅LIVE_PATHS加入新生产叶`src/service/predict_fun/account/runtime_claims/startup_settlement/batch_redemption.rs`，不改算法/四pin/常量。 |
| `src/service/predict_fun/account/runtime_claims/startup_settlement/tests.rs` | 651 → ≤750；只注册/复用新测试叶接缝、原冷singleton/预算与三读未变断言保留；不迁移/删旧case。 |
| `src/service/predict_fun/account/runtime_claims/startup_settlement/batch_redemption/tests.rs` | NEW → ≤1200；七真实raw参数化、synthetic反例、原prove_cash/三独立冷context和inactive差分测试，替身仅transport/clock/原fixture边界。 |
| `src/bot/runtime/live_control/tests/startup_history/startup_equity.rs` | 200 → ≤350；仅既有r25_entry_native_probe的batch transport输入/三阶段统计及旧款P=0/seed拒绝场景，不改Broker/生产逻辑；原单例联通保留。 |
| `tools/predictfun/tests/test_btc5m_startup_equity.py` | Pascal 2026-12-04明确批准的测试基线补充；364行不增长，仅将354–355行两处精确HEAD期望从历史ROOT `810d27a264456a55826769e609575609d5b3677e` / BOT `e27dd72d116bfc1d7bc3c424025773ebbcdf2d42` 改为本卡冻结ROOT `df72cdc0af2f1b852d4410353b382dc8747546bb` / BOT `99bc3f18f59cb269f90ff383a4a38ab560f170bc`。保留精确相等断言，不改生产代码、四pin或其它测试；仅隔离候选，由原T4独立复验。此项取代原8条源码/测试上界为9条，其余8个fixture及范围不变；原陈旧HEAD失败日志保留，不改判。 |

精确fixture allowlist（均NEW，目录基址`src/service/predict_fun/account/runtime_claims/startup_settlement/fixtures/batch_redemption/`）：`receipt-4770752.json`、`receipt-4772289.json`、`receipt-4822176.json`、`receipt-4846323.json`、`receipt-4869652.json`、`receipt-4870190.json`、`receipt-4876308.json`、`binding.json`。前7个为T1原pointer完整receipt值的可移植JSON，不裁他人/Batch、不更改链上index；binding精确记录源相对路径/source SHA/pointer、fixture SHA/完整日志数/目标独立期望、两份固定runtime bytes及其SHA、Sourcify原件SHA与源路径。不能靠ignored data存在或本机绝对路径跑测试；include_str/编译或读取缺fixture必须失败不skip。runtime常量来自审查固定值，binding自报hash不能决定生产expected。JSON只保存本次公开链工程材料，无认证/秘密/全历史/其它项目。

**G3。** runtime_claims只剩57行余量，新增解析归新小叶，父仅调用/返回；新增职责首次超父1200或叶800即停止回Design，不靠删注释/断言求行数。account.rs为2401–3599架构例外：本次目标明确是把方法参数/代码核验判定归batch叶，父只原RPC前门委派，≤2540；顺序先叶→前门薄接线→cold消费者→inactive回归，未来如继续扩展RPC方法/transport职责须独立设计拆reader/transport，不能在本卡迁整块。control为1201–2400受控，唯一增长1条身份成员，独立T4查清单；任何非机械新职责须移既有小叶而非在此堆。本轮不增长1177行startup_history_tests、3598行live_control/tests或其它巨大文件；叶通过祖先访问既有fixture，不能以测试需要自动加大allowlist。全部G3最终由独立T4实数审查；当前仅设计，生产源码增长0。

**完整影响闭包。** 原launcher/observation/final→原native account cold→verify_startup_settlements→verify_inner→prove_cash→cold_redemption_legs→原owner/derive/余额→check_paid→facts/两槽比较及原seed。新增code仅叶→既有trader.rpc→原限长/计数/严格响应路径；原方法前门定向增加一个cold能力，没有新HTTP客户端/端点。共享prove_cash的observe_cash/prove_position_lag/R16/R22仍inactive，走原函数原算法；没有新scope可由public bool激活。新生产叶加入原source identity，测试/fixture不伪作生产身份成员。原两个普通bin同crate重建、记录新source/ELF SHA在隔离target，不能覆盖发布ELF/四pin、main提交及生产落地另定。

**精确私有与test-only桥接。** `startup_settlement::allow_code_request(params)`委派新叶校验：必须active、参数恰固定地址与规范历史块号，块号已存在本scope `counted_blocks`，并在await前不可退款计入code/总请求；父`rpc`不接受其它形状。新拒绝沿原typed `CashProofError`/`VenueError`传播，不新增公开错误词汇、不吞错降级。测试叶定义`#[cfg(test)] pub(crate) async fn b25_entry_fixture()`，返回原`r25_paid_entry_fixture`同一tuple类型；内部先调用该既有工厂，再只在`SyntheticTransport`层叠加完整多user/helper批次、固定runtime响应与同步payment locator，仍将其余REST/chain/认证/时钟请求交回原工厂。`runtime_claims.rs`仅cfg(test) re-export此函数给`startup_equity.rs`（必要的叶tests可见性限cfg(test)），普通ELF不暴露测试桥。原`r25_entry_native_probe`以该新tuple供三阶段，保留旧singleton另测及原cash drift断言；新增code计数也记原Facts.rpc_calls。这样不用修改1177行`startup_history_tests.rs`或扩大业务可见性，更不能伪造account读/proof结论。

**读取账。** 每拟证明的目标helper tx至多2次code，scope至多16次配对（32请求），同receipt多target不重复；超限前拒绝。码字节沿原单响应1MiB/累计32MiB计数且严格hex，≤32请求已经包含在2400中，原headers/tx/receipt/log不重置，60s集合/20s组及原更严deadline不增。三消费者最坏96次code也包含7200中；真实7笔仅预计每冷读14次code，不是本卡已发请求。code读取不向Sourcify联网、无calldata/trace RPC、无归档全历史/第三reconcile；读不出历史code或预算不够就拒绝，不把剩余额度当授权。

#### R25.C.5 正负验收矩阵与执行边界

下表测试名均为planned（除明确EXISTING），不得把本卡Python检查当native结果。最小主矩阵落新batch_redemption/tests叶；已有三读probe仅改测试I/O输入，独立Validate由T4对最终候选运行，不重跑全部R25。

| B25映射 / planned测试 | 必须输入及断言 |
|---|---|
| 01 `b25_real_full_receipts` | 原基线7完整raw先native RED命中REDEMPTION_LEGS；候选走原parser+新联合归属，逐一得到上表F/indexSet，H/全Batch与source SHA保留。不是7份全链余额证明，也不准7拒绝签“修好”。 |
| 02 `b25_batch_request_grammar` | 至少一个原prove_cash的非空synthetic完整块正控，含同token同额两个user、目标在中间、他人多condition/Batch、无关日志穿插；同额但H/user/段不同正确成功。覆盖零量/零payout他人分支及旧route现金非零不影响delta；目标依旧B=Q/P。 |
| 03/04 `b25_unique_resources_and_order` | 共享B/C/R/F/H、重复target/H/logIndex/Batch元素、跨请求等额交换或借腿拒绝；JSON logs重排但原index未变保持结果，改index逆序/重复拒绝。无greedy tie-break。 |
| 05/06 `b25_helper_binding_mutations` | 单独错helper地址/runtime/CTF代码、缺H/改H.owner、flags/condition/indexSet/四数组长度/amount/payout及非canonical/截断/超长ABI；错S/B/C/R/F任一资产/owner/方向/operator/parent/token/净量或±1atom；任何故障独立拒绝，不从他人补腿。 |
| 07 `b25_original_cash_proof_stays_strict` | 目标六腿齐但整receipt另一owner现金未归属/相抵外流、另一route污染/额外相关腿、伪余额/档案缺失、header parent/reorg、batch/single不等、removed/status0仍原拒；保留冲突先于short/missing的原分类。 |
| 08 `b25_cold_code_and_aggregate_limits` | 指定历史code请求地址/块精确、每tx2/全scope32及+1在dispatch前拒、inactive eth_getCode拒；原RPC/bytes/header/log/时间总上限与失败不退款继续有效。超长数组分配前拒，unsupported route/语义不明拒，无新读循环。 |
| 09 `b25_three_cold_reads` + EXISTING `r25_entry_native_probe` | 三个独立cold context实际运行非空batch→原cash proof，集合/事实SHA相等；Python原launcher两槽+seed联通命中真实probe，旧款仅K0、opening_claim_cash=0/P初值0、commit后历史请求0。read2单独缺/坏H或code拒绝0activation/CAS/controller，seed独立坏则原controller已发生但0新交易/补发。 |
| 10 `b25_inactive_uses_original_redemption` | 同batch在冷scope可通过、在ordinary/runtime/R16/R22仍沿原单例/范围拒绝且不发code；原cold singleton正例、R16独立兑付/现金等候、R22两段/census/短读优先级不变。旧风险/策略/Final/PnL公共行为不改。 |

原真实7份仅为receipt级，完整块/header/历史余额fixture明确synthetic，不能在补齐上下文时伪造真实canonical/余额结论。参数化raw不得裁logs或改index以过原cash_census；synthetic full proof使用独立合成block/完整batch+single和余额，身份分类分别记录。来源SHA检查不等于实际到账，原通用census其它保护仍必须执行。

**定向执行计划（本卡NOT_RUN）。** 复用已有禁网bwrap、项目`.venv/bin/python`、既有Rust离线cache和独立CARGO_TARGET_DIR/TMPDIR；不得从未验证环境猜工具链/安装包或用正式target。BOT候选内执行`cargo test --locked --offline --lib b25_`及原`r25_cold_`、`r22_adapter_cash_census_requires_both_complete_log_reads`和`only_complete_final_official_and_exact_cash_can_commit`；共享runtime最小既有回归选择器固定为`r22_independent_c_cash_requires_its_own_redemption`、`r22_rejects_independent_c_cash_without_early_target_proof`、`r22_first_preserves_original_r3_retry_and_current_receipt_requirement`、`r22_active_proof_read_failure_preserves_original_streak`，加原`r16_cash_drive`过滤器保留原现金等候/硬停路径；记录最终fully-qualified命中与真实计数，禁止0tests/skip当绿。再跑原`tools/predictfun/tests/test_btc5m_startup_equity.py`及其`r25_entry_native_probe`三阶段，必要入口native bin测试沿原已验接缝；不重开所有参数/时钟/策略/发送矩阵。源码变化后隔离`cargo build --locked --offline --release --bin polymarket-toolkits --bin btc5m_reconcile`并记录两个ELF SHA/最终输入identity；无发布pin修改。业务网络、真实.env/keyring/账户/DB/生产socket都不可映射。

**实施与回退。** 先在最终基线native重现7raw RED→私有叶严格ABI/语法与code pin→父cold分流/原RPC窄前门/identity单成员→完整正负原证明器及三冷读→两隔离bin与独立T4。若不能在本allowlist/G3/原预算内实现，保存精确失败回主控，不改标准/多派卡/加平台。回退仅停用未发布候选并保留原证据、旧失败与账务；不restore共享dirty、不切回旧ELF启动、不清guard/latch或改公配。所有真实取证、13条全集资格、当次余额/账户准入、main提交/发布/生产交易均未执行且另批。设计闭合不解除任何真实门禁。

<a id="r25-batch-redemption-r1"></a>
### R25.B 历史R1批量归属可行性审查：当时证据前提未闭合（run4395原记录，不是R2现行裁定）

**结论与效力。** 本节依据父T1唯一现行RFC V1.35 / SPEC V1.36；主控已核父两文件与原函数级RED。本次实际复核同SHA：RFC `8f1a6ae4e2b054c518921bad41b06f9100530b0ceca0c6a8b364f32a04951d78`、SPEC `1c61429462d8c295400e636e8c14e5f68fcdd06f2b45abe1c7ccffb582ce6a46`。ROOT `df72cdc0af2f1b852d4410353b382dc8747546bb` / BOT `99bc3f18f59cb269f90ff383a4a38ab560f170bc`是当前源码身份，不拒绝父合法文档dirty。**B-01尚未闭合，open=1，不能提供一套成功/拒绝均有依据、0 open的最小归属算法；本卡须block而非complete。** 这不是“已修复但7条均拒绝”，更不是生产GO。

**基线对齐。** 原R25百分比/K0/B、意图/最终批准、两独立冷槽+seed、有限历史proof/budget、来源漂移复验及原入口已经历后续实现和本地落地；RFC R25.4的当前基线优先级生效。下方R25.1–9保留run4379时点的设计、作者和失败，但其中“尚未完成/新/待实现”、旧宽allowlist及双release/四pin计划**不是本轮待办或权限**；不得重做这些能力。当前唯一拟修差量是原private批量归属；实现未获放行。原PASS_LOCAL_LANDING_ONLY和后发现真实批量RED同时成立，互不覆盖。

#### R25.B.1 七份完整raw的逐条结论

[离线证据边界审计](../../../data/reports/2026-12-04-btc5m-r25-batch-redemption/evidence/t2-4395/proof-boundary.json)逐份从原文件/pointer重新读出完整receipt，核原来源SHA、tx/block/index/removed、完整日志数及唯一logIndex；解码全部相关Single/Batch元素、Cash和Redemption，不先删除其它用户/condition。审计程序只作描述性ABI/整数与证据前提检查，不替代Rust归属算法、部署合约语义证明或原完整cash census。全7条均存在一个各腿单独等额且满足operator=route、S<B<C<R<F的候选五元组；**候选事件唯一不等于父第5项所要求的归属解释唯一**。

| market_id | 全receipt日志数 | 候选S/B/C/R/F规范logIndex | 目标token转入用户数 / route现金收款地址数 | 当前结论 |
|---|---|---|---|---|
| 4770752 | 168 | 1151/1152/1153/1154/1155 | 22 / 26 | NOT_PROVABLE_WITH_AUTHORIZED_INPUTS |
| 4772289 | 180 | 2283/2284/2285/2286/2287 | 27 / 30 | NOT_PROVABLE_WITH_AUTHORIZED_INPUTS |
| 4822176 | 174 | 959/960/961/962/963 | 25 / 28 | NOT_PROVABLE_WITH_AUTHORIZED_INPUTS |
| 4846323 | 171 | 653/654/655/656/657 | 22 / 27 | NOT_PROVABLE_WITH_AUTHORIZED_INPUTS |
| 4869652 | 180 | 474/475/476/477/478 | 27 / 30 | NOT_PROVABLE_WITH_AUTHORIZED_INPUTS |
| 4870190 | 171 | 3312/3313/3314/3315/3316 | 27 / 27 | NOT_PROVABLE_WITH_AUTHORIZED_INPUTS |
| 4876308 | 171 | 658/659/660/661/662 | 22 / 27 | NOT_PROVABLE_WITH_AUTHORIZED_INPUTS |

此处NOT_PROVABLE是**在现有已授权材料中缺独立语义依据**，不声称数学上永远不能由receipt加可信合约语义证明，也不声称发现实际链上冒领。原receipt文件/SHA/pointer、官方目标Q/P、tx及canonical字节摘要均在上述逐条证据中；仍沿SPEC原表，不复制或变造单用户fixture。本次不搜索余6条。

#### R25.B.2 B-01：具体反模型、证明强度与最少补证

B/C/R没有原owner或调用帧ID，现金Transfer也没有condition/token。当前BOT定向检索没有此代理部署实现、可核调用帧/log归属材料或证明其逐用户付款隔离的依据；原现金证明器只解码事件、派生token及核owner现金，没有产生这些缺失事实。不能把其它人的事件都限定成目标五腿模板，也不能假设route期初库存/现金为0来关闭解释集合A。

**具体可计算的证据反模型（不是实际EVM调用执行证明）：** 4770752中Q=P=`1282293506493506494` atoms，S/B/C/R/F为1151–1155。全receipt route USDT净流的所有前缀最小值为0、最大值`391017167996852973976`、终值0；目标token同样为0/该最大值/0。因此若route期初已有Q份额及P现金，所有观察前缀仍非负且不超U256，期末仍保有同样储备。只按日志资产/金额/时间/净额，可把B/F解释为消费S/C，或解释为消费原储备而S/C留在储备；其它用户、batch及所有日志原样不动，无同一atom重复分配，owner实际转出与收款两事实也完全相同。另6条的对应Q/P、前缀范围及U256可行性也逐条计算保存在证据，均同样存在未知初始储备自由度。**这只证明流量算术不能排除此解释；尚未证明真实代理代码允许第二种调用拓扑，不能把它包装为两个已证真实调用或账户风险事实。** 原owner左右余额核验只约束owner，不消除代理的这个自由度。

这同时暴露父要求的强度问题：ERC-20/1155资产可互换，追问“哪个原子的内部来源”可能比经济上的“该owner转出Q、该condition确有P兑付、该owner实际收到P且未重复记账”更强；但后者能否构成足够的结算资格是**需求/资金语义裁定**，不能由T2用匹配代码偷换父第5/8项。本次不判定较弱规则足够，也不以更强规则永久拒绝真实付款。

**最小缺口与排除对象：** 需要独立核实该canonical部署的direct route/CTF调用事件语义，证明一个owner输入到redeem及对应owner付款的调用关系、其它用户/batch竞争的边界和不可复用性；例如与部署身份绑定的已验证实现/调用语义，或同tx/block身份绑定的调用帧与完整log归属证据。前者可排除“转入Q却另留/付款另因”的调用解释；后者应明确把1151/1152/1153/1154/1155归到何一owner调用、并覆盖所有相关竞争，不是只列邻段。单独补route期初0余额最多缩小储备自由度，不能自动证明多用户/多condition现金调用对应；余额、locator、SHA、人工签认均不是替代品。现schema/允许RPC方法没有该证据的可信生产/核验入口；**不新增trace RPC、上链读、合约源码下载、schema或预算，也不让fixture自报frame=true取得资格**。主控如能指向已有获准本地证据，可在本卡原范围继续审核；如需新增证据能力或改为经济归属口径，须先由主控/Pascal明确裁定及必要父合同修订。

#### R25.B.3 调用闭包、范围及为何暂不能冻结Implement allowlist

当前确实可到达的判定点为BOT `src/service/predict_fun/account/runtime_claims.rs:606–657::redemption_leg`；它由同文件`:524–596::ChainRead::prove_cash`调用。冷入口为`runtime_claims/startup_settlement.rs:443–520::verify_inner`，`:493–495`调用原prove_cash；上游`qualify_cold_read`/未commit scope→原首槽/第二槽/seed保持。普通`observe_cash`及`prove_position_lag`也调用同prove_cash，因此**不得全局放宽旧函数后声称只影响startup**；父合同要求legacy/runtime/R16/R22的原算法及错误首因不变。原完整census、owner逐腿cash、other=[]、token派生、左右余额、canonical及all targets全Some不因本发现缩减。

本次只读实测G3：`runtime_claims.rs`1143行/SHA `b3087b4800b35e3dd378a37193e3842e4275dd97248b14dedf8c1c651aa9e929`；`runtime_claims/startup_settlement.rs`589行/SHA `44895050230784fca7af5a0440a1a887158cdc81ada14422e85d1164d2335161`；其`startup_settlement/tests.rs`651行/SHA `c7d3e22f6a2465b405e57efb0e116875cf3e8deed36892ac013c23cf22f0d41b`。本卡生产源码/测试增长均0。职责最可能收敛于原private cash证明器、冷子叶的必要接线及colocated测试/完整批量公开fixture；但在B-01未解决前，**实现精确allowlist不发布，不能用“仅这三文件”假装算法路径已经可实现**。未来需先证明冷隔离调用接缝及决定算法的代码范围，再冻结实际新叶/fixture逐路径、父≤1200/必要G3及注册闭包；不得借旧R25.7全表扩范围。本次不创建stub、平台、数据模型或测试文件。

#### R25.B.4 验收义务、证据复用与停手边界

SPEC B25-01–10全部保留，不降级为“只要拒绝即PASS”。B25-01的基线函数级RED已取得并复用：原T1 `native-command.json` / `native-output.log`，exit101、0 passed/7 failed、均REDEMPTION_LEGS，输出SHA `0deb60e760b901eadf9f36a81b85fbce3adcf195c53cd4321a2ee0e756b5e29a`。其逐字抽取、原ABI/parser、完整7份raw身份未变；不为整理日志重跑。它不是原BOT全crate/完整prove_cash通过，原locator成功断言也不是唯一性依据。

| 验收面 | 本卡结果 / 保留的后续义务 |
|---|---|
| B25-01、02、08可证明性 | 原RED与7份证据边界已核；成功归属算法、可信非空批量正控和候选native GREEN未取得，B-01阻断，不以Python复算或“7拒绝”替代 |
| B25-03–06归属反例 | 同额交换/多target共享B/C/R/F、重复/歧义、数组重排/index逆序、owner/route/资产/token/condition/ordered pair/operator/Q/P/burn及batch元素容量义务不变；未来copy mutation标synthetic，不冒充链上 |
| B25-07完整证明 | 至少一份原始全receipt反例、全部7 raw与整体来源绑定，完整双路census/现金/历史余额/canonical仍须走原native private函数；不得mock Verified/prove_cash或剔除他人 |
| B25-09三消费者 | 两独立冷槽+seed非空batch事实/SHA及旧款留K0、opening_claim_cash=0、不进新I、commit后免重读；来源漂移、次槽失败0activation/CAS/controller、seed失败原停止保持，未在本卡重跑 |
| B25-10兼容及既有R25修复 | 原单用户正控/legacy/runtime/R16/R22、归属范围/现金等待/首因及K0风险不变；累计硬预算、第五组+1、四合法组/不同组大小、来源漂移已关闭finding的旧证据仅对原身份未变部分适用，不被本次新算法签收继承 |

未来可移植回归仍须将这7份公开链receipt的**完整logs与必要receipt身份**存入候选内明确fixture文件，附原source SHA/pointer、完整receipt摘要、无秘密元数据；ignored data不能是唯一测试来源，缺文件必须失败而非skip。全部用户、condition、batch元素、顺序/index原样，变造负例分副本标synthetic；未经B-01裁定不能发明可信因果fixture来填正控。具体fixture路径随成功算法一起冻结，本卡不提前发布不完整文件许可。

**阶段终点：** 仅Design可行性增量及证据保存，B-01=open、Implement `t_0f96c21e`维持既有HOLD，不自行unblock/派卡、不complete释放；主控裁定后续接本卡，只补剩余缺口，不从头重建。若主控维持当前证据约束而不能提供语义依据，则修复不可声称完成。回退仅为保留候选/原失败/本证据，生产完全未变，无需/不得自动改guard、latch、四pin或公配。NOT_RUN：剩6条定位、全部13条启动资格、真实RPC/账户、候选Rust GREEN、生产部署/交易；无canonical重构建/四pin/commit/push/fetch/交易/服务cron/profile变更。

**以下R25.1–9为run4379历史设计正文，当前状态/权限/差量以本节和父T1为准。**

### R25.1 历史效力、阶段与当时基线（本轮状态见R25.N）

本节依据 [RFC V1.34 R25](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#startup-equity-percent-r25) 与 [SPEC V1.35 R25.1–7](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#startup-equity-percent-r25)，不复制全部行为合同。T1原独立裁定 `t_44a4b03e/run4372` 的 [Gate](../../../data/reports/2026-12-03-btc5m-manual-restart/r25-rfc-spec-gate.md)只对当时版本成立；原 `t_c2cc71e7/run4373` 混合模型Design已获Pascal本轮例外接受，不推广到本卡。run4378可行性核对与原字节保全复用；其BLOCK不改判。Pascal随后明确批准指定付款tx/block的有限历史核验读取，本次run4379仅落实该闭包；实际模型按精确session API核，不以override代替。

**本阶段结论：本次Design修订待主控Gate；不是业务PASS，production NOT_AUTHORIZED/HOLD。** run4377五文件局部候选已保存，原manual16/r25_5/startup_history22+1原ignored为重叠的开发自测，不累加、不冒充独立验收；本卡不编辑/重做/重跑。首槽/物化/两冷槽/seed/Python/发送/audit/bin/普通两release仍未完成。下述新增接口/测试名为planned，除明确已保全部分外不得称已实现。生产候选、付款locator、当前安全核对、K0及值守/起止/退出是未来真实输入，不伪填。

现树 ROOT=`810d27a264456a55826769e609575609d5b3677e`，BOT main=`e27dd72d116bfc1d7bc3c424025773ebbcdf2d42`。BOT为元数据所列子仓库，下文无ROOT前缀的代码路径均相对BOT。开工三文档已dirty是合法输入；本卡先在自己的scratch逐字保全，不从HEAD恢复。R25仅对显式新政策取代R24固定B/旧U减法/首读前已知K的限制；R24其余安全能力及历史作者、FAIL/NO-GO原样保留。旧R24文件级delta额度不向R25转移；本节allowlist/G3取代其中仅对R25冲突的实现限制。

| 当前事实与证据 | 保留/复用 | R25真实缺口（不得重建整链） |
|---|---|---|
| `btc5m_control.py:450–487`；`config/run_parameters.rs:16–20,69–103` | 原3键budget/mode/duration、raw金额、cap关系已有 | 两字段、原token整数、意图/最终/legacy分流，禁止意图生成RunParameters |
| `btc5m_launch.py:140–208,230–319,1284–1440,1532–1546` | 原锁、双槽、K/B分离、原发布读回/CAS/一次controller；R24离线业务run4366、落地run4368 | 首槽无批准但有受限观察上下文；首读后一次物化；v2及固定时钟，旧20 cap只保留legacy |
| `manual_restart_1d6a.rs:508–545`；`main.rs:294–311` | opaque批准已同时送RunContext和ControlledLiveOptions，不是缺失的全链 | v2验证及明确readonly观察类型，不能把缺批准解释成legacy |
| `account/startup_history.rs:443–510`；`live.rs:711–798` | 原逐单历史/官方解释、seed比较K、baseline和opening_claim_cash=0/commit | 首槽只解释事实而不自等现金；final/seed核K0和R25绑定 |
| `live_accounting.rs:400–539`；`live_control.rs:621–643,1070–1140,1256–1259,1611–1651` | 原预算PnL、完整域、等号latch、发送前锁内再核、剩余期限双时钟已有 | 实际params.loss必须为R，新增受影响测试；不重写生产风险/账本算法 |
| `prelaunch-4369/root.patch`、`bot.patch`，独立run4370 | 原shell mode/run/window数组透传及55项shell证据仅按未变条件复用 | root.patch未apply；旧四pin只可复用定位/更新方法，landing-4367两个旧ELF及其hash不能成为R25新制品 |

历史完整suite红灯、旧U证据不足及原网络事故未被本设计修复或翻案。只新增恢复现有BTC5m所需差量，无策略重建、参数平台、审计服务、常驻服务、第三reconcile或R23全链补扫。

### R25.2 历史参数阶段、精确算术与最终批准（旧proof绑定非本轮输入）

1. 在 `config/run_parameters.rs` 增内部 `StartupEquityIntent`（B、target/order/market/total、bps、mode、duration，无loss/K0）和封闭 `PublicRunPhase::{Legacy,StartupEquityIntent,StartupEquityFinal}`。`RunSettings`只增两个可选输入成员，**成对及阶段校验不因Option而可省**。新分支先经StrictJson和raw token走读；bps、duration只接受原token `[0-9]+`，再checked解析并验SPEC范围，禁止serde Value先转f64/整数后把2000.0或2e3洗成2000。Python `type(value) is int`只在原JSON decoder未洗token的前提下用；不经过 `int(float(...))`。
2. Python新增私有 `tools/predictfun/btc5m_startup_equity.py`，提供 `classify_public_run`、`parse_intent`、`derive_loss_atoms`、`validate_final`、`materialize_final` 纯函数；它不import业务入口、不联网/取凭据/读时钟。原 `parameters(data)` 仍只返回**完整**最终参数或legacy结果；新意图调用它必须拒绝，不返回loss=0/20/None的可交易params。launcher准备段专用 `parse_intent`，controller/preflight用 `validate_final`。原 `check_fixed_values` 的普通入口继续要求loss；其共同非loss检查有界提取后由专用意图validator复用，不能加公共 `skip_loss=True`。
3. Rust同一整数实现 `startup_equity_loss(K0,n)`：U256 checked `K0*n` →除 `10000*q` →checked乘q，q=10^12；先验0<K0<2^256、n为1..10000，再验0<R≤K0、R≤10^27、R%q=0及0<B≤K0。中间溢出拒绝，即使数学最终可表达也不能换浮点/饱和/夹值。B沿原预算输入，默认66872000000000000002 atoms，不自动取K0。R>B及R>20USDT合法输入，不扩大其他cap。
4. `RunParameters::from_raw`仍要求完整loss；新final从同raw的v2 cash/bps重新派生R，比较 `remaining_loss_atoms`、原loss token解析atoms、公配bps/B/mode/duration，全部exact。重复/未知/部分新字段、v2落legacy、意图夹loss或批准、final缺键均早拒，不回退legacy。原R24分支保留旧U公式和固定B，仅新v2调用百分比公式。
5. v2精确键集沿SPEC R25.2/2a：旧必填集删除 `old_risk_atoms`，新增 `schema_version/loss_policy/max_loss_bps/budget_atoms/operations_mode/duration_seconds/started_at/deadline_at/startup_settlement_evidence/startup_settlement_facts_sha256`；old_risk出现即拒，包括null/0。`cash_atoms=K0`、`remaining_loss_atoms=R`；不另增同义键。将 `RestartApproval` 内部旧风险存储改为私有 `RiskBasis::{LegacyAbsolute{old_risk},StartupEquity{bps,budget,mode,duration,started,deadline}}`，共用身份/声明/K/R校验，字段不公开拼装、不用U=0表示新政策。`for_live`只返回原opaque `RestartApproval`，从来不返回观察类型。
6. R生成JSON数值时先把整微USDT格式化为十进制token（例如17.528902），再用原canonical序列化；必须读回原token→atoms==R。不得用f64乘回atoms作为事实；现有策略浮点只作与exact params的兼容比较。排除批准对象的公配摘要仍是原canonical算法，最终完整文件摘要另算，不能循环self-hash或混用。

解析调用图不可成环：`from_raw`内部先 `parse_money_tokens` 得六金额，再把该结果/phase/raw批准wire交纯 `check_percent_parameters`；后者不回调from_raw/for_native。`for_native`调用该相同parse/check结果并生成opaque批准，`for_live`在其上核attempt/clock；Python likewise由纯小叶接收已解析参数，不回调control.parameters。legacy仍原金额规则，不统一收紧其原指数金额格式；新bps/duration拒指数token。

静态算例（非当前账户）：K0=87644512986227323800、n=2000，未取整值17528902597245464760 atoms；R=17528902000000000000 atoms=17.528902USDT。P=−R+1不触此loss门，P=−R/−R−1触线；其他门仍可先拒。极小值floor=0、中间U256溢出、超过1e27、镜像差±1atom均拒，不修配金额。

### R25.3 历史首槽上下文与Python/native接缝（当前producer审计见R25.N）

**唯一方案：限定原reconcile首槽的stdin内部观察帧 + 独立opaque观察类型；不向公开JSON加第三种批准，不新增CLI开关。** 当前 `local_signer.reconcile_account:504–506` 的stdin为DEVNULL，这是实际需改接缝，不是假称已有帧。帧只提供人工核对/目标绑定，不含K0/R/max_loss，不是可交易批准或第二manifest；最终唯一批准仍在final公配的 `manual_restart_1d6a`。

**操作者输入来源（不是程序自填）：** 复用原受控evidence目录中的 `attempt-reserved.json` 作为当次人工安全事实的原始证据容器；由未来获准的操作者准备动作形成并只读签认，原 `--takeover-ref` 指向该证据所在的有限公开ID目录。读取位置固定为 `evidence_root/<takeover_ref>/attempt-reserved.json`，不加任意文件CLI、不读旧U表。此记录不是v2批准，不持现金、额度、最终公配摘要或activation发布指令；只承载SPEC R25.2/4已经要求的已核人工安全事实，不增第二人类批准/token门。它与实际launch-attempts目录不是同一目录，不能用原launcher输出的自报回执反向授权本次输入。沿原可信部署/owner/no-symlink/限长读边界；不得把“文件存在/引用ID存在”当事实已核。当前没有这份R25真实证据，本阶段不生成，未来缺它即RESTART_OCCUPANCY_UNKNOWN。此处新增的是原证据容器内的有限内部输入形状，不是新公共配置或第二候选manifest；不增加独立采集器/签认服务/命令。

该容器在本分支固定输入形状为 `schema_version="btc5m-restart-safety-facts/2"`、`takeover_ref`、`old_run_id/old_risk_window_id/old_authorization_ref/old_candidate_digest/old_activation_sha256`、`account_identity/deployment_id/asset`、`declared_orders`、`not_before/expires_at`、`known_entrances_not_concurrent/old_loss_latched/other_hard_stop/occupancy_known_clear`、`funds_ownership_confirmed`、`source_evidence_sha256`、`startup_settlement_evidence`。source_evidence_sha256为非空有序数组，每项精确 `{path,sha256}`，path仅允许原受控目录内相对路径；逐项读回相同、无重复/越界，供资金归属/旧提交人工核对溯源，不是付款事实。新增完整对象的schema/producer/定位/限额以SPEC R25.2a为唯一合同；同路径跨两个source清单若hash不同拒绝，Python累计源文件上限不因清单不同翻倍。安全文件须原canonical+LF且≤49152字节、集合≤32768、整帧≤65536，native由完整safety_facts重算同一SHA；v1/超限拒绝，不截断或忽略原字节差。安全bool必须是明确人工输入的true/false且与当前guard/旧审计已知事实无矛盾；未知不能补true/false。`funds_ownership_confirmed=true`只表达R24沿用的人工归属信任，不替代native逐单/链上到账事实。缺失、超期、旧loss_latched=true、其他硬停或已知Unknown/在途均拒；未获准形成真实证据前不能运行。

`_main` 在同一次原AccountLock内，读原guard与old_activation字节、实际候选身份、上述安全事实和公配意图及原有序声明；逐项核目标/账户/部署/old SHA及新ID不同于旧ID。这里产生 `RestartObservationIntent` Python不可变内部对象（仅准备分支可构造），不用 `_stopped_window` 旧自动恢复分类替代人工安全核对，也不套U公式。固定当前公配与候选字节，不运行账户认证。该步骤成功才调用原 `prepare_account` 第一槽。

| producer → consumer | 精确载体/验证 | 拒绝点与不可越权保证 |
|---|---|---|
| `_main` → `prepare_account` | Python typed意图：旧target、account/deployment/asset、有序声明、新run/window/auth/attempt、候选identity、intent_sha256、安全证据sha及上述准入有效期 | 新政策不允许从现有final重新变成intent；不重采K/换ID；人工材料与已知反证冲突早拒 |
| `prepare_account` → `local_signer.reconcile_account` | 新内部keyword `observation_intent`；只允许目标路径 `account-read-config.json` → 同目录 `reconciliation-pass-1.json`，意图5键/无loss/无批准；帧含 `kind="btc5m-startup-observation/1"` 及上行绑定，安全证据的完整已校验输入和SHA | keyword不暴露公共argv/env；第二槽不接受该参数，输出名/受控路径/candidate pin仍原规则；stdin pipe一次有界JSON≤65536字节、EOF，无第二帧/尾随字节 |
| pinned `btc5m_reconcile::run` → opaque `RestartObservation` | 新政策intent才从stdin解析帧，核无重复/未知、文件与frame intent_sha256、固定目标/账号/声明/准入时限；原argv声明必须exact有序相同 | 无帧/畸形帧/TTY/非首槽命名/错误target拒；final和legacy收到帧拒；直接CLI无帧不能以意图采集，入口无通用skip-check |
| native →原RunContext | 新字段 `restart_observation: Option<RestartObservation>`，与 `restart_approval`互斥，confirmation必须None，budget_atoms仍B；原一次性slot claim后核实际identity | `RestartObservation`不实现From/Into RestartApproval或ControlledLiveOptions；字段私有；构造函数只接受ValidatedObservationRequest，不接受余额/K；非首槽为None |
| 原account/history →观察结果 | 原 `read_runtime_account_observation(None)`、全页/逐hash终态/净份额、官方经济结果全部运行，再经R25.3a唯一有限核验入口取得当前库存/历史实付资格 | 观察类型不调用risk_allowance/opening_cash(ApprovedK)，不设置预算确认；缺实付、未知单/部分分页/未Final/未结算/占用/挂单仍失败，不从claimed_win推到账 |
| 首槽回执 →Python物化 | 原projection/read_only/complete/原exit0 + frame/intent/safety摘要的严格内部准备回执；保留原account/observation字段 | 首槽complete仅表示事实完整，未执行批准K比较；不能被preflight/第二槽/seed视为final准入 |

跨语言帧采用精确闭合对象 `{kind,intent_sha256,safety_facts_sha256,safety_facts,binding}`；binding精确为 `{run_id,risk_window_id,authorization_ref,attempt_id,candidate_identity}`，candidate_identity仅原binary_sha256，旧target/账户/声明/部署/时限由safety_facts完整嵌套取得，重复语义若出现别名拒。新ID沿原short-ID规则，attempt_id=run_id，全部有序声明原样；各SHA是64小写hex。intent_sha256是实际account-read-config文件字节SHA；safety_facts_sha256是原输入证据文件字节SHA；帧本身canonical+LF后得到context_sha256，帧内不含自身摘要。native校验原文件与帧hash、原argv声明和实际trader身份；安全证据非可信文件认证签名，其来源信任仍是原受控部署的操作者，不能宣称防恶意本地owner。

首槽projection仅新增一个**reconcile内部**顶层 `restart_preparation`，精确键集 `{phase,approval_cash_checked,intent_sha256,context_sha256,safety_facts_sha256,settlement_set_sha256,settlement_facts_sha256}`，固定phase=`OBSERVATION`、cash_checked=false；原账户/观察/block字段不改名。第二槽该对象精确键集 `{phase,approval_cash_checked,verified_evidence_sha256,public_config_sha256,settlement_set_sha256,settlement_facts_sha256}`，phase=`FINAL`、cash_checked=true，摘要对应final A和当次重验事实的绑定；legacy完全无此对象。两阶段上述精确键集还各加必填`settlement_facts`（SPEC R25.2a完整事实对象，≤32768字节），由native当次生成；两个摘要均用其规定canonical+LF算法，Python重算并拒不符。三种形状用strict reader分流，未知/额外/缺键拒，不改全局reconciliation-read.v2其它既有字段，不把这个对象加到live wire。首槽false不是ACCOUNT完整性false，不得被preflight误当批准比较已通过；最终preflight必须读到FINAL对象和同一v2，intent结果不适用。launcher核原首槽字节及frame/source摘要，最终输出准备记录包含它们，再由verified_evidence摘要绑定到A/canonical candidate；不靠native重复伪造安全bool。

**缺loss时不得制造AppConfig/RunParameters占位值。** 当前native先 `AppConfig::load_controlled`，其StrictJson:989要求loss；该load不能原样用于首槽。新增 `config/startup_observation.rs` 的 `RestartReadSettings::from_raw`：先复用StrictJson重复键/秘密拒绝与原固定网络/策略/cap等共同检查（有界提取共同验证，不传公共跳过bool），再用原配置类型解析账户读所需network及原非loss输入；返回**无strategies.loss、无RunParameters、无交易开关能力**的专用read settings。Python在受控文件读时核final≤131072、安全≤49152、帧≤65536；native首槽stdin限长读到65537字节即拒绝，目标raw在R25严格schema/数组解析前再核同字节上限，不能以重序列化后变小接受超限输入；legacy原文件入口规则不借此改变。普通 `AppConfig::load_controlled`、`RunParameters::from_raw` 和main仍拒意图；不能先补20/0反序列化再删除。

原 `PredictFunClient::new` 实际只消费network/API key（`predict_fun.rs:613–642`），原 `PredictFunTrader::new` 消费signer/account并初始化原slot（1268–1304）。将这两个构造器的共同初始化有界提取为私有 `client_from_read_inputs(network,api_key)` 与 `trader_from_read_inputs(client,signer,account,context)`；正常new委派同义初始化，输入/错误/slot语义不变。首槽专用 `ReadOnlyRestartReader::new(RestartReadSettings,RestartObservation,原凭据输入)` 调用相同初始化，但context无confirmation/approval，外部只暴露 `observe()`，不暴露内部PredictFunTrader/OrderVenue、签单/发送或转换为Broker。仅原reconcile入口能调用这个窄factory，main不读取该stdin协议/不接收ReadOnlyRestartReader；原场馆认证sign-in属于读取准备，不等于下单签名。

**事实完整判定不能现金自等。** `startup_history.rs::explain_positions_mode`保留原逐token/官方循环；R25首槽和final/seed未commit冷分支只产经济候选、explained先为false，不调用原opening_cash_matches或空cleared的all来给付款资格。随后runtime_claims在原当前库存/closed/generation核对后、构造observation及stage_history之前薄委派R25.3a：完整声明Final净量、官方结果、缺失REST token链余额及所有正兑付实付核清才形成本次opaque事实；再合取原空REST仓位/挂单、资金归属签认、Gas/身份/路由/硬停规则后设置explained。零兑付仅原经济零结果及库存规则，不冒称burn；正兑付必须burn与实付腿同时成立，不能二选一。legacy/R24/runtime的原cleared/现金/错误优先级不变。第一槽只未比较尚未批准的K，固定approval_cash_checked=false；第二槽及seed必须另核批准K和当次重验摘要，不能用首槽true或余额自等顶替。

### R25.3a 历史private付款算法受限typed入口（严格功能保留，非本轮准入）

**最小选择/精确替代。** 不重建付款算法：新增私有子叶`src/service/predict_fun/account/runtime_claims/startup_settlement.rs`，作为`runtime_claims`的child，依法访问其private `ChainRead::prove_cash/cash_census/redemption_leg`及ancestor `ChainRead::call`，不把这些函数改pub、不复制算法。仅调用原已允许RPC方法；指定付款块的一个span=1区间，不查付款到今日间隔。此处和SPEC R25.2a取代V1.46 R25.3“path/hash即可支撑逐token事实”的隐含假设、R25.7 runtime_claims只读限制及R25.3/4仅首槽可取得证据的缺口；旧一般runtime读取/lag/cash proof算法与原R24/非目标行为不变。run4378的原BLOCK不因此追认为通过。

**唯一网络核验入口（planned，owner为新子叶）：** `verify_startup_settlements(chain: &ChainRead<'_>, request: &ValidatedStartupSettlements, history: &HashMap<String,U256>, explanation: &ExplainedPositions) -> anyhow::Result<VerifiedStartupSettlements>`，async、可见性仅`pub(in crate::service::predict_fun::account)`。参数全显式，不从env/磁盘/全局找请求；history为当次原完整Final净量，explanation为当次原官方经济结果。两个opaque类型字段/构造器私有，无serde反序列化“Verified”、无bool跳过/自由CashAnchor/自报现金入口。共用纯`bind_startup_settlements`只供manual_restart的v2解析及observation帧解析，先核SPEC精确schema、外层scope/attempt/声明/部署/合约和集合大小，形成Validated而非Verified；真正资格只有上述async入口能产生。request内部阶段为封闭Observation或Final{expected_facts_sha256}，前者只能由首槽帧生成，后者只由同raw完整v2生成；Final缺摘要不能以None跳比较。原bin getter只暴露封装的RestartReconcileRead，不公开内部证明类型字段。仅`closed=None`、当前context为目标R25 observation或v2 Startup、且原同scope历史尚未commit时调用；runtime `closed=Some`、legacy、非目标不触发新历史读。若后续调用仍closed=None但原startup_history已合法commit同scope，沿原cleared基线规则，不重复核旧付款。由startup_history增加仅内部`startup_proof_required()` accessor复用原check_history_scope并读取原committed状态；不新增布尔latch/预填commit，不允许pending充committed或异scope缓存跳过。前两槽及seed的三个独立冷context初始都未commit，必须实际执行。目标标记缺请求必须拒绝，不退legacy或切runtime。

**输入到真实调用的闭包：**

| 环节 | 精确owner/载体/动作 | 不能替代的核验 |
|---|---|---|
| 原producer→安全材料 | 操作者汇编原兑付记录与该tx公开收据导出；原安全文件新增SPEC完整对象，sources路径只按原受控边界读取/hash，固定单集合 | 文件自报/官方payout/成交receipt都不是付款；缺真实locator拒绝，不新建采集器 |
| Python→首槽 | `_main/prepare_account`冻结安全v2及集合；原observation_intent→同一首槽stdin完整safety_facts | 集合canonical+LF≤32768、安全文件≤49152、整帧≤65536；Python纯小叶schema校验，不认证/查链 |
| 帧/唯一final→RunContext | observation解析和v2 percent解析共同调用纯binder；请求存于各自opaque对象内部，原slot只消费一次 | final中的完整startup_settlement_evidence与首槽逐canonical字节相同；main仍只给同一RestartApproval到RunContext/options，不加公共输入或第二stdin |
| 原native冷读→新子叶 | `runtime_claims::read_runtime_account_observation`在原current position/closed/generation核验之后、observation/stage前，取显式context请求，调用唯一async入口 | 所有原账户腿先按原优先级完成；逐token官方/净量完整后再核历史实付；不构造伪RuntimeClaimInventory/closed Some |
| 新子叶→原prove_cash | 下列固定锚点与同组targets传原private函数，`other=[]`；返回后必查主payout及每个claim都存在/locator exact | 原算法允许无payout返回时，wrapper仍拒；不得复制旧算法或只声明“复用证明器” |
| 结果→bin/seed | explained只能在Verified及原安全谓词都成功后true；bin用下述一次性输出捕获返回内部准备回执；seed直接在同一次调用核final事实摘要 | 不修改公共AccountSnapshot/OrderVenue/venue wire；seed不得靠首槽complete或缓存成功，任何失败不stage/commit |

**真实锚点/调用顺序（每冷消费者全部重做，不复用前槽RPC）：**

1. 从当次history的全部非零净token和原official/claimed_win构造需要核清的集合；≤32个净token，其中全部正兑付与request.entries精确一一匹配，≤16，按token数值排序。官方Unknown/不Confirmed、缺condition/ordered pair、净量或payout差1atom即拒；官方零结果不造payment。先显式调用原`chain.token_identity(market,token)`核registry/condition/ordered pair，再通过原`chain.position_balance(market,token)`补核REST缺失token（它本身仅读balance，不冒称已核route），正兑付余额须0，零兑付仅原0或精确净量的无价值残留；原REST非空仓/挂单仍拒。绝不把余额0当burn。组数/条目在首个历史请求前固定，期间不能增补locator/分页搜索。
2. 对每个不同付款块b串行：用原`trader.rpc(eth_getBlockByNumber,[b,false])`及b−1取得number/hash/parent/timestamp，右hash=locator、左hash=右parent，左右timestamp单调且right.timestamp≤原当前固定block.timestamp、b≤原当前固定block.number。构造两个仅本子叶内部的历史`ChainRead{trader,block:number_hex,hash,timestamp}`；分别调用原`call(USDT,TokenRead::balanceOf(owner))`取真实左右余额，连同实际identity构造CashAnchor。读不出archive余额、链/route/端点矛盾或b=0拒绝，不能填当前collateral或人工数。原当前chain identity核验保持，不新增端点/credential。
3. 同b组按token排序首项作CashTarget，其他用唯一market_id作claims id（全组拒重复market/condition/token），`claims=[(market_id,CashTarget),...]`、`max_extra=组长−1`、`other=[]`，实际执行`chain.prove_cash(&left,&right,&first,&[],&claims,max_extra)`，组timeout仍20s。target.quantity来自原净量、target.payout来自原官方计算；传的是原当前chain（派生读仍按原固定当前块），census明确由左右b−1/b限定历史header/receipt读取。getCollectionId/getPositionId为原确定性派生读且需registry/condition对上，原付款block再canonical核验不省。没有其它现金legs来源时不发明other；原UNATTRIBUTED_CASH即拒。
4. 查返回主payout Some、claims的id集exact，逐个FillCashLeg的tx/block_hash/block_number/log_index/incoming/atoms都与locator和expected相同；transaction_index从指定block header的tx列表定位并核原receipt identity（必要重复读指定header，只计预算，不搜索其它块）。同组所有指定付款必须在原完整census内，不以bloom命中当实付，bloom未命中却无payout拒绝。原成功receipt、redemption/owner→redeemer份额、redeemer burn、CTF→redeemer→owner USDT及token派生均必须成功；不支持route不改算法求绿。最后重读左右header核same canonical身份/父关系；跨await发现矛盾仍拒绝。
5. 所有组成功后构造下述事实对象/摘要；第二槽及seed在此比较final.startup_settlement_facts_sha256，不等拒绝，首槽只输出实测摘要。结束再核request有效期/实际context身份及原当前固定块合法性，不给历史付款新的当前freshness。返回Verified仅供本次read设置explained/准备回执；旧claim只作资格，不写新cash income，原stage/commit顺序保留。seed对同final再独立走完整调用，开账K0/B/R规则不变。

**累计预算如何执行（不是第二证明平台）。** SPEC R25.2a是唯一数值表；新子叶以单个`STARTUP_PROOF_BUDGET` task-local scope覆盖一次verify future，仅保存计数/字节/截止，不携带批准、K或跨读成功状态；组间不重置。`account.rs::rpc`仅增加调用前计数和“active时限长解码”的薄委派，计数发生在synthetic和真实HTTP分支之前；inactive仍执行原response.json/decode_rpc_reply。active decoder在原client的`Response::chunk()`循环逐chunk checked累加（现reqwest无stream feature，不调用bytes_stream或加feature），超单响应/累计字节立即拒绝，不先response.json/bytes全收完；用现有reqwest能力不增依赖。synthetic成功result Value按原synthetic分支语义经相同受限字节计量/严格JSON解码/各方法累计充账再返回；不伪称它天然带HTTP JSON-RPC envelope，不为回归新增普通synthetic解码规则。真实HTTP仍走原decode_rpc_reply；两分支均不绕scope，原synthetic错误原样失败。headers/候选tx/批单收据条目/日志的累计充账在子叶active decoder逐方法检查；重复header响应计header/请求/字节，候选tx只在每组初次右header唯一清单充账，所有batch/single日志均计；原cash_census内部限额/错误仍继续。预判已知交易数超过剩余额度即不发batch/singles；并发共享checked计数拒绝新增请求，取消/失败不退款。60s总timeout和原300s/900s/更严seed/clock门取最早；scope不能外扩到普通runtime或重开后续组以续预算。它是本次有限读取的计数器，非全局writer/census/runtime服务。

**准备回执的取得途径。** 不向`RuntimeAccountObservation`或公共venue添加字段。新子叶提供内部one-read `capture_startup_settlement_receipt(read_future)`，仅捕获上述Verifier当次生成的opaque事实（沿现有capture_fill/cash的有界future输出模式）；无预填成功值、无跨调用缓存。`RestartObservation`的只读reader及`RestartApproval::read_for_reconcile`两个目标专用wrapper调用原account snapshot future并返回`RestartReconcileRead{snapshot,receipt}`，wrapper拒绝“成功snapshot但无匹配receipt”，bin只消费封装getter。输出collector不传输入/批准，request仍显式由context进入Verifier；main/seed不需collector，在原account cold read中直接比较final摘要，证明缺失即该读失败。可见性只为原bin必要opaque wrapper，不暴露通用prove_cash/read-any-block。回执getter只读schema/hash，不能构造Verified或转成交易批准。

### R25.4 历史同次双槽、物化、摘要与时钟（非本轮实施清单）

沿SPEC R25.4的原锁→read1→materialize→read2→preflight→activation读回→精确guard CAS→至多一次controller→原seed。状态只在原一次调用栈与原证据目录，不新增持久状态机/服务。

| 状态 | 输入/允许动作 | 成功后的唯一下一步 / 失败处理 |
|---|---|---|
| IntentBound | 5键意图、安全事实、原guard/activation、candidate和ID已核 | 首槽一次；任何错误0账户读/activation/CAS/controller |
| Observed | 真native exit0、完整首槽原字节、读数K0 | 校验B、派生R；失败不次读。不能采用exit4或重试刷新K0 |
| Materialized | 一次冻结started/deadline、final/v2与原证据摘要 | 受控目录create-new+fsync+读回；失败STOP，不覆盖/重开ID |
| Verified | 第二原native独立读、final参数及exact业务事实/K0一致 | 原preflight；任一漂移/过期STOP，不第三reconcile |
| Handoff | 全部preflight通过且当前旧guard/activation/candidate仍exact | 原activation原子发布读回→guard全记录CAS一次→controller≤1；未知保留真实阶段，不补发/回滚 |
| Seeded | 原seed启动读核同K0/完整事实/批准与时限 | 原baseline=K0，budget=B，loss=R，旧claim credit=0；失败停止不再dispatch |

物化算法：令I为经原canonical冻结的意图JSON（启用live switches/去controlled_paper必须在I冻结前一次完成，不能首读后变化）；K0取首槽collateral，B和rate由I来。验证首槽原文件SHA和返回projection一致。T为冻结到**毫秒UTC Z**的当前物化时刻，须 `not_before≤T<expires_at`；deadline用checked `T+duration_seconds`。公配F0只在I的 `strategies.limits` 加派生 `max_loss_usd`，其余键/类型/值不变。`h_public=SHA256(canonical(F0))`，构造严格v2 A（其public_config_sha256=h_public），F=F0加A，`h_full=SHA256(canonical(F))`。原写文件约定末尾换行必须与既有身份算法一致：公配identity用原canonical不带LF，首槽原文件/安全原记录/原native回执的证据SHA用实际文件字节含LF；记录两种摘要的用途，禁止用“全文件SHA”含混替换canonical身份。写出后重读逐字比较最终约定字节并重算两摘要。

沿原 `attempt-reserved.json` 输出证据增加 `restart_preparation` 内部记录，不改live wire顶层：其内容为intent文件原SHA、stdin帧原SHA、安全事实原文件SHA/来源清单、首槽原回执SHA、settlement_set_sha256、settlement_facts_sha256、候选identity/旧guard全记录摘要/old_activation原SHA及I到F允许差异。物化将完整startup_settlement_evidence逐canonical字节复制到A，并将首槽事实摘要写A.startup_settlement_facts_sha256；不得只复制sources或声称“相同摘要即可恢复输入”。`verified_evidence_sha256` 指向这一**物化前已形成的准备记录**的原字节SHA，记录不包含A/F完整摘要，避免循环；F/第二槽摘要在原后续attempt/dispatch证据中写出。原安全事实输入目录与此次输出目录严格区分。该输出在首槽后create-new一次，原launch:432的同名输出在R25改成只读核此前记录，不第二次create/覆盖；legacy仍原顺序。最终批准/证据/配置任一缺失不从金额/时间倒推补写。

跨槽可计算比较：`strip_approval(strip_derived_loss(F)) == I`按canonical字节等价；controlled_run五键、非loss策略、B、mode/duration、目标/声明/账户/部署及candidate全部exact；额外差异一律DRIFT。业务比较复用 `_account_facts` 的claim/settled排序但不去重，逐item/净量/现金/Gas/空仓挂单/声明相同，`positions_explained`两槽均必须true，不因旧函数排除此键而容忍false。允许差异只为观察时间/各自合法block range、各槽配置摘要、phase/approval_cash_checked；不得忽略业务字段漂移。reader第二槽实际重新构造冷context并发起原读取；不能复制回执、复用首槽现金作为新的读取结果。

第二槽native先经`RestartApproval::read_for_reconcile`包装原一次account future取得当次完整receipt，重算集合/事实摘要并核A.startup_settlement_facts_sha256；随后必须在 `verify_read` 后显式调用新 `verify_final_read(approval,params,snapshot,now)`，执行opaque批准的identity/time/attempt/声明/params绑定及 `bind(Opening{collateral:snapshot.collateral_atoms,budget:B,...})`；不依赖claimed_win非空或原cleared分支恰好调用opening_cash_matches。现金差1atom、无cash、过期/身份错即native非0，只有该比较真实成功才写FINAL/cash_checked=true。Python再独立比较两槽事实/全部绑定，不能以自己检查K0替代这一native比较。

时间规则保留原更严值：每槽原subprocess timeout≤300s；`not_before≤now<expires_at`，等于expires拒；`T≤read2.start≤read2.finish<deadline`，且read2.start≥max(本槽派发起点,read1.finish)；首槽start≥其实际派发起点、finish≥start；回执finish不得在未来，preflight年龄0..900s，原 `_restart_fresh` 更严核验继续，不扩大允许时差。第二槽与seed K0±1atom都拒；账务/资金归属/时钟不明STOP。不把block hash不同视漂移，但各自chain/head单调及原固定block范围必须合法。一次尝试任一步失败均不重采K、不换ID补发，不清actual loss latch。

### R25.5 历史mode/duration/deadline接线记录（已实现部分不重做）

公开配置为唯一意图：supervised整数1..21600s，unattended整数1..86400s。原shell只传已有参数；首轮DRAFT显式 `--operations-mode supervised` 与公配supervised/21600相同，2000bps=20%。不在shell硬编码21600、不添加自由duration CLI：1小时=3600秒、6小时=21600秒、24小时=86400秒；24小时只可unattended，合法值仍须另获生产批准。

`btc5m_launch.build_parser` 的mode默认从unattended改为None表示**未显式提供**：未提供时从公配生成，显式值须exact一致；对旧无controlled_run路径保持原unattended默认。复用prelaunch-4369/root.patch时，shell的原默认unattended仍是原legacy行为；R25命令必须显式传公配mode，公配supervised与shell默认实际传来的unattended冲突要早拒，不能偷偷覆盖任一方。run/window/auth固定后沿原argv传递，不改ID语法。

`identity_windows` 对v2不从launch(now)重新算开始/截止：读同A.started_at/deadline_at，并核duration/mode/argv一致；`launch`、activation.not_before、live-context.started/deadline和controller_arguments保持这两个值。`btc5m_control.run_live:2030–2033` 现由deadline−duration导出effective_start并保留 `EFFECTIVE_START_SKEW_SECONDS`，R25仍核该原更严skew，不把第二读耗时用新skew放宽；迟到超原skew即拒，不承诺任意300s准备都能启动。允许的准备耗时计入已冻结期限，不补满6h。

controller在读同final时调用v2校验，核 `effective_start==A.started_at`、deadline/mode/duration/参数及新ID；原 `started_boot` 是controller入口boottime，R25用checked `effective_boot=entry_boot−(entry_utc−A.started_at)` 把已消耗时长计入原supervise。负差/回拨/不可表示即拒，不夹值；原supervise到deadline等号先发停止，不再ACK/新发送。Rust main原 `--controlled-started-at/--controlled-deadline-at` 两值来自该context；`for_live`再核公配A与run/Options，params budget/loss原字段传入，不能仅送trader侧。

原 `ControlledLiveState` 的elapsed截止已按 `now.elapsed_ms+(deadline−now.utc)`生成剩余期限（`live_control.rs:1256–1259`），复用而不改生产风险逻辑；UTC到deadline或elapsed到原边界任一先到均停止。准备后不得重设duration，暂停/回拨不能给新期限；clock错误、原更早stop/expiry继续拒绝，无自动续期/重启。native普通ControlledRun的原更严检查保留；新增测试必须证明晚派发只能少运行，不能用新政策放宽任何旧时限。

### R25.6 历史账户baseline、PnL与审计（迟到旧流缺口见R25.N）

最终 `for_live(raw,declared,run,window,auth)` 冻结一个opaque批准，main现有 `run_context.restart_approval=approval.clone()` / `options.restart_approval=approval` 保留；RunContext观察字段显式None。main在所有配置分支之前检查新政策标记：Intent一律拒绝，Final若无显式受控live上下文也拒绝，不能经 `None => AppConfig::load` 进入非受控交易路径。seed原启动快照、完整性/positions/Gas/identity、seed_cash、baseline写入及history commit顺序不迁移。`seed_cash` 对v2核K0/B/有效期/绑定，原options实际loss必须已等R；旧claim全在K0，`opening_claim_cash=0`，不把旧claimed_cash放新I。预算仍B，不因K0不等B产生期初盈利。

Python `_cash_snapshot:1205–1208` 的旧 `cash>sum(old_claims)`不是R25资金公式：新分支只核K0>0、B≤K0、逐单到账/归属完整及原Gas，不用历史claim总和封住当前现金；legacy分支保持原检查。不从 `cash−claims` 倒推新B/K0，不删除native到账校验。

仅在原完整有效账务 **D≤B**、所有checked加法有效、归属/mark/claim完整域：预算现金=B−D+I，P=net_pnl=I−D+V，账户权益E=K0−D+I+V，故P=E−K0；D=I=V=0时P=0。源码cash确有saturating_sub；D>B为原AccountingStatus::Conflict→FACT_CONFLICT，不套恒等式、不改成无限复投/取消原保护。费用沿原net cash/net inventory一次计入，预占不是额外损失；pending claim价值不是现金；缺mark为原Incomplete，不按0/旧价放行。Gas仍原BNB独立预算，不编造USDT成本。

R通过原 `RunParameters.loss` →Broker options→ `project_window` → `refresh_live_risk`；Complete且P≤−R等号触sticky LOSS_LATCH，原 `check_locked/with_send_permit` 锁内再核和真正首次poll不动。先合法候选后触线必须0新RESERVE/签名/POST；已发Unknown保占/tombstone、晚fill继续入账，反弹/配置重读/新批准不清旧latch。

审计最小闭环留在原文件：final公配与v2读回K0/bps/R/B/mode/期限/版本/安全证据SHA，原两native回执及准备摘要，原STARTUP baseline，原public_config_identity/candidate_digest，以及真实net_pnl/LOSS_LATCH/ended。`public_config_identity.initial_cash`仍预算B，原cash/nav是预算账不是全账户K0；不增加所有配置到live事件顶层，不新增事件服务或扩公共AccountSnapshot/OrderVenue。审计完整性由final与原started/public-config/回执/STARTUP事件交叉读回，缺任一绑定拒签收，不从展示17.528902反推K0/rate。普通legacy合法流继续可读、不回写历史。

### R25.7 历史Implement allowlist与G3（不授权本轮修改）

行数为本卡对当前物理文件实测（含空行/注释/同文件测试），不是HEAD旧值或增长许可。新增叶均≤1200。所有路径仅限下表指定符号/职责；未列生产文件只读；不删除断言/测试凑数，不做全文件格式化。最终需独立Validate实数行数/delta。

| 文件（BOT相对，ROOT另标） / 开工行数 | 实际缺口及唯一允许改动 | 最小覆盖 / 最终边界 |
|---|---|---|
| `tools/predictfun/btc5m_startup_equity.py` 新 | 纯意图分流/checked整数/v2/物化字节与摘要、时间/绑定校验；共同非loss验证私有helper | D25-01/02/05/08，≤1200；不读凭据/联网/启动进程 |
| `tools/predictfun/btc5m_launch.py` 1649 | `build_parser,_main,prepare_account,_restart_approval,_restart_binding,_restart_fresh,_cash_snapshot,preflight,identity_windows,launch`：有限安全事实读、观察帧→read1→一次物化→read2，冻结时钟/原证据；原lock/CAS/activate函数不改算法 | D25-03/04/05/08/10；新增算法归小叶，父≤1900 |
| `tools/predictfun/btc5m_control.py` 2314 | `check_fixed_values,parameters,run_live`薄调用小叶/最终校验、effective_start/boot；`LIVE_PATHS`登记新生产输入 | D25-01/05/08/09；父≤2400，不塞入新平台/整段schema算法 |
| `tools/predictfun/local_signer.py` 719 | `reconcile_account`增加内部typed keyword/受限首槽路径/有界stdin帧及原timeout；原凭据构建/读取逻辑不改 | D25-03/05/10，≤1200；四pin此阶段不写真实共享选择器 |
| `src/config/run_parameters.rs` 246 | 五键字段、原raw整数token、封闭phase/Intent、checked derive与final参数验证；普通from_raw拒意图 | D25-01/02，≤1200；不改RunParameters现有六金额字段 |
| `src/config/startup_observation.rs` 新；`src/config.rs` 1464 | 新叶保存RestartReadSettings/专用readonly raw入口；父注册，StrictJson共同固定字段验证有界提取/委派；普通load_controlled仍严格final | D25-01/03/05，叶≤1200、父≤1550；严禁补假loss反序列化 |
| `src/service/predict_fun/account/manual_restart_1d6a.rs` 1009 | 原RestartApproval内部RiskBasis、parse/for_native/for_live/check/bind/seed_cash分支；注册下两叶与原测试迁移；旧risk_allowance保留legacy | D25-02/04/05；父≤1200；现610–1009测试整体原样移入下列tests叶后再增，不复制SHA算法 |
| `src/service/predict_fun/account/manual_restart_1d6a/percent.rs` 新 | v2 wire精确键集/绑定/时间及百分比风险接口；调用唯一整数derive | D25-02/05，≤1200 |
| `src/service/predict_fun/account/manual_restart_1d6a/observation.rs` 新 | opaque观察请求/事实类型、帧校验、ReadOnlyRestartReader工厂及纯事实合取；不得生成RestartApproval | D25-03/04/05，≤1200 |
| `src/service/predict_fun.rs` 2311 | `PredictFunClient::new/PredictFunTrader::new`共同初始化有界提取并委派；新readonly factory调用同一构造核心，父不加交易/风控判断 | D25-03/10；父≤2400，所有正常构造/slot原行为回归 |
| `src/service/predict_fun/account.rs` 2520 | RunContext只增observation字段和原slot互斥/identity薄委派；`rpc`只加新子叶active预算/限长响应/synthetic计数薄委派，inactive沿原；账户读取/分页不迁移 | D25-03/05/10；父≤2540，所有新增计数/解码算法归startup_settlement叶，不能借此更换RPC client/method/端点 |
| `src/service/predict_fun/account/startup_history.rs` 843 | `explain_positions_mode/claimed_cash_matches`同语义位置委派R25未commit经济候选态（未核实付先false）、增加startup_proof_required内部scope accessor，保留官方循环/旧cleared/commit及其它路径 | D25-03/04；≤1000；不能用runtime开关或空claim集合绕过新子叶后置核验 |
| `src/service/predict_fun/account/runtime_claims.rs` 1138 | 只注册下述child、原冷读在当前核验后/stage前从显式context取typed请求并调用唯一入口/消费Verified，不改变原prove_cash/census/redemption算法/可见性、runtime else或closed owner路径 | D25-03/04/05/10；最终≤1200、相对main净增≤62，新增非薄逻辑必须在child，独立Validate查精确接缝而非仅看净行数 |
| `src/service/predict_fun/account/runtime_claims/startup_settlement.rs` 新 | 唯一schema/binder/opaque输入输出、固定历史锚点取得与原private证明调用、累计budget/active Response::chunk解码、one-read输出捕获；非通用证明API | D25-03/04/05/09/10；生产叶≤1200；不复制算法、不新扫块/endpoint/依赖；测试独立子叶 |
| `src/bin/btc5m_reconcile.rs` 1069 | `run/verify_read/project/ExitOutcome`相邻读取分流、首槽专用read settings/reader及准备回执；final沿原for_native并显式verify_final_read；去新路径`.ok()`吞参 | D25-03/05；≤1200，新增纯验证归叶，不加CLI |
| `src/main.rs` 419 | 所有cfg载入分支前新政策phase早拒/受控final约束；原raw/for_live/RunContext-options赋值点核final与run clock绑定；观察字段None | D25-05/08，≤1200；不读首槽帧/接观察reader |
| `src/config/controlled_live.rs` 980 | `check_runtime_config`核v2 mode/duration/started/deadline/params，必要专用helper调用；opaque批准字段保持 | D25-05/08，≤1200；不加公用跳过参数 |
| `src/bot/runtime/live.rs` 2764 | `seed_predict`已有seed_cash接缝至多替换为v2同源绑定薄调用；可不改则不改，不迁移seed/账本 | D25-04/05；净增≤0、最终<3600 |
| ROOT `scripts/start-btc5m-live.sh` 156 / `tests/test_start_btc5m_live.py` 361 | 仅复用prelaunch-4369/root.patch原mode/run/window透传及同数组dispatch；R25调用明确mode。没有新自由参数/第二launcher | D25-08/10；只在未来明确授权的候选镜像实施，不运行生产shell |

**机械适配闭包：** RunContext结构字面量当前6处：`main.rs:237`、`btc5m_reconcile.rs:589`、`account.rs:1325,1901,2099,2109`；后3处已用 `..Default` 自动得None，前三处显式加None/首槽Some。本次不向ControlledLiveOptions或RunParameters加公开字段，因而无理由触碰 `live_control.rs` 2018行或 `live_control/tests.rs` 3598行的字面量。RunSettings当前无额外手写字面量；Implement新增的构造点须同等覆盖，若发现漏枚举先记录精确路径，不借机扩业务范围。

**本次已保全局部候选与精确差量。** 上表的“新”是相对BOT main的职责清单，不表示全部待从零实现。run4377候选已具备`run_parameters.rs`408 / tests125、manual父621 / tests470 / percent109五文件，143公开输入、ROOT两输入未改；原测试迁叶17023字节/SHA `f1dd62d0308534205cf2bbe61432184a0870d58caf3860968b9163c4e5ab72ff`及原开发自测保留。续接仅在这些候选基础增加SPEC两键/typed请求与新的有限proof子叶、首槽/物化/两读/seed等真实未完成链；不重新迁旧测试/重写整数公式/重跑不变旧全集，不编辑本卡提供的归档实物。本次Design未动这五文件。新proof叶及所有实际输入须加入原LIVE_PATHS/source identity；143不是最终完整总数。

**G3责任与迁移顺序（Principal本节裁定，独立Review仍必需）：**

- 1201–2400：launch负责原一次运维编排，增长仅薄分流/证据IO；control负责原公开验证/监督，增长仅最终校验/时钟调用；config.rs负责原配置载入，增长仅注册/共同验证委派；predict_fun.rs负责原client/trader构造，增长仅两个窄初始化提取/委派。算法先进入上述新叶→父调用→原消费者回归→重数行；超过各表上限、出现第二新职责或下次实质扩展前，先将对应验证/构造责任有界移叶，不允许跨2400后继续堆。Python测试launch1795、local_signer1217、live_events1442本轮原则不增长，新R25测试独立叶；不把“现存”视豁免。
- 2401–3599：account.rs本次拆分目标为观察请求/冷现金决策归manual_restart叶，父只字段/slot薄接线；顺序为先opaque接口及纯校验→原slot薄接入→原history委派→read/read/seed回归。
- 本次冷proof补充：runtime_claims为1138行常规范围，本次注册/委派后≤1200，不得塞解析/锚点/预算算法；新增生产/测试叶各≤1200。account.rs的2520行架构例外仅增加两职责内的既有接缝：slot字段及rpc到子叶的薄调用，总≤2540；先实现child纯schema/预算与旧prove_cash调用→rpc两薄委派→cold slot接入→原非目标/runtime回归→三冷读联通→实数行数审查。任何需要在父复制算法、突破边界或≥3600都停止；未来rpc scope/解码的内聚归属是此child，本次不迁移普通rpc/分页或拆整个reader。独立Validate必须证明inactive旧路径无新请求/预算/分类变化。live.rs本次目标为seed中批准/现金判定保持现有叶归属，父只调用/赋值；顺序先v2叶→options绑定→seed调用→baseline/commit回归。不是授权拆完整reader/账本。若父需要新增算法而非委派或突破本表边界即停交主控；未来拆分方向为account reader owner、live启动owner，各步独立回归，本次不执行无关迁移。
- 测试父 `tools/predictfun/tests/test_btc5m_control.py` 2621、`src/bot/runtime/live_control/tests.rs` 3598本次**零delta**，不借G3重构旧测试；新模块分别由独立Python测试文件及既有898行startup_history测试叶注册。≥3600任何源码/测试文件禁止增长，无Pascal具体豁免，达到等号也停。Design文档不机械套源码行数限制。

**仅测试allowlist（全为未来Implement，不在本Design创建）：**

- 新 `tools/predictfun/tests/test_btc5m_startup_equity.py`（≤1200）：显式复用原 `test_btc5m_launch.py::native_main` fixture及其原fake lock/storage/secret边界；不复制整个launcher/whole-native mock。
- 新 `src/service/predict_fun/account/manual_restart_1d6a/tests.rs`（≤1200）：原610–1009整体无删断言迁移及新v2/观察互斥用例；新叶 `percent.rs/observation.rs`可colocated单元测试但各文件总≤1200。
- 新 `src/service/predict_fun/account/runtime_claims/startup_settlement/tests.rs`（≤1200）：仅新子叶注册；原HistoryTransport/GroupTransport/clock/DTO fixture扩展放既有startup_history测试叶，生成raw headers/receipts/eth_call替身；生产cash算法必须实际执行，不能mock Verified/prove_cash。
- `src/config/run_parameters/tests.rs` 45：新增raw token/derive/final消费；新增bin入口测试留原 `btc5m_reconcile.rs::tests`，总文件≤1200；main已有test部分仅按需新增final拒绝测试，不造普通mock binary。
- `src/service/predict_fun/account/startup_history_tests.rs` 1068：仅扩现 `restart_entry_trader/install_restart_entry_context/restart_1d6a_fixture` 的v2/观察fixture，≤1200；原 `HistoryTransport/GroupTransport` 与clock/DTO重用。
- `src/bot/runtime/live_control/tests/startup_history.rs` 898：仅注册新 `startup_history/startup_equity.rs` 并暴露最少fixture（≤1200）；新 `src/bot/runtime/live_control/tests/startup_history/startup_equity.rs`（≤1200）承担原Broker seed/PnL/发送及ignored联通probe。
- ROOT原shell测试仅对应上表精确patch及受影响R25显式模式用例；原 `test_btc5m_window.py` 180、`test_btc5m_live_events.py` 1442、`test_local_signer.py` 1217只复用适用节点，新增断言放新测试叶，不改历史失败/断言。

`live_accounting.rs` 1486、`live_control.rs` 2018、`predict_fun/request.rs`264、`controlled/r16_fixture.rs`474只读复用，不在R25生产修改清单。runtime_claims本次仅按上表新增child注册/冷读薄调用，原V1.46“runtime_claims只读”在此明确取代，其它文件的只读边界不转移。不开放公共AccountSnapshot/OrderVenue，不改原HTTP传输/端点/依赖/旧错误优先级，不加stop reason；account.rs::rpc仅上表active限长解码/计数薄接缝获准。若原fake transport确缺所需DTO输入，在已列测试fixture叶扩，不自扩生产传输。

### R25.8 历史D25测试映射与前提（本轮N25未执行）

表中 `NEW` 为待新增的精确测试函数，不伪称已存在；`EXISTING`均已定向读到当前符号。可一fixture覆盖多编号，不加十套平台。所有断言由独立Validate在最终同候选身份执行，helper算例不替代原入口消费者。

| SPEC编号 | 精确文件 / 测试函数或原入口 | 核心断言 |
|---|---|---|
| D25-01 | 新Python叶 `test_r25_raw_shapes_and_integer_tokens`；`config/run_parameters/tests.rs::r25_raw_integer_tokens_and_phase` NEW | raw 1/2000/10000正控；0/10001/负/bool/2000.0/2e3/字符串/重复/未知/缺对键拒；18位B不丢；Intent不产RunParameters、final不降级；类型错0认证读 |
| D25-02 | 同Rust tests `r25_checked_floor_and_final_loss`，Python `test_r25_checked_floor_and_final_mirror` NEW | 算例17.528902、floor0、U256中间溢出、金额上限、非微精度、±1atom；R>B及R>20正控不夹值；actual params.loss exact |
| D25-03 | 新Python `test_r25_original_launcher_native_read_read_seed` →新Rust测试叶 `r25_entry_native_probe`（ignored，由Python显式exact调用） NEW；复用EXISTING `r24_entry_native_probe`组织方式但不改R24断言 | 同一次_main/同锁/同候选执行两槽real native account/history；观察前无K/R/批准，真完整exit0才物化；第二次独立冷读；read1错仅1槽、物化错无read2，无whole-native成功mock |
| D25-04 | 新Rust叶 `r25_seed_baseline_and_old_claims`、`r25_read_and_seed_atom_drift`；扩原 `startup_history_tests::restart_entry_trader` NEW | K0≠B、旧claimed非空、baseline=K0、opening_claim_cash=0/P初值0/commit后免重计；两槽/seed±1atom及资金歧义/未知hash/非Final/未结算/未到账/open/inflight/硬停负控 |
| D25-05 | manual_restart tests叶 `r25_observation_cannot_be_final_approval`、`r25_v2_bindings_reject_drift`；新Python `test_r25_final_bindings_and_no_fallback` NEW | main/for_live/seed拒意图/观察；RunContext与Options同一opaque批准/同raw；错schema/旧U键/身份/声明/摘要/候选/新旧ID/过期/重放/源变均拒，0U不作新政策编码 |
| D25-06 | 新Rust叶 `r25_original_broker_pnl_atom_boundaries` NEW；复用EXISTING `r24_apply_loss_fill`的真实ledger/mark装配方式 | 实际net_cash/net_inventory/claim→project_window：−R±1/等号、盈利抵后损、库存等值、费用、claim前后，D≤B恒等；D>B Conflict；未知/陈旧mark拒，不加K0−B |
| D25-07 | 新Rust叶 `r25_original_send_permit_loss_and_healthy_post` NEW；EXISTING原发送夹具 `real_adapter_rechecks_clock_stop_loss_deadline_and_attempt_identity_when_ack_returns`组织方式复用 | 原guard/ACK/check_locked/with_send_permit/transport首poll：健康恰1 fake POST；等号0POST、触线/硬停拒，mark 按普通末检完整估值判；反弹不解锁，Unknown/timeout不退占不重POST，晚fill计账 |
| D25-08 | 新Python `test_r25_mode_duration_and_frozen_deadline`；Rust叶 `r25_fixed_deadline_consumes_preparation` NEW；EXISTING `test_btc5m_control.py::test_preparation_time_counts_against_deadline`/`test_btc5m_window.py` | 两mode端点/超1秒/0/错token/argv冲突；None从公配、显式unattended不能覆盖；T物化固定、准备耗时/原skew/等号/暂停回拨/更早stop，0自动重启或延长 |
| D25-09 | 新Python `test_r25_audit_roundtrip_and_legacy` +Rust叶 `r25_producer_original_reader_roundtrip` NEW（probe输出真实producer流给Python原supervisor首次write→strict reader） | final/v2/两回执/STARTUP/source-ELF身份可追；effective loss=R、net_pnl同P；缺证/错loss/混合schema拒，legacy旧流可读不回写；不造假nav或加live wire顶层字段 |
| D25-10 | 同D25-03入口 +新Python `test_r25_entry_failures_preserve_single_handoff` NEW；ROOT原shell测试候选 | 原路径序列observe→materialize→verify→activation读回→全记录CAS→controller一次→seed；锁冲突/首失败/漂移/expired皆不发布，不误重采K；CAS/发布未知不补发，实际旧latch不被声明覆盖 |

**本次冷证据对D25-03/04/05/09/10的可证伪补充（NEW、未执行，不另建十套平台）：**

| 编号/具体接缝 | 正控与最小负控 |
|---|---|
| D25-03：新proof tests `r25_cold_paid_receipt_three_independent_reads`；原Python `test_r25_original_launcher_native_read_read_seed`→原planned `r25_entry_native_probe` | 三个全新cold context，非空正claim；transport提供真实形状header/bloom、batch+single receipt、历史balance/registry/derive原ABI，实际跑prove_cash/redemption_leg。记录每槽独立历史RPC：顺序仅observe/verify/seed，三次集合及事实SHA同、K0首次才出现；不得mock整个native/Verified/算法；零claim成功不能替代此正控 |
| D25-04：同leaf `r25_cold_paid_qualification_is_not_opening_income` +原Broker `r25_seed_baseline_and_old_claims` | 非零历史实付且K0≠B，原baseline=K0/P=0/opening_claim_cash=0，后续runtime观察不再发本集合历史RPC；仅官方payout/仅burn/仅余额0/receipt status0/无owner收款腿/USDT金额或inventory±1atom/到账route错均拒。缺batch/null/单batch矛盾、header parent/hash重组、archive余额缺失仍原typed失败 |
| D25-05：leaf `r25_cold_locators_and_bindings_reject_drift` +原v2/Python绑定用例 | 逐项变token、market/condition/YES-NO次序、账户/chain/deployment/合约、净量/结果/tx/block/index/log/source/SHA；漏/多条或重复cash leg、空entries掩盖正claim、old/new attempt重放、v1安全材料、partial final均拒；第二槽/seed只给hash不给完整对象失败，不回退legacy |
| D25-09：新Python `test_r25_cold_settlement_audit_roundtrip` +原producer/strict reader | 真native两回执携完整facts，由Python重算hash并读回final/准备记录/source/STARTUP baseline与candidate；伪SHA/缺facts/错锚点/源变/混合回执schema拒；legacy没有新增对象且旧合法流仍可读，不在live wire顶层加键 |
| D25-10：leaf `r25_cold_aggregate_budgets_fail_closed` +原Python `test_r25_entry_failures_preserve_single_handoff` | 每条SPEC预算端点及+1：17正claim/17付款块、33净token、输入字节、总tx/receipt/log/RPC/header/响应/时间；两个单组各自合格而累计超限仍拒，不能切96块或新scope续预算。read2缺付款/漂移时0activation/CAS/controller，seed缺付款则原controller停止且0新交易/补发；原actual latch照拒。unknown/unsupported neg/yield/wrapped/多indexSet/跨块route、未归属owner现金均拒 |

这些是离线transport替身上的**实际native付款事实核验**正负例，不声称有当前真实账户交易数据或链上实测；未来真实locator未提供不阻断设计，缺失仍阻断上线。新子叶测试另覆盖空/仅零结果基线，但不能充当D25-03/04已到账非空正控。三独立读的预算计数不能由一槽复制给另两槽；超过时限的正例不得通过放宽300s/900s/原skew求绿。

联通沿run4366已验**test-binary接缝**：Python原_main/prepare_account/local_signer保留原路径/pin/输出解析，测试专用subprocess argv桥接到一个当前新建lib-test进程；只替transport/clock/未资助key和外部guard storage，不替native account/history/seed。其协议操作顺序严格 `[observe,verify,seed]`，账户/历史读计数各槽独立记录，首槽approval_cash_checked=false、后两步true；probe中每步重新构造冷context但共享同候选/同意图绑定，核exact帧/文件/两回执摘要。测试binary接缝不能宣称普通ELF真实账户E2E；普通bin的raw/stage/stdin/frame入口须另用原bin tests覆盖，共同纯parser/factory保证不另写一套测试算法。首槽至seed联通必须实际命中1个ignored probe，0 tests或环境skip不是通过。

**已核执行前提与命令计划（本Design不运行）：** ROOT `.venv/bin/python` 存在且可执行，realpath=`/usr/bin/python3.12`；终端python3另属于Hermes环境，不能替项目解释器。`/home/pascal/.cargo/bin/cargo`、`rustc`入口存在；依赖/cache/offline构建可用性未在本卡重跑，Implement须只在其受控离线候选定向核验，不新装依赖。原run4366已提供bwrap禁网/私有HOME/TMPDIR和target-cache可用证据，需复核仍适用后复用，不能把普通fake无网络说成OS隔离。

- cwd=ROOT候选镜像：`ROOT/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_start_btc5m_live.py`（明确独立basetemp/TMPDIR），只执行fake shell，不跑生产脚本。
- cwd=BOT候选：`ROOT/.venv/bin/python -B -m pytest -q -p no:cacheprovider tools/predictfun/tests/test_btc5m_startup_equity.py`；设置测试专用 `R25_NATIVE_TEST_BINARY` 为本候选新lib-test ELF绝对路径；它仅是fixture输入，不是生产环境覆盖。剥PYTHONPATH/PYTHONHOME，HOME/TMPDIR在worker自己的scratch；缺native binary时所需联通应失败而非skip。
- cwd=BOT候选：`/home/pascal/.cargo/bin/cargo test --locked --offline --lib -- r25_`；`cargo test --locked --offline --bin btc5m_reconcile -- r25_`；复用受影响 `--lib -- startup_history` / `manual_restart_1d6a` / `r24_original_`，不重扫历史全suite。Cargo test构建JSON消息定位lib-test ELF，不猜deps后缀；Python显式调用完整selector `bot::runtime::live_control::startup_history::startup_equity::r25_entry_native_probe --ignored --exact --nocapture`，以实际编译模块路径读回确认，不因0 tests视绿。
- 测试及构建在原bwrap离线隔离中执行，显式单独 `CARGO_TARGET_DIR/TMPDIR`、`--locked --offline`、无真实.env/keyring/DBus/业务socket/外网映射；本卡仅定义前提，不运行包装命令或探针。若现环境无法满足，记录具体缺口并停，不弱化验收/自行安装。

**制品与复用：** 变更Rust后必须在同最终候选新构建两个普通 `polymarket-toolkits` / `btc5m_reconcile` ELF（计划 `cargo build --locked --offline --release --bin polymarket-toolkits --bin btc5m_reconcile`），记录原生exit、source路径→SHA集合、Cargo.lock/toolchain实际身份和两个ELF SHA；lib-test ELF另列。源码identity纳入所有新增生产叶及原必要输入，ROOT shell/tests仍另列，不把原141计数当新集合。未变旧证据按输入/条件适用性复用；受影响参数/帧/seed/clock/PnL/审计消费者必须新验，旧landing-4367制品不得顶替。prelaunch-4369/root.patch只复用准确shell/test内容，bot.patch的四个旧路径/hash**不得照抄**：新候选选择器绑定新两ELF，方法与位置复用但生成新的SOURCE/候选摘要；真实共享四pin/生产入口发布不属离线Implement授权，另批发布。

### R25.9 历史实施顺序、回退及交接记录（不得据此派本轮Implement）

1. 沿run4377已保全五文件候选和原未改输入固定新候选身份；已有D25-01/02局部RED/GREEN及原manual迁叶不重做，只按本次新schema补受影响断言及D25-03/04冷实付缺口的目标RED。不先写生产配置/pin，不改旧失败结果。
2. 复用已有phase/raw整数、唯一derive、v2 RiskBasis及测试迁叶增量，仅补新增两键/opaque请求及新的受限proof child，再完成尚缺的observation、read-only settings/factory和完整事实合取。父只注册/委派，保持普通load/live/legacy行为；不得因本节旧顺序重复迁叶或从零重写已有公式。
3. 原Python锁内安全输入→首槽→一次物化→次槽，原preflight/冻结时钟→RunContext与Options→seed；最后原审计/发送消费者测试。每一处修改必须对应R25.7缺口，不能顺手重构订单/账本/策略。
4. 在同候选跑受影响GREEN与上述联通、普通两ELF构建及新身份读回；独立Validate另执行受影响测试/反例/allowlist-G3审查，不以开发自测或本Design静态算例签业务PASS。任何新BLOCKER/MAJOR/MINOR/语义冲突先闭合，不能以“留Implement选择”通过门禁。
5. 主控核三独立文档/版本来源/静态差分/本Design可执行性后才派最小Implement；本卡不自行建下游。离线PASS也不等发布/账户认证读取/真实或模拟交易授权。原生产动作按SPEC R25.7单次明确授权、未知STOP，不能手清guard/latch或用换ID/第二launcher重试。

回退只涉及未来离线候选/未发布工件，保留旧账/回执/失败及本次部分证据；不restore共享dirty或覆盖历史批准。已可能发布/guard CAS/发送的未知结果没有自动“回滚成功”，保留原真实阶段供人工接管。无新调度、依赖、DB/schema、消息或自动退出资金动作。

本卡实际验证仅静态文档/源码对照、整数算例、路径/锚/表结构及路径级Git检查；未编译、未pytest、未写业务源码或测试stub、未改实际脚本/pin/config/账户/guard/activation/profile。具体命令/native exit、前后SHA、模型快照与未测项在Kanban结构化交接及必要静态evidence中登记，不另建任务状态镜像。

<a id="restart-only-1d6a"></a>
## R24：从当前主线出发的最小实现（2026-12-03）

依据RFC V1.32 R24 / SPEC V1.33 R24；主控按用户“精简、仅重启”裁定直接替换本窗旧路线，不重开一轮RFC/SPEC/Design工作流。旧V1.44和历史代码/证据保留而不执行其宽矩阵。

**基线与落点。** BOT main `8d0f11b9c1aed83808747b35af549927f7df0fc0`；在worker隔离scratch从此基线做差分，不整体合入`4ab779f`的21文件/五千新增行。A已恢复/已核的工具和正确小修可逐项复用，不重复恢复或历史调查。只读shared树，不动无关dirty，不切子模块分支。

**最小控制流。** 原launcher取得原锁/旧guard和activation后，严格核固定目标的人工批准；原prepare_account两次native读取核同一K/声明和当前清洁账户，随后原preflight/activation/CAS/单次controller交接。controller在原seed的账户读内核同一批准K、将其设实际baseline、提交原历史并令旧opening_claim_cash=0；原新窗预算B及后续delta不变。批准绑定原受控部署文件边界，不从普通snapshot/CLI自报建立批准，不另造证明服务。采用原受限部署目录的一份目标批准输入；不需要检查点清单/尾段/第三证据文件。私有载体由实现者在现接口内选择，须同时约束Python/native消费者并纳入候选身份；不得开放通用绕校验API。

**风险减法。** launcher核批准的U、R和同一公配max_loss_usd，再复用现有parameters→RunParameters.loss→project_window→refresh_live_risk→check_locked→with_send_permit；禁止给State增加U、重写风险公式或改live_accounting公共语义。R非可表达值按原精度向下，0/未知/越界拒绝；既有损失锁存及其它硬停不被人工批准解除。示例13.0618仅来自条件历史U，不是生产值。

**候选allowlist（BOT相对，必要子集）。** Python `tools/predictfun/{btc5m_launch.py,btc5m_account_recovery.py,btc5m_control.py,local_signer.py}`；Rust `src/bin/btc5m_reconcile.rs`、`src/config/controlled_live.rs`、`src/main.rs`、`src/service/predict_fun/account.rs`、`src/service/predict_fun/account/{runtime_claims.rs,startup_history.rs}`、`src/bot/runtime/live.rs`。如需隔离批准解析/typed身份，可仅新增私有叶`src/service/predict_fun/account/manual_restart_1d6a.rs`（≤1200行，非通用平台），所有实际传递依赖均纳入仅目标的源码身份。已有大文件只薄接线，不无关重构；触G3线先给精确缺项。

**测试allowlist。** `tools/predictfun/tests/{test_btc5m_launch.py,test_btc5m_control.py}`、`src/service/predict_fun/account/startup_history_tests.rs`、`src/bot/runtime/live_control/tests/startup_history.rs`、原bin/新私有叶内部测试。不更改`live_control.rs`或`live_accounting.rs`生产风险逻辑；不编辑生产脚本/四pin/实际配置/依赖。必要原本地I/O夹具复用，不为每格重建双ELF。若最小原入口验证确需未列test-only请求目的地址映射，先报告唯一精确接缝，不扩大生产范围。

**实现/验证。** 第一项功能写入为目标RED；按SPEC七条映射受影响入口和原生定向测试。隔离仅登记loopback/合成未资助身份，无真实key/session/业务socket/外网；Cargo locked+offline，显式独立target/TMPDIR，Python原项目解释器、剥PYTHONPATH/PYTHONHOME。不安装依赖。最终候选用源码路径/SHA、基线/变化清单和原生命令/exit交接；不要求重做旧五千行implementation.patch导出，过去被拒动作仍禁止等价重放。独立reviewer另行验证最终候选，不以开发自测或纯数学探针代PASS。发布/账户/DB/guard/config/交易均NOT_RUN。

**2026-12-03 有界验收补充（Pascal已批准）。** 只补一条原Python入口→实际Rust读取两次→controller开账的隔离联通，不恢复旧双ELF矩阵。允许在原Python测试、原Rust bin/main内部测试与既有account/startup_history测试中接线；若确需更底层测试I/O接缝，仅允许`src/service/predict_fun.rs`、`src/service/predict_fun/request.rs`、`src/service/predict_fun/controlled/r16_fixture.rs`、`src/service/predict_fun/account.rs`的`#[cfg(test)]`测试专用入口/传输连接，测试算法可置colocated私有叶`src/service/predict_fun/account/restart_entry_tests.rs`（≤1200）。这取代前文仅对这些测试接缝的零改动限制；原生产薄接线净增预算不变，新增`#[cfg(test)]`注册/连接的必要行单列统计、不挪用生产额度，各父文件仍须<3600，新测试叶≤1200。不授权改生产传输、生产端点、公共CLI、签名/交易/风控算法、依赖或新增runtime。区分实际执行的普通binary、test binary与外部I/O替身，测试专用构建不冒充发布制品；禁止mock整个Rust账户读/seed以伪造贯通。已获通过且输入仍适用的结果复用；若无法仅靠测试接缝闭合，报告精确生产依赖、不自扩范围。被拒的复杂traceback解析命令继续NOT_EXECUTED，不换包装重放；另获批准仅用`read_file`对既存baseline/candidate stdout/stderr分页核对根因，不查会话数据库、不重跑原全套。不因补证再增加验收阶段；最终仍由原独立reviewer裁定，生产门不变。

### R24.G3 两处必要薄接线的责任边界、顺序与独立验证（Principal 同版补充，2026-12-03）

**效力与边界。** 本小节只补齐根 `AGENTS.md` G3 对 2401–3599 行文件的缺项——“拆分目标、迁移顺序、验证”，并明确本次两处接缝的 Principal 薄接线边界；它是 R24 同版设计裁定，不是对根 G3 的豁免，也不改写上文冻结业务、allowlist、`B`、`K`、`U`/`R`、`max_loss`、lock/guard/activation/CAS/单次 dispatch，不新增 `U` 状态、批准协议、门禁、事件或第二证据文件。不授权本次拆分或迁移，不授权真实启动。

**署名与运行事实。** YQuant Principal（profile `yquantprincipal`），2026-12-03，Asia/Shanghai（UTC+08:00）。任务级 override 为 `gpt-6.1-sol`/`openai-codex`；本 run 实际服务模型为 `deepseek-flash`/`deepseek`（日志 2026-12-03 14:23 CST：`zai/glm-5.3-flash` 返回 HTTP 429 后由 deepseek 承接），不以 override 名义替代实际 provenance。

**实读基线（BOT main `8d0f11b9c1aed83808747b35af549927f7df0fc0`，符号优先于行号）。**

| 文件（BOT 相对） | 实测行数 | 本次不可绕过接缝 |
|---|---:|---|
| `src/bot/runtime/live.rs` | 2767 | `seed_predict`：705–710 建历史冷作用域；720–741 `startup_budget`、`claim_cash`、`cash_matches_budget_and_claims(budget, cash, claim_cash)`；791 写 `baseline`；792–794 写 `run.opening_claim_cash`；800–802 `commit_startup_history` |
| `src/service/predict_fun/account.rs` | 2517 | 298–299 注册 `pub(super) mod startup_history;`；不改 `read_account_snapshot`，不搬账户读/解释算法 |
| `src/service/predict_fun/account/runtime_claims.rs` | 1138 | `read_runtime_account_observation` 以 `closed.is_some()` 传 `runtime=true`；945–946 重启路径 `closed=None` 时 `stage_history`；`explain_positions_mode` 唯一 `runtime` 入参调用在 784–786 |
| `src/service/predict_fun.rs` | 2311 | 1259 声明 `startup_history: RwLock<account::startup_history::StartupHistory>`，1291 构造默认值；本卡不改此文件 |
| `src/service/predict_fun/account/startup_history.rs` | 847 | 443–498 `explain_positions_mode`、500–515 `claimed_cash_matches`（`budget + claimed == collateral`）现居此叶；叶本身 ≤1200，可继续承载 |

**结论：不扩 allowlist、不叠新算法即足够。** 全部新解析/判断可放入已允许的私有叶 `src/service/predict_fun/account/manual_restart_1d6a.rs`（≤1200）；两个超线父只保留注册、调用与期初字段赋值。批准如下（这是本次原两文件的 G3 设计边界；父仍须 <3600）：

| 精确路径 | 本次唯一允许 delta | 明令禁止 |
|---|---|---|
| `src/service/predict_fun/account/manual_restart_1d6a.rs`（新，≤1200） | 批准输入解析与校验（旧窗/原账户/候选公配/声明/新 run·window/authorization/有效期/重复尝试）、`K` 与 `B` 分离比较、`K`/`U`/`R` 一致性、旧已到账不计新窗 credit 的判定、封闭 typed 拒绝分类；纯函数或只读快照投影，不联网、不读凭据、不落盘 | 通用校验 API/CLI、第二批准协议、runtime 开关、新 wire/schema/事件枚举、`U` 运行时状态 |
| `src/bot/runtime/live.rs` | 只把 720–741 分支表达式与 793 赋值替换为叶内同义函数调用；其余 `seed_predict` 顺序、`gate` 记录、`stop_with_detail`/`stop_on_lane`、`commit_startup_history`、baseline 分支全部不动 | 迁移 seed 流程或账务、改 `B`、改 baseline 语义、改错误码/顺序、新增状态字段、改 `check_runtime_account` |
| `src/service/predict_fun/account.rs` | 只加 `pub(super) mod manual_restart_1d6a;` 与必要 `use` | 搬移 `startup_history` 模块、改账户读/分页/解释算法、改公共 `AccountSnapshot`/`OrderVenue` |
| `src/service/predict_fun/account/runtime_claims.rs` | 只允许把 `explain_positions_mode` 的 `runtime: bool` 换成叶内封闭枚举（或等价窄参数），调用点在同一处传 `Runtime`/`Restart` | 改四腿并发、错误优先级、`bound_claims`、`commit_at_claim_read_generation`、lag/cash proof、失败分类 |
| `src/service/predict_fun/account/startup_history.rs` | 若判定逻辑落在叶内，此文件零 delta；仅在调用签名适配时改一行 | 改资格公式、`cleared_history`、`official_settlement`、缓存语义 |

行数账：新叶 ≤1200；`live.rs` 期望净减（3 处表达式替换）；`account.rs` 净增 ≤3；`runtime_claims.rs` 净增 0（签名/常量替换）；`startup_history.rs` 期望 0。两父新增后必须实核 <3600，实际行数与 delta 由独立 Validate 计数，不用本节估算代替。

**Implement 顺序（先 RED 后 GREEN，仍由 t_de301abf 执行）。** 1) 现金/批准目标 RED（合成值，无真实 key/账户）；2) 建私有叶：批准解析校验、`K`·`B`·`R` 判定、历史 credit 判定，父先不动；3) `account.rs` 注册叶；4) `live.rs` 以叶调用替换 720–741/793 的同义判断；5) `runtime_claims.rs` 让重启读取区分已核旧 claim，旧到账不计新窗 `opening_claim_cash`；6) 原消费者 GREEN 与净化（去重、无投机抽象、不留死分支）。

**独立验证要求（Validate 独立于实现者；本卡未执行）。** 必测沿用 SPEC R24 第 6 条：目标合法开账/`B` 不变/旧已到账不重计；±1 atom、错账户/声明、批准漂移/缺失/过期/同尝试重放、未知占用拒绝；`R` 经原 Python→Rust 参数与发送门消费，等号/低 1 atom/未知/既有 latch 均不解锁；非目标回归；原入口一条隔离联通。G3 专项必须实核：`live.rs`≤3600 且净增 ≤0，`account.rs`≤3600 且净增 ≤3，`runtime_claims.rs`≤3600 且净增 0，新叶≤1200，无 allowlist 外文件变化，`live_control.rs`/`live_accounting.rs` 生产风险逻辑与公共 `AccountSnapshot`/`OrderVenue` 未改，源身份覆盖新叶。合成/离线结果不替真实准入。

**G3 未来拆分触发与内聚方向（定义方向，不授权本次迁移）。** 触发（任一即停并回主控，不在 Implement 内自行扩）：`live.rs` 或 `account.rs` 达到 ≥3600；本次薄接线后任一父净增超过上表；需在父内新增第二个解析/判断算法而非调用叶；需改 `live_control.rs`/`live_accounting.rs` 生产风险逻辑。迁移顺序仅为方向：先冻结叶接口契约与类型 → seed 的现金/批准判定整体归叶、父只调用（本次止于此）→ 按 R18 既定方向把 account 账户读模型提取为独立 reader、live 账本拆出相关 owner → 每步先回归再推进，逐步保持父 ≤3600。这些方向不构成本次执行授权，也不构成 ≥3600 豁免。

**验证状态。** 本卡只做文档与定向只读源码核对；未写代码/测试/实际 config/脚本/四 pin，未运行 Cargo/pytest/网络/账户/DB/guard/activation/交易。实现、独立 Validate、生产资格均未完成。

### R24.G3.1 正确开账所需的两处文件级 delta 修正（Principal 同版补充，2026-12-03）

**效力、授权与优先级。** Pascal 已授权 closure ledger 重锚后的选项 A+B 同时生效；本节只修正 R24.G3 对 `startup_history.rs` 与 `account.rs` 的文件级 delta，以及直接派生的行数账、接线顺序与验证说明。上节“startup_history 零 delta/仅一行签名适配/不得改资格公式”和“account 只加 mod/use”的限制在下述精确接缝被本节替代，不能继续作为阻断该接缝的条件；不授权变更其它资格公式。上节的宽松写法“≤3600”统一按其原有停手条件解释为 **<3600**，等于 3600 也必须停。RFC V1.32 / SPEC V1.33 / Design V1.45 版本号、R24 三个业务 delta、既有 allowlist、禁止项、独立验收与生产门均不变，不重开 RFC/SPEC，不修改历史 R23、不把旧失败改判 PASS。本节是本次 G3 设计边界，不是根 G3 豁免，也不是实现或启动通过。

**署名。** 本补充由 YQuant Principal（`yquantprincipal`）完成；本 run 实际服务模型为 `gpt-6.1-sol` / `openai-codex`，以本 session API 服务记录核实。上节 run 的 `deepseek-flash` / `deepseek` provenance 原样保留，不能据本节重新署名。

**实读矛盾与唯一语义位置。** 在同一 BOT main `8d0f11b9c1aed83808747b35af549927f7df0fc0`，`startup_history.rs::explain_positions_mode` 的 488–491 是 `cleared` 已解释分支与冷读现金分支的合流点，500–514 `claimed_cash_matches` 只读取 `RunContext.budget_atoms` 并计算 `budget + claimed == collateral`；`account.rs:1280–1291` 的 `RunContext` 没有批准/K 载体。仅换 runtime 窄参数和 mod 注册无法实现 SPEC R24 第 3 条。**“旧到账不计新窗信用”的历史解释资格仍在这一个语义位置决定**：原冷分支改为委派私有叶，叶在已核目标批准下核 `collateral == K` 且 K 足额，不再把已到账 claims 加到 B 来解释目标现金；非目标仍执行原 B+claims 精确比较、原溢出/缺预算拒绝。不得在父内留下旧目标公式，再在旁边另起第二套判定；seed 只消费同一规则的期初投影（旧 `opening_claim_cash=0`、实际 baseline=K），不是重建一套历史资格算法。全部逐单历史事实与提交要求继续先后按原路径执行，批准本身不等于历史已解释。

**A+B 的唯一放宽（路径均相对 BOT）。**

| 文件 / 接缝 | 唯一允许内容 | 仍然禁止 |
|---|---|---|
| `src/service/predict_fun/account/startup_history.rs` | 在 `explain_positions_mode` 保留原 `cleared` 分支，只将 explained 的冷分支委派叶；将 `claimed_cash_matches` 的体替换为传入既有 context/claims/collateral 的叶调用，可作必要的同位置窄签名适配；原 B+claims fallback 算法整体归叶而非复制 | 不动 `cleared_history`、`official_settlement`、逐单核验/终态/结算/提交、缓存与 generation 语义；不得改 runtime 路径/错误优先级，或以 `runtime=true` 跳过冷读 |
| `src/service/predict_fun/account.rs` | 注册原已允许私有叶；`RunContext` 增一个内部专用 typed 批准字段（逻辑名 `restart_approval`，可缺省为 None），仅加必要类型引用及既有构造字面量的字段初始化适配；正常/兼容构造明确 None，原测试字面量只作同义 None 适配，不改断言 | 不搬账户读/分页/解释算法；不改公共 `AccountSnapshot` / `OrderVenue`；不新增第二个配置槽、批准单例、缓存、全局状态或通用校验 API |

`main.rs:237` / `btc5m_reconcile.rs:584` 的既有 `RunContext` 构造点必须显式赋值该字段：目标为同一份受控批准经私有叶校验所得的值，非目标为 None；本节对这两个文件只允许该既有构造点赋值接线，不新增入口或参数。main.rs 的可行接线沿用其**自有先例** `run_context.budget_atoms = …`（main.rs:312–318）——同一既有构造后的字段赋值模式，在读取同一 `cli.config` 原文后赋值目标批准；reconcile 在 584 前已读同一 `args.config` 原文（576–581 `declared_settings` 同源），可在该字面量内直接赋值。`account.rs::ConfirmationSlot::install` 的兼容构造与既有测试字面量也只补 None，属于新增字段的机械适配，不能借机加入判断。

**K 的显式传递契约。** 新叶 `manual_restart_1d6a.rs` 封装内部专用的 opaque typed 批准结构；K 用 collateral atoms 整数，不是裸字符串、布尔跳过位或无身份的金额。该结构承载/绑定同一已核批准的固定旧窗、原账户/chain/资产/部署、候选/公配、有序声明、新 run/window/authorization、有效期/当次尝试及 K；只对本次 `btc5m-live-1d6a37813fbe4b7e` 接管到已绑定新窗口的启动生效，不为其它窗口或再次停机生成许可。禁止由 snapshot/CLI 自报/余额反推构造“已批准”。目标标记出现但字段为 None、绑定不符/漂移/过期/重放仍拒绝，不能回退普通路径；非目标保持旧路径且不能消费目标批准。

传递链固定为原受限部署的一份批准输入 → 原 Python launcher 的同一批准核对 → 两次原 native 入口在各自既有构造点显式生成同一绑定值 → 原 `RunContext` / 原一次性 `ConfirmationSlot` 消费到 trader 持有 context → 冷读叶调用；controller 的原启动读/seed 再核同一 K。只复用原载体及其一次性所有权，不新增全局/进程级隐式状态、task-local/环境变量旁路或第二批准协议；不得在 slot 被消费后从全局重取或推测 K。叶的构造/比较是纯函数：输入为调用方已读入的同一受控公开配置原文（与既有 `RunParameters::declared_settings(&raw)` 完全同源；main.rs 已读 `cli.config`、reconcile 已读 `args.config`），叶不自行打开文件、不联网、不读凭据、不落盘、不偷读其它状态。批准内容经既有单一公开配置输入承载；R24 原 allowlist 内已有 `src/config/controlled_live.rs` 的解析入口授权（本节不新增对其的额外授权，也不扩大其改动范围），不新增公共 CLI/参数或 wire 协议；若实施时确认无法经这一既有单一公开配置输入送达、必须新增第二个输入或端口，立即停止回主控。

这里“私有 typed”指内部专用且不可任意拼装的批准，不是新增对外数据契约。`main.rs` / `btc5m_reconcile.rs` 是使用 library 的既有 binary，Rust 可见性须满足它们的静态赋值接线，不能机械使用会令既有构造点不可访问的字段/类型可见性；仅可通过该目标专用 opaque 类型及叶内必要接线暴露，结构内容保持封装，不开放通用校验/绕过 API。这不改变公共 `AccountSnapshot` / `OrderVenue`。`budget_atoms` **始终代表窗口 B=66872000000000000002 atoms**；K 是已核的实际现金 baseline，二者字段与用途分离。不得以 K 覆盖 `budget_atoms`、从 claims/collateral 配平 B、修改 B/风险公式或增 U 运行时状态；K 与 native 解释、launcher/preflight、controller seed 的比较必须逐 atom 一致。

**行数账与硬上限（含空行、注释、同文件测试，按物理行计）。** 以下是相对上述 main 的最终候选净变化，不是逐步累计额度；净增额度不能用于其它职责，实际必须由独立 Validate 重数，不能以估算签收。

| 路径（BOT 相对） | 实读 main 行数 | 本次净增上限 / 最终硬界 |
|---|---:|---|
| `src/service/predict_fun/account/manual_restart_1d6a.rs` | 新文件 | ≤1200，含内部测试 |
| `src/bot/runtime/live.rs` | 2767 | ≤0；最终 ≤2767 且 <3600；仍只允许 R24.G3 的同义调用/期初赋值替换 |
| `src/service/predict_fun/account.rs` | 2517 | ≤3；最终 ≤2520 且 <3600；包括 mod、字段、必要引用和全部构造适配，不能另算额度 |
| `src/service/predict_fun/account/startup_history.rs` | 847 | 净增上限 0；最终 ≤847 且 <3600 |
| `src/service/predict_fun/account/runtime_claims.rs` | 1138 | 净增 0；最终 1138 且 <3600；仍仅原调用点 bool→封闭窄参数同义替换，不新增事件枚举 |
| `src/main.rs` / `src/bin/btc5m_reconcile.rs` | 409 / 1063 | 本节仅既有构造点显式赋值，均须 <3600；其余 R24 原已授权内容不因本节扩大 |

`startup_history.rs` 取净增上限 0 的依据：现有 `claimed_cash_matches` 的 14 行体只保留 context/既有输入到叶的委派，移走的预算提取/checked fold/等式足以容纳冷分支窄调用与签名适配；不需在此新增解析或算法。`account.rs` 的 ≤3 是全文件约束，可确定的唯一三行分配为：叶 `mod` 声明 +1、`RunContext` 字段声明 +1（类型路径就地书写，不新增 `use` 行）、`ConfirmationSlot::install` 的 None +1；两处既有测试字面量（:2096、:2106）用 `..RunContext::default()` 替换原 `budget_atoms: None,` 以保持 None，净增 0，断言不变（:1898 已使用 spread，无需改）。字段说明需要空间时，只能压缩同字段附近已失效的 4 行 `budget_atoms` 旧 B+claims 注释来腾出，不得删除无关代码/测试/断言，也不得压行牺牲可读性。若 Rust 语义迫使出现第 4 行（如必须新增独立 `use`、必须移动构造点或必须改断言），立即停止回主控，不超界实现。

**实施顺序及每步受影响原回归（由 Implement 执行，本设计卡不运行）。**

1. **先现金/批准目标 RED。** 复用 run 4358 已有 `test_restart_only_1d6a_missing_approval_cannot_use_normal_launch` 的原生 RED（1 failed / exit 1）和恢复点核对，不重新恢复环境、不改原断言求绿；该 RED 只覆盖缺批准，不冒充现金/K 覆盖，仍须在实现现金分支前补合法 K/B 不变/旧 credit 与 ±1 atom 的目标 RED。受影响原回归：`test_btc5m_launch.py` 原 prepare_account 两读、缺失批准拒绝、普通窗 launch/preflight/单次 dispatch；本设计不重跑 RED。
2. **再建私有叶。** 批准 typed 解析/绑定、K·B 分离、历史 credit 与 R 校验全部留叶。受影响原回归：非目标 B+claims 精确到账/无预算/溢出保守拒绝，旧 U/R 向下精度及拒绝边界；先新增目标叶内测试，不动生产风险公式。
3. **再 account 注册与 RunContext 字段。** 同时完成既有 `main.rs` / `btc5m_reconcile.rs` 显式赋值及兼容 None 适配，维持原一次性 handoff。受影响原回归：`account.rs::a010_rpc_input_is_explicit_redacted_and_claimed_once`、声明不匹配仍消耗 slot、原 bin projection/失败分类，以及 Python 两次 native 输入一致性；原 `budget_atoms` 断言不变。
4. **再 startup_history 冷分支委派。** `runtime_claims.rs` 若需窄签名适配在此同步，只改原同一调用点且净增 0。受影响原回归：`cold_reads_require_commit_and_hot_reads_skip_cleared_history`、`only_complete_final_official_and_exact_cash_can_commit`、`r20_non_atomic_cash_original_consumers` / `r20_non_atomic_cash_mismatch_stays_unproven`、`ineligible_history_keeps_original_typed_official_failures`；保留逐单终态/缓存/generation/非目标 claim 与当前 run claim 验证，不为过绿修改其断言。
5. **再 live.rs 同义调用替换。** 仍止于 R24.G3 的 720–741/793 接缝，沿原 seed 顺序、baseline/commit/失败门执行。受影响原回归：`startup_history_survives_ticks_markets_and_generations`、`startup_history_keeps_current_claim_cash_checks`、`native_startup_history_cash_first`、`native_startup_history_sticky_stop`、`failed_startup_flush_never_commits`；目标旧 credit=0，非目标及新窗后续 claim/delta 规则不变。
6. **最后原消费者 GREEN 与净化。** 跑 SPEC R24 第 6 条的受影响原消费者：Python 原 launch/control → 两次 native → 原 preflight/activation/CAS → controller seed 与 R 发送门；只做已授权的一条隔离联通和受影响回归。保留既有锁/发送/账务仍适用证据，不恢复旧全根/容量/双 ELF 矩阵；交接源码身份、真实命令/exit 与未覆盖项，再由独立 reviewer 裁定，不以开发自测代验收。

**独立验证清单（沿 SPEC R24 第 6 条，不新增生产准入路线）。** 独立 reviewer 在最终候选执行必要 native 检查并给出 0 open findings 裁定：目标合法开账、B 不变、旧 claim 不重计；三处同 K 的 ±1 atom、身份/声明/批准漂移、缺失/过期/同尝试重放、未知占用拒绝；R 经原 Python→Rust 参数及发送门消费，等号/低 1 atom/未知/既有 latch 拒绝且不解锁；非目标回归与原入口一条隔离联通。加做 G3 专项：实核两父 `live.rs` / `account.rs` 的 main/最终物理行数、净增与 <3600；实核 `startup_history.rs` ≤847、`runtime_claims.rs` 1138、新叶≤1200，所有本节文件均 <3600；构造点显式赋值与同一 typed 绑定无全局旁路；无 R24 allowlist 外文件变化；`live_control.rs` / `live_accounting.rs` 生产风险逻辑与公共 `AccountSnapshot` / `OrderVenue` 未改；新叶和所有实际传递依赖均纳入目标源码身份。检查 diff 的接缝位置，不能只以净行数合规代替职责合规。合成/离线不替真实准入，真实 K/U/批准、账户核对、上线单和启动另批仍未完成。

**未来拆分触发与迁移方向。** 任一父达到 ≥3600、超过本节净增界、需在父内新增第二个解析/判断算法或触及既有生产风险逻辑，必须停并回主控；新叶超过 1200 也不能继续堆叠。下一次实质扩展前按根 G3 再审职责：先冻结目标叶 typed 输入/纯判定与非目标兼容测试 → 在另获授权后将 account 读取编排归独立 reader、历史资格归 history owner、live 期初现金投影归 seed owner → 每步先运行原消费者回归再迁下一块。这里只定义内聚方向，不授权本次迁移/大重构，不解除根 G3 或任何业务/验收/生产门。

**本次交付状态。** 两处不可实现的设计限制已按 A+B 消除，足以让主控按新 Design SHA 续接实现卡的当前设计阻塞；本卡不代主控 unblock、不新建或重排卡。已有 RED/恢复点保留；实现、独立验收与生产资格均未完成。本卡仅修改本 R24 子节并做文档/定向只读源码核验，无代码/测试写入，无 Cargo/pytest/网络/账户/DB/guard/activation/配置/脚本/四 pin/交易动作。

### R24.G3.2 seed 显式批准传递与两处测试字面量适配（主控同版补充，2026-12-03）

**授权来源。** Pascal 已授权本节范围内的一次最小接线补齐；本节只解决 R24.G3.1 之后仍未闭合的一个传递终点，不重开 A+B 裁定，不新增业务语义、风险状态、CLI、平台或验收阶段。

**实读事实（BOT main `8d0f11b9c1aed83808747b35af549927f7df0fc0`，符号优先于行号）。** `ControlledLiveOptions`（`src/config/controlled_live.rs:69–83`）现有字段为 `account_identity/contract/operations_mode/risk_window_id/authorization_ref/deadline_at/budget_secs/params/gas_policy`，**没有**批准或 K 载体。`src/bot/runtime/live.rs::seed_predict` 的输入只有 `&Broker`，其 taker 为 `Arc<dyn OrderVenue>`；trader 持有的 `RunContext` 并不因此对 seed 可见，且公共 `OrderVenue`/`AccountSnapshot` 按 R24 禁止修改。因此 seed 无法从 trader 侧取得同一份已核批准。

**唯一允许的传递。** `ControlledLiveOptions` 增一个内部专用的 opaque typed 批准字段（与 R24.G3.1 的 `RunContext.restart_approval` 为同一批准类型与同一绑定值），`main.rs` 与 `btc5m_reconcile.rs` 的既有构造点从与 `RunParameters::declared_settings` 同源的同一份公开配置原文解析并显式赋值，非目标为 `None`；`seed_predict` 通过既有 `ControlledLiveOptions` 读取该字段并交给私有叶的现金判定，不新增参数、不新增全局或进程级状态、不新增第二配置槽或第二批准协议、不从 snapshot/CLI 自报/余额反推构造批准。批准缺失或绑定不符时目标窗口仍拒绝，不得回退普通路径；非目标保持旧路径且不得消费目标批准。`budget_atoms` 与 `params.budget` 始终代表窗口 B，不得被 K 覆盖或用于配平。

**两处测试字面量的机械适配（本节唯一新增路径）。** 新增字段后，以下既有测试结构字面量必须补同义初始化 `restart_approval: None`：① `src/bot/runtime/live_control.rs` 的 `#[cfg(test)]` 模块内 `options()` 构造器；② `src/bot/runtime/live_control/tests.rs` 的两处 `ControlledLiveOptions` 字面量。合计 2 个文件、3 个构造点，**只允许补字段初始化，不改任何断言、风险公式、latch、测试流程或生产逻辑**；`live_control.rs` 的该处位于 `#[cfg(test)]` 模块内，`cargo test --lib` 会编译全部测试模块，selector 无法规避类型检查，故这不是可选测试缝而是编译必需的机械适配。`live_control.rs` / `live_accounting.rs` 的生产风险逻辑仍禁止修改。

**行数账（在 R24.G3.1 基础上叠加）。** `controlled_live.rs` 净增 ≤4 且 <3600；`live_control.rs` 仅 `#[cfg(test)]` 构造器净增 ≤1；`live_control/tests.rs` 净增 ≤2；`main.rs` / `btc5m_reconcile.rs` 仅既有构造点赋值接线；`manual_restart_1d6a.rs` ≤1200；`live.rs` 净增 ≤0；`account.rs` 净增 ≤3；`startup_history.rs` 净增 ≤0；`runtime_claims.rs` 净增 0；全部 <3600，等于 3600 也必须停。

**独立验证补充。** 在 R24.G3.1 的独立验证清单上追加：受控批准必须经 `ControlledLiveOptions` 显式传递到 seed 的叶调用，不得经全局、`cfg(test)` 双轨、`runtime=true`、余额配平或公共 trait 变更绕过；核对两处测试字面量只补 `None`、既有断言与风险语义未变；`cargo test --lib` 相关 selector 必须真实编译通过且 0 收集不算通过。生产准入、真实 K/U/批准、账户核对、上线单与真实启动仍另批，本节不改变任何生产门。

**验证状态。** 本节为文档与定向只读源码补充，未写代码/测试，未跑 Cargo/pytest/网络/账户/DB/guard/activation/配置/脚本/四 pin/交易动作。实现、独立验收与生产资格均未完成。

历史 V1.1 Amendment 记录（非本轮 source pointer）：RFC V1.0 SHA256=`38356736b1132689a276be720eed9ff1cd9c009d3d02a0342f9e595f8f8d8416`、SPEC V1.0 SHA256=`12f8afda7b29026fe9139d49024a92b096a91b7b96411a94718de49cb114d873`当时重新核对一致；原 Design V1.0 SHA256=`58562e2b78c606467b2d8ca60e67493fec49592371857ae85d53aa75c7f2ec49`为当时基线。V1.1只细化内部模块/测试，不升级wire。本轮 source、身份与范围以下节为准，不能把历史未完成清单当R16重建授权。

## R19：第③项原REST出口观测与共享额度最小设计（2026-11-26）

### R19.1 生效范围与实读基线

本节只实现RFC/SPEC V1.18 §R19，不重开①②；旧章节的阶段清单/状态是历史，不累加为本项授权。①t_a9dea389/run4143、②t_3c4556a5/run4146及主控Closeout已独立离线签收、均未部署；收益和证据边界沿RFC R19.1。④后续未冻结/未实现。输入三文档开工SHA与本轮最终身份仅在Kanban交接，不复制任务档案。当前BOT HEAD为`b48180539c20f93c3d0a1ca8b0a462fecfb862fc`，共享dirty保全；以下行号只辅助，以符号为准。

定向实读：request.rs:29–88/97–208为唯一REST发送/认证重读/controlled链；现状先读body才检查status、未读quota头，synthetic仅返回String。predict_fun.rs:1364–1418的synthetic sign_in直接取token，绕过两条auth请求。fills.rs:334–548已经完成原snapshot/book/链/签名/token/ACK，最后controlled_write内首次poll；account/controlled.rs:133–142先校验后标MayHaveSubmitted再handoff。live_control.rs:999–1122持State→handle→permit→AccountGate，任何原同步handoff错误仍沿原保守停止；不能把quota检查塞进标记之后。live.rs::check_runtime_account/sync_predict、live_accounting.rs::settle_controlled_live与live/order_wait.rs的执行尾查是三个读预算消费者；当前失败计时在读返回Err后，因此必须补首次额度阻塞的通知与等待边界，不能仅在request helper里sleep。

保留①当前全页matches/原历史命中与本run claim、②live_rounds_for目标筛选/300s目录、现有并发账户腿、reqwest15s超时/不跟redirect、401只读唯一重读、全部写不重放。复用现有Clock/CheckTime、tracing、SyntheticTransport、r16_fixture、startup_history和严格reader，不新建客户端、runner、sink、wire/schema、配置开关或依赖。Predict REST交接计数不是socket字节或服务端扣额；RPC及audit不混入。

### R19.2 最小模块、作用域与操作上下文

生产新增仅四叶：`src/service/predict_fun/request/quota.rs`（共享状态/队列/占位/首次交接与安全观测）、`request/quota_headers.rs`（有限数字头解析）、`request/context.rs`（不可变任务作用域与blocked通知）、`src/bot/runtime/live/quota_reads.rs`（原Broker读预算适配）。request.rs注册前三叶并只编排原transport/解码；live.rs注册第四叶。不是通用配额平台，不新增后台任务。

- quota.rs提供内部`shared(deployment)`、`reserve(context, route)`、`with_handoff(hold, validate, handoff)`、`on_headers(attempt, status, parsed, receipt)`及RAII释放/终态。生产静态OnceLock仅有mainnet/testnet两个强Arc槽，按原固定Deployment/network枚举选，不按key/account/JWT/route/caller或run分裂；new client与克隆引用同一槽，drop全部client也不清未到期状态。每槽一个原SystemClock实例与一个parking_lot::Mutex<State>、Notify，无锁跨await。不得比较不同SystemClock origin的elapsed_ms。测试显式注入隔离Arc<QuotaScope>及FixtureClock，不清全局或用生产开关禁用限流；专门同进程测试让两个独立client共享同一个测试scope，另测生产registry两部署取槽身份。
- context.rs内部`RequestContext`只含Caller、P0/P1/P2、进程内operation_id、操作起始双时钟/固定截止、page/batch可选数字、可取消状态及首次blocked信号。用`tokio::task_local!`的future.scope包围原异步操作，嵌套作用域继承原operation/截止/通知而仅改变显式caller或页序号；不使用thread_local或client可变current_caller。join子future继承同一scope；若将来spawn必须显式传context，本项不新增spawn。缺上层作用域由原adapter入口建立，最外层分配operation_id，独立auth入口OTHER。全局ID checked递增，溢出未发拒绝，不回绕。
- 入口归属：discovery::live_rounds_for/MarketData::markets为DISCOVERY/P2；books::plain/observed为BOOKS/P1；read_runtime_account_observation/read_positions独立入口为ACCOUNT/P0；read_bound_execution/execution_snapshot/order_state为EXECUTION/P0；独立settlement_market为SETTLEMENT/P0。账户历史内部read_market/category与execution helper继承外层ACCOUNT，不能改成DISCOVERY；本run结算中随后真正账户复核显式切为ACCOUNT但沿原读预算种类。place_controlled_tracked准备为CONTROLLED_SEND/P1，其必要book/auth继承；已授权remove为CANCEL/P0，普通非受控新写为OTHER/P1，未识别只读OTHER/P2。adapter默认入口用enter_if_absent，不能覆盖已有业务context；仅Broker已知独立业务边界显式override caller。优先级来自用途，不按路径自动升级；不生成任何新cancel。
- 页/批号只在已有分页或books batch循环用`context::page(index)`/`batch(index)`显式零基标注；保留父operation_id，401 retry不改变原页号、各HTTP/auth另有attempt。auth两路继承caller/优先级但page/batch=null，原读恢复原页号。单次详情非分页为null，不从cursor/ids/签名/hash推导标签。新增上下文不影响请求内容或原循环结束条件。

### R19.3 route、有限资源与原子准入

先去query再按原内部路径精确匹配，不写回请求：`/markets/orderbooks`优先ORDINARY；其余完全按SPEC R19.2表，单市场ID须原u64十进制合法解析，`orderbooks`不得当ID；`/orders`合法子模板归TRADING。series/category slug和order参数只验证路径段形状、不输出值；不能匹配的path只记OTHER/SEARCH_OR_UNKNOWN。method固定枚举，未知method日志OTHER仍计一次。基数固定route模板，不按id/slug建map。ORDINARY/TRADING/SEARCH_OR_UNKNOWN本地60s上界固定240/500/120；unknown一次交接同时占三桶，但attempt及HTTP总量仍一笔。unknown反馈/429对三桶从严应用；已知桶不无依据交叉冻结。

每部署资源上限：排队256、未交接占位128、已交接在途128（含body等待）、发送历史4096条；每桶最多4个有效W含本地60s，各窗只留常数大小合并状态。这些是本地内存/并发支持边界，不是服务端配额。容量不足立即安全未发失败，不偷偷删除占位、在途或仍需计算S的历史。发送历史只保存seq/桶mask/交接双时钟，不保存URL、秘密或body；按最长已知W和双时钟有效性老化，记录已丢弃历史的coverage边界。新学到更长W且已丢弃其所需历史时，该新窗从receipt起保守禁发W，不能把未知过去S当0；容量满也不靠重建client清空。时钟异常/回退/转换溢出不授额，保留约束并安全失败。

`reserve`在同一个quota锁内先清可证明已过期项，再检查stop/取消/固定截止（等号拒绝）、policy latch/cooldown、最高等待优先级及同级FIFO、各适用窗`S+H+1<=L`、各有效反馈`H+1<=G`和资源上限；通过才授一个Hold。占位自己的转换检查为`S+H<=L`与`H<=G`。其中G仅表示反馈建立后尚未交接的剩余信用，授Hold不减G，交接才同时H减1、S加1、各G减1；取消只H减1，不增加G。不能把同一个R重复给多个Hold。反馈降限令S/H超界时不追改已发，尚未发全部重新校验，0新交接直至满足；旧Hold不是无条件权利。

队列条目有checked递增ticket，在适用桶mask有交集的竞争者之间同优先级FIFO；更高优先级等待时不向新低级授Hold，不让无交集的独立桶产生无依据head-of-line阻塞。已有Hold不抢占但仍复检其有效性，已交接永不抢占。所有条目和Hold用单owner RAII，取消/超时/drop只释放一次并notify；已交接drop仅终结inflight/日志、不退S/G。等待在锁外select：Notify、取消/原stop、固定截止、最早可能可用时间；为含暂停时钟和guard状态复检，单次timer最长25ms，无busy loop。先enable通知再检查状态，避免检查后丢唤醒；每次醒来仍完整重检，不把通知当许可。不得持Broker State/handle/permit/AccountGate或quota锁await；原operation lane是业务串行owner，不改其作用域，也不是发送门锁。

等待截止始终取原操作/请求/运行/失败预算的最早值。单次REST从排队前起至body/解码结束最多原15s，不能获额后重新给15s；无原业务截止的独立入口仍有该15s。多页/401/auth继承最外层已有总截止；已有更短caller timeout仍优先，不为分页另造更长总寿命。quota只能让原操作更早未发失败，不能延长其生命周期。

### R19.4 头解析、反馈交集与429

quota_headers.rs只读RateLimit-Limit/Remaining/Reset、RateLimit-Policy、RateLimit及缓存分类所需CF-Cache-Status/Age/Warning；各get_all值合计≤8192字节、每字段≤16个物理值、逗号列表≤8条、标签≤64个ASCII安全字符。超界不复制/截断原串：出现政策字段则POLICY_UNINTERPRETABLE，否则MALFORMED；缓存分类超界一律不可信。整数全串ASCII数字、checked u64，涉及秒×1000/UTC转换还须checked落入原CheckTime范围；拒符号、bool、小数/指数、负数、溢出、冲突重复。相同数字的重复单值可合并，不能用首值掩盖冲突。受支持grammar为单组三头及带同一token或双引号安全标签的`label;q=digits;w=digits`/`label;r=digits;t=digits`，只允许合法SP/HTAB与分隔符；条目必须完整、参数唯一、无未知扩展、无子串正则捞取。按标签join、无孤儿/冲突；标签不落日志。相同W从严合并，最多4个W包括本地60s。三头与同W政策必须可兼容并从严，不能取较大L/R；不兼容政策不猜单位/标签。L/W正数、0<=R<=L、reset相对非负秒，独立合法reset只可作冷却下界，不当epoch。全部取值失败只输出封闭类别及已校验整数，不打印原值。

解析结果是MISSING/MALFORMED/VALID/POLICY_UNINTERPRETABLE，另有CURRENT/CACHED/UNKNOWN可信度：明确HIT/STALE/REVALIDATED、Age>0、Warning的1xx stale类或无效Age为CACHED；DYNAMIC/MISS/BYPASS且Age缺失/0为CURRENT；其余UNKNOWN。只有s-maxage没有cache来源仍UNKNOWN，不认作HIT或免费。CACHED不提供新信用/恢复或政策替换；UNKNOWN只可收紧，不能释放旧约束；CURRENT可提供新反馈，但也不能覆盖尚有效的更紧约束。fresh不支持政策latch受影响桶至进程退出，不允许新client/run清除；沿原失败预算退出，不在线探测。缺坏普通三头保留原全部状态；已有紧政策不因头消失退默认。

对每桶每W保留learned L/W、仍有效的更紧L约束及反馈包络`(G, expires_utc, expires_elapsed)`；同W新有效反馈合并G取min、两个截止各取max，L取min，直到该包络双截止均到才移除剩余约束。这是所有原独立约束的保守交集上界，可比逐条到期更严、可能减少吞吐，但不会乱序回补，内存不随响应数增长。学到的L/W不因反馈到期删除；CURRENT新政策可作为旧有效约束到期后的新learned值，不能在此前放松；UNKNOWN/CACHED不能提升learned L。不同W分别保留、同时满足，不能用短窗替换长窗。本地60s的240/500/120始终额外取min。

在每次首次交接记录其适用桶发送序号k和当时其它inflight数n；响应收到时该桶最新发送序号m，保守`U=n+(m-k)`，包括它开始时其它在途及此后所有不能证明已覆盖的交接，即使后来已完成也不擅自减掉。反馈`G_new=max(0,R-U)`，当前返回请求不另扣1；尚未交接H在准入时另扣。计算全在quota锁内，unknown取各桶相应序号，不用全局attempt差误跨桶扣额。接收后所有新交接再扣各G。重复缓存249仍每次增本地S；250绝不抬高240。有效R=0而reset缺坏/0的普通响应建立从receipt起最长已知W的零信用包络，不立刻充满。有效positive reset包络以receipt+d双截止；坏头不续写任何业务receipt。

生产.send future返回Response即先取status/headers和双时钟，锁内应用429/反馈并notify，之后才await text/JSON；body挂起、坏JSON、取消也不能延后或撤销冷却。429 CURRENT正reset以receipt+d为下界；reset缺坏/0或CACHED/UNKNOWN时取最长已知W（初始60s），若另有可校验正reset则max(W,reset)。与旧冷却各截止取max，两时钟均到才可解除；迟到2xx/401/新窗不清旧冷却。Retry-After不是替代输入，不新增429重试；已交接响应按原typed HTTP错误返回。预算变化与发送的线性化均为同一quota锁；通常响应head在原锁外处理，首次poll立即Ready的受控例外按下节先同步应用，绝不能等待原guard事件flush或body。

### R19.5 唯一transport与controlled首次poll

request.rs把原构造request/send/text分成内部`prepare_transport`与`send_once`，仍同reqwest Client和同请求内容。prepare只构造、序列化原请求与未poll future，不发HTTP；排队future的poll不算交接。普通请求先reserve，再在quota::with_handoff同步复检/转消耗并首次poll唯一raw future；释放锁后只续poll该future。raw future只做原transport，不包含reserve/on_headers/终态日志；首次poll即Ready的head先暂存，退出quota锁后立即on_headers，禁止同线程重取quota自锁。controlled的Ready-head应用必须在first_poll callback返回前完成，不能延至with_send_permit返回（原guard此前会flush事件）；此处允许仍持原State/handle/gate，仅按原偏序重新取quota短锁，有限解析/更新时间/notify，无I/O/日志flush、无Broker回调，head只处理一次。其余Pending后到的head在原锁外处理，所有已知status均保留；取消或guard flush错误不得吞掉已到429。controlled不得再调用会排队的request_text，而使用同一send_once的“已Hold、尚未交接”入口，禁止第二份transport实现或递归获取额度。

受控顺序必须为：原fills准备/token/链签名/guarded facts/耐久ACK→在controlled_write中quota reserve（锁外可取消等待，每次醒来guard.check_preparation，仍Prepared）→guard.check_preparation复核→构造唯一raw transport future→原with_send_permit→原State/handle/permit→AccountGate状态核验→quota锁→最后原check_clock/FINAL_SEND及quota的stop/截止/H/版本/信用/冷却复核→同步H转S与MayHaveSubmitted→第一次raw transport poll→释放quota/gate/handle/State→原事件flush/续poll。等待不能移到callback，额度Pending不进入callback；同一个已poll raw future的Pending是可能已发，后续不再次进入任何发送许可。

为避免现有gate在quota失败前先标MayHaveSubmitted，account/controlled.rs新增窄内部`with_prepared_handoff(record, enter)`：沿原锁/状态检查，给enter一个只可调用一次的同步mark闭包（唯一写原unconfirmed及record phase/submission的位置）。request的enter在quota::with_handoff中先原check_clock，再quota验证，成功后紧邻调用mark及raw poll，整个过程持quota锁。旧with_checked_prepared_attempt保留签名，委托此helper并按旧validate→mark→handoff顺序，旧调用语义不改。enter失败不得调用mark；mark未调用却返回Ok为明确未发内部错误，不能创建HTTP。quota helper不在锁内读Broker/guard：最后check_clock由调用方在已经持State/handle/gate且刚进入quota锁后调用，仅使用原已锁owner/时钟，不再加反向锁；on_headers/release/普通准入绝不回调Broker/gate。锁偏序固定State→handle→permit→AccountGate→quota，其它路径只能取后缀、不能quota→State。

获额到最终callback之间429先赢：原Hold仍需重检，0POST、Prepared/NotSubmitted、不产生MayHaveSubmitted；quota后赢：已计一次交接，429不能撤回过去。quota变紧或占位失效时返回安全VenueError(ReadUnavailable, controlled_send, 固定QUOTA_*分类)，沿原明确未发release_prepared/release_not_submitted及原guard保守错误出口，不扩大CandidateRefused可恢复范围、不清旧hardstop/tombstone、不自动再排队或发旧candidate。原guard任何此类同步错误导致的保守停仍保留，不能为“恢复吞吐”更改其风险语义。freshness/expiry/FINAL_SEND失败沿原输入/风险优先级；新quota成功不是许可。

交接前先原时间/stop检查、失败0HTTP；交接后Pending/立即transport错/401/429/timeout/坏body/取消均保持已发1次，fills按原phase保留SubmissionUnknown、预占和同hash只读。authed_text仍仅只读401刷新一次，每个auth/重读独立reserve，429与LOCAL_REFUSED不能进入401分支。controlled token必须沿原已准备值，callback中不认证、不I/O/刷日志、不await/sleep、不重签/第二POST。

### R19.6 原读预算、取消与安全观测

quota_reads.rs提供内部`within_read_budget(broker, kind, caller, future)`，只包住原必要读future：check_runtime_account的runtime_account_observation（Read）、sync_predict及order_wait的execution_snapshot（Execution）、settle_controlled_live的整个原官方结果批（Settlement）；启动seed使用同截止/取消封装，但不另发明启动120s。未受控调用仅使用adapter默认有界上下文。包装不搬迁账务、apply/consume/clear_failure或operation lane，不更改返回事实/顺序。

RequestContext首次额度阻止必要当前事实时，在释放quota锁后记录blocked并Notify；运行wrapper先检查共享blocked槽再poll/处理读完成，不能让同tick完成跳过此通知。wrapper用原run Clock即时记录该FailureKind的note_failure、使原account_read不可作新交易证明，持久保留原since；若本来有更早streak，不替换。给FailureStreak增加仅内存`quota_since: Option<CheckTime>`（默认None），首次quota阻塞记原run时钟锚；note_failure/等待监视在原UTC since预算之外，再检查同源elapsed距quota_since，任一120s到/时钟异常/回退都不能续命。与旧非quota失败混合时UTC旧since仍先约束；不改变其它kind/非quota计数含义，clear_failure仍由原完整成功owner唯一清掉整个对应streak。

wrapper select原读、blocked通知、wait_controlled_stop与最长25ms监视timer，先处理stop/期限/预算/通知再接受成功，等号停止；原deadline双截止、R17固定expiry/尾查、R16 cash_wait可更早结束。阻塞期间无quota→Broker锁嵌套，仅读blocked复制后取State短锁；到120s沿原READ_UNAVAILABLE停止/flush，输出失败与父EOF沿原stop机制，drop未交接future释放Hold。只有原必要批完整成功且原Broker核销成功清该kind，不在wrapper拿到额度/单页/2xx时清。wrapper对已记本逻辑读失败的Err以anyhow context保留内部安全marker（kind/operation_id），原已脱敏VenueError仍可downcast，不替换原错误类型；原Err出口用quota_reads::note_unless_recorded替换对应note调用：仅本次同kind已记则不重复增count，仍执行原gate/错误/停止处理；其它Err原样记一次，不移动已有since，timer检查不增count。book/spot的request_at仍在排队前、receipt仍解码校验后，行情保留failed_ticks，不把它接入账户120s。上下文时钟与quota scope时钟各自同源计算，不比较其elapsed绝对值。

沿现有tracing固定字段输出queued/handed_off/completed或cancelled，attempt只有handed_off才checked分配；终态RAII至多一次，drop已发记CANCELLED仍1HTTP，状态头已知则保留整数status。queue_wait/duration来自相应合法双时钟，不合法为null而非0。HTTP错误有body读取失败也保留已知status，outcome按HTTP_ERROR；2xx读取/JSON失败BODY_ERROR，未收到headers的网络错误TRANSPORT_ERROR。解码完成才SUCCESS，不能text成功先终态再补第二BODY_ERROR：内部`ReceivedText`拥有文本与尚未终结的AttemptObservation，typed request/authed/controlled解码后终结；原remove的ApiRemoved解码也在同一owner下，401第一attempt在刷新前先终结。raw text确有消费者才显式finish，不能靠drop把成功全记取消。

ApiError保留原status/body内部判断所需形状，但实现脱敏Debug/Display只显HTTP整数；request错误context只固定method/route模板，移除原path/body/reqwest原cause。内部新增无原cause的`SafeRequestFailure::{Transport, Schema, Unknown}`封闭分类：网络/读body失败为Transport，serde解码为Schema，旧synthetic其它错误为Unknown；已有VenueError保持原值，ApiError保持整数status。account_read_error/settlement_read_error显式识别此内部分类，HTTP/Transport=ReadUnavailable、Schema=FactIncomplete，Unknown仍沿原硬保护安全UNKNOWN，不把所有错误降为可恢复。quota本地错误是固定VenueError::ReadUnavailable。既有category_of等会Debug错误的消费者只能收到安全链；原typed事实冲突不重写。日志不写body/URL/query/cursor/ids/地址/原headers/远端标签/秘密及其hash，无新增wire/持久sink；固定QUOTA_*仅日志/既有安全错误分类，不新增stop reason或事件枚举。

### R19.7 Implement唯一allowlist、身份与G3

下表精确路径均相对BOT；只有本节集合是③生产/测试允许集，不与R18/R17/§10相加。文档本阶段仅本文与两指针，Implement只读契约。标新为本阶段尚不存在、后续待建；所有新生产/测试叶最终各≤1200行。

| 精确路径 | 唯一允许delta |
|---|---|
| src/service/predict_fun.rs | 注册字段/共享scope构造与必要入口上下文；ApiError安全格式；synthetic冷auth两路接缝；不改市场转换/策略过滤 |
| src/service/predict_fun/request.rs | 原唯一transport拆接、头到即反馈、typed解码终态、401/controlled准入；注册三个叶及测试叶 |
| src/service/predict_fun/request/quota.rs（新） | 有限registry/状态/队列/H/S/反馈/冷却/RAII/固定日志，无业务账本 |
| src/service/predict_fun/request/quota_headers.rs（新） | 有限grammar与缓存可信度、数字投影，不联网/输出原头 |
| src/service/predict_fun/request/context.rs（新） | operation/caller/优先级/页批及固定截止、blocked/取消，不新增run协议 |
| src/service/predict_fun/account.rs | SyntheticTransport新增默认head/body接缝、唯一测试client构造器注入隔离quota；原positions/open分页标号；不迁大tests或改账户算法 |
| src/service/predict_fun/account/runtime_claims.rs | 原账户读入口作用域，join/账务/历史提交与错误优先级不变 |
| src/service/predict_fun/account/startup_history.rs | 原全账户matches循环页号及继承上下文，不改①资格/命中/冲突/读取集合 |
| src/service/predict_fun/account/controlled.rs | 上述mark前同步enter seam及旧方法委托；不放松gate/原风险判断 |
| src/service/predict_fun/fills.rs | 原execution/controlled/remove作用域、matches页号、remove解码终态；不动签名/经济/Final/账务 |
| src/service/predict_fun/books.rs | 原batch序号与入口上下文；request_at/receipt及映射原序不动 |
| src/service/predict_fun/discovery.rs | 原directory页号及入口上下文；不动②目标/TTL/容量/错误刷新政策 |
| src/bot/runtime/live.rs | 注册quota_reads，原seed/账户/execution调用点薄包裹，不迁账本/改变读循环 |
| src/bot/runtime/live/quota_reads.rs（新） | 原读budget/stop等待适配与固定context，不新增驱动 |
| src/bot/runtime/live/order_wait.rs | 原execution_snapshot薄包裹；不变R17expiry/尾查/预算起点 |
| src/bot/runtime/live_accounting.rs | 原settle批scope/预算薄包裹；结果发布/后续账户核销不变 |
| src/bot/runtime/live_control.rs | FailureStreak的quota_since、现有note_failure双时钟检查与新测试注册；不改with_send_permit/stop/clear语义 |
| src/service/predict_fun/request/quota_tests.rs（新，cfg(test)） | 解析/预算/transport/优先级/取消/日志反例，并导出最小脚本化fixture |
| src/service/predict_fun/controlled/r16_fixture.rs | 仅原fixture必要pub(crate)可见性/注入接线；不改金融成功事实/旧断言 |
| src/bot/runtime/live_control/tests/r16_cash_drive.rs | 仅原adapter_fixture注入同源隔离quota clock及既有429场景的reset前未发/到期恢复时间迁移，见下述保全规则；不删金融/停止断言 |
| src/bot/runtime/live_control/tests/quota.rs（新，cfg(test)） | 原adapter/Broker/guard/drive/producer组合测试；复用r16/startup_history fixture |
| tools/predictfun/btc5m_control.py | 仅LIVE_PATHS当前闭包机械增加本次缺失成员；不改supervisor/reader/pin/恢复 |
| tools/predictfun/tests/test_btc5m_control.py | 仅当前身份成员/数量机械迁移，不改历史hash断言，不加金融case |
| tools/predictfun/tests/test_btc5m_quota.py（新） | 精确调用本项真实Rust fixture，经原first-write/严格reader验证，无手造健康流 |

LIVE_PATHS保留所有旧成员去重，添加本次新四生产叶、新两Rust测试叶、新Python测试，以及当前尚缺且本次修改的books.rs；其它已列路径不重复。最终按实际完整集合计算身份/数量，不能照抄旧数字。source_identity覆盖完整传递源码/测试闭包与HEAD、dirty/new文件；四pin/LIVE_BINARY/RECONCILE_BINARY及生产selector均不更新，旧seed/proof/run不改；隔离cargo必须构建候选源码而非旧binary。仅新增测试无生产影响也不能漏出候选manifest。

G3开工实读行数：predict_fun.rs2310、request.rs264、account.rs2524、account/controlled.rs316、startup_history.rs847、fills.rs2404、books.rs452、discovery.rs503、live.rs2731、live_control.rs1825、live_accounting.rs1275、order_wait.rs702、r16_cash_drive.rs1014、controller2307、controller测试2454。account.rs/fills.rs/live.rs处于2401–3599架构例外：本Principal明确本次只添加字段/薄作用域/页号/同步seam，所有算法分别进入上述四小叶，父均<3600，不把新fixture叠到大父；不迁不相关账户/订单/账本。fills的remove解码只改变观察owner，不变移除行为。live_accounting.rs为1201–2400受控扩张，本次只scope包装原settle批、保持≤2400；live_control.rs≤2400、predict_fun.rs≤2400、controller≤2400、其余小父≤1200。controller测试只机械身份断言不净增金融职责，<3600。独立Validate须核实际行数/delta/职责。

既有测试必要迁移来源是SPEC R19要求429后不能立即重发，不是取消回归：实读r16_cash_drive.rs::settlement_read_recovers:204–233及原drive category fault在移除fault后立即读成功，与新冷却必然冲突。仅在该原测试文件的adapter_fixture共享原FixtureClock到隔离quota，429场景显式验证reset前0新HTTP，再推进fixture双时钟至合法冷却期满（缺头60s或专项头给出的真实正reset），仍在120s/原deadline内完成原恢复；只推进quota所需时间不造新candidate或绕freshness。若连续fault会延后reset，精确按最后生效截止推进。原已经存在的since/计数断言保留对应逻辑：blocked通知每次逻辑读只记一次，原Err处理不得再次把同一quota阻塞计作第二次失败；非quota失败原计数不变。原claim不重记、may_add_risk/stop、第二次fake POST、±1atom、输出及终态断言均保留；不得用skip、禁用限流、宽松计数上界或删断言求绿。适配函数/复杂fixture放新quota测试叶，父保持≤1200；新R19反例全部放新叶。

拆分触发/顺序明确：若上述薄接线仍逼近父边界或将新增金融算法，停止并回主控，不凭本节扩叶清单；下一次fills实质扩执行时按R18既定方向先提取OrderVenue内聚实现，account实质扩读模型先提取对应reader，live实质扩账本先拆相关owner再回归；本项没有授权这些后续迁移或≥3600豁免。Implement顺序：先行为RED→小叶状态/解析/原synthetic边界→普通原出口→controlled mark seam→原读budget wrapper→所有原消费者GREEN/净化；不是先改生产参数试跑。

### R19.8 原消费者RED/GREEN、反例与可运行入口

SyntheticTransport不替换整套adapter：新增带默认实现的`rest_head`/body接缝，head提供StatusCode+HeaderMap及惰性body future，默认适配现有rest结果，旧ApiError转对应status/body；原rest实际调用只一次且发生在首次handoff内，不预读body。测试可在headers返回后卡住body、延迟/乱序完成，pending_post保留；生产与synthetic均进入同一quota/send_once，timing::net_call/synth_round_trip只标原交接，不被计为额外HTTP。新增独立test-only auth消息/响应材料默认保留旧auth_token shortcut供旧fixture兼容；D19认证专项显式启用走原GET /auth/message→fake签名→POST /auth两路，同一次401刷新也走这两路，不能仅把auth_token调用算HTTP。fixture不读配置凭据、不联网；未知REST/RPC必须拒绝，所有POST只原fake。

下列新测试限定名为Implement必须落盘的合同，不声称当前存在或已运行。RED先新增不依赖新生产符号的原消费者测试：同一真实adapter读一次synthetic429后再发同桶读，捕获transport第二次交接断言应为0，当前基线会继续发而行为失败；旧synthetic ApiError可返回429，RED不要求先有headers seam。再加controlled等待陈旧0POST的RED。不得用未定义API/编译失败/0 tests当业务RED；GREEN同一输入恢复后必须能完成当前读和原健康fake POST，不能全拒绝。

| SPEC | 新Rust限定名 / 原消费者与必要断言 |
|---|---|
| D19-01 | `service::predict_fun::request::quota_tests::original_routes_pages_auth_and_safe_attempts`：真实live_rounds_for、books::observed、原account/订单分页、冷auth+一次401；原transport与log handed_off一一对应、页批/auth/逻辑操作分列，账户内部market/category继承ACCOUNT。批量240本地/250反馈不混500；恶意path/query/body/header/错误secret哨兵不出log/Debug/事件/reader持久流 |
| D19-02 | `service::predict_fun::request::quota_tests::headers_windows_and_cached_credit_never_refill`：单三头/同标签多窗，冲突/孤儿/重复/W超4/8KiB/超8项/负数/溢出/0reset/未知单位；DYNAMIC/MISS/HIT/Age/Warning/s-maxage/UNKNOWN，验证S/H/G全窗，未知政策latch、坏缺不清约束，长窗覆盖不足保守禁发，无额外GET |
| D19-03 | `service::predict_fun::request::quota_tests::shared_clients_concurrent_and_late_feedback`：不同client/克隆/fixture秘密标签共一scope，余额小于并发数、正常并发账户腿；mainnet/testnet registry隔离、新run不充值，乱序和R-U/降L至S以下/降G至H以下，unknown占三桶但只一HTTP，4096历史及128在途/占位边界不丢账 |
| D19-04 | `service::predict_fun::request::quota_tests::headers_stop_peers_before_a_stalled_429_body`：头到body尚未结束即阻止同桶所有caller；另用原guard的首次poll立即Ready429+事件flush挂起/失败，证明flush前冷却已生效且无自锁/status丢失。正reset/0/缺坏/缓存与独立可校验更晚reset、迟到2xx/重复429、更早单独Retry-After；双时钟分别到边界/回退、独立桶不乱冻，原读typed429不是历史冲突 |
| D19-05 | `service::predict_fun::request::quota_tests::priority_fifo_capacity_and_cancellation`：P0/P1/P2真实request队列、同级FIFO、所有级别冷却，高级等待阻止新低级；取消/timeout/stop同tick、256队列/128Hold边界，drop未发释放恰一次，drop已发不退款，无busy loop或锁跨await |
| D19-06 | `bot::runtime::live_control::quota::controlled_quota_wait_rechecks_and_never_reposts`：原r16 adapter→签名/ACK→guard/AccountGate→raw first poll；短等待仍fresh一次POST；等待至10s/expiry/deadline等号、获额后429/stop、最后gate争用前后，0POST与Prepared/原未发释放；首次raw Pending/立即错/401/429/timeout/坏body/取消都1POST并保Unknown/风险。专门barrier证明quota检查先于mark、first poll在原State许可内且无quota Pending/sleep |
| D19-07 | `bot::runtime::live_control::quota::original_read_execution_settlement_budgets_include_queue`：原seed/check_runtime_account/sync_predict/order_wait/settle_controlled_live分别quota阻塞→恢复、连续119999/120000ms、已有更早since、deadline更早、暂停/UTC回退；blocked同tick先于成功处理，不凭单页或其它kind成功清零，receipt/request_at含等待。原drive继续或按既有停止，R17/R16/行情failed_ticks均不改 |
| D19-08 | `bot::runtime::live_control::quota::original_adapter_recovery_emits_strict_stream`及`healthy_quota_keeps_history_and_directory_savings`：同①11目标完整seed→两次观察及部分资格、②5系列冷/热和两页；真实HTTP/RPC对照无新增请求，合格旧详情/官方0读、当前全matches/本run claim及fresh现金保留；脚本429前后实际少发冷却内attempt且可恢复，原fake POST/账务/Final链不因quota旁路。生成原BTC5M_EVENT供Python首次write与strict reader；foreign hash/±1atom/输出故障/未知提交原负例保持 |

可运行入口（本阶段均NOT_EXECUTED；后续cwd=BOT，TARGET与TMPDIR显式为该worker scratch，剥离PYTHONPATH/PYTHONHOME，锁定离线依赖，不装包，不运行ignored/真实binary业务入口）：

```text
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::request::quota_tests -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::live_control::quota -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::request -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::account -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::fills -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::controlled -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::books -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::discovery -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::live -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::paper -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --bin btc5m_reconcile -- --nocapture
cargo check --locked --offline --all-targets --target-dir "$TARGET"
env -u PYTHONPATH -u PYTHONHOME CARGO_TARGET_DIR="$TARGET" /home/pascal/workspace/yquant-investment/.venv/bin/python -B -m pytest tools/predictfun/tests/test_btc5m_quota.py tools/predictfun/tests/test_btc5m_startup_history.py tools/predictfun/tests/test_btc5m_r16_integrated.py tools/predictfun/tests/test_btc5m_live_events.py tools/predictfun/tests/test_btc5m_control.py tools/predictfun/tests/test_btc5m_launch.py -q
```

test_btc5m_quota.py沿原test_btc5m_r16_integrated.py:114–144固定subprocess用途，精确运行`cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::live_control::quota::original_adapter_recovery_emits_strict_stream -- --exact --nocapture`，cwd=BOT/capture_output/timeout=120；须native0且1 passed、非空原帧，按单run/window/连续event_seq校验后，经原metadata、LiveEventStore、ended_from_native和read_live_run消费；同时沿原supervise fixture验证首次write，不另造合法事件。不得用固定拼candidate_tests的native_stream直接选兄弟模块。已有同候选回归可复用并注明，所有组必须非0用例、逐条native exit，不能日志末端exit代替。

计数报告按同脚本事件时点复核每次S/H/G/cooldown不变量及transport一对一；分别列普通/交易/unknown、route/caller、页批/auth/401、排队未发/已发取消、RPC/其它源/audit，统计不重叠相加。不重复归③为①24→2/部分24→4或②冷6→2/热1的收益；只报③当前fixture实际抑制的冷却前无效attempt。339–352/min及旧日志不是当前HTTP实测，缺生产证据就明确未测。

### R19.9 来源、失效/回滚与阶段交接

需求源均为RFC/SPEC R19：本地预算/多窗/缓存/429/优先级/120s/freshness不再选政策；四小叶、常数资源界限、反馈包络和task-local是落实这些已冻结要求的最小设计选择，不新增外部前提。Gate mark前seam来自实读原标记顺序，quota_reads来自实读原失败仅在返回Err计时，LIVE_PATHS来自原身份闭包，G3来自AGENTS与本轮实读。无公开APP身份时保守合并部署可能过限流、反馈包络/历史覆盖保护可能降低吞吐、持续P0可令P2超时、不支持fresh政策终身拒绝及未知外部调用可能仍先429，均为明确风险；不保证零429或≤5s必成交，不放宽10s或deadline换收益。无其它需求/设计open。

scope只有进程寿命，没有持久恢复/调参端点；停止候选并由主控以后选择原①②已验源码重新完整启动，是回滚边界，不在运行中清限流槽/切旧缓存、不删除guard/seed/风险/stop。离线回滚不授权真实部署，旧binary及四pin不动。本卡只静态文档，不跑业务或生产探针，不宣称③实现/独立PASS/生产配额效果。完成后主控核RFC/SPEC/Design V1.18及本节精确allowlist/G3/可执行边界，再单独解除t_b73c5571行政HOLD；parent done不是Implement许可，独立Validate仍由t_ad28da03承担。后续报告/必要证据仅用`data/reports/2026-11-26-btc5m-rest-quota-part-3/`，计划/状态/交接仅Kanban，不建任务镜像。历史被拒scratch快照/复合身份备份保持NOT_EXECUTED且不重试/替代，不作为前提；本次原生read_file/精准patch独立授权。

## R18：第①项启动已核清历史基线最小设计（2026-11-26）

### R18.1 生效范围、当前基线与唯一增量

本节落实RFC/SPEC V1.17 §R18的已批准政策，不重新要求全部REST字段永久不可修订，不引入60秒或其它TTL。仅启动已完整核验、最终结算且现金账务核清的旧历史，在同run后续完整账户观察中免逐条订单详情及官方market/category解释。②③④后续未冻结/未实现。现行§6.9“不以旧缓存代替完整官方事实”对启动认证、无资格历史及本run新结算继续适用；只有本节资格成立的启动历史解释是明确例外。通用MarketData::settlement_market、PredictFunClient严格category读取、本run settle_controlled_live/revised_result及Final轮询不改。

定向实读源码基线（BOT相对路径，行号只辅助，符号为准）：

| 原消费者 / 已有能力 | 本项最小增量 |
|---|---|
| account.rs::reconcile_account_history:628–816，每次账户matches从第一页到末页，history_proven已复用Final完整净贡献 | 保留原全分页与已有记忆化；只补启动基线所需当前matches经济/身份投影比对，不重建增量历史管道，不重报既有收益 |
| account.rs::explain_positions_mode:461–505 / official_settlement:531–577，每个缺失历史token仍严格读market/category；claimed_cash_matches逐atoms | 把同一原解释及其必要历史owner移到一个叶子，新增已核清启动历史命中分支；未合格仍原严格分支/typed失败 |
| account/runtime_claims.rs::read_runtime_account_observation，四腿/后续balance和positions链证据，closed参数区分启动与本run claim | 原账户事实真读不变；只有历史解释可命中，完整成功才暂存待提交材料；本run bound_claims循环54–128保持原读取/核销 |
| live.rs::seed_predict:648–784，账户完整、精确现金/预算、identity、open、二次positions一致、原baseline、STARTUP输出 | 在原首次seed前开启冷scope；全部原成功且STARTUP flush成功后提交历史基线。已有baseline分支继续原check_runtime_account，不再开启冷scope |
| live.rs::check_runtime_account:938起，原snapshot+本run净量/现金/claim唯一atoms核销 | 不改其账务算法，继续真实当前receipt/generation；旧claim仍属opening baseline，不能当本run新收益 |

旧11条保存输出不被本设计认证；引用调查中的5 claimed_win/6 settled_zero及24→2仅为条件模型。实现必须用synthetic transport经原历史Final/官方结果/账户/seed形成资格。不存在“先注入eligible=true”或仅mock claimed_win的健康正例。

### R18.2 最小状态、输入来源与提交接缝

只新增生产叶`src/service/predict_fun/account/startup_history.rs`，由原account.rs注册。它拥有原历史净贡献/缺仓解释算法及同run元数据，不是第二账户账本、通用结果cache或finality平台。PredictFunTrader只增加一个`RwLock<StartupHistory>`及构造默认空值；不改AccountSnapshot、RuntimeAccountObservation、ExecutionSnapshot、RunContext、wire/seed/proof的公开必填形状。

内部状态只有未启用、待提交、已提交三阶段语义（用Option组合即可，不新增公开状态协议）：

- scope由原`broker.controlled`的run_id、原ControlledLiveState.options.risk_window_id、当前AccountIdentity、原client.deployment及每目标资产route绑定。scope不包含当前策略market或execution generation；进程/Trader实例所有权是额外寿命边界，不序列化、不通过ConfirmationSlot跨Trader转移。
- 待提交材料来自本次原`read_runtime_account_observation(None)`全部成功的返回：精确AccountSnapshot、该次完整历史/net总量、每个已Final且accounting_complete的原订单身份/净贡献，以及原严格Confirmed解释。仅在全部positions链证据和原错误出口成功后暂存，不能在official_settlement刚成功时激活。一次失败废弃该次待提交材料；闭合前新读不得借其跳读。
- 每token条目只保存必要的market ID、有序YES/NO pair、目标token/BUY或SELL贡献侧别、condition/neg-risk/yield/exchange/collateral/CTF/adapter route，关联启动声明hash及原ProvenHistoryOrder净贡献、该token净总量、原SettledZero或ClaimedWin解释。正/半赔付条目必须属于原claimed_cash_matches和seed现金等式共同接受的那次snapshot；没有逐订单完整账务与原官方解释不能靠现金吻合补资格。零净量/已持有未结算对象不造新settlement资格，继续原history_proven/严格路径。
- 完整执行证明使用原ExecutionSnapshot的Final/accounting_complete结果及原已验证经济投影；不另发明“最终性等级”。已读取的启动严格round事实保留原market/round/价格/provider/争议判定依据，解释沿原0/0.5/1规则，不把状态字符串当完整结果。原official_settlement/settle_from_facts事实上不校验provider、feed symbol或起止时间，故完整元数据只在新基线资格层另外计算：实际已读market.variant为CRYPTO_UP_DOWN、feed_symbol为BTCUSDT、round_facts.price_feed_provider为CHAINLINK，starts_at/ends_at均存在且相差300秒，起止价格沿原合法性及Confirmed判断。任一附加字段缺失或不匹配，仅不暂存该token为可复用成员，继续原严格读取，不改变原snapshot.positions_explained/启动准入/通用结算结果；原身份/金额/官方结果冲突等错误不降级。可提交空/部分合格集，但完整BTC5正例必须真实命中。必要内部资格/元数据由本次真实tradable读取投影，不再发验证GET，也不增加公开DTO必填字段。只保留本项必要投影，不复制所有REST原文或秘密。
- 保存每个基线hash在账户级matches中的规范经济多重集，用于后续全量读比对：取账户所属leg的hash/signer/outcome token/quote_type、amount/price、fee的存在性/type/amount、交易hash/执行时间/角色，以及所属market身份/pair/route。数值沿原精确解析；缺字段保留unknown形状，不能补0。按值排序/多重集比较，分页或事件顺序不同不算变化；不以整个ApiMarket的Debug串作为经济指纹，避免无关描述变化使全部miss。它是已读事实变化检查，不替代原订单账务证明。

OrderVenue仅增加两个同步、无I/O、默认Ok(())的窄方法，PredictFun的既有fills.rs impl只委托叶子：

1. `begin_startup_history(&self, run_id: &str, risk_window_id: &str) -> Result<()>`：仅在首次seed且原baseline为空时调用。开启新的冷作用域，清除前作用域候选/已提交历史基线；若Trader被复用到新run，连同旧history_proven一并清除，使新启动不能偷用旧run的详情证明。正常第一次也以冷启动开始；同run正常账户检查不调用此方法。无controlled上下文不启用本特性，普通venue/paper默认不受影响。
2. `commit_startup_history(&self, run_id: &str, risk_window_id: &str, snapshot: &AccountSnapshot) -> Result<()>`：只接受同scope、与待提交原完整snapshot精确相等的原seed输入，以及所有必要历史/官方/账务材料。先完整检查，再一次锁内发布不可增长的启动成员集；没有合格历史可提交空集，但有合格目标的fixture必须真实命中。缺待提交材料/身份冲突沿原FactIncomplete/AccountMismatch/ReconciliationRequired类型拒绝，不默默全miss。对同scope同输入重复提交只幂等，不重新延长寿命；已有矛盾不可被提交清除。

`seed_predict`沿原operation lane：baseline为空→begin→原account_snapshot→原所有准入和positions复读→原record_account_read/baseline/opening_claim_cash/STARTUP event→flush成功→commit→返回成功。run/window键和snapshot在原锁内取克隆，调用seam时不持State锁、不在锁内await；叶子发布也不跨await持RwLock。flush或任何必要检查失败均不提交，原stop/gate出口保持；原baseline先写后flush失败的既有行为不因本项获得历史资格。启动前原launcher双fresh/完整审计仍各自执行原native reader；独立reconcile进程没有Broker commit，不能加载旧proof或输出文件取得资格。本项不改launcher准入/恢复政策，不把双fresh证明重做成新协议。

### R18.3 后续调用链、命中与冲突规则

后续同一原Trader/Broker：runtime_account_observation→原positions全分页→原reconcile_account_history完整matches→当前account/chain余额/open及链positions证明→explain_positions_mode的历史解释→原Broker精确核销/receipt→原producer。join并发、错误优先级与原门禁保留；命中不能提前返回整个账户读。

| 条件 / 原输入 | 唯一处理 |
|---|---|
| 当前完整账户matches与固定启动hash投影一致、scope/market/pair/route及token净量未变，缺失历史token确为启动已核清成员 | 复用保存的原净贡献与SettledZero/ClaimedWin解释，免旧详情与official_settlement调用；不请求额外验证GET，不重写旧观察时间 |
| 当前普通market切换、当前execution generation推进、跨tick或超过60秒、缓存被访问 | 基线不失效、不刷新、不扩成员；当前receipt仍由当前真读产生，不能将历史输入标fresh |
| 新foreign hash/token | 原全分页及声明检查先行，仍UNEXPLAINED_HISTORY/原必要证明；不因任一旧token命中短路整个扫描 |
| 基线hash的matches经济集合新增/缺失/数量/费用变化，token重新出现、净量或已读identity/pair/route不一致 | 不能继续命中或只清为普通miss。基线所属已证明身份/净量冲突沿原typed AccountMismatch/ReconciliationRequired/FACT_CONFLICT硬保护，保留原风险、预占、证据与首因stop；未证明的新对象沿原严格证明。不靠重读成功覆盖已知矛盾 |
| 完整页/链/余额/挂单等任一当前必要读失败 | 原typed失败及固定budget/streak路径，不输出“完整命中账户”，不stale-if-error；临时ReadUnavailable恢复不自动清除历史成员，也不撤销已硬停 |
| 本run新增/本runbound claim/未结算或未到账 | 永不加入固定启动成员；官方结果、execution generation、链库存及发布后fresh现金仍原路径，R16两种到账顺序/±1atom/未知提交保护不变 |
| 真正换run/window/account/deployment/资产route或重启 | 不继承资格；新Trader默认空，新scope先begin并重新完整启动；运行中观测到scope漂移按原硬保护，不自动带旧基线重启 |

在原read_positions及matches逐页处理处，先对涉及基线目标的当前ApiMarket/账户leg做叶子的必要身份/route/经济投影检查，再沿原remember_market；不能让新数据先覆盖known绑定再自证一致。对命中时的market_for_token当前已知绑定也复核。沿原读取实际已给出的、可确定的官方结果矛盾不能忽略；缺少category/round字段的精简matches不是完整官方结果，不用缺字段推断修订或新添GET。未读取的远端结果修订/重组明确不检测、不声称“无修订”。本run通用settlement_market/revised_result原比较不改，也不截断其矛盾出口。

旧ClaimedWin可作为历史解释再次投影，但不再用启动budget对运行期余额重新执行claimed_cash_matches；当前余额会因本run交易合法变化。只有启动已核清旧claim可复用该解释，未知claim仍原严格分支；历史解释不能把本run bound_claims变为已到账。旧现金已在state.live.baseline和opening_claim_cash中，仍由原check_account_delta_with_claims及唯一credit提交者核对本rundelta；基线hit本身没有任何credit/收益/释放风险动作。

### R18.4 Implement精确allowlist、身份与G3

下表是本项唯一生产/测试允许集，均相对BOT；旧§R17/§R16/§10清单不累加，标新为待实现。本Design阶段只改本文，不修改表内代码。

| 精确路径 | 允许的最小职责 |
|---|---|
| src/service/predict_fun.rs | Trader单一StartupHistory字段/默认空初始化及必要类型引用，不改通用market/category或发现逻辑 |
| src/service/predict_fun/account.rs | 注册/重导出新叶及cfg(test)的pub(crate) startup_history_tests；把下述原历史/解释owner同义迁移；read_positions仅叶子身份冲突检查，保留分页/原顺序 |
| src/service/predict_fun/account/startup_history.rs（新） | 原历史净贡献/缺仓解释owner、内存scope/候选/提交/命中和已读冲突检查；无新客户端/公开状态/后台任务 |
| src/service/predict_fun/account/runtime_claims.rs | 原完整成功末端暂存候选、必要历史输入接线；bound_claims原算法/读频率不变 |
| src/service/predict_fun/fills.rs | 既有OrderVenue impl两个同步委托seam；不改当前订单sync/Final/expiry/签名/发送 |
| src/service/venue.rs | 两个默认无I/O方法/docstring；不改DTO必填形状/其他venue实现要求 |
| src/bot/runtime/live.rs | 首次seed的begin/成功flush后commit及原失败分派；不改runtime账户delta、read预算或发送 |
| src/bot/runtime/live_control.rs | 仅cfg(test)+path注册startup_history回归；不改状态/账务/风险门 |
| src/service/predict_fun/account/startup_history_tests.rs（新，cfg(test)） | 原Scenario/historical_trader/SyntheticTransport的历史overlay/逐route计数及D18原账户反例；可导出必要pub(crate)fixture供Broker复用 |
| src/bot/runtime/live_control/tests/startup_history.rs（新，cfg(test)） | 原Broker首次seed→连续账户观察→本run新交易/claim/producer原生组合；复用candidate_tests/r16_fixture，不增加第二runner |
| tools/predictfun/btc5m_control.py | 仅LIVE_PATHS成员闭包更新；现有四pin/路径、supervise、reader及恢复逻辑不动 |
| tools/predictfun/tests/test_btc5m_control.py | 仅当前LIVE_PATHS/成员数量/当前源身份断言的机械迁移，不改历史候选hash断言/旧证据，不添金融case |
| tools/predictfun/tests/test_btc5m_startup_history.py（新） | 复用现有metadata/ended_from_native与LiveEventStore/read_live_run，沿原R16精确cargo fixture调用模式消费本项真实Rust输出；旧candidate_tests流可用原native_stream，不手造健康金融流 |

LIVE_PATHS保留原全部成员，仅补当前缺失且本次确实修改的`src/service/predict_fun.rs`、`src/service/venue.rs`与三个新测试/生产Rust叶及新Python测试；原已列路径去重，不另造manifest系统。新三Rust叶是startup_history.rs、startup_history_tests.rs、live_control/tests/startup_history.rs。当前controller的public_identity及严格reader使用原规范计算身份，测试按最终实际集合算数量，不能照抄旧89。不更新LIVE_BINARY、LIVE_BINARY_SHA256、RECONCILE_BINARY及其hash四pin，不覆盖旧binary或生产activation/guard；候选源码身份变化不等于现行生产selector已放行。以后部署需主控另行绑定，不由本项自动部署。隔离cargo测试必须构建本次源码，不拿旧binary验证新Rust。

G3实读入口行数：account.rs2926、live.rs2722、predict_fun.rs2336、fills.rs2395、venue.rs1074、live_control.rs1821、btc5m_control.py2300、test_btc5m_control.py2447。主控AGENTS G3是约束来源，以下是本Principal对本项的具体拆分/迁移设计，不授≥3600豁免：

- account.rs已在2401–3599架构例外：先把ExplainedPositions、OfficialSettlement及impl、ProvenHistoryOrder/add_history_total，以及explain_positions_mode/claimed_cash_matches/official_settlement/reconcile_account_history迁至上述一个叶子；不迁RPC/AccountGate/confirmation/原大tests。parent必要`pub(super) use`保留原ProvenHistoryOrder类型路径；兄弟runtime_claims消费的方法/字段用最小pub(super)，重定位super路径但不复制算法。原冷历史fallback、完整分页、错误顺序/类型、币种/round/pair、atoms规则逐项保全，parent最终须低于开工2926，不为降行删断言/注释。
- 新叶职责限启动历史净贡献与结算解释，含新逻辑最终≤1200；新增测试各≤1200。若主体超界，停止并报告具体拆分缺口，不自行再造第二结果层。迁移顺序为原owner同义提取→原account/fills冷历史回归→scope/提交/命中→当前读冲突接线→原Broker及producer消费者；迁移后必跑原account/r16_tests/fills回归，尤其零成交冷绑定、unknown/unclosed及foreign hash，保证不是仅新helper通过。
- live.rs只增加薄startup调用且保持<3600，不迁整个runtime；新增算法与fixture都不进该父。predict_fun.rs只加字段/初始化保持≤2400；venue.rs保持≤1200；live_control.rs仅测试注册保持≤2400；controller只增加成员保持≤2400。下次相关增长涉及新生命周期/新解释类别或要突破这些边界，先另给具体Design，不能拿本节继续堆功能。
- fills.rs2395处只增加两个trait委托，算法全部在新叶；允许因该薄接缝进入2401–3599，但保持<3600，独立Validate必须核其仅委托且无执行语义增长。若后续再实质扩执行职责，先将原OrderVenue实现作为内聚单元迁到fills/venue.rs并保留原注册/接口、重跑fills/controlled与Broker回归；这只是拆分触发/目标，不授权本次创建该额外路径或迁大段执行器。
- test_btc5m_control.py2447为现有架构例外，本项只机械改身份集合/数量，不新增case/fixture，金融消费者放新Python叶；parent不净增长新职责。若要扩controller行为或再加金融用例，先拆该专题到colocated测试，不叠在父。各父真实最终行数与净delta由Implement/独立Validate记录，不把本Design入口数冒充最终数。

### R18.5 RED/GREEN与反例矩阵（本阶段未执行）

原外部边界只用已有SyntheticTransport/Scenario/BookTransport/r16_fixture；新wrapper仅返回合成REST/RPC事实并计数，sign/POST在历史只读场景必须panic或0。Broker的本run交易回归只调用原单次fake transport，不启动paper/live命令、子进程交易或真实API。下列新限定名是实现必须落盘的测试契约，不声称当前已存在/已PASS。

| SPEC | 新native用例/原消费者与关键断言 |
|---|---|
| D18-01 | `account::startup_history_tests::cold_reads_require_commit_and_hot_reads_skip_cleared_history`、`live_control::startup_history::startup_history_survives_ticks_markets_and_generations`：真实冷account/历史Final→seed→至少两次独立完整check_runtime_account，fixture clock推进超过60秒且进入下一市场/当前generation推进；合格旧详情/market/category增量均0，当前账户/positions/open/全分页matches仍有请求，当前receipt更新。11独立market/token的synthetic规模逐条列资格；与同输入未提交原严格路径对照，不注入合格标志 |
| D18-02 | `account::startup_history_tests::only_complete_final_official_and_exact_cash_can_commit`、`live_control::startup_history::failed_seed_never_activates_history`：赢/零/半兑付原完整成功为正例；未Final/会计不全/未发布/争议/原必要事实缺失/官方pair矛盾/未到账/±1atom/页失败、positions二读变化/输出flush失败仍沿原失败且不得激活；provider/feed/variant/起止时间及300秒等新增免读元数据不合格时，仅不加入基线，原cold读取原本成功则继续成功，可commit空/部分合格集，下一次对应目标仍须发生官方GET。正例必须用完整BTC5/CHAINLINK raw DTO overlay，不能拿缺轮次的旧sports fixture冒充完整资格；单独证明旧sports正常冷路径不回归。分别先成功读后seed失败，证明待提交不是有效基线；原冷reconcile两独立实例真读仍不借上次内存/文件 |
| D18-03 | `account::startup_history_tests::unpolled_revision_is_not_claimed_detected_but_observed_conflicts_stop`：合格后只改不会被请求的远端旧category，断言无额外GET且无“已检测”结论；另从当前matches/positions/known绑定注入真正已观测身份/结果矛盾，typed硬失败且旧证据不替换。无资格对象market/category typed HTTP/transport/schema原出口保留；本run revised_result仍跑原负例 |
| D18-04 | `account::startup_history_tests::complete_matches_detect_new_or_changed_history`、`live_control::startup_history::new_scope_starts_cold`：第一页到末页、重排同集合不失效、新foreign hash/token、已有hash新增/缺少经济leg/费用或净量改变、持仓重现/±1atom、wrong route/identity、缺页/循环/HTTP失败；重建Trader/换run/window/deployment均不继承。普通market/generation正例不得被做成每tick全miss |
| D18-05 | `live_control::startup_history::opening_claims_are_not_credited_again`、`startup_history_keeps_current_claim_cash_checks`：连续读后opening旧赢/零/半兑付的cash/PnL不重记；同Broker当前新订单经原Final/official/bound evidence/精确cash核销，两种到账顺序与发布后fresh读、未burn/未到账/错净量/±1atom均继续原结果。导出原native事件供新Python叶first-write→严格reader，验证READY恢复与硬stop不撤销；不只检查mock tuple |
| D18-06 | 运行原account/fills/controlled、live_control的R16 cash/degrade/order_wait及paper相关回归；原deadline/120s失败budget/10s freshness/sticky stop/未知提交/阈值、Closed+Accepted sync、settlement_market/revised_result不改。原launcher双fresh/审计回归与reconcile binary单元测试只用fake外部边界；静态确认无proof/pin/launcher语义变化 |

RED先在开工原消费者形成D18-01连续观察route断言，预期仅“旧官方结果仍重读”失败；不能用缺新API导致编译失败冒行为RED。原history_proven详情请求本就为0的热态不是新增RED。随后同义提取/最小GREEN/净化，记录每个测试非0执行数和native exit；GREEN必须真实同实例跨观察命中，不能以全miss/同一次去重/手工预算模型签收。

计数wrapper记录method+实际路由+每次观察区间，不记录bearer/body/真实账户。普通REST仅计实际普通路由，交易桶单列`/orders`及子路由（详情/全量或单订单matches/open），RPC、冷auth及其它源另列。分别列启动、已有history_proven节省、本项新增检查与冲突成本及至少两次后续观察总量；以SPEC §R18.3公式复算真实计数，合格L_i及交易桶旧详情后续请求必须0且普通REST净减。H_i普通桶份额只按实际归属计，订单详情不混到普通桶；V/D本方案正常hit无额外GET。未轮询变化不作为冲突覆盖，不用离线计数宣称生产quota或历史HTTP总量。

可运行入口（Implement/Validate执行，本Design仅静态核对；cwd=BOT，TARGET/TMPDIR显式取当前worker scratch，锁定离线依赖、不安装；先执行新定向用例再受影响原回归，已适用同候选结果可复用）：

```text
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::account::startup_history_tests -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::live_control::startup_history -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::account -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::fills -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::controlled -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::live -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::paper -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --bin btc5m_reconcile -- --nocapture
cargo check --locked --offline --all-targets --target-dir "$TARGET"
env -u PYTHONPATH -u PYTHONHOME CARGO_TARGET_DIR="$TARGET" /home/pascal/workspace/yquant-investment/.venv/bin/python -B -m pytest tools/predictfun/tests/test_btc5m_startup_history.py tools/predictfun/tests/test_btc5m_r16_integrated.py tools/predictfun/tests/test_btc5m_live_events.py tools/predictfun/tests/test_btc5m_control.py tools/predictfun/tests/test_btc5m_launch.py -q
```

原`test_btc5m_live_events.py::native_stream`固定拼`candidate_tests::`，不能直接用于本项兄弟模块。Python新叶不改该helper：沿原test_btc5m_r16_integrated.py:114–144的固定用途subprocess模式，精确调用`cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::live_control::startup_history::<固定fixture名> -- --exact --nocapture`，cwd=BOT、capture_output、timeout=120；同时断言native exit=0及1 passed，筛选原BTC5M_EVENT帧、严格校验单run/window和连续event_seq，再用原metadata/LiveEventStore/ended_from_native/read_live_run消费。这里仅为已有单元fixture的测试调用，不增加业务runner/客户端；需要旧candidate_tests流时才复用原native_stream。只选普通离线单元测试，不执行ignored/联网用例或真实binary入口；无依赖/权限时保留NOT_VERIFIED，不自行安装或换工具重放被拒动作。

### R18.6 风险、回滚与阶段交接

来源/必要前提逐项明确：启动资格/无TTL/只同run政策来自RFC/SPEC R18及Pascal明确决策；两个trait方法和单叶状态是原seed成功与adapter所有权分离所需设计；当前matches投影检查来自R18不能遮蔽新历史/经济变化；G3提取来自AGENTS及上述实读行数；身份清单仅沿原LIVE_PATHS契约。没有新外部授权、不可修订证明或确认数门槛。收益取决于启动实际合格历史数量、普通路由/category存在、分页与额外消费者；24→2/288→24/min仍只是条件上限，不宣称本项解决所有配额放大。

已接受风险是未主动读取的旧字段修订/重组可能不可见；当前已读矛盾仍原硬保护。基线内存丢失只增加下一次完整启动读取，不能跨run恢复；旧proof/报告不改。回滚是停止使用该离线候选、以后由主控选择原完整读取源码/候选并重新完整启动核验，不热切换运行中缓存、不删除guard/seed、不清已有stop或风险。本卡不执行回滚命令/部署，不commit/push/reset/stash/restore/checkout/clean。

本阶段只修本Design与§6.9适用范围/元数据/尾注/版本记录，RFC/SPEC只读且需求未变；三实体当前为RFC V1.17 §R18、SPEC V1.17 §R18、Design V1.17 §R18；需求阶段两文档当时所记Design V1.16指针，在主控实现前Gate同步为现行V1.17，保留原阶段作者/执行历史，不改变本节设计或需求。无open需求/设计冲突后交接既有Implement，行政HOLD须主控另放；后续保存最终source闭包/HEAD、真实命令/cwd/env/native exit/route计数/覆盖与未测项至本项`data/reports/2026-11-26-btc5m-rest-quota-part-1/`，不是另建状态或任务镜像。Implement自测不等于独立Validate；未实现/未运行的RED/GREEN、真实账户、生产配额及真实/模拟交易均不签PASS。旧可选scratch快照/身份复合命令被拒的历史保持NOT_EXECUTED，本卡不重放、不依赖其备份结果。

## 发送前保守 edge 预检与候选级拒绝增补（2026-11-25，Pascal明确授权）

本节为用户本次“两个事情一并优化，由主控接手”的窄行为增补，优先于历史将所有SIGNED_BOUND_UNPROVEN笼统硬停的表述，不重开R17/结算/接管工程，不修改最坏资金或份额证明。分开“证明缺失/矛盾”与“已证明约束下经济性不合格”。本节不是已测试或生产放行结论。

1. 仅受控PredictFun live候选进入原下单准备时，在本候选RESERVE/sign/POST之前，用已有冻结gross数量Q、候选fee_rate_bps、candidate.fair、候选限价下原reservation现金A与原min_edge，按最终保守检查相同整数公式预检。N_min=Q-floor(Q*b/10000)；V=floor(N_min*fair)沿原exact_floor_mul；所需利润原子量沿原cash_at_limit_atoms(Q,min_edge)。仅V-A>=所需利润才继续；经济性不通过跳过候选、无attempt/预占/签名/POST，不停止窗口。预检是原live Broker准入，不修改共享core/paper模型输出及初筛fee模型，也不保证之后账户/时效/真实签名检查通过。
2. 原guard所有身份/hash/数量/fee/route/签名/receipt/generation/风险检查必须先通过；已证明且正的N_min下，仅经济性不合格、阶段仍为发送许可前的Candidate且原attempt仍Prepared/NotSubmitted时，使用原typed CandidateRefused/封闭INPUT_CHANGED，诊断保留EDGE_BELOW_MIN。沿原release_not_submitted仅释放自身预占、保留hash/tombstone及审计，清本候选，不stop、不takeover，下一原tick产生新candidate再评估；不重试旧candidate。
3. 在Window/send-permit或may-have-submitted/unknown/已发阶段，不扩大软拒绝；无法证明bound、零/非法数量、fee/route/identity/hash不符、算术或取时错误、账户异常、ACK/输出/父失联、loss latch等继续原硬保护。不能仅凭NOT_SUBMITTED或字符串包含edge把其他错误降级。不撤销已有stop，不重启旧run。
4. 共享小函数只复用已存在的minimum_net_shares/exact_floor_mul/cash_at_limit_atoms整数规则，预检和最终guard共用经济性判断；费率签名域原cap、min_edge=0.03、min_secs_left=30、10s新鲜度、预算/敞口/损失阈值、allowance、R17等待/Final、结算及接管均不改。
5. 原生回归分别证明：真实core合格但保守不足的历史参数候选在原Broker预检0sign/POST/RESERVE且运行继续；原guard已准备场景的纯经济性拒绝为typed候选级，Window/真实无证明仍硬错；拒绝后同一Broker/adapter/core下一新候选正常单次fake POST，旧候选不可复用。保留等号/±1atom、零数量/坏费率/身份/bound/未知发送反例，并通过原producer→Python严格reader消费。公式回算不是native RED；必须先原生RED再GREEN。

实现限定BOT原controlled.rs（小经济性helper）、taker.rs（仅准备前预检）、live_control.rs（仅已证明经济性分级）、原live004_regression.rs回归。必要原fixture最小参数化可用tests.rs/controlled/r16_fixture.rs，不新增平台/runner/schema。live_control.rs已1201–2400受控，本次仅替换原check_locked分支、职责不增，不继续堆无关逻辑；共享算法放controlled.rs以保持父职责。两binary重建至本主题新candidate-edge目录，旧制品不覆盖；原control selector及signer reader pin机械绑定、完整source身份新冻结。原shell/生产activation/guard不改，代码绑定不等于启动许可。本次Light Implement→独立Validate，0open才能离线签收，无真实账户/交易/生产写。

## 6.6 原入口已知 payout-owner 审计误停的受限交接（2026-11-25）

Pascal 已授权在原 `start-btc5m-live.sh → btc5m_launch.py --auto-prepare` 补齐本类准备。此条只覆盖已知 legacy reader 把同 market/token 的零风险未提交 attempt 计入 payout owner 导致的 `OUTPUT_INVALID / AUDIT_UNAVAILABLE`、缺 final；不是通用 audit reset。旧 run、events、ended、seed/native 均不改写；恢复证明是新 launch-attempt 的派生证据，不是原 final，不把旧 audit 标 COMPLETE。

资格必须同时满足：旧 metadata、公配置、guard candidate digest、activation、seed/native hash、初始 STARTUP 对账/C0 完整绑定；旧已保存 prefix 每条按 canonical reader 严格重放。只接受已确认的 legacy reader/controller SHA 和旧 run 冻结的 legacy 交易 binary SHA（不是当前升级候选的 selector SHA）；该历史 binary 的发送前 PREPARED 必须先落盘并获得 ACK，controller 在第一条输出拒绝后关闭输入且不再 ACK。所有 prefix attempt 必须为有完整 Final execution 的已接受经济订单，或全轨迹从未发送且 CLOSED、无 execution/venue/reserve/applied 的零风险尝试；真实经济 owner 必须唯一且全部已纳入最后完整 reconciliation 的 generation，无未决发送许可。其它 stop、loss latch、未知提交、缺页、未闭合、强杀/清理异常均拒绝。

首个 stop-output 必须完整未截断、stdout、换行且 child 正常退出，恰为 prefix 下一序号的 payout。只允许其中唯一 token 脱敏槽从该 market 唯一已审计经济 owner 派生；长度须与所记原长度一致，派生帧须通过完整严格 stage，且确有同 identity 的零风险候选可解释原唯一性失败。该派生帧不写回旧 events、不当作原始 wire，不独立证明现金到账。

下一 C0 = 旧 public C0 − 全部本窗已审计净买入成本（不是 fresh balance 拟合）。保守按全部成本检查旧及新损失阈值；不放宽任何预算/交易限额。预期历史 = 旧 native 全部 claimed_win/settled_zero + 每个唯一经济 owner 的已校验结算记录；必须精确无序多重集相等，任何新增/遗漏/重复/字段变更拒绝。两次原生 fresh reader 都须完整、分页完毕、账户一致、明确 `positions: []`、无 open、已解释历史、gas 达标；`cash − 全部已到账 claimed_win = 独立 C0` 到 atom，完整账户 facts 一致。正赔付要求 fresh 原生 claimed_win 已确认，不以 CASH_PENDING 或估计权益代替。本受限类别仅接受已审计零赔付或全额赔付，DRAW/其它比率继续拒绝，不推断新的结算语义。

只在上述证明完成后沿既有完整 guard CAS、activation drift、锁及新窗口机制交接。新 attempt 单独保存 prefix/stop/seed/native hash、派生标记、成本和 C0、完整预期历史及双 fresh hash。保留旧窗口失败事实。原 shell、双 binary/4pin、reader、guard、signer、Rust 和策略/阈值均不改；不新增 CLI/启动器、服务或自动重启。

G3：launcher 只保留原流程编排和新分支挂接；纯审计资格与预期历史推导放 `btc5m_payout_recovery.py`，无网络/凭据/子进程/业务写入。controller 只在 LIVE_PATHS 增加该 helper 和回归叶，不扩展职责。受控扩张仅用于本受限分支；下一次新增独立恢复类别前重新审查提取，不把证明逻辑持续堆入 launcher/controller。新增测试独立 colocate，复用原 native_main 假外部边界；范围由独立 Validate 审核。

验收为 Light Implement → 独立 Validate，全部正反例和保护身份通过且 0 open 才 `PASS_OFFLINE_RESTRICTED_PAYOUT_AUDIT_TAKEOVER_ONLY`。离线 fixture 不表示真实账户已闭合；真实对账与启动仅由未来用户原入口调用触发，本次研发不读真实账户、不改生产 guard、不启动交易。

## 结算辅助 GET 的账户错误出口补齐（2026-11-25）

本节是既有 R14/R16 读取失败分层遗漏的窄修补，不改变策略、账务、预算、时效或风控契约。真实 `253cedc2d9f845ac` 只保存了 `RECONCILIATION_REQUIRED / UNKNOWN`，没有底层 HTTP/body；不得据离线复现断言历史请求是 429、503、超时或资金异常。

`account/runtime_claims.rs::read_runtime_account_observation` 唯一结果出口复用 `request::account_read_error(error, "RUNTIME_ACCOUNT")`。包括官方 market/settlement 的辅助读取在内，typed HTTP/reqwest 错误沿原 ReadUnavailable → 既有固定 read-failure streak 降级，期间不新增风险；完整账户读恢复才沿原入口恢复。连续故障不重新锚定预算，超限仍硬停，已硬停不得因后续成功读解除。serde/schema 错误仍 FactIncomplete 硬停；既有 VenueError、身份/generation/账务冲突原样保留；未知非 typed 原因仍 UNKNOWN 安全硬停。不记录 raw body、URL 或凭据，不靠字符串猜测瞬态。

生产逻辑只改上述小出口；native fixture/test 只扩原 `controlled/r16_fixture.rs`、`live_control/tests/r16_cash_drive.rs`，Python 严格消费原生输出只在原 `test_btc5m_r16_integrated.py` 加用例，不扩大 `account.rs`、`live.rs` 或父模块。回归覆盖同 broker/trader/core 的成交→官方结算/到账→GET 故障→读取恢复→下一新候选单次提交，正/零赔付、HTTP/reqwest 类型、非法数据、未知原因、固定预算耗尽与重复读不重复记账。

双 binary 离线重建到本主题 `candidate-settlement-read` 新目录，只机械更新原 controller/signer 的四个 path/hash pin 及对应测试。§6.6 的 ACK 证明仍严格绑定旧 run 的三个 legacy SHA；当前新候选按现行身份/双 fresh 门单独核验，不要求它等于历史 binary，也不泛化 legacy 资格。`qualify` 去掉无关当前 selector 参数，调用点同步；旧证据与未知停机类别不改。本轮不为 `253` 的 UNKNOWN 新增交接类别，原入口仍须保守拒绝该未闭合旧窗口；离线修复不等于可直接启动。wrapper、旧 run、seed/native、guard/activation、配置及交易阈值均不改；保留独立 Validate。

## 6.9 结算辅助读取误停根因修复（2026-11-25）

Pascal批准按根因复核建议直接修复，Implement=YQuant，独立Validate保留；本节取代§6.8对category缺陷“本轮不修”的后续执行范围，不追改历史。历史4549具体HTTP仍未知，保留旧INCOMPLETE/证据、生产双binary/四pin/activation和原启动接管。仅研发修复，不含生产构建绑定或实盘启动。

在原MarketData加默认委托market的settlement_market；仅PredictFun覆盖为同一私有market读取owner的严格category模式。普通market保持可选fallback，必需结算读取的typed HTTP/transport保留至既有account_read_error；不复制解码。启动认证、无R18资格历史及本run新结算不以旧缓存/仅WON或LOST代替完整官方事实；同run已核清启动历史解释仅按§R18例外复用，不要求周期重读。official_settlement原严格判定与settle_controlled_live路径保持，schema/成功但缺事实/身份和份额或实际已读官方结果冲突仍按原硬停；未轮询的旧字段修订不宣称已检测。

账户读取保留原Read streak；结算批次使用同一ControlledLiveState内独立Settlement streak，复用原120s常量/note_failure/clear_failure，无新增配置或runtime。结算批次任一typed ReadUnavailable立即结束本批且使账户receipt失效，清晰返回错误，降级期间may_add_risk=false；完整批次成功才清Settlement streak。账户成功、估值成功不得清Settlement，反向也不得清Read；重复失败保留since，等号预算耗尽停止，后续成功不解除既有sticky stop/deadline/loss。未取得完整权威事实不推进本批未处理市场结论；已应用claim仍幂等。清理阶段失败不可伪称完整闭账。

四个库存同名错误仅在既有脱敏tracing出口标固定分支、token、预期/实际atoms、固定block；category失败只记录固定操作/typed分类，不输出raw error/body/header/query。wire/公开stop枚举不变。

G3边界：predict_fun.rs现2316行只提取原market body并加私有严格开关，最终不跨2400；venue.rs1070行仅默认方法；account.rs2923行架构例外仅一行换严格调用及原position处四行分支日志，禁止在其叠算法。live_accounting.rs1263行仅原受控结算读错分派及整批清streak，保持<2400；live_control.rs1814行只增独立streak和既有构造/match，不引第二风控状态机；测试集中原r16_cash_drive.rs840行和原197行fixture及现有Python消费者，若超1200则新小叶需完整身份纳入，不挤行/删断言。live.rs不新增算法；若需诊断仅原边界调用。独立Validate审查增长原因和职责。本轮不做无关模块重构。

验收先category故障真实RED，再账户与原settle_resolved/drive两消费GREEN，覆盖market/category 429/503/transport、成功缺事实/schema、数量1atom/身份/官方修订、正赔付未burn、零赔付合法残留、双streak不互清及120s等号/幂等/超限sticky/deadline。保留同adapter/Broker/DecisionCore跨轮和Rust producer到Python严格reader；只fake外部边界。自测后独立Validate，0open才限定离线PASS；不把隔离单例或旧启动PASS当运行时已修。

## 6.8 已结算终态 INVENTORY_MISMATCH 的受限交接（2026-11-25）

Pascal批准Light并明确要求YQuant接手实现，沿原shell→launcher，不启动实盘。复用§6.7的完整审计、checkpoint/零经济尾部、独立C0、双fresh精确历史及原CAS交接；新增资格只识别已核验交易binary SHA `9e437aa8fc047bbeccc60d5895e9d3418848819e7be9b16bf080fb2b4fbd78e3`与旧88源canonical文件清单SHA `83b07c5e21547216526189db6d111b82a8b7140c4a5dd17b9394a7e9e745d960`组合，精确匹配完整审计、正常退出且无持仓/预占/未决的RECONCILIATION_REQUIRED/INVENTORY_MISMATCH终态。不修改旧UNKNOWN/legacy允许集合，不凭枚举证明历史误报或HTTP原因。

已接受且完整FINAL零成交的订单不冒充never-sent：保留其signed hash、venue/market/token、代次、完整零经济事实和声明；其quantity/gross/final/applied/fee均须为零，既无claim也不扣成本。其余正成交owner必须已完整FINAL、费用覆盖精确、官方零赔付或全额现金确认；DRAW、pending、未知或尾部新经济事实仍拒绝。所有已接受终态订单按审计次序加入下一窗口原声明，从第一次fresh起全部核验。

旧public C0减全部已审计净买入成本独立锚定新C0，损失和额度沿旧新两端限制；既有已到账claim独立计入完整历史，不以fresh余额拟合。原pinned native双读都须完整/稳定、账户gas与分页合格、明确空positions/open、完整官方历史精确多重集与现金逐atoms相等。仅全部通过才走原activation/full-schema guard CAS/单次controller；CAS失败沿原顺序可能已发布activation，但不得删除旧guard或启动child，不宣称所有失败均零本地写。历史final/seed/native不改，派生proof仅存在新attempt，旧run仍INCOMPLETE。

纯资格沿`btc5m_account_recovery.py`复用，launcher仅分派；新colocate叶进入LIVE_PATHS，发布新完整源身份。Rust/双binary/四pin/signer/reader协议、策略、shell、生产配置、category读取缺陷不在本轮变更范围。真实旧4549 prefix+fake fresh+原main和反例须独立Validate；离线通过不代表真实账户闭合或启动授权。

## 6.7 已审计终态、末次账户复核 UNKNOWN 的受限交接（2026-11-25）

Pascal授权主控直接补齐原auto-prepare，实际实现者YQuant，独立Validate保留。本节新增ACCOUNT_READ资格，不放行所有UNKNOWN，也不追认历史HTTP原因。仅支持固定已审计legacy源身份、正常退出、完整canonical审计和final、无损失锁/预占/未决/持仓，停止及ended精确为RECONCILIATION_REQUIRED/UNKNOWN、FACT_INCOMPLETE形状。

最后完整RUNTIME reconciliation必须无open/positions、账务COMPLETE/NONE、cost/reserved0、无pending。其时所有attempt须已权威FINAL且完整经济事实/覆盖/owner/结算闭合，或全轨迹零风险从未发送已关闭；正赔付必须已CASH_CONFIRMED。最后对账之后只允许相同attempt的经济字段完全不变、generation不回退的zero-delta FINAL、无candidate的EVALUATE、同一UNKNOWN stop/HANDOFF及final。每条尾execution须与该checkpoint的完整执行投影相同（除observed_at/generation），最终attempt集合/经济账务/claim不能变化。尾更新不是新的账户对账，不伪造最新generation已重对账；新双fresh必须独立证明所有声明订单、结算和现金。

旧public C0与seed/native/STARTUP互证。新C0=旧public C0−全部本窗已审计净买入成本；最后对账cash=新C0+本窗已确认赔付。新C0不含任何历史/本窗claim，fresh现金减全部已到账claimed_win须精确等于新C0。保守全成本检查旧、新loss门，不按余额拟合或重新获得损失额度。预期历史=旧native完整claimed_win/settled_zero+每个本窗唯一经济owner已确认全额/零赔付；只接受claim为0或净份额，非该两类拒绝，不引入DRAW恢复。两次原生fresh均完整、分页完毕、身份/gas合格、无open且明确positions[]、精确历史多重集与现金atom闭合，任一失败不得写生产交接或启动。

实现放新btc5m_account_recovery.py纯证明叶；launcher只在原重放收集最后完整checkpoint/tail并调用资格，在原双fresh分支复用精确历史比对和loss检查，写新attempt/account-read-recovery.json后沿原guard完整CAS/activation drift/账户锁机制交接。不改旧run/final/seed/native、双binary/4pin/signer/Rust、shell/配置/策略/门槛。不新增CLI/第二启动器/reset/服务/自动重启。旧UNKNOWN仍为旧UNKNOWN；独立证明不是旧审计成功。新叶及colocate测试进入LIVE_PATHS，controller及大测试仅机械成员迁移；launcher受控扩张只增加薄分派，不堆证明。失败矩阵、真实旧prefix+合成fresh→新窗口及原恢复分支回归须独立验收0open；离线PASS不是生产启动或账户已闭合，本次研发不调用真实账户或生产写。

## R17：订单生命周期等待与 G3 最小设计（2026-11-24）

### R17.1 已实现基线及唯一待修缺陷

按[根因报告](../../../data/reports/2026-11-24-btc5m-unproven-root-cause/report.md)及其 `evidence/causal-ledger.json`，本卡定向只读复核：`live.rs::unread_attempt`只将Closed或watermark.gross_q>0视为visible；`re_read_unread_facts`本次调用的Instant+120s结束后，`taker.rs::resolve_blocked_candidate`写FACT_INCOMPLETE。`fills.rs::BoundOrder::expiration`已经保存真实签名expiry；`SignedExecutionBound`也已有expiration，但ControlledOrderMetadata和AttemptRecord没有。正常accepted完整零成交与真正缺失混为一类，才是本轮替代目标；不改签名TTL、账户鉴权、成交策略或Final证明。

R16的cash_wait/claims/runtime_claims、冷历史与旧接管当前均已有实现；源码已见RunControl::must_end区分WaitCash、drive接cash_wait、runtime_claims与account history保护。旧接管t_84db8f46已PASS_OFFLINE_PRELAUNCH_ONLY，不重跑该已关门禁。旧§R16的planned implementation、旧缺口/候选/allowlist/入口行数、旧t_38aafb47续接要求与下文Draft均保留为历史，R17不借其扩权或重做Full。真实两轮raw status、历史固定块关闭状态仍未知；后来的六声明原生闭合不反证当时已Final。本卡只改三文档；以下路径是后续Implement的计划，不是源码已写或业务已测。

根因报告§6补证：R5 t_74460a41在2026-11-22实施UNKNOWN/0共用120s，原任务及独立验收均要求always-empty到点停机；`4b6420f6a11eb5303d1a94949037f52b866d24c3` 是次日03:31自动归档。更早run010已有约0.77s过早停机，300s TTL早已存在。因此补足的是旧问题未修完整的分类/验收缺口，不是今天launcher/reader改坏或单纯开发违约；旧卡不重开。

### R17.2 小 seam、唯一元数据及原控制流

1. 在 `service/venue.rs::OrderVenue` 增加唯一同步只读默认方法 `controlled_order_expiration(&self, identity: &OrderIdentity) -> Result<Option<i64>>`；默认Ok(None)，不触发网络/sign/POST、不授许可。PredictFun在既有fills.rs impl从 `self.bound_orders` 取原BoundOrder；要求原controlled_metadata存在（普通live不启用）、完整identity/hash/accepted venue ID与原handle匹配且expiry合法，才返回Some。None是不支持/缺证明，不用本机now/TTL造值；身份冲突用既有VenueError类型拒绝。不得给AttemptRecord、ExecutionSnapshot、AccountSnapshot或ControlledOrderMetadata增加必填expiry/diagnostic字段，不批量改初始化器。getter不承担本次读取成功证明，仍必须结合刚读到的snapshot与当前generation。
2. `BoundOrder::validate` / `read_order_execution` 已以原合约hash/maker/signer/token/side/expiration/amount双读并比对累计数量；但当前validate没有将ApiOrderData.id与accepted handle的venue_order_id比对。故仅在原fills.rs执行读取的controlled_metadata已登记且handle已accepted/有原venue ID分支，对before和after都做该原字节ID比对；不匹配沿原AccountMismatch拒绝，不能以handle复制的identity“证明”REST ID。历史/普通venue不借本修复重映射status；原submission_from_status及quantity/closure规则只读复用。
3. 新 `runtime/live/order_wait.rs` 只拥有分类/时间元数据和观察helper，不拥有余额/执行状态机。原ControlledLiveState挂一个可空OrderWait，内含逻辑键（run/window/完整OrderIdentity）、首次W0、E/P_m/T_w/T_m、last_check、最新被原消费者接受的generation、连续真正缺失的U0与耗尽标记；最初真正缺失时也记录U0，生命周期组W0/E/P_m/T_w/T_m保持None直到首次正常准入，不伪造expiry。不另存第二份quantity/cash账本。原read failure streak仍属原run，OrderWait不替代其失败原因。纯分类须看本次snapshot及原apply结果，不只看watermark；完整定义与唯一算式严格引用SPEC §R17.1/2，不能另选now+300/600或tail起点。首次入正常pending前已越120s缺失预算或原硬停，不得借后来完整读追认恢复。
4. 将live.rs内现有unread识别/有界re-read小段提取到order_wait.rs，live.rs保留原UNREAD_FACTS_BUDGET/INTERVAL、UnreadFacts及re_read_unread_facts门面以兼容原调用/测试。对正常pending，helper可返回原Resolved让本tick退出阻塞候选处理，但须先持久记OrderWait；Resolved仅“本次处理完成”，不是Final或risk恢复。真正缺失仍原120s有界读；跨helper返回的U0不能清零。sync_predict及consume_snapshot用薄hook接同一分类/预算：成功clear_failure不能清W0；旧generation不能当新成功清故障；实际Final仍由原apply_snapshot_detailed唯一应用/释放，OrderWait不调用另一份释放代码。多owner不猜选一单，沿原阻断/错误处理。
5. 原 `ControlledLiveState::may_add_risk`增加本订单等待存在/耗尽的否决；`must_end`只把耗尽/硬停当结束，不把合法pending当硬stop/WaitCash。原guard/check_caps/refresh_live_risk仍有效，clear_failure和刷新风险不得绕过等待否决。taker::resolve_blocked_candidate只维持原返回码映射并接门面，不能把Pending转换为NothingToRead后放行，也不能对每个新候选重给等待寿命。必要分派代码留原taker，不改模型、价格或签名链。
6. runtime.rs::drive仅原等待分派小hook：现金等待与订单等待分别判定，但任一为真均skip strategy/cancel-on-halt，并继续原sync/官方观察；将直接相关观察组合放order_wait::observe_wait_tick，父不再堆实现。只读future沿原wait_controlled_stop可被父/输出/deadline打断；sync_predict自己取得原operation lane，不要在helper先取lane再调用sync。State锁内准备/提交、锁外await；consume_snapshot继续原lane唯一提交。入/出read及恢复前检查SPEC固定双时钟，原hard stop优先于同tickFinal。
7. skip策略不能顺带停止必要估值。observe_wait_tick对原run.traded内本attempt绑定市场，沿既有MarketData的market/observed_books读取入口及Broker::observe→observe_controlled_live更新原mark_receipts/损失，复用原identity/receipt/round规则；不制造mark、不续用陈旧mark，不新建行情源或调参。部分/晚到fill立即沿原账本应用；无合法mark依旧降级/原预算，无风险恢复。Final后完整账户check_runtime_account、mark、risk/receipt/generation全部重证，下一原tick新candidate才能沿原同core/guard/ACK/permit执行。

OrderWait只有SPEC固定E派生的两个截止，不使用运行期签名TTL查询。`P_m=W0.elapsed_ms+(E-W0.utc)`；`T_w=E+B`；`T_m=P_m+B`，B为原120s。每次使用min(生命周期截止,原deadline,真正缺失/读失败截止)及硬stop；UTC/elapsed任一先到/等号即不恢复。last_check发现回退、时钟失败或溢出沿原DATA_UNAVAILABLE，无重新anchoring；SystemClock已使用CLOCK_BOOTTIME包含暂停，无需改observation.rs。尾查在任一时钟到E/P_m后进入，但截止不是now+B；晚醒立即过期。Final或generation变化不重给额度，未闭合耗尽后finish不得另给600s/新120s风险恢复窗口，原只读安全收尾也不得将本OrderWait重新建成活跃等待。

### R17.3 后续 Implement 精确 allowlist 与 G3

以下均BOT相对路径，仅必要子集；标“新”的文件是planned而非已存在。此表取代本轮旧§R16.6/§10清单，不累加其权限。无公开交易配置、依赖、启动器行为、guard/activation、SDK签名算法、事件类型/reader生产或其它策略修改。已创建Implement卡t_fd7cc2e9另明确要求新离线双binary候选及原selector/pin身份更新；下表仅纳入这部分机械绑定及相应测试，不将其等同交易激活授权。

| 精确路径 | 唯一职责 / 修改边界 |
|---|---|
| src/bot/runtime.rs | 仅drive原观察/skip策略分派，相关观察组合委托新小模块；paper/普通live分支不改 |
| src/bot/runtime/live.rs | 原unread/re-read段提取及保留门面，sync_predict/consume_snapshot薄hook；不扩账本/旧测试 |
| src/bot/runtime/live/order_wait.rs（新） | 纯准入/固定时钟/OrderWait元数据/原只读观察组合，原账务消费者调用；不实现第二OMS/余额 |
| src/bot/runtime/taker.rs | resolve_blocked_candidate必要分派/语义注释，原Expired→FACT_INCOMPLETE、候选规则/发送链不变 |
| src/bot/runtime/live_control.rs | 注册新测试模块、可空OrderWait/原构造点、may_add_risk/must_end窄hook；原cash_wait/credit/guard不重写 |
| src/service/venue.rs | 唯一默认只读controlled_order_expiration方法及docstring，不改DTO必填形状/旧impl |
| src/service/predict_fun/fills.rs | 唯一只读getter、原执行读取前后REST ID检查/四字段日志、cfg(test)注册order_wait_tests；不迁整个执行reader/旧测试 |
| src/service/predict_fun/account.rs | 只在ChainRead::closed原小函数投影固定block time/关闭分支，保留所有证明规则、RPC及短路顺序；不扩history/账户读取 |
| src/service/predict_fun/controlled.rs | 仅必要cfg(test)现有BookTransport可见性/脚本事实接缝，支持真正缺失与完整零的区分，不改生产签名/transport |
| src/service/predict_fun/fills/order_wait_tests.rs（新，cfg(test)） | 复用既有SyntheticTransport/BookTransport/r16_fixture，小transport wrapper脚本化status、完整零/partial/matches、块时间/chain证明与真正缺失故障；native reader回归、可导出fixture供原Broker组合 |
| src/bot/runtime/live_control/tests/order_wait.rs（新，cfg(test)） | D17-01–06真实适配器+Broker/drive/原paper-live共同消费者；原producer经现有Python首写/reader/log边界的离线消费者检查，另有纯clock负例 |
| src/bot/runtime/live_control/tests.rs | 仅下方逐名迁移矩阵的必要fixture/调用步骤替换和helper可见性；同名case/安全断言保留，不净增行、不新增注册/case |
| tools/predictfun/btc5m_control.py | 仅既有LIVE_BINARY/pin/LIVE_PATHS纳入最终新候选及必要源码/测试闭包，不改supervise/log/parser/旧接管行为 |
| tools/predictfun/tests/test_btc5m_control.py | 对应最终绑定断言及D17-03/06原native producer→现有supervise/append_run_log/LiveEventStore/read_live_run小回归；复用既有native_stream/metadata模式，不手拼健康金融事件 |
| tools/predictfun/local_signer.py | 仅既有RECONCILE_BINARY/pin绑定同次新btc5m_reconcile；不改凭据/对账协议或运行入口 |
| tools/predictfun/tests/test_reconcile_failure.py | 仅若该pin对应断言受影响则同步身份预期，原故障/脱敏矩阵不改 |

G3入口已由本卡read_file工具逐文件定位：live.rs2824、fills.rs2335、account.rs2933、live_control/tests.rs3596、runtime.rs2400、live_control.rs1774、venue.rs1056、controlled/r16_fixture.rs170行（物理含空行/注释）。本设计明确处理2401–3599架构例外，不修改根G3、不授>=3600豁免：

- live.rs先同义移出unread/re-read小段、保留原函数门面，再接OrderWait hook；父最终≤入口2824。account.rs只在原closed小函数替换局部返回/投影诊断，原所有分支及RPC不改，最终<3600；不新增等待/状态/历史算法，只有必要诊断小增量，职责增长到关闭证明变化或第二专题即触发新Design。fills.rs只加getter/ID检查/四字段投影及测试注册，最终≤2400，不要求为几十行seam迁移整个reader；本轮逻辑主体已经从live.rs移到order_wait.rs，fills不承担等待算法。
- runtime.rs最终≤入口2400：只换已有等待分派，把新增观察组合写在order_wait.rs；不为压线删注释/断言/挤行。live_control.rs仅元数据/发送否决/预算hook和测试注册，保持≤2400，venue.rs保持≤1200。新order_wait.rs及两个新测试文件各≤1200，controlled.rs保持≤1200；职责扩到第二功能或达到其上界前另给具体最小拆分，不默认无限增长。
- live_control/tests.rs最终≤3596且绝对<3600，只允许下方矩阵明示迁移，不加注册或case；新测试在live_control.rs用cfg(test)+显式path直接注册到相邻小文件。可最小pub(super)/pub(crate)修饰复用已有candidate_tests helper，不搬旧case、不删断言/注释、不压行。原真正缺失仍须stop；完整零的旧“缺失”fixture不能用新实现失败来证明回归，也不能为保护其过早停机预期拒绝本次修复。
- 迁移顺序：live小段同义提取→原live/account/controlled回归→getter/ID校验与预算分类→drive/风险/mark hook→必要旧fixture迁移及新native生命周期/原reader/log集成→受影响回归与最终候选身份。超上述父阈值不能继续叠加；只报具体缺口，禁止无关大拆分。

Python test_btc5m_control.py当前2400行（read_file核对），本次仅上述新候选身份/实际消费者小回归允许进入2401–3599架构例外，绝对<3600；职责仍原固定controller的离线消费者，不写等待算法。先复用现有native_stream/metadata/store/log helper、仅添加本次必要case，再跑对应controller/reader回归；若增长需要独立fixture体系或另一个生命周期专题，拆分触发，不继续父文件堆叠。后续拆分目标为同目录专用order-wait consumer测试文件，仅移动本专题case和必要最小共用helper、保持生产入口/旧case；该未来新路径需主控另明确，不是本卡无限授权。当前不为新增几项回归先迁大量2400行旧测试。btc5m_control.py2293行只机械pin/path更新保持≤2400；两local_signer文件只既有pin断言，不展开新逻辑。以上是新源码变更后必需身份闭合，不重开旧接管语义门禁。

必要旧测试迁移（仅src/bot/runtime/live_control/tests.rs，全部原限定名保留）：

| 符号 | 可迁移的旧fixture/调用 | 必须保全 |
|---|---|---|
| an_order_still_unread_at_the_bound_keeps_the_existing_stop | 原hidden_until实际返回完整OPEN/零matches（controlled.rs:780–793），不是读取缺失；将本用例等待输入改成新fixture的真正UNKNOWN/缺失或明确无expiry，仍耗尽原短测试预算 | FACT_INCOMPLETE、detail原None、未Closed/预占保留；D17-01另证完整零跨120s不stop，不保留旧混类行为 |
| an_accepted_order_whose_facts_lag_is_re_read_before_a_blocked_candidate_stops_the_run | Resolved可提前返回原drive，故将原单次阻塞调用改为原sync/observe轮询至已有hidden_until结束再核对；只补必要调用步骤，不把部分/非Final当完成 | 真成交完整后原net库存、原预占规则、当前mark/generation合法、停止为空、sign/POST各一次；新生命周期尾查另测 |
| a_conflict_observed_while_waiting_keeps_the_existing_conflict_stop；a_re_read_that_reaches_the_run_deadline_stops_with_the_deadline_reason；a_read_whose_clock_fails_without_a_recorded_stop_still_stops_the_run；a_read_that_already_recorded_its_reason_keeps_that_reason | 若短helper返回使故障尚未触发，可改为一次原观察tick/显式当前read触发同一原故障；时钟调用次数变化可调ScriptedClock健康次数，使其仍在原事实应用后失败，不提前换故障 | 原各自FACT_CONFLICT/DEADLINE/FACT_INCOMPLETE、detail/takeover/预算/预占/一次发送断言及故障输入不变，不能泛改reason为新时钟码求绿 |

helper `first_order_with_visible_ack_but_invisible_fill`、`sending_fixture_with_trace` 仅最小可见性/新fixture选择接线；原非本矩阵用例不改变预期。若同名迁移确需净增至3600，不自行删断言或搬大测试，给主控明确迁移方案。

### R17.4 诊断落点与不改 wire 的证明

当前 `fills.rs::read_order_execution` 内同时持有after.status、原bound.expiration及该次 `ChainRead {block,timestamp}`，但ExecutionSnapshot没有raw status；`account.rs::ChainRead::closed`拥有真实关闭分支。这是最小日志seam，不是事件协议缺陷。仅在原fills.rs/closed原分支投影SPEC §R17.3四个封闭字段，经已有tracing输出，不打印ApiOrderData/BoundOrder/错误Debug；不为日志另提整个reader。未知status先match为UNRECOGNIZED；没有成功固定块读则block_time=null、closure_branch=READ_UNAVAILABLE，不杜撰关闭证据。只保留安全关联所需原已验证attempt/hash，不透传自由文本或完整私有对象。

closed局部投影必须保留短路顺序：FILLED且完整量→FILLED_COMPLETE；非认可终态→STATUS_UNPROVEN；timestamp>E→SIGNED_EXPIRY；原isFilledOrCancelled真→CHAIN_CLOSED；否则原nonce无效→NONCE_INVALID；都不满足→STILL_EXECUTABLE；原读错误→READ_UNAVAILABLE但保持原错误返回。不得为日志额外查nonce、增加RPC或把expiration==块时间当关闭。非Final的OPEN/未知仍按原闭合保守性。

实际输出消费者为既有 `tools/predictfun/btc5m_control.py::supervise` 的stderr/非事件行→`append_run_log`→`redact_output`，源码当前有单行STOP_OUTPUT_LIMIT=2048及run总RUN_LOG_LIMIT=64KiB，写失败不改变run stop；不是strict LiveEventStore的事件通道。因此无需扩types/order payload/Python validator/reader或新eventtype，无新sink/平台，生产Python逻辑只读复用、仅前表机械pin/path更新。复用原bounded best-effort log，超额可截断，不能宣称每次轮询诊断均耐久完整或用log替代Final证据；D17-06用无秘密transport注入实际记录验证字段/脱敏/限额及不杀run。新的原金融producer流仍必须经现有first writer/reader证明闭合，不手拼健康事件。

### R17.5 验证与交付边界

SPEC D17-01–06全量映射至相邻order_wait.rs/order_wait_tests.rs测试；核心必须用实际PredictFunTrader/account reader、原Broker/drive/clock与producer，fake仅transport和签名替身，禁止真实账户、keyring、网络、RPC/DB或paper实盘验证。两个真实时间线取ledger原UTC毫秒，各自按字段时间升序推进（第二轮market_end先于旧stop，不强排同一顺序）；status因原证据缺失必须明示注入假设，不将假status回填历史。还须按SPEC测300s签名/120s缺失与尾查的不同预算、完整零跨120、Final前后/部分晚到、expiry坏缺、失败/Unknown连续120、暂停/回拨/重复、deadline/loss/父/输出优先；每段sign/POST/cancel/预占/风险/mark/generation及同run续新轮都有实际断言。

旧 `an_accepted_order_whose_facts_lag_is_re_read_before_a_blocked_candidate_stops_the_run`、`an_order_still_unread_at_the_bound_keeps_the_existing_stop`、冲突/读中deadline用例及 `account::r16_tests::zero_fill_cold_history_keeps_unclosed_orders_unproven` 保留，不借新生命周期放松真正失败或OPEN/unknown终态。R16现金恢复/历史/claim及paper/live相同纯账务/风险/结算路径做受影响配对，差异仅本controlled live等待；其它venue默认getter=None不获得宽限。最终候选变动后只补受影响证据，不重开旧接管门禁，不把根因定位时的3个GREEN当本修复验收。

后续离线验证入口（本卡均NOT_EXECUTED；cwd=BOT，TARGET为执行worker当前scratch独立构建目录，沿既有locked/offline环境，不安装依赖；Python沿Implement卡使用pytest）：

```text
cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::live -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::account -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::controlled -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::fills -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::paper -- --nocapture
cargo check --locked --offline --all-targets --target-dir "$TARGET"
cargo build --locked --offline --target-dir "$TARGET" --bin polymarket-toolkits --bin btc5m_reconcile
CARGO_TARGET_DIR="$TARGET" /home/pascal/workspace/yquant-investment/.venv/bin/python -B -m pytest tools/predictfun/tests/test_btc5m_control.py tools/predictfun/tests/test_btc5m_live_events.py tools/predictfun/tests/test_reconcile_failure.py -q
```

`bot::runtime::live`过滤包含live_control及其新注册测试；实际执行前核对新限定名，0test不算通过，不执行其它ignored联网用例。独立Validate记录实际argv/cwd/native exit、最终HEAD/本次精确源码与双binary身份及未测项；候选物化/权限/证据位置及机械selector更新严格沿既有t_fd7cc2e9，不新增目录门禁、生产部署或激活流程。此Principal卡只交原三文件增量+Kanban摘要，静态检查实体/互引/版本/公式/allowlist/源seam与路径过滤diff；不新建报告/任务镜像、不执行这些业务命令。生产激活/新run/真实资金与24h稳定仍不在本卡，未知历史状态仍未知。

## R16：当前最小实施设计（2026-11-23）

本节实现 RFC/SPEC V1.15 的§R16，优先于本文旧阶段状态、旧文件清单/行数、旧候选构建路径及 WAIT_CASH 即结束/首因遮蔽后来硬停的表述。历史代码缺口、产物、PASS/FAIL及版本记录不删除、不追认；本节是 planned implementation，不是已完成声明。T2只修改本文；不构建业务、不运行业务测试、不访问凭据/账户/网络/数据库，不改代码/测试/配置/模板/README/根规则。生产选择器、activation、签名授权、真实或模拟交易、资金/链上、屏障和调度均不在本轮授权。

### R16.1 实测基线、保留项与替代范围

入口 ROOT main HEAD=`6f85b9f48972b8b3cd547ff9d2add76a1301c6ba`；BOT main HEAD=`4b6420f6a11eb5303d1a94949037f52b866d24c3`。入口 Design SHA256=`686461811e0d2f0238cd8c8594a66eaa8bd5938f339b91144a7eb40971b249dd`；上游 RFC/SPEC SHA256=`05f4fd93ca803b30d62518fe9ffcc705a51bbe5b2439e232de1d534b95f5342e` / `b7581dd585042ad771bfdf4209c9514c401044b51ece86bf288dea8f315d3830`。本卡按入口字节快照归属，不按mtime、共享树累计diff或dirty数量归属。下文src/、tools/均相对元数据BOT。

| 分类 | 当前源码与已核证据 | 本轮精确处置 |
|---|---|---|
| existing offline baseline | R15 t_239d0c0c/run4022：lib638/0/4ignored，bins15/2/2/4；账户并发、发送准备复用tick账户读、闭合历史记忆化；check_locked在facts/ACK/permit核对10s/身份/代际/attempt | 复用上游独立结论，不称本卡重跑；不再实现这些能力 |
| existing offline baseline | R13 credit_claim/promote_pending_claim及reader局部撤销CASH_PENDING；原Broker LiveState/net_cash/net_inventory/claims、同core、原单次POST和unknown/tombstone | 保留；补共同提交与驱动接线，不建立第二账本/reader余额控制器 |
| implementation gap | RunControl::must_end:230把WaitCash当结束；paper::wait_controlled_stop:686→drive:1609–1611/1637提前finish | 区分可撤销等待与终止；在原drive跳过策略新增而继续只读，恢复后下一tick重建候选 |
| implementation gap | account::reconcile_account_history:761跳过bound_orders；live::claimed_payouts:1059只读历史claimed_win，check_runtime_account:1154才核销 | 新增同次账户读取的本run证据出口；不把bound单重新塞进startup历史现金 |
| implementation gap | RunControl::stop仅Ready转换且stop首次胜出；reader只有全局cash_pending且每个CASH_CONFIRMED直接清空 | 临时现金等待与第一硬stop分责；多claim逐项索引，后到硬stop不能被清掉 |
| evidence gap | R15 before重复键/旧标签；book_to_facts_us止于facts而非ACK后permit；旧end_to_end漏账户采集；fixture无历史hash | 旧artifact原字节保留、NON_COMPARABLE；新同版探针只报实际量，不重造before |
| production gap | selector仍candidate-r14；R14 SHA96a7ed05…、R15 bcb5a8c0…均历史只读；run018原reader INCOMPLETE且无CASH_CONFIRMED | 不部署/切换；真实≤5s及到账分布NOT_EXECUTED/NOT_VERIFIED |

不变项逐项继承SPEC：单笔/market/total/budget/loss、min_edge/min_secs_left、10s盘口/账户及原spot规则、allowance、签名/bound/ACK/首次poll原子门、unknown/identity/generation、paper账本/结算与DecisionCore。`phase1.rs::recheck_diagnostic`、`btc5m_control.py::candidate_input_error`、原纯官方身份/settlement helper均只读复用。mark_time最小缓存时间和暂时generation INCOMPLETE不扩为新专题。run018事实以[只读诊断](../../../data/reports/2026-11-23-btc5m-live-diagnostic/report.md)为准：34次是NOT_SUBMITTED/INPUT_CHANGED，不是交易所拒单；5.407s后现金增加不代表原run已恢复。

### R16.2 拒绝诊断的唯一来源与时钟

内部类型在 `service/venue.rs` 定义封闭 `SendCheckStage` / `SendCheckDetail` / `SendCheckObservation`，只携带SPEC §R16.2十个键的类型化值：stage、detail、checked_at、checked_elapsed_ms、tick_started_elapsed_ms、book_receipt_age_ms、spot_receipt_age_ms、account_receipt_age_ms、book_request_age_ms、spot_request_age_ms。不是新的reason/stop枚举。guard在 `live_control/diagnostics.rs` 计算投影，保存在原ControlledLiveState按attempt的最新检查记录；失败记录first-failure，不能被后续清理/成功覆盖。已持State的guard内部直接用mut State记录，不回调会重锁State的通知方法；adapter锁外通知才取State锁。adapter只传有类型的分支结果给原guard；原Error/CandidateRefused/Submission及判断顺序保持，禁止从Display/字符串解析“更精确”原因。

沿 `ControlledSendGuard` 增加默认无副作用的诊断通知方法（不授予许可），携带stage/detail；`LiveCandidateGuard`实现将原phase1 clock取得的CheckTime和同tick/原candidate/LiveAccountRead时钟冻结。adapter本地失败仍走原错误返回，不改变downcast分类；`FrozenAttempt`/market_amounts/check_limit/原bound校验的失败处就地通知，绝不另跑一套价格/深度规则。成功检查也可记NONE；没有可靠CheckTime时order.diagnostic=null，不能伪造checked时钟或Tp。原无法细分且未在下表列出的分支为UNKNOWN，未测/旧流缺键只表示UNKNOWN。

| 原owner/分支（在原顺序处捕获） | stage / detail | 原控制结果不变 |
|---|---|---|
| prepare check_allows_new_order/guard.check_preparation | PREPARE / RUN_STOPPED；若原命中冻结输入为FROZEN_INPUT | 原硬停/拒绝不重分类；同一复合if按原左到右首个命中，不能先查age改优先级 |
| account_snapshot缺失、不完整、receipt过期 | PREPARE或当前FACTS/ACK/SEND_PERMIT / READ_UNAVAILABLE、ACCOUNT_INCOMPLETE、ACCOUNT_STALE | 原READ_UNAVAILABLE；只诊断，不把账户失配当候选可重试 |
| guard.check_book空一侧 | PREPARE / EMPTY_BOOK | 原READ_UNAVAILABLE/EMPTY_BOOK，非交易所拒单 |
| 原market_amounts深度不覆盖、原check_limit越限 | PREPARE / DEPTH、LIMIT_PRICE | 原CandidateRefused/INPUT_CHANGED，确知未发才释放该attempt |
| FrozenAttempt::check_order及原已签界限证明 | SIGNED_BOUND / FROZEN_INPUT或SIGNED_BOUND_UNPROVEN | 只按原失败分支分类；不放宽q/签名ratio/fee/route |
| check_locked身份/指针/候选关联复合检查 | FACTS/ACK/SEND_PERMIT / IDENTITY_MISMATCH、ATTEMPT_MISMATCH、FROZEN_INPUT | 原INPUT_CHANGED及Candidate/Window区别保留；拆诊断标签不拆原判断优先级 |
| check_locked的receipt/complete/identity/generation/next_attempt检查 | 当前stage / ACCOUNT_STALE、ACCOUNT_INCOMPLETE、IDENTITY_MISMATCH、GENERATION_MISMATCH、ATTEMPT_MISMATCH，按源码顺序 | 原READ_UNAVAILABLE，不跳过任何guard |
| recheck_diagnostic返回Reason::SpotStale/BookStale/RoundTooLate/EdgeBelowMin/InputChanged | 当前stage / SPOT_STALE、BOOK_STALE、ROUND_TOO_LATE、EDGE_BELOW_MIN、FROZEN_INPUT | 使用这一次原core结果；ClockInvalid/RequestTooSlow/其余未映射→UNKNOWN，不另复制模型 |
| ACK槽/15s耐久确认故障 | ACK / ACK_UNAVAILABLE | 原AUDIT_UNAVAILABLE/CONTROL_CHANNEL/PARENT_LOST优先级不变 |
| with_send_permit最后callback的失败或成功 | SEND_PERMIT / 对应首个分支或NONE | Tp必须来自gate内callback成功且handoff成立；guard外提前检查不冒充Tp |
| POST权威RejectedFinal或可能提交后异常 | POST / VENUE_REJECTED或SUBMISSION_UNKNOWN | 原权威证据才RejectedFinal；401/timeout/坏响应未知，保留风险/同hash且0重POST |
| 原预算/gas等未列detail的安全失败 | 当前stage / UNKNOWN | 不发明detail/stop、不把不识别当成功 |

同一临界区内仅捕获固定大小enum/时钟/整数；不得新分配无界集合、打印/刷盘、等待另一个测量锁或新增I/O。`LiveCandidateGuard::with_send_permit`原State→handle→gate→first_poll顺序不变；诊断随原后续order发送，`prepare_order`及guard的PREPARED/MAY_HAVE_SUBMITTED两个直接OrderPayload构造点全部接同一字段，不能漏一出口。原reason/diagnostic_reason原字节不改；无attempt的无机会仍只用原decision诊断。

`live_events/order.rs`拥有OrderPayload和其严格校验（从types.rs同义迁移），父types显式re-export，原live_events门面不变。order新增且仅新增可空diagnostic；新producer显式写null或封闭十键对象，新Rust/Python validator对旧流缺键先内存补null、然后原exact校验，不回写。递归未知/重复键、bool冒整数、非负、时间/枚举校验均在首次write前；不以serde默认忽略未知键。reader不以诊断决定放行/资金，仍调用原candidate_input_error校验冻结事实；旧reader不承诺前向兼容。

时钟owner是run.phase1.clock（原UTC+含暂停elapsed）。T0在 `check_runtime_account` 的本tick首个账户请求发起前采，保留至该tick候选/guard；startup seed不是T0，后续record_account_read只记完成receipt、不覆盖T0。Tb取该candidate原book receipt；Tp在ACK后原gate内最后callback成功完成且紧邻第一次transport handoff采；拒绝采Tr，无Tp。主指标`tick_to_send_permit_ms=Tp.elapsed−T0.elapsed`，并列`book_receipt_to_send_permit_ms=Tp.elapsed−Tb.elapsed`；拒绝仅`tick_to_refusal_ms=Tr.elapsed−T0.elapsed`。每个receipt/request age按SPEC双时钟max，任一缺失/负差为null，不夹成0或改变原freshness。5000ms仅目标，不新增/放宽发送门禁。

### R16.3 R15三minor最小闭合

1. 新探针measurement_revision=`btc5m-send-path.r16.1`，单位ms（旧us segment另列单位，不混换）；`timing.rs`旧重复stage不能再拼成object同名key，采用有序segments数组 `{stage,duration_us}`、由serde序列化，report递归拒重复键。新probe实际执行账户采集→同core→原guard/ACK/permit/first_poll，不用decision+旧total或book_to_facts_us拼主指标。n/缺测/成功/本地拒绝/unknown分组、nearest-rank p50/p95/max及RTT/样本数/冷热历史身份均记录；串行运行避免原全局timing窗口交叉。旧before原bytes/hash保留并标NON_COMPARABLE；没有干净R14源可重现就不生成新before，只给新候选绝对值。
2. `account/runtime_claims.rs`承接原read_account_snapshot共同读取主体。positions→history组成有依赖腿（history在positions完成且remember_market后消费declared订单lookup）；open_orders/account/chain仍并发。最终错误判定仍 positions→open_orders→account身份→chain→history，持仓链证明仍按原positions顺序判错。不删除每轮matches、新未声明hash拒绝、完整分页或Closure::Final后memo写入。冷缓存反例让declared hash不出现在matches、market仅positions可提供且positions延迟；热缓存相同输入对照，新增foreign hash即使memo命中仍拒绝。
3. 在既有SyntheticTransport边界注入authorize读失败和balances故障，分别钉住 balances失败→原余额错误；余额可读但不足/零gas→INSUFFICIENT_FUNDS；余额足够→原authorize错误，均0sign/0POST。guard preparation同时变化时仍按fills.rs现有`balances? → check_preparation → funds → authorized? → check_preparation`顺序。只扩cfg(test) transport，不改生产authorize/并发或安全reason。

### R16.4 本run证据出口、精确核销与单一提交者

不用历史ClaimedWin承担runtime含义，也不加会使全仓AccountSnapshot字面构造扩散的必填字段。新增内部 `RuntimeAccountObservation { snapshot: AccountSnapshot, bound_claims: Vec<BoundClaimEvidence> }`；`OrderVenue::runtime_account_observation(&self, closed: &[RuntimeClaimInventory])`默认委托一次原account_snapshot并给空证据（不能产生claim）。`RuntimeClaimInventory`精确为identity:OrderIdentity、execution_generation:u64、inventory_atoms:U256，由Broker在原State锁下从当前Closed、pages/费用/net已完整应用且reserved=0的本runattempt生成，不承载现金或官方结果。PredictFun在原fills.rs的OrderVenue impl委托account/runtime_claims.rs同次读取主体；普通account_snapshot调用同一主体的legacy模式、返回原快照，startup行为不变。不新建client/第二账户读，不新增请求种类。生产唯一调用新增方法的是controlled check_runtime_account；同operation lane、锁外await，回来先核next_attempt/generation版本。

`BoundClaimEvidence`是原事实DTO，不含可交易余额/认证材料；精确字段为identity:OrderIdentity、execution_generation:u64、yes_token:String、no_token:String、inventory_atoms:U256、claim_atoms:U256、payout_millionths:u32。身份含local_attempt/hash/venue id/account/market/token/side；run/window由消费它的冻结run绑定（不由adapter造run id）。仅缺失/已移除同token份额的bound order才尝试生成；持仓尚在时不生成到账证据。把closed输入与bound_orders原handle的Closed/完整identity及adapter当前generations逐项匹配，复制绑定后锁外沿原官方MarketData/official_settlement读取。这里禁止再调用read_bound_execution：其每次读会增加generation，若不经原sync消费就无法对应当前Broker代际；实际执行仍由此前原sync→consume_snapshot唯一消费，closed输入只引用这一次已完整的事实。同账户读前后adapter generation变化则拒绝本次证据，下一轮原sync重证，不伪造代际。用读取前原Yes/No绑定验证完整官方身份/非争议/0.5或1，U512 floor得P。同份额/同token的positions读回、原pinned chain余额/持仓验证不能省略（缺失token也必须沿原chain.position以期望0核链，不能只看REST空列表）。adapter不在此应用执行delta、不resolve新风险、不记B/R，不把“返回候选证据”称现金已核销。

history仍跳过bound hash，startup declared历史解释仍走原claimed_cash_matches(C0+历史claim)。runtime模式对历史claim使用opening baseline消除重复：基线已有的历史Q/P只作旧事实一致性检查，不再要求当前余额等于C0+历史claim，不再计runtime收益。原history/matches未声明新hash和known token绑定保护继续运行；不可简单忽略positions_explained。runtime helper返回原始snapshot完整性与候选bound证据，只有Broker的全量核对成功后才可把该read的positions_explained置为真并发complete reconciliation；不为适配器partial/failure置真。没有本run唯一owner的变化保持RECONCILIATION_REQUIRED。

对应真实投影接缝是 `live_accounting.rs::project_window` 当前以 `facts.opening_claim_cash()` 初始化claimed_cash（入口412行）：本轮改为0，opening_claim_cash仅保留startup对账/来源元数据，不再进入本run的B/R/NAV收益。预算仍为原params.budget=C0，不用Cb抬高预算；B=C0−本run实际支出+本run已核现金，R只含本run已实现损益。账户总collateral用Cb全量两式单列核对，Cb−C0的历史已到账不再次成为可交易预算/本run收益。这样保留原预算恒等式与reader预算校验，不改C0/额度、不把账户总余额和窗口B混同。旧历史run投影不回写；同流fixture同时断言startup资格、实际总账户核对及本run收益三者分责。

新 `live/claims.rs`承接原claimed_payouts及check_account_delta_with_claims的同义纯核对，保留原路径pub(crate)门面供旧调用；新增runtime证据验证只读State。按 `(run,window,account,attempt,hash,market,token)` 唯一逻辑键、当前generation、Closed、预占0、完整费用/net验证，不能仅按token找到first owner；多owner/冲突拒绝。controlled生产runtime只能使用BoundClaimEvidence，不能因默认wrapper证据为空而回退到ClaimedWin造本run收入；旧ClaimRead/ResumedVenue局部fixture显式实现新typed只读出口，按§R16.6.1迁移被新契约替代的断言，其余正反语义保全，仍不是full-path验收。不把已核销inventory从原累计net_inventory删除，否则重复读无法再解释trade-only增量；原claims作为核销集合，pending_claims只保留证据和所依据代际/读版本，不拥有余额。

严格实现SPEC §R16.4的两式：`Cobs=Cb+Din−Dout+sum(P[A∪N])`；每token `Iobs=Ib+ΔI−sum(Q[A∪N])-Z`。Cb是opening snapshot实际collateral，历史收入已含其中；Din/Dout/ΔI仅实际交易累计，排除claim；Z仅已证明零兑付归零。U512中间运算checked再转U256，1 atom差也失败，不跨token抵销、不拿总金额相等替代逐owner校验。DRAW payout_millionths=500000，WON=1000000，floor沿原atoms规则；原official pure helper仍负责结果，禁止从展示f64重建金额。零兑付沿原经济损失/链残余披露，不产生现金claim。

唯一核销提交者仍 `live_control::credit_claim`；`promote_pending_claim`改为同一提交者的委托，不能直接insert另一条账务路径。流程为：lane内读取当前State版本→锁外同次account/官方证据→锁内先验证所有拟入账项和完整等式、当前receipt/generation→构造不可变commit计划→官方runtime outcome存在且精确Q/P时一次commit claims/K/B/R投影及outcome.cash_confirmed。失败全部不部分提交。首次现金证据但runtime官方消费者尚未消费时只保存pending、立即进入同一WAIT_CASH，B/R不动；后续原apply_official_result先保留outcome，再经相同验证/提交者消费pending，必须用当前generation完整read重证，不能靠旧tuple跳过。generation变化使pending失效而非被当foreign或永久删除；新完整同目标证明可续接，W0不重置。已到账不符官方结果是事实冲突，不是读失败。

幂等：相同键且Q/P/generation一致的重复结果/快照/重复pending仅确认旧事实，不再入账/发CASH_CONFIRMED；新的更高generation且Q/P相同只更新证据版本，不再记现金，旧generation拒回退；同键不同Q/P为冲突，保留先前风险/账目不冲销。多个claim分批可分别记现金，但所有正claim闭合且无持仓/挂单/unknown/inflight/预占/费用代际缺口、原risk/receipt/deadline均满足前不恢复；现金核销可以在硬stop后如实补事实，不能解除硬stop。

wire不加payout键/event_kind。顺序单一lane分配seq：已有/首次官方正claim的CASH_PENDING（尚未记现金的accounting）→相应stop CASH_PENDING（仅一次）→完整同次读回核销后的reconciliation→逐项payout CASH_CONFIRMED（有cash_received_atoms）→必要lifecycle→下一tick全新decision/PRE_SUBMIT/RESERVE。现金先到只先发stop CASH_PENDING，不伪造runtime outcome/payout；runtime结果消费后先发真实CASH_PENDING再核销发后两项。多claim先投影本批全部pending，再逐项confirmed。若某项仍缺，不清等待。失败输出毒化emitter并硬停，不重发资金动作/补写final。

reader `LiveRelations`只保留审计关联索引，不创造余额。现金核销/等待清除的payout以已有envelope `(market_id,token)`关联唯一attempt（须Closed且净库存已证明），pending/confirmed/zero按该键集合记录，比较Q/P与官方payout及最近完整reconciliation；重复同值不重计，矛盾现金事实拒绝。`UNRESOLVED/CONFLICT`保持原身份关系校验，不附加Closed或完整净库存前提：原apply_official_result在Closed检查前即可输出合法CONFLICT，reader须能记录尚未闭合attempt的冲突及硬停，绝不能据此核销现金或清等待；D16-08补该partial/inflight冲突producer→reader反例。stop CASH_PENDING记未开放风险的等待；没有runtime payout时也不能因global bool初值为false提前解除。只有全部经济owner均已有零兑付或CASH_CONFIRMED且完整reconciliation、无未闭合attempt才清wait。每条CASH_CONFIRMED不能无条件清全局cash_pending。第一非CASH_PENDING硬stop单独黏性；后来现金不能清，后来CASH_PENDING不能改名。保留旧合法单claim流消费及原严格first writer→关系索引→落盘→reader路径，不手拼健康金融事件替代producer。

### R16.5 WAIT_CASH、硬停止与驱动预算

`live_control/cash_wait.rs`拥有CashWait元数据（W0:CheckTime、待回收逻辑身份集合、终止/过期标记），无第二资金表；挂在原ControlledLiveState。CASH_WAIT_BUDGET直接引用现有LIVE_TAIL_BUDGET=600s，不改其值，不复用READ_FAILURE_BUDGET=120s、不另加配置。RunControl保留临时state/stop观察接口，但其第一硬stop不可被等待遮蔽：现金等待发生后出现非CASH_PENDING stop，WaitCash→StopNewRisk，第一硬stop写入并重置stop_event_emitted让原lifecycle输出新事实；之后更多硬stop不改首个硬因。原CASH_PENDING事件保留，不回写历史。已有硬stop后进入现金等待仅补事实、不改变终态。

| 条件 | must_end / may_add_risk | 原drive动作 |
|---|---|---|
| Ready、无degraded/硬stop/损失/期限 | false / 沿原规则 | 原sync/strategy/settle |
| 有效CashWait，无硬stop | false / false | 原poll tick只读观察，绝不新RESERVE/sign/POST/cancel或策略副作用 |
| 等待中Read/Execution/Valuation短暂失败 | false / false（未耗尽原各自预算） | 继续原降级观察；成功只清对应失败，不清W0/claim |
| 后到人工stop/父EOF/control/output/loss/unknown/事实冲突/原读失败预算耗尽 | true / false | 第一硬stop胜出，原有界cleanup/final/return；不得等到账才停 |
| now达现金600s而原deadline未到 | true / false | 保留CASH_PENDING+takeover_required，final不完整；无新stop词汇 |
| now达原任一时钟deadline（含与到账同tick） | true / false | 原DEADLINE（若无更早硬stop），先关发送；只允许事实消费/收尾 |
| 全部精确核销且仍在双时钟有效窗口、无其余风险/降级/硬停 | false / 原完整guard重验后才可为true | 清本次wait，废弃旧candidate，下一原tick采新输入进入同core/原发送链 |

每次wait入口、read前后、核销恢复前、tick与wait_controlled_stop观察时均取原clock。有效条件同时为 `now.utc < min(W0.utc+600s,deadline_at)` 和 `now.elapsed_ms < min(W0.elapsed_ms+600000,run_elapsed_deadline)`，任一等号即不得恢复；读取失败/倒退标记不可延长等待，沿既有DATA_UNAVAILABLE/CLOCK保护停止。W0首次官方正claim或可归属现金证据任一先到即记，重复/部分回收/成功读/轮次变化不重置。完全清除后未来真实新claim可建立新W0，总run原deadline永不重置。

`runtime.rs::drive`仅小分派：原sync_live仍执行；若处于wait则调用 `cash_wait::observe_wait_tick`（复用原sync/settle/必要mark读的入口及原poll/settlement cadence）并跳过strategy.tick/is_halted的cancel分支，不能让is_halted/entry_stop提前结束或继续策略。helper不得持operation lane再调用自行取lane的sync/settle；各原操作自己串行，State不跨await。等待期间只读future可由原控制通知/期限select中断；不丢弃已可能POST的future、不引入热循环/第二runner/长期调度。`paper.rs::wait_controlled_stop`只观察真正终止和deadline，并调用wait预算检查；paper分支不变。原settlement cadence用现有SETTLE_CHECK_EVERY，fake测试推进tokio时间/原clock而非真实等待600s。

`finish_controlled_live`保留原cleanup30s及只读tail，但已有CashWait时tail上限取W0剩余额度、原期限/原收尾规则较小值，绝不从finish再给600s；现金等待预算已耗尽则无额外恢复窗口。终止后到账可以补核销/完整事实，但不得回Ready/再RESERVE。cash_complete按必要现金事实而非exit0决定；没有全部事实仍INCOMPLETE/接管。600s不是兑付SLA，真实领取延迟分布未验证。

### R16.6 本轮精确allowlist与G3

下表仅授权后续Implement的必要子集，不授权整个目录；均BOT相对路径。原27路径加Pascal明确批准的§R16.6.2唯一既有Python测试路径，当前总范围为28个唯一路径。新模块路径是明确planned文件，并非声称已存在。其它旧§10清单不作为本轮额外权限。表内测试仅cfg(test)/离线synthetic；§R16.6.1/2只授权列明符号的必要fixture/旧断言迁移，不允许顺手搬迁旧大测试、格式化全仓或修改生产selector/activation。

| 精确路径 | 真实缺口 / 符号与最小用例 |
|---|---|
| src/bot/runtime.rs | drive按CashWait跳过策略/保留原只读和退出；D16-06/09原drive不提前finish及真续轮 |
| src/bot/runtime/live.rs | 注册claims子模块、RuntimeAccountObservation接线/T0、版本及commit计划；原历史/普通live行为回归 |
| src/bot/runtime/live/claims.rs（新） | 原claimed_payouts/check_account_delta_with_claims最小同义迁移、runtime唯一owner/两式纯验证；1atom/重复/历史隔离 |
| src/bot/runtime/live_control.rs | 注册cash_wait/diagnostics/两测试子模块；RunControl stop/must_end、credit_claim统一提交、guard各实际分支通知 |
| src/bot/runtime/live_control/cash_wait.rs（新） | W0/预算/无风险只读tick及恢复资格，不记余额；双时钟边界与硬停次序 |
| src/bot/runtime/live_control/diagnostics.rs（新） | 同clock、core结果到封闭诊断/age投影；拒绝优先级和缺测/倒退 |
| src/bot/runtime/paper.rs | wait_controlled_stop窄hook到等待预算/真正终止；paper语义不变 |
| src/bot/runtime/live_accounting.rs | apply_official_result/pending统一提交/事件顺序、project_window排除opening历史claim收益且不抬C0；finish的W0剩余tail；正反到账/历史分责；仅§R16.6.1列明的opening旧测试预期随契约迁移 |
| src/bot/runtime/live_events.rs | prepare_order、claim/reconciliation/lifecycle薄投影，stop新硬因及不重复confirmed；真实producer序号 |
| src/bot/runtime/live_events/types.rs | OrderPayload与order校验同义移出并re-export、旧order缺diagnostic规范化委托；严格门面回归 |
| src/bot/runtime/live_events/order.rs（新） | 原OrderPayload/校验和可空诊断封闭十键；递归坏键/旧流兼容，非资金逻辑 |
| src/bot/runtime/live_events/tests.rs | 原schema回归必要构造适配、未知/重复键/非法age断言；旧8例及已有断言保全 |
| src/service/venue.rs | RuntimeAccountObservation/RuntimeClaimInventory/BoundClaimEvidence和typed诊断DTO、OrderVenue默认只读wrapper/guard通知；不变AccountSnapshot/旧impl必填形状 |
| src/service/predict_fun/account.rs | 注册runtime_claims/r16_tests；将原read_account_snapshot共同读取主体最小移到子模块；不迁整个history/chain/旧测试 |
| src/service/predict_fun/account/runtime_claims.rs（新） | legacy/runtime同次完整读取、positions→history依赖、bound证据及官方身份复用；冷/热/未声明hash |
| src/service/predict_fun/account/r16_tests.rs（新，cfg(test)） | 依赖时序/缓存与历史保护、balances+authorize故障边界；原SyntheticTransport封闭fake |
| src/service/predict_fun/fills.rs | OrderVenue wrapper委托、prepare/sign/bound/POST实际失败诊断通知；原错误返回/并发/首poll保持 |
| src/service/predict_fun/controlled.rs | 仅cfg(test)注册r16_fixture及最小synthetic调用seam；不改生产signed-bound/transport算法 |
| src/service/predict_fun/controlled/r16_fixture.rs（新，cfg(test)） | 扩已有SyntheticRpc/BookTransport为可控账户atoms/官方结果/故障，不替代PredictFunTrader/原sign路径 |
| src/bot/runtime/live_control/tests.rs | 共享fixture/helper必要可见性及§R16.6.1列明两函数的硬stop旧预期原位迁移；禁止净增行/新增case，最终≤3596且绝对<3600；其余旧断言不变 |
| src/bot/runtime/live_control/tests/claim_wait.rs | 仅§R16.6.1列明ClaimRead/ResumedVenue及helper的typed fixture、现金先到/失配硬停旧预期迁移；原10个case同名保全，未被替代的安全断言不变；不以mock替代新adapter/drive链 |
| src/bot/runtime/live_control/tests/r16_cash_drive.rs（新，cfg(test)） | 原drive+实际adapter两种到账顺序、多claim/硬停/边界、emit原始流；D16-06–09 |
| src/bot/runtime/live_control/tests/r16_diagnostics.rs（新，cfg(test)） | 原guard各阶段/未发与unknown/paper-live共同域对拍；D16-01/02/05/10 |
| src/bot/runtime/live_control/tests/send_timing_bench.rs | 同版T0→Tp/Tb→Tp真实测量、严格JSON/历史冷热点条件；D16-03 |
| src/bot/runtime/timing.rs | 旧stage重复键改有序segments/serde输出和revision，保留gated/inert默认；无临界区阻塞测量 |
| tools/predictfun/btc5m_live_events.py | validate_live_event/LiveRelations首写及reader共同支持order.diagnostic、按owner现金等待/硬stop索引；无生产配置/执行权限 |
| tools/predictfun/tests/test_btc5m_r16_integrated.py（新） | 原Rust输出→原supervise/LiveEventStore→read_live_run；原健康流、反例/多claim/硬停/严格JSON |
| tools/predictfun/tests/test_btc5m_live_events.py（既有，Pascal补充授权） | 仅§R16.6.2列明的两处已冻结旧预期迁移；全部原用例/未受影响断言保全 |

实测物理行数（2026-11-23，含空行/注释）：runtime2398、paper2364、live2871、live_control1519、live_accounting1246、live_events692、types1199、live_events/tests576、live_control/tests3596、account2986、fills2309、controlled1124、venue815、timing115、send_timing_bench137、Python live_events896及原test_btc5m_live_events893。不是旧§10各父≤2400的事实；本次不修改根G3、不授≥3600豁免。

- live.rs（2401–3599）：职责仍唯一实绩账/账户对账。只迁上述两个直接相关纯claim helper到live/claims.rs并保持门面；父只增加wrapper/版本/T0接线，不在父写新归属算法或测试。先同义迁移并跑live回归，再添加新证据校验，最后跑原drive/reader。不得为了到2400大搬apply_snapshot/旧测试；本轮最终父≤入口2871、绝对<3600，下次跨职责/超过该入口须新Design。
- account.rs（2401–3599）：职责仍链读/完整history/身份保护；共同账户snapshot主体和新runtime证据放account/runtime_claims.rs，父只注册/委托，不扩history/chain/老测试；最终父≤入口2986、绝对<3600。先迁读取主体→旧snapshot回归→positions依赖及bound证据→cold/hot/unknown反例；不得为压行删注释或改分页/缓存含义。
- live_control/tests.rs（3596）仅可见性修饰及§R16.6.1两函数的reason/state预期原位替换，最终≤3596、绝对<3600；不得删断言/注释、压行或改变fault矩阵凑行数。新增硬停事件/恢复反例仍放指定r16_cash_drive.rs，诊断新case仍放r16_diagnostics.rs，注册放父live_control.rs。本修正不搬旧case、不改限定名；若原位修改确需增长，先给主控精确源/目标（限既定模块）、符号和逐项等价覆盖方案并获准，不能自行广泛重构或挤掉原覆盖。
- runtime/paper/fills继续≤2400且只薄hook；若接线将越界，把本表已指定helper放对应子模块，不默许另建未列文件。live_control/live_accounting≤2400的受控扩张仅本合同职责、独立Validate；新的cash_wait/claims/diagnostics/runtime_claims各≤1200，所有新测试/fixture文件各≤1200。
- types.rs/live_events.rs继续原≤1200硬边界，先移OrderPayload及order校验到order.rs后加字段；order.rs≤1200，不让1199行父直接堆叠。controlled.rs仅cfg(test)注册，保持≤1200；venue/Python live_events/timing及相关小测试目标≤1200。迁移保留可见性门面和测试限定名；仅§R16.6.1逐项列明的新契约替代预期可改，其他旧断言全部保留，非重复实现。

明确只读：phase1.rs及其模型/测试、arbitrage.rs、taker.rs、phase1_control.rs、live_control/channel.rs（原EOF/ACK seam只调用）、predict_fun.rs/request.rs、其余SDK/signer/cli、btc5m_control.py（含selector/candidate_input_error/supervise）、btc5m-live-activation.json、所有公开配置/依赖/锁文件、README/其他文档/observer/history/replay/冻结研究/旧run/旧candidate/生产数据。需要原supervisor可在测试注入只读调用，不能改运行态。未列文件若确有编译/消费者必要缺口，记录证据交主控修窄范围，不自行扩大。

#### R16.6.1 既有测试迁移矩阵（V1.15同版范围修正，2026-11-23）

本节只消除§R16.4/5已冻结行为与旧测试禁改范围的矛盾，不新增业务决策或文件。以下路径均相对BOT，函数名保持原样（包括含旧语义的历史名字），不删除/skip/ignore/xfail。修正的是断言所表达的旧规则，不是把所有失败判成“旧测试错误”；未列符号只沿原allowlist职责，新缺陷不得改测试迁就。所有fault分支、atoms/身份/generation/费用/未知风险负例、原账务不回滚和幂等覆盖必须保全。

| 精确文件 / 函数或fixture | 原期望 / 迁移后的精确期望 | 来源与不允许改变项 |
|---|---|---|
| src/bot/runtime/live_control/tests.rs::live_known_conflicts_override_missing_without_rewriting_outcomes | `applied=true`发生真实冲突后stop仍CASH_PENDING → 与未applied冲突分支同为FACT_CONFLICT、StopNewRisk、0新增；第一硬stop黏性，后来到账不解锁。可原位替换reason及对应旧注释；新增状态/事件反例放r16_cash_drive.rs | SPEC §R16.5终止优先、D16-09；原applied两值/全部15个fault及conflict判定、outcomes不改、net_cash/net_inventory不回滚、冲突必有事件的断言不变；非conflict分支不改成冲突 |
| src/bot/runtime/live_control/tests.rs::incomplete_official_results_preserve_live_risk_and_sticky_reason | `prior=CASH_PENDING`后读到本函数构造的缺失/异常官方事实，旧expected_reason=CASH_PENDING且WaitCash → DATA_UNAVAILABLE且StopNewRisk，修复事实后仍该第一硬stop、不可恢复；READY/OPEN_ATTEMPT仍DATA_UNAVAILABLE，DEADLINE仍DEADLINE/StopNewRisk | 已读apply_official_result的Pending且非normal_unpublished_result分支；本函数全部field均不构成正常unpublished；paper::same_round/revised_result只读复用。SPEC §R16.1原安全门、§R16.5终止优先/D16-09；全部4个prior/20个field、账本/预占/outcomes/原seq幂等及修复后事实可消费断言保留。正常OPEN的assert_normal_result_wait不在本迁移中，不把短暂读失败一律硬停 |
| src/bot/runtime/live_control/tests/claim_wait.rs::{ClaimRead,ResumedVenue}::runtime_account_observation（新增impl方法）；同文件claim_read、claim_snapshot、claimed_win | 旧AccountSnapshot.claimed_win兼任本run证明 → 同一次snapshot加显式BoundClaimEvidence，以当前closed参数/原attempt真实identity、hash、pair、generation、Q/P构造；runtime不再走历史ClaimedWin fallback。允许必要构造/调用及pending内部表示断言改为相同逻辑键/Q/P/版本语义 | SPEC §R16.4.1–6；不额外读账户/执行以推进generation、不从展示f64重建生产金额、不替坏token/差1atom输入“纠正”成合法数据、不虚造owner；原ResumedVenue发送/查询仍委托实际trader。这是局部fixture，不代替D16-06/07真实adapter证据 |
| src/bot/runtime/live_control/tests/claim_wait.rs::a_claim_credited_before_the_official_result_never_stops_the_window | 现金证据先到但runtime结果未消费仍Ready/无stop → WaitCash/CASH_PENDING、may_add_risk=false，保留pending且claims/B/R不加，首次证据记W0；runtime消费完整官方结果并以当前generation完整读重证后才Ready、一次精确credit/COMPLETE | SPEC §R16.4.5–7、§R16.5触发/清除，D16-07；允许必要重读步骤及原状态预期迁移，不允许仅把pending tuple直接提升或删“未确认不入账”断言；最终精确Q/P、cash_confirmed、pending移除/完整性仍保留 |
| src/bot/runtime/live_control/tests/claim_wait.rs::the_real_producer_pays_the_claim_and_the_reader_can_follow_it；the_real_producer_trades_again_after_the_exact_claim_and_the_reader_follows_it；a_later_exact_claim_clears_the_cash_wait_and_the_final_cash_is_complete | 只迁typed ClaimRead/ResumedVenue构造/调用及必要当前读证明，结果先到仍WaitCash，精确现金后Ready/一次credit；后一交易case仍下一不同轮实际两次sign/POST，不把断言改成“无异常即可” | SPEC §R16.4/5、D16-06；原发送/账务/COMPLETE/final语义断言不改；captured_late_exact_claim_final_reports_complete_cash仅受生产者fixture联动，CASH_PENDING历史、final cash_complete=true/takeover=false/run_status=STOPPED预期不变 |
| src/bot/runtime/live_control/tests/claim_wait.rs::the_real_producer_refuses_a_claim_one_atom_short；a_claim_one_atom_short_is_never_booked_as_cash；a_late_claim_that_is_not_exact_leaves_the_cash_wait_in_place | 同次完整账户证据差1atom，旧check_runtime_account.unwrap成功、保留WaitCash/CASH_PENDING（a_claim_one_atom_short还把坏proof留pending）→ 读核对拒绝/Err、StopNewRisk/RECONCILIATION_REQUIRED（无先前硬stop时）；坏proof不能成为可核销pending。claims/B/R不加、不得恢复，final现金不完整/接管保持 | SPEC §R16.4.2–6、§R16.5成功读失配不是瞬时读失败、D16-08/09；只迁错误/终态/坏pending预期，不删1atom注入，不改成容差或假装未收到完整证据。captured_one_atom_short_claim_keeps_the_cash_incomplete的final cash_complete=false/takeover=true断言不变 |
| src/bot/runtime/live_control/tests/claim_wait.rs::a_claim_never_clears_a_stop_that_is_not_the_cash_wait | DATA_UNAVAILABLE先到分支：只迁typed fixture，合法精确proof仍须读核对成功，stop/state/may_add_risk仍DATA_UNAVAILABLE/StopNewRisk/false；runtime结果缺失时只存pending不加现金，不把因fixture没提供typed证明导致的Err当合格结果。foreign token分支：仍Err，旧WaitCash/CASH_PENDING → StopNewRisk/RECONCILIATION_REQUIRED、0新增/0现金；保留错token注入 | SPEC §R16.4.1/4/5及§R16.5第一硬stop黏性、D16-08/09；不把先前DATA_UNAVAILABLE改成新reason，不让foreign proof只等600s；两个分支都保留，不弱化为“不是Ready即可” |
| src/bot/runtime/live_accounting.rs::tests::an_opening_claimed_payout_adds_exactly_its_cash | 函数实际为无attempt、C0=10 USDT、opening历史claim=1 USDT；旧cash=11、net_pnl=+1 → cash=10、net_pnl=0、realized=0、NAV=10，status=Complete与非负零仍保留；opening fixture仍返回1，不改为0规避 | SPEC §R16.4.2/3/6、§4.4预算与收益分责、D16-08及Design §R16.4既有project_window设计；该预期确被新契约替代，不要求把候选project_window改回历史收益重复入账。startup仍核C0+历史现金/实际Cb，两式仍从Cb起算；不能因此削弱startup资格或把历史现金再注入本run预算 |

迁移范围判定：仅上表明列的现金先到状态、失配硬停、opening收益和typed证明是合法旧预期迁移；精确到账后仍不能核销/续轮、硬stop被现金清掉、错误owner/代际/atoms仍获准、重复入账、reader/writer不一致等均是候选缺陷，必须修候选而非降低断言。上表之外未受影响测试保持；不把原日志13fail逐条推定为测试错误或新建13条修复链。新增必要检查在原指定小模块补齐，原10个claim_wait测试同名保留且各安全语义可逐项追溯。

#### R16.6.2 主控接手后的单一路径补充（Pascal明确批准，2026-11-23）

本补充不改变公开契约，也不重开RFC/SPEC阶段。真实失败证据为`evidence/yquant-takeover-reader-red-clean-env.log`（29用例，6个failure记录及7个error记录；其中事件序号漂移已另在生产者审计投影处修复）。唯一新增授权路径为上表`tools/predictfun/tests/test_btc5m_live_events.py`，总28路径、不得增加第29条。仅允许：

- `test_all_nested_missing_and_unknown_keys_before_first_write`：将order的历史可缺省`diagnostic`列入与原`stop_detail`相同的精确兼容例外；其余任意缺键/未知键/首次写入前拒绝与原用例全部保持。新集成测试须单独证明缺diagnostic归一为null、非null诊断的每个必填键缺失仍拒绝。
- `test_a_claim_is_judged_before_it_is_booked_and_the_reader_agrees`：差1 atom已按§R16.6.1成为硬停、拒绝该账户证明；终态必须保留未核销库存，不再要求最后一次早于成交的对账位置等于最终库存。改为严格断言原生final仍不完整/需接管、硬停reason正确、未核销份额与实际执行净份额相等、无CASH_CONFIRMED；精确到账分支仍须最终持仓与有效对账一致并完成现金闭环。不得删除用例、修改1 atom注入、弱化为“无异常”，或放宽生产reader去接受矛盾资金事实。

实现继续由获明确授权的YQuant主控承担，原卡行政HOLD防并发；独立Validate仍由原`yquantreviewer`卡完成。此范围补充不是工程PASS或生产授权。此前27路径及范围修正记录保留历史。

### R16.7 最小真实消费者fixture与验收映射

复用原 `controlled::synthetic_controlled_two_round_trader`、`account::SyntheticTransport`、candidate_tests的真实core/clock/ACK/emitter helper及Python `native_stream`/metadata/原supervise测试模式。新r16_fixture只替换transport事实与时钟，不替换Broker、PredictFunTrader、execution parser、account历史/positions/官方投影、核销/drive/writer/reader。测试默认无socket、真实sign/keyring/API/RPC/数据库/资金方法一经调用即fail；cfg(test) fake签名不产生真实签名或交易。健康金融事件由实际producer输出，不手写JSON；坏流可在真实流副本作单点mutation。

固定结果先到脚本：同core第一轮经原adapter一次fakePOST→实际partial/完整净fill/费用/Closed→原官方消费者确认正claim、T=W0（复现09:55:06.275 CST的相对顺序）→多次原drive poll读到账前现金/持仓，assert无finish、0新sign/POST/RESERVE→推进5407ms，transport将同token份额移除且collateral精确增加P→原runtime_account_observation完成positions/history/chain/官方证据投影→Broker完整两式核销→原producer输出reconciliation/CASH_CONFIRMED→原reader清仅该等待→下一不同300s轮新输入经同core和fake执行器第二次POST。金额使用可配置synthetic合法份额/成本，另以run018公开2.0384份/0.936 USDT/2.0384 USDT作atoms算术fixture，不冒充原run事件重放或重新执行历史交易。

反向脚本：只让account adapter所用MarketData先看到完整官方结果及精确现金/移除证据，runtime官方消费者仍读到正常unpublished；先停新增并记W0、保留pending、不增B/R、不误foreign；后让runtime结果完整，当前generation重读证明→同核销链→下一轮真实fakePOST。正常unpublished使用原三态规则，不虚造结果；两个消费者都无官方结果时保持未知，不能生成到账证明。多claim脚本分别支付并确认，第一笔只入账且等待不清；全部闭合才恢复。所有正例最终都需原drive主动按受控deadline结束并由原final/ended/reader判定，不以abort任务或内存Ready代替续驱动。

| SPEC验收 | 最小真实断言与反例owner |
|---|---|
| D16-01 | r16_diagnostics→live_events/order→Python首写/reader：PREPARE/SIGNED_BOUND/FACTS/ACK/SEND_PERMIT/POST可达分支，stale分列、limit/depth/edge/round非stale；旧合法缺diagnostic流、非法键/bool/age/重复JSON键写前拒绝；decision无机会不编order |
| D16-02 | 原CandidateRefused0POST释放本attempt→下一合法轮；硬身份/ACK失败仍停止。timeout/401/坏响应首次poll后Unknown、原风险/单hash保留、sign/POST次数不增；真正RejectedFinal须权威闭合 |
| D16-03 | send_path_timing_benchmark新revision：T0在账户请求前、Tp在ACK+gate最后检查后，使用不为0的ACK延迟证明未截facts；冷/热declared历史与新hash反例，全部样本/缺测/nearest-rank；旧before NON_COMPARABLE |
| D16-04 | account/r16_tests延迟positions只带market、matches缺declared hash、冷/热两组；完整且原优先级，新未声明hash拒绝/memo不抹扫描 |
| D16-05 | 双故障及prepare竞争矩阵严格按R16.3，原typed错误相等，0sign/POST |
| D16-06 | r16_cash_drive的结果先到脚本；等待0新增且drive未finish，到账后原writer/reader见一次CASH_CONFIRMED，下一不同轮实际到fake执行器；禁止仅mock claimed_win或直接credit_claim |
| D16-07 | 原适配器现金证据先到、runtime结果后到；多claim分批；pending不增B/R/W0不重置、所有owner闭合才续轮；局部claim_wait现金先到旧Ready断言按§R16.6.1迁为WaitCash，不能替代原drive验收 |
| D16-08 | Q/P±1atom、错market/token/side/pair、foreign/多owner/额外现金、未移除库存/挂单/unknown/inflight/fee页缺失、旧generation/冲突重放均不恢复；完整成功读的账实失配为硬停而非可等待；§R16.6.1的opening测试排历史收益但不削startup/Cb证明；DRAW floor/零赔付残余、重复一次收益/一次confirmed |
| D16-09 | fake双时钟W0+599999/600000/600001ms、UTC/elapsed任一先到、原deadline更早/同tick、暂停/回拨；短读失败再成功不清cash wait；120s原读预算耗尽和硬stop/loss/EOF/输出故障两种顺序、同tick到账均0新增，first hard stop不改、尾查不重给600s；§R16.6.1两tests.rs函数迁移后保留完整fault矩阵，原producer输出后到硬stop且reader不会被CASH_CONFIRMED解锁 |
| D16-10 | readonly原core共同输入域pair：概率/方向/净EV/纯拒绝一致，live专属account/claim差异明示；paper账本、R13/R14/R15受影响回归、selector/activation/旧候选/旧证据未改，真实delta不是mtime归属 |

后续命令计划（本T2未执行；cwd=BOT；TARGET替换为当前worker scratch下独立构建目录，Python子进程同样显式CARGO_TARGET_DIR，禁止默认target）：

```text
cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::live -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::account -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::controlled -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::live_events -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::live_control -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::paper -- --nocapture
cargo test --locked --offline --target-dir "$TARGET" --lib bot::arbitrage::phase1 -- --nocapture
cargo check --locked --offline --all-targets --target-dir "$TARGET"
YQUANT_TIMING=1 YQUANT_TIMING_RUNS=9 YQUANT_SYNTH_RTT_MS=170 cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::live_control::candidate_tests::send_timing_bench::send_path_timing_benchmark -- --ignored --exact --nocapture --test-threads=1
CARGO_TARGET_DIR="$TARGET" /home/pascal/workspace/yquant-investment/.venv/bin/python -B -m unittest discover -s tools/predictfun/tests -p test_btc5m_r16_integrated.py
CARGO_TARGET_DIR="$TARGET" /home/pascal/workspace/yquant-investment/.venv/bin/python -B -m unittest discover -s tools/predictfun/tests -p test_btc5m_live_events.py
```

探针使用上行完整限定名；实施若发现实际限定名不同先用--list核对，必须实跑1个目标测试，0test/--list不算通过。仅该已审阅离线ignored探针可显式执行，不跑其它ignored联网测试。9次RTT170是复用旧条件非验收总数门槛，冷热历史分别报告；不是生产达标。所有fixture临时目录使用当前worker scratch，Python测试继承TMPDIR，no network/secret guard显式开启，不安装依赖；缺依赖/必需验收被拒则保留增量block。

### R16.8 交付、身份与文档Gate

实施顺序：记录入口HEAD/精确文件hash及旧selector/activation/candidate身份→两个父文件最小同义迁移/原回归→同次adapter证据与Broker纯核对/统一commit→WaitCash与硬stop/driver→diagnostic/wire/新同版测量→真实Rust producer经原supervise/first writer/reader→最终独立候选与受影响回归。不得在本Design卡执行这些步骤。allowlist内的planned work不标成Gate finding；文档歧义/互相冲突才是finding，未闭合任意blocker/major/minor不能放行。

新唯一候选隔离根固定 `ROOT/data/reports/2026-11-23-btc5m-r16-integrated-validation/evidence/candidate-r16/`，最终binary为其 `polymarket-toolkits`；scratch独立target实际locked/offline build成功后create-new复制并核源/目标SHA，不覆盖已有目标或旧candidate-r14/r15，不修改btc5m_control.py selector/activation/README。候选manifest包含ROOT/BOT HEAD、全部本轮实际源文件hash、入口→最终delta（含新文件）、binary SHA、build命令/native exit、输入fixture与measurement_revision/hash；旧上游dirty通过入口bytes排除归属，mtime不作证。可变源码与历史candidate不相等不自动违规，须看该候选实际delta及本表边界。

新原始日志/JSON/文件delta仅create-new保存主题evidence/下，不能重写历史before/run018/旧report/旧卡PASS。唯一正式验收报告由独立Validate维护在 `ROOT/data/reports/2026-11-23-btc5m-r16-integrated-validation/report.md`（非本T2交付）；原始证据同主题evidence/，临时脚本/profile scratch不建任务状态镜像。报告逐D16项记录实际argv/cwd/native exit、候选/输入/运行条件/未验证项，最终候选改变则补跑受影响项，复用证据须身份/依赖/输入仍适用。

本T2完成前只检查三实体/V1.15/source pointer/本地引用、精确allowlist与新路径、物理行数/迁移边界、可计算两式/时间边界/全部D16 owner、历史保全和定向git diff --check。上游RFC/SPEC无需改冻结语义；其“下阶段Design需修订”是T1阶段记录，现已由本文兑现。业务测试/build/真实PredictFun或BSC≤5s/claim到账分布/部署/交易资金均NOT_EXECUTED；仍不声称能够识别观察上完全相同的抵消外部流，继承账户独占与SPEC §R16.4.8证据限度。工程离线PASS与生产许可严格分离。


## 本轮生效契约：公开 run JSON 参数化（2026-11-22）

来源：t_298e36df 与 Pascal 本轮已授权 Light 决定。下文旧 100/2/2、98/1/1/10/20 及历史算术、FAIL、原始 bytes 均保留为历史示例；本节替代其“唯一合法数值”含义，不追认旧运行。新入口显式要求 `controlled_run={budget_usdt,duration_seconds,operations_mode}`，资金仅复用 `strategies.btc_arb.order_usd` 和 `strategies.limits.{max_order_usd,max_market_usd,max_total_usd,max_loss_usd}`。缺省时旧 paper/legacy/replay 行为不变；同一候选 binary 与通用 launcher 从一份公开 JSON 冻结全 run 参数及 config SHA，不从账户现金自动推预算，不换 config 复用 activation。

参数关系为 target≤order≤market≤total≤budget；各金额必须有限、正数、非 bool、无溢出，最多六位 USDT 小数且≤1,000,000,000 USDT（限定到微 USDT，保证现有 f64 DecisionCore 输入的公开十进制往返唯一；风险 atoms 从原始 JSON 数字 token 精确解析，不从 f64 反算；budget_usdt 另可为≤18 位小数的十进制字符串（按 atoms 精确映射，不截断、不四舍五入、不容差），使 C0 能逐 atoms 等于观察到的 collateral，其余金额仍限六位小数）。loss 独立为正，不要求 loss<exposure；原 0.5 USDT dust floor 保留，不自动缩单。当前公开示例 budget=97、target/order/market=1、total=10、loss=20、duration=86400、unattended，仅示例。预算 B=C0+R−K、NAV=C0+net_pnl 的 C0 与 loss/各 cap 全部取本 run 冻结值，原账户现金单独保留。实际 exposure≥total 沿原黏性停止，不重启。

新 controller 从配置 duration 生成 deadline；若显式 CLI deadline/mode 存在须相同否则拒绝。native options/run/context/runtime 与现有双时钟一致；supervised 0<duration≤21600、unattended≤86400，旧 unsigned 6/72h 与旧 signed 6h 不变。started/final/ended 与严格 reader 使用同份 frozen 配置，禁止通过任意预算常数放宽检查；旧 run007..011 只读兼容、不回写。

定向消费者：config.StrictJson/load_controlled → native options → Broker LiveState；arbitrage 原 order_usd→DecisionCore target→attempt；live.seed_predict 预算准入；taker 预占/可用额/check_caps；live_control FINAL_SEND/total stop；live_accounting project_window 预算与 loss；Python control 固定值/started/deadline 与 live_events 首写、关系索引、ended/reader。超大文件仅原位接线，参数解析与新测试放小模块，不扩既有 tests.rs；本次修改仍须由独立 reviewer Validate。

Canonical `tools/predictfun/btc5m_launch.py` 仅机械归位获准旧 wrapper 步骤，复用 control/live_guard/reconcile 事实及 lazy PortfolioMongoLoader。import/参数检查/默认预检无执行副作用。run/window/auth、声明订单 hashes、精确旧 ARMED 目标显式输入；完整新鲜≤900s、同账户/config 的 reconcile、positions/history、无挂单、外部流及 gas、现金≥budget 的资格检查先于 activation 改动、旧 ARMED 轮换、arm、秘密读取及 child。失败上述副作用为零；成功仍需显式执行授权；精确匹配一条旧 ARMED、不通配删除、不重试，保存旧记录及 activation 原 bytes。原 child 再核账户/预算；本轮仅 fake collection/activation/child 离线验证。

## 1. 设计结论与范围

继续唯一 RoundTaker → DecisionCore → Broker → PredictFunTrader。显式新候选共用 phase1_net_shares，live 不创建 PaperCash；原 LiveState 保存实际金额/份额/预占/水位，新增运行元数据及原子量投影，不另建交易主账。Mongo 只记录一次 ARMED 拒绝屏障，不恢复余额、不自动续跑。健康单进程可做不同轮次的合法交易；硬停或未知提交不可自愈回 READY。WAIT_CASH 仍仅按原 R16 精确现金条件解除；R3 官方结果复核独立。R22 是第三种内部只读观察，只按自身证据/截止清除，不是可撤销的硬停，也不代清其他阻断；见 [§R22](#r22)。

原 T2 唯一新增文件是本文；本次 Amendment 唯一可修改文件仍是本文。下文方案均为目标合同；部分接缝已由 L1 落盘，当前已见能力与尚待实现项严格按§2增量说明区分，不能把 planned implementation 当已执行结果。当前不构建、运行业务、读交易秘密、连接 Mongo/私有 API/RPC、真实签名/认证/订单/取消/资金、发外部告警、改服务/调度/权限/profile/依赖或 commit/push。不能以文档静态通过证明可上线或有 alpha。

增量优先级：仅获验收的显式 07-007 候选替代旧 signed legacy / signed-null / 无跨进程保护对应 non-goal；旧07-002/003/004/005/006其余契约、历史 FAIL 和证据不改。普通 paper/live、其他 venue/策略、history/replay、unsigned v2、observer unsigned-only 默认不变；不做混合模型、动量、OBI、主动退出新策略、通用 OMS 或资金循环服务。

## 2. 基线 reconcile 与源码事实

路径均相对 BOT；行号为本轮 read_file 的定位。ROOT main、既有07-006三文档/pipeline/BOT dirty 由 git status 实际观察；不把共享修改归本卡。入场 HEAD 沿上游 ROOT `9e06cdac513cd7ec616ee4f7877913330195fcf2`、BOT `8f5dcba5b0334623bb0faf5c861fc342c1fe514e`，后续需最终身份核验。

| 接缝 | 保留的现有能力 / 证据 | 本轮真实差量 |
|---|---|---|
| arbitrage.rs:47–103,712–832 | 唯一 core / 原 phase1 tick / 正 fill confirm；observer已隔离live | is_phase1 目前由paper决定；原同步 take_candidate 无 live await 接线 |
| phase1.rs:223–365；paper.rs:641–698,880–1063 | 不可变候选、revision、共享 recheck、phase1 clock / 输出失败位 | phase1运行元数据可被live借用；不复制模型或给live虚拟现金 |
| runtime.rs:624–766；runtime/live.rs:75–253,427–559 | 先预占、hash/tombstone、真实snapshot、水位/coverage、原子净现金/净库存、账户对账 | 投影delta的净字段/实际应用有效性；原子预算/mark/latch和控制事件 |
| venue.rs:89–237 | submission/quantity/closure/accounting分离；零成交VWAP例外 | 类型化发送hook、已签边界与严格公开投影；不换OMS |
| fills.rs:87–247；predict_fun.rs:1425–1505 | 固定hash、真实签名/鉴权、原单次POST；NoReplay | 最后 token() 仍可能await；当前无耐久ACK及最终core检查 |
| fills.rs:482–493；predict_fun.rs:477–525,1610–1639 | 签名 maker/taker、最坏档位、限价、实际请求body | 新域验证BUY份额费及原子已签净到账下界；不信option名称 |
| predict_fun.rs:350–352；fills.rs:868–886 | ApiCreatedOrder当前仅order_id；原chain.settled/closed已做真实证明但snapshot不带结构化证明标志 | 接住官方removalLockedUntil和同一读代settled证明，不把不存在字段当已有；只加元数据投影 |
| account.rs:239–290,1098–1295 | 固定账户/decimals/余额/权限、AccountGate预算与unconfirmed | 最后检查只能豁免本单Prepared的自占位，不能误封正路径或放过别单 |
| control.py:957–1064,1565–1703 | 固定签名child、keyring/环境来源、supervise/首次写 | 新版本严格writer/reader、ACK、单账户锁、Mongo屏障、运行final |
| observer.py:965–1015 | reader在调用时局部import btc5m_control | 当前run可能后续按原路径读源码；见§9，不用“已经加载”推定可改 |

07-002已验离线执行/SDK，t_3cfa9034/run3874 PASS_OFFLINE_REPAIR、t_655f69cf/run3876 PASS_LAUNCH_WIRING复用原签收。旧unknown→planned量问题已修，不再列待修；local_signer/cli/sdk_ops固定入口也已存在，不重建或直接修改。实际场馆、余额/批准额/Gas和存储部署仍未验证。

本轮只读官方公开网页：place-orders、fees、order-lifecycle（2026-11-19，链接见§12），明确201非final、MARKET部分FILLED、BUY扣份额及signed fee cap；无账户访问。提取服务403后以浏览器读公开正文，不是绕过venue登录。

V1.1 reconcile（2026-11-19）：以上表格、官方网页读取和行数是原 V1.0 的阶段基线，不冒称本卡重做。主控卡面已核 run3882 的局部候选及 cargo check native0、476 passed / 0 failed / 3 ignored；新增4例仅局部 apply/Broker 回归，本卡未重跑，不能当完整 live 消费者验收。此次定向 read_file 实见 live_events.rs 共1356行，生产1–1172、cfg(test)从1174开始，8例见§11.1；LiveEvent.payload、emitter.envelope/write仍接 Value（217/640/761），尚未满足严格 typed 合同。本修订只给其 types/tests 拆分落点，不将原 T3 计划重新立项。

剩余工程缺口仍保留：paper.rs:900 仅 paper.phase1、live evaluation 恒 false；taker 新入口 check_entry 使用 usd0 全拒绝；共享 emitter/seq/lane/pending 和 expected_hash/ACK/parent-stop 未装配；fills 同步 permit 后 request 再 token.await，FINAL_SEND 及 State→handle→gate/首 poll 线性化未闭合；main 五参数/manifest、完整 native 正反例和 Rust producer→supervise→reader 尚待完成。这些是既有§3–8/§11的 T3 backlog，不是本卡完成声明，也不是新增设计范围。

## 3. 模式、装配与固定输入

### 3.1 显式选择，不升级旧入口

原 control.build_parser 新增 `--live-contract phase1_net_shares`、`--operations-mode supervised|unattended`、`--risk-window-id`、`--authorization-ref`、`--deadline-at`。五者在新signed域全部必需；缺部分、unsigned携带、signed+observer、非固定账户、非正时长或超过按 mode 的 activation 上限（supervised≤6h、unattended≤24h；等号允许，未知 mode 拒绝）均在秘密前拒绝。无新开关时维持旧入口和版本，不靠public config的 enable_trading 隐式升级。原 `--duration-hours 6|72` 不变；新live不能带该选项，旧模式也不能带新deadline。argparse需区分未提供与显式提供，不能因旧default=6误拒新入口。

Rust main增加相应 `--controlled-live-contract`、`--controlled-operations-mode`、`--controlled-risk-window-id`、`--controlled-authorization-ref`、`--controlled-live-manifest`。最后一项不是任意路径：只能为本run证据目录的 `live-context.json`，父按固定路径构造；它是无秘密公开启动上下文而非批准token。ControlledRun增加 `live: Option<ControlledLiveOptions>`，原构造器统一None；检索未见定义以外ControlledRun字面构造。新增 `from_live_arguments` 只服务显式新域；options 构造、run/manifest 预算绑定和 `check_runtime_config` 共用 `OperationsMode::allows_duration`，按完整精度判定 `0<duration≤21600秒`（supervised）或 `0<duration≤86400秒`（unattended），三处不使用各自常量、不因秒数截断放行超限；运行 validator 还核对预算与实际期限一致。父端 controller/activation guard/metadata 采用同义 mode-aware 判定；未知 mode/非正时长拒绝。原生 options→activation/context→runtime 的 6h/6h+1s/24h/24h+1s 及毫秒邻值由离线原入口回归覆盖，不等于真实 24h 长跑或上线许可；旧from_arguments仍精确6h/unsigned72h。受控ID统一原RUN_ID_PATTERN（先语法，不修补），非新域不读取manifest。

Ctx::connect_with_trader继续原trader_factory/account gate。新域在原signed分支构造原Broker后调用 `with_controlled_live(options, clock, supervision)`，要求live/PredictFun/chain56/fixed PredictAccount、原limits和模型固定、PaperCash=None；复用原SystemClock（UTC+含暂停elapsed）。Broker::is_phase1/phase1_clock/entries_stopped支持这一明确上下文。RoundTaker仍据is_phase1创建同DecisionCore::phase1；observer原is_live拒绝保留。

trade_phase1仅将调用处变为：paper用原take_candidate同步返回；live用原Broker的新 `take_live_candidate(...).await`，都反馈正净份额给confirm_fill。不把既有TakeResult变体或所有策略调用改成新协议。live Coinbase在broker秘密/签名/POST前以SOURCE_NOT_ALLOWED拒绝；保留原core可审计的经济诊断，不向07-005 decision.reason塞未定义枚举。live专属拒绝放order/stop.reason；无attempt的来源拒绝以stop SOURCE_NOT_ALLOWED停新增。common Binance域对拍core而非两个公式。

### 3.2 启动上下文与生产绑定的信任边界

仅新live读取固定 `BOT/tools/predictfun/btc5m-live-activation.json`。这是未来人工批准后才可物化的L1公共部署绑定，当前不创建；不是新授权系统、签名token或CLI任意路径。离线测试通过函数参数注入严格同形fake，生产main不开放测试替身。缺文件/未知版本/修改身份均拒绝，不以旧budget bool替代。

该对象精确字段：schema_version=`btc5m-live-activation/1`、authorization_ref、risk_window_id、operations_mode、account_identity、not_before、deadline_at、candidate_digest、storage_binding、gas_policy、takeover_ref。其余字段递归拒绝；ID/时间/地址沿SPEC；takeover_ref是同受控公开ID，非消息地址/自由联系人。storage_binding精确为 deployment_id、database、collection、credential_env、endpoint_id；gas_policy精确为 payer_address、minimum_balance_atoms、maximum_consumption_atoms。两预算均合法BNB atoms且>0，payer限原ChainRead实际读取的account_identity.signer_address（固定Predict Account的owner/Gas支付者），不得用持有USDT的trading_address替代；其他支付者当前GAS_UNAVAILABLE，不扩RPC路径。未批准输入不填伪值。

候选部署提案：database=`tradingagents`，collection=`07_trading_btc5m_live_guard`，credential_env=`YQUANT_BTC5M_GUARD_MONGO_URI`；这是待批准的新独立集合绑定，不声称存在，不访问portfolio/UD/task集合。deployment_id为受控ID；endpoint_id为严格对象{scheme,hosts,replica_set,tls}，scheme固定mongodb（本轮不支持SRV动态改目标），hosts为已批准的规范host:port有序数组，replica_set为已批准名称或显式null，tls为明确bool。URI解析仅在内存提取这四项与绑定精确比较，禁止隐藏多主机/替换URI query中的库或TLS/replicaSet覆盖，未知连接选项拒绝；pymongo固定主机/primary及上述读写策略。未来主控填定并核同物理部署，当前代码无默认实际连接。正式激活冻结一个绑定及其candidate_digest；CLI、run/window、环境替换库名或集合名不能覆盖。URI只从该单一已批准env键读取，不全量load_dotenv、不从URI推断另一个库、不把URI/摘要传child或写证据。URI变化即不能自证仍在同一Mongo部署，须生产Gate核验而非“可连接即通过”。同UID/管理员可改代码、绑定或删库是明确可信操作员边界，不宣称抵御恶意绕过。

固定顺序：公共配置/参数/候选身份/批准绑定语法 → 账户OS锁 → Mongo单次ARMED创建及耐久读回 → 新证据exclusive创建和fsync → 原API来源/keyring一次读取 → 原单child → 原官方完整startup账户/权限/预算核对 → READY。失败不fallback、不自动换run/库/集合/环境/签名器。只枚举环境键存在性的检查可提前；`_api_source`及`_read_owned`实际读交易秘密必须后移至屏障通过。Mongo自身凭据按上述单源仅在获批存储阶段读取，fake两类真实秘密读取计数均0。

`live-context.json`精确为schema_version=`btc5m-live-context/1`、run_id、risk_window_id、authorization_ref、operations_mode、account_identity、started_at、deadline_at、candidate_digest、asset_units、gas_policy、recovery_policy、cash_recovery_policy；不含storage URI、数据库凭据、私钥、JWT、签名字节。父文件exclusive-create/fsync、目录fsync并严格读回后传给child；child核对原argv/固定常量，管道无有效监督时拒绝。文件本身不授予资金动作，实际许可仍由外部执行和风控确认。

## 4. 发送链、耐久ACK与原子边界

### 4.1 新类型接缝及所有权

| 拟新增类型 / 落点 | 精确职责 |
|---|---|
| config/controlled_live.rs::ControlledLiveOptions | typed模式/公开关联/期限/Gas；从原受控入口解析，无Default live |
| runtime/phase1_control.rs | 提取paper.rs现有with_phase1/is_phase1/phase1_clock/phase1_entries_stopped四方法；unsigned仍读原PaperCash.phase1；live读LiveState.controlled.phase1，复用Phase1Run类型 |
| runtime/live_control.rs::ControlledLiveState | 原State.live内唯一运行元数据：phase1、pending candidate、attempt关联、traded原官方身份、latch/stop/READY状态、输出seq；不存第二B/K/R现金表 |
| runtime/live_control.rs::LiveCandidateGuard | 持有Broker共享state/原candidate/clock及监督确认句柄；不拥有可独立下单的client或签名材料 |
| service/venue.rs::ControlledSendGuard | 对象安全窄trait：准备阶段核对事实、等待关键order耐久确认、最后同步许可；默认不支持，不能忽略hook而调用普通place |
| service/venue.rs::SignedExecutionBound | account/market/token/route/fee、gross request、maker/taker原子约束、max_cash/min_net、expiration、hash；无signature/salt/raw请求 |
| service/predict_fun/controlled.rs | 原适配器guarded薄接线、signed bound证明与同一单次写transport；不含模型/资金主账 |
| service/predict_fun/account/controlled.rs | AccountGate::with_prepared_attempt：只允许本单Prepared占位，锁内检查其他block；不清原gate原因 |
| runtime/live_events.rs | 从真实State/ExecutionSnapshot/实际AppliedExecution构造typed事件，拥有有界序号/编码/原stdout出口；委托子types校验，不再内嵌wire定义或测试；无余额应用逻辑 |
| runtime/live_events/types.rs | 私有子模块：SPEC严格wire结构/枚举、键表、标量及递归校验和序列化；只声明数据，不读Broker/venue、不生成delta/seq、不做I/O；父模块保持原导入门面 |
| runtime/live_events/tests.rs | cfg(test)私有子模块：原8例全部同义迁移、严格schema及原子facts/delta投影回归；生产路径与跨消费者测试仍见§11.1 |
| runtime/live_accounting.rs | 原LiveState的原子风险/估值/官方claim投影及loss更新；不以f64 holdings反推原子金额 |
| runtime/live_control/channel.rs | 同stdin的新版小型帧/ACK等待与EOF监视；不建服务/新行情轮询/新心跳机制 |

新增OrderVenue方法 `controlled_reservation_atoms(planned)` 和 `place_controlled_tracked(planned, handle, guard)` 均默认EXECUTION_NOT_ENABLED；前者仅在已核新域BUY市场/份额费metadata下求预占，后者由PredictFunTrader调用与place_tracked共用的原准备/签名/POST主体，仅显式新域带Some(guard)。普通tracked分支None保持原行为。BoundOrder/AttemptHandle是原订单关联，不把candidate或模型塞进全交易所API DTO。

新域事件和执行共用原Broker的单一异步operation lane（tokio::sync::Mutex，仅串行已有run操作，不是另一个Broker/账本/worker）：take_live_candidate、sync/seed/observe/settle/final及其实际producer依次进入，锁外网络await可持lane但不可持State锁。同步EVALUATE使用try_lock，忙则拒绝并停新增，不能等待时仍写另一seq；其后live提交重新核pending candidate。控制watcher仅改State sticky flags、notify，不直接发事件、不抢lane。每一lane操作在原State锁分配序号/构造不可变快照，释放State后按序输出；未完成flush不让下一producer插队。FINAL_SEND已持lane，仅取State/handle/gate，不再获取输出锁。这样不需通用outbox/无限队列，也不把Broker锁跨await；并发预占者必须经同lane及State双重约束。

### 4.2 唯一顺序

1. 原core EVALUATE → Broker记录决策。Broker同State锁核身份、revision、core PRE_SUBMIT、新时钟、停止/loss/账户/原子预算；建立原AttemptHandle和原R0/tombstone。无context裸BUY在所有新phase1入口先拒绝，不能从普通take绕过。
2. 锁外执行原适配器的账户、最终book、权限、签名、JWT、ERC1271等待。每一等待后先检查sticky stop；检测停止即退出后续准备，但已存在hash/事实仍保留。最终book/fee/route必须与冻结候选一致（按原镜像/精度正规化后逐字段、不是容差吞差异）；变化则INPUT_CHANGED终结旧candidate，0POST。更好价也不能暗换旧candidate输入。2026-11-21轻量纠错：此“一致”指最终盘口完整且支持冻结决策——非空、不越过候选限价、深度覆盖冻结股数；越限或深度不足为候选级拒绝（释放本候选、NOT_SUBMITTED证据、不终结窗口），身份/hash/ACK/bound/账户/风控不一致仍硬终止，缺一侧盘口为READ_UNAVAILABLE；不改动本条其他语义。
3. 由已构造order和部署生成SignedExecutionBound；先在原handle保存hash/Prepared，不泄露签名字节。序列化完整 `order` 事件，经stdout发给原supervisor。此时可能阻塞，绝不算FINAL_SEND已经通过。
4. supervisor按§7严格校验该行及前缀，首次追加events.jsonl → flush → fsync文件 → 同目标readback精确本行 → 才写ACK。新started/public-config/live-context及目录必须已耐久；不能用flush或文档里的durability=true冒fsync。ACK丢失/超时/错关联不发送、不重新签名；屏障仍ARMED。
5. 所有await/关键order ACK后，用原client准备完整HTTP请求/单次future；其中JWT已取得、body序列化完成，第一次可能交给transport前再获取最新CheckTime，调用原candidate.recheck（同模型/常量）并重查全部门禁，生成FINAL_SEND快照。不能把旧checked_at或ACK时钟当最终时钟。
6. 最后同锁许可与初次transport poll是一个不可分离的本地线性化区间，细节如下；退出区间后才await网络完成。只有一次初始POST，不401重发、不新salt补单、不重广播同hash。
7. 原snapshot/apply_snapshot与sync_predict消费同hash全部真实事实，晚到/越期限/partial/负EV照记；只把实际正net_inventory增量反馈core entered。已知gross但net不全，账户闭锁和round tombstone仍阻止重下。

关键order的Prepared持久证据在发送前完成；FINAL_SEND本身不能在最终检查与transport之间做阻塞写入。因此其typed快照和下一状态事件在首次poll后按序输出；若失败，资金事实不回滚，audit INCOMPLETE，冷启动仍拒绝。磁盘上Prepared+无后续不能证明未发送：人工按同hash/全窗口核对。不是对每个网络字节做跨进程事务。

### 4.3 stop/EOF与第一次发送许可原子关系

原paper watcher逐字节D/EOF不改；新live仅装一个新版watcher，仍独占原stdin，不开第二读者。生产继承stdin必须验证为pipe且父端有效；watcher先把Readiness结果交Broker，READY前不发送。

新版控制帧仅两种：原单字节 `D`（deadline）；或ASCII `A <seq> <signed_hash>\n`。seq为规范正整数、hash先0x+64hex校验，完整帧≤160 bytes，最多一个待ACK；ACK必须对应本run当前唯一等待的已持久order.seq/hash。无等待/重复/倒序/未来/坏帧/partial EOF → CONTROL_CHANNEL；EOF/读错 → PARENT_LOST。父不可传任意命令、reset、金额或签名。supervisor单线程先判停止/deadline再发ACK，stop关闭stdin，不再发ACK。

watcher发现EOF/stop立即获取原State锁置sticky stop、清尚未消费的ACK许可并notify；它不依赖下个tick、不调用网络。不靠MAX_FAILED_TICKS=3给新增宽限。监督者活着但暂停/远程不可达，下一单必须重新获同hash耐久ACK，无ACK不准发；不声称检测一个保持打开却暂停的父进程的精确失联瞬间，不新造心跳阈值。

<a id="ordinary-order"></a>最终send使用 `poll_fn`/等价Future包装：第一个poll持State → AttemptHandle → AccountGate固定锁序；核新CheckTime/停止/loss/上下文/账户检查epoch/ACK/signed bound。仅未来普通两模式按 [SPEC 普通末检](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#ordinary-checks)分步，R28/S4 等仍依原约。一次性许可授予、消费、实际首 poll 各自独验；消费不能替代所有等待结束后门内的首发复验。依本步新时钟核窗、账户实读、行情及源龄、轮次和同次经济重算、原单到期；用当前所需全部原 mid 接收双钟及原价完成最终同步完整估值，不重打戳、不借旧投影；等锁失鲜拒。不得重入已持 handle。将原handle/账户门禁标记MayHaveSubmitted，随后在同一poll且无其他await/日志/fsync/锁等待步骤时首次poll原HTTP发送future。该poll必须非阻塞；不是持锁await网络。后续poll不重查并重新发送，只推进同一future；所有准备可能挂起的工作必须在之前完成。guard与writer提前确保事件容量和序号，不因FINAL_SEND输出申请额外锁/IO。

stop先取得State锁则本单0次transport poll/0POST；先取得锁不是交付，实际首次 poll 才按可能在途保护，随后EOF不能把它改成NotSubmitted，必须同hash继续有界读或交接。对方进程死亡至本机EOF被观察之间不是本方案可消除的物理时间差；本机 stop 排序不替代逐项正证，普通末检另判突亡与独立断管。各自通过后只容本步残余，时间项只限非主动系统抢占；已知失效立即停增、废未用许可，主动撤回、硬停、触线、预算等先胜仍拒。测试必须把第一次poll Pending、立即错误或无法证未发也算可能提交，不能等HTTP201才立tombstone。不能让final check放在authed_write外，而其内部再次token().await后直接发送。

AccountGate新helper在已有accounts锁内检查budget、mismatch、reconciliation、failed_reads，unconfirmed集合必须恰仅本attempt且其原状态字符串为PREPARED（与handle的AttemptPhase::Prepared同检）；任何别单/MAY_HAVE_SUBMITTED均拒绝。随后同区间将原gate本项更新为MAY_HAVE_SUBMITTED，不调用会再次锁gate的mark_submitted。所有新锁按State→handle→gate，watcher只锁State；不跨await持锁，不引入gate→State反向回调。

ACK等待使用原15秒请求上界与本run deadline的较小值；用原含暂停clock检查，超时AUDIT_UNAVAILABLE停新增。等待不延长5秒span/10秒age/30秒入场界；ACK回来仍需最终重验。错误不能从准备future Drop自动释放；只有明确Prepared+NotSubmitted未交transport的返回才沿原release_not_submitted一次释放。

### 4.4 已签边界、费用与正路径

只新增07-007 BUY MARKET域的边界证明；普通reservation_atoms/cash_with_fee保留。沿原market_amounts与order构造，不增加slippage/isMinAmountOut参数、不把MARKET改成maker/FOK策略。若SDK/API设置将来变化，当前guard不能凭名字认定保证。

- `S=10^18`，Q=order.takerAmount，A=order.makerAmount，b=order.feeRateBps。要求Q精确对应候选下取整gross原子量，signed side=BUY、market/token/account/route及b与候选/实际部署一致；不能因5位有效数字截量而偷偷缩单。A/Q用U512交叉乘法证明不超过candidate.limit。构造时quantity或route变动直接INPUT_CHANGED。
- 官方BUY费从收到份额扣，已签b是费率上界；原子量保守下界 `N_min=Q−floor(Q*b/10000)`，因为min(p,1−p)/p≤1且链费向下舍入。这是最坏执行约束，不是把actual fee改成模型费；真实实际fee/net仍仅来自原snapshot。支持的签名b须满足已读官方合约cap≤1000；core原模型允许域不改，不能证明venue签名域则SIGNED_BOUND_UNPROVEN。
- 对这一已证明BUY份额费域，`max_cash=A`、`min_net_shares=N_min>0`。新 `controlled_reservation_atoms`只在guarded BUY返回候选limit下的向上取整最坏cash（最终A不得超过它）；不沿用普通路径可能额外现金费的保守cash_with_fee，否则每笔接近1的合法净份额单都会被多预占拦截（单笔上限 `MAX_ORDER_USDT=1`，见 §5.2 与 `live_accounting.rs:34`）。fills::check_signed_bound在Some(guard)时必须调用这一已证明域的精确A≤R0检查，而不是仍无条件走原cash_with_fee；None保持原完整检查不变。未证明BUY费方向/部署则0签名/POST，而非假设fee=0。
- 原phase1模型仍按07-005算净EV/edge。FINAL_SEND除原recheck外，以实际已签约束保守检查 `N_min*fair−A ≥ 0.03*Q`（统一单位后原core经济比较，金额边界原子量零容差），不通过不发送；不能以平均VWAP通过替代最坏已签价的净EV。不同费率/最坏边界拒绝属于执行约束，不修改同core EVALUATE公式。
- 全单最小N_min不是任何partial保证全额到账；partial按实际gross和费用核算。cap/claim/gross不可拿N_min替代。unexpected collateral fee先按事实入账并保留超预占风险/停手，不能剪实际fee以维护上述假设。

离线正例须含非零bps、合法原构造signed ratio、1/1/10（单笔/市场/总额；下单下界门槛 0.5，`live_accounting.rs:30`）内的实际发送，不能只用fee0、全部拒绝或替换PredictFunTrader证明能力；允许最坏约束比模型初选更严格，但不能把所有合法输入都封死。

已用Fraction独立复算的边界算术向量（不是实际成交/原core输出）：Q=5股份、A=2 USDT、b=200、假设fair=0.5时，N_min=4.9股份，最坏净EV=0.45 USDT，edge=0.09 USDT/gross share，单笔恰2；两个不同市场累计成本4≤10。（2026-11-22 口径注：该向量描述的“单笔恰2 USDT”是 1u 口径落地前的历史算术检验事实，原文保留；现行契约下该 2 USDT 单已被 `Blocked::OrderCap` 拒绝——单笔上限 1、市场上限 1（§5.2、`taker.rs:429–436`），向量仅用于费用下界的算术核对，不再代表可发送尺寸。）另核36个quantity/price/rate原子向量的费用下界及−20阈值±1atom。Implement原生正路径仍必须由真实core算其fair/方向，不把这个假设fair硬塞生产core或伪造回执。

## 5. 实际原子量、预算、估值与窗口

### 5.1 原账本扩展，不用Python账本替代

原LiveState.net_cash/net_inventory、applied_q/cash/fees、reservations/watermarks继续唯一原子实绩。controlled元数据只记attempt↔candidate/market、官方结果/mark有效性、stop/latch/seq与时间关联。B/K/R/V均从这一State和其官方归属记录投影；不在Mongo、Python、另一个Broker重复存可交易余额。旧Holding的f64仍作既有显示/兼容视图，新域预算/损失判断不得从该f64乘1e18反求。

apply_snapshot在原State锁内先完整验证再commit。其现有Delta只有四gross/fee字段且default不能区分“未应用”与0；新增内部 `AppliedExecution`结果含原Delta、net_cash_delta:Option<U256>、net_inventory_delta:Option<U256>、applied:bool、duplicate:bool、accounting_complete:bool。原公开Delta及apply_cumulative/其他消费者契约不改：新增受控包装/结果出口，同一原commit产生，不能在Python再算成交易应用。完整commit给六个实际差额；未完整未应用为null；旧/重复快照确认无新增为六个0。原generation/coverage保留，不以其新gross倒推已知field覆盖。

同一LiveState为新域增加 `observed_risk_floor: HashMap<attempt_id,U256>`：在任何snapshot应用前，仅在身份匹配后以已知gross_cash+collateral_fee、net_cash的较大值单调上调保守现金风险下界；未知不覆盖旧值。包括overfill/费用修订等导致原apply拒绝的事实，也必须保留原snapshot的typed审计投影并使status=CONFLICT/全账户停新增，P至少=max(R0,observed_risk_floor)−已应用cash，绝不因拒绝commit而把已经观测的更高风险丢掉。它是原预占的风险下界，不是另一份已成交余额；无法正常入账的现金/NAV派生null，不用裁剪成request或伪造delta。新域原子预算不使用原protected_risk的较低旧值遮盖该下界。

startup新域要求无open_orders、无未解释/继承持仓、无foreign风险且观察到的 collateral atoms 与本 run C0（`params.budget`）加已核验 claim atoms 逐 atoms 相等（`live.rs` 的 `seed_predict` 中 `cash_matches_budget_and_claims(budget, collateral, claim_cash)` 不等即 bail `CASH_BUDGET_MISMATCH`，早于任何下单；行号仅辅助，当前约 live.rs:782–788；`btc5m_launch.py` preflight 同义）；原seed_predict其他模式仍按原语义。budget bool仅确认原98分配，不创造真实余额。完整baseline和每次runtime账户检查保存checked_at/elapsed及状态epoch于同State；最终check要求该次准备的完整对账仍对应同版本，≤10秒receipt-bound且无待核风险/失败标志。它是原phase1时效尺度复用，不声称RPC余额实时；每次准备必须真实读全，不靠旧gate success永续放行。

### 5.2 可计算口径

R2 现行停止链：`live_control::refresh_live_risk` 从原 `risk_exposure` 读取已存在 cost+reserved，达到 `10*S`（含等号）用既有 `stop_with_detail("MANUAL_STOP", "TOTAL_CAP", true, ...)` 停止；原 `wait_controlled_stop` 轮询时同步刷新既存 live 敞口（不重新分类在飞 incomplete 事实），再由原 drive 执行有界 cleanup/final 并返回。该 paper.rs 窄 wiring 在无 live.controlled 时为 no-op，不改 paper 决策/交易语义。拟新增 `w` 尚未产生时不计入现存敞口，单纯 K+P+w 超限仅拒候选。首个 stop/20u loss latch 不被覆盖，不重启、不造平仓，未解订单/预占/净持仓与接管信息仍保留。

R2 账户归零：`account::settled_to_zero` 在原 `MarketData::market`/settlement 判定前后比对读取前历史 known 的完整 Yes/No token 对、目标 token 明确归属及侧别；`PredictFunClient::market` 在更新已知缓存前拒绝同 id 替换/互换/不完整 outcome 对，避免第二次读取误接纳。沿原 settle_from_facts + settlement_payout，仅 RESOLVED/CLOSED、非 contested 且 payout=0 可解释；tie/正兑付/缺元数据/矛盾/pending/额外仓位/数量不符仍 fail-closed，不新增请求/客户端/事件/错误分类。

S按started.asset_units校验，当前collateral/share/gas均18（原ChainRead显式验证USDT18、原股份/BNB部署常量）；不猜decimals。USDT金额U256、PNL用有符号整数（checked运算，拒overflow/−0）；中间乘除U512。BNB独列，不与USDT相加。

| 值 | 同State原子投影 / 准入约束 |
|---|---|
| C0 | 本 run 配置冻结的分配预算，非整个账户余额；无该字段的 legacy 记录为 98*S（`live_accounting.rs:32 BUDGET_C0_USDT`，`budget_c0_atoms()` 在 :52–54） |
| B | C0−窗口实际BUY net_cash累计＋已核同目标现金回收；本轮MANUAL_PAUSE不在进程中执行资金回收，因此正常交易路径不增加赎回收入 |
| K | 本窗口已应用且尚未经济释放/回收的实际net现金成本，按attempt/token/market归属；正claim仍保留成本 |
| P | 原reservations的保守未闭合现金余量；已应用c后该单余量=max(R0,已知更高风险)−c，FINAL且核算完整才释放未成交部分；未知保留原值 |
| 每单/市场/总额 | 0.5*S≤w≤1*S（下界 `MIN_ORDER_ATOMS`、上界 `MAX_ORDER_USDT`）；K_m+P_m+w≤1*S；K+P+w≤10*S；精确等号允许，禁止EPS/自动升额/缩单 |
| available | min(B−P，完整官方可支用USDT−未闭合预占)，下界不足/未知不交易；外部流不能增C0 |
| V | 有效净股份按原mid估值＋官方正claim；一个token只能在shares或claim中取一次，不双算 |
| U / R | U=V−K；R为已经经济实现的净收益。官方零兑付可经济移除成本K并实现−basis，实际链残余股份另列，不造cash回款 |
| 恒等式 | 完整无外部流：B=C0+R−K；NAV=B+V；net_pnl=R+U=NAV−C0（C0 取本 run 冻结值，legacy 示例 98*S）；显示累计fee不再扣一次 |
| loss | net_pnl≤−20*S含等号即永久latch；未知mark/net/fees则先DATA_UNAVAILABLE停新增，不能以0/成本/旧mark补绿 |

mark只沿原observe/mid_of及合法性，缺book/失败先invalidate新域mark；每次观察/成交/费用/官方结果后同锁投影并更新latch，且FINAL_SEND再检查。将合法f64 mark转值时用其确定的有理表示（按IEEE754位分解）计算floor(net_atoms*mark)，全程checked/U512；不能先以f64乘巨额atoms造成阈值误判。该数注明VALUATION非cash，不修改paper mark或模型。原始amount事实仍原子量，模型float容差不传递到预算/loss。

新域没有自动SELL/merge/redeem/提款。正claim→WAIT_CASH，B不加claim，K不减，V可用官方值；收到人工资金回收事实也不返回READY，除非该事实是账户读回证明、且与已确认官方结果逐atoms精确相等的claim。本轮不把手工SDK后的账户差额自动当本run收入，若观察到不属窗口的变化先RECONCILIATION_REQUIRED。未来受权人工报告可用同目标份额/现金读回证明回收，不能回写旧窗口事件或清latch。

Gas策略沿原ChainRead的signer_address原生BNB余额读回；trading_address仅为USDT持仓及账户互斥作用域，不是本支持路径的Gas付款者。不增加任意payer RPC。记录初始G0与每次完整G：G低于minimum或G0−G大于等于maximum即GAS_BUDGET停新增；余额不明/上升或不解释的变化GAS_UNAVAILABLE/RECONCILIATION_REQUIRED，不猜充值。这个保守额度控制是消费余额的运行门禁，不是逐tx费用归属；gas_paid_atoms仍null/NOT_MEASURED直到原消费者可证同payer/tx费用。签名/POST/取消API不消耗链Gas不等于整个窗口Gas0，BNB上限必须未来另批。20 USDT只是停止新增阈值，不保证最大损失/全币种成本≤20。

## 6. 单实例、Mongo屏障、崩溃与人工接管

### 6.1 锁与拒绝屏障

OS锁固定 `ROOT/data/runtime/btc5m-live/locks/predict_fun-56-<固定trading_address小写>-predict-account.lock`。原launcher标准库fcntl.flock(LOCK_EX|LOCK_NB)，生产无路径覆盖；跨run/window/两种值守模式共用，unsigned不触碰。只新建需要的目录/常规锁文件（新建mode0700/0600），不chmod既有资源；拒目录/文件symlink、非本UID、非regular、多硬链接。文件不以退出unlink，以免inode换锁。锁FD父持有到child确证退出/交接，不把锁文件存在当锁有效。

仅父持FD也不足以覆盖父死子活；Mongo屏障保证另一合作启动仍拒绝。后续若父无法确证child退出，不声明锁可解除的安全资金状态；无论OS最终释放，ARMED不变。所有受控新signed必须同scope屏障；旧signed入口以后真实授权也不得与此账户并行，运行占用只保证合作入口，非受控SDK/其他主机需要账户独占声明，不冒称全交易所互斥。

Mongo `_id = predict_fun:56:<固定trading_address小写>:predict-account`，不含run/window/host/operations/signer。先严格地址格式再规范身份比较；host仅scope初始归属，来自os.uname受控短标识，不影响唯一键。屏障恰为SPEC §4.bis字段：_id、schema_version=`btc5m-live-guard/1`、scope={account_identity全部字段,host}、risk_window_id、run_id、state=ARMED、armed_at、authorization_ref、candidate_digest。无余额/订单恢复字段、CLEAN、TTL、owner续租或自动删除。

原launcher同进程lazy import项目已有pymongo（ROOT/.venv/bin/python），不import MongoWriter/LocalMongoAdapter。集合必须已由未来批准部署物化；启动仅list/name/schema绑定只读核对，不create_collection/create_index，不依赖insert隐式建生产集合。以Mongo内建_id唯一性做一次insert_one，WriteConcern(w='majority',j=True)，自动可重试写显式retryWrites=False；primary + ReadConcern('majority')同目标find_one精确核scope/版本/全部原始内容。禁止先find再upsert、超时重insert、找副本旧数据凑通过；读回成功也不能把超时不明确的write重新算成功启动。

durability是实际ACK和读回行为，不是文档字段。driver/绑定/集合/所需存储保证缺失均RECOVERY_GUARD_UNAVAILABLE，duplicate-key或已有/坏版本屏障为RECONCILIATION_REQUIRED，0交易secret/child/POST。现有Mongo若不能majority+j则阻断激活，不修改部署、不加driver/SQLite或新服务。驱动重连/读写socket及serverSelection总上界复用原启动/请求15秒且受本run剩余deadline约束；一次业务尝试，无应用层重试。存储凭据仅父进程内存，不传给child。

### 6.2 崩溃事实矩阵

| 崩溃/失败位置 | 此时允许的真实结论 | 后续新启动 |
|---|---|---|
| 取锁前/抢锁失败 | ALREADY_RUNNING，未取交易秘密/未启child | 当前进程不重试 |
| Mongo写前 | 无屏障成功证据，无child | 人工判断后另次明确启动，不自动loop |
| insert发出但ACK/读回不明 | 可能ARMED，不能说绝未写 | 全拒绝；不得换绑定规避 |
| ARMED后、秘密/child前 | 没有资金发送，屏障仍在 | COLD_START_REFUSE；即使ended显示零单也不自动清 |
| reservation/签名后、order未耐久/无ACK | 明确未交transport才可释放本笔；hash若已知保留 | 屏障继续拒绝，保留证据缺口 |
| order耐久/ACK后、FINAL_SEND前 | Prepared不证明未来未发；本进程明确guard拒绝才NotSubmitted | 同hash人工核，不靠缺POST日志判断 |
| 首次transport poll/响应前 | MayHaveSubmitted/Unknown，R0和hash保留 | 新run/window/日期也全拒绝 |
| snapshot应用后、事件/ended前 | 真实账务已发生，审计可能不完整 | 不补final，不重建98或重放事件下单 |
| 正常final和child退出后 | 分别报告订单/现金/审计完整性，不自动解除ARMED | 仍拒冷启动，无reset/resume命令 |

### 6.3 有界停手、故障和接管

STARTING→READY；READY→STOP_NEW_RISK或WAIT_CASH；STOP_NEW_RISK仅→HANDOFF/ENDED且不回READY；WAIT_CASH 在 claim 与已确认官方结果逐atoms精确相等时可清回 READY，其余仅→HANDOFF/ENDED；wire 上的 payout `CASH_CONFIRMED` 是该撤销事实，reader 同步解除同一 stopped，其它原因的停止不因它解除；停窗原因首因胜出，`CASH_CONFIRMED` 只撤销由 `CASH_PENDING` 造成的停（后续 payout `CASH_PENDING` 不覆盖已存在的其它停止原因）。loss_latched只升真，同risk_window永真。原control_changed通知复用，运行内下一次可能POST前即执行关闭许可，不等完整网络tick；不取消已可能发单的future来伪造未发。sync_predict仍同hash有界查询/消费晚到事实；缺hash则人工完整历史核对，不“查不到=零”。

keyring缺失/locked/Prompt在child前拒绝，不Unlock/重读秘密loop/file fallback。keyring启动取出的密钥仍沿原child内存路径；后台锁上keyring并不能撤销已加载私钥，本设计不声称这种能力。运行中原签名/账户/认证失败立刻停新增；不为“检查keyring健康”反复读取私钥。其他非暂态输入/费用/账户故障也sticky停手，旧AccountGate某次读成功不自动解本run停止。

保留原正常cleanup30秒、只读settlement尾查上界600秒；signal/EOF/控制故障不另给新600秒额度。新域finish只调用原被允许的cancel/query，取消API未获该次真实许可则不执行而交接；取消成功/removed/noop/rejected/lock都不证明零风险。原rest继续CONTROLLED_REST_UNSUPPORTED；继承open risk在startup拒绝，离线仍须沿原cancel消费者演练竞争，不重写全OMS。超时kill/reap是同一原清理预算，native返回码/信号/forced_cleanup显式保留。

新增stop typed事件固定reason/takeover_required，本地严格写入并耐久则alert_status=LOCAL_RECORDED；写失败不能虚构已记录，exit非健康/ARMED/缺ended共同作为诚实证据。当前fake接收者只能证明本地调用，不能写外部DELIVERED；未来具体告警接收渠道/可达人员/响应责任另授权确认，发送失败仍停新增。本轮不新增网络告警sender、systemd或自动restart。

人工接管沿原账户/同hash/SDK能力，需核全窗口attempt/hash/late fill、部分量及fees/net、open/removing、官方结果/claim/份额及现金/Gas/R/U/latch；hash缺失或关键日志坏则完整官方账户历史查证。新budget flag、余额健康、换run/collection均不是恢复许可。本轮无自动或手动通用reset按钮；屏障轮转/新实验是以后具体授权操作，原文档保留，同窗口loss已触发不得新增。无法解释就继续阻断。

### 6.4 指定已 Final 库存误停的下一窗口交接（2026-11-25 受限增补）

Pascal 明确要求在原固定启动入口补齐 `RECONCILIATION_REQUIRED / INVENTORY_MISMATCH` 的受限恢复，而非手工绕行；这是操作者重新调用原入口时的下一窗口交接，不是原 run 回 READY、自动重启或通用 reset。仅正常退出、完整 canonical 旧审计、无 latch、零 reservation/无 unresolved、唯一本 run 已接受且完整 Final 的正净库存 BUY 可取得新鲜查证资格；其他已发送/未知/未闭合 attempt、其它首停原因一律不借此放行。

旧 public C0 与种子必须一致；种子引用的完整旧 native reconciliation 验 hash，并以旧 started 时点验证其当时的新鲜度，初始完整 reconciliation 与其现金一致。下一 C0 先独立锚定为旧 C0 减本 run 已审计净买入成本，绝不按 fresh 余额拟合。潜在全额亏损达到旧或新配置 loss 门限仍拒绝；旧 run 的损失与 INCOMPLETE 不改写。原签名/hash/venue/market/token/当前完整 generation、费用、applied 净份额和 Final position 必须一致。

原两次 pinned reader 从第一次起都使用新锚；各次必须完整/native0、精确同账户/全部历史、空 open/position、原 Gas 门槛与现金等式通过。同一新 token 必须新增恰一条官方 RESOLVED/CLOSED/LOST/0 的 settled_zero；原完整 claimed_win/settled_zero 多重集不变，两读所有账户事实稳定。少一 atom、positive/draw/unknown、无关 claim 抵消或任一缺口均拒绝。记录旧/新 C0、成本和两次 native 证据 hash，原 audit/种子不改。

通过后仅进入现有 activation 原子发布、全 schema 精确 guard CAS、原 controller 单次交接；无重试、无额外 secret/child 路径，不改 guard/wire schema、签名、策略、额度或同窗 sticky/latch。原 HEALTHY/CASH_PENDING/UNFILLED_ORDER 兼容保留。真实账户/生产轮换与实盘启动仍需具体授权，不由本离线修复代做。

### 6.5 指定“已证明未发送的保守 edge 误停”的下一窗口交接（2026-11-25 受限增补）

Pascal 明确要求在原固定启动入口补齐当时范围内最后一条受限分支：当旧 run 的停机原因**本身就是经济性 edge 不合格**（`EDGE_BELOW_MIN`，发生在发送许可之前），且该 run 已用完整 canonical 证据证明**本窗从未发送过任何订单**时，操作者重新调用原入口应能开新窗，而非落入 `HISTORY_REQUIRES_TAKEOVER`。这仍是操作者重新调用原入口时的下一窗口交接，不是原 run 回 READY、自动重启或通用 reset。[R21](#r21) 是另一独立类别，不降低本节 `UNSENT_EDGE` 的完整审计要求。

**资格判定必须逐项来自本窗自身的完整证据，不得只凭末态摘要：**

- 旧 run 正常退出（launcher/child 退出码、信号、强制清理全部健康）、`audit_complete=true`、无 loss latch、`cash_complete=false`、`takeover_required=true`、`run_status=STOPPED`、`stop_reason=FACT_INCOMPLETE` 且 `stop_detail` 为空、`incomplete_detail` 为空。
- `unresolved` 必须为空、`positions` 必须为空、账务 `reserved=0`、`cost=0`、无待兑付。
- 本窗**每一个** order 事件都必须以 `attempt_phase=CLOSED` 且 `submission=NOT_SUBMITTED` 收尾，其 diagnostic 必须是 `stage=FACTS` + `detail=EDGE_BELOW_MIN`；任一 order 事件出现 `MAY_HAVE_SUBMITTED`/`SUBMITTED`、`UNKNOWN`/`ACCEPTED`/`REJECTED_FINAL`、或任何 venue id，即不得走本分支。
- 本窗不得出现任何 execution 或 payout 事件；候选不得到达 `FINAL_SEND` 阶段——该阶段只存在于已请求发送的订单。

**新 C0 绑定（不得按 fresh 余额拟合）：** 旧 public config 的 C0、旧 `attempt-reserved.json` 种子预算与种子引用的完整旧 native reconciliation（验 hash，并按旧 started 时点验证其当时新鲜度、完整/账户身份一致/空 open/空 position）三者必须一致；初始完整 reconciliation 的现金须与旧 native 一致。下一 C0 **保持旧 C0 不变**（本窗未产生库存与成本），`net_loss_atoms=0`。旧历史 `claimed_win`/`settled_zero` 原样保留，且新窗的 declared history 只能沿用旧种子声明的 hash 列表——**本窗自己那份“已证明未发送”的 signed_hash 不进入 venue 历史**；若它与旧历史碰撞则直接拒绝。

**运行时两次原链新鲜完整读取：** 任何 activation/guard 轮换或 child 之前，原链恰好两次新鲜完整 native 读；两次都必须身份/历史/pagination/open_orders/明确 positions=[]/现金等式通过，且**完整历史 claim/settled_zero 多重集与旧 native 锚精确相等**：允许排列变化，禁止新增、重复、删除、字段改写或等额抵消。本窗未发送，不借此分支解释额外结算记录。两读之间任一字段缺失/null/错类型/±1atom/任一不完整或 drift 均拒绝；现金减 claims 必须精确等于独立锚定的 C0。不新增人工重算 C0 命令、额外 Activation 阶段或独立预检服务。

**G3 受控扩张说明：** `btc5m_launch.py` 因新增上述受限恢复资格、旧现金锚与原双读接线进入 1201–2400 行档位；仍只负责原 CLI 的启动前核验和交接，不承担交易执行、签名、venue 查询实现或通用恢复。增长仅来自本节证明义务；下一次增加新的恢复类别或实质性扩展前，应将纯旧审计/恢复资格按职责提取到受完整身份清单覆盖的模块，保持原 CLI/API 不变。本次由既有独立 Validate 检查职责边界、增量范围及反例，不新增架构阶段。

**旧审计不可改写：** 旧 run/events/ended/config/seed 保持原字节，不改成 COMPLETE；新窗口另写自己的受限恢复证据（`unsent-edge-recovery.json`：旧/新 C0、净损失、未发送 hash 列表、两次 native 证据 hash），沿用单实例/原授权/完整 guard CAS/失败不自动重启。

**其它恢复类别一律不退化：** 原 HEALTHY/CASH_PENDING/UNFILLED_ORDER/FILLED_INVENTORY 兼容保留；上述任一资格项不成立即回到原 `HISTORY_REQUIRES_TAKEOVER`。

## 7. 新live wire、字段投影和真实消费者

### 7.1 分版、typed白名单

wire仅 `btc5m-controlled-live.v1`；framing仍 `BTC5M_EVENT ` + 单行UTF8 JSON + LF，含前缀整行≤64KiB，每数组≤1000，新域不借unsigned72h的1MiB例外。全对象精确required键（nullable必须显式在场）、重复JSON键/NaN/Infinity/bool冒数/非法UTF8/null/enum/未知键/未知版本均在首次write前拒绝；不能递归扫掉坏键后变成合法事件。不得承载raw/detail/error/url/签名字节。序号1起连续，final后0事件。

envelope逐键为schema_version、run_id、risk_window_id、event_seq、event_kind、event_time、market_id、token、accounting、payload，恰与SPEC §4.5对应。accounting恰含cash/available/reserved/cost/realized/unrealized/nav/net_pnl/loss_latched/status/reason/mark_time/pending_claim_value/gas_status/gas_paid_atoms。原子量语法/U256/有符号规则、order-ref等完全按SPEC；market/token/id不拿hash替代，不修复截断异常order_id。

10种payload逐键、六个facts子对象、六个delta子键、positions/unresolved数组只取SPEC §4.5原字段，不新增sidecar自由schema。Rust在 live_events/types.rs 定义具体struct+enum（deny_unknown_fields，合法有限浮点先验），Python独立精确键表；不得用serde_json任意map/Option吞缺键表达strict。decision对象直接同义原DecisionDiagnostic，只有phase在live允许FINAL_SEND，paper PRE_APPLY仍原域。SPEC已有reason两个集合分别处理，不能互混；当前源码REASONS混有BROKER_BLOCKED/RUN_STOPPED不构成扩展§4.9通用reason的许可，原8例保全也不冻结这种不合合同的宽校验。

V1.1 内部模块合同（下列新增类型名为实现目标，不是现存/外部新API）：

- 父 live_events.rs 声明私有 `mod types;` 与 `#[cfg(test)] mod tests;`，文件分别为同名子目录 types.rs/tests.rs，无 mod.rs、第三子文件或新 crate。父显式 `pub use self::types::{...}` 保留原公开导入门面：LIVE_SCHEMA_VERSION、LIVE_EVENT_PREFIX、MAX_EVENT_LINE_BYTES、MAX_EVENT_ARRAY_ITEMS、reason、REASONS、is_known_reason、EventKind、LiveAccounting、LiveRunIdentity、LiveEvent、ENVELOPE_KEYS、ACCOUNTING_KEYS、FACT_KEYS、DELTA_KEYS、payload_keys、is_atoms、is_signed_atoms、is_hash、is_order_ref、is_decimal_id、check_exact_keys；新增 LivePayload 及生产者必需的 payload/fact/delta 类型亦从此门面显式导出。不用 wildcard 生产 re-export；live_control/taker 等仍从 runtime::live_events 导入，不直依赖 types 子路径。
- types.rs 拥有上述常量/键表/数据类型/纯语法helper及 LiveAccounting 的纯序列化，新增 LivePayload 十变体分别包 DecisionPayload、ReservationPayload、OrderPayload、ExecutionPayload、ReconciliationPayload、LossLatchPayload、StopPayload、RecoveryPayload、PayoutPayload、FinalPayload。ExecutionFacts 恰六字段、每个 LiveFact 恰 status/atoms/coverage_gross_atoms/reason；ExecutionDelta 恰六字段；LivePosition/UnresolvedAttempt 精确对应原数组项。类型沿原字段、单位、nullable及枚举，不创造财务模型；event_kind 从 payload 变体唯一映射，不允许独立传错 kind。序列化仍为原 envelope 的 event_kind + payload，并非新增tag/嵌套键。
- LiveEvent.payload 及父 emitter 的生产 envelope/write 接缝使用 LivePayload，不再接任意 Value；具体payload结构成员不含自由 Value/Map。decimal ID/atoms/hash/order-ref/时间/闭合enum由受检类型或同模块校验负责，market_id按SPEC十进制ID表示，不能把当前u64 JSON number误冻成新schema。required-nullable必须检查键存在后再解析可空值，不能靠Option默认补缺；重复键在原始JSON解码时拒绝，不能先转Value丢重复键再声称已验。Value/Map只可用于最终编码视图、严格原始输入验证和负例，不作生产payload中转契约。
- 原 LiveEventEmitter 留在父文件；`LiveEventEmitter::validate(&Value)`保留为同一严格校验门面，委托 types 中仅 `pub(super)` 的 validate_envelope；保留原8例实际断言用到的稳定本地错误token（见§11.1），公开reason仍按SPEC映射。types内部check_payload/check_fact/check_positions/check_unresolved/check_hash_array及标量校验默认私有；仅父确需调用的入口收窄至pub(super)，不得为迁测试将生产私有状态升pub(crate)/pub或增测试getter。
- 父保留 quantity_class/closure_kind/submission_kind/phase_kind 以及原事实/应用结果投影责任。snapshot→ExecutionFacts、同次AppliedExecution→ExecutionDelta和core→DecisionPayload在父完成；原facts_json/delta_json/decision_json如保留兼容入口，只序列化同一typed投影，不留第二套推算。types不import State/LiveState/AppliedExecution/ExecutionSnapshot、不读余额或应用快照；live_accounting继续原子账务/估值，不接收wire定义以腾行。
- imports跟职责移动：types仅用serde/chrono/U256/SignedAtoms及同义core诊断数据（需要解码时用同字段受检表示，不修改core）；父保留原venue/snapshot/AppliedExecution、输出/并发依赖。tests用 `use super::*;`，并显式按需引入 serde_json::{json, Value}、chrono::Utc、alloy_primitives::U256、live_accounting::SignedAtoms；测试是父的子模块，可访问父私有emitter状态，原公开helper通过父re-export可见，不越级访问types私有实现。不得顺手执行历史被拒的import/mut清理。

| wire键/字段组 | 唯一原source / 转换 |
|---|---|
| run/window/time/seq/kind/market/token | ControlledRun/LiveOptions、同State单调seq、原ObservationClock及本事件关联；不以写盘时间充official observed_at |
| decision.payload.decision | 原core EVALUATE / candidate.recheck PRE_SUBMIT/FINAL_SEND；完整clock/两侧诊断及原输入，不从执行量反造fair |
| reservation.candidate_id/attempt_id/action/worst_cash_atoms/remaining_atoms/reason | 同State候选关联、原AttemptRecord.local_attempt_id/r0、原LiveState.reservations前后值；RELEASE不等于释放全部成本 |
| order.candidate_id/attempt_id | 原候选↔attempt不可变关联 |
| order.signed_hash/venue_order_id/attempt_phase/submission | 原AttemptHandle.identity及phase/submission；初始hash可null，已签非null；order_id首次获得后固定 |
| order.request_gross_atoms/max_cash_atoms/min_net_shares_atoms/expires_at | 实际SignedExecutionBound；Prepared未签阶段min可null，首次可能POST前必须>0且耐久 |
| order.removal_locked_until | 本轮接住ApiCreatedOrder官方可空RFC3339字段，并按signed hash保存只读metadata；缺失保留null，null本身不作已过锁证明；不猜ApiOrderData字段或固定delay |
| execution.attempt_id/signed_hash/venue_order_id/generation/observed_at/pages_complete | ExecutionSnapshot.identity/generation/observed_at/pages_complete，先与handle核对 |
| execution.quantity_class/gross_q_atoms/accounting_gross_q_atoms | Quantity Unknown→UNKNOWN/null，Known严格Zero/Partial/Full；snapshot.accounting_gross_q单独覆盖 |
| execution.closure/final_gross_q_atoms | Closure Open/Removing/Unproven/Final枚举映射，只有Final取其final_gross_q；evidence自由串不输出 |
| facts.gross_cash/collateral_fee/share_fee/net_cash/net_inventory | Accounting同名Field<U256>；Known→KNOWN/atoms，Unknown→UNKNOWN/null，coverage=snapshot.accounting_gross_q；Unknown原字符串只映固定reason |
| facts.vwap | Accounting.vwap，以USDT/share固定点1e18；确认零成交→NOT_APPLICABLE/null，coverage=0；其他缺值UNKNOWN，不拿limit填VWAP |
| execution.delta六键 | §5原同锁AppliedExecution的gross_q/gross_cash/collateral_fee/share_fee/net_cash/net_inventory实际应用差额；未应用null、确知重复0 |
| execution.tx_hash/settlement_status/settlement_checked_at | snapshot.tx_hash仅身份；存在不升级CHAIN_SETTLED。取下述同hash/同generation元数据的原chain.settled实际结果和检查时间，否则UNVERIFIED或MATCHED；无新RPC权限 |
| reconciliation.scope/checked_at/complete/collateral_atoms/gas_balance_atoms | 原startup/runtime/handoff AccountSnapshot及完整分页/身份核验，保存真实检查时点 |
| reconciliation.positions/open_hashes/foreign_risk | 与窗口token/attempt关联的最小原子facts；陌生账户事实仅foreign_risk=true，不导出完整隐私表；缺页不complete |
| loss_latch.latched/trigger_net_pnl_atoms/reason | 原同State sticky latch及首次触发真实net_pnl；latched只能true，未知损益不伪触阈值 |
| stop.stop_new_risk/reason/takeover_required/alert_status | 原运行stop状态及实际本地写/未来获准投递结果；stop_new_risk只能true |
| recovery.policy/state/reason | 已确认Mongo ARMED及后续只读HANDOFF/RECONCILIATION_REQUIRED；不带重建余额 |
| payout.status/payout_yes/position_net_atoms/claim_value_atoms | 原官方同market固定身份结果及原净库存，DRAW=0.5；未confirmed不算claim |
| payout.cash_received_atoms/tx_hash/observed_at/reason | 原SDK/同目标人工消费者的实际读回；本轮运行正claim无自动回收，cash=null；tx!=cash确认 |
| final.run_status/stop_reason/execution_complete/cash_complete/audit_complete/takeover_required/unresolved/positions | 原State/attempt实际闭合、原事件输出状态；未决数组逐单保留hash/closure/remaining，非计划满额；待兑付cash_complete=false |
| accounting全部金额/status/reason/mark_time/latch/claim/gas | §5从唯一原子State投影；任一未知相关派生null及INCOMPLETE/固定reason，已有K/P不丢；GAS未测为null |

snapshot quantity UNKNOWN可能使原advance_watermark拒绝，仍须发同身份UNKNOWN事实、保留原风险，停新增；不将它当成功apply。new snapshot部分字段Known但coverage不足不因schema合法变COMPLETE。conflict事件可披露原事实与CONFLICT，但不能先commit破坏旧水位。

原DTO真实缺口的最小补充：ApiCreatedOrder仅增加可缺/可null的 `removal_locked_until: Option<DateTime<Utc>>`，serde camelCase对应官方CreateOrderResponseData.removalLockedUntil（已读本地官方OpenAPI：RFC3339 string）；不向未定义该字段的ApiOrderData猜加含义。PredictFunTrader新增 `controlled_metadata: RwLock<HashMap<signed_hash,ControlledOrderMetadata>>`，类型归service/predict_fun/controlled.rs，父构造器及account.rs原synthetic trader factory只初始化空map。metadata精确存known removal时间、对应execution generation、chain_settled:bool、settlement_checked_at:Option<time>，不含金额/秘密；仅显式guarded hash登记，普通路径不消费。create成功捕获锁时刻；查询仍保留初始锁元数据，不能从缺失字段推定解除。原fills::read_order_execution在已有chain.settled调用结果后记录该代bool/实际检查时刻，不多发RPC；错误代明确false/null，不能沿用上一代成功时间。通过新增OrderVenue只读 `controlled_order_metadata(hash)`（默认None）给Broker投影，同hash/代不匹配不称CHAIN_SETTLED。其余snapshot/OrderTicket字面构造和原SDK不增必填字段。

固定错误映射：VenueErrorCode InvalidInput→SIGNED_BOUND_UNPROVEN（候选输入变化显式INPUT_CHANGED）；ExecutionNotEnabled/BudgetUnconfirmed/ReconciliationRequired→RECONCILIATION_REQUIRED；AccountMismatch→ACCOUNT_MISMATCH；ReadUnavailable→READ_UNAVAILABLE；FactIncomplete→FACT_INCOMPLETE；SubmissionUnknown→SUBMISSION_UNKNOWN；TxUnconfirmed→FACT_INCOMPLETE；SdkIncompatible→FACT_INCOMPLETE。内部累计减小/同coverage修改/overfill→FACT_CONFLICT；未知raw错误→READ_UNAVAILABLE或准备阶段FACT_INCOMPLETE，绝不输出原串。keyring Failure边界统一KEYRING_UNAVAILABLE。

Blocked需穷举：Halted/Deadline/LossLatch→decision.diagnostic_reason=RUN_STOPPED，order/stop.reason分别RECONCILIATION_REQUIRED/DEADLINE/LOSS_LATCH；OrderCap/MarketCap/TotalCap/BelowMinimum/NothingHeld/WouldCross/ThinBook/InsufficientCash/MarketRulesUnknown/ControlledRestUnsupported→decision.diagnostic_reason=BROKER_BLOCKED并保留原冻结Broker拒绝enum（decision原字段所允位置）；DataIncomplete→缺输入/CONTEXT_MISSING等原diagnostic，SettlementConflict→MARKET_INVALID并stop FACT_CONFLICT。不往SPEC order.reason增加任意Broker枚举；细分不允许输出处只用FACT_INCOMPLETE。原decision完整对象无Broker额外键时，仅保留已定义reason，不增自定义字段。

### 7.2 原supervisor首次write及ACK

control.py只增加新版分派和薄生命周期，旧validate_event_v1/v2/_EventRelations/unsigned相邻账务逻辑不改。新 `btc5m_live_events.py::validate_live_event`、`LiveRelations`、`LiveEventStore`在原supervise消费点被显式选中，版本来自started，不自动探测升级。关系验证为纯staged变更，schema/公式/关联通过后首次write，再flush/fsync/readback，才提交关系索引/previous并发关键order ACK；I/O失败既不提交关系也不重写该行，保留可能坏尾/合法前缀，停新风险。

LiveRelations只存证据关联和上次已验证累计值，不生成可交易余额或下单。需校验candidate唯一/冻结字段、PRE_SUBMIT→RESERVE→签名Prepared order→FINAL_SEND→MayHaveSubmitted/Submitted、同attempt hash/account/market/token不可变、venue ID只由null变首次值、六facts coverage单调、实际delta与上次已应用投影一致、重复0、remaining与原账务变更一致、latch不降、官方claim不加cash、final引用完整。拒绝含不相关attempt的ACK或execution。

拒绝的FINAL_SEND允许关联到已签Prepared并用明确NotSubmitted order/RELEASE终结，无PRE_APPLY。实际MayHaveSubmitted后即使后续reader无法证明FINAL_SEND链也不能隐藏execution；writer协议破坏后停止新增、保留原合格前缀/ARMED并宣布audit不完整，不伪造修复行/成功final。晚到合法facts在deadline后仍允许写，deadline只管新许可。

序列/容量在原同State出口预分配；输出失败位sticky。stdout阻塞可能延迟准备而触发最终时效拒绝，不在发送线性化区间输出。不能另造不可靠可丢旁路运送关键hash；observer旁路仍与交易协议无关。

### 7.3 文件、reader和结束裁定

新started.json精确沿SPEC §4.bis：schema_version、strategy_contract、operations_mode、risk_window_id、account_identity、authorization_ref、recovery_policy、cash_recovery_policy、asset_units、run_id、started_at、deadline_at、candidate_identity、public_config_identity。asset_units固定字段和单位；candidate_identity精确={main_head,bot_head,binary_sha256,files}，files为编译相关公开源文件的精确路径→SHA表（含本设计allowlist已存在源码、Cargo/lock、signer/SDK只读身份及加载模块）；不能复制环境。public_config_identity精确={sha256,initial_cash,max_order_usd,max_market_usd,max_total_usd,max_loss_usd}，金额取本 run 配置冻结值（98/1/1/10/20 仅为历史示例/legacy 缺省）是分配参数不是假余额（1u 口径示例：order_usd 1.0、单笔/单市场上限 1、最小下单门槛 0.5、预算按实际可用 98 封顶；2026-11-22 Pascal 授权）。

`candidate_digest`=按UTF8 canonical JSON（键字典序、无空白、ASCII转义、无NaN）编码{candidate_identity,public_config_identity}的SHA256，只含公开字节；Mongo/activation/live-context用同digest。最终文件hash在最后编辑/构建后采集，旧HEAD不能替代dirty文件身份。固定新候选binary路径见§9，不接任意--binary。

V1.1 的 candidate_identity.files 显式纳入 src/bot/runtime/live_events.rs、src/bot/runtime/live_events/types.rs、src/bot/runtime/live_events/tests.rs 最终字节：types是新编译依赖，tests用于离线证据身份（不声称被生产binary执行）。这三项与原§10精确源码/加载身份表合并去重，不另做全仓快照；模块路径不是schema版本。types/父投影/测试任一变化均不得继续把拆分前cargo证据冒充新候选通过，按§11.1仅补受影响Rust部分，后续真实消费链仍需自身完整证据。

所有证据在新唯一run目录exclusive-create，不覆写旧文件；创建started/public-config/live-context/events后fsync及父目录，order关键ACK在events同目标读回后才发。其他关键execution/latch/stop/payout/final也flush+fsync，不是掉电可靠金融恢复承诺；失败立即sticky stop/INCOMPLETE，崩溃屏障弥补拒绝重启，不自动重建可交易账。

ended.json精确沿SPEC：schema_version、run_id、exit_facts、final_event_seq、final_accounting、incomplete_reason、execution_complete、cash_complete、audit_complete、takeover_required。exit_facts精确保留launcher_exit、child_returncode、child_signal、forced_cleanup、stop_reason；无native结果用null而非0。缺final则seq/accounting=null、AUDIT_UNAVAILABLE、audit_complete=false；child非0/强制cleanup不能因一个final而健康。cash pending可正常停止观察，cash_complete=false且takeover；不能称账户清空。

2026-11-21轻量纠错：`ended.json`在上述精确字段外增加可空`incomplete_detail`；stop/final payload各增加可空`stop_detail`（承载原生已有的失败码，非法值按`UNKNOWN`）。二者仅为停机诊断留证，不改变任何停机、放行、takeover或reason判定。

2026-11-22 R4补注：真实`OUTPUT_INVALID`停机在`ended.json`之前exclusive-create一份`stop-output.json`（`schema_version=btc5m-stop-output/1`、`run_id`、`stream`、`bytes`、`newline_terminated`、`truncated`、`text`、`occurred_at`、`child_returncode`），记录首个触发停机的片段并按形状脱敏后截断到2048字符，每run至多一份。该文件（以及`ended.json`的写通）只由“停机原因本身是OUTPUT_INVALID”这一不可变事实决定：模糊审计I/O失败或任何其他停机原因之后到达的尾部输出，既不能改名`stop_reason`，也不能产生该片段或伪造健康收尾。

2026-11-22原位修复补注：`predict_fun/request.rs::account_read_error`由现有account读请求调用，以固定POSITIONS/OPEN_ORDERS/ACCOUNT/MATCHES/HISTORY_ORDER标签、既有错误码和ApiError整数status投影VenueError上下文；不依赖错误显示字符串脱敏，不改变认证刷新及单次POST路径。`live.rs`优先读类型化VenueError，既有内部短码从原cause而非外层上下文取得；首停原样传播到final。Python原validator仅在精确键校验前为旧stop/final补stop_detail=null，原ended校验同样补incomplete_detail=null；归一化只在内存，其他缺键/未知键仍拒绝。不新增字段、事件、模块或诊断sink；既有paper/live recheck_diagnostic与candidate_input_error接线保持。R1修复：请求投影创建独立VenueError而不以context保留原cause；seed_predict/check_runtime_account返回前再次做安全投影，仅保留类型code及受限step/reason（未知为UNKNOWN），覆盖原drive的Debug WARN和收尾消费者，不修改公共runtime日志调用点。用原drive＋真实tracing＋synthetic transport核查stdout/stderr及原producer→持久化reader；同一冻结候选分别通过原paper take_candidate与live_pre_submit，配对比较PRE_SUBMIT完整诊断，保留账户及执行事实差异。

新 `btc5m_live_events.read_live_run(directory)`只读上述started/public-config/events/ended/live-context；返回精确={schema_version:'btc5m-live-read/1',run_id,status,events,ended,reasons}，status=COMPLETE/INCOMPLETE/UNAVAILABLE，reasons为SPEC固定reason去重按枚举定义顺序。缺全新证据或历史signed-null→UNAVAILABLE/FACT_INCOMPLETE，不迁移旧行；坏尾/漏seq/漏final/identity不符→INCOMPLETE/OUTPUT_INVALID或AUDIT_UNAVAILABLE，不返回“已认证完整”的坏行。实际读文件重新运行同严格schema/LiveRelations、原子恒等式/coverage/费用方向/final关联，不写回、ffill或用余额反推缺失fact。

新reader是审计消费者，不建CLI/报表平台。核心验收必须是真实Rust producer→原control.supervise→第一次write→文件reader，不能靠一堆手工JSON纯函数替代；结构负例可注入同流的单字段破坏并spy首次write=0。正式报告只用既定 data/reports/2026-11-19-btc5m-live-parity-and-operations/report.md及evidence新叶，不另建任务镜像。

## 8. 官方结果、partial、取消与现金回收

复用paper::settle_from_facts/settlement_payout/same_round的纯官方身份/结果验证，不调用apply_settlement的虚拟现金。新域记录首个正fill的原官方market/yes/no/strike/时间/fee身份，仍要求BTCUSDT/300秒/固定起止价、非争议；本地spot/fair绝不结算。WON/LOST/DRAW分别给1/0/0.5官方兑付；冲突sticky停手。

原account.rs中历史/终态验证继续保留，不能仅以fills::closure_from_status的字符串分支放宽全部venue。MARKET partial FILLED需同已绑定MARKET request、原amountFilled和完整matches/pagination、原最终链/账户核对证据才能给Closure::Final{actual_q}；account::原终态检查不足以证明时UNPROVEN。accepted无数量就UNKNOWN；matched可能尚未chain settled；CHAIN_SETTLED仍不等于用户赎回。新测试先走原消费者现有终态证明接缝，不另造一套status判final。

remove回报removalLockedUntil、accepted/noop/rejected需保留已知锁时刻/unknown；remove accepted仅Removing，late fill照原hash应用；取消后查询无记录不释放。新域无自动链上cancel/invalidating nonce或新策略卖出；原cancel能力只在未来具体批准内复用。

首次官方正claim→WAIT_CASH及payout CASH_PENDING，冻结新增，不烧份额、不加B、不把cash_complete置真。0兑付按§5实现经济损失并单列残余份额；无需假redeem现金。人工另获目标/route/数量/Gas许可后沿原cli/sdk_ops/官网操作，receipt+同token余额/USDT读回才形成CASH_CONFIRMED的人工证据；失败保留同tx/hash并停止，不能自动重签。工程测试用原SDK fake reader证明这个区分，不修改或自动调用生产SDK资金入口。claim先判定后入账：账户读回只把它记为已证明的待兑付，已确认官方结果逐atoms精确相等时才入账为本run现金并写payout CASH_CONFIRMED（reader据此解除WAIT_CASH观察），差任一atom或结果未确认时claim不入账、cash_complete=false、WAIT_CASH继续。下一run仍须人工处置屏障，不以“人工以后会看”宣称资金自动连续复投。

### 8.1 已授权缺陷修复：缺失不等于矛盾

Pascal明确批准将paper提前停止缺陷并入正在开发的实盘修复。此项恢复07-004“缺失为Pending、明确矛盾为Conflict”及本SPEC §4.6的既有安全语义；不改RFC/SPEC版本、模型、预算或wire。§8原先复用二态same_round的实现方案在本修复范围内由下述三态取代，§10对paper.rs“helper仅可见性调整”的限制在本修复范围内亦由本节取代。

- 在paper.rs共用一个Match/Incomplete/Contradiction身份分类。已知market、非空token、时间、strike或非空feed矛盾优先；不能被另一字段缺失掩盖。缺失/空token或feed、缺必要时间/strike且无已知矛盾才Incomplete。保留严格BTCUSDT/300秒/有限正价格及两token不同；入场valid_round不放宽。
- paper未决且Incomplete时Pending，无回款、不释放成本、不因误报身份冲突停机；完整一致后仍走RESOLVED+CLOSED、非争议、赢家与价格交叉核验、DRAW及一次入账。已应用结果后读取缺失的身份或结算事实不撤销旧事实、不重复入账、不误报修订；已知身份、已知终价/兑付等与已应用事实明确矛盾仍Conflict并停手。完整但非终态/争议的异常反转不因本修复而自动获得通过。
- live必要身份/读取失败或异常不完整终态不产生虚假payout/现金，不清库存、预占或已有attempt_outcomes；首次停止使用已有DATA_UNAVAILABLE与接管标志，不恢复READY。完整同身份、无争议的正常非终态结果尚未发布不属于读取失败，按下节M-01分类保留Pending而不因未来终价/兑付缺省误停。已停止保留原sticky停止原因，不能为改原因解除/覆写保护；WAIT_CASH 仅在精确claim入账时按同一stop事实清除，不因别的理由改写。真实矛盾仍FACT_CONFLICT。缺数据后恢复仅补有界只读事实，不解停手、不自动赎回/复投。
- 精确修复allowlist为四个既有BOT相对路径：src/bot/runtime/paper.rs、src/bot/runtime/paper/tests.rs、src/bot/runtime/live_accounting.rs、src/bot/runtime/live_control/tests.rs；允许修改其中必要子集。前三份生产/测试职责仍为原结算与同State账务，最后一份仅原live消费者回归；不新增模块/文件。相对§10原32路径仅追加paper/tests.rs这一测试路径，累计唯一范围33；不向其他阶段扩写权限。生产paper.rs仍须≤2400，live_accounting.rs≤1200；两测试文件≤2400，增长仅本缺陷矩阵，独立Validate审查，跨阈值/跨职责另报而非删断言压线。
- 先在原消费者取得缺元数据误判的RED，再修实现；至少覆盖单项/全部缺失、缺失和真实矛盾混合、恢复只入账一次、已入账后缺读与真实修订、live停新增保风险及原WON/LOST/DRAW。真实HTTP/category失败若未实际取证仍标未证，不把fake MarketData称真实HTTP验证。受影响Rust完整验证绑定最后候选；L1旧560绿灯仅历史，原L3及独立Validate覆盖本修复，无新增设计/验收阶段。

### 8.2 独立验收 M-01 最小修复范围

2026-11-20独立Validate run3908为REVISE：原Broker周期读取完整同身份的正常OPEN轮次时，未来end_price/payout缺省被误当DATA_UNAVAILABLE。此项为既有SPEC A-013/A-021/A-022实现缺口，不改变公开wire、预算、策略、恢复或授权；保留run3908报告及原候选，修后取得新的独立证据，不无修改重跑。

- 先在原Broker消费者取得正常非终态、尚未发布结果时应保持Ready/Pending的RED；补多次周期等待→完整结果一次应用，并在同一core/adapter/client/AccountGate两轮正例之间插入实际结算检查。正常等待不回款、不造claim、不释放成本/预占；不能用所有Pending放行或仅凭open绕开已知矛盾、争议/异常终态、必需身份/读取/mark故障。
- 保留§8.1已知矛盾优先、缺必要事实停新增、已应用事实缺读不撤销/不重入账、既有stop/loss sticky、正claim WAIT_CASH及无自动赎回/复投。区分待决结果分类与已应用结果的修订检查，不以全局放宽incomplete_result破坏另一消费者。
- 本轮严格允许修改且仅修改以下八个既有BOT相对路径的必要子集：src/bot/runtime/paper.rs、src/bot/runtime/paper/tests.rs、src/bot/runtime/live_accounting.rs、src/bot/runtime/live_control/tests.rs、tools/predictfun/btc5m_control.py、tools/predictfun/tests/test_btc5m_control.py、tools/predictfun/README.md、docs/LIVE-TRADING.md。后四个只随新二进制固定路径/SHA与候选身份断言/说明更新，不重写控制器。仍在累计33范围内，无新增业务模块；paper及两Rust测试≤2400行、live_accounting≤1200，Python两文件≤2400。必要回归复用既有fixture、不得削弱/删除旧断言凑行数。
- 新Rust输入必须产生新的候选二进制，精确新路径见§9。L3原29清单、run3907-final3与run3908证据只读保留；本轮四Rust路径属于获准变更，不再要求当前SHA等于旧29清单，其他旧清单路径仍逐字保护。对应Python身份回归必须校验新候选和精确变更分区，不跳过全部上游核对。最后编辑/构建/固定pin后采完整公开身份与digest，原独立Validate卡保留R1失败历史、挂实际Fix依赖并以新候选做R2。

## 9. 当前paper、冻结研究与候选隔离

当前 btc5m-baseline72-002，2026-11-19 12:12:10至2026-11-22 12:12:10 Asia/Shanghai；launcher56913/child56964/session proc_92911e09ac5f，原binary为ROOT/data/reports/2026-11-19-btc5m-observer-runtime-fix/evidence/validate-v11/cargo-target/debug/polymarket-toolkits。原SHA `09ac37334c644c354c5565e5da3e3836815c14bb03161c44386966efaf91eca0`；control `5590892add29593d71d5233e5c14d831da06bad0bee32822e41b966bcd8250f8`；observer `29edb8df1a2b1b1cbe02ee1f0b9ec613a7babe1eb54d3db245acdafb6b71f456`；publiccfg `cf27481d9f1931d06b7ef0d8bdfeee9dead2e3fa2b0153a1917f91c8c591a8be`沿主控已核身份。本卡不接触其进程/环境/期限/配置/加载行为、不重复启动/停止。

原control.run在1627局部import observer；observer._read_trading在968局部import control。当前supervisor结束时write_coverage的当前实现不直接调用reader，但不能据此排除独立后续消费者或__main__与模块名再导入。决定采用保守且可执行隔离：

1. 原fork Rust源码/新模块可以在获批allowlist内开发；它们不会替换当前已加载binary。所有cargo显式独立target，不使用BOT默认target或validate-v11目标。
2. 当前paper存活期间，所有既有 `tools/predictfun/*.py` 及其现有tests/README保持原字节；可新增未被当前run引用的新live模块/新测试，但不修改当前control加载或偷偷改import路径。新模块不是第二runner。
3. control.py及既有Python测试/README的接线必须等待原paper进程实际退出（含已留证的安全提前退出），并由主控确认原run收尾证据及动态加载消费者不再使用这些源码；仅墙钟过2026-11-22不构成许可。实际退出不等于72h完整成功。主控可以另批隔离候选源副本，但那是范围变更，本设计不自行复制现有工具到另一运行根。
4. T3可先完成Rust/新增模块离线工作；若仍需受保护Python文件，则在剩余必需步骤上真实block，不能把半成品complete。没有自动等待/重启/修改期限脚本。最终整体Implement仍须一套候选身份，经主控再放独立Validate。

run3904构建并供run3906/run3907/run3908核验的历史candidate-v1固定根为 `ROOT/data/reports/2026-11-19-btc5m-live-parity-and-operations/evidence/candidate-v1/cargo-target`，binary为其debug/polymarket-toolkits；整个旧制品保留不覆盖。M-01修复后的唯一新候选路径固定为 `ROOT/data/reports/2026-11-19-btc5m-live-parity-and-operations/evidence/candidate-v2/polymarket-toolkits`，由原scratch/btc5m-live-parity-build复用编译缓存执行locked/offline原生build后，仅将实际成功构建的binary复制至该不存在的新目标并核源/目标SHA，不复制整套target、不改candidate-v1。若新目标已有内容，须核真实来源后报主控，不覆盖或另换叶。control.py新域仅把固定binary路径及其实际SHA更新为此候选，不接用户--binary/target参数；生产激活前还须具体最终binary SHA批准，不因固定路径自动可信。旧unsigned72h原run及其binary/证据保持原字节。2026-11-20 Pascal明确授权新的72h paper窗口：原launcher的unsigned72h固定分支可在独立接线验收后改绑已验收candidate-v2；仅新窗口使用，不重启旧run、不改原资金/策略参数。legacy 6h入口及signed新域行为不变，不把旧hash永久施于新源码。

2026-11-20工程接线释放记录：原run已于2026-11-19 21:07:10 Asia/Shanghai因SETTLEMENT_CONFLICT提前停止，L3报告与原ended/final保留；主控在总卡续接前再次定向核原PID56913/56964已不存在，未见control/observer/bot业务消费者。仅对总卡t_9be36fdf释放§10既有四路径：tools/predictfun/btc5m_control.py、tools/predictfun/tests/test_btc5m_control.py、tools/predictfun/README.md、docs/LIVE-TRADING.md，完成原new-live薄接线和离线测试。旧run记录的control SHA仍是历史加载字节，不再作为获准编辑后的当前源码不变要求；原observer、公配置、旧binary、原run全部证据和17项冻结保护保持不变。当前binary与身份复用来源为L3/run3906及其run3904原生构建回执；不因此授权重启paper、实盘运行或解除独立Validate的HOLD。

冻结身份manifest为ROOT/data/reports/2026-11-18-btc5m-joint-forward-validation/evidence/review-preparation/final-freeze.json。已仅读该manifest；保护项是其files表13项、parameters引用1项、manifest自身，以及07-006 Design §2.2列明的两个旧binary：BOT/target/debug/btc_arb_phase1_history、ROOT/data/reports/2026-11-18-btc5m-joint-forward-validation/evidence/main-implementation/btc_arb_phase1_history-v1。共17项身份全部禁止修改/重跑/读中途评分；额外两个binary沿原已核SHA引用，Implement/Validate须从原冻结交接读取预期值，不能以当下任意hash自证正确。旧研究其他制品同样保留，不因未在17项中而可覆写。特别禁止phase1_history及其bin、joint/model/metrics/reference/history_input/history_performance/unified_data改动；新共享phase1方法增加不能修改这些冻结源字节或重跑旧研究。新build不改已冻结binary。

开收工逐项验证：全部冻结及附属清单SHA、旧参数/模型配置、活动paper原四身份/进程及源加载约定、默认target/原binary无覆盖、dirty范围归属。只hash旧研究字节不读取结果/评分；测试不启动paper/99日/14日研究。若核验必需动作被拒则block，不以旧PASS或本卡文档代替。当前本卡可选组合基线诊断因runtime inline+subprocess被拒，已OMITTED并记Kanban；没有换包装重放，所以本文不声称本run重新核过冻结SHA/活动PID。

V1.1仅文档修订，不创建这两个Rust文件、不采集上述运行/冻结组合诊断、不构建；原V1.0组合诊断及L1 session20261119_154343_0fbae1 message120348/120349的import/mut清理均保留NOT_EXECUTED/OMITTED，不换包装/工具/解释器/执行者重放。新增types/tests仅限未来获批L1实现候选，仍遵守本节全部paper/冻结源/binary/Python加载隔离；本文静态自检不是新的运行身份核验，也不解除triage/hold。

## 10. 后续精确allowlist与G3

本卡仅本文可写。下表为V1.1主控及独立Design Gate之后的T3 proposal：原30路径加且仅加 live_events/types.rs、live_events/tests.rs，共32个唯一BOT相对路径，不授权目录或所有功能。单测colocated（含明确的cfg(test)子文件）；主仓tests不加模块单测。已有L1接缝按§2增量识别，表中“新增”描述相对原V1.0基线的交付职责，不声称当前全部缺文件。L1恢复时仅将新增这两路径及父live_events.rs职责写回原卡scope，不连带释放受保护Python或其他lane。

| 精确路径 | 修改/新增与函数边界；真实缺口 / 最小验证 |
|---|---|
| src/main.rs | 修改仅新live参数整组解析/公开manifest交接/原controlled分派；部分参数/错入口0凭据；旧CLI回归 |
| src/config.rs | 修改仅注册controlled_live、ControlledRun.live字段/原构造器None及新解析委托；旧预算解析不变 |
| src/config/controlled_live.rs | 新增typed公开上下文/固定模式/期限/单位/Gas检查及colocated测试 |
| src/bot/arbitrage.rs | 修改仅phase1新live提交await分派、正net反馈与新域数据失败sticky停手；原core/observer/legacy不重写 |
| src/bot/arbitrage/phase1.rs | 修改仅Phase::FinalSend及recheck复用、候选必要只读signed-bound身份accessor；无模型/参数/公式改动 |
| src/bot/runtime.rs | 先原样提取Broker::take到taker.rs；仅State/Broker新元数据、Ctx新域装配、observe/settle/drive/log_summary薄hook，普通分支不变 |
| src/bot/runtime/taker.rs | 新增：原take主体同义迁移、所有phase1裸BUY拒绝；原Predict实际snapshot结果接同一应用出口；不重写其他venue |
| src/bot/runtime/paper.rs | 提取上述四phase1方法至phase1_control；emit_phase1_evaluation/finish/emit_final极小new-live分派；纯官方结果helper仅pub(super)可见性必要调整；paper现金/原v2算法不变 |
| src/bot/runtime/phase1_control.rs | 新增：提取四方法、旧paper签名/行为不变，live读取原State.live受控元数据；不迁paper账本 |
| src/bot/runtime/live.rs | 修改仅controlled元数据字段、apply_snapshot实际应用结果接缝、sync/seed/runtime-account检查前后typed投影、必要crate可见性；advance_watermark及旧unknown保护保留 |
| src/bot/runtime/live_control.rs | 新增：同Broker候选live流程/原子发送guard/运行状态/停止与原有界收尾 |
| src/bot/runtime/live_control/channel.rs | 新增：原stdin新域ACK/D/EOF、有界等待/一次性许可；无网络/秘密 |
| src/bot/runtime/live_control/tests.rs | 新增cfg(test)：同core→原Broker→原Predict适配器synthetic/clock/channel/文件原生fixture，A-001–006/010/012–022 |
| src/bot/runtime/live_accounting.rs | 新增：唯一原LiveState原子投影/估值/claim/loss/Gas域检查，colocated边界测试；不建第二账本 |
| src/bot/runtime/live_events.rs | 原新增候选收敛：typed source投影/有界序号与原stdout出口；私有注册types/tests并显式re-export，校验委托types；不内嵌wire定义/测试 |
| src/bot/runtime/live_events/types.rs | V1.1新增：§7.1严格wire结构/枚举、常量键表、递归/标量校验、纯序列化；无State/venue消费者/应用/输出/序号所有权 |
| src/bot/runtime/live_events/tests.rs | V1.1新增cfg(test)：原8例同义迁移，保留名字/全部断言/注释及私有可见性意图；补typed/schema/真实snapshot与AppliedExecution投影反例；不替代live_control原生链 |
| src/service/venue.rs | 修改仅SignedExecutionBound/ControlledSendGuard、controlled_reservation_atoms/place_controlled_tracked默认拒绝、controlled_order_metadata默认None；不改旧ticket和TakeResult形状 |
| src/service/predict_fun.rs | 先提取request_text/authed_text/authed/authed_write原方法到request.rs，注册controlled；ApiCreatedOrder可空锁字段、trader metadata空map初始化；新域无await末端hook，普通请求行为保留 |
| src/service/predict_fun/request.rs | 新增：上述同义请求/认证方法及prepared单次发送future接缝，colocated401/EOF-before-first-poll测试；读refresh/写NoReplay不变 |
| src/service/predict_fun/controlled.rs | 新增：guarded调用、已签cash/net界限与request首次poll封装，原signer/chain/route直接复用；colocated非零fee/partial正反例 |
| src/service/predict_fun/fills.rs | 修改仅place_tracked共用内部prepare/guarded调用薄接线、check_signed_bound显式新域费方向分派、order锁及原chain.settled实际结果捕获、必要终态消费者映射；旧rest/cancel/parser算法不重写 |
| src/service/predict_fun/account.rs | 修改仅注册account/controlled子模块、原synthetic trader factory初始化metadata空map；原账户/RPC/分页/终态保护不重写 |
| src/service/predict_fun/account/controlled.rs | 新增：原AccountGate同锁prepared-self检查及测试；复用现有终态验证接缝，不清账户失败 |
| tools/predictfun/btc5m_control.py | 待§9条件满足后修改build_parser/run/supervise/check_paths/public_identity/start/ended的new-live薄分派；旧v1/v2/observer加载字节行为保持 |
| tools/predictfun/btc5m_live_guard.py | 新增：同进程lazy Mongo薄接缝、固定公共activation校验、OS锁；fake后端注入仅测试，不作新runner |
| tools/predictfun/btc5m_live_events.py | 新增：严格schema/关系、首次耐久write/ACK、本地stop及只读read_live_run；无下单/资金权限 |
| tools/predictfun/tests/test_btc5m_live_guard.py | 新增：标准库unittest/fake pymongo collection、跨run/window/模式锁与崩溃屏障，0真实存储/凭据 |
| tools/predictfun/tests/test_btc5m_live_events.py | 新增：Rust原生fixture→原supervise→磁盘reader、破坏首次write、fsync/ACK/EOF竞争、单位/秘密负例 |
| tools/predictfun/tests/test_btc5m_control.py | 待§9后仅新参数/新身份表/既有固定child测试适配，旧断言不删/skip；已有套件回归 |
| tools/predictfun/README.md | 待§9后仅07-007小节：新模式/冷启动拒绝/手动现金/授权/固定候选路径，旧命令保留 |
| docs/LIVE-TRADING.md | 修改仅07-007候选差量说明与signed-null兼容限制；不改其他venue或真实操作授权 |

明确只读：Cargo.toml/Cargo.lock、所有requirements/venv、local_signer.py/cli.py/sdk_ops.py及原SDK测试、account原读取算法、spot/observation/quoting/models、observer生产/测试、history/replay及冻结研究、全部既有public config/activation生产文件/凭据/旧证据、上游RFC/SPEC/其他Design/模板、根规则/skills/profile/其他项目。新回归复用SDK测试不等于允许修改它们；发现必须改只读路径先给具体编译/消费者证据交主控调整scope。

G3原V1.0行数来自当时read_file.total_lines实际返回（不是拒绝命令结果）：arbitrage1493、phase1 1566、runtime2370、paper2378、live1957、venue567、predict_fun2392、fills1972、account2390、config1420、main275、control1722、observer1159。本次定向实读live_events1356；run3882的其他候选行数/SHA沿主控卡面交接，不用原行数冒最终候选。父文件受控扩张/架构例外方案如下，不以删除注释压线：

- runtime先把单一take主体508–767迁runtime/taker，释放本次必要live接线空间；不动rest/quote或其他策略。predict_fun先将request_text及四个authenticated方法迁request，正好覆盖本轮“最后token await后守卫”职责，不迁client/market/签名实现。paper先迁四个模式/clock方法再加分派，保留现金主体。三者最终各≤2400；迁移前后旧入口/构造/请求次数必须等价回归。
- account只加module声明及synthetic构造器空map初始化，新方法在其子模块内扩展AccountGate，可访问父私有状态，account仍≤2400；不把2390行直接堆过2400。live、fills、phase1、arbitrage/config/control仅上述接缝受控增长，复杂逻辑和新测试放新单职责模块，不超过2400；这是本Principal明确边界与独立Validate要求。
- 新生产模块目标≤1200；测试live_control/tests可1201–2400，职责仅该新域完整原生链/故障矩阵，独立Review检查。若新模块拟越1200或现有父仍越2400，先停止增长给主控具体分拆修订，不把本表视为无限G3豁免。≥3600绝不新增；本文未授任何豁免。
- live_events.rs及live_events/types.rs各自最终物理文件≤1200行（含注释、空行、声明，不仅扣除cfg(test)后计数）；live_events/tests.rs同职责目标≤1200，不能借live_control/tests的特定档位放大。本次先移原8例和wire定义/语法校验再补严格types，父文件不得在1356行上继续叠加。保留全部原测试断言/注释，不压行、删注释、塞进live_accounting/其他无关模块或新增第三文件；拆后仍超界则给具体职责/行数证据block，不默认豁免。
- 拆分顺序同义提取→旧回归→新增guard/wire/投影→正负例；不做全仓格式化/清理。下一次跨职责新增或越本档即触发新的设计，不批量搬历史测试。

## 11. 实现、验收与证据闭合

实现顺序：§9保护前提 → 原方法同义提取及旧兼容 → 模式/typed原子投影 → guarded同消费者+FINAL_SEND → Mongo/锁fake → 严格producer/首次write/reader → §9允许后原launcher接线 → 最终身份/定向回归 → 独立Validate。既有预建图不另派同卡Review；主控核三实体与allowlist后才解除T3 hold。未闭合Blocker/Major/Minor必须REVISE，不能“带major通过”。

### 11.1 V1.1窄迁移、测试身份与责任

迁移顺序（在原L1恢复且scope写回后执行，本卡不执行）：

1. 以原live_events.rs:1174–1356的cfg(test)模块为源，去外层mod包装移至live_events/tests.rs，父改为cfg(test) mod tests；原8个函数名、注释、全部assert/assert_eq及期望本地错误token保留。只为文件拆分补必要import；不挪到live_control/tests、不删/skip/ignore/弱化断言。
2. 将§7.1指定常量/类型/键表/纯语法校验同义移至types.rs，父显式re-export和validate委托；保留原emitter/源映射/序号/输出在父。先做纯移动的受影响Rust回归，确认测试完整限定名仍为 bot::runtime::live_events::tests::<原名>，无需为物理拆文件改测试路径。
3. 在types职责内落实既有SPEC严格10种payload/六facts/六delta/数组/required-nullable/拒重复键等目标，父生产入口改typed并接同一次snapshot/AppliedExecution。旧8例如需适应typed构造，只改fixture构造/序列化和负例注入位置，全部原断言和预期不改：合法typed对象序列化后注入坏键/缺键/坏reason/false latch，仍调用生产同一validate；禁止cfg(test)替身校验或影子emitter。新缺口另加定向反例，不能把旧schema单测夸大为真实账务恒等式/消费链。
4. 同一运行共享emitter/seq/lane/pending等原T3接线在既有落点继续完成；snapshot→typed event→编码/输出和apply真实增量需覆盖未应用null、确知重复0、UNKNOWN、coverage不足/冲突、零成交仅vwap N/A、非零份额fee。types不重算这些业务事实。逐文件确认生产≤1200，再运行下述受影响测试/check并登记新候选身份；不做全仓快照或为迁移强加新测试总数门槛。

原测试身份与语义（8项均为保全清单，不是新验收数量门槛；同一前缀 bot::runtime::live_events::tests::）：

| 原函数名 | 必须保留的全部原断言所覆盖语义 |
|---|---|
| a_stop_event_round_trips_the_schema | 合法stop envelope经同一生产validate返回Ok；非手工另造通过器 |
| an_unknown_key_is_refused | extra键拒绝，原期望UNKNOWN_KEY:extra不变 |
| a_missing_key_is_refused | 缺takeover_required拒绝，原期望MISSING_KEY:takeover_required不变 |
| an_unknown_reason_is_refused | 非白名单reason拒绝，原期望REASON_INVALID不变 |
| a_latch_may_not_be_reported_as_unlatched | latched=false拒绝，原期望LATCHED_INVALID不变 |
| an_atom_amount_is_canonical | 0及规范整数字符串通过；01、负unsigned、空串、-0、1.5拒绝，-20 signed通过，原全部断言保留 |
| a_hash_is_strict | 0x+64hex通过、63位或非hex拒绝，原全部断言保留 |
| the_reason_set_is_closed | OUTPUT_INVALID通过、WHATEVER拒绝，原全部断言保留；通用/decision集合仍按SPEC分离 |

责任分层：live_events/tests负责上述保全、typed结构递归负例和父真实snapshot/AppliedExecution投影（A-008/009及A-007编码出口部分）；live_control/tests仍负责原core→Broker→Predict适配器→共享emitter的真实原生正反例与seq/lane/ACK/FINAL_SEND/父stop竞争（A-001–006/010/012–022），不能换成types自造量；tools/predictfun/tests/test_btc5m_live_events.py仍负责A-007/008/010/011的真实Rust producer→原supervise首次write/fsync/ACK→磁盘reader终链，原Python保护解除前保持未完成，不以Rust局部绿灯替代。

纯types/tests拆分仅需补跑受影响Rust：下方live_events过滤覆盖原8例及新增严格/投影回归，live_control过滤覆盖导入门面及实际生产接线，live_accounting过滤覆盖跨模块投影依赖，并以原cargo check --all-targets验证其他调用者/测试构造。原有phase1/paper/live/adapter/request/account的结果仅在候选、输入、依赖与运行条件仍适用时复用；若typed签名/实际consumer接线影响这些路径，则补其对应过滤，不一律重跑整个crate/仓库、Python或冻结研究。完整07-007交付仍须下表全部适用验收，未来Python接线后才跑受影响Python终链；不新增固定通过总数，476结果不是迁移后的验收证据。

### 11.2 原24项验收与命令映射

全部工程测试离线，现有SyntheticTransport/fake clock/keyring/SDK/collection；调用真实keyring/API/RPC/DB/外部告警即失败，传入隔离environment防默认.env回落，fake signer必须走原sign_order测试接缝而非真实签名。真正缺依赖不安装；ROOT/.venv/bin/python复用上游已核pymongo4.17.0/eth-account0.14.0/jeepney0.9.0，SDK原专用venv不变。T3须用项目解释器实际import local_signer并在patch secrets为fail的条件下验证兼容；T2未执行该import，不宣称兼容已经动态通过。

| SPEC验收 | 精确最小可证伪场景 / owner |
|---|---|
| A-001 | live_control/tests：同真实core/因果input/clock，原paper与guarded live逐字段对拍；旧cash-edge反例、Down同值及阈值邻值 |
| A-002 | 同原装配显式opt-in/默认兼容、Coinbase paper可用/live0sign+POST、observer0attach |
| A-003 | RoundTaker→Broker→PredictFunTrader健康非零fee；裸BUY/错revision/market/route/fee/q/signed ratio各0POST，live PaperCash=None |
| A-004 | 每个account/book/authorize/sign/token/ERC1271/ACK await注入clock/EOF/stop/loss；30秒、5秒、10秒边界等号及邻值；首poll前stop0POST |
| A-005 | 原adapter accepted→partial FILLED→有证明terminal partial，只应用actual净增量；late fill在deadline后仍记 |
| A-006 | 原单hash timeout/missing/later fill/settled，原POST计数1、新salt/sign计数不增；旧generation/矛盾fee停手 |
| A-007 | live_control/tests真实core/Broker/adapter→父live_events emitter（types编码，非手拼JSON）→test_btc5m_live_events.py中的原supervise→events文件→read_live_run→final；events单测不替代终链 |
| A-008 | live_events/tests保全8例并验证types六facts/六delta/单位和所有键递归负例；Python原首次write消费者复验重复键/非有限/bool/版本混流/非法ID先拒再write；合法未知可null不能补0 |
| A-009 | 原live::tests的apply同coverage/迟费补齐/重复/UNKNOWN，父live_events真实AppliedExecution→types delta在live_events/tests对拍；仅真实commit增量，share fee不再扣现金，实际fee不从模型推断 |
| A-010 | 在order write/flush/fsync/readback/ACK/FINAL_SEND/首poll/响应/apply/ended各点注入崩溃；0POST或可能发单分类精确，坏尾不补final |
| A-011 | 原native exit与final独立：child失败/kill/缺final/未决/坏关系都非健康，claim cash_complete=false |
| A-012 | 两真实隔离fake-launch进程同账户跨run/window/值守争锁至多一child，第二0交易secret；unsigned无锁 |
| A-013 | fake pymongo通过原薄接缝单次insert majority+j/primary majority精确读回；首启READY及同健康进程两不同轮非零费执行；fsync失败0POST |
| A-014 | 退出/崩溃/父死子活/换run/window/日期/OS锁释放，原ARMED仍0secret/child；无自动重启 |
| A-015 | 原子损益−20及±1atom、浮亏/费用/结算同tick第二单、回升不解latch，未知mark立即停，BNB不加USDT |
| A-016 | 绑定变更/普通budget bool/缺hash/坏日志/伪零仓不能恢复；无reset/resume/删屏障命令，旧窗口保留 |
| A-017 | keyring正常/locked/Prompt及签名失败、账户缺页/断流/旧mark；spy 0Unlock/fallback/秘密重读循环，已知K/P不消失 |
| A-018 | EOF在每await、ACK前后及首poll Pending竞态、parent异常/native结果、writer/alert失败/期限：stop不可越过许可，已可能提交不得假未发 |
| A-019 | 复用原remove/query实际consumer，locked/remove accepted/noop/rejected+late fill，只有终态核算全才释放，空列表非证明 |
| A-020 | 每单/市场/总额/真实cash及并发预占独立卡边界，等号/超1atom，R0被实绩超越则保留高风险/halt，不双算、不缩单 |
| A-021 | 原官方pure事实WON/LOST/DRAW/pending/争议→claim WAIT_CASH→原SDK fake receipt+同目标读回，0自动approve/redeem，零赔付无现金 |
| A-022 | 首单/策略pilot/无人授权分开，第一笔成功不自动无人；本地fake不DELIVERED，不称无限恢复/连续资金回收 |
| A-023 | 原signer/SDK/07-004/005受影响回归及旧v1/v2、普通live/paper消费者；复用未变独立证据，不削旧断言；真实副作用计数0 |
| A-024 | 最后编辑后候选SHA、全部冻结/附属清单、旧binary/当前paper四身份与动态加载条件、独立target、未碰配置/进程/旧证据 |

计划命令（非T2已执行；cwd除说明外均BOT；Rust使用现有locked/offline缓存，不能跑ignored联网test）：

```text
cargo test --locked --offline --target-dir <当前profile-scratch>/btc5m-live-parity-build --lib bot::runtime::live_control::tests -- --nocapture
cargo test --locked --offline --target-dir <当前profile-scratch>/btc5m-live-parity-build --lib bot::runtime::live_accounting
cargo test --locked --offline --target-dir <当前profile-scratch>/btc5m-live-parity-build --lib service::predict_fun::controlled
cargo test --locked --offline --target-dir <当前profile-scratch>/btc5m-live-parity-build --lib service::predict_fun::request
cargo test --locked --offline --target-dir <当前profile-scratch>/btc5m-live-parity-build --lib service::predict_fun::account::controlled
cargo test --locked --offline --target-dir <当前profile-scratch>/btc5m-live-parity-build --lib bot::runtime::live_events
cargo test --locked --offline --target-dir <当前profile-scratch>/btc5m-live-parity-build --lib bot::runtime::live_events::tests -- --list
cargo test --locked --offline --target-dir <当前profile-scratch>/btc5m-live-parity-build --lib bot::arbitrage::phase1::tests
cargo test --locked --offline --target-dir <当前profile-scratch>/btc5m-live-parity-build --lib bot::runtime::paper::tests
cargo test --locked --offline --target-dir <当前profile-scratch>/btc5m-live-parity-build --lib bot::runtime::live::tests
cargo check --locked --offline --all-targets --target-dir <当前profile-scratch>/btc5m-live-parity-build
/home/pascal/workspace/yquant-investment/.venv/bin/python -B -m unittest discover -s tools/predictfun/tests -p test_btc5m_live_guard.py
/home/pascal/workspace/yquant-investment/.venv/bin/python -B -m unittest discover -s tools/predictfun/tests -p test_btc5m_live_events.py
/home/pascal/workspace/yquant-investment/.venv/bin/python -B -m unittest discover -s tools/predictfun/tests -p test_btc5m_control.py
```

尖括号为当前worker实际scratch绝对路径占位，执行前替换，不能字面执行；pytest/cargo subprocess fixture必须显式同独立target，不能回落BOT/target或当前paper target。上述命令是T3/Validate计划，本次V1.1仍只静态检查、不执行cargo或Python业务/fixture。live_events过滤同时匹配父/其types/tests，tests --list仅核原8个完整限定名和新增案例发现，非通过证据；实际执行必须非空且记录原8例结果，不把filter0test或--list当通过，也不新造固定总数门槛。既有SDK/local_signer测试用原专用venv及原已核命令，只有解释器兼容/调用影响才补跑，不重复后端真实keyring验证。原native fixture支持通过cfg(test)专属过滤test并输出真实事件；不是生产binary业务入口。

候选binary仅在整体验证后以显式 `cargo build --locked --offline --bin polymarket-toolkits --target-dir <§9新candidate-v1/cargo-target>` 构建，禁止cargo run/真实启动。命令允许范围不等于runtime必然批准；安全拒绝停该动作和依赖，普通断言/参数错误可按原scope修复。记录实际argv/cwd/native exit/覆盖/未运行项/最终HEAD+源码+binary SHA，不拿管道末端0或开发者摘要替代独立Validate。部分成交真场馆难触发仍保留离线分支，单笔真全额不证明全部分支；offline PASS不代替以后venue生产验收。

## 12. 风险、未决与交接

业务/架构未决冲突：0；本设计不是production-ready声明。所有planned实现有§10落点及§11反例；没有以“留Developer自由决定”掩盖阻断finding。实际部署绑定/collection物化、majority+j保证、项目解释器动态兼容、最终候选、真实资金与Gas/期限/退出/接管/告警渠道都必须后续验证/具体批准，当前缺失安全默认不启动，不把它们伪装本卡实现失败或自动放行。

| 剩余风险 | 当前处理 / 以后最小Gate |
|---|---|
| Mongo凭据或绑定被换、物理耐久不达 | 固定绑定/唯一_id/ACK及读回，trusted operator边界；未来批准具体部署/集合与写，不能凭fixture宣称生产可用 |
| current paper动态加载 | §9要求原进程实际退出及主控确认，安全提前退出不冒完整成功；总卡仅按已记录四路径释放，不放开observer或原运行证据 |
| 原子账投影、reqwest首次poll和ACK错误 | 原生消费者与故障注入逐边界验证，失败REVISE，不靠event文件漂亮推定资金安全 |
| loss/Gas/late fill越阈值 | 停新增而非保证封顶，原hash持续风险；禁止清latch/重签，人工接管 |
| 单host锁及同UID信任 | 不防恶意管理员/外部客户端，真实账户须独占声明，非分布式OMS |
| 资金回收暂停 | WAIT_CASH/MANUAL_PAUSE，原SDK手工另批；无自动连续复投/跨重启恢复 |
| alpha与真实场馆未证 | 离线工程、有人首单、有人策略pilot、无人受限实测独立裁定，不以盈利或在线时长冒工程证据 |

后续主控审核三实体/版本/源码映射/G3/allowlist和零未闭合finding后，才调整预建Implement范围并解除hold；本worker不解除该hold、不自行建真实运行。Implement完成释放预建独立Validate；主控再分别申请有人首单、策略pilot、无人小额的具体账户/链/版本/金额/次数/期限/退出/取消/人工回收/Gas/接管授权。生产Mongo、权限、外部告警、服务/调度或依赖变更没有随工程自动授权。

来源：

- [07-002 Design](DESIGN-07-002-predictfun-live-foundation.md)、[07-003 Design](DESIGN-07-003-predictfun-wsl-nonexport-signer.md)、[07-004 Design](DESIGN-07-004-btc5m-controlled-paper.md)、[07-005 Design](DESIGN-07-005-btc5m-phase1-correctness.md)、[07-006 Design](DESIGN-07-006-btc5m-post-entry-observer.md)；本轮只引用，不回写历史。
- [07-002 closeout](../../../data/reports/2026-11-13-predictfun-live-foundation/closeout.md)及上游/主控Kanban独立签收；不是本卡重验业务结果。
- [官方Place orders](https://dev.predict.fun/trading/place-orders)、[Fees](https://dev.predict.fun/trading/fees)、[Order lifecycle](https://dev.predict.fun/trading/order-lifecycle)：2026-11-19公开浏览器读取，非私有API或交易验证。
- [范围评估](../../../data/reports/2026-11-19-btc5m-live-and-hybrid-assessment/report.md)仅线索，当前源码优先；[final-freeze身份清单](../../../data/reports/2026-11-18-btc5m-joint-forward-validation/evidence/review-preparation/final-freeze.json)仅读manifest、不读评分。

历史参数化版本 V1.4：t_298e36df / Pascal Light；以上参数化契约优先于历史固定示例。本轮当前版本为元数据及§R19的V1.18，仅第③项Design冻结；①②按RFC R19.1复用已验未部署基线，R18/R17及既有行为不变，非③实现/独立验收或生产许可。

## R20：NON_ATOMIC_CASH 最小修复设计（2026-11-26，V1.19）

### R20.1 当前元数据、来源与证据边界

本节为 V1.19 当时的 Design；来源为独立的 [RFC-07-007](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md) V1.19 §R20.1–R20.5、[SPEC-07-007](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md) V1.19 §R20.1–R20.7及D20-01–02。来源任务为t_6cbc04c3→t_0722b40a→既有Implement t_3b5efeb4→独立Validate t_39485d04。该次仅追加 Design 和版本行，未改 RFC/SPEC；本节的交付状态、身份和部署说明均按当时记录，当前修订来源见文首及 [R21](#r21)。R18/R19目标和既有状态不变；不将旧阶段清单累加为当前授权。

ROOT、BOT沿文首绝对目录。2026-11-26实读BOT HEAD=`b48180539c20f93c3d0a1ca8b0a462fecfb862fc`；fills.rs/account.rs及controller/signer等开工已dirty，startup_history及其测试已存在但未跟踪。本卡保全共享差异，行号仅定位，后续以符号和候选文件hash为准。事实源为 [根因报告](../../../data/reports/2026-11-26-btc5m-history-not-closed-root-cause/report.md) 及同目录evidence下的venue-order-matches.json、chain-orderfilled.json、root-cause-arithmetic.json、poststop-read-{1,2,3a}/summary.json。

独立核对结论：fills.rs:1416–1420在两条保存的q/p输入上必然因余数拒绝，原read_order_execution:1235–1247将其降级，startup_history.rs:807–814据不完整快照拒绝历史；这是源码与整数输入定位，不是已捕获原生NON_ATOMIC_CASH细粒度日志。原生实际只捕获HISTORY_NOT_CLOSED/native exit 4，不能排除并存关闭失败。价格0.38可精确表示为380000000000000000；非原子的是乘积除以10^18后的余数。摘要链证据记录成功OrderFilled和正确路由(false,1)，却不是完整receipt/transfer/固定块时间/nonce证明；不据此签收当前账户闭合，也不重查已由主控核实的引入commit。

### R20.2 唯一生产改动与数据流

生产仅修改`src/service/predict_fun/fills.rs::cumulative`中现金整数化的小段：保留现有U512乘法、逐腿除以WEI的整数商、U256转换及checked累加；撤去“余数非零即NON_ATOMIC_CASH”的分支，局部注释明确此商为报价核对候选、须原settled印证。可用原div_rem并忽略局部余数，或直接整数除法；不新增字段、helper、错误码族、配置或依赖。份额/费用/tx去重的其余逻辑不动。直接调用点`read_order_execution:1187`和`account.rs::settled:664`已有同一helper，无需改签名或调用代码；尤其不改settled、closed、accounting或startup_history生产代码。

原链的数据流保持：

1. before订单完整绑定→原全页matches/重复与游标检查→own_legs/market、token、side校验→cumulative。REST权威为其报告的累计份额、逐腿q/p/fee/tx，而不是已支付现金；ApiLeg没有独立现金字段。before/after绑定失败或原typed AccountMismatch仍原样返回Err，不能降为可用事实。
2. cumulative生成逐腿floor总和与费用候选→原accounting生成字段→after订单再次绑定及数量校验。中间`gross_cash:Known`沿原结构只是可核对报价数字，绝不单独当结算/余额证明；不改变wire或Field类型。无浮点，无补份额，无将缺fee视作0。
3. 原chain_read固定块→原settled按每tx再次调用相同cumulative得到独立expected，独立解码正确exchange的OrderFilled及USDT/CTF实际转账。全部精确相等才保留完整净额；这时原数值已等于权威链实额，可沿原字段记账，不必另存事件现金或更换settled返回类型。不得用事件金额反改expected，不得只比较全订单合计。
4. 原closed独立生成closure，complete与matched独立生成pages_complete；原历史门仍为`pages_complete && accounting_complete && closure==Final`。settled=false时原快照净现金/净库存为SETTLEMENT_UNPROVEN；其余原非typed错误仍按原降级、pages_complete=false/Unproven处理，原typed硬拒绝不吞。历史门不满足必须拒绝，不用0、旧快照或估计补齐。closure可能Final但账务不完整，亦不得通过历史门。

原零成交沿原零账务与closed门，settled的空legs分支保持；原子成交也不能免除链证明。缺页、缺tx、缺fee、数量漂移、溢出、回执错误或身份冲突的原行为全部保留。本次只消除余数本身造成的失败，不把任何其它原拒绝改为成功或重新分类。

### R20.3 整数算法、逐tx方程及反例

令`S=1000000000000000000`。所有金额/份额为非负atoms：对每own leg，以U512计算`n_i=q_i*p_i=S*f_i+r_i`，`f_i=n_i div S`、`r_i=n_i mod S`、`0<=r_i<S`。逐腿商再checked相加，禁止ceil、四舍五入或`floor(sum(n_i)/S)`。非零余数不是非法成交；商的合法性只在原严格逐tx核对通过后成立，无唯一leg↔log关系时沿原完整tx集合，不虚造配对。

每个tx分别定义`Q=sum(q_i),C=sum(f_i),Fc=sum(collateral_fee_i),Fs=sum(share_fee_i)`。保留原至少一种fee总额为0的限制、费种绑定与所有checked运算。BUY事件必须为makerAssetId=0、takerAssetId=原token，`sum(makerAmountFilled)=C`、`sum(takerAmountFilled)=Q`；SELL资产/方向对调。两方向均须`sum(event.fee)=Fc+Fs`，非零的费用必须具有原合法单位，不能将两种非零单位混加解释。

实际转账的独立精确方程：BUY为USDT `cash_out-cash_in=C+Fc`，本token `inventory_in-inventory_out=Q-Fs`；SELL为USDT `cash_in-cash_out=C-Fc`、本token `inventory_out-inventory_in=Q`，且沿原路径要求`Fs=0`。差任意1 atom即失败；SELL share fee不在本次启用范围。VWAP沿原已证明数字派生，不从VWAP回推支付额。receipt status/hash、canonical block与固定块上界、每log removed/tx/block/logIndex、emitter、完整ABI/topic、owner/orderHash和token registry证明一律保留；报告topic前缀不能作为匹配器。

历史实数向量（现金为USDT atoms，份额/fee为目标token atoms；p均为380000000000000000）：

| 腿/tx | q | f | r | Fs |
|---|---|---|---|---|
| 1：0x6f2cf841fccdb66cc6752dc3816953e9c15624b1849a35075bf020d16893e79b | 349533875338742820 | 132822872628722271 | 600000000000000000 | 6990677506774856 |
| 2：0x8e90d8640747c059af54fc510c9791d5206ab7f8847336267dadfa0672f084f0 | 2280466124661257179 | 866577127371277728 | 20000000000000000 | 45609322493225143 |

合计`C=999399999999999999,Q=2629999999999999999,Fc=0,Fs=52599999999999999,net_inventory=2577400000000000000`。requested=2630000000000000000与Q差1，不得补齐。该表与摘要OrderFilled数字吻合，只是固定输入；完整回执/转账在测试中明确合成，不能冒充已采集链证明。

| D20-02内参数化反例 | 必须保留的拒绝 |
|---|---|
| tx1事件现金132822872628722270或132822872628722272，USDT转账同步改 | `cash!=C`；即使转账自洽仍不通过 |
| 事件现金不变，仅USDT转账±1 | `net_cash!=C+Fc`，不能容忍 |
| tx1事件/转账+1、tx2事件/转账-1 | 逐tx等式失败，不准用相同总和抵销 |
| 事件fee或token转账±1、或REST fee缺失/改变 | 原fee/净库存等式或完整性失败 |
| 事件Q±1或asset/hash/owner/完整receipt身份错配 | 原数量/身份拒绝路径，不把链值回填REST |

正常原子向量`q=S,p=380000000000000000`得`f=380000000000000000,r=0`。算法边界两腿各`q=2,p=380000000000000000`，逐腿floor合计0而合并floor为1，只允许前者作候选；仅在同一必要用例作整数断言，不增加微量下单或第三套测试。以上值已用本机整数运算核算，本卡没有运行Rust测试。

### R20.4 closure/Final精确保持，不修remaining=1

按实读account.rs:549–584，令`s=after.status,Q=实际累计,R=requested,E=bound.expiration,T=原固定块timestamp`，原closed短路顺序不改：

1. `s=FILLED && Q=R`→FILLED_COMPLETE。
2. 否则若`s`不属于FILLED/CANCELLED/EXPIRED/INVALIDATED→STATUS_UNPROVEN；OPEN即使过期也在此返回。
3. 允许状态且`E>0 && T>E`→SIGNED_EXPIRY。
4. 否则正确exchange的getOrderStatus.isFilledOrCancelled=true→CHAIN_CLOSED。
5. 否则原maker及原nonce=0的isValidNonce=false→NONCE_INVALID；否则STILL_EXECUTABLE。RPC/解析失败沿原Err，不新增nonce获取或历史签名推导。

前述四个成功分支使closed=true；read_order_execution另要求`Q_before=Q_after=sum(q_i)`才置Final，final_gross_q仍Q。closed=false时，OPEN得到Closure::Open，其它为Unproven；闭合读取Err沿原错误降级。实际历史接受仍需页完整与账务完整。市场RESOLVED/CLOSED不是这个函数的证明输入，不新增市场读，不对合法Final强加市场终态前提。`T=E`不是原SIGNED_EXPIRY，但其它原成功分支仍可能成立。

remaining=1本身不决定Final：例如OPEN、市场终态、签名过期、成功OrderFilled、达到min_net_shares同时成立，也不能跨过STATUS_UNPROVEN；允许状态下仅有(false,1)且未满足原expiry/nonce证明仍失败。相反，原允许状态已具SIGNED_EXPIRY等合法证明时不能额外因remaining=1拒绝。真实历史是否具该证明本卡不裁定。算术修复后账户读仍可能HISTORY_NOT_CLOSED，这是预期fail-closed，不是Implement未完成该算术目标，也不是放宽Final的理由。

### R20.5 精确allowlist、G3与共享树归责

本Design仅写ROOT下本文件，且只追加本节与V1.19版本行。后续Implement的源码/测试allowlist只有下面两条，均为BOT相对精确路径（即ROOT/skills/trading/auto-trading/prediction-markets/Prediction-Markets-Trading-Bot-Toolkits/加该路径），不得叠加历史R18/R19清单：

| 路径 | 实读当前行数 / G3 | 本轮唯一职责边界 |
|---|---|---|
| src/service/predict_fun/fills.rs | 2404；2401–3599架构例外 | 生产仅cumulative整数商/注释；原cfg(test)::tests::Scenario的rest/rpc可作必要原始DTO/receipt小覆盖，为下面两例服务；不增生产接口/调用流 |
| src/service/predict_fun/account/startup_history_tests.rs | 882；≤1200 | 复用现有Scenario/historical_trader/history_record/record_history，新增D20-01/02两个定向测试及同例参数；不新建文件/框架 |

只读定位：`src/service/predict_fun/account.rs`2524行（架构例外）、`account/startup_history.rs`847行、`src/bin/btc5m_reconcile.rs`1063行；后三条中的account目录均为src/service/predict_fun/account/。controller为tools/predictfun/btc5m_control.py 2308行，signer为tools/predictfun/local_signer.py 719行，均不在本轮写allowlist。原settled与closed不需修改；新增测试放既有882行叶，而非继续堆account.rs。测试文件已被LIVE_PATHS列出，fills.rs亦已列出，不需改清单成员或计数。

G3判断：本节即Principal对2404行fills.rs的定点缺陷设计，不是允许其继续实质扩展功能；生产分支删除/等量注释，不新增职责，增量仅原cfg(test) transport的小型数据覆盖，实际结束行数必须登记并保持低于3600。拒绝为本次修复重构或拆模块，遵守Pascal最小改动优先指令。未来独立实质扩展前，拆分边界为生产订单发送编排、执行读取/累计核算、cfg(test) fixture三职责；迁移顺序应先原测试fixture后纯累计核算、最后编排，保留所有原消费者回归，由新授权单独设计，不在本轮新增这些模块。account.rs本轮零改动，不以本Design批准其增长；测试叶若实作超1200须先报告，不静默扩张。

开工原dirty属于别卡，不能以全仓diff归责。本轮Implement先记两allowlist文件的字节hash/行数与scoped diff，再仅对本轮小段delta归责；旧dirty/untracked不reset/stash/checkout/clean/commit/push、不格式化整文件。fills.rs现有9行新增及其它历史差异必须保留。需越过两路径、修改closure/settled或新增模块才可完成时先停止并报告最小选项，不能扩大权限。

### R20.6 两项RED/GREEN与原消费者映射

仅落实SPEC D20-01/02，不恢复未签收草稿的十项测试链。建议新增测试名为下面的`r20_*`（尚未实现，不宣称现有符号），位于已有`service::predict_fun::account::startup_history_tests`。复用原Scenario raw DTO/receipt seam，不能直接注入最终ExecutionSnapshot/Accounting/Closure，也不能由被测cumulative生成fixture actual现金；actual金额固定为上表独立常量。

fixture构造：用historical_trader取得原synthetic订单/签名绑定/两条tx结构，调用原record_history修改匹配腿为上表q/p/明确SHARES fee、两页结束及order.amountFilled=Q，before/after相同。原raw contract的takerAmount及BoundOrder.requested均用2630000000000000000，makerAmount及bound也须彼此精确相同；hash/maker/signer/token/side/expiration在raw订单、bound、matches与receipt中一致，不拿原10*S的bound混配新订单。若需新synthetic订单摘要，复用原order_digest/fixture签名边界，不改生产校验或调用真实签名。保留原synthetic account、market=1、token=77、condition和registry双token绑定；这里复用真实经济数字，不宣称合成账户/hash为真实历史。每tx用原完整ABI编码生成OrderFilled（cash=f、q和fee为固定常量），同时生成BUY USDT支出f、token流入q-fee，保留canonical block/receipt/log全部身份。可保留fixture既有tx hash而按腿序绑定固定金额，不把真实链摘要当完整receipt。Scenario仅在新测试模式下覆盖这些原DTO/RPC值，不改变旧模式。每个正反子例使用新建synthetic trader及空history_proven/启动基线，不能先成功缓存再改receipt而误以为反例重读了settled；断言实际发生对应tx receipt读取。

同一raw订单用于两种原消费者：以匹配的BoundOrder调用原read_order_execution验证live child使用的执行链；清空进程绑定并保留声明hash，经原reconcile_account_history验证冷启动读取链，观察其调用原read_order_execution→settled及历史三门。测试位于account子模块，沿现有可见性调用，不扩大生产可见性。原reader `src/bin/btc5m_reconcile.rs`与live `src/main.rs`均import同一个polymarket_toolkits crate；不另写二进制专用算法或为fixture暴露CLI。原binary单测与同源双构建用于确认两消费者链接，不能把离线单元测试称为真实CLI账户成功。

| ID / 建议测试名 | RED（旧生产）与GREEN（新生产）的可执行断言 |
|---|---|
| D20-01 / r20_non_atomic_cash_original_consumers | 先把原始fixture及期望成功断言落下，旧cumulative直接调用应暴露NON_ATOMIC_CASH，原execution页/账务不完整且handle.last_reason含该原因，原reconcile_account_history为HISTORY_NOT_CLOSED；测试以“期望完整”断言实际RED而非写成永久期望失败。修复后原execution的现金/fee/净库存分别精确等于999399999999999999/52599999999999999/2577400000000000000，页完整、账务完整。成功历史子例采用原CANCELLED+正确exchange chain closed等已有合法Final证明；保持requested=2630000000000000000，不用改成Q伪造全成。原状态反例子例切OPEN、getOrderStatus=(false,1)、nonce有效，仍不得Final、历史仍拒绝。 |
| D20-02 / r20_non_atomic_cash_mismatch_stays_unproven | 复用同fixture及原合法Final状态，对上表现金±1、转账同步/单改、跨tx抵销作同用例有限参数化；原settled=false使net_cash/net_inventory为SETTLEMENT_UNPROVEN、accounting_complete=false，历史仍HISTORY_NOT_CLOSED，即使closure单独Final也不可通过。不得把expected改成event值。 |

其它所需覆盖不新建套件：正常原子与零成交复用原account/fills；fee/log/身份用原SyntheticRpc的receipt_fee、log_block和fills的a006_raw_faults_preserve_known_quantity_without_inventory等；D20-02同例保留必要fee±1断言。remaining=1按D20-01状态子例，市场未RESOLVED沿原OPEN/REGISTERED fixture保持，结算通过不凭市场终态；合法closure不被新增市场条件拒绝。已存在的R17 OPEN/过期及固定时限回归保持，不篡改原预期、不添sleep/网络或长等待。参数只走即时synthetic，不能扩大套件运行预算。

执行顺序：先上述两个必要用例的RED（至少D20-01在旧生产确有断言失败并保存原生错误/exit），再只修cumulative，再GREEN及受影响原回归；禁止为演示RED撤回他人代码。后续在BOT cwd使用worker自有绝对scratch的TMPDIR/CARGO_TARGET_DIR，沿原命令，不借已发布binary替代新源码测试：

    cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::account::startup_history_tests::r20_ -- --nocapture
    cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::fills -- --nocapture
    cargo test --locked --offline --target-dir "$TARGET" --lib service::predict_fun::account -- --nocapture
    cargo test --locked --offline --target-dir "$TARGET" --bin btc5m_reconcile -- --nocapture

第一条是待新增两例的prefix过滤，必须核实实际2例而非0 passed；其余复用既有组。新测试不会作为第二个默认阶段；Implement自测后独立Validate沿同候选执行必要检查。参数名称若需局部调整，交接记录精确最终符号/argv，不增加D编号。每条记录cwd/argv/native exit及实际用例数；不因编译/安全/环境失败省略必需RED或GREEN。Design阶段上述业务命令均NOT_EXECUTED。

### R20.7 同源双制品、selector/pin同步点与回滚

需要同时重建交易`polymarket-toolkits`与`btc5m_reconcile`，沿已有发布报告 [原命令](../../../data/reports/2026-11-26-btc5m-rest-quota-parts-1-2-deploy/report.md) 中的构建记录，不新增构建方式：BOT cwd、worker scratch TMPDIR与独立TARGET，执行`cargo build --locked --offline --target-dir "$TARGET" --bin polymarket-toolkits --bin btc5m_reconcile`，沿原debug profile。保留构建命令原生exit及两个候选各自的hash/权限。两制品仅发布为本根因主题evidence下新的`candidate-r20/polymarket-toolkits`与`candidate-r20/btc5m_reconcile`；目录/文件已存在则不得覆盖，报告该冲突并选明确的新候选目录。不得覆盖原candidate-parts-1-2或其它旧制品。

身份闭包包括BOT HEAD、实际dirty/untracked源码、Cargo.toml/Cargo.lock、原LIVE_PATHS完整集合与本轮两修改文件及其SHA256、构建argv/profile/target、两binary SHA256/权限、RFC/SPEC/Design版本与hash。只读原public_identity/manifest算法或静态文件清单，不import local_signer触发凭据路径、不调用真实reader/signer。已有LIVE_PATHS同时包含两个修改文件与reconcile入口，成员无变化而内容hash必变；不得照抄旧source digest或将旧制品说成新候选。

精确同步点：`tools/predictfun/btc5m_control.py:55–56`的LIVE_BINARY/LIVE_BINARY_SHA256、`tools/predictfun/local_signer.py:29–31`的RECONCILE_BINARY/RECONCILE_SHA256。当前共同指向2026-11-26-btc5m-rest-quota-parts-1-2-deploy/evidence/candidate-parts-1-2。它们是当前生产选择器，本次算术Implement不改其文件、不改activation：候选manifest记录四个拟绑定path/hash，双消费者离线测试只在既有fixture边界用候选身份，不修改生产pin。真正重绑时必须由主控按另获部署授权一起更新四pin并冻结新source身份，绝不能新reader配旧live或反向混用；未重绑不能宣称运行链已升级。这是双消费者发布同步点而不是本轮额外部署阶段或恢复分支。

离线回滚为弃用本轮候选、保留旧制品与当前四pin；不能整体回退共享树。若以后获授权部署新候选，失败时先沿原stop/fail-closed入口停止，主控核对同源旧双制品后整体恢复绑定，不在线热换单个消费者、不删除guard/activation/seed/旧proof、不自动重启。旧代码可能继续拒绝非原子历史，安全拒绝优先于可用性。

### R20.8 不变项、交接与未决事项

不变项来自RFC/SPEC R20及原契约：settled全部成功回执/固定块/log/实际转账/金额费用核对、身份/原签名hash/venue ID/代币/市场与四exchange路由、分页/数量稳定/未知历史保护、预算/损失/敞口逐atoms阈值、10s request/receipt/generation新鲜度、原Final才能释放风险、sticky stop与fail-closed takeover。不得新增容差、忽略±1、补remaining、清零持仓或用市场终态代闭合。无凭据访问、场馆API、真实账户读、签名/POST/撤单/claim/转账、DB/guard/activation/调度/交易配置变更。

交接条件：本Design八项均明确且与来源R20一致，scoped git diff --check为0；后续Implement严格两路径及D20-01/02，报告在原根因report.md追加实现节并将必要原始证据置同主题evidence；同源双制品、source/binary身份及原生RED/GREEN、未测项齐备，结论仅IMPLEMENTED_PENDING_INDEPENDENT_VALIDATE，预建独立Validate给验收裁定。本卡不创建新卡、不另建任务镜像或结果报告。主控按真实parent链核对阶段产物，完成Design只释放原下游工程工作，不授予生产操作。

范围内设计open为空：只需上述定点修改，不需改调用点、settled接口、模块或closure。范围外仍未完成的是：真实remaining=1订单按原证明是否Final、当前账户能否fresh原生读取成功、以及旧OUTPUT_INVALID窗口恢复资格；它们不阻塞本算术Implement，却阻止声称账户已闭合/原脚本已能恢复/可重启。若实现中证明本算术目标必须扩大范围，先报告缺口与最小选项，由Pascal裁定，不自行解决这些独立目标。后续真实结果仅能来自另获授权的fresh原生读，fixture不替代。

<a id="r21"></a>
## R21：指定窗口下单前异常退出的受限恢复设计（2026-11-27，V1.20）

### R21.1 决策与来源

只允许原 `scripts/start-btc5m-live.sh` → `tools/predictfun/btc5m_launch.py` 的 `--auto-prepare` 在同一次启动准备中，给已经证明未到达业务/发送路径的唯一旧窗 `btc5m-live-4d0577d73dee4106` 增加进入原双读的资格。操作者仍须另获原授权；旧窗仍是 `INCOMPLETE`，不回 READY、不合成 Final/账务/零损失审计、不解除旧接管。不是用 `PROCESS_FAILED` 或空事件恢复所有异常退出，也不扩展 `btc5m_payout_recovery.known_ended` 的 `OUTPUT_INVALID` / child 0，或 §6.5 的 `UNSENT_EDGE`。历史证明不替代任何新读或运行期门禁。R20 的结算和 `HISTORY_NOT_CLOSED`/Final 不改。

精确上游：RFC V1.20 [§R21.1–R21.4](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r21)，SHA-256 `d862cd0f019a7da120947b7f050ea9e2236182e06a3a61a603d1304ac070dc68`；SPEC V1.20 [§R21.1–R21.6 / D21-01–07](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r21)，SHA-256 `0431677b12a2d7b724208019a7273a92f1a3fc714aaf8813dd331cb46d63b034`。T2 只读这些 T1 产物，主控解锁核对见卡 `t_74644667`；下文的文件、拒绝与副作用口径落实 SPEC，不新增生产授权。

### R21.2 冻结证据的权威、载入和绑定顺序

路径简称（均相对于 ROOT，源码另注明 BOT）：

- `E = data/reports/2026-11-27-btc5m-controlled-paper/evidence`；`R = E/btc5m-live-4d0577d73dee4106`；`A = E/launch-attempts/btc5m-live-4d0577d73dee4106`。
- `F = data/reports/2026-11-27-btc5m-fact-incomplete-stop/evidence`。[冻结 intake](../../../data/reports/2026-11-27-btc5m-fact-incomplete-stop/evidence/pre-send-exit-recovery-intake.json) 的原字节 SHA-256 为 `a98ce32fa6b45395ed79f1e46e7dbccfc95e8ce07099ffdf8f4ea2833456e729`；受身份覆盖的资格模块固定此摘要及下表路径角色。固定校验 `source_sha256` 路径集合：`R` 的 `started.json`、`ended.json`、`public-config.json`、`live-context.json`、`events.jsonl`、`run-log.txt`；`A` 的 `attempt-reserved.json`、`barrier-rotation.json`、`launch-dispatch.json`、`account-read-recovery.json`、`reconciliation-pass-1.json`、`reconciliation-pass-2.json`、`reconciliation.json`；`F` 的两份绑定（下表）。逐一验实际原始字节，不能任信 JSON 宣称的路径/摘要或 `checks=true`。额外的固定文件也按下表交叉绑定。保持原读文件大小/严格 JSON 限制；报告文件要是唯一、无链接的本地正规文件及预期路径，拒绝转义、别名、重复、截断或不一致。比较及摘要应来自同一份读取的字节，不采用先验 hash 后重开未经验证的内容。

| 顺序 | 权威及逐项校验（均是合取，失败即停） |
|---|---|
| 0. 原入口与实时旧窗 | `_main` 在原 `AccountLock` 内获取完整旧 guard，保留 `_check_old_guard`、`_old_activation`、命令行已有旧身份断言及 `guard._uri_matches`。旧 guard 的 `_id/schema_version/scope/state/run_id/risk_window_id/authorization_ref/candidate_digest/armed_at` 全部保留；`scope` 含固定 `venue/chain_id/account_mode/trading_address/signer_address` 和 `host`，原 `scope_id` 与 `ARMED` 必须成立。仅该旧 `run_id` 进入新分支；原候选中的显式 declared orders 仍须按原规则逐项相同。原错 run/旧身份不匹配仍拒绝，**另外真正符合旧分类的其他窗口**不被此单窗逻辑改判。 |
| 1. 唯一归档及元数据 | 保留 `_stopped_window` 的唯一旧 run 查找（`*/evidence/<run>/started.json`）；同样要求唯一 `*/evidence/launch-attempts/<run>/attempt-reserved.json`，两个目录必须恰是 `R`、`A`，不走无 seed 的 legacy scratch fallback。严格解码 `started/public/context/ended`，保留 `btc5m_live_events.check_metadata`，用 `candidate_digest(started)` 校验完整 `candidate_identity` 加 `public_config_identity`，并等于 guard/context/activation；旧 digest `dcd196c3a0bfd80bac619b48d57676783dcfe10fc8b8e7af1f48d24e794f7c0d`。旧 `run_id=risk_window_id`；授权引用取原 `R/live-context.json.authorization_ref` 并与 `started`/guard/activation/dispatch 一致，不复制成新授权；`started_at` `2026-11-27T06:17:16.121Z`、`deadline_at` `2026-11-28T06:17:16.121Z`、`unattended`、`signed-future-live` / `phase1_net_shares`。核对 `account_identity` 五字段、`asset_units`、`gas_policy`、`COLD_START_REFUSE`、`MANUAL_PAUSE` 及原风险参数/时窗；guard `armed_at` 符合旧窗时序及原非未来检查。旧 activation 使用 `_old_activation` 已读的同一原始字节，核对 [现行制品绑定](../../../data/reports/2026-11-27-btc5m-fact-incomplete-stop/evidence/context-root-production-binding.json) 的 `activation_sha256_unchanged`（`beb2fc8d07a82ee950484e24520a084f9e47225245f04703e27f43d95aee6f13`），以及 schema、account/risk/auth/digest/mode、not-before/deadline、gas policy、原 `takeover_ref` 字段及 `storage_binding`（deployment、database、collection、credential-env 名、endpoint 标识；不收集秘密）。`A/superseded-activation.json` 是前一窗，不是此旧窗的 activation。 |
| 2. 旧候选和原生因果 | [旧 `binding.json`](../../../data/reports/2026-11-27-btc5m-fact-incomplete-stop/evidence/closed-reread-bound-candidate/binding.json) SHA-256 `f1ca9f070ca46185c7ccb661f84b4abd271392e85bb4e1462b45b74d8f56d98e`：`started.candidate_identity` 与 `public_identity` 整体精确相等（`main_head` `08beb4d11092192f87a89352f32f0233c9cb9558`、`bot_head` `5616a56e8d7540783ebdc40d6245230f1a7729bb`、旧 `binary_sha256`、`files` 完整路径→摘要映射，无删减/额外项）。固定校验 `selected.polymarket-toolkits.path/sha256/mode`、`selected.btc5m_reconcile.path/sha256/mode`、`shell_entrypoint_sha256`，与原始文件字节交叉绑定；旧交易制品 `F/closed-reread-bound-candidate/polymarket-toolkits` SHA-256 `06954cb544d700c5c18933018aca949d897e67182c5a28668a2cb9b8834e8543`，reader 摘要见 §R21.6。旧来源证明使用旧绑定的全量身份（含 Cargo 和 `source_identity_sha256`），不要求当前工作树的**全部**成员仍等于旧身份；对支撑因果的已验证来源字节逐项核对：BOT `src/main.rs` `87d586b342e99ca9a7fab620cb62b96209d8a5b482c8f3cbb853c88651a79d3b`、`src/config/controlled_live.rs` `3f4b297a207c65207766d4ad961289bd6812b9bc7298c087d370eeb026138883`。旧 controller 来源以旧绑定中的 `files` 及原 `started` 核对（当前 controller 已重新绑定，不能拿当前字节替代旧身份）。同一入口 `scripts/start-btc5m-live.sh` 原 SHA-256 `d34fc27601941c242f3c9dce34c4b98c307b80c7de45891d0e4f89dbbf30cd66`。 |
| 3. 原调用、轮转与时序 | `A/attempt-reserved.json` 的 `run_id/reserved_utc/committed_budget_atoms/declared_orders/reconciliation_sha256/maximum_controller_invocations/automatic_retry` 原字段齐备，`maximum_controller_invocations=1`、`automatic_retry=false`。`A/barrier-rotation.json` 的 `previous_run_id=btc5m-live-6baf1ef8d6724dfb`，与 `A/barrier-before-rotation.json` 的原 `_id`/scope/`ARMED`/前窗 run 相符（该档案原 SHA-256 `8c495c297332114815286fbec6dea1f64b264c36851fcaa62fde3ff69d44ff51`，不是此次 CAS 输入），`new_run_id=R` 的旧 run ID、`deleted_count=1`、`readback_absent=true`。`A/launch-dispatch.json` 的 `dispatched_utc/launcher_pid/run_id/binary_sha256/deadline_at/operations_mode/controller_invocations/automatic_retry` 与原顺序、run/旧制品一致：PID 为原正整数、一次调用、无重试。用原 `controller_arguments` 的固定 argv 语法逐 token 核对 `--mode`、`--config`（`A/public-config.json`）、`--run-id`、`--predict-budget-confirmation`（链/交易地址/模式）、原公开 `--predict-rpc-url`、`--live-contract`、`--operations-mode`、`--risk-window-id`、`--authorization-ref`、`--deadline-at`、有序 `--predict-reconciled-order`；无未识别、额外重复 flag 或第二次调度。`reserved_utc`、`dispatched_utc` 和旧窗时间按旧 launcher 的毫秒格式对齐，不把 `started_at` 的逻辑窗口起点当作进程真实启动时刻；完整旧第二读须在 reserve/dispatch 前。原 `btc5m_control` 固定子参数的 manifest 是 `R/live-context.json`，不是 dispatch JSON 中任意可选的 child argv；按原 `--controlled-live-manifest` 构造与 UTC+08:00 日期、run 和固定入口证据根闭合。 |
| 4. 异常退出证明及审计边界 | 固定旧 `started`/原调用与 §R21.3 的原生因果先成立；只接受原 `run-log.txt` 52 字节、同摘要、唯一 tagged `[stderr] Error: CONTROLLED_MODE: LIVE_CONTEXT_PATH`；尾字节为原 native LF 与 `append_run_log` 再加的 LF（`\n\n`），不可 `strip`、行匹配代替原字节比较。`events.jsonl` 须存在且恰 0 字节。`ended` 原 schema `btc5m-controlled-live.v1`、旧 run、`exit_facts={stop_reason:PROCESS_FAILED, launcher_exit:1, child_returncode:1, child_signal:null, forced_cleanup:false}`（严格类型），三项 `audit/cash/execution_complete=false`、`final_accounting/final_event_seq/incomplete_detail=null`、`incomplete_reason=AUDIT_UNAVAILABLE`、`takeover_required=true`。任何许可/ACK、签名发送迹象、未知提交、晚到成交、附加日志/事件、材料缺失或冲突均 NO-GO；没有匹配到证据不是“证明没有发送”。 |
| 5. 旧 C0 与完整声明 | 唯一 C0 权威是经旧候选 digest 认证的 `R/public-config.json.controlled_run.budget_usdt="80.760100000000000001"`，按原 `_anchor_budget_atoms`/同等原子规则得 `80760100000000000001` USDT atoms。`A/account-read-config.json`（原首读）与 `A/public-config.json`（原次读）都必须与 run config 原字节相同（SHA `04f0d01e1abc9ceb42687bc4041a2afb6403ed998af5e507e4f879c938424ff6`）；seed 预算、来源 proof `next_budget_atoms` 和旧现金等式相符。该失败窗的 C0 **不作**成本/损益调整，也不从这次余额推断。`A/attempt-reserved.json.declared_orders` 原形固定 25 个唯一合法 hash，等于 `launch-dispatch` 的同序声明以及旧两读和汇总中的 `reconciliation.declared_orders`；不排序、去重、追加、删改或代入空声明。来源 proof 用 `window_order_hashes` 交叉核对旧声明的后 8 项，前 17 项对上前窗 seed 的 `declared_orders`（`E/launch-attempts/btc5m-live-6baf1ef8d6724dfb/attempt-reserved.json`，SHA `7d834efcb31b2f640da05cf8a33292095266a0b5b9a59aba352008a0d1e95276`）；不是把前窗新订单再追加一次。 |
| 6. 两次旧读与汇总 | `A/account-read-recovery.json` 的 `old_run_id` 是原轮转前窗；`fresh_read_sha256` 按序绑定两份 `reconciliation-pass-{1,2}.json` 原字节，`expected_history` 交叉核对两类完整多重集；seed 的 `reconciliation_sha256` 核对 `A/reconciliation.json` 原字节。proof 中前窗经济事实不是本次失败窗的 Final。核对 reader pin、`btc5m-reconciliation-read.v2` / `venue=predict_fun`、同一固定原账户（原地址校验支持原生大小写拼写；不改原件）、`read_only=true`、`reconciliation.complete=true/positions_match_history=true`、`account.pagination_complete=true/positions_explained=true`、显式 `open_orders=[]`/`positions=[]`、Gas 门、两类列表完整及 `collateral_atoms=C0+Σ confirmed claim_atoms`。历史时间参照原 seed/窗口开端和原 `MAX_RECONCILIATION_AGE_SECONDS=900`，不是今天；旧 observation `started_at/finished_at` 与 chain/anchor/块范围完整，按 `first.start ≤ first.finish ≤ second.start ≤ second.finish ≤ reserved_utc ≤ dispatched_utc` 核对，汇总顶层 `finished_at` 等于 pass 2 的 observation，移除该附加键后是 pass 2 的投影。历史两读各自完整且 `_account_facts` 规范化业务事实相同，完整 `claimed_win` / `settled_zero` 多重集与汇总相同。无独立旧 native exit 文件时，仅由原 pinned 输出、proof 哈希、seed/dispatch 及原 anchored `prepare_account` 两次只接受 exit 0 后才交接的成功链证明，不补造进程退出记录。 |

原外层调用的交叉证据为 `E/wrapper/20261127T141559-2447-13708-btc5m-auth-20261127141559-1795760159667967068-e9ef582f/dispatch.json`（SHA `5bd1cd098de01cdd73bd9011cd68752bc17de79994d61a0ae61117fc0001e05a`）：`cwd`/argv 绑定原 venv/launcher、原配置模板、`--auto-prepare`/`unattended`、旧授权引用，`pid` 与 `A/launch-dispatch.json.launcher_pid` 相同，wrapper 时间先于原两读与 controller 调度。只读核对原调用，不重放 Shell；wrapper 记录本身不证明子进程次数或未发送。

### R21.3 下单前因果如何成立

旧制品的实际 SHA、原 dispatch 的模式/参数/规范 context 路径及 `started` 全身份，和相同已验证源码配对。BOT `src/main.rs::main` 先 `Cli::try_parse` / `controlled_run`，随后 `read_live_context(...)?`；BOT `src/config/controlled_live.rs::read_live_context` 先比较 `run.live` 及 `live_manifest_path`（由编译时 `CARGO_MANIFEST_DIR`、UTC+08:00 日期和旧 run 导出固定路径），错即 `LIVE_CONTEXT_PATH`，**早于** `require_control_pipe`、读取 activation/manifest、加载业务配置、处理账户、签名和 `bot::run`；错误在 `?` 返回，无交易路径/permit/ACK/POST。原本传入的是符合 Python 固定构造的路径；不是把任意错误路径认作可恢复。

保留 [t_6b2c9b97 / run 4179 独立验收](../../../data/reports/2026-11-27-btc5m-fact-incomplete-stop/evidence/context-root-fixed-candidate/validation.md) SHA-256 `c4147bc64ac4dc6e587bb966ba79a83ec49f42e3bf392416de9dc981f64189fc`，按已钉住的 [制品绑定](../../../data/reports/2026-11-27-btc5m-fact-incomplete-stop/evidence/context-root-production-binding.json) SHA-256 `3d0921d3ee2eb609276c1b87c996446b5eec9f144dcb63cd17543d22bea78e6a` 核对旧/新实际字节、`independent_offline_validate` 及 `native_probe.cases`。原探针证明旧制品+规范路径 exit 1 / `LIVE_CONTEXT_PATH`，新制品+规范路径 exit 1 / `CONTROL_CHANNEL`，新制品+故意错路径 exit 1 / `LIVE_CONTEXT_PATH`；不是对旧生产进程的 syscall 追踪，也不是当前账户或启动验证。使用旧证据与旧控制流的交集，不能由日志独断，不能以新制品修好反推历史。运行时只核对冻结原件和已绑定的独立结果，不重跑历史交易制品；因果、字节来源或无后续业务路径的证据链不成立即 NO-GO，不调用 fresh reader。

### R21.4 原双读与原交接顺序

1. `_main` 在原账户锁下完成 §R21.2–3。只产生内部资格 `PRE_SEND_EXIT`，提供 `orders`、不变 `budget_atoms`、旧完整两类多重集及证据摘要引用；与旧 Final/账务对象分离。调用方若显式传入不等于原顺序的 `--declared-order`，仍拒绝。锁、旧 guard、旧 activation、来源证明或声明拒绝均发生在第一个 fresh reader 之前。
2. `prepare_account` 把该类别放入原 anchored 路径，不走普通首读 exit 4 / 从余额锚定的分支。保持同一个 config 预算值和同序 25 条声明，从 `account-read-config.json` 到第二份 `public-config.json` 皆为旧 C0；使用 `control.local_signer.reconcile_account` 原 pin，产生两份不同输出 `reconciliation-pass-1.json`/`-2.json`。没有额外人工轮次、缓存复用、并行、补读或重试。每次原生 exit 0、read-only、完整/固定账户、分页、历史解释与 Gas 门；保留 `_cash_snapshot(..., require_complete=True)`，并在新类额外要求**显式**空 `positions` 和 `open_orders`、两类完整列表齐备、实际是本轮独立采样（调用绑定/输出文件、时序和原 freshness 各自成立）。第二读在第一读通过后开始；允许不同采样块/时间，不以其改变当作账户事实变化，不能用复制第一读应付第二读。
3. 每读各自精确检查 `collateral_atoms == old_C0 + Σ confirmed claimed_win.claim_atoms`、Gas `>= 2000000000000000` BNB atoms，及完整 `claimed_win`、`settled_zero` 分别与旧锚的多重集相同。按整条记录 canonical bytes 比较、排序但保留重数；空缺/null/类型错、新增/删除/重复增量/字段改写（含净额相同）拒绝，唯允许排列变化；有序声明不适用此排列规则。不要求 fresh Gas 等于历史读的 Gas，但两次 fresh 的 Gas、现金及 `_account_facts` 的全量业务事实须彼此相同；`positions_explained` 单独必为真。首读任何失败时不启动第二读。次读通过本读验证后才比较两次 `_account_facts`。
4. 只在新 attempt 内用原 `live._create_file` 独占写 `pre-send-exit-recovery.json`（指定旧 run/risk/auth/digest、intake/旧制品/原件与旧两读摘要、旧 C0、原声明、两次 fresh 输出按序摘要）；沿原写 `reconciliation.json` 并在 `prepare_account` 和 `launch` 保留 `preflight`。该证明只记录对账资格和读数，后面失败时已创建的新 attempt 文件可能留存，不能将其解释为 rotation/dispatch 或旧 audit COMPLETE。
5. 原 `launch` 复验 public config/reconciliation、部署候选与原授权/模式/风控范围，`read_barrier` 以整个旧 guard 与锁下快照比较，`guard.validate_activation` 校验新 activation/context，保存 seed。原 `activate` 再比锁下旧 activation **原字节**，存 `superseded-activation.json`，暂存/校验 `next-activation.json`，`os.replace` 原子发布，目录同步并读回 exact bytes。activation 通过才调用 `rotate`：保存 `barrier-before-rotation`，以**完整旧 record**（不只 `_id`/state/run）`delete_one(record)`，要求 `deleted_count=1`，再以原 scope `_id` 读回不存在，然后写 `barrier-rotation`。按原顺序写 `launch-dispatch` 并单次移交 `dispatch` → `btc5m_control.run`；launcher 在 dispatch 才放原 `AccountLock`，controller 接手重新获取同账户锁及原 guard/activation 门，不能假定两个锁持有者的交接无间隔；不得只因调用返回就宣称 child 或实盘成功。

### R21.5 拒绝面、次数与可观察副作用

矩阵计数为 **本次**尝试，不计旧归档或更早已发生的 guard 写入；读数为调用原 native reader 边界次数，原 signer 前置失败时 native 进程实际启动可更少，另行记录。`P` 为本次 activation 是否已发布，`C` 为旧 guard `delete_one` 次数（不是读 guard 次数），`D/B` 为 controller 交接/新 child 次数。`main` 按现行规则输出 `REFUSED_NO_RETRY` 或 `STOPPED_NO_RETRY`；拒绝时 Python CLI exit 1，历史 replay 的 exit 4 专指原诊断包装 `_stopped_window` 的旧证据结果，不是新增 CLI 码。保留原 signer/controller/guard 的现有脱敏 reason；不吞原拒绝或将失败改健康。

| 首个失败阶段 | 既有拒绝边界 / 期望 reason | 读 / P / C / D/B |
|---|---|---|
| parser、重复 run/窗、部署/参数、锁、首读 guard、旧 activation/storage | 原码；如 `BAD_ARGUMENTS`、`DUPLICATE_RUN`/`DUPLICATE_WINDOW`、`CANDIDATE_IDENTITY`、`UNEXPECTED_BARRIER`/`UNEXPECTED_ACTIVATION`/`STORAGE_BINDING`；保留 guard 自有码及严格结构异常的原 `LAUNCH_PREPARATION_FAILED` 出口 | 0 / 0 / 0 / 0/0 |
| 历史资格：缺/重复旧目录；旧身份/制品/源/因果/日志/退出不符；旧种子/C0/读出/声明不闭合 | `HISTORY_MISSING_OR_AMBIGUOUS`（归档选择），`HISTORY_IDENTITY`（身份/冻结字节/启动退出因果），有绑定材料但旧账务证明不闭合走 `HISTORY_REQUIRES_TAKEOVER`；显式声明不匹配保留 `DECLARED_ORDERS_MISMATCH`。若篡改同时触发 hash 不符，以先到达的摘要门拒绝 | 0 / 0 / 0 / 0/0 |
| 首/次新读失败（含准备该读前的本地 IO） | native 非 0 / 不完整 `RECONCILIATION_NOT_COMPLETE`，原 signer failure reason 原样；形状/身份/声明/分页/非显式空仓挂单 `RECONCILIATION_FACTS`，过时 `STALE_RECONCILIATION`，Gas/不可用现金 `CASH_OR_GAS_UNAVAILABLE`，差 1 atom `CASH_BUDGET_MISMATCH`，历史多重集变更 `HISTORY_REQUIRES_TAKEOVER`，两读业务事实差 `RECONCILIATION_DRIFT`；按原通用 IO 错误出口 | 到达首次读边界仅 1；到达次读边界仅 2（此前本地失败则截断）/ 0 / 0 / 0/0 |
| 双读后 proof/seed/preflight、全 guard 再读或新 activation/context 校验；旧 activation 字节漂移 | 原 IO/preflight/guard 码；`BARRIER_DRIFT`（整份再读不同）、`UNEXPECTED_BARRIER`（目标不符）、`ACTIVATION_DRIFT`（发布前旧字节不同） | 2 / 0 / 0 / 0/0 |
| activation 暂存读回失败 / replace 未发生 | `ACTIVATION_WRITE`（字节校验失败）或原 IO `LAUNCH_PREPARATION_FAILED`；旧 activation 保持，新 attempt 可有暂存 | 2 / 0 / 0 / 0/0 |
| replace 调用结果不明，或已 replace 但 fsync/读回失败 | `ACTIVATION_WRITE` 或原 IO exit；如已 replace 则已经发布，durability/读回状态按证据分别记已发生/未知；不触达 CAS | 2 / 可能 1 / 0 / 0/0 |
| 已发布，CAS 前证据写失败 / CAS miss / delete 结果未知 / delete 成功但读回失败或仍有 guard | 原 IO/driver `LAUNCH_PREPARATION_FAILED` 或 `BARRIER_ROTATION`（计数非 1 / 读到 guard）。写 CAS 前证据失败时 C=0；一旦调用 delete 则 C=1，分别保留「未删」「结果不明」「已删但复验未通过」事实；`deleted_count!=1` 短路不读回 | 2 / 1 / 0 或 1 / 0/0 |
| 已发布且 CAS/读回成功，随后轮转或 dispatch 证据写失败 | 原 IO 出口，旧 guard 已删除且曾读回不存在，不能改报“没有写入”；未发生交接 | 2 / 1 / 1 / 0/0 |
| 全部门禁通过；交接内部若 controller 拒绝/失败 | 到达 `dispatch` 仅一次；controller/child 结果照原契约记录，controller 可在新 child 前拒绝或在 child 启动后报错；不补调用 | 2 / 1 / 1 / 1/≤1 |

旧目录/终态永不写；失败停止后继动作，不做第二次 activation/CAS/controller，也不自动回滚、清 guard 或重启。全 guard 再读之后仍可能并发漂移；发布后 CAS miss 是正确的拒绝而不是无副作用，不能宣称本地文件和 Mongo 是跨系统原子事务。原 `retryWrites=False`、接管和原 loss latch/风险阈值继续生效。

### R21.6 T3 唯一文件 allowlist、G3 与候选身份闭包

下表路径均以 BOT 为根；仅主控另行批准 T3 后可改，不是 T2 写入许可。R21 不能把现存 dirty delta 当成自己改动，进入 T3 时先冻结原 HEAD/dirty/untracked 及差异基线，逐项归责。不得整仓 checkout/reset 或借修 R21 安全门扩大范围。

| 路径 | 唯一允许变化 |
|---|---|
| `tools/predictfun/btc5m_pre_send_exit_recovery.py`（新增） | 纯资格 `qualify`、完整多重集验证 `fresh_history_matches`；固定旧 run/路径角色和 intake 摘要，消费只读证据字节、旧 guard/activation/账户快照和显式历史时钟，返回只给启动准备使用的锚和摘要或类型化拒绝。对大制品可消费 launcher 从固定路径流式算得的字节摘要/文件属性；证据文件的 JSON/哈希和语义校验在纯叶，不引入 DB/凭据/网络/子进程/写盘/CLI，也不 import launcher/controller。 |
| `tools/predictfun/btc5m_launch.py` | 保留 `_main`/`_stopped_window` 的原锁、旧绑定与原元数据核验；仅对已选定旧 run 在旧 `audit_complete/known_ended` 判定前分派到新叶（共享身份检查仍先执行）；以原安全文件读取边界提供唯一归档/固定来源字节及 `_main` 已验证的 `old_bytes`，不得对其他 run 广撒读文件。无旧 activation/guard 快照不取得新资格；不改其他旧分类的输入/返回。`prepare_account` 只增加此内部 `kind` 的同锚条件、每读的精确事实/历史断言、原新 attempt 证明出口；接线复用 `_cash_snapshot`/`_account_facts`，不移动 `launch`/`activate`/`rotate`/`dispatch`、不重写循环或 `main` 公共错误面。 |
| `tools/predictfun/btc5m_control.py` | **只**在实际 `LIVE_PATHS` 增加新纯叶和新 colocate 测试叶；不改 selector/pin、reader、child、守护或清理。 |
| `tools/predictfun/tests/test_btc5m_pre_send_exit_recovery.py`（新增） | D21-01–07 定向 fixture/原入口、矩阵参数化及消费者断言；只允许隔离目录中的读写和外部替身，原件保持不变。 |
| `tools/predictfun/tests/test_btc5m_control.py` | 只修必要的 `ControlledLiveSupervisorTests.test_deployed_identity_reaches_original_signed_dispatch_and_fixed_manifest` 和 `test_actual_live_public_identity_covers_upstream_and_loaded_files` 的**当前**身份集合/计数及 R21 delta 断言；保留源清单保护、原真实 `public_identity` 和原 dispatch、历史 digest/成员/旧制品断言与 pin。 |

§6.5 G3 按实读基线：`btc5m_launch.py` 1341 行（1201–2400，受控扩张），`btc5m_control.py` 2310 行（同档，只增清单），`tests/test_btc5m_control.py` 2536 行（架构例外，只作机械迁移，不承载新增业务矩阵）。先用新测试把旧路径钉红，再把**本类**纯资格独立成叶、接最窄 launcher 分支，最后闭合身份和原消费者。所有新文件 ≤1200 行；不移动或重写其他恢复分支，不增接线之外的 launcher 职责。若新增证明必须外溢到 controller/guard、现有文件跨档或需额外可写路径，先回主控；不借 G3 做全 launcher 提取或其他架构改修。

实际 `btc5m_control.public_identity({}, live=True)` 取主/子仓 HEAD、真实 `LIVE_BINARY` 字节及 pin，`files` 是函数内固定成员与 `LIVE_PATHS` 的去重并集的实际字节 SHA（包括 dirty、新文件，不是只枚举 Git）。当前已包含 launcher/controller 和 `test_btc5m_control.py`，不重复加；新叶路径和新测试路径各添一次。以冻结 96 成员基线为起点，仅增加这两条则候选为 98；两处当前固定 96 断言修订时，**同时**校验精确新增集合、既有成员无移除及其非 allowlist 的 SHA 不变，不能只改数字。测试中 `added` 与历次快照的 set difference/changed partition 必须区分历史对历史与当前对历史：两新叶验证为当前新增成员，当前比较仍对 `btc5m_launch.py`、`btc5m_control.py` 及本测试文件的 R21 字节变化做精确归责（若该路径已在原差异集合内，不重复计）；原历史断言包括 57/65 等历史数量及旧 hash 不变。主/子实际 HEAD 与五件 T3 文件摘要须另立候选记录，不在自包含测试文件内写它自己的最终摘要。`_main` 的前置身份门与 `launch` 再取身份，经 `candidate_digest` 进入新 activation/context；`btc5m_control.run` 的 signed-live 路径同样产生 `started.candidate_identity` 和 `--controlled-live-manifest`。用真实消费者验证两端 digest 成立，不伪造 identity 或修改旧候选 digest 来求绿。T3/Validate 记录最终实际集合/数量/哈希与前后基线。

制品不重编/不覆盖：当前 `LIVE_BINARY` 对应 `F/context-root-fixed-candidate/polymarket-toolkits` SHA-256 `66f1286dae49bfc9b4ce2d7e66897c42d1034d20cccd341bfeac8f65d3482f21`；`local_signer.RECONCILE_BINARY` 对应 `F/closed-reread-bound-candidate/btc5m_reconcile` SHA-256 `178b251f0e23fdbc6a282471418b75aeecccc20a155ecbce316bd7c23b259f08`。两者 path/SHA 四 pin、权限、已通过绑定和旧 trade 文件都不改；本轮只拟更新 Python 源身份，不把旧冻结 binding 说成新 R21 候选。不得改外层 Shell、Rust、`local_signer`、events/guard/DB 接口或 schema、依赖、策略/参数/账户/风控、历史文件；不加入口、服务、审批、自动重启或额外人工对账。

### R21.7 离线 RED/GREEN 与独立 Validate

原件只读，复制到 `tmp_path` 再做故障注入；固定证据摘要始终对真正归档，不能为了让篡改样本通过改生产锚或 stub 历史资格。若真实副本一改就先被摘要拒绝，测试应断言该优先级，另用隔离的已绑定输入在纯资格层直测字段/因果反例（不修改原件、真实 parser/main 正例不得跳过摘要）。复用 `tests/test_btc5m_launch.py::native_main` 的原真实 parser/lock/guard/controller 模式；替换 Mongo 客户端/secret source、两次 native reader 边界（各自返回 exit/写实际替身原生输出）、child `popen`（及 sandbox 时钟/路径、合成 child 输出），正例不替换 `_stopped_window`、`prepare_account`、`launch`、CAS filter、activation 发布、`public_identity`、controller parser。必要的旧 raw activation fixture 必须来自受控的原公共 activation 字节并验冻结 SHA，不拼造旧 guard 之外的终态；旧活动 guard 用测试存储提供原 schema 的匹配快照，不能访问生产；旧 source pin 不由测试重新生成。新 attempt 的真实文件操作限隔离目录（包括 lock/activation）；不得访问真实 keyring、Mongo、网络、原账户、制品执行路径或交易入口。

旧 activation fixture 不依赖当前 selector 下的生产 activation 文件。若无事先保存的原字节副本，可在测试临时目录按旧 `launch` 的 canonical 序列化从公开原件重放其**字节构造**（不调用 launcher/activation）：本窗 `R/live-context.json` 提供 auth/risk/account/mode/digest、started→not-before/deadline/gas；`A/superseded-activation.json` 只提供沿用的原 `storage_binding`（前窗文件 SHA `70b61dba63eaa16b23dcfa8fe0adad062315be725bd24521d55b4c4f30793d5b`），wrapper 未传 `takeover_ref`，原 `_main` 取本窗授权引用，序列化用 `btc5m-live-activation/1` 及原 LF。只有产出与冻结 `activation_sha256_unchanged` **逐字节摘要一致**才可用于正例；不同即报告证据缺口，不能用仿造摘要、跳过检查或读写实时 activation 兜底。这不是补造历史 activation 或终态。

| SPEC | 实现后的 pytest 节点（同属 `tools/predictfun/tests/test_btc5m_pre_send_exit_recovery.py`） | 证伪断言 |
|---|---|---|
| D21-01 | `test_frozen_window_reaches_original_main_once` | 先同一真实 fixture 在旧 `_stopped_window` 记录 `HISTORY_IDENTITY`、诊断 replay exit 4（旧 CLI 拒绝 exit 1）；将候选成功断言跑旧实现应 RED，要与缺 fixture/依赖等基础故障区分。候选 GREEN 经真实 parser/main，原两次读调用各读取自己的输出、两次从首次起使用原 C0 与原 25 条顺序；真实 activation 发布/读回、全 guard CAS/读回、原 controller/假 child 各一次。旧 `ended`/events/hash 和所有源证据前后相同。 |
| D21-02 | `test_refuses_changed_window_or_exit_before_reads` | wrong run/risk/auth/account/digest、缺/重复归档、错误二进制/源码、尾 LF 截断/额外日志、追加 event、signal/forced_cleanup、permit/ACK、未知提交/晚到成交；即使提供相同余额仍 0/0/0/0/0，无旧 final。其他合法旧分类由 D21-07 验证。 |
| D21-03 | `test_refuses_changed_seed_and_historical_reads_before_reads` | 原轮转前后 run/删除计数/读回、dispatch argv/重复调用/retry、错误 seed/cash/config、`reconciliation_sha256`、proof 双哈希次序、旧读/汇总时序与 C0/声明、缺/改/重排声明。0/0/0/0/0；历史双读当真仅作基线，不能计作 fresh。 |
| D21-04 | `test_each_fresh_read_fails_closed` | 首/次 native 非 0（含 4）、不完整/不新鲜/重复读、错地址/声明/分页/解释、任一挂单/持仓非空或缺/null、Gas 低、正负 1 atom；分别只调用 1/2 次，发布/CAS/controller/child 皆 0，不补读。 |
| D21-05 | `test_exact_fresh_history_and_account_drift` | 保持足额但改第二读 Gas 等业务事实；两读同样出现未知/删除/重复/改写历史或等额抵销，按 §R21.5 分别停在第 1/2 读；两类原全量仅重排且各自产生新鲜采样则通过。 |
| D21-06 | `test_original_handoff_failures_report_reached_side_effects` | 锁、旧 guard/activation 错；读后全快照（含 host/armed_at）漂移及 activation 字节漂移；暂存/replace/读回失败；发布后 CAS miss/异常、删除成功后读回有 guard 或异常、证据写失败。逐项记录 §R21.5 次数和实际 activation/guard 状态；CAS 注入时真实 filter 必须等于原完整快照；释放顺序正确、无二次操作或 child。 |
| D21-07 | `test_presend_branch_does_not_claim_other_windows` + 下列原离线回归 | `HEALTHY`/`CASH_PENDING`、`UNFILLED_ORDER`/`FILLED_INVENTORY`、`UNSENT_EDGE`（须旧 COMPLETE audit）、原 `PAYOUT_AUDIT`（含 `OUTPUT_INVALID`/child 0）、`ACCOUNT_READ`、`EXECUTION_AUDIT` 原接受/拒绝及原副作用；未知提交、晚到成交、loss latch、风险阈值按原测试保持拒绝。不能用新 helper 的未命中替代原路径回归。 |

后续执行环境：项目 `ROOT/.venv/bin/python -B -m pytest -p no:cacheprovider -q`；工作目录为 BOT 或按原 fixture 目录结构布置的隔离 BOT，清 `PYTHONPATH/PYTHONHOME`、`TMPDIR` 指当前 worker scratch；报告原件发现沿现有 fixture 的 `BTC5M_TEST_PROJECT_ROOT=ROOT`，只读，临时 guard/activation/新 attempt 与假服务不落到真实 ROOT。先对新测试文件跑上述节点；固定身份入口为 `tools/predictfun/tests/test_btc5m_control.py::ControlledLiveSupervisorTests::test_deployed_identity_reaches_original_signed_dispatch_and_fixed_manifest` 和 `::ControlledLiveSupervisorTests::test_actual_live_public_identity_covers_upstream_and_loaded_files`。原离线 launcher 回归入口为 `tools/predictfun/tests/` 下 `test_btc5m_launch.py`、`test_btc5m_takeover.py`、`test_btc5m_payout_recovery.py`、`test_btc5m_account_recovery.py`、`test_btc5m_read_unavailable_recovery.py`、`test_btc5m_settled_inventory_recovery.py`；以 `test_other_stopped_windows_keep_their_takeover_refusal`、`test_m123_full_barrier_cas_preserves_concurrent_drift`、`test_unsent_edge_recovers_with_two_reads_then_one_rotation`、`test_original_payout_audit_prefix_prepares_only_new_window`、`test_execution_frozen_stop_native_main_prepares_new_window`、`test_real_account_stop_prepares_new_window_only_after_both_complete_reads` 与各自原反例为定位点。补原风险/未知提交：`test_btc5m_parameterization.py::test_loss_threshold_is_the_runs_own_frozen_value` 及 `test_btc5m_live_events.py` 中的 `test_final_send_still_requires_ack_unstopped_unlatched_prefix` / `test_unknown_prior_order_is_not_erased_by_later_not_submitted`。实际运行前核对选定节点的假外部边界，不盲跑含真实 native/网络的同文件其它项，不替换或放宽必需旧回归。对基线已有不绿的项，记录同输入的基线结果与本次增量，不改不相关资产/用例以求绿。

### R21.8 交付与上线边界

Implement 若获主控批准，保留真实 RED、正例 GREEN、变异矩阵、精确 allowlist/G3、候选身份及原业务回归证据，不能自签 PASS。独立 Validate 对最终候选**自行执行**受影响的新、旧节点，按 D21-01–07 逐项提供输入/故障点、拒绝阶段/原因、native 与 CLI exit、两次调用输入及次数、实际 P/C/读回/D/B、原证据前后哈希、候选 HEAD/真实工作树成员/哈希和 argv/cwd；疑义或必需用例不能执行记 NOT_EXECUTED 并不签通过，不绕工具拒绝。旧原生探针和历史诊断只作证据，不作为本轮执行或验收。

本次交付只有 Design 文档及静态核对，无交易/账户代码、launcher、Mongo、activation、网络、构建、pytest、commit/push；没有创造新的启动许可。后续离线候选如不通过则不采用，保留既有绑定、旧 stop/guard/activation 和接管，不在共享树整体回退；如果以后单独获准部署，仍须原授权和原入口按当前身份做 fresh 双读及原 Handoff。Design、Implement 或离线 Validate 通过均不证明账户已核清、guard 可撤或生产可启动；实盘状态 **HOLD**。

<a id="r22"></a>

## R22：当前 run 持仓差异的 120 秒有界复核（2026-11-28，V1.30）

**T2 仅裁定设计合同；签收与模型实证以看板为准。** V1.22 是 run 4205 fallback 留下的未签候选；后续失败记录保留。运行时以 Broker 提交的本 run 观测锚、同 lane 两段有界现金流水 census 及同 tx 的 condition/token/Q/P 兑付腿为证。补证是历史只读观察，不是旧 run 的生产资格、provider SLA 或全局共识证明；历史样本不回填、不入库。基线 ROOT `a72fb64567b4d446372285e4f3c12c1af65adb23`、BOT `f80214c4247813729a13025d7e7c267f6606ff43`；保留 §R22.5 所列已有 dirty。对照 [RFC §R22](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r22)、[SPEC §R22](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r22)、[归因报告 §1–3](../../../data/reports/2026-11-28-btc5m-inventory-reconciliation/report.md) 及 [r22-bsc-payout-projection.json](../../../data/reports/2026-11-28-btc5m-inventory-reconciliation/evidence/r22-bsc-payout-projection.json)。报告的 2.680s 是两次观察的间隔，不是 API 延迟、独立兑付回执或旧 run 的恢复资格。R3、R16 和启动/接管不改；不新增交易/资金权限、历史水位、可调项或运行入口。

**R22 最终范围（2026-11-28，按 Pascal 裁定）：** 只支持一个可唯一归属的目标结算恢复。允许保留一个已证实的组合：目标派彩在 A 段已证明，C 段最多另有一笔同批可独立核销的派彩，每笔有独立完整证据；已证且已应用的原成交现金腿仍逐笔核对。A 段出现独立新派彩、C 段超出这个组合、第二处结算持仓差异，或另有不同目标的 R16 现金等待与 R22 重叠，均不支持自动恢复：已确认超范围走原保护性硬停，不在本批做部分核销、不发可交易凭证、不新增风险；不可读、缺证及已有更早硬停仍走原分类和首因。原 R3 优先级和原 R16 单独行为不变。硬停后仅复用原安全收尾，能按原路径证实的事实可如实记账；未闭合则如实留作待对账，不新增停后恢复或补证流程。完成这一范围并经独立验收即收口，不再扩展结算组合。

### R22.1 原生产路径与唯一候选入口

1. **适配器已有：** `account.rs::ChainRead::{position,position_balance}` 校验 token 路由后取同 owner ERC-1155 链量；`position` 把 REST/链不等变成原 `positions / INVENTORY_MISMATCH`。`account/runtime_claims.rs::read_runtime_account_observation` 保留完整 `/positions`→原全页 history/matches、并行 `/account`、open orders、chain、抵押/签名绑定和所有 position proof，及原腿错误优先级。仅受控 runtime 用 `position_balance` 累积同次事实（每 token 的 REST 和链量、绑定路由、block），其他调用仍用严格 `position`。拿全批后才能判断恰一个 `REST=Q>0 / 链=0`；第二差异、块/身份/route 矛盾、缺页及反方向均不得吞掉。普通启动/legacy 返回及正常快路径语义不变。**锚候选不等于可信锚：** adapter 只把 `ChainRead` 保留的 hash（`account.rs:217–247`）与该批固定块等事实暂存至 §R22.1(5) 单批作用域；可信 `A0` 只存 Broker 当前受控 run，按 §R22.2/§R22.4 提交，不进公共结果或持久层。
2. **新私有分流：** 适配器在 runtime 出口用 crate 内部 typed marker 携带同次待裁决事实，不进入 `RuntimeAccountObservation` 成功分支；可用既有 `anyhow::Result` 的类型承载，在 `account_read_error` 映射及 Gate 成功/失败记录前分支，Broker 必须在 `account_failure_reason`/`public_account_error` 前消费，不用错误文案、公共 `VenueError` 或 schema 表达。marker 另带同批 `{block_number, block_hash, timestamp, collateral_atoms}`、所用 `Anchor` 及 §R22.2 的 `CashProof`/`ProofUnavailable`；`PayoutRedemption`/ERC-1155/ERC-20 事件的本地解码（alloy `sol!`，无新依赖）只在 `account/runtime_claims.rs` 定义。缺失结果不能靠 `official_settlement` 的 `None` 判断：`startup_history.rs:517–555` 同样把身份矛盾、缺字段和不确认收成 `None`。针对这一目标须取 `settlement_market` 原始当前轮次，由 `live_accounting.rs::apply_official_result` 共用的只读裁决核 `same_round`、原 `settle_from_facts`、配对 token、截止/报价/官方事实及修订；正常未发布须可证，不能把 verdict 不明作为等待。R3 独占其目标官方重试时，额外复核不调用该目标官方接口；仅可消费该原批本次已证事实，不借缓存跨批。
3. **Broker 才裁决准入：** `live.rs::check_runtime_account` 原 State→锁外账户批→State；冻结并重核 next-attempt、执行代、当前 Closed 批、baseline、已记 claims/pending/outcome、账务和风险围栏。`claims::closed_inventory` 的净额存在、Closed 和预留零只是入口索引，不代替原 `Accepted` 订单/venue ID/签名、Final 完整页/成交/费用限域、完整 watermark、`net_cash`/`net_inventory` 全已应用的证明。复用 `apply_snapshot_detailed`、`closed_execution` 接受的已核读代及 `with_runtime_claim_read_fence`；若原 sync 已消费同一执行的后续等价读代，可重新取完整证据，不改 T0；未被 sync 消费的并发代、经济变更或读批中漂移则按原冲突。目标按 run/window、完整 `OrderIdentity`、轮次/route/合约、token/side 唯一归属，且经验证 `ends_at <= now.utc`；历史或其他未分离经济 owner 不能匹配。未知提交、未核清订单/预留、外部资产/现金不符照原失败。原正 claim 待到账只有 §R22.2 规定的同目标、原可解释证据才能保持等待，不等同新账户成功。
4. **等待是第三种内部结果：** `check_runtime_account` 内部区分 `Complete`、R22 `Observing`、原 `Err`；未安排读的调用亦不得记成功。调用者不能将兼容的 tick 返回值、适配器成功或账面差异候选作为 receipt。准入/维持时清 `account_read` 和 `pending_candidate`，不可为该批组装 `complete` reconciliation、不可记 adapter/Broker snapshot/read 成功或清 failure streak；原 transient 才走原分类/计时，其他不合格走原硬停。R22 必须进入 `ControlledLiveState::may_add_risk`，由所有原准备/最终 `with_send_permit` 路径读到；§R22.1 不放出旧候选、预占、签名、提交、赎回，不用 `CASH_PENDING` 代记候选。旧敞口、loss、原 mark/执行监督及原已证官方事实继续走原 owner。
5. **批绑定：** 沿现有 `OrderVenue::runtime_account_observation` 委托，不改 trait。Broker lane 的单批作用域携带 proof 目的、`A0` 或固定 A、目标、已应用执行证据、时钟/预算与当前官方事实；普通受控完整批仅交回锚候选。`settlement_market` 经 `predict_fun.rs:901–924,996–998` 的 `read_market` 投影成无原生 condition 的 `TradableMarket`（`venue.rs:951–978`），因此仅在该作用域由原成功 `read_market` 同次交回原生 condition、配对 token 和 route；不从更新过的市场缓存或 `polymarket_condition_ids` 补齐，不重复发官方请求。adapter 在同一 observation future 内跑 census，不 spawn、不持 State、不写可信锚；作用域随该批销毁。R22 已活跃即使 REST 已零也先走私有待裁决出口；Broker 提交并通过原审计前不发成功信号。活跃 R3 所锁目标只消费原重试该批的同一份官方事实；「未调度」、观察或无新鲜完整 receipt 不得令 R3 成功。

### R22.2 现金及兑付来源证明（最终支持范围见 §R22）

主控补证见 [r22-bsc-payout-projection.json](../../../data/reports/2026-11-28-btc5m-inventory-reconciliation/evidence/r22-bsc-payout-projection.json)（schema `btc5m-r22-history-proof-v1`，`observed_utc=2026-11-28T04:53:58+00:00`，SHA-256 见元数据）。它显示历史块 136148794 的成功 receipt 在 log 653–657 依次绑定本账户 ERC-1155 出份额、路由 burn、CTF 付款、同 condition/indexSet=1 的 `PayoutRedemption` 和路由付款回本账户，Q/P 均为 `2332400000000000000` atoms；历史区间 `(136148786,136148807]` 的两来源 header 和 7 个候选块 receipts 对照（668 份 / 7235 日志）观察到仅这一笔抵押流入、无流出，且档案余额前后与原审计逐 atom 相等。补证的锚 hash 是重建的；历史路由不授权、覆盖不是 trie/共识验证、观察延迟不是 SLA。不得回填或用于旧 run 恢复。

**生产合同（每段仅在原 account lane 的同一次批内）：** `A0={block_number, block_hash, timestamp, collateral_atoms, identity/route, run binding}` 只取最近一次经 Broker 核清、成功提交且原审计输出成功的同 run/同账户/同 route 完整观测。adapter 不写可信值；未调度、提前返回、等待、冲突、未知风险、审计失败或代变化均不推进；普通启动/legacy 不读写。锚仅在内存，绑定当前 `run_context`（identity/digest）；上下文变更、run 结束或重启即失效，不跨 run/window 复用。准入批 census 为 `(A0.block,A.block]`，闭合批为 `(A.block,C.block]`；A 固定为首次合格差异块，不因重试重锚，C 是该闭合批块；三点皆为实际固定块和现金值。无锚或起点超预算则准入硬停，不改用推算值/历史补证/较近任意块；同高仅 hash 且现金相同才是空区间，回退或已确证重组属冲突。

1. **header 全集：** 用已允许的 `eth_getBlockByNumber(number,false)` 取 `number/hash/parentHash/logsBloom/transactions`，覆盖整段及左锚，并核实固定块读结束时两端仍为预期 canonical hash。要求字段齐备、逐高连续、父链相接、两端 hash 与观测吻合；缺字段、缺块和读失败不能证明覆盖；可比较的 hash/高度/父链矛盾按第 7 条硬停。
2. **candidate 过滤：** 仅当 header `logsBloom` 同时命中「抵押 USDT 合约地址、ERC-20 `Transfer` 签名、本账户 owner topic」三者才是候选块；bloom 负例直接排除（对合规 header 无假阴性），命中只是候选、不是流事实。
3. **两层全集，分别验证：** 先按 header `transactions` 的索引和 hash 校验 `eth_getBlockReceipts(blockNumber)` 一一覆盖，无缺失、多出、重复或 `null`；receipt 的 `transactionIndex/transactionHash/blockHash/blockNumber/status` 必须可验，失败 tx 不得有日志。再用同一既有受信链出口的 `eth_getTransactionReceipt(txHash)` 对每份 receipt 独立按 hash 取完整、未过滤 `logs`，逐项比对两种读法的 receipt 身份/状态及有序日志（地址、topics、data，以及原 `account.rs:681–707` 的身份/`removed` 检查）；按 tx 索引串联的块内 `logIndex` 必须从 0 连续。缺项、短集、无法核对或任何差异均拒绝；两个日志数组存在且都是空也必须经上述核对。**tx 齐全、logIndex 连续或 bloom 相等单独不能证明没有静默丢日志**，包括尾部或重复 bloom 位的日志。此合同以已验证为 canonical 且完整的单 tx receipt 读为参照，仍信任原 RPC 的一致性；同源两接口一致失真不能被证明排除，不是跨源共识或 trie 证明，不能验证该读面就不启用。已证明的身份冲突不得当缺页重试，任何缺证都不得记作无资金流。
4. **逐腿归属：** 两段内本账户抵押 ERC-20 `Transfer` 的每一笔 in/out 必须唯一归属为：(a) 目标兑付 tx 的精确到账腿；(b) 原成交消费者已证且 Broker 已应用的成交腿（按 `txHash/logIndex` 验证实际方向和 atoms，复用 `account.rs:623` 起的 `OrderFilled`/USDT/CTF 证据，不是 tx hash 白名单）；(c) 仅在目标已在 A 段证明时，C 段同批允许至多一笔独立的 `bound_claim` 到账腿（同规则自证 condition/token/Q/P，按原账务投影一次）。A 段有独立新派彩或 C 段越出该组合时硬停，不以已证的部分腿提交。未归属的 in/out（即使同额或净额为零）、重复归属、已证金额/方向矛盾一律原硬停；禁止靠净额抵销通过。同 tx 内出现其他账外入金，不能因 tx 已命中而放行。

   **(b) 的私有接线（V1.25）：** 在 `ChainRead::settled` 现有成功 canonical receipt 验证中，仅投影可唯一归于原 `OrderFilled`/USDT/CTF 成交的 `(txHash, logIndex, direction, atoms)`，保留相应 canonical 块身份供 census 对照。不因原聚合等式通过而接纳该 receipt 中的全部 owner 转账；同方向同额的多义候选、抵销或外来腿不得取得归属。`fills.rs::read_order_execution` 仅将匹配且证据完整的投影交入受控私有作用域，随完整订单身份和实际 snapshot generation 传递，不改变公开 snapshot、原验真真假结果/错误或调用次序，不追加读取。Broker 仅在原应用路径成功接纳匹配读代、经济量已完整应用后才可消费；未应用、旧/并发读代、部分读、跨 run 或旧窗证据不可借用；相关冲突按既有门处理。归属算法和私有证据载体放在既有 `runtime_claims.rs` / `claims.rs` 的职责内，不新增缓存层、持久账本或 history 入口。

5. **目标兑付证明（原子路由）：** 仅允许现有账户绑定下可独立核验的普通 CTF 路由（链/市场类型、USDT/CTF 按 `assets`，`account.rs:92–118`；不把历史路由地址当授权或外推到其他路由）。同 tx `SUCCESS` 且绑定区间和 header hash；由真实 CTF 发出的 `PayoutRedemption` 必须绑定当前原生 `ApiMarket.condition_id`、抵押、零 parent collection、实际 redeemer、唯一 indexSet，以及官方同侧 `on_chain_id` 对应的持仓、整数 Q/P。不得猜 indexSet：按该 CTF 路由核验 condition/indexSet 派生的 position ID 与官方 token 一致；所需只读调用计入同批原预算。仅当同一 tx 中本账户同 token 的 Q 转给该 redeemer、后者由同一 CTF burn，且同 USDT 逐腿 CTF→redeemer→run `trading_address` 各恰为 P，才认作该目标到账；多个候选或合约、份额、官方事实不一致则拒绝。不得硬编码历史账户/condition/tx/路由，也不能凭付款人地址或单条事件确认到账。
6. **等式：** 令 `N_A`、`N_C` 分别为两段内第 4 条按原账务已证并计入的非目标腿有符号净额；只在逐腿归属后才求和。`N_A` 中不接纳独立新派彩；A/C 段已应用成交归属仍须保留。准入要求 `A.collateral − A0.collateral = N_A + P_A`，且原全量 baseline 等式扣除已证非目标变动后的残差 `Δ = P_A`；`P_A=0` 须无目标正到账腿，`P_A=P>0` 须已按第 5 条证明（含足以归属正额的当前官方事实）才冻结证据键，不入账、不发完整账户凭证。闭合要求 `C.collateral − A.collateral = N_C + P_C`，且 `P_A + P_C = P`；故 D22-01 的目标现金增量为 `C.collateral − A0.collateral − N_A − N_C = P`，不是 `C.collateral − A.collateral`。提前到账时 `P_C=0`，仍保留 `N_C`，只有 `N_C=0` 才要求 `C.collateral=A.collateral`。未提前到账的正额不得在缺少第 5 条的 C 段唯一证明时闭合；这是证明必要条件，不是新路由或 A 后份额来源。零兑付 `P=0` 不造现金，两段各无目标正到账和未归属腿，闭合仍须 REST/链双零。全程 checked 整数 atoms，±1 atom、仅总余额相等或只核最后一段均不通过。
7. **有界与失败：** 每段区间 `end − start ≤96` 块（不含左锚）、候选块 ≤32、receipt ≤4096 份、log ≤32768 条、墙钟 ≤20s；第 3 条两份响应都计入 receipt/log 预算，已知 tx 总数超预算即不发后续请求。header 并发 ≤8、两种 receipt 调用合计并发 ≤4；单请求沿原 15s 超时和原读失败分类；429 属于读取不可用，不得解释为无资金流或触发 R22 额外重试。仅证据缺失、暂不可读或超预算为 `ProofUnavailable`：准入不宽限，按原分类（已观察差异无足够来源证据时原 `RECONCILIATION_REQUIRED / INVENTORY_MISMATCH`）；闭合在原非冲突等待条件及所有有效预算内可观察，真正瞬时读失败照记原 streak，绝不清其 `since`，不改账/发凭证。已确证的外部转账、逐 atom 等式不符、重复/冲突归属或块/身份/官方事实矛盾，无论在哪段、是否还缺其他读，都即时沿原硬停，不降级为 `ProofUnavailable`。先到的原硬停/时限保留首因。

**初始残差与同额外来入金（D22-04）：** 链上增量只用真实锚和观测块；`Δ` 仍由既有 baseline 全量等式推出并须等于 `P_A`。启动残差归原 baseline，不重算或豁免。闭合仍用原 `check_account_delta_with_claims`，P 只入账一次。任何同额外来入金或外来 in/out 净额互抵都按未归属腿拒绝。合法零兑付走原 `settled_zero`，不用 R16 未烧币例外。

**兼容面（最小，不改公共契约）：** 新增读能力只有 `eth_getBlockReceipts`（现有链出口 5 方法白名单 +1），header 用已允许的 `eth_getBlockByNumber`；`ChainRead` 保留原本解析后丢弃的 block hash（`account.rs:217–247`）。`RuntimeAccountObservation`/`AccountSnapshot`（`venue.rs`）不变，无新 wire/事件/schema/reader、无 trait 必填字段、无新配置项；私有 anchor、typed marker 与 `CashProof` 只在 crate 内传递。历史补证不进入运行时、不落库、不修改旧 run 记录。

**上线前须实测（本卡未执行，不能假定）：** 在实际 RPC 校验 header 的 `logsBloom/transactions`，两种 receipt 读面的完整语义与块绑定、`null`/缺项/截断，以及原读预算下的往返次数、延迟、取消和 429；测的是实际最近一次成功提交的 A0 到 A、固定 A 到 C 的块差及两段证明耗时，不是按 60s/120s 折算的覆盖保证。若 60s poll 或更长的真实锚间隔跨过 96 块，该批不能靠近取块、跳过前缀或重锚。验证官方 `condition_id`/outcome `on_chain_id`、实际允许路由和 CTF/ERC-1155/ERC-20 ABI；历史公网 0.87–6.29s 仅为旧批量读取观察，既未测同源逐 tx 校验代价，也不构成 SLA。实际读面、路线或预算不能满足设计时不启用 R22，不放宽 D22-04。

**旧证据边界：** `BoundClaimEvidence`（`runtime_claims.rs:85–148`）没有兑付交易、现金腿或链上事件标识；`claims.rs:107–167` 只核总现金/总仓；`account.rs:217–247` 读到 hash 后丢弃；`:623` 起的成交 receipt 核验不是市场派彩；官方 `WON` 只证明应兑付。末态相等本身不是来源证明。

**D22-01 裁定：** Pascal 确认以派彩前可信 `A0` 为比较基准，第二槽完成核验而非第二次到账。历史原子兑付块 `136148794` 先于首次链零观察块 `136148795`，前后差为 `2332400000000000000` atoms，仅说明该时序可发生，不回填 `A0` 或当运行时凭证。合成正例从派彩前可信 `A0`、已应用且仍持有的 `Q` 开始；在 `A` 之前由第 5 条的同一成功 canonical receipt 证明原子转份额、burn、派彩与到账，`A` 的链仓为零而 REST 仍为 `Q`，仅冻结 `P_A=P` 的来源证明。槽 1 仍因 REST 滞后不闭合；槽 2 才按 §R22.4 复核且只记一次，`P_C=0`，`C.collateral − A.collateral = N_C`。若在 A 已链零后凭空补出 `Q`、换 owner、只给同额入金或用跨块的未证转份额/付款拼接，均不成立；无法归属的正入款按第 7 条即时硬停，不当作等待。

### R22.3 原 lane 调度、双时钟与独立等待

- 原 lane 从批入口起就受原新增风险 deadline 与既有硬停/失败预算限制，排队醒来、每次实际读（含官方和子 RPC）、返回、账务或凭证写入及解除阻断前均重验，不等 R22 建立才封风险。准入批发现唯一形状且其余原观察腿齐全时，在开始 `(A0,A]` census 前采临时双时钟样本；Broker 在原 State/fence 全验通过时才将该样本固定为 `T0`，census 已耗时间照扣，未合格不建立 episode。失败走 §R22.2(7)。每 episode 仅一个逻辑键、固定 T0/A、早到账证明键、最近有效双时钟样本和两个槽；不保存可交易快照。须同时严格小于 checked `min(T0.utc+120s, deadline_at)` 与 `min(T0.elapsed_ms+120000, run_deadline_elapsed_ms)`，及任何已生效更早原界。任一达到等号或跨界均不发读/凭证、不改账/解封；缺样本、回退/溢出沿原 fail-closed。原控制/deadline/loss/失败预算先到或同时到保原首因；仅 R22 先到且未闭合用原 `RECONCILIATION_REQUIRED / INVENTORY_MISMATCH`，不等下次 poll，不重锚、不重启。原停后安全收尾不是 R22 复核或风险恢复。
- **两个定向槽，最多两次额外批（首次准入批不算）：** 槽 1 在当前批结束、释放 lane 后的第一个调度机会即可用，名义区间 `[T0+0s,T0+30s)`；槽 2 最早 `max(T0+30s, 前批结束)`，名义区间 `[T0+30s,T0+120s)`。调度偏移以 elapsed 算，同时受 UTC 和原硬界裁决。单批最多 30s，含等 lane、官方、全账户、§R22.2 census（其自身 ≤20s）及提交前核验；槽 1 同时截于 T0+30s。用原 15s 单请求超时与当前 lane；无槽、已到期或剩余时间不足时不发新读，只等既定唤醒或截止。已发批只占一槽。原请求路径的 typed HTTP 429 按原读失败预算处理，保留已有 `since`，不立即重试、不新增批、不延长截止；没有完整证据不记账、不发凭证、不放开风险。R19 第③项继续暂停，本修复不依赖或实现共享额度、429 冷却或配额排队。原 60s poll 原点/周期不动；同醒的原 poll 和定向槽能共用同一完整当前账户批时只发一批，计已满足的定向槽；R3 原 poll 优先。正常原义务不由两个额外槽截断，但不得把高频 tick 的无关 `sync_predict` 变成额外 R22 重试。槽耗完仍保留阻断至较早硬界，不因计数提前硬停。验证健康批确实完成两次、每次 census 的真实 header/候选 receipt 计数与耗时不超上界；429、lane 等待和在途延迟分别给实际批次、截止与取消证据，不以底层 RPC/REST 数替代业务批计数。
- `runtime.rs::drive` 原循环加入定向唤醒，分派复用 `live/order_wait.rs::observe_tick` 与原 `live_operation_lane`，既有 60s settle 入口仍在原节拍。不得派 worker、await 时持 State 或嵌套获取 lane。`paper.rs::wait_controlled_stop` 与原通知/风险检查保留；R22 另需精确双时钟界的到期唤醒和同步门：等锁或只读 future 与硬停/截止做 biased select，原 R3 整批仍有自己的 scoped cutoff；不得为 R22 取消可能已发送的 live tick。每次计划/发批（含排队醒来及新增子读）、返回、在 fence 内发 `account_receipt`/改 claims 或清等候前重核，最终 permit 再核原运行界与当前 generation/receipt；迟到响应即使同 tick Ready 也不能走恢复分支。R22 清除后的新交易遵守原 run/风险时限，不再受一个已经成功闭合的 R22 时间戳限制。
- R16 `cash_wait` 起点/600s/待核销集合不动；另一目标的既有 R16 `CASH_PENDING` 在准入/闭合前与 R22 重叠时，按 §R22 最终范围保护性硬停，不为两种顺序开发联合解锁。不把同一审计提交内支持派彩的临时 `CASH_PENDING` 当成既有独立等待。R3 的 `settle_live_results(original_poll=true)`、`recheck_budget_at`/`RECHECK_ACCOUNT_CUTOFF`、`LIVE_TAIL_BUDGET` 600s 及原下一次 poll **唯一**官方重试保持；定向读取不会启动、代耗或提前解除 R3。同一原 R3 重试没有当前完整 receipt（包括 R22 仍 Observing）仍原硬停，不可回退成 R22。定向目标的官方裁决共用原事实权威，但非普通 poll、不得隐式建立 R3；正常未发布不代替官方确认。各 Read/Settlement/Execution 等 streak 的原 since、分类与清除独立；进读、完成及提交前检查已有失败预算是否到界，不能用本批完整之前的信号清除已耗尽预算。要求只读旁路不停止正常 mark 与既有风险监督。

### R22.4 闭合、凭证及严格审计

原官方消费者证实同市场同轮次的当前完整结果；随后同批新鲜完整账户读证目标 REST/链双零。提前到账时，复核冻结的 A 段证明仍锚定 canonical 链（核 `A0`、`A` 及兑付块 hash），且其绑定和金额仍与当前官方事实一致；C 段 census 须逐腿解释全部资金流，不等待或重复计入目标款。按 §R22.2(6) 核两段、去重 P、保留 `N_C`，再验原 `runtime_payouts`/`check_account_delta_with_claims`。§R22.2(7) 区分缺证维持观察与确证冲突硬停；两者在提交前均不改账/发凭证。`live.rs::check_runtime_account` 先生成完整 commit plan，只在原 State 与 `with_runtime_claim_read_fence` 内复核双时钟、读代、唯一 owner 和当前 receipt 后，由原 `record_account_read`、`credit_claim` / `promote_pending_claim` 提交；同一 `(run/window, attempt, signed hash, token, Q, P)` 及证据键不得重记或为旧读重发凭证。审计准备或 `flush_events` 失败沿原输出故障硬停，不承诺回滚已发生的真实原账务；不推进 A0、不解封。原提交及审计输出均成功后，仍持同 lane，重核 State/原 fence 的领取者、代、时钟、上下文和无硬停/未知风险；只有这一步可推进可信 A0（包括正常完整批）并解除本次 R22 等待。失败不覆盖既有可信锚、不补记；下一候选由原 drive 新建并受原 R15/`LiveAccountRead::matches`/最终 permit 门约束，不复用旧候选或把闭合凭证当成下一 tick 的 pre-send 读。

R22 私有候选没有公共 stop 或假完整 reconciliation；只有真正的 R16 `CASH_PENDING` 与正式官方结果/已证 `CASH_CONFIRMED` 按原顺序投影。`prepare_reconciliation`→`prepare_claim_paid`→`prepare_lifecycle`/`flush_events`→原 `BTC5M_EVENT`→`btc5m_control.py::supervise`→`btc5m_live_events.py::LiveEventStore.append`（先严格 stage 再写/ACK）→原 final/ended→`read_live_run`。未通过来源证明不得输出虚假已到账；硬停后仅按 `finish_controlled_live` 原安全收尾接受原路径可证事实；不增设 R22 停后证明/核销入口，未闭合如实记录并留给既有对账。不清硬停、loss、首因或接管，不得再发单。无新 wire 事件、无 reader 拓宽、无历史重解释；如果既有格式不能正确表达正例，必须在回到主控重新锚定前停，不许绕过 reader。

### R22.5 条件性源码/测试写入上界、G3 与身份

以下是候选 **16 个既有路径的精确范围上界**（BOT 相对路径，物理行数，BOT HEAD `f80214c4`）。V1.25 在原 14 路径上增加 `fills.rs` 并明确 `account.rs` 的窄职责；V1.26 仅添加 `controlled.rs` 的 D22-01 test-only 接缝并提高现有 `r16_cash_drive.rs` 上限。没有新文件、依赖、进程或公共接口。若真实证据源需要表外文件、公共输出、不同客户端或额外 API，先回主控；不以过往 allowlist 联集兜底。

| 路径 | 基线 → G3 上界/唯一 delta |
|---|---|
| `src/service/predict_fun/account.rs` | 2524 → ≤2528（+≤4 净），架构例外；保留原 hash/白名单/可见性及旧 literal 变更。另准原 `ChainRead::settled` 对已读取且通过原验证的证据作 §R22.2(4)(b) 私有投影，以及 D22-05 既有私有 RPC 解码的最小接线；分类辅助可放既有 `runtime_claims.rs`。其余新证明逻辑不在此实现。本轮不得提高上限或借机迁移仓位读取，不能在上述职责和行数内实现则报主控；原其他场景的拆分方案不因此扩权。 |
| `src/service/predict_fun/fills.rs` | 2453 → ≤2473（+≤20 净），仅本修复的架构例外；在 `read_order_execution` 原 `settled` 调用及完成出口桥接私有逐腿投影与现有读代。不改公开结构、分页/排序、旧成交语义、历史路径或 RPC；如桥接超上界，先将直接相关的证据搬运 helper 收进既有 `runtime_claims.rs`，复验原执行快照及读代不变；仍超则报主控。 |
| `src/service/predict_fun.rs` | 2310 → ≤2312，受控扩张；仅 `read_market` 成功路径将同次原生事实交入当前批私有作用域，无 adapter 锚字段、公共签名或额外官方调用。若超过 +2，收至既有 `runtime_claims.rs` 私有 helper，必要时回主控。 |
| `src/service/predict_fun/account/runtime_claims.rs` | 173 → ≤1200；`Anchor`/typed marker/`CashProof`、`eth_getBlockReceipts` 有界 census（header/bloom/候选/逐腿）、`PayoutRedemption`/ERC-1155/ERC-20 本地事件解码及现有只读 fence，承接现有成交证据的私有投影辅助逻辑；保持冷读出口，无全局缓存。 |
| `src/bot/runtime/live.rs` | 2768 → ≤2768，架构例外；原 `check_runtime_account` / `sync_predict` 仅接结果分派、fence 和原提交顺序；只把直接相关的纯投影/候选核验迁入既有 `claims.rs`，不搬其它账务或测试。 |
| `src/bot/runtime/live/claims.rs` | 168 → ≤1200；leg 归属/覆盖/边界/逐 atom 求和的纯核验及 episode 元数据的纯时钟判定，无 IO、第二账本或 writer。 |
| `src/bot/runtime/live_control.rs` | 1928 → ≤2400，受控扩张；单 run Broker 可信 A0、`r22_wait: Option<R22Wait>`（与 `cash_wait`/`order_wait`/`settlement_recheck` 并列）、原 `may_add_risk`、receipt/stop 屏障；超档先将直接相关纯逻辑收回既有 `claims.rs`。 |
| `src/bot/runtime/live_accounting.rs` | 1438 → ≤2400，受控扩张；原官方裁决共用、定向目标与 original-poll 分流、同步官方提交 cutoff；若职责需扩展至新历史读取，停止而不拆大块。 |
| `src/bot/runtime.rs` | 2400 → ≤2400，受控扩张；只接原 drive 唤醒，将直接相关等待分派小段收进既有 `order_wait.rs`，不用跨档。 |
| `src/bot/runtime/live/order_wait.rs` | 702 → ≤1200；原 drive 的同 lane 唤醒/只读协同（不是改 R17 条件），不在此裁决资金。 |
| `src/bot/runtime/paper.rs` | 2367 → ≤2400，受控扩张；只接原控制 waiter 的 live deadline 观察，不改 paper 路径；超档先收口到原 live owner。 |
| `src/service/predict_fun/controlled.rs` | 1176 → ≤1200；只可在 `#[cfg(test)]` 中为 D22-01 指定合成成交手续费，使原成交读取和 Broker 实际应用净 `2.3324` 份；其他测试仍用原 1%，生产编译路径、费率、签单精度及公共接口不变。不加通用手续费配置或测试框架。 |
| `src/service/predict_fun/controlled/r16_fixture.rs` | 214 → ≤1200；同 `SyntheticTransport` 脚本切换 REST/链/官方响应，增加完整 header、批量和独立逐 tx receipt 响应与计数，沿原 fake 送单；不注入已审核 verdict。 |
| `src/bot/runtime/live_control/tests/r16_cash_drive.rs` | 1160 → ≤1600（V1.25 上限 1450）；新增余量只用于 D22-01 的原 drive 脚本与断言，优先复用现有夹具。独立 Validate 核查范围；需新体系或超上界先回主控，不把算法或独立 runner 加入测试。 |
| `src/bot/runtime/live_control/tests/settlement_recheck.rs` | 357 → ≤1200；以既有原 poll fixture 增交错 R3 的正反例，不改原断言。仅为 G3，可从 `r16_cash_drive.rs` 无损移入已有 `r22_a0_advances_only_after_audited_runtime_commit`，沿用本模块已复用的原 adapter fixture；只调整测试导入/定位，不改覆盖、逻辑、16 路径或上限。 |
| `tools/predictfun/tests/test_btc5m_r16_integrated.py` | 188 → ≤1200；新增原 Rust 帧的 R22 正/负 consumer 断言，保留 R16 历史节点。 |

先原路径钉 RED，再仅迁相关纯核验以满足 G3，复验原 paths，最后接私有 proof/drive/reader 验收。`src/service/venue.rs`（1098）、`account/startup_history.rs`（847）、`live_control/cash_wait.rs`、事件生产者公开类型、Python controller/reader/launcher/signer 与旧档只读，不加 trait 必填字段或调用方批量改动；`ExecutionSnapshot`/`RuntimeAccountObservation`/`AccountSnapshot` 字段不变。上述写入上界所有路径已在 `public_identity(live=True)` 固定成员或 `LIVE_PATHS`（`btc5m_control.py:58–112,600–635`，`predict_fun.rs`/`runtime.rs`/`paper.rs` 在基础 paths），成员不增减；现有 canonical selectors 与 release identity 规则、binary pin、guard/activation 均不改。记录 ROOT/BOT HEAD 和入口实际文件差异/哈希；原 dirty 路径（`tools/predictfun/btc5m_account_recovery.py`、`btc5m_control.py`、`btc5m_launch.py`、`local_signer.py`、`tests/test_btc5m_control.py`、`tests/test_btc5m_launch.py`、`btc5m-live-activation.json`）不是 R22 delta。仅用限定路径的直接 Git 读/`diff --check` 核新差异，不动 index/refs、不重置/stash、不创建候选发布或历史工作。

### R22.6 D22-01–07：原消费者与证伪矩阵（未执行）

“既有”指当前 BOT 已存在、Validate 必须原样执行的消费者/节点/证据；“新增”指本 Design 才要求的证明、脚本与断言（实现后方可执行）。正例的兑付/census 输入是**脚本化只读替身**（按补证记录的腿型与精确 atoms 构造），不是历史原始数据回放，也不追认旧 run；负例必须证明拒绝发生在改账/发送之前。

| D22 | 既有消费者/fixture（既有） | 新执验要求（新增，仅离线） |
|---|---|---|
| D22-01 | `ChainRead::position`→runtime adapter→`check_runtime_account`→`drive`；`r16_fixture` 与 `r16_cash_drive::original_drive_result_first_recovers_and_posts_without_restart` | 旧版 RED 保持：`REST_CHAIN_QUANTITY`→`INVENTORY_MISMATCH`，未走 Broker 等式、第二单未发。正例按 SPEC V1.24 和 §R22.2：可信 `A0` 后、`A` 前用同一成功 canonical receipt 证明 `Q=2.3324` 的转份额、burn 和同轮次/condition/indexSet 的 2.3324 USDT 到账。`A` 有可归属正额的绑定与官方事实、REST 仍为 `Q`、同块链零，仅冻结 `P_A=P`。健康预算内槽 1 仍见 REST 滞后；槽 2 取当前官方结果和同次 REST/链双零，重验 A 段 canonical、C 段全归属及原等式（`P_C=0`，保留 `N_C`）。闭合前 0 新预留/签名/POST/赎回，无先行入账或完整账户凭证；原提交与严格审计一次核销后，同 drive 到下一轮原假 POST。不补造 A 后份额，不把已到账算两遍。 |
| D22-02 | `runtime_claims` 全页/路由→`claims::closed_inventory`/原已应用执行→读代 fence | 按 SPEC 逐项改变资格：Final/全应用、市场到期、历史/双 owner、身份/route/块、1 atom 或反方向、第二差异、缺页、未知提交、交错读代；断言不入等待、不发凭证，保留瞬时与矛盾的原分类。完整成功推进 A0；adapter 早退、未调度、冲突、未知、输出失败不污染 A0。 |
| D22-03 | 原时钟 `FixtureClock`/`wait_controlled_stop`、State fence、`with_send_permit` | 两时钟分别前/等号/后、向前跳跃/暂停/回退至比 last 小、缺样本/溢出、原 deadline 更早/同时、硬停同 tick；重复差异/合规代更新/别的等待不重锚。分别观察晚读、晚提交、早先硬停无发送，不能只测 helper。 |
| D22-04 | `apply_official_result`、`runtime_payouts`、`check_account_delta_with_claims`→`credit_claim`；`assets`/`ApiMarket.condition_id` 既有绑定 | 真兑付对照（含 A 段提前到账、目标已在 A 段证明且 C 段有且仅有一个独立已证派彩，各记一次；A 段独立新派彩、C 段超出组合均为硬停反例）与同额外来入金（A/C 段均测且即时硬停）、同 tx 多一个账外腿、外来 in/out 抵销；错 owner/condition/token/indexSet/块 hash；缺 header/父链断裂/重组/回退；缺/多/重复/`null` receipt；**tx 全集和连续 logIndex 均成立但批量漏一条末尾日志**，逐 tx 读揭示短集；重复/非连续 logIndex、两读面身份冲突；各上界、旧/修订官方、±1 atom、库存有余、合法零兑付、重复 proof、启动残差。断言暂缺和确证冲突分别按 §R22.2(7)，均无改账/发送；瞬时失败不清原 since，成功才核销一次。不得用 fake `eligible` 或只测总余额。 |
| D22-05 | `drive` 原 poll、原请求超时和 typed HTTP 429、原串行 lane、既有私有 JSON-RPC 解码 | 分开测槽 1/2 实际唤醒/批数与原 60s poll 同醒合批；向现有传输边界注入 HTTP 429，沿原消费者断言原分类、已有 `since` 不重置，0 立即重试/额外批，缺证不改账/发凭证/恢复；以 lane 等待和在途延迟覆盖原读失败界与较早硬截止、等号后的取消和拒绝，槽耗尽无第 3 定向批。记录实际 REST/RPC 次数、census header/候选计数与耗时，允许同批原有并行读腿，不允许独立复核批并发。不把假共享额度、429 冷却或配额排队当作基线能力。另按下方 V1.30 原始响应对照关闭 run 4230 的解码缺口。 |
| D22-06 | `settlement_recheck`、`r16_cash_drive`、R16 `cash_wait` | 保留 R3 原 poll 正反例及已有可解除阻断对照，不能消耗/替代唯一重试或借旧凭证；无当前完整凭证按原规则硬停。不同目标的 R16 与 R22 重叠只验保护性停机及无新增风险、不清既有等待证据，不加两种联合恢复正例或第三笔假 POST。 |
| D22-07 | 原 Rust 帧经 `LiveEventStore.append` / `ended_from_native` / `read_live_run`；原 `R16RelationsTests` | 正例原帧在闭合后继续，真硬停/输出故障（含迟到证据到达）维持首因和终态/接管；原收尾未核清时准确记为不完整，不要求新建停后 R22 补证机制，不允许后续 RESERVE/FINAL_SEND；对原硬停帧的合法后续前缀做严格拒绝前写断言。保留旧事件与 R16 nullable diagnostic/首因/CASH_PENDING 原兼容；不用手拼健康流替代 Rust。 |

实现后最小原生命令：cwd=BOT，隔离 `$TARGET`/`TMPDIR`，原 `cargo test --locked --offline --target-dir "$TARGET" --lib bot::runtime::live_control::r16_cash_drive::r22_incident_second_probe_then_original_send -- --exact --nocapture`（已有开发正例，保留旧路径真 RED）；D22-02–05/07 复用同模块新增 `r22_refuses_conflicts_and_late_proof`，D22-06 在既有 `settlement_recheck` 模块新增 `r22_does_not_consume_r3_retry`，逐节点 `--exact`。严格终链用 `ROOT/.venv/bin/python -B -m pytest -p no:cacheprovider -q tools/predictfun/tests/test_btc5m_r16_integrated.py::R16RelationsTests::test_r22_original_drive_stream_and_irreversible_stop`（已有严格 reader 节点，仍需真实 supervise 断言和最终原生回执），沿原 subprocess `--locked --offline`、独立 target/scratch、120s timeout，复用原帧、metadata/store/final/ended；核原生 exit 与非零命中，含停后拒绝及历史兼容。无需外部 IO 或真实 signer/账户。文档同步不是行为或独立验收通过；最终候选仍须原门禁，实盘 HOLD。

**D22-05 V1.30 原始响应对照（关闭 R2 的唯一返修缺口）：** 响应 ID/版本须正确且 `error` 与 `result` 互斥；只把有明确依据的临时服务错误（首选单个已知的结构化限流类别；不按文案或整个实现自定义码段推断）作为原 `Read` 交给已活跃、已绑定目标的 R22。准入前及普通账户/历史/成交等非活跃 R22 消费者保持旧分类与外部行为。未知码、错误 ID/版本、畸形错误对象及结果缺失/`null` 沿各自原规则；真实块身份/账务冲突和更早硬停仍优先。失败不重置 `since`、T0/A/A0，不调度新请求/增加槽或延长截止，不部分核销、不发凭证、不增风险。复用 `controlled/r16_fixture.rs`、`settlement_recheck.rs` 的既有接缝，让合成原始 JSON 走同一生产解码及原 Broker，覆盖固定块 census、混合仓位子读与真冲突、坏响应/未知码/缺证，以及非活跃 R22 对照；不能注入已分类结果替代。先同一原生节点 RED → GREEN，再由原独立验收执行；不改 R19 或其他验收项。

<a id="r23"></a>
## R23：原启动器可复用的 READ_UNAVAILABLE 旧窗接管（2026-11-29，V1.31）

### R23.1 结论与生效基线

**现有权威不足，保持原 `REFUSED_NO_RETRY` / `HISTORY_REQUIRES_TAKEOVER`；不派实现。** §R23.2–R23.6 定义证据可闭合时的消费者、验收与最小接线候选，不是当前放行方案。T1 的 [RFC V1.24 §R23](../../rfc/07_trading/RFC-07-007-btc5m-live-parity-and-operations.md#r23) / [SPEC V1.25 §R23](../../spec/07_trading/SPEC-07-007-btc5m-live-parity-and-operations.md#r23) 以 run 4249 交付字节为源；两文档中的 Design V1.30 指针是 T1 时点基线，不是对本节的裁定。按现存工作树核对：ROOT HEAD `c558a25f3e0d2e2b2afede8497b8e0d3248e3ccc`，BOT HEAD `465ae5c384efb28f7f78b10b4320966eb1d391c1`；BOT 有预存改动，HEAD 不证明部署字节。原 §6.3–6.5、[R21](#r21)、[R22](#r22) 各自保留。

按 `btc5m_control.LIVE_BINARY` 与 `local_signer.RECONCILE_BINARY` 的源码选择器，两款制品均位于 `ROOT/data/reports/2026-11-29-btc5m-partial-fill-release/evidence/release-r3-partial-takeover-4248/`：`polymarket-toolkits` 的配置 SHA-256 为 `e6bcf0db4e85ba25b7a3f1b154f3ae12892682eb87d1e99f87b1bf8f07cf458d`，`btc5m_reconcile` 为 `d416521f2ac1c447cb6524d28b0248db875d05a1692e03c572041fa4b23f5314`。只核对源码 pin，不声明已核验线上字节；四 pin 不在变更范围。

`ROOT/scripts/start-btc5m-live.sh` 只派发一次 `BOT/tools/predictfun/btc5m_launch.py::main` 的 `--auto-prepare`；shell 返回 0 只证明派发。`_main` 仍先取同一 `btc5m_live_guard.AccountLock`、读完整 `ARMED` 文档、校验 `_check_old_guard` / `_old_activation` 及新 run/window/授权独立性。只允许操作者基于原授权再调用原入口；手动参数路径、健康启动、原零成交 pinned `qualify_read_unavailable` / `_check_tail`、`qualify_partial_release`（含 run 4248 发布路径）、R20、R21 与其他既有分支原顺序/成功/拒绝保持。既有分支一旦选定（包括原零成交分支使用的旧制品身份），失败不落入 R23。新资格若可实现，仅在未归属特例的 `known_read_unavailable` 正常退出窄形态中按事实判断；run/二进制身份仅做来源绑定或既有路由，不做新资格白名单。旧 run 保持停止及原 INCOMPLETE；不增加恢复入口、自动重启或后台查询。

### R23.2 权威链：字节、成交、结算、资金各自证明什么

| 证据角色 | 真实 producer / consumer 与可证边界 |
|---|---|
| 旧身份与原件 | `btc5m_live_events.check_metadata` 校验 `started.json` / `public-config.json` / `live-context.json` 内的同账户、链、模式、窗、授权、时界及配置；`candidate_digest` 只覆盖 `candidate_identity` 和 `public_config_identity`，由旧 guard 和旧 activation 约束，它不覆盖 `events.jsonl`、`ended.json` 或准备记录的全体原字节。`LiveEventStore.append/finish` 的互斥新建、fsync、读回与 `check_ended` 证明写入及结构关系，不证明事后未被替换。`launch` 写的 `attempt-reserved.json`、`barrier-before-rotation.json` / `barrier-rotation.json`、`launch-dispatch.json`（派发意图）须联到旧窗口启动事实，不单独证明 controller 实际启动或仅运行一次。seed 对 `reconciliation.json` 的哈希仅为局部引用；其本身没可信外锚就不能验证历史。R21 与 `btc5m_payout_recovery._partial_authority` 的固定归档来源只对其原范围有效，不是通用证据入口。 |
| 逐单与增量 | `_stopped_window` 已按行调用 `validate_live_event` → `LiveRelations.stage` → `check_ended`；`LiveRelations._execution_closed/_execution` 能证明原流内身份、已记录的 generation、累计覆盖、Final 水位和已经应用的 atoms；不能补出未记录的 Final、缺失的成交来源/资金腿或账户外部变动。run 的 `final` 帧不是订单 Final；晚来 UNKNOWN 不抹真正已证 Final，也不能让未证 Final 变成终态。 |
| 认证启动只读 | `btc5m_launch.prepare_account` → `local_signer.reconcile_account`（原 `RECONCILE_BINARY` / `RECONCILE_SHA256`、独占输出、真实 exit）→ `src/bin/btc5m_reconcile.rs::run` / `project` → `OrderVenue::account_snapshot` → `account.rs::read_account_snapshot` → `account/runtime_claims.rs::read_runtime_account_observation(None)`。`account/startup_history.rs::reconcile_account_history` 内部遍历全页 matches，含未成交声明，校验场馆订单及 market/token/side，调用 `fills.rs::read_order_execution` 并要求 `pages_complete`、`accounting_complete()`、`Closure::Final`；历史按 token 聚合库存。`project` 只返回有序输入回显、账户汇总、结算行、观测范围和完整标记，不输出供 Python 绑定逐单的 Final/成交/费用/到账来源。 |
| 结算与到账 | `official_settlement` / `explain_positions_mode` 判官方结果并产 `settled_zero`、`claimed_win`；`claimed_cash_matches` 只验配置锚加应兑之和。`project.claimed_win` 的 `inventory_atoms` 和 `claim_atoms` 是数量/应兑，不是钱款 receipt；`settled_zero` 连库存 atoms 也不带。`LiveRelations._payout` 的 `CASH_CONFIRMED` 约束 owner、覆盖、应兑/实收金额与消失库存，但帧不带唯一到账腿身份或全账户变动全集；仅当确有已绑定等价来源证明同一腿和归属时可使用。`runtime_claims` 的 `closed` owner / `bound_claims` 及 R22 现金来源能力不从 `None` 的启动路径输出，不能拿来填本节缺项。 |
| 资金／Gas锚 | `_anchor_budget_atoms` 从旧候选绑定 public config 取正整数 `B0=C0`；旧完整 STARTUP reconciliation 的 `collateral_atoms` 与旧成功 native 证据交叉得到 `A0`，seed 只佐证。原生余额/Gas 与 `block_before/after` 只证明本次读的余额与外围块范围，不证明中间所有抵押/Gas 变动、精确内部快照身份、逐笔 Gas 支出或 REST 与链原子同块。 |

**可信输入的最低闭包。** 在原锁下，从同一旧 guard 确定唯一标准 run 目录及 `launch-attempts/<old-run>`，固定角色→相对路径→原字节 SHA-256（包括上表原件、`events.jsonl` 整个流、适用的 `stop-output.json`、seed、旧两次原生读、最终 `reconciliation.json`、轮转／dispatch、原 activation/guard 和所有独立来源）。先由既有可信绑定核验**角色全集与摘要**，再严格解析并交叉校验；活跃 `_old_activation` 的只读字节及原 guard 快照不能替代历史原件全集的外锚。同路径双份、路径歧义、符号链接／非普通文件、截断、缺件、未证原成功读或事后自算摘要一律拒绝。小文件沿 `live._read_file` 边界，流式读 `events.jsonl` 保持单行 64 KiB、canonical LF 与从首到末唯一终态/连续序号，单一打开对象一边核摘要一边回放；解析与证明不得来自不同代文件。首个终止性停因为同一 `READ_UNAVAILABLE`，与 stop／适用 recovery／final／ended 一致，launcher 和 child 为 0、无信号和 forced cleanup，执行/现金仍不完整。不得有未决未知提交、外来风险、不可解释晚到变动、第二硬停或 loss latch；停止后无新增发送权限。正常在途意图只按原关系证明最终归属。

**有序声明与经济归属。** 旧完整启动成功读、seed、配置绑定和原 dispatch 的输入逐项证明 `D0`；R23 不用 `_stopped_window` 的 `dict.fromkeys` 兼容结果。在各自原始值上验证哈希格式、查同一 hash 的大小写等价重复／碰撞，不改写原字节或顺序；以严格回放首次确立场馆归属的次序追加本窗所有已接受订单，包括真 Final 零成交。保留 `(chain, account, attempt, signed_hash, venue_order_id, market_id, token, side)` 单一归属。已证从未发送（`_zero_risk_unsent`）或已证未受理且无成交不进 `D`。对真实执行按唯一成交来源核对量价、两费、净现金/份额与已应用增量；未证 Final 或无法对账的晚到成交拒绝，不回填旧档。每个结算按账户、链、资产路由、market/token 和官方结果来源聚合前验证贡献唯一、完整、不重计；新旧贡献不可混淆。派彩 `P=floor(Q*r/1000000)` 按原整数规则，正派彩 `r∈{500000,1000000}` 必须有同受益账户/资产、该结算的唯一成功资金腿，实收精确等于 `P`；零兑付率不等于零库存，证明原库存和已消化但不增加现金。未关闭原预留、仍有库存、未到账或来源不全均拒绝。原结算记录和新增记录按合法聚合后的完整规范记录多重集 exact 比较，允许排列、不允许重复抵销或同额换 owner。

### R23.3 账务输入及原双读

- `H` 是旧启动时已证既有到账和，`E` 是 `A0` 后唯一已证成交抵押净变动（买负卖正、净额已含的费用不重复扣；份额费计库存），`P_new` 是 `A0` 后属于该窗且实际到账的新增抵押，各腿只记一次。先以旧 `A0 = B0 + H` 开账；以最后一个可信完整历史抵押 `A_last` 作交叉检查点，把同源不重叠现金腿按原可证时序分入截至该点及其后的区间，校验 `A_last = A0 + E_before + P_before`、`A_read = A_last + E_after + P_after`。不能归段或无法证明全集则拒绝；允许证明既有订单停后到账，不允许以停后新单或汇总余额替代。不得把 `H` 或已在 `A_last` 计入的腿再次记账。
- 从第一读起固定 `B_next = B0 + E`（正整数原预算，禁止用 `A_read - claims` 拟合，禁止加入 `P_new`）。两读都验 `A_read = A0 + E + P_new = B_next + H + P_new = B_next + Σ完整 claimed_win.claim_atoms`；其中总和对应先已验证的逐笔来源，不反推来源。差 1 atom 即拒绝。损失用既有账务/原限额持续核验，不能用新 `B_next` 清除 loss、变相重置预算或绕过持久屏障；`MIN_GAS_ATOMS` 保持，BNB/Gas 付款方和历史必要 Gas 腿单独证明，未知不填零、不拿当前余额反证或折抵抵押。
- 仅在前置证明齐备后，`prepare_account` 走原两个独立进程读输出 `reconciliation-pass-1.json`、`reconciliation-pass-2.json`；以调用前同一公共配置字节/独立预算、固定账户/链、reader pin、`D` 有序原值分别绑定每次输入，保留两个不同调用和输出字节摘要。正常易用路径允许首读 4 和 `cash-claims` 反推，不进入 R23。每次都检查真实 exit 0、`btc5m-reconciliation-read.v2`、`read_only=true`、schema/venue/账户身份、三完整标记及显式 `positions=[]`、`open_orders=[]`、`claimed_win`、`settled_zero`、`gas_atoms`、`collateral_atoms`，严格读回 JSON 等于 wrapper 返回投影。复用 `_pre_send_fresh` 使用的 `btc5m_pre_send_exit_recovery.sample` 时间规则与 `_cash_snapshot(..., require_complete=True)`，但不能继承缺键默认或旧特例资格；pin 与配置由本地调用绑定，当前 native JSON 不回显配置 digest。当前 900s 窗、每次调用起止、块号／时间范围、第二读最早为自身调用起点与第一读 finish 的较晚者（沿原毫秒精度）；第二读不能是第一读的输出重播。相同区块未必重播，独立性按调用和原输出证明。每读先独立核对 §R23.2–3，再以 `_account_facts` 比较精确业务事实含 Gas 和全结算多重集；样本时间／外部采样块不用相同。任一 exit 4（有投影或未产投影的原生 Failure）、其他非 0、过期、重复、缺项或不一致，止于当次、不补读。`preflight` 仍是下游原校验，不代替上述证明。

### R23.4 原提交路径与最后 CAS 前防替换（条件性）

同一 AccountLock 跨历史入围、原双读、`launch`、activation、CAS 保持到 `dispatch` 的原交接处；原 controller 接续同类锁，不扩大锁作用或声称覆盖非协作写者。冻结证明只在本次尝试存活：旧 guard/activation、可信来源成员与字节摘要、`D`、配置、候选、两次 native 原字节、与 pass 2 严格映射的 `reconciliation.json`（仅原顶层 `finished_at` 派生）一同绑定；公开新尝试记录只写安全标识/摘要及必要整数，不写私密载荷。`launch` 核对其 `preflight` 消费的配置/汇总的**实际解析输入**与冻结字节、原有序声明/候选/授权一致，不能先验一个文件后用另一代相同路径内容。原 native 按路径重新打开配置；至少要能证明尝试目录中的配置在该子进程读期间未被替换，不满足则拒绝，调用前后散列相等不能独自证明中途未换。用同一冻结证明，在 activation 发布前、最后 `rotate` 的 `delete_one` 前都重新安全校验成员、文件对象／摘要、原候选输入和两读新鲜度；新 activation 发布后核对确为本次已读回字节，发布前则必须仍是 `_old_activation` 绑定的旧字节。发现替换立即拒绝；存储之间没有原子屏障，不能承诺抹去已经发布的 activation。

保持生产顺序：`launch` → `read_barrier` 比较全 `existing` → `validate_activation` → 原 `attempt-reserved` → `activate`（旧字节比较、耐久备份、原子替换、读回）→ `rotate`（原全快照 CAS 等价 `collection.delete_one(record)`，恰删一条且 `find_one` 读回不存在）→ 原 dispatch 记录 → `dispatch` / `btc5m_control.run` 至多一次。锁／历史拒绝 0 新读；首读/次读拒绝分别 1/2 次、均 0 发布/CAS/交接。提交前漂移不触发后续；如已过发布点，报告可能已发布、已尝试 CAS 或已删而读回失败，仍不交接、不自动回滚或重试；controller 故障也不重派。没有任何路径修改旧 `events.jsonl`、停止首因、审计维度、风险 latch 或已发布制品绑定。

### R23.5 锚例判定、必须补的证据与最小扩围选项

[`btc5m-live-1d6a37813fbe4b7e` 脱敏回执](../../../data/reports/2026-11-29-btc5m-controlled-paper/evidence/post-stop-read-1d6a3781-01/sanitized-receipt.json) SHA-256 `f152eaa3b274b4f057af36abb8491e1218f54a323aded3144150730255a08a1b`，无绑定资金锚、native exit 4、`positions_match_history=false`、`reconciliation_complete=false`、`restart_qualified=false`。50 条声明／7 条当窗匹配、完整分页、零仓零挂、相对末次完整读净差为零都是 discovery 投影事实。此件不是原历史、逐笔资金证明或任一次新鲜成功读，补 `C0` 也不能据此断定能通过。源码的 Native exit 0 证明内部订单闭合检查和投影完整；两个相同 v2 观测仍无法区分「这次待兑款已到账」与「待兑款未到账但有同额外来资金」，因此任何 Python 组合、计数或多次读取同一形状都不能填缺。

| 未关闭的必需输入 | 最小可核验补件（当前不可由 Python/v2 推得） |
|---|---|
| 旧原字节及 `D0`/`D`、逐单闭合 | 同旧 guard/activation/候选的一套既有可信归档绑定，覆盖上列角色全集/原双读/单次交接；对未被旧严格审计充分证明的订单，需认证已闭合的订单身份、Final、逐成交的唯一来源/覆盖/费用／净额及前后归属。不能把旧本地 hash、原 dispatch 的意图或 v2 声明回显单独当来源。 |
| 每条结算及正兑付到账 | 完整官方 market/token/结果和库存归属、同账户资产路由的真实成功到账身份（链、块标识、交易与腿索引/唯一来源、受益方、金额、时序），以及与旧已记账/新到账对应关系。缺的不是投影行数；既有发布特例的固定证明不可外推。 |
| 独立资金、Gas 与边界完整性 | 绑定 `B0`／旧完整成功启动 `A0` 及 `A_last`，核实各区间应覆盖的抵押/Gas 变动全集或等价无外来资金证明、必要 Gas 的付款方与费用、原风险限额。相等余额没有区间完整性证明；快照块范围不是两段账边界的权威标识。 |
| 真实双成功读 | 上述材料先闭合，才可在原授权下另验 pinned v2 是否能以同 `D`/`B_next` 完成两次新读；本 Design 未做，不能用旧 receipt、fixture 或验证一个样本代签。 |

**建议顺序（仅提案，非写入或查询许可）：** 先由主控确认是否已有经授权、能离线验证且带独立可信绑定的完整历史与等价权威；有则按上表验真，仍保留原双读和其局限。若确实不存在，先保留 refusal；如继续做通用能力，需另由上游冻结最小取证边界：①对旧档只接受已有可信归档或另获授权的等价只读证据，不回写历史；无法重建可信归档的窗继续拒绝；②只在现有认证启动只读的私有证据输出边界评估补齐逐单身份/Final/经济腿与来源、结算到账的唯一腿与区间完整性、准确锚与必要 Gas。仅从 Rust 投影内部订单事实不能证明实际到款；如现有采样未采到现金／Gas 资金腿，则单改 `project` 不足，另需最小经批准的读权限/范围合同。不得引入公共入口、改策略/限额/风控、并入 R22、替换 release pin 或开展任何生产访问。本次不改 RFC/SPEC；若需改变权威或读边界，先回上游决策，不把选项当可放行实现。

### R23.6 精确文件上界、G3 与离线矩阵（未执行）

当前实现 allowlist **为空**。以下仅为 §R23.5 证据已能在既有边界闭合且主控／独立设计审核通过时的最小 Python 候选；若需要额外来源、文件或变更发行绑定，停止，不默认授权。路径均相对 BOT：

| 路径 | 条件性最小变更与 G3 上限 |
|---|---|
| `tools/predictfun/btc5m_account_recovery.py` | 702 行基线，≤1200：只加本类纯历史资格与逐样本事实比对，输入严格回放、已验证原件与权威字节/摘要，输出不可变的 `D`／账务和结算期望／来源绑定或原拒绝。旧 pinned 资格不改判；不得在此取网络、凭据、写文件或控制交易。 |
| `tools/predictfun/btc5m_launch.py` | 1464 行基线，≤2400：只在 `_main/_stopped_window` 供给原锁和原件、`prepare_account` 接本类原双读，及 `launch` 至 `_main.activate/rotate` 加本类冻结输入核对；纯账务/来源判断在 account recovery，不迁入 launcher。不改现有 CLI、公用行为或锁/原 CAS/交接顺序。跨档、需新增职责或文件即返 Design/G3 独立审查，不堆进原 launcher。 |
| `tools/predictfun/tests/test_btc5m_read_unavailable_recovery.py` | 280 行基线，≤1200：仅增 D23 隔离 fixture、原 parser/main 路径与真实身份断言，保留原回归。超档先返设计而非扩写既有大测试。 |

三路径均已在 `btc5m_control.LIVE_PATHS`，**不改 `btc5m_control.py`** 或其他身份清单成员、四 pin、Rust、Shell、guard、事件合同。真实 `btc5m_control.public_identity({}, live=True)` 做 HEAD／预存工作树基线＋实际文件字节/制品摘要核验，验证清单集合无增删、非 allowlist 字节无本轮变化，并核 launcher 候选 digest、controller `started`/manifest 所消费相同身份；不 mock `public_identity` 以验证身份。测试专用变体放 `tmp_path`，不得把 fixture 当真实旧窗准入或用假输入覆盖生产归档。

| ID | 真实消费者验收设计（不同损坏各自单独注入） |
|---|---|
| D23-01 | 两个不同 run/窗/授权/候选、不同声明与成交数量的最小脱敏或原消费形状 fixture：A 含已接受 Final 零成交、带抵押费的零派彩成交，保留旧派彩；B 含不同有序声明、带份额费的成交、正派彩（一笔半率）、检查点前已有到款和后段已证成交／到款。两例均由 `main` 的真实 parser / `_stopped_window`、原锁、两 native 样本边界、`preflight`、实际 activation/CAS、原 controller 消费；核 `D`、两段等式、原费用与损失、两个独立读、各一次发布/CAS/交接及旧原件不变。单独排列结算行求同一结果。 |
| D23-02/03 | 终态未知、未知提交、不同先发停因/第二硬停/latch、未解释晚到成交、末帧截断或替换、旧 seed 与引用同时替换、旧候选/guard 不符；声明删零成交、调序、大小写重复，同数量或同金额换 market/token 或成交/资金 owner。历史可判即 0 读；无法在前置判定则限当次停止，均 0 发布/CAS/交接。 |
| D23-04 | 实际脱敏 receipt 单独输入不得入围；分别在首／次读给原 exit 4 的确有投影（完整分页仍不完整）和无合格投影 Failure；对应 1/2 尝试、0 发布/CAS/交接、无隐式补读。 |
| D23-05 | 独立证伪尚未到账、同额第三方入账、重复腿、零派彩误作零货、结算缺/额外、两段任一等式 ±1 atom、缺必要历史 Gas、费用错或风险超限。新鲜投影即便相同也拒绝，已计旧款不重计。 |
| D23-06/07 | 第一或第二读过期／重播、缺键、身份/有序输入错、返回值与实际文件不同、双读第二次真实业务事实漂移；在双读后分别替换旧源、配置、第一/第二输出或最终汇总（含 activation 已发布、CAS 前）；测试真实锁冲突、旧 guard/activation 漂移、发布/读回/CAS 故障、controller 故障。按发生点记录发布、CAS 尝试/删数/读回和派发次数；不以模拟事务掩盖部分副作用。 |
| D23-08 | 原入口健康/手动、原零成交 `test_original_parser_main_dispatch_and_fixed_manifest`、R21 `test_frozen_window_reaches_original_main_once`、R20 `test_r20_closed_rereads_recover_at_original_main` 和 `test_partial_release_main_handoff` 连同各原拒绝组、原锁/CAS/身份均定向回归；无新 R22 行为。执行原 `test_public_identity_binds_final_takeover_sources_and_regression`，另在上述既有 read-unavailable 测试文件覆盖本类真实身份消费者，保持原成功和拒绝边界不变。 |

**精确验收入口。** Python 正反例接 `BOT/tools/predictfun/tests/test_btc5m_launch.py::native_main` 的隔离形状（本地真文件/锁，取证数据、外部 Mongo、secret/native child 和 controller child 用隔离替身），不得替换资格判断、严格 reader、parser/main、CAS filter 或 controller parser。定向 Python 路径（BOT）：`tools/predictfun/tests/test_btc5m_read_unavailable_recovery.py`、`test_btc5m_launch.py`、`test_btc5m_takeover.py`、`test_btc5m_payout_recovery.py`、`test_btc5m_account_recovery.py`、`test_btc5m_settled_inventory_recovery.py`、`test_btc5m_pre_send_exit_recovery.py`（简称均同一 `tools/predictfun/tests/` 目录）；Shell 调用语义只核 `ROOT/tests/test_start_btc5m_live.py` 的原隔离入口。Native 只读真实判定分层核 `BOT/src/bin/btc5m_reconcile.rs` 中 `projection_is_public_safe_and_allowlisted`／`projection_publishes_a_claimed_win_with_its_exact_atoms`／`projection_marks_unexplained_positions_incomplete`，和 `BOT/src/service/predict_fun/account/startup_history_tests.rs::only_complete_final_official_and_exact_cash_can_commit` 的原生产 reader。Python 外部子进程替身应写实际 native 形状的原始输出、转交真实 wrapper 处理分支，不注入 `eligible` 或 compiled-native 结果谎称实测。若现有隔离接缝不能让原 native `run/main` 与 Python 消费相接，列为未覆盖并阻断对应独立验收，不改 Rust 或执行真实启动器来补缺。本节只做静态映射，未执行业务测试；生产/账户/链/真实 launcher、签名/下单/兑付/activation/屏障操作均未执行。实盘保持 HOLD。

### R23.7 窄续接：本窗证据查缺，不追认资格（V1.32）

**`btc5m-live-1d6a37813fbe4b7e` 保持 `DISCOVERY_ONLY / NO-GO`。** run 4250 与主控后续有界 JSON/Markdown 盘点沿用，不重放旧审计。续接仅核原受控 `data/reports/2026-11-29-btc5m-controlled-paper/evidence/` 的目录条目、已知 run／同名 `launch-attempts/<run>`／`post-stop-read-1d6a3781-01` 的角色与已有交接指针。能定位两份原件及原准备记录；没有定位到有明确出处的第二份本地可信归档、独立提交回执或可核验的等价原件证明。两份原件在 Git 忽略范围，工作树存在不等于不可变存档；§R23.1 的发布档摘要只绑定制品，不绑定本窗原件。此为上述范围内「未找到」，不推断所有环境均不存在；无明确归档源即止，不读取原始敏感载荷、不补写旧档、不以事后 hash 替代来源。

- 原启动两份成功旧读各 40 条声明，属旧启动时点，只可作已有局部证据；不是停后双读，也不为 `A0/H` 提供独立实收归属。停机发现性读 exit 4、7 条结算匹配（该投影 50 条声明），不是资金锚、逐笔到账或任一次新鲜成功读。保留 §R23.5 的全部未闭合项；当前不给本窗推算 `B_next`。
- 如以后提供已存在的可离线复核归档，只验其生成/提交时点、独立权限、版本及角色全集，确认从启动到停机的同一 run、窗口、候选及原字节，并核 §R23.5 尚缺的逐单、资金和区间证明。原字节过关也不等于可接管；只要其余权威缺失仍原拒绝，历史前置失败时 0 新读；本续接不做新读，也不接受在工单或原目录补写的摘要。

### R23.8 未来最小留证：沿原链路，区分已留、未输出与未采集

原 `scripts/start-btc5m-live.sh`、原账户锁与治理顺序不变。下表的最小私有投影和保存点均为候选；不改变 Rust 交易 producer、公有 `btc5m-reconciliation-read.v2`、终态语义或旧特例。不新增进程入口、认证次数、自动启动、服务或公共接口。若不能在既有信任边界内传递，就单独裁定，不假定存在证据存储或服务。

| 分类／事实 | 真实来源与采样／留存点 | 未来使用与限制 |
|---|---|---|
| **已留可用（需外锚）**：原身份与时点、声明顺序、局部账与审计 | 旧公配的 `C0`、`btc5m_launch.launch` 的 `attempt-reserved`（有序 `D0`、汇总 SHA）、原两读/汇总与轮转、controller 的 `started`/`live-context`、`LiveEventStore` 严格流/`ended`。保留原读的余额/Gas、结算摘要与读代，不改变原输出。 | 原锁内 `_stopped_window`/`LiveRelations`；从受信绑定验证 `B0=C0`、原 STARTUP 数值和最后完整检查点的关联，局部声称不自动成为资金锚。冻结 `D0`；只从已证实的场馆归属按原次序生成 `D`，包括 Final 零成交。 |
| **原生已验证、未输出**：逐单终态、成交经济事实 | `startup_history.rs::reconcile_account_history` 仅在 `read_order_execution` 通过页、原会计、`Closure::Final` 判断后留证；`fills.rs` 的 `own_legs`/累计核验在返回快照前已有量价、费种与费用，`account.rs::ChainRead::settled` 在原有成交结算 receipt 验证点有经验证的来源。返回的 `HistoryRead` 不是这些事实的全量传输：`EconomicLeg` 依 history scope，cache `ProvenHistoryOrder` 只留 token/side/net inventory，`ExecutionSnapshot.tx_hash` 仅首笔。 | 只从通过验证的同一读代私有提取：`D` 中逐单的 hash、场馆 order、market/condition/token/side/账户、Final 水位及其固定块来源、完整覆盖，逐腿唯一已验证来源（链/块/交易/腿索引或等价可核验 ID）、量价、抵押费/份额费与订单净现金/份额；零成交显式空腿，未知费不填 0。同 tx 可有多腿，不能拿首笔 tx、REST fingerprint、数组序号或总额作唯一性证明；原校验不能给某腿可靠来源则该腿仍缺证，不另读补猜。 |
| **原生已采但未输出完整锚**：精确样本身份 | `account.rs::chain_read` 在 `ChainRead` 留固定块高度/hash/时刻，`balances()` 在该高度读抵押与 Gas；`runtime_claims.rs::read_runtime_account_observation(None)` 返回快照，`btc5m_reconcile.rs::run/project` 输出的前后块是外围观测。 | 私有投影留实际余额请求对应的账户/链、块身份、时界、资产/付款方，与原始观测和读代绑定；按高度读不自动证明重组期间结果属于先前 hash，也不使 REST 与链原子取样。若现有权威不能证明稳定同视图、唯一归段或历史检查点的真实块身份，锚未知，不能把外围块、最后成功时间或另一读的锚借来。 |
| **启动读未采集**：实际到款唯一归属、余额区间全集 | `official_settlement`、`claimed_cash_matches` 是官方结算与应兑等式；启动 `None` 不走 `closed` owner 的证明分支，不能借用 R22 或把已读成交 receipt 当成兑付 receipt。空仓列表也不等于逐 token 的链上消化证明。既有余额点不采区间抵押与必要 Gas 全部变动；`balances()` 的抵押属于 trading owner，Gas 读 signer（代码亦区分由服务方承担的支持路线），不能混记。 | 需既有独立等价记录或另批最小读：按同一账户/资产路由，把官方结算、已证库存的消化、唯一成功到账腿（块/交易/腿、受益方、资产、金额）绑定；给每个有界区间完整抵押流水及必要 Gas 的实际付款方/费用/变动证明，含外来资金、抵销与迟到活动。仅有成功 tx 或仅找到一条同额转入都不能证明归属或全集；Gas 需覆盖付款方适用的非日志变动，单凭余额、ERC-20 日志或 tx 数不足。 |

**最小传递候选（需先批私有数据边界）。** 仅在上述 Rust 已有采样点提取，不重读：`fills.rs`／`account.rs` → `startup_history.rs`／`runtime_claims.rs` 的同次读私有结果 → `btc5m_reconcile.rs::run` 成功写独占的有界私有投影 → `local_signer.reconcile_account` 在原命名空间受限读回 → `btc5m_launch.prepare_account`／`btc5m_account_recovery` 绑定严格旧证、同一配置/有序输入/reader pin/调用及 v2 原输出摘要；原 v2 与公开汇总无新增字段、stdout/日志不带私密事实。不扩大 `OrderVenue` 公共接口或把数据放入事件 wire；无可沿用的私有传递边界则停。双读各自验证已固定预期和其对应覆盖，不跨读拼接。旧 `B0` 可来自已绑定旧公配，但 `H` 必须由经验证的继承期到账给出，`A0 = B0 + H` 要与启动完整旧读和 replay 交叉成立；`A_last` 只有在完整、可绑定的历史观察才算检查点。已证到账和成交按真实时序分别校验 `(A0, A_last]` 与 `(A_last, A_read_i]`，同时独立核 Gas，不得在两段间重复同一腿。区间名中的符号指这些余额各自对应的可验证采样边界，不按余额大小切分。

**先决条件与双读不可倒置。** 未来窗口的原启动采样留 `D0/B0/STARTUP`，已有合格运行审计/已批准的资金锚来源留 `A_last`，停止时封存实际已观测材料。停后到账或 Final 只能由新一代可独立验证的权威证明补充到独立证据引用，不改旧 run。`D`、逐单归属、`H/E` 与 `B_next=B0+E` 必须在下一次原准备的首读前闭合；该候选私有投影可留给后续窗口或验证已绑定期待，不能拿这两次新读反推首读输入。当已有历史不能补齐终态或某段资金全集时，不存在零增读的闭环；尤其封存到停机并不覆盖停机至新两读。每次读的 `A_read_i` 仍须有可验证的增量覆盖直到本样本的实际截止（可复用共同前缀，不得复用已过时尾段）；没有既有等价权威、或需要改变先判历史再双读的正式合同，返回上游，不能插入第三读。

### R23.9 未来原件写入时绑定、审批项与停止线（仅提案）

**只在已确认独立存储可复用时采用两段封存。** 准备/起跑沿 `btc5m_launch.launch`、`btc5m_control.run_live` 和 `LiveEventStore.__init__` 的既有耐久写入点捕获原准备、相应 guard/activation 快照、两读与汇总、轮转/dispatch、`started/public-config/live-context`，按各角色形成启动绑定；用 controller 实际启动证据交叉核对 dispatch 意图。`LiveEventStore.append` 只在完整行写入、fsync/原读回后累计同一打开对象的原字节摘要、长度与序号，不改 order ACK 顺序，也不在每个 ACK 加存储请求。`finish_live_evidence` → `LiveEventStore.finish` 写入并读回 `ended` 且 child 已退出、实际末帧对齐后，封存原事件全流、末帧和适用停机记录/证据，引用启动绑定及原生退出事实；已停止的后续来源分开提交，不替换封存。每段清单固定角色全集、相对名、长度、原字节摘要与受控 run/窗/账户/候选/时间/版本，明确适用角色，不能事后用「可选」掩盖缺档。原件需可在保留期内取回；如独立存储只保留清单，仍须能从受控副本取原字节并核其摘要。

原本 `O_EXCL`＋fsync＋读回仅解决本地写入，不是独立证明。最低外锚是**已有、由运行写者之外的权限控制、不可覆盖的版本记录**，能在上述写入边界对确定字节／清单作耐久确认，下一次原 launcher 在独立可信索引中按同一 run/窗查版本并离线核验。需要分别证明写入者不能替换锚或事后补作当时的提交时间、reader 不会被引走到自带信任元数据的副本。可直接复用满足条件的既有快照/归档，不必再建存储；没有已知可用目标，不以本地同目录 sidecar、另一个同权限目录、Git 忽略路径或 guard 自签替代。不动原 guard/授权、事件 schema 或交易签名机制；若存储需要网络、凭据或延长既有锁/ACK/停机边界，本轮不接受，另裁定。

| 待主控／Pascal 裁定（目前未批准） | 最小触点、容量与停止线 |
|---|---|
| **P1：Rust 私有只读投影／Python 可见性**，只复用已发的读 | 仅 §R23.8 所列 Rust 采样、`btc5m_reconcile` 私有落盘和原 wrapper / launcher 消费边界。原每页请求 100、`MAX_PAGES=20`、单次 reader `timeout=300s`、原两次及 900s 新鲜度均不增加；候选每次私有投影先沿原样本读界以 ≤1 MiB 评估，按累计字节、声明/腿计数及实机 argv+env 容量预验，独立样本开销按两份计；分页、清单过大、唯一性不足、缺证或写入失败时拒绝，不截断、压平、补读。是否有相容的私有数据边界和真实容量仍待核定；若须变 reader 制品即另走发行身份/G3 裁定，当前不换任何 pin。 |
| **P2：独立资金/库存/必要 Gas 权威或最小新增只读范围** | 优先指定现成可离线验证的账户账单或规范链证及完整性证明；否则才评估在 `account.rs::ChainRead` 的原认证只读边界按同一链、一个绑定账户（含实际付款方）、D 涉及的资产/market/token、精确区间补证。另批覆盖能力、按窗块数/页数/请求数与响应字节和墙钟预算，费用/付款证明模型、确认/重组规则及能覆盖非日志类变化的来源；目前**额外额度为 0**，不能把已有 RPC 方法或 R22 限额当许可。若在可批档位内不能证明各区间全集、受益归属或稳定锚，拒绝，不退回查余额／加第三读。若要改变权威、读顺序或正式准入，先回 RFC/SPEC；本卡不修改。 |
| **P3：复用可信存储及写入/保留权限** | 明确目标、权限隔离、同步确认时限、保留期和可取回性。触点仅原 `launch`／controller 起止及 `LiveEventStore` 的已验证字节，后续原 `_stopped_window` 只验不修。容量候选：原事件流沿 `read_live_run` 的 64 MiB 文件界与现有 64 KiB 帧界；其余按既有角色上限加总，并加 P1 每样本 1 MiB 的候选上界及独立来源实际核定配额；按启动和完成各一次耐久确认，不做每行归档写。无可复用目标、预算越界、保留过期、确认失败/不明即该窗不可供通用接管；不能用重写或后台补提交生成当时证据。若无法不改变原下单 ACK、退出、锁与屏障顺序，则停止该方案。 |

**必要反例（D23-02/03/05–08 的补充，未执行）。** ① 启动封存有回执，进程异常退出、末帧或 `ended` 未确认、清单缺成员、确认返回不明、落盘部分写：都无合格关闭证明，原停机结论不变；成功写了 `ended` 但有 signal/forced cleanup 也不入围。② 同目录原件和 sidecar 一起替换、同一清单换窗/换版本、借用启动读、同一路径换代、封存后原件不可读：拒绝；若在双读后才发现漂移，仍沿 §R23.4 当点终止，已发布副作用如实记录，不回滚重试、不交接。③ 未兑付而同额外来入金、合法兑付但另有相互抵销外来流、重复/错 owner 的腿、任一分段 ±1 atom、缺付款方 Gas/快照确切块或重组不一致，即使两次 v2 相等也拒绝；零兑付不得当成零库存。④ 按 D23-01 用两个独立窗作正对照：一窗含 Final 零成交订单及另一笔已证带费零派彩成交，另一窗含正确受益账户、带费成交与前后段已证现金腿；检查封存独立可取、每条腿只计一次、两次真独立读及原锁/CAS/交接与旧分支边界。不是本窗准入，也未执行验收。

**停手线：** 当前三项裁定均开放，R23 实现 allowlist 仍为空。只允许主控先确认来源与必要性并分别批准 P1/P2/P3 中真正需要的差量；不能把留证可行、权限获批、技术验收和窗口资格互换。当前 Rust producer、Shell、原双读、锁、CAS、屏障、风险/策略/限额、已发布特例与未发布 R22 不变。后续若经主控复核并授权，开发 `yquantdeveloper`、独立验收 `yquantreviewer` 分别用其实际 run 验证 `gpt-6.2-sol / openai-codex`、无 fallback 才签收；本续接不派单，不改发布。生产账户/链/网络、凭据、签名/下单/兑付、激活和 guard 写入、实现与独立行为验收均 `NOT_EXECUTED`。

### R23.10 `btc5m-live-1d6a37813fbe4b7e` 一次性人工收尾评估 — DRAFT / NOT EFFECTIVE

**裁定：NO-GO，现有证据不能证明此窗可按等风险新路径收尾。** Pascal 仅同意设计与独立审查这一窗。保留 `DISCOVERY_ONLY / HISTORY_REQUIRES_TAKEOVER`、原 `READ_UNAVAILABLE` 审计分类与 `INCOMPLETE`，实盘 HOLD。下文只回答哪些事实可证、什么证据可以推翻该结论；不批准生产准入、实现、发行、屏障轮转或重启。这里的「人工」指另行审批并对来源负责，不是以人工判断替代消费者或清除屏障。§R23.1–9、RFC V1.24、SPEC V1.25、所有其他窗口与既有耐久档案原样保留。

**冻结输入。** 只复用[证据报告](../../../data/reports/2026-11-29-btc5m-takeover-evidence-sample/report.md) §§6–12 及既有脱敏投影。报告 `evidence/` 下的三份材料按原字节核对如下；SHA-256 锚定的是本次复核输入，并不证明旧审计在原写入时曾被独立封存。

| 冻结材料 | SHA-256 | 可证边界 |
|---|---|---|
| `public-bsc-1d6a-window-reconstruction-02.json` | `d8c4162cbe9b53588a934806a990402d949cb2d8442898ba6feea7db767c5668` | §12 已完成的有界 USDT census；该过程 exit 0 不是 native 对账 exit 0。首批 exit 4 因预算截止，不是本结果，也不是场馆对账。 |
| `public-bsc-1d6a-projection-replay-bundle.json.gz` | `3798483e5d9eeaaae1b79b6673998a53b64a31caaa8b3d0016062ad592ff434a` | 派生字段可离线复算；没有原始 RPC payload 或旧应用的独立档案。 |
| `order-detail-authorized-release/orders-once.jsonl` | `95e3b7ed7db2d693f0ab5f77365e06356fb66b1ae270deaf9e20046687c00ec8` | 三笔指定订单各为官方 `CANCELLED`、`amountFilled="0"`；原生查单退出码未采集，回执不是全账户订单历史。 |

**逐项证据与缺项。** `已证（限域）` 不是准入。整窗资格要求下列谓词同时成立，不能以一项的强证据补另一项的空白。

| 必要谓词 | 已证事实及范围 | 未知／阻断；精确来源及最小补件（不在本轮执行） |
|---|---|---|
| P1 原 guard／账户／run／配置、控制权与停机真实来源 | 报告 §8 和 §R23.7：同窗本地 `started/public-config/live-context`、启动 seed 与原双读可相互印证；`attempt-reserved` 绑定旧汇总，`launch-dispatch` 表示意图；`candidate_digest` 约束候选及公配身份。报告 §5 的原分支是 `HISTORY_REQUIRES_TAKEOVER`，并非现场 RPC 或策略错误。 | 无独立保留的 `events.jsonl` / `ended.json` 原字节绑定；现场 guard/activation 本次不读。既不能确证原首发停因、单次真实 controller 交接及停后无发送权限，也不能由现算 SHA、原 `dispatch` 意图、旧候选 pin、前序窗 `execution-audit-recovery` 或链证推得。最小补件由主控给出明确的既存同期独立归档版本/提交凭证及角色全集，逐项绑定原账户（venue/chain/trading owner/signer/mode）、原 host/存储绑定、完整旧 `ARMED` guard、旧 activation、run/风险窗/授权/公配/候选、真实启动与停机；或在另订的正式合同中验证独立同期控制面记录能证明**每一个**被替代事实。没有来源则停止，不再本地泛搜、不回填。 |
| P2 有序声明、提交全集与晚到边界 | 两份旧启动成功读各回显 40；发现性读为 50 条声明、7 条当窗结算匹配。报告 §6：官方 `/v1/orders/matches` 对 10 个已知哈希（不限时间）及同账户窗两路各一页，得到相同 7 条自有成交腿，范围内未见额外或晚到成交；两路是同一源的不同过滤。§10 仅闭合 3 笔指定零成交。 | 不能从 40/50/7/10 定义全集，未匹配不能当未发送或零成交；隐藏的已受理零成交单、丢 hash／响应时发送、窗口边缘迟到入账均不能由净现金或匹配接口排除。需 P1 绑定的原启动有序 `D0`、全部本地 attempt/预留/出站及确认记录，与原账户**全状态**受理、拒绝、终态及匹配历史的可验证范围/完整分页/水位对账；逐一闭合未知提交（丢 hash 亦须完整官方历史，默认 `OPEN` 列表不够），从第一确定归属的原时序生成 `D`，保留零成交、拒绝重复/冲突、排除已证未发送或未受理且无成交；还须证明停机到每次新读无未解释晚到成交或尚可执行订单。只接受既存可验官方导出或经另批的最小等价权威；导出能力/覆盖未证明。 |
| P3 终态、归属和两类费用 | §6/§11 的 7 条已知自有腿，市场、token、份额、适用费用与旧投影相符，USDT 净腿合计 `-6.9382 USDT`。§7 两笔本地末次 `UNPROVEN` 的订单在已确认块 `136460000` 有精确 `OrderFilled`、`isFilledOrCancelled=true` 与 `remaining=0`，已过签单到期；证明链上全额成交无余量，不等于原场馆终态枚举，亦不回填降级帧。 | `matches` 不是逐单枚举；旧流上曾出现 `FINAL` 不能独立闭合全体，也不能重记旧已应用增量。对 P2 的每个适用订单须有原 `Closure::Final` 所需的权威输入与覆盖，补未证的场馆终态及 `(attempt, signed hash, venue ID, market/condition, token, side, account)` 明细；唯一链/交易/腿身份，对拍成交量价、净份额、净现金、抵押费和份额费、及预留释放和已应用水位。补件来自经绑定的原记录和官方逐单/匹配、固定执行结算证据；`project` 的声明回显不传这些明细，不接受金额相同或缺费填零。 |
| P4 既有与本窗全部结算、实付和剩余 claims | §11–12：一笔归属于 market `4876308` 的成功派彩 `+2.2736 USDT`，为已核实的真实现金腿；发现性 7 条是当窗**投影匹配**，不是 7 笔收款。 | 旧启动的全部 `claimed_win`/`settled_zero` 及先前实收 `H` 无独立逐腿闭包；一笔实付也不排除其他待兑/残余。需原启动两读、已可信绑定的过去结果/入账及当前窗全部官方 market/token/结果（含胜负 token 映射、无争议终局）、库存和消化证据；每笔正兑付按 `floor(Q*r/1000000)` 与同账户同资产唯一到账腿逐 atom 核对，旧/新增归属分开。零兑付率不等于零成交、零链上残余或正现金；按原合同证明并披露剩余零价值份额，不拿空仓列表替代逐 token 证明。`claimed_cash_matches` 只核预算加应兑总额，启动 `runtime_claims(None)` 不给运行时 `bound_claims`。无法解释的剩余库存、预留、任何未兑付或归属不明均拒绝。 |
| P5 分段抵押 atoms 与采样边界 | §12 对同 BSC USDT 合约及交易账户的 `(136405132,136428933]` 核 23,801 链接块头、4,903 候选块 `receiptsRoot` 与 562,249 份回执，已知派彩正控通过，不依赖 §11 正控失败的 `eth_getLogs`。仅 7 笔成交转账加 1 笔实付，净 `-4664600000000000000` atoms；三个重构区间 `(136405132,136414497]`、`(136414497,136414847]`、`(136414847,136428933]` 的实际变动依次为该净额、0、0，三个 residual 均 0。 | 这些是重构剪点，不是原程序内层取样块（§9 是先前近似剪点）；不能据 `block_before/after`、相同余额或存档时间升级为 `A0/A_last`。需独立来源把原启动与完整检查点绑定到实际样本或证明其全部可信候选范围对逐腿归段和余额均等价；另须在将来对 `(136428933, A_read_1]`、`(136428933, A_read_2]` 各自补上到真实读截止的同账户/资产、同规范链视图的完整资金腿/状态覆盖（共用前缀可，尾段不可复用）。须能归段且排除同额抵销、账外补款，不以相同快照、区块高度或零净差代替。现有 v2 不采该尾段；若无既有等价来源，先裁定 P2（§R23.9 的资金权限项），本轮额度为零。 |
| P6 Gas 同付款方、同范围及政策连续 | §12 固定归档 RPC 在经核端点读得 signer nonce 恒 `2`，trading 合约 nonce 恒 `1`／代码同一；据此推断仅该区间无直接发起交易，直接 Gas `0 BNB`。八笔外层发送方是第三方，合计支付 `0.0003179606 BNB`，不计旧账户成本。 | 归档 RPC 状态读不是独立 state trie proof；不从 BNB 余额持平推总支出，也不覆盖其他付款/链下成本、内部资金变动或存档剪点后的 Gas。需以原固定 signer 为 payer 的可信固定块状态/付款账（如可验证状态证明或等价独立权威）消除归属与必要支出缺口，覆盖原及新读区间且解释适用非日志变动；按原 `MIN_GAS_ATOMS`、BNB 消耗预算与停限分别验两读。未知不填零，BNB 不折抵 USDT。 |
| P7 原预算、已实现亏损与 latch／硬停连续性 | 公链净减少 `4.6646 USDT` 必须保留；在证明所有库存/claims 成本已闭合且无外部流后才可作为本窗已实现经济损失的交叉验证。已知经济腿不是原风控全轨迹。 | 需 P1 的已绑定旧公配 `B0=C0`、真实 STARTUP `A0=B0+H`、末次可信完整快照 `A_last`、原逐事件 `R/U/NAV`、预留、有效 mark、latch、停因及授权限额/累计风险承接，由原严格关系及独立经济腿验证。不能因最终净减小于旧阈值就断言从未触发浮亏/latch 或其他硬停；未知、曾触及原阈值、未解决硬停均拒绝。不得把下一预算作为重置点；若原消费者不能证明继承已实现亏损、累计风险余量与 latch，不能交接，即使两次读成功也一样。 |
| P8 两次当次完整原生读及交接 | 无。原启动成功读在旧窗口开始；停机留存 exit 4 为 `DISCOVERY_ONLY`（`positions_match_history=false`、`complete=false`），另一次 exit 3 `READ_UNAVAILABLE/RPC_RESPONSE` 未产生账户投影。 | 仅在 P1–P7 的历史部分、授权与固定输入先通过后，才可另行验证两次当次样本及各自区间、风险不变量，见下文；不重播、补第三读或用旧 4/3 洗成 0。两次 v2 相等亦不能证 P1–P7。 |

补充采样身份：报告 §12 的四个重构点余额为 `92.3091129862273238 → 87.6445129862273238 → 87.6445129862273238 → 87.6445129862273238 USDT`。P5 区间右端 `A_read_i` 指该余额样本的真实截止，不是余额值；未来若需新增资金取证，须经 §R23.9 的 **P2 资金权限**裁定，不能与本表 P2 订单全集混同。原 `btc5m_control.py::run_live`（2052–2077）从新公配构造预算/风险上下文，`src/bot/runtime/live_control.rs` 的受控运行构造（1243–1288）初始化 `loss_latched=false`；没看到这条路径消费旧窗 `R/U/latch` 的继承凭证。单改 launcher 或把亏损写进审阅清单不是原生风险继承。若没有能经原消费链独立验明的连续性机制，维持 NO-GO，不提出调限额、借新窗重置或改运行时来凑路径。

**可证伪的判法。** 先独立闭合 `D0/D`、`B0/H`、逐单净 USDT `E` 与历史风险；用 `A_last = A0 + E_before + P_before`、`A_read_i = A_last + E_after_i + P_after_i` 逐段守恒，其中派彩项 `P_before/P_after_i` 只计 `A0` 之后已证归本窗的唯一实付，不把先前 `H` 或检查点前入账重算。仅原预算语义与风险连续性已证时，固定正整数 `B_next = B0 + E`，不得纳入新增实付 `P_new` 或反推预算；两读各验 `A_read_i = A0 + E + P_new = B_next + H + P_new = B_next + Σ完整 claimed_win.claim_atoms`。逐笔身份和覆盖先于等式；差 1 atom 即失败。即使报表、派彩与历史链上余额完全相同，「漏掉一笔无成交受理单」与「原已发单全集」不可区分；「盘中触发硬停后回升」与「从未触发」也可有同一最终现金。因此 P1/P2/P7 任一独立缺证已足以否定等风险资格。只有逐项出示上表来源、填齐其历史缺项并两次当次读和原交接门禁均通过，才可改变判定；这里只闭合限域资金与已知样本，不产生 `B_next` 或准入清单。

**方案比较与正式门禁（无生效修改）。** 选用现有 fail-closed：保留原屏障和旧 `INCOMPLETE`，用 §4.7(6) 核对可证事实并记录缺项；§4.7(6)–(7) 足以支持这种人工判读与继续阻断，不构成轮转命令。若后来找到可信原件且满足现行 §R23，按现行合同审核、不需改写历史；不能借 §4.7 的人工条文替代 §R23.1 的可信原件门禁。若要以等价来源代替该门禁，即使只限 1d6a，须另订正式窄修订：RFC §R23.1–3 明定唯一身份、与原通用规则隔离的替代来源/批准边界、继续保留 anchor discovery-only；SPEC §R23.1(1)–(3) 精确定义每一被替代原件事实与有序全集的独立证明，§R23.2–3 冻结消费者可见证据、完整结算/区间/Gas 和风险闭包，§R23.4–5 规定两读及一次消费且不追认旧回执，§R23.6–7 增加准确的负例和停止线。§4.7(1)–(7) 的锁、持久屏障、完整人工核对、累计风险与独立授权不是豁免项；如新增生产轮转行为须在 §4.7(6)–(7) 明确其授权和无手工清除边界，保留 §4.4 损失/Gas 语义与 §4.7(8) 独立验收。顺序是主控先确认有可验的同期独立来源（没有就停），再审验所需最小场馆与资金权威、风险连续和既有消费能力；只有确证有路、Pascal 明批窄合同并经独立 Design/G3 审查才考虑实现，之后还需独立离线真实消费者验收、单独发行与操作授权。审查通过本草案不是通过其中任何一项门禁。

**若将来补齐才重审接线（不是可实施候选）。** 最小信任对象应由独立已批准的发行身份固定一个版本化清单摘要；清单绑定且仅绑定此 run、原全 guard/旧 activation、账户/链/模式/存储、原风险窗/授权/候选/公配以及这一次获准交接的身份，并固定每个必需证据角色、长度、原字节摘要、来源权威、覆盖/截止、`D`、预期资金和风险。不从调用方路径/CLI/环境或文件自报摘要选择信任根；可变旧断言只能相互佐证，不能作唯一证明。只读在同一文件对象上严格验字节与语义；缺件、歧义、截断、替换、同目录侧车一并被换或任何事实缺证均失败，没有通用 fallback、override 或任意窗口 allowlist。

- **唯一原入口。** 仅触点定位（均相对 BOT）：`tools/predictfun/btc5m_launch.py::_main`（1276，原 `AccountLock`、`_check_old_guard`/`_old_activation` 在 1326–1359）、`_stopped_window`（789，有序兼容去重在 855，不可复用为证明；1000–1006 进既有 qualifier 并原样拒绝）、`tools/predictfun/btc5m_account_recovery.py::known_read_unavailable`/`qualify_read_unavailable`（27/106，115–118 的旧制品 pin 不改）。若且仅若正式窄合同成立，在原 `--auto-prepare` 的同锁历史判定处显式选择完全匹配的独立一次性资格；其他历史分支优先级不动，不在旧 qualifier 抛错后兜底，也不改变手动路径。源核对是纯本地判断，证不齐即 0 次新读。
- **两读和原验收。** `prepare_account`（1133）沿原 `local_signer.reconcile_account`（456，固定二进制与摘要）两次独立调用。从首读固定同一候选/配置原字节、`B_next`、身份与有序 `D`，用 `_pre_send_fresh`（1102）的输出字节/顺序/900s 时限规则，第二读起点不早于自身调用与第一读完成中的较晚者。每一读真实 exit 0、严格读回与 wrapper 一致、`read_only=true`、身份/观测范围、完整分页与解释均为真，并显式 `positions=[]`、`open_orders=[]`、全 `claimed_win`、`settled_zero`、抵押和 Gas；不继承 `_cash_snapshot`（1066）缺键默认、健康首读可用 4 / 反推预算的分支。`startup_history.rs::reconcile_account_history`（578、801–814）原生内部核逐单 Final、分页及账务；`btc5m_reconcile.rs::run/project`（567/415）只暴露回显和聚合，不能声称其提供逐笔来源。每读先与外部可信逐项期望、各自资金尾段及未变风险核对，再按 `_account_facts` 和 `btc5m_payout_recovery.fresh_history_matches` 的规范多重集语义比较两读；不同金额/条数、同额异源、缺腿、过期或重复均拒绝。原 `preflight`（135）继续校验实际消费的配置与汇总输入，不能替代逐项证据；现有 producer 若不能提供足够的采样绑定或其他权威不能补齐，停止而非新增读、换 pin 或切换入口。
- **一次消费与失败状态。** `launch`（256，321–341）沿 `read_barrier` 全旧快照、原 `validate_activation` 与原发布/读回，最后于 `_main.rotate`（1404–1411）在原账户锁下用完整旧 guard 的原 CAS（单文档匹配恰一条及确认读回）消费；发布前与 CAS 前复核冻结证据/配置/原生输出、新鲜度、资金与风险绑定，以及相应阶段的 activation 字节。仅 CAS 本身是单文档原子点；原窗口/原 guard 缺失或漂移、旧 activation 已变或状态不明都不具备可重用身份。`_main.dispatch`（1413）只是交接原合作式锁给 `btc5m_control.run`，不声称覆盖其他客户端；按 §4.7 必须排除其他活动写者并证明无尚可执行旧单，做不到就不交接。CAS 或读回失败/歧义不交接、不重试；若 activation 已发布、CAS 可能生效或 controller 边界故障，按实记录状态，不承诺回滚或跨文件、Mongo 与 controller 原子。原档、旧风险状态及其他窗不写；不得人工清 guard。没有独立 launcher、队列、cron、新服务、策略/限额变更或归档改写；当前实现 allowlist 为空，只审本 Design，其他触点均未变动。

**最低反证组（仅审查规格，NOT_EXECUTED）。** 沿原 parser/main、严格 reader、原锁与 CAS 消费者观察读/发布/CAS/读回/派发，不能注入 `eligible` 证明自身：

| 扰动 | 预期拒绝与副作用上界 |
|---|---|
| 缺件、替换/截断原件，清单与来源同时变更，错 guard/run/配置/账户/授权、证据重放 | 历史处立即停，0 新读、0 发布/CAS/交接；双读后才发现替换也止于当点，不掩盖已有发布。 |
| 漏掉零成交单、未解释提交、重复或错顺序、晚到成交或未结 claim、归属/费用错误、曾触发 latch 后回升 | 前置可判即 0 新读；尚需新鲜证据才可判则在第一次可判的读停止；均不得发布/CAS/交接，不改旧档。 |
| 同额外来补款/抵销、同额换 owner、任一分段 ±1 atom、存档到新读的尾段缺口、必要 Gas 或真实样本边界缺失 | 即使两份投影的金额/数量相同也拒绝；不补读、不拟合预算。 |
| 首读或次读非 0（含 discovery 4）、缺键/非显式空、样本重播/过期、第二次漂移 | 分别至多 1/2 次尝试，0 发布/CAS/交接；首读失败不发第二读。 |
| 同账户并发、activation 漂移、CAS 命中 0／超时／读回不明、已消费重放、交接故障 | 锁争用者 0 次新读；不会二次消费或派发；CAS 未确认则 0 交接，即使已发布 activation 或 guard 已变；不盲重试或回滚。以原其它窗和特例的接受/拒绝及旧归档不变作回归。 |

本卡只完成静态离线设计。外部新取证/认证、原始私密材料与生产状态、真实双读、行为验收、实现、发布、签名、账户/activation/guard 操作均 `NOT_EXECUTED`；独立 review 只审草案，不批准本窗准入。

<a id="r23-1d6a"></a>
### R23.11 历史：1d6a 检查点与双制品方案（本次已由 R24 取代，不再执行）

**仅 1d6a 的离线草案，不授权实现或实盘。** Pascal 批准 `btc5m-live-1d6a37813fbe4b7e` 同账户的现金等式差分及更小方案：原启动计时外补长段并独立验证，原两槽各验完整短尾。只废止 run 4271 所评估的逐槽长段普查，不改其历史阻塞判断、完整覆盖或信任边界。本窗沿用未触及 20 USDT 硬止损的操作者历史裁定，不重做旧阈值审计、不覆盖实际锁存、矛盾或其他未解除硬停。保留 `DISCOVERY_ONLY / HISTORY_REQUIRES_TAKEOVER / NO-GO`、旧 `INCOMPLETE`、既有 runs/裁定及实盘 `HOLD`。不改通用 §R23、未来封存、其他窗、手动路径或正常启动。

**冻结口径（仅本节纠正 4263 的两条 finding）。** [冻结报告 §§7、10、12](../../../data/reports/2026-11-29-btc5m-takeover-evidence-sample/report.md)：两笔 `OrderFilled` 实际在 `136406139`、`136406795`；`136460000` 是过期后的 `isFilledOrCancelled=true / remaining=0` 状态读，不是成交块或原生采样。三笔指定 `CANCELLED / amountFilled="0"` 复用冻结回执，不重查。`(136405132,136428933]` 的回执树只证明同账户同 USDT 的 Transfer 覆盖；四个余额是固定块归档观测，三段 `0 atom` 残差以该观测为条件，不是 `stateRoot` 状态证明、实际旧取样证明或锚后无同额抵销。冻结派生包的 SHA 只固定字节；归档 nonce 支持有界直接 Gas 推断，既非状态证明也不覆盖后续；八笔交易由第三方付的 Gas 不计本账户。

**闭合清单。**

| 状态 | 已核、可接线或当次仍未知 |
|---|---|
| 历史样本通过（限域） | `launch-attempts/…/reconciliation-pass-{1,2}.json` 均 complete、同账户现金 `92.3091129862273238 USDT`；12 条 `claimed_win` 按 `(market_id, token)` 排序全字段相同且唯一，和为 `25.437112986227323798 USDT`，加原预算 `66.872000000000000002 USDT` 复得该原启动金额。它们是历史投影，不是 12 份实际到账原件。§12 的 `[起点资金状态] − 6.9382 + 2.2736 = 87.6445129862273238 USDT`，差 `0 atom`。旧公式若保留这 12 条并加本窗实付，会高估 `6.9382 USDT`；所谓 `18.4989 USDT` 未解释资金不成立。此为历史点核，不是当次 preflight。 |
| 设计可落点（未实现） | 仅本窗替换重复现金等式：各槽独立验 `cash_i = A_start + Σ Δ_cash`，右端是锚后至该槽同读可信 finalized 截止的逐笔有归属净现金。按链/资产/账户/块哈希/tx/log 与原订单或结算唯一身份核验；锚中已有历史派彩不再加，锚后实付只计一次。固定预算、预留、风险门、实际资金充足、Gas 及持续现金差分不变。等式不能替代流水全集；缺段、未知同额进出、重复腿或差 1 atom 一律拒绝。 |
| 当次真实输入未得 | 尚未准备实际 C；C 算法和批准绑定、两槽短尾/资金/终态/结算/无未知占用、当次独占、锁、全 guard CAS/读回与发送链均未实测。样本不是检查点或交易账户双读，不增第三次原生对账。 |

**历史现金锚：等价证据已入稿。** [主控已验的 start-anchor bridge](../../../data/reports/2026-11-29-btc5m-takeover-evidence-sample/evidence/public-bsc-1d6a-start-anchor-bridge-01.json)，主控原验证 exit `0`；本轮只核文件身份 SHA-256 `1e95ec6f9720f7c9f50c7a2e4575564b9da08d4a382fcaa5ac8e86379fdd43ce`。桥覆盖 `(136404915,136405132]` 的 217 块，重算并连续相连 218 个头；[原 pass-1](../../../data/reports/2026-11-29-btc5m-controlled-paper/evidence/launch-attempts/btc5m-live-1d6a37813fbe4b7e/reconciliation-pass-1.json) `[136404915,136405019]`、[原 pass-2](../../../data/reports/2026-11-29-btc5m-controlled-paper/evidence/launch-attempts/btc5m-live-1d6a37813fbe4b7e/reconciliation-pass-2.json) `[136405031,136405132]` 的四个边界哈希由两个独立公节点交叉。41 个 bloom 候选块的 4,964 份回执经 `receiptsRoot` 验证；已知成交正控另验，桥区间同账户同 BSC USDT 相关 Transfer 为 0。右边界与[重构 `states[0]`](../../../data/reports/2026-11-29-btc5m-takeover-evidence-sample/evidence/public-bsc-1d6a-window-reconstruction-02.json) 同块同哈希 `0x4b542afcc93db3d0c32c30dd8480ab431e2f05d04d0dbab5af0af63b4003e77f`，归档值 `92309112986227323800` atoms。该归档观察与完整桥合用支持两槽全部可信候选的余额和逐腿边界等价，不以同额端点排除抵销。

仅采用上述等价路线：`btc5m_reconcile.rs:368–371,609–626` 的前后头与 `account.rs:209–239` 的内层 `latest` 分开，v2 不回显原实际用块；桥不补历史内层 exact block、finalized 回执或状态 trie proof（归档 `eth_call` 观察）。`136405132` 同哈希拼接 §12 已封存 `(136405132,136428933]`；`136428933` 是前缀末端，不是期初、当次截止或当次账户证明。任何证据身份或拼接漂移在首读前拒绝；不重取网络证据、不重查旧单。

**计时外一次性准备和独立签收 C。** 固定已证前缀末端 `P=136428933` 的链、哈希及余额；现有主控只读取证算法仅补 `(P,C]`，保留其完整、可独立复核的头／bloom／候选回执树、逐腿、区间现金闭合及旧风险材料。复用 `btc5m-1d6a-census-heads.py` 的 `header`、`bloom_mask` 及 `btc5m-1d6a-census-receipts.py` 的 `scan_one`、`trie_root` 算法；已冻结脚本的事故 `main`、高度常量、缓存和归档状态按高度读不能直接当新 C 输入。钱包状态按 C 的规范哈希独立观测；独立核验者重验 P→C 的块哈希/父链、每一候选 receiptsRoot、收付方向、金额、唯一归属和费用。长段可先核验至中间固定哈希，临近启动再独立验证追加段、签收 C；中间点不是新增启动槽，也不能未验证就进入 C 清单。`cash_C` 必须等于 `A_start` 加已归属至 C 的逐腿净额；不以余额相等认定无抵销。固定 `0 < U_old < L_old`，逐腿/费用证明须足以承接旧风险，短尾若见新增扣款等推翻该已批准上界的事实则拒绝。未覆盖、不可归属、缺旧风险证明或独立核验缺失均不得签收；不补写旧档。准备/核验完全在原计时外，不运行交易入口，也不在生产新增长段循环、第二启动器、服务或依赖。

**绑定落点（设计输入，不是已物化的文件）。** 复用 §3.2 的可信部署操作员及已批准候选身份。部署操作员在原 activation 所在的受控部署目录，以固定只读输入 `tools/predictfun/btc5m-live-1d6a-checkpoint-approval.json` 提交严格、独立的批准记录；证据清单放原冻结报告 `evidence/` 下固定目标文件 `public-bsc-1d6a-checkpoint-current.json`，两件分处部署控制面与证据目录，均不是仓库配置或调用方可选路径。批准记录上限 64 KiB，含 schema、一次性新 run/window/authorization、有效 UTC 区间、候选/原公配身份、旧完整 guard 规范 SHA 与旧 activation 原字节 SHA、账户/链/USDT/部署、独占证据 SHA、`checkpoint_manifest_bytes` 与 `checkpoint_manifest_sha256`；清单上限 1 MiB，绑定同一身份并冻结 `P`（含桥及前缀 SHA）、`C={chain,number,hash,timestamp}`、`cash_C`、长段有序腿及费用证据（如大包则绑定分片长度/SHA、有序腿承诺及 checked atoms 汇总）、`U_old_atoms/L_old_atoms`、独立验证结果/来源身份和截止。原可验证长段材料留独立取证档，不由启动器逐段反查。由原部署控制面将独立验收身份与所批准的清单摘要绑定，信任前提与 §3.2 一致：批准记录固定父目录和可信部署 UID，拒绝不受信写者、软/硬链接和非普通文件，严格按同一打开对象限长/验原字节及规范语义；同 UID/管理员仍是既有信任边界，不冒充抗其恶意改写。调用参数、环境、证据包内自报值及 activation 的 `takeover_ref` 均不能指定授权根。提交者可替换证据目录也不能生成部署批准；若部署保护、当次授权或不可替换的快照无法证实，首读前拒绝。

**原两槽各自验证短尾：来源固定、职责分离。** [主控公开方法小样](../../../data/reports/2026-11-29-btc5m-takeover-evidence-sample/evidence/public-bsc-1d6a-short-tail-capability-01.json) SHA-256 `ed4e19528d868b64d1ab6bd24ac94cbf01f815b464d304c9694f75275e846173`：`(136635915,136635923]` 重算 9 个连续头、8 个 `receiptsRoot`、1,267 份回执，3.154s、exit 0。BSC 官方节点 `https://bsc-dataseed.bnbchain.org` 提供头、按哈希整块回执；PublicNode `https://bsc-rpc.publicnode.com` 交叉核边界，并以 EIP-1898 `{blockHash,requireCanonical:true}` 承担同哈希状态。两源可读 finalized；对较低的共同已确认高度交叉。PublicNode 仅实证固定哈希的 USDT decimals=18、公开 dummy 的 `eth_getBalance` 和不存在哈希拒绝 `-32001`；官方固定哈希正/负控均 `-32000`，不承担状态。本轮只核样本及两算法文件 SHA，不重跑；不把样本当 production P95、完整长段、目标账户状态或场馆双读。

1. 在 `account.rs::rpc` 原只读方法白名单/无认证头的 transport 上取固定双源，仅精确的 1d6a 私有 `ChainRead` 分支可选这对常量地址；原 production `rpc_url`、原客户配置、重定向拒绝及其他读保持。两源分别核 chain id 56，取较低 finalized 高度，另一源按该高度复核重算头及哈希；再各自确认 C 的已签收头。每槽一次冻结 `F_i`，必须可从 C 接续，`F_i.timestamp > max_signed_expiry`；第二槽不倒退，同高度必须同哈希，并检验其独立短尾在 `F_1` 高度仍给出第一槽哈希。当前 `chain_read` 取 `latest`、按高度读，不能原样充当证明；本分支的 `call`／`balances` 将 USDT 与 Gas、validator／owner、应用到的合约状态固定至 `F_i.hash`，不允许换源、`latest` 或退化按高度读。原 REST 不声称固定到链块，保留独立完整分页、声明/终态/结算/占用及跨槽业务一致性。
2. 官方源按高度取 `(C,F_i]` 每一头，重算带 BSC 当前 fork 字段的规范头哈希，接 C 父链至已交叉的 `F_i`；遇不支持的 header 或 receipt 编码即拒绝。按有效 USDT 地址、`Transfer` topic 和零填充 owner 作与方向无关的 bloom 必要条件，候选按哈希获取整块回执，规范 RLP/typed receipt 以 `RLP(transactionIndex)` 为键重算 trie root。严格校验顺序、覆盖与日志身份，对 Transfer 逐一核 from/to（包含相抵、同账户双向及零额事件，不因净额为零跳过归属），逐腿对原订单/结算权威及费用。`receiptsRoot` 只认证回执内容及索引，不认证 JSON `transactionHash/logIndex`：logIndex 从有序回执日志重建；有目标腿的块由 PublicNode 按同一高度返回的同哈希头/有序交易哈希名单与官方名单及回执索引逐一对拍，再绑定原成交/实付业务身份；此处依赖双独立公开来源一致，不冒充 `transactionsRoot` 证明。候选空回执若不能证明规范空根和零交易即拒绝；`F_i=C` 时要求同一已交叉规范哈希，零区块才构成可验空区间。禁用 `eth_getLogs` 净额或空列表捷径；R22 `cash_census` 只借方法/并发形状，不提供根认证、不改其现场逻辑。
3. 原生各自验 `cash_Fi = cash_C + Σ_(C,F_i] Δ_cash`，使用 checked atoms，短尾和同哈希账户事实须齐备；slot 1 的验证结果或数据缓存不得代替 slot 2。复用 `account_snapshot` 的业务管线，不改公用返回型；目标启动 seed 以第二槽 F₂ 作已绑定现金基准，不滚动 C、不新开 reconcile 或第三截止；持续运行的原实时账户与发送门仍验后续差分。未知腿、替换来源、同额错误归属、±1 atom、分页不完、授权漂移均拒绝。

**同槽调用归属和去重（仅目标 native 双读）。** `btc5m_reconcile.rs:602–615` 原外围 `ChainHead.chain_id()`、`head(latest)` before/after 均不发送。`account.rs:209–234` 内层及 `fills.rs:1219–1227` 声明执行核对中的 `chain_read()` 共用本槽同一 `F_i`，不另发 chain ID / `latest`，不改 `fills.rs`。冻结预算按下表分箱，不挪用空余额度。

| 每槽方法上限 | 实际 RPC 归属及可复用事实 |
|---|---|
| 8：身份及锚 | 两源各 1 次 `eth_chainId`、各 1 次 `eth_getBlockByNumber(finalized,false)`、各 1 次 C 头核准、较高 finalized 源按较低高度交叉至多 1 次；同高度即对拍，不重复；余 1 不放行额外读。`F_i=C` 复用同源已核头；槽 2 从自身父链核 F₁，不另起探测。 |
| 96：连续头 | 官方 `(C,F_i]` 各高度最多 1 次 `eth_getBlockByNumber`，来自同源的已核 `F_i` 头直接复用。仅在 C 年龄、F_i 和高度差守卫通过后开始，无 97 号头探测。 |
| 32：候选回执 | 官方对每一 bloom 候选最多 1 次 `eth_getBlockReceipts`，固定 block hash；不逐 tx 补抓、不改用高度。`settled` 原按 tx 取回执和按高验块（`account.rs:623–649`）在本窗仅从本槽已核头/回执视图，或从既有批准清单内按已绑定的声明 tx 取有界冻结证明切片，命中须验块哈希、索引、状态、原日志及账腿归属；不是 RPC，也不读长段分片。切片由计时外从已独立验收材料派生，随同一清单 SHA 校验、仍受 1 MiB，缺必要原件或不能在限长内承载即拒绝，不能由 REST/净额补写。 |
| 32：交易名单对拍 | PublicNode 每个含目标腿的已验候选块最多 1 次按同高度的 `eth_getBlockByNumber(...,false)`，严格核相同头哈希及有序交易哈希；同源已核完整名单可复用；没有目标腿则不发。 |
| 32：固定状态 | PublicNode 仅 EIP-1898 `eth_call/eth_getBalance`：沿原 `balances` 核 decimals、owner USDT、signer Gas、PredictAccount validator 初始化及 owner；其余只取已批准声明的资产/路由/market/token 所需原读（如 `settled` 的 registry、`position` 的 token/库存、适用合约状态），逐项依原校验条件消费。超 32、REST 新发现且不在批准键集、缺已核回执或不适用均不发补查、不假装通过；仍须真正跑原 `closed`、`settled` 和声明/结算规则。 |

**单调截止和原观察。** 保留原 UTC `started_at/finished_at`，分别取于两腿启动前和两腿/同步核对完成后；launcher 目标严格 reader 保留原 sample 时间谓词 `max(millis(earliest), now−900s) <= start <= finish <= now`、槽顺序，并拒绝 `F_i.timestamp > finished_at`、块时反向或不符合原签单截止；不调用要求 v2 外围块的 reader，不写伪造的 before/after 或给历史外围读标 exact。与位置＋历史、挂单、账户 REST 同时推进独立的链 future；进入链腿、首个固定链请求前创建唯一单调 `deadline=t0+20s`。链腿独立完成选块、按 `F_i` 固定的资金/Gas/适用合约、完整短尾、解析及根验；不得 await REST 完成才开始余额或根验。每次发请求、等响应/EOF、解码、逐块/回执/日志及根迭代、最终提交已核链视图前检查同一截止，`now >= deadline` 即取消并拒绝，截止相等不授任何方法或 HTTP 配额。原 REST 历史中依赖链的核对可等待这一视图，但不能反向阻塞链腿；视图一经完成即只读，REST 后来的事实只允许匹配其已核键、原声明绑定及截止前已验证的回执，否则拒绝；join 以后不再发链请求、不重置时钟。更早外层截止始终优先：`local_signer.py:506` 仍是单槽子进程硬 300s（两腿、等待、同步核对和输出均计入，不是 `300+20`，也不预扣 `280` 分配）；900s 独立不变。首读前、下一槽调用前若本地可判 C 过期则不启动该槽；每槽冻块复验 C 年龄 `0 <= age < 60s`，差高 `0..=96`；冻结才知超界则不读超界区间。F_i=C 只验双源同一已核规范锚及固定账户事实，不探尾段；每槽候选 ≤32、整块回执 ≤2,048、日志 ≤32,768。

**计量接在实际 transport，不接在 `Value`。** 复用 `account.rs::rpc` 的白名单、无认证请求构造及原 reqwest 响应路径（`194–206`），目标只用同一客户端构造策略的专用实例以固定双源、禁代理替换、禁重定向、`reqwest::retry::never()`；默认客户端不变。对同槽 `(来源, 锚/选择阶段, 方法, 规范参数)` 的重复/在途同键共用一个结果，失败结果也不再探；身份、分箱、批 ≤16、头并发 ≤8、候选并发 ≤4 在发前检查。每次真实 dispatch 原子核并预占两种累计量：HTTP 单个计 1，JSON-RPC 每批按项数计；两者各 ≤200，任一超限整批不发；取消、失败、HTTP 错误或已被对拍覆盖的请求不得退额度。响应状态及 framing 先核，实际逐 chunk 按内容解码后的字节在并发汇总计数器内 checked 累加，先核单响应 ≤4 MiB 与累计 ≤32 MiB 再缓存/JSON 解析；恰满上限需完整 EOF，下一字节拒绝，不能信 `Content-Length`、压缩线长或已反序列化大小。当前 `reqwest` 未启用压缩 codec：此窄路径请求 `Accept-Encoding: identity`，非 identity 响应直接拒绝，不加 decoder 依赖；验证下游限长时仍须以实际解压产出的 chunk 作测试输入。完整体进入严格批解析：仅 JSON-RPC 2.0，批回包按发出 ID 集合一一核（允许乱序），拒绝重复、错型、未知或缺 ID、截断、不合式的 `error/result`、任一错误/未知值及尾随数据；空段不等于接受空批。超限、取消、限流、短批或缺根都无替代节点、补批或下一次 deadline。

离线正向时间向量：`C` 链时间 `t=0`，两槽在 `t=5s/17s` 冻结 `C+8/C+16`，各在冻结后 3s 完成短尾、在 `t=16s/28s` 各结束原读。此为夹具可构造的路径，不是目标账户耗时测量，也不从 3.154s 推断边界容量或生产吞吐。真实上线前 C 的签收、两源在已批准读路径可达、当次链/Gas/场馆与独占证据及实际输出须另证；任一项未满足不进入下一阶段。原锁下已开始的任何一次尝试不得重放：只能退出后在计时外从已独立核验 C 追加覆盖/重新验收至新 C，另行批准未预留的新 run/window/authorization 后人工调用原入口。禁止在锁内滚动 C、自动刷新/再启动或改旧 guard 解除失败。

**非零旧风险的可证范围。** `live_accounting.rs:400–445,489–523` 中 `D` 是每 attempt 已应用的净现金支出和，不累计事实快照；有效帧 `PnL=max(B−D,0)+C+V−B`（`C,V ≥ 0`），所以 `max(0,−PnL) ≤ D`。冻结报告 §6 的七笔成交对拍含费用；主控已把两笔曾缺的已应用正扣款各唯一绑定到原 attempt/signed_hash、`OrderFilled` 和完整回执：seq `319` → `136406139/313`（`0.9976 USDT`），seq `643` → `136406795/556`（`0.999 USDT`），现金费均 0，份额费 `0.0464/0.0666` 已反映在份额而非另扣现金；末次 seq `4845/4846` 的 `null` 保持，不当作零或新增扣款。§12 覆盖七负一正且末段无额外现金腿，第三方付 Gas 不加到 USDT，归档 nonce 的有界推断不覆盖后段。故在该已证区间，七腿总支出 `6938200000000000000` atoms 封顶已归属风险；只有证明覆盖从启动锚到实际截止、所有适用 `D` 均经唯一链腿/费用封顶，才可用同一非零 `U_old` 贯穿接管，留 `13061800000000000000` atoms 严格风险边界。反例：尾段另有扣款而同额补款、账本重复应用同一腿、费用另扣或有未覆盖订单/占用，余额即使不变也不能签收上界；不以净损失 `4.6646`、派彩、历史裁定或未经证明的 `9.9805` 签单和代替。

**原入口到消费者（BOT 相对路径；条件接线，不授权实施）。**

| 可达点 | 本窗限定改判与必须保留的消费 |
|---|---|
| ROOT `scripts/start-btc5m-live.sh:131` → `tools/predictfun/btc5m_launch.py::_main:1326–1369`, `_stopped_window:789` | 原 `--auto-prepare` 持锁后严格匹配旧 run/guard/activation、发布身份、同账户/策略/预算及固定批准；条件未闭合即拒绝，不先调用旧 qualifier 捕获拒绝再兜底。沿用受限默认 attempt 目录和跨日期 `DUPLICATE_RUN` 检查（本分支拒绝另选根目录），锁内先排他创建原 attempt 目录、绑定 C/批准 SHA 并 fsync 目录与父目录，随后才调用首槽；崩溃遗留目录也算已用，不借新 UTC 日期重放。原后置 `attempt-reserved.json` 和两处相应写入顺序保持；脚本与其他分支不动。 |
| `prepare_account:1154–1229` → `local_signer.py::reconcile_account:456` → `src/bin/btc5m_reconcile.rs:578–631` → `account/runtime_claims.rs:747–786` → `account/startup_history.rs:488–514` | 两槽首读前即固定原配置及有序声明，不进 `cash−claims` 默认预算（1202–1206，且不允许默认首读 exit 4），不走 generic anchor 的首槽等式（1188–1191）。native `explain_positions_mode` 保持 `runtime=false` 及原终态/结算/分页；只在已绑定目标启动上下文以逐槽已核现金证据替换该现金比较（即使 claims 为空亦验证），不把 `runtime=true`、`cleared` 或 `explained=true` 当捷径。槽输出在同次账户管线中取得，v2 不能承载。 |
| `btc5m_launch.py::_pre_send_fresh:1102–1126`、`_cash_snapshot:1066–1087`、`preflight:135–203` | 本窗两槽共用严格逐槽核验，替换 `_pre_send_fresh` 的 `cash−claims` 等式，旧 payout/pre-send 特例与 `_fresh_read_closes_window:707–738` 仅异窗可达（1236 受 `UNFILLED_ORDER` 约束），不改。目标的账户事实验证显式全键、无挂单/仓位、真实 exit 0、完整解释/分页、同预算实际资金充足及原 Gas；不能以 `_cash_snapshot` 的 `cash>claims` 投影守卫充当真实资金/归属证明。`prepare_account:1273` 与 `launch:273` 的两次 preflight 均消费同一第二槽原件绑定，替换 194 的比较；不复读原生。保留 1228 业务事实对齐和分槽截止核验，手动 preflight（1300）不变。 |
| `btc5m_control.py::parameters:449–485` / `run_live:2052–2112` → `src/main.rs:212–215,315` / `config/controlled_live.rs::read_live_context` → `bot/runtime/live.rs::seed_predict:676,705–801` | Python `initial_cash` 出自公配，Rust 验公配预算/确认；不是现金。原 controller 的 `account_snapshot` 同样可到 `claimed_cash_matches`，随后 733–740 **再**比较 `cash_matches_budget_and_claims`；二处均仅在本窗消费已验证的第二槽绑定。保持该原启动读及历史 commit，以第二槽的固定链块及严格业务事实核准同一基准，原读若不能核准（含原只读事实漂移）即拒绝；不另开 reconcile 或第三个证明截止。保持 742–755 `startup_funded`、空仓/挂单和预算确认，790–801 安装实际 `baseline` 并提交历史。`opening_claim_cash` 不作为新窗损益/实际资金加项；原 `live_accounting::project_window` 与 `taker.rs:459` 仍用固定预算，后续 `live.rs::check_account_delta_with_claims` 按实际 baseline 加新已核腿，旧派彩不得再入账。 |
| `bot/runtime/live_control.rs::refresh_live_risk:1611` → `check_locked:621` → `with_send_permit:1070` → `service/predict_fun/request.rs:169` | 原首单及持续发送都必须消费同一非零 `U_old`，而非 launcher 单独通过或更新预算；实际 transport first poll 前核，等号及未知拒绝并保留原锁存/停机。 |

**Rust 窄接缝（拟定接口，不是已实现 API）。** `src/bin/btc5m_reconcile.rs` 是同 Cargo 包的外部 crate。在已公开 `polymarket_toolkits::service::predict_fun::account` 上只暴露目标专用 `#[doc(hidden)] pub async fn read_checkpoint_1d6a_slot(trader: &PredictFunTrader, config_path: &Path, output_path: &Path, envelope: &[u8]) -> anyhow::Result<Verified1d6aSlot>` 和 `pub struct Verified1d6aSlot`（字段私有；仅共享只读 `snapshot()` 和专用规范回执编码，无公开构造、默认、反序列化、可变访问或通用证明接口）；`checkpoint_1d6a.rs` 模块私有，跨库内兄弟模块只给必须的 `pub(super)`/`pub(crate)`，不从 crate 根重导出。原 bin `584–595` 的 `RunContext` 安装／`PredictFunClient::new`／`PredictFunTrader::new` 不改用另一 trader；普通路径仍 `OrderVenue::account_snapshot` → `account.rs::read_account_snapshot` → `read_runtime_account_observation(None)`。新入口在同一实例调用同一个账户管线私有 variant；针对已验证 1d6a 上下文以 future-scoped 私有只读链视图接住 `chain_read/rpc` 旧位，包括声明内部 `settled/closed`；缺键报错，作用域不外溢、不全局覆盖 RPC。controller 在原 `seed_predict` 的同管线使用已经验过的第二槽绑定（固定 F₂、不重跑短尾或选块），初始历史提交和后续原读照旧。`OrderVenue`、`AccountSnapshot`、其他窗默认 v2 与原公共 `RunContext` 字段均不变。

bin 以原 `launch-attempts/<run>/` 的尝试身份选择；槽 1 固定 `account-read-config.json` / `reconciliation-pass-1.json`，槽 2 固定 `public-config.json` / `reconciliation-pass-2.json`。本窗只批准 `btc5m-live-1d6a-cp-` 前缀的新 run（不是新参数，也不匹配旧窗），前缀或固定批准匹配任一出现都必须走目标校验，缺批准、错路径或无 envelope 拒绝；非目标仍不读 stdin。`local_signer` 通过原子进程管道传一次严格有界输入（≤64 KiB，读上限加一验 EOF；只含绑定，不含凭据）；Rust 私有 binder 按原固定路径重验受保护批准/清单原件与该槽公配的身份和实际 SHA，绑定当次 run/window/authorization、账户/部署/预算、有序声明、C、风险、槽序与前一槽身份/原件摘要及 `F_1`（槽 1 禁前槽，槽 2 比对已核原件）。输入的自报 SHA 只作比对，不能指定路径、信任根或构造 `Verified1d6aSlot`。仅在同次完整 REST、逐腿及固定链读通过后生成该对象，持有已核账户/完整分页及终态事实、UTC 观测、`F_i`、逐腿与见证摘要、输入 SHA 和槽绑定；bin 只以独占文件写 `btc5m-reconciliation-1d6a.v1`（仍受原 1 MiB reader 上限），目标失败不写成功回执、不返回 v2 或把非 0 改为 0。launcher 严格核版本、同次字段、输出原件 SHA/身份和时序。禁止从普通 `AccountSnapshot` 加造证明、拼另一次读或用 v2 外围块伪装。

controller 仅在 `read_live_context` 已验伴随记录后，从原固定 attempt 路径按绑定 SHA 限长重读槽 2 回执；该回执携带供原 `settled`/`closed` 复用的有界已验声明回执切片及固定状态键/值见证（前缀切片亦可从同一已批准清单复用）。`seed_predict` 在原启动读内以 F₂ 同哈希核准所需状态、重做原场馆业务验证并对拍 typed 见证，不重读尾段或从余额推回见证；匹配不了或切片超限即拒绝，不能影响后续实时读的账务或 RPC。

**最小候选 allowlist（BOT 相对，未放行）。** `tools/predictfun/btc5m_launch.py`（目标分支、原两槽/preflight/CAS）、`btc5m_account_recovery.py`（同目录，固定输入及纯资格核对）、`local_signer.py`（同目录，原二进制桥）、`btc5m_control.py`（同目录，锁、上下文交接与 `LIVE_PATHS`）；`src/bin/btc5m_reconcile.rs`（目标槽接线/回执）、`src/service/predict_fun/account.rs`（ChainRead/原只读 transport 薄接线）、`src/service/predict_fun/account/{runtime_claims,startup_history}.rs`（目标启动解释，不改 R22）；唯一新增生产叶 `src/service/predict_fun/account/checkpoint_1d6a.rs`（私有有界证明与 typed 输入/输出，移植已有头、回执算法，不依赖 Python 脚本运行或新 Cargo 包）；`src/service/clob.rs` 仅将已有 `sha256` helper 暴露为 `pub(crate)` 复用，不改算法或 CLOB 逻辑；`src/config/controlled_live.rs`、`src/main.rs`（消费原上下文与继承锁）、`src/bot/runtime/{live,live_control}.rs`（原启动与发送门）。Python 只向原 pinned 只读子进程以限长内部 stdin 管道交付固定批准的精简 typed 输入（身份、C、余额及风险、输入 SHA、槽序与上次 F），非目标仍原 DEVNULL 路径；不新增 argv、任意路径、用户开关或向管道传凭据。目标槽输出以固定身份/槽序/证据绑定扩展，任何通用 v2 输出不得进入目标路径。ROOT 启动脚本、`src/service/predict_fun/request.rs`、生产 RPC/config、现行运行二进制/四 pin、其他场景一律不动；离线双候选绑定和 `LIVE_PATHS` 包含实际传递闭包。算法只落私有叶（≤1200 行）；大文件只作条件薄接线，增长将逾 G3 线则先重审，不借本任务重构。测试只用现有 `tools/predictfun/tests/{test_btc5m_launch,test_btc5m_control}.py`、`src/bin/btc5m_reconcile.rs` 的内部测试、`src/service/predict_fun/{account/startup_history_tests,controlled/r16_fixture}.rs` 及 `src/bot/runtime/live_control/{tests,tests/startup_history}.rs` 的原接缝；只替代 I/O 边界，不短路原 validator 或实际发送门。

在目标候选身份计算中，以现有基础 paths ∪ `LIVE_PATHS` 为准，仅补 `src/service/predict_fun/account/checkpoint_1d6a.rs` 和 `src/service/clob.rs`（其他本节原消费者已在集合中），去重并以实际字节计算 SHA；不改变其他窗的路径清单/身份算法，不新建 manifest 机制，不改 `Cargo.toml` 或 `Cargo.lock`。
**V1.44 落点增补（2026-12-01，Pascal 同意，离线）：** 仅对上两段的文件范围和目标候选身份各增列一个 BOT 相对路径 `src/service/predict_fun/account/checkpoint_1d6a/handoff.rs`。它是 `checkpoint_1d6a` 的私有子模块，负责从原固定 attempt 路径对槽 2 回执做限长、按原件摘要和已核上下文绑定的严格校验，复用同一账户证明的 typed 状态见证及声明回执切片，不重跑短尾或重选块。母模块只作最小声明和必要私有接缝，保持 ≤1200 行；新叶也 ≤1200 行。`read_live_context` 留守原伴随绑定入口，`seed_predict` 只接线、在原账户读内核准并消费同一 F₂；不扩大公共接口、wire 或信任根。新叶必须纳入仅本窗的 `LIVE_PATHS`／双制品候选身份闭包；已有 Python 测试叶仅沿原接缝增加受影响场景，不迁移／删除既有断言、不放宽 G3。原 run 4284 独立裁定对应增补前的 V1.44 基线；增补与新叶交既有独立 Validate 核对。准入、风险、测试矩阵、脚本及生产 HOLD 不变。
**双制品 pin 与隔离落点。** `local_signer.py:484–506` 原路径/常规文件/可执行/实际字节 SHA 校验提取为同文件私有 `_validate_pinned_binary(path, expected_sha256)`；原 reconcile 消费固定 `RECONCILE_BINARY/RECONCILE_SHA256`。只在目标分支，`btc5m_control.py::public_identity(live=True)`（628–635）与 `run_live` 临派前复用该校验检查固定 `LIVE_BINARY/LIVE_BINARY_SHA256`，dispatch 同一已核路径（不同角色固定 pair），保留原公配/源码身份与异常映射；其他分支保持原校验和调度。目标批准及伴随绑定两角色各自 SHA；controller 不接受 reader SHA 替代其自身，禁止只换路径时从候选自报值重授 SHA。生产四常量字节不改；CLI/env、stdin 和清单都不能选择制品、跳过 pin 或使现行固定 pin 通过另一制品。

隔离正例从候选源分别构建原两个 Cargo bin，暂存到同一测试工作目录下 `<tmp>/candidate/btc5m_reconcile` 和 `<tmp>/candidate/polymarket-toolkits`，在实名验收开始前分别记录实际文件 SHA 和源码身份，固定一对后不随被测文件重算期望。沿 `test_btc5m_launch.py::automatic_main` / `::test_auto_main_fixed_credential_reader_and_real_controller_in_one_chain` 的 pytest 进程内 `monkeypatch` 只置换这两组模块常量及原隔离 I/O 根；不 patch 校验函数，正例不以旧 `fake_reconcile`、假 exit 或假 native 输出通过。以原 `subprocess.run`、`control.run(..., popen=...)` 两个子进程边界记录并透传实际执行的路径、原 argv/FD/exit 及原件；用 `test_btc5m_control.py::ControlledLiveSupervisorTests::test_deployed_identity_reaches_original_signed_dispatch_and_fixed_manifest` 的 `real_identity=True` 形状核实 controller 的真实身份和同一 manifest 读回。两个隔离 ELF 及其分角色 SHA 标为 `fixture-only`，不冒充可发布制品。负控分别错换路径、哈希或候选字节（不重授期望），确认 reconcile 错配在读取本地 signer 输入和 exec 前拒绝，controller 错配不给该候选 dispatch；另以相同 path/hash 但错角色/错槽绑定验证严格 reader，不 mock 资格/锁/CAS/交接/actual send gate。

**原双入口隔离 I/O：仅改 scratch 编译源副本。** 在原请求位置把固定目标编入回环；场馆、两个链源及报价夹具分别验源，不混发回包。除下列接缝及既有合成身份/认证、Mongo／时钟 I/O 接缝外，源码、入口、解析、批准和风险门与候选一致。构建前按下表核对 scratch 源差分并记录其身份；下表不扩充生产 allowlist、生产 `LIVE_PATHS` 或四 pin。

| BOT 相对路径／原位置 | scratch-only 请求级改动 |
|---|---|
| `src/service/predict_fun.rs` → `PredictFunClient::new` | 沿用原场馆回环连接；原发送请求只到同一既有本地发送夹具，不换 transport 或发送门。 |
| `src/service/predict_fun/account.rs` → `rpc` | 沿用原双链源的独立回环连接；保留原响应、解析与计量接缝。 |
| `src/service/spot.rs` → `binance_with_clock` / `coinbase_with_clock` 的现有 HTTP GET（原 169 / 195 行） | 仅在 controller 的 scratch 构建输入中换目的地址：独立本地报价夹具接收 Binance 的 `/api/v3/ticker/bookTicker?symbol=BTCUSDT`；若触发现有 fallback，同一报价夹具另以 `/v2/prices/BTC-USD/spot` 独立接收 Coinbase 请求。分别验原方法、路径、来源和交易对。其余 `SpotFeed`、`src/bot/arbitrage.rs`、策略、主源守卫和生产路由/源码不改。 |

报价夹具返回原 HTTP status/JSON，正控的 Binance body 为合成的字符串 `bidPrice`／`askPrice`，由原代码解码、计算中价并采集请求／接收时间，保留原接收时效判定和 `SpotSource::Binance` 守卫。若走原 Coinbase fallback，独立返回原 `data.amount` 字符串形状，按 Coinbase 来源核对，不冒充 Binance。不注入已经解码的报价、人工时间戳或 source 标签，也不用仅 `cfg(test)` 可见的报价队列冒充普通 Cargo ELF。沿用上述 Python 入口与下文 native 测试接缝；不新增仓库文件、常驻服务、生产路由开关、参数或后门。运行隔离只允许访问已登记的回环夹具；漏接、意外请求或任何外联倾向（含经代理、DNS 或重定向）须在接触真实服务前阻断并判本次验收失败，不得只当成行情失败继续签收或改用假子进程。

**原 `first_poll` 的离线取证（仅上述双 ELF 场景）。** 沿用 `tools/predictfun/tests/test_btc5m_control.py` 与 `test_btc5m_launch.py` 的 `popen` 接缝透传真 `subprocess.Popen`。在原 pin validator 正常通过后，hook 核实 `argv[0]` 为预先绑定的隔离 controller 路径且实际文件 SHA 匹配固定期望；不匹配即拒绝，不派该进程。只给该角色的子进程 `env` 副本加 `YQUANT_TIMING=1`，不改原字典、父环境、reconcile 的环境、argv／cwd／FD／原管道，也不替换 pin validator、策略、资格、锁、CAS 或实际发送门。原 `src/service/predict_fun/request.rs:169–176` 在 permit 和 AccountGate 通过后、实际 future 首 poll 前标记 `first_poll`；`src/bot/runtime/taker.rs:145–155` 对同次提交调用 `begin`／`finish`，由 `src/bot/runtime/timing.rs:25–27,51–69,79–98` 在完整闭窗时向 stderr 写一条原记录。不开新埋点，不改 `request.rs`、`timing.rs`、生产 env allowlist、报价源或生产日志行为。

测试 hook 以真 `Popen.pid` 及其 stderr pipe 绑定本次场景；在测试作用域为 `btc5m_control` 的 `os` 引用套薄代理，仅观察 `supervise` 对该原 FD 的 `os.read` 返回（非生产改动）。就在拆行、单行限长及 `append_run_log` 总量丢弃前，旁录同一有序原字节；原读取者仍是 supervisor，同一次 read 的 bytes／EOF／异常原样返回，不另起读取者、不写回、不延迟等候解析或改动 stop／cleanup。旁录固定上限为每场景 1 MiB、每行 64 KiB（仅测试取证上限）；超限记失败并继续原样透传。场景判定前须看到该 FD 的真实空读 EOF、已完整转交 supervisor、旁录与原 read 字节数一致且无溢出／读取缺口／末行残片；close、子进程 exit 或生产 run-log 单独均不证明已 drain。原事件也须经原 supervisor 校验并完整消费；强制清理、崩溃或未完成场景不得为缺失记录补零。

只从该 stderr 的完整换行 `YQUANT_TIMING ` 记录解码原 `send_path` JSON：核 `measurement_revision=btc5m-send-path.r16.1`、非负整数 `total_us`／`net_calls`、保留次序及重复项的 `{stage,duration_us}` 数组，按原阶段序列检查；`net_calls` 不是 poll 数。记录没有 attempt ID：按隔离场景／真实 PID、原 phase1 决策及后续预检／预留／order 事件（有 attempt 时以原 candidate／attempt 绑定），配合逐单供给的夹具输入建立唯一归属。每触点只开放一个目标候选，待上一触点已见原结束阶段和其应有闭窗记录后才供给下一触点；在本触点结束前不得引入并行或额外提交。用原事件顺序、同一提交闭窗的原段（正控为 `acked` → `first_poll` → `posted`）及受控触点顺序配对，不按 stdout/stderr 到达时间排序或从 HTTP 反推 poll。POST 独立以本地夹具原请求及原签名订单哈希与对应 order 事件逐笔对拍。

独占必须由当次操作者给出可核验的控制面记录：绑定本账户、有效 signer/委托、场馆会话/API 写权限、链上可下单/结算/搬资权限及可动 guard/activation 的角色，列明所有可写端和其禁用/撤销或唯一控制的可核回执、实际在途终止与生效时间；从首读前覆盖至首单，并持续到接管终止。信任已授权控制面的权限全集与生效记录，不把单机 `flock`、空读或操作者口述当跨设备证明；无法排除有效的外部权限或在途，0 次读。按已冻结 Exchange 合约，`expiration > 0 && expiration < block.timestamp` 才拒单；既有终态加严格过期的 finalized 截止只排除已知签单的以后执行。旧待结算/未见执行仍由各读覆盖核清，外部/非授权入账仍由现金归属和原运行时账户门 fail-closed。

**连续锁、真实状态和风险承接。** `_main` 只把原 `AccountLock` 对象借给同进程 controller，不 close/re-acquire；核 scope、同一 FD/inode、原 activation 和完整已确认 handoff 后在锁内 `arm_live_guard`。只给这次原 native 子进程继承同一 open file description 的锁 FD（其余 FD 仍关闭；固定内部交接，不是用户参数）；启动先核该 FD 与原账户锁 inode、运行绑定，有效后持到子进程退出；不 `LOCK_UN`，父即使崩溃子存活期间也不出现 release/reacquire。保留原控制管道和新 `ARMED` guard。第 2 读后重核配置／制品／两读字节、授权、证据截止及旧 activation／guard：按原顺序发布 activation 并逐字节读回，读回正确才以旧 guard 全字段和 exact shape CAS 删除恰一条（原字段过滤加同一谓词核完整文档；extra field 不匹配），再以原绑定存储读回确认为无记录，最后最多一次 dispatch。发布前失败原 guard/activation 不动；发布成功而 CAS 失败则新 activation 与未确认的旧 guard 可能并存，CAS 或读回未知不派发；CAS 确认后崩溃可能只剩新 activation、无 guard；arm 成功后的失败可能留下新 guard，发起 poll 后结果可未知。所有情况仅记录最后已证阶段，已预留/消费/未知尝试不得重放；旧 guard 缺失也不是新的轮转许可。无自动重试、手清或回滚，不把三项称为事务。

伴随记录由 launcher 在发布前从已核两槽构造规范原字节，`takeover_ref` 在内部派生，不能用外部参数的摘要代替；controller 接同一字节，在原 run 目录将其与上下文落盘、读回核对再派 native 子进程。发布与 CAS 前均复核批准与清单摘要、原时序及授权有效期。此伴随记录不是新的批准输入；发布后若交接失效，按已发生阶段记录而不回滚。

首读前固定批准／清单原件 SHA、旧 guard/activation、当次授权/账户、候选／公配／预算、原有序声明、现金锚／C 和 `U_old_atoms/L_old_atoms`；两槽 producer 与 launcher 核同一资格，若任一尾段推翻原上界则拒绝，不事后改 `U_old`。交接保留原 `live-context.json` 严格 schema，使用同一 run 目录固定伴随记录 `checkpoint-1d6a-handoff.json`（≤64 KiB，exclusive-create、fsync/readback）承诺该资格、两槽原始读 SHA、各自内层 finalized／账腿摘要及第二槽现金／历史基准。现有 activation 的 `takeover_ref` 承诺伴随记录原规范字节 SHA-256（前缀 `1d6a-cp-` 加小写无填充 base32，符合既有 64 字符限制）；摘要不当授权根。部署批准固定新 `authorization_ref` 在同一专用前缀下（不是可选模式开关）；Python 与 Rust 原 `read_live_context` 在目标授权或标记出现时都必须验固定批准、原上下文、activation、伴随记录和摘要，不能只靠可删除的可选字段选择分支。缺失、漂移、不合式或不完整拒绝，不降级；FD/绑定无效、`U_old` 缺/变或已知旧 latch 不进签名路径。`refresh_live_risk` 以原 Complete 投影和 checked atoms 比较 `U_old + max(0,−PnL_new) >= L_old`，溢出/未知不放行；触线走原 `loss_latched/loss_trigger/LOSS_LATCH`，盈利不解锁。`with_send_permit` 在同一 State 锁内经 `check_locked` 重新核，先于原许可消费、AccountGate 与 first transport poll；保留既有 preparation、ACK、时钟、现金、预留、Gas、单笔／逐市场／总额门。旧风险只占损失余量，不扣现金、不改预算、不重记旧腿。

**仅供后续原入口离线验收，全部 `NOT_EXECUTED`。** 计数为 `新 native 对账调用 / 订单签名 / first transport poll / 旧 guard 删除 / 新 guard arm`，另测 publication/CAS/读回；签名不含原只读认证。正控在原入口以独立夹具证明新等式恰过、`budget + claims` 刻意不等且预算原样，在 `< L_old` 首单与一笔后续单 `2/2/2/1/1`；不 stub `eligible` 或原风险门。非目标窗则既有等式、默认预算路径、格式与行为不变，不能接受该窄证据。历史缺件/错窗/外部 writer/已锁存/重放 `0/0/0/0/0`（重放不新增）；首读 exit 4、`timestamp == expiry`、±1 atom、未归属腿/同额抵销或未知占用 `1/0/0/0/0`，次读才出错 `2/0/0/0/0`，均不发布。CAS 0/未知或读回不明 `2/0/0/0或1/0`（仅真实删除可能为 1），无交接；CAS 已确认但交接/arm 前失效 `2/0/0/1/0`；arm 后启动绑定失效 `2/0/0/1/1`。损失阈值的首单／续单替换矩阵见下文；另验争锁进程 `0/0/0/0/0`、父崩溃但子仍持同 inode。

补测本轮差分（原测试接缝，不新增入口）：

- **主报价正反例**：同一按角色固定 SHA、经原 pin validator 的 fixture-only 双 ELF 走原 Python 入口。正控首单与续单各由本地 Binance 响应通过原 SpotFeed HTTP/JSON、接收时效及主源守卫，再经原 `with_send_permit`；同一真实 controller 每个触点恰有一条归属明确的完整闭窗记录、恰有一个 `first_poll`，并各对上一个真实本地 `POST /orders`，总计仍为 `2/2/2/1/1`。两源无有效报价时保留同一市场的原 phase1 评估拒绝（有效盘口下 `MISSING_INPUT` 且 spot 输入缺失）；仅有效 Coinbase 时核其原来源及可见 `SOURCE_NOT_ALLOWED` 拒绝（`arbitrage.rs::trade_phase1`、`live_control.rs:1745–1763`，非 legacy `trade_quotes`）。两者均须以原拒因及原事件阶段证明目标未进入 `submit_live_candidate`，且完整流无对应提交记录，不以少一行推断未开窗。分别测首单和已完成一笔正控后的续单，目标触点均零新增 poll，前一笔不重计；本地 POST 无新增只是独立对照。
- **损失阈值替换矩阵（仍为原入口双 ELF 离线场景）**。按 [run 4281 原证据](../../../data/reports/2026-12-01-btc5m-1d6a-offline/evidence/implement-run-4281-preflight.md#设计复现非双-elf)，合法空仓 seed 加首单预留仍为 `Complete`、`PnL_new=0`；预留只影响 available（`live_accounting.rs:491–523`），该探针未走签名或发送门。不能要求合法空仓首单只改 `U_old` 就在签名后触线；SPEC §R23.8 的首单／后续等号对照分别落在首读前和运行中，并不替代首单及后续的实际风险消费。
  - **首读前拒绝／首单正控**：两组独立合法身份，各自预先固定清单和批准；除规定的风险值及随之重绑的摘要/尝试身份外，账户、资金、绑定关系和必要输入均合法等价。负控仅 `U_old=L_old` 不满足 `0 < U_old < L_old`；记录原资格的明确拒因和真实阶段，证明未调首槽、未进 controller/runtime，`0/0/0/0/0`、零发布、零订单 POST。无 controller／测量窗，不要求伪造 `LOSS_LATCH` 或闭窗，不拿空日志证明未调用。正控 `U_old=L_old−1 atom`：原空仓 seed、首单预留和实际发送检查中 `Complete`、`PnL_new=0`；给原 Binance 正控及原盘口、时效、资金、Gas 等输入，证明该非零旧风险到达原 `check_locked`／`with_send_permit`，经真实签名、原 permit，有且只有一条归属明确的原闭窗、一个 `first_poll` 和一个匹配本地 POST；单首单场景 `2/1/1/1/1`。
  - **续单等号／低 1 atom 对照**：每场景同一隔离窗、同一完整 binding；启动前可信夹具固定 `L_old=20×10^18` atoms、`U_old=L_old−d`，对照另用合法一次性身份在启动前固定 `U_old=L_old−d−1 atom`，其余事实及顺序相同。两值须由各自原批准绑定的完整合成旧腿／费用证明支持为保守上界，不把余量写成旧成交或新现金，不在运行中替换。以下 `d=10^18/4` atoms 由原新窗账务产生，不预填损益：
    1. 先以合法空仓、空挂单、完整新基准开窗；固定预算 `B=66872000000000000002` atoms，合成账户抵押基准可取 `K=87644512986227323800` atoms（两槽从同一锚及有归属腿逐 atom 核出），已含的旧腿不再记入新窗；Gas、原声明与其他见证照旧为完整且相符。首单在市场 A 的 YES，正控 Binance 与有效深度／时效使原策略选中；盘口 bid/ask `0.48/0.50`、`order_usd=1`，原 `shares_for` 百分位精度给 2 份，按 0.50 签 `makerAmount=10^18`、`takerAmount=2×10^18`。沿原发送门消费本窗非零 `U_old`；本地夹具收到实际 `POST /orders`，从原请求绑定该笔签名哈希与返回的场馆订单 ID，只回复原 `ApiCreatedOrder` ACK（`predict_fun.rs:352–362`），不在 ACK 中填造全成。夹具按原请求顺序供给后续事实，不等待 `first_poll` 日志或闭窗。
    2. ACK 后在原 `reconcile_order` 及相关原读请求到来时，以同一签名哈希和关联订单 ID 供给相符的合成终态、逐笔成交、链腿和账户读（`fills.rs:487–535`）：2 份全成于 `0.50`，合成市场及签单费率为零、两种费用显式已知为零，故实际应用净扣款 `D=10^18`、净库存 `Q=2×10^18`（`fills.rs:1474–1523`、`taker.rs:367–375`）；账户余额成为 `K−D`、同 token 库存为 Q，原账务提交核齐、该笔残余预留归零，不用 reserve 或只读回包冒充已应用。原提交处理完成对账和账务消费返回后才 `finish()`（`taker.rs:146–154`）。此后用已旁录的完整换行闭窗记录、原结束阶段与同笔本地 POST 对拍，确认首笔的 `first_poll`；旁录不驱动首笔的场馆响应或账务。首笔账务已应用且上述记录就绪即满足下一触点的供给前提，不等进程结束或 stderr EOF；全场景完结后再按原要求验 EOF、原流完整性、记录唯一性和逐单归属，未满足不得签收。通过该供给前提后，在下一触点前给 A 的原盘口 `0.25/0.50`，由 `quoting.rs:56–73` → `live_control.rs:1693–1721` 形成新鲜 `mid=3/8`，再允许市场 B 的续单触点。价格可用原两位格点，mid 二进制精确；`live_accounting.rs:417–433,468–523` 按原 floor 得 `V=Q×3/8`，无新派彩，`PnL_new=(B−D)+V−B=−d`。新窗事实只计一次。单笔及逐市场 caps 各 `1 USDT`、总额 `10 USDT`；续单用不同的合格 BTC5m 市场 B（不同 market/token），可同样至多 `1 USDT`，A 已用 `1 USDT`、无残余预留，B 此前无敞口，合计至多 `2 USDT`；不撞同市场重入／占额门，不改任何限额或资金，原书深、策略和 Gas 等门以同输入的低 1 atom 正控通过作对照。
    3. 让原观察估值先于续单阶段，等号在 `observe_controlled_live_receipt` → `refresh_live_risk` 判定（`live_control.rs:1693–1721,1611–1649`），由这帧 `Complete`、同一绑定和 `U_old+d=L_old` 触发真实 `loss_trigger`／`LOSS_LATCH`、原硬停。须以原生命周期事件和阶段证明在续单 `submit_live_candidate::begin` 前已经拒绝：若到 phase1 评估，按 `arbitrage.rs:771–797` 记录 `RUN_STOPPED`、不交候选；若原硬停先退出，则须证实该 stop 发生在候选交付前。不能用无关 guard 抢先拒绝作证。无续单签名、无续单测量窗，累计 `2/1/1/1/1`；续单零新增 poll、零新增 POST，不能重计 A。低 1 atom 对照走同一原观察，和为 `L_old−1 atom`，B 再经原 `check_locked`／`with_send_permit` 消费始终未变的本窗非零旧风险，真实签名、完整闭窗、一个新 `first_poll` 与匹配的本地 POST，累计 `2/2/2/1/1`。保留既有盈利不解锁对照：同一锁存状态经原风险消费者复验更有利盘口所得正 PnL（例如 A 的 `0.50/0.75`），保留第一次触发与硬停，不再签／发；用既有 native 测试接缝检查留存状态，不强延长已退出的原 controller 或重开窗口。
- **取证负控**：拒绝若已进入 `submit_live_candidate`，必须有该笔完整闭窗且没有 `first_poll`；若在窗前，须由原阶段和真实拒因证明未到 `begin`，不得靠空日志。缺记录、坏格式、未闭窗、截断、未完整消费、PID／路径／SHA 不符或归属不唯一一律判夹具失败／`UNKNOWN`，不当零。取证故障注入只在旁录副本或其完成元数据上做：丢弃整条应有记录、截断或破坏 JSON、置流未见 EOF／超限、错绑 PID 或复制记录制造归属歧义，均须拒绝；不向真子进程、原事件或 supervisor 注入标记，也不以 shutdown／crash 的残缺输出替代零证据。
- 在 `src/service/predict_fun/account/startup_history_tests.rs` / `controlled/r16_fixture.rs` 用原 `account.rs::rpc` 请求发出后、批 parser 前的响应级接缝，传 HTTP status、真实 body chunk/EOF/流错误；用本地 fixture 覆盖真实请求与其计数，不能经 `SyntheticTransport::rpc -> Value` 提前返回。验批 16/17、正常乱序/错/重复/漏 ID、HTTP 429、截断（含终止 chunk 缺失）、超长；方法 200/201 用同一 transport 计量器隔离测边界，不为凑数放行锚箱第 8 个方法。批内按项数、HTTP 按请求分别断言（单项到 200、201 不 dispatch；批加入后方法超限也整批不发）；去重不重发、失败/途中取消不退额度。验单体 4 MiB、累计 32 MiB 恰满 EOF 与各 `+1 byte`，用 Python 标准库 gzip 夹具的真实解压后 chunk 重放同一限长入口，另在原 HTTP 入口断言不支持的 gzip 头直接拒绝（不宣称生产解压）。包根、tx 顺序、缺页、同额错归属、±1 atom 等仍按原消费者断言。
- 固定双时钟断言 20s 等号不发/不接受完成；链完成（余额、Gas、根均齐）在 19s、REST 在 21s 而整槽仍在 300s 内，确实通过；同一 REST 时刻才发现必要但未证的链事实则确实拒绝，无补查或第二个计时器。外层卡住按原 300s 超时、UTC 反向或 900s 不新鲜拒绝。前置替换清单及同目录摘要、错会话或 C 已过期均 0 槽；次槽前过期 1 槽；冻结才知错哈希、97 块或筛出第 33 候选即拒绝，不探超界头/回执，按真实已调用槽计数。空区间须 C/F 同哈希，不探尾段；负例不得靠伪空成功。
- 原 Python 两候选正例要求显式 `F_1 != F_2`，可用槽 1 证明 `F_1=C`、槽 2 有独立已证尾；每槽均实际核链 ID/状态，有各自 proof 与原始回执 SHA，交换槽/复用槽、v2 误入、改前槽 SHA 均拒绝。记录无外围或内层 `latest`，无 `(P,C]` 链 RPC 或长段分片读取；异常在交接前不得发布/删 guard/派发，槽 1 失败不发槽 2。用 `src/bot/runtime/live_control/tests/startup_history.rs` 与 `tests.rs` 原启动、风险和发送 I/O 夹具对照两候选；阈值用上列矩阵的首读前资格拒绝、合法首单发送、续单真实锁存及低 1 atom 对照，不把首读前拒绝作运行中风控证据。锁漂移（同路径换 inode 或 release/re-acquire）在首次可见处拒绝，已经发布则只记真实副作用。所有夹具仅为计划，不能证明真实来源容量。

<a id="r28-t1"></a>
## R28-T1：D28-06 离线测试例外（2026-12-24）

Pascal 对 #5917 方案的明确同意，仅适用于原 I4 实施与原 Validate 独立复验。取代 R27 对下列片段的冻结、旧定位及不增长限制，其余旧字节、原断言语义、D28-06 和生产边界不变。路径相对 BOT `tools/predictfun/tests/`；行号按修前 SHA256 定位。

- `test_btc5m_reusable_restart.py`（`d10d646d5af38fc5fef529853656016caf6d2671c0a42929dc12a460dc81ca6a`）：仅 `bootstrap_public_history.rotate`（1568–1571）保留前像，记录同次合成集合实际删除数及读回缺席结果，严格验证恰一且查空后，以原写端独占写一次 `barrier-rotation.json`。前后 run 分别来自原屏障和本次参数，字段及类型依 `btc5m_launch.py:999–1010,2819–2820`，不得预填成功、补造历史或重试删除。
- `test_btc5m_rr27_restart_refusals.py`（`81c7e4998b0fe3432623d0a6b36dba609d0932effa0957e4973e331034f5561a`）：仅 `measured_origin_rotation`（32–63）将第二次写改为独立读核同件，保留实际删除调用计数、独立查空并核四字段、类型与两代绑定。不得跳过缺件或吞掉冲突。
- 另仅准校正上述两叶的固定 traceback **行号数字**：前者 `rr27_public_next`、`test_rr27_public_direct_drift_after_cold_read` 的原 615（日志完整性），`test_rr27_public_nine_early_refusals` 的原 1026、1033、1077（软链、硬链、两项完整 argv）；后者 `test_rr27_supervised_unknown_planned_expiry` 的原 1611、1437、1378、1385（原两层调用及两处拒绝）。对最终源码及同案真实栈逐项确认同函数、同谓词、同首拒才可固定新数字；不得动态自等、放宽匹配或改变阶段、退出及副作用预期。未证或实际分支不同保留缺口。

保留 run4959 两次 RED。记录差量、修后两叶摘要与隔离输入，核原 778 个完整 nodeid 不减不换；复测 direct、另一模块轮换与原反例、早晚拒及 UNKNOWN，按原矩阵完成全量。第一叶属 `LIVE_PATHS`，须重测实际 C、INTENT、Reader、唯一 FINAL 与 child 一致；已封双目标及输入只核回，不重编、不改 pin。禁止改生产代码、公开协议、真实材料、历史专例或扩访问范围。原 Validate 只读复核差量并独立复验；基线设计结论不代签新字节。

<a id="r28-t2"></a>
## R28-T2：原入口拒绝与离线回归范围（2026-12-24）

Pascal 对 #5927 后方案的同意只修正实现范围，按现行 SPEC:206–210、228–234 和 R28.D3–4 执行。以下为 BOT `tools/predictfun/` 下本次允许的全部增量（行号与 SHA256 均为 T2 前像）。仅在列明位置取代 T1 的禁改生产、两叶与固定数字限制及 R27 对相应测试片段的冻结；T1 已做差量及其验证义务保留。不改公开协议、准入、资金、风控、Rust、登记或 pin，不重编已封双制品，不新增数据或运行授权。

- `btc5m_launch.py`（`42fc72170191fdf1e537899fa599fddbe8cb3dd31d8a4cc2ece37cb8949f17e9`）：仅 `_stopped_window` 首次 `ended.get`（1175）前显式拒绝合法 JSON 非对象，沿原 `Refused("RESTART_OCCUPANCY_UNKNOWN")`，不扩大兜底、不重排其它门。原 `test_rr26_manual_ended_nonobject_fixed_unknown` 五种输入逐案核首读前拒绝、无新增副作用、原屏障及 activation 不变；保留合法对象对照。
- `tests/test_btc5m_reusable_restart.py`（`481b0ff78a7755ed8a0dc9424a003cb195a49e2b0b5ccec6d44ec15139f48652`）：仅普通 E/N 合成身份、事件时钟、`bootstrap_normal` 等对应轮换回执、相关固定栈、上述拒例和已退役人工正控及其直接依赖夹具。42B 和复合条件失败只作线索，先核真实首因，再校准输入；禁止更换生产确认身份或放宽时间。E 必须仍命中原 CONTROL_CHANNEL、exit 1、空 stdout、stderr 40B 原摘要、EOF 及空事件。回执沿 T1 同次实测 CAS 恰一且查空后独占写一次；不预造、不补写历史。
- `tests/test_btc5m_rr27_restart_refusals.py`（`0fb151224409a12e43f7ce3d55a4468251fc7784e54ef35b240f8324ea98b690`）：仅同组受影响的合成身份、时钟、轮换读核、退役前置迁移与固定栈；保留独立观察。`tests/test_btc5m_launch.py`（`558d49e5fd741cb9a4c409adac4f81dcf6e77fe7718eac70c9e05a92188c2da9`）：仅 `_rr27_refusal`（1785–1786）两处 `_stopped_window` 定位数，完整复测调用用例。三叶固定数只按最终真实栈同函数、同谓词、同首拒校准，禁动态自等或放宽断言。
- 旧 0942 形状三标签与缺证双后继首跳在原入口首读前明确拒绝，无第二跳；原归档 0942 保持 `HISTORY_REQUIRES_TAKEOVER`。不把任意早拒算晚门。按 SPEC 逐参数把仍有效的批准、防重放、直接前驱、K0、派发和晚拒义务在合法 E→N2→N3 上另证，组件与入口分列；旧事故不恢复资格，历史身份专例不改。保留原两叶 778 个完整 nodeid、全部参数和原失败；第三叶另计，不删、不跳、不以早拒充数。

记录前后像和限域差量；按 D28-06 复测全案。仅沿原隔离权限，按 D3 和 D4「候选绑定与回退」重测最终 LIVE_PATHS、真实双制品、C、INTENT、Reader、首读及 21/22、唯一 FINAL 与 child 实收；诊断桥、旧身份或替代摘要不代签。原 Validate 只读独立核对差量并复验；缺证不通过，生产 HOLD。

<a id="r28-t3"></a>
## R28-T3：普通 E 合成身份与不可读反例（2026-12-24）

Pascal 批准 #5932 后两项离线测试修正。仅对本节指定的测试构造和工装取代 T2 禁改 Rust、原测试输入固定及旧列举范围的冲突部分；不叠加其它写权。T1/T2 已实现的 Python 四件本轮只读，验收义务不变。T3 的 Rust 文件列举和场景范围已由下节 T4 替代。下列路径相对 BOT，SHA256 为本次修前原字节，变更仅限测试编译可见：

- 优先 `src/service/predict_fun/account/manual_restart_1d6a/current_takeover/capacity_tests/rr27_cash_pending.rs`（`aecd29bc456aec76978a37d01c3a9fcf7d97f9aa32319c1cc0353fb68b5925ce`），仅 `rr27_public_cash_fixture_for_fault` 及直接相关装配，使普通 E 的合成源与原主件确认身份一致。保留原生探针、两读、派发实收和身份不符拒例，禁止篡改 argv、替换凭据、回填结果或伪造通过。
- 仅前项不足时，按实际依赖最小使用 `src/service/predict_fun/account/manual_restart_1d6a/current_takeover/capacity_tests.rs`（`dfc62ee12623b6e271717d5a335dae4e5db9f0e6e26918723ffdee2d574d2447`）的 RR27 专属合成历史构造、`src/service/predict_fun/controlled/r16_fixture.rs`（`eb255930217c883800ef1b6848fc17b1f17812a2ebb71e82dacffc137ddc7e03`）的专属 trader/owner 构造；同源绑定，不改变共享默认值、其它场景、余额、委派、Unknown 或负控语义。三件均不得进入已封双目标的 .d 或登记输入。只在原隔离内以新标签离线编译测试 libtest，核源差量、selector、实际命中与原生退出；不改生产、登记、pin、正式制品及其依赖，不重编发布件。
- 仅本人私有测试工装分辨 `test_rr26_manual_pre_activation_drift` 五个 unreadable 参数：严格绑定 nodeid、目标路径、`opening` 主动注入点（T2 后像第 2268 行）、同一异常及传播链、精确类型与参数、errno 为空；不能凭文本、用例名或空 errno 放过。独立检测其它拒绝，真实、并发、来源不明、隔离异常或 runtime 拒绝按原止点立即停，不绕行。沿原隔离重新预检后每阶段按原入口核验该组一次，保留旧 92 为未知，仅留脱敏分类、计数与可得的原生退出，禁止输出原流。

原 42B LIVE_CONFIRMATION 不合格；须按 T2 证明 40B CONTROL_CHANNEL 原摘要与 E→N2→N3，N 两跳不代替。保留原 778、第三叶受影响项及新增 N 两跳；仅复用仍适用证据。按 D3/D4 重测完整 LIVE_PATHS（含 r16_fixture.rs）、双制品、C、INTENT、Reader、21/22、唯一 FINAL 至 child 实收。原 Validate 只读独立复验；无新增数据或运行权限，生产 HOLD。

<a id="r28-t4"></a>
## R28-T4：RR26/RR27 合成身份与冷启动（2026-12-25）

Pascal 批准 #5935–5939 后按测试行为修正。T4 取代 T3 对 Rust 合成身份仅限上述三文件及 RR27 的约束，T3 路径与修前摘要仍作基线；不改变 T3 权限反例规则或其它验收条件。仅原开发者可在 BOT/src 内、仅测试编译可见且不属封存双目标编译或登记输入的现有 Rust 测试夹具、探针及其直接必要的冷启动构造链，最小修正下列身份传递。以实际依赖为界，不逐文件申请；逐处记录调用关系、所需差量和前后摘要，禁止借此修改无关场景。

- RR27：沿 `rr27_public_cash_fixture_for_fault` 至 `startup_equity/rr27_cash_pending.rs` 的原生探针，核 metadata、source、每次冷读（含 `n25_fault_trader` 重建）及实际消费身份同源。只传必要合成身份，不复用热状态或覆盖故障。
- RR26：沿 `startup_equity/current_takeover.rs` 的 `n25_entry_native_probe` 中相关 `current-reusable` 路径，贯通 B25 entry、R25 合成历史、owner、现金漂移与故障冷槽。保留共享默认、原订单/余额/委派/Unknown、身份不符等负控；不跨场景改默认，不以真实账户、凭据或重写被测 argv、回执、缓存及结果补齐。A94 原七件独立隔离，保留 `HISTORY_REQUIRES_TAKEOVER` 和原两阶段断言。
- 原空根隔离内以规范路径和新标签仅编测试 `libtest`；核实际源差量、双 `.d` 与登记输入排除、selector 和命中。不得改生产代码、Python 候选、原断言、发布依赖、登记、pin 或封存件，不重编正式双制品。`LIVE_PATHS` 成员即使仅用于测试也按最终字节重测完整身份与受影响消费者。
- 两路原 42B 失败保留；按各自原入口实证 40B 原摘要、空 stdout、双 EOF、空事件、原资格和后继链，严禁 N 代 E。原 778 不减不换，第三叶与新增 N 两跳另计；按 T2/T3、D3/D4 验完整双域至 child 实收，诊断不代签。独立 Validate 只读复验。无新增真实数据、交易或运行权限，生产 HOLD。

<a id="r28-t5"></a>
## R28-T5：测试时钟、旧归档迁移与中断续接（2026-12-25）

Pascal 同意 #5948 后集中修正。仅在以下范围取代 T3/T4 的 Python 测试只读限制及旧归档成功预期；原开发者只改 BOT `tools/predictfun/tests/test_btc5m_reusable_restart.py`（修前 SHA256 `fc86999916e7b88444d7907075b73f931c03cdff846cda5825029fc9f16cea24`）的下列测试与直接专用夹具、本人私有工装；行号指修前。不得修改生产、Rust、真实归档、凭据、发布件、登记、pin、被测派发参数或放宽校验。原验证失败、未证与超时保留。

- **RR27 普通 E**：`rr27_public_ordinary_e` → `rr27_public_next`。原 32B 未证首因；只在原无 proc、无业务网/真凭据的启动前拒绝路径补一次同条件取证，保留同次原生退出、摘要匹配布尔、时间关系与首拒，不能按长度推定。只有确证合成确认在正式子进程真实 UTC 之后导致过期拒绝，才将该场景合成 origin 前移，保持原相对间隔、事件顺序及有效期，使 E 确认落在真实有效窗。不得调整系统时钟、冻结正式子进程时间或补写回执。仍须 T2 原 40B、原资格及 E→N2→N3 全链；其他首因不据此扩修。
- **旧归档**：保留 `test_rr27_archived_complete_main` 原 13 个参数及完整 nodeid。按当前事故准入逐项对应原断言、真实首拒及副作用；旧普通成功 `[None]` 对事故须在 `RESTART_APPROVAL_REQUIRED` 拒绝，无后续读槽、轮换、派发或状态改写。其它参数分别核实际目标；仍有效的准入、来源与声明完整性、producer、首读、verify/seed、激活、轮换、派发及正控，遇前门遮蔽需在合法前置上另证原阶段和效果。禁止把统一早拒、空命中或仅诊断当通过。`producer-index` 禁写原件及只读映射；仅在隔离内用独立合成输入做同义负控，实测真实校验器。不可等价证明即列缺口，不恢复旧事故资格。
- **RR26 连续状态**：仅为原 B→C 及依赖反例在同一私有隔离轮次按原顺序建立必要前态。A94 七件仅原 `test_rr26_early_exit_and_0942` 两阶段可见，保持 0942 拒绝、无 proc E 与有 proc B；终检后隔离掉归档，验证后续不可见，仅传本轮真实生成的合成状态给原 C 消费者。不得代造 B、借旧缓存、保留归档副本或与 232827 混用。
- **中断项**：仅原开发者就 Run 4966 缺回执的 `seven5943x16`、`seven5943x17`、`sep5943x17` 按原选择器与完整参数各续接一次。先核无遗留及新标签未占，按原空根逐组重验隔离，归档仍仅原分组与用途。串行、逐项记录启动、原生退出、命中及前后只读核验；单项外限覆盖内限和装卸、终检、留证余量，不用短整组限时截断。旧 124 不追认，遇新超时、回执不全、安全或权限不明即停，不另行重放。仅保留同次内存过滤后的脱敏证据。

先固定最终测试后像再续接依赖项，记录差量和证据适用性。该测试文件属于 LIVE_PATHS，须按新字节重算、复验实际消费者和受影响项；原 778、第三叶及新增 N 两跳不减，补证另计。T3 一次性权限组不重复消费。保留 T4 及 D3/D4 其余要求，正式双域 C、INTENT、Reader、21/22、唯一 FINAL 到 child 实收不得以诊断或旧 PASS 代签。原独验卡按最终候选独立实测，未齐不放行，生产 HOLD。

<a id="r28-t6"></a>
## R28-T6：固定栈、单叶源码漂移和等价边界注入（2026-12-25）

Pascal 同意 #5953 后的集中修正。以下仅取代 T3–T5 相冲突的测试定位、单叶隔离映射和夹具限制。只允许原开发者修改下述已授权测试及本人私有工装；原独验者对仓库只读，在本人原隔离内独立复验同一反例。相对 BOT `tools/predictfun/tests/`，修前 SHA256：`test_btc5m_reusable_restart.py` `83a20c102d2d4ceafb0d5d6496d762ec904530e7e1e2fa80004e9e6da113570d`，`test_btc5m_rr27_restart_refusals.py` `a7902a12d69f290765c73c388c448a6b1e86616ebc246f879eecb94118145139`，`test_btc5m_launch.py` `5120e50c0f5db020e10a946d9abe39a622998abef807a1fe836ec8248097bfa6`。T5 普通 E 首因已取证并仅前移合成时钟；旧 32B、42B、原 RED 及缺证保留，已用一次性许可不重置。

- **固定栈**：在 T1/T2/T5 已授权测试范围内，仅同案真实栈与最终源码证明同函数、同谓词、同首拒后，校准固定行号数字，不逐行再请批。已见第一叶 `rr27_public_next`、`test_rr27_public_direct_drift_after_cold_read` 的 615→696，以及 `test_rr27_public_nine_early_refusals` 的 1026→1030、1033→1037、两处 1077→1081；定位线索不代替最终实测。禁统一偏移、动态自等、只匹配错误码或弱化副作用、调用次数和先后顺序。各案按原隔离独立建态，合跑污染不算目标拒绝。
- **源码漂移**：仅第一叶 `test_rr27_public_nine_early_refusals[source]` 及其专用工装。BOT `src/main.rs` 宿主原件（`05d70ed65ec4e8f2d191748ae812206bf8fb536f489ca2098faf417e4390226f`）始终只读；仅在此单例的原空根隔离内，以一份同字节、私有、无链接、用毕销毁的易失副本替代该单叶测试映射，不增真实输入。验证宿主与写端隔离、初始摘要及消费者路径，保持普通 E 合法；在原注入点只变副本，实证原读取器同次读到该差量。禁止可写宿主绑定、写仓库、改编译输入原件、运行副本、放宽其它只读项或使用无关同名文件。测试本身不得在常规宿主运行时写源码，未确认隔离即拒绝。原 :2994 的 `len(matches)==1` 只属 V6；仅此项可据实改为 R28 同一源码漂移的实际拒绝谓词（`_release_selector` → `_r28_pair_inputs`，先核实际首拒）。非纯行号更新。仍须 `HISTORY_REQUIRES_TAKEOVER`、首读前拒、无新读/派发/写入及原保护不变；验后核宿主、封存件及其它输入未变。不得把该副本带入其它测试或正式身份。
- **旧归档反例**：沿 T5 第一叶原 13 参数及直接专用夹具，保留旧事故入口早拒，另证仍有效的真实后段与副作用。两个订单边界反例按 [R28-T7](#r28-t7) 分项验收，不在事故路径注入历史订单详情。

T5 其余范围及停止规则不变。无生产、Rust、发布件、登记、pin、历史原件、真实账户或联网权限增量。固定最终测试后像后重算实际身份，核原 778 不减不换，第三叶及新增项另计；T5 中断组三组各一次不重复。按 D28-06 及 D3/D4 实测全部受影响消费者、完整派发与双域至 child 实收，原独验不减，生产 HOLD。

<a id="r28-t7"></a>
## R28-T7：旧订单详情与本次封存分别验收（2026-12-25）

Pascal 批准 #5958 后的分项判据。按 RFC:22–23、SPEC:42、116、149、337 及本设计:69、126，仅修正 T6 的两个测试预期，不改业务、接口或分区。`startup_history.rs:890–898,1131–1143` 的事故分支先返回，旧详情门 `:1272–1273` 不在该路径。撤销两案在事故 verify/seed 消费历史订单详情的要求，禁止为测旧门恢复详情查询。T5 原 13 个完整 nodeid 全保留，含 `verify-invalid-bound`、`seed-invalid-bound`；逐案验证旧入口实际首拒及无新增效果，另按以下三项分别留正控、单变、真实消费者和副作用证据，三项缺一不通过。

1. **旧严格路径**：仅在合法的非事故严格读或独立隔离的旧原生校验入口，固定同一订单和上界，只令实际返回的 `makerAmount` 超出 `max_cash_atoms` 1 atom。核同值正控、变异实被读取、原绑定拒绝及无错误提交。可复用原 `current-recovery` 的 `r27-bound-atom` 传输及真实消费者，先证可达；改上界、现金差或其它早拒不代签。不得绕过现行入口恢复旧事故成功资格。
2. **R28 封存**：合法分区对照下仅将 A 的 `max_cash_atoms` 改变 1 atom，实测原约束核对拒绝；另对合法事故链逐槽核 H/A 详情尝试均为零，T 为空，必读事实与完整分区仍须核。可复用 `r28_partition_compares_the_entire_ordered_declaration` 等真实校验和原请求计数，分别标明合成与实际绑定证据。A 仍 UNKNOWN，不授额。
3. **R28 晚拒**：两个参数分别对应 verify 和 seed，沿合法正链仅在目标阶段引入该阶段真实可达的异常，核实际首拒、此前成功回执分别 1/2。verify 前未轮换、旧保护不变；seed 已轮换设防、保留新保护；拒后均无新增业务效果。可复用现有原生读槽及 broker 反例，必须实证相应调用前缀、拒因和状态；不得把入口早拒、仅组件失败或成功主流程冒充本阶段拒绝。不得注入返回值、异常或伪造回执，不声称三项为同一故障端到端重放。

沿 T5/T6 原第一测试叶与直接专用夹具、私有工装调整上述断言及装配；其它权限、拒绝规则、全集、正式双域及独验不变。第一叶续接前像 `742e58d2046a1435b3ce8092937e7e63b1ab408ac4e62bef037e9f80149c13a7`，对应 `driftok5954` 输入摘要 `9463468f769f16e34286d806fcad4c1db8765094afc73d85f119fbae12fb1cb1`；此前摘要仅用于归属。不得修改 Rust、重编开发测试件或正式制品、扩读归档或动生产。真实证据不足的分项记未通过，不消耗已用的一次性许可。

<a id="r28-t8"></a>
## R28-T8：四项测试证据判据（2026-12-26，仅设计）

仅细化 RFC R28.1、SPEC R28.5 和 R28.D3–4（本文件:96–130）的取证含义，与 [T14](#r28-t14) 合读，不取代 T1–T7，不改业务、公开协议、候选、非工时预算或任何授权与禁令。依据同日 `data/reports/2026-12-26-btc5m-r28-{independent-assessment,evidence-review}/report.md`，以下均为**待证预期**。同案对照固定来源、身份、窗与有效前态，只变目标事实及其必然投影。逐案分列实际首谓词、公开原因、原生退出、请求与效果增量、未到达段；未知不填零，缺正控或错门不计覆盖。

行号相对 BOT `e2a19b322378e75d51749a9425e2e682d11d0832`。`B/` 指 `src/bot/runtime/`，BT = `B/live_control/tests/startup_history/startup_equity/current_takeover.rs`，CT = `B/live_control/tests.rs`；`A/` 指 `src/service/predict_fun/account/`，Q = `A/runtime_claims.rs`，QT = `A/runtime_claims/current_takeover/tests.rs`；`P/` 指 `tools/predictfun/`，PY = `P/tests/test_btc5m_reusable_restart.py`。路径仅定位，不是修改清单。

### D28-09：同读有款，首笔提交前拒绝

- **保留分证。** BT `r28_broker_probe → r28_claim_replay`:7–100,192–197 已有同 broker 成交重见、合法领取两读只记一次、错款 `R28_LIVE_CASH`；但 :64 先 `apply_official_result`，:71 已有一项 outcome。BT:227–315 有锚推进、反证单独及相抵、读中失效，但空 attempt 不证非空批。QT `r28_order_source`:2415–2465 的付款开关只分正误，`r28_seed_fixture`:2467–2495 的故障在另一实例；两段不能相加。
- **成对前态。** 以 BT:13–59 的 seed、严格绑定本窗成交、Closed、完整水位、库存与净支出、预占归零为起点；同案同 broker 和来源，每个读次核 lane、closed 集、编号与 generation 围栏。读前按 attempt/市场记既有官方结果（含金额与 `cash_confirmed`）、已记和待记 claim、账、成功读版本与 checked、seed/现金锚、锁存与新增资格。另标本次尚无 outcome 的目标及同批非零应付款，逐笔核交易、官方结算、销毁、实收和库存现金等式的归属。不能把已提交结果、仅 `pending_claims` 或非空市场列表当新增。
- **正控先证。** `B/live.rs:1082–1196 check_runtime_account` 实经 `read_runtime_batch → resolve_batch`，在原围栏内 `preflight_batch` 前辨 `official` 中至少一个可新装的结果及同读非空 `fresh`；按 `B/live_accounting.rs:989–1097 official_plan` 核新增行与前像，排除重复空操作。须见 `commit_r22_official` 真进入且装入目标，随后 `install_account_read` 安装本次成功读，再由 `promote_pending_claim` 或 `credit_claim` 精确入账一次；核实付、账差和 `cash_confirmed`。刷出后另核 `B/live_control.rs:1638–1684 promote_cash_anchor`，与 :227–243（BT）可推进组对照；仅满足该处全部条件才期望新锚，区分安装后按规则失效的读。相同成交与款重见不再增结果或信用，合格复读本身不等于重复入账。
- **待提交来源。** Q:1741–1812 的结算、`bound_claims` 与 `ledger.payments` 对上只证款项归属，不证 `live.rs:1123` 同时交出非空 `official`。若涉及迟滞，Q:1358–1405,1829–1856 的原生市场、唯一 owner、区间与证明仍须实核，`PositionLag` 本身不算提交计划。分别以市场、attempt、代和金额对回 `official_plan` 的新增行与 `fresh` 项，不假定两者必属同一笔。只有付款或仅见等待返回时，保留该段证据，非空批可达性未证。
- **单变与时序。** SPEC:119 每种反证（撤回、原空腿、A 迟到成交/扣费、H 腿增删改、旧款、异常冻结/旧待结、未知进出/费）保留单独组；混合组保持上述合法新增原样，只叠加该反证；能相抵者另保留逐腿可见、反证净额为零的组，不能只改总数。按 Q:1505–1541,1573–1589 及 `check_live_segment`:617–647 核真实页、归属和区间，区分本窗详情与 H/A 零详情。例如同区间等额异向的额外收付，须证合法款未变且无归属腿确实进入核对；若在 :633 首拒，应为 `UNATTRIBUTED_CASH`。早拒只认实际读取的前缀；未读到付款不称同读，解析前拒不称已形成待提交批。晚门以同批非空计划已到、仅 `Boundary::Commit` 前撤回为时序对照，不替代各来源反证。
- **拒绝判据。** 从本读开始至返回（含适用的刷出后），以同读有序记录对照正控，首拒须在首笔官方提交之前：`live.rs:1172` 调用入口次数为零，:1173–1186 安装、转正和授信均零新增，:1228 不推进锚；逐键核原账、原结果、待记项和基准不被改写，旧读可失效、不得续鲜。停新增转人工、废未用许可，核 `must_end`、不可新增、无新预占/签名/首次 poll/POST，保留审计与必要尾查。不能凭末态相等排除先记后撤，不能凭 `Ok(())`、非 `LOCAL_ACCOUNTING_UNPROVEN` 或零 POST 代签。QT:2420–2424,2490–2494 只数请求，BT:133–179 是另一 sender；缺同源组合、真实非空批来源（含 `live.rs:1099–1104` 等待分支是否实进）、首笔入口时序或同 broker 首次 poll 观测，分别止于输入、可达性或效果未证；不手填官方批。

### D28-10：三对资金输入与止损分证

保留 CT `incident_send_boundaries`:3174–3200 的 `check_live_entry` 单门对照；它不分配、不发送。发送证据看 CT:916–962,3201–3255 `sending_fixture_with_trace`、原 ACK、`trace.first_post` 和 `transport.signs/posts`，对应 `B/taker.rs:77–116,161–284,419–479 take_live_candidate → submit_live_candidate → check_live_entry`、`B/live_control.rs:1101–1187 with_send_permit`。控制中断组不是资金组。

以本候选 `controlled_reservation_atoms` 实得正数 W 为准，不套组件的 SCALE。按 `taker.rs:465–478` 记官方现金 F、已应用净支出 S、既有预占 Z，足额看 `min(F−Z, B−S−Z) ≥ W`（原 checked 运算）；是同一比较的三个输入情形，不造第三个判断。每对独立等价前态，对照值 W，短缺值 W−1 atom：

| 只变项 | 足额 → 短缺 | 必须排除的混因 |
|---|---|---|
| 官方现金 | 固定 S、Z，B−S−Z≥W，仅 F−Z 从 W 到 W−1 | 读有效、同代同户；缺读、陈旧或未解释账差不是现金不足 |
| 原始 B | S=Z=0，仅 B 从 W 到 W−1，现金充足 | 不改策略上限或 K0；不是已有消耗 |
| 剩余额度 | 固定 B>W、Z=0，异市场已闭合支出 S>0，仅 S 多 1 atom，使 B−S 从 W 到 W−1 | 用 CT:423–448 `apply_risk_fill` 的真实账变及相应新读，现金两侧均充足；不再调 B，不用同市场前单 |

CT:714–740 默认发送市场为 1，不能照搬组件在 1 成交再测 2 的编号。两侧须有同等有效的未交易市场、匹配的 pending candidate、预提交通过、无冲突 attempt/等待/锁存，身份、控制、时间、Gas、边际、最小额及单笔/市场/总额门都过。短侧首拒必须是 `Blocked::InsufficientCash` 且无 attempt id/guard；对调用前后核编号、attempt、预占、签名、permit、首次 poll 与 POST 均无新增，不误锁损。足侧须实见新编号和 W 预占、签名、许可至隔离传输首次 poll 与 POST 各一次；只证交接，不证成交。无足侧命中、读代不匹配、输入精度或原约束不容该差量，止于组件证据，不放宽批准、不改生产参数。特别是 B≤K0 且现金只随同额支出减少时，现金侧不会比预算侧更紧；受控入口的局部输入区分不证明事故全链能自然产生该状态。

在 `taker.rs:223–230` 比两侧同一 W 和各分量，短侧在此返回，不能声称执行过 :231 后的同市场检查或边际检查；由前态和足侧实过排除这些干扰。:102–113 对既有单的尾查另记。足侧按 :258–283、`live_control.rs:1135–1187` 对同一编号核预占、许可消耗与交接，区分进入回调和末检后真正首次 poll。CT:443–447 的余额从固定 `100 * SCALE` 扣减，须先对上发送夹具自身基线与成交身份；不能原样套数或拿不相干的读补齐。

止损另按 PY:792–806 `_incident_loss_boundaries`、`P/btc5m_startup_equity.py:344–351 derive_loss_atoms`、`A/manual_restart_1d6a/percent.rs:94–117 RiskBasis`，以首读 K0 算 `R = (K0 × 2000 div (10000 × 10^12)) × 10^12` atoms（向下整至微 USDT，原溢出、零及不可表示拒绝不变）。BT:199–225 `r24_apply_loss_fill` 以完整记账净亏损 R−1、R、R+1 atom 对照 `B/live_control.rs:1724–1746 refresh_live_risk`：低于仅过止损门，等于和高于须见首次触发值、`LOSS_LATCH`、停新增，价格恢复不清。已交易市场三案零发送不证首因。保留 CT:613–661 原 drive 和 :1674–1689 首次触发仅发一次；对 PY:2400–2505 `test_rr26_manual_machine_protection` 与 `P/btc5m_launch.py:1919–2024 _read_predecessor_protection` 分辨合成标记和真实锁存来源。T14 要求同一次真实事件/账分证原支持入口实际最早拒绝及保护读取 `LOSS_LATCH` 首拒，不要求入口越过资格门；核销、确认、换窗或换 K0 均不清锁、不增 B、不重授，拒后不进 seed，按拒绝阶段保留既成效果。缺来源至消费的对应即未证，单置布尔不代签。

### D28-07：只补弱拒绝断言

QT:1953–1955 `r28_native_history_consumes_every_page_without_detail_or_partial_receipt → r28_native_read_cases`，以 `reader_for → ReadOnlyRestartReader::observe → Q:1494–1571 read_runtime_account_observation` 的无变化正读为基线，划转组对 `transfer`。保留 QT:2656–2669,2722–2731,2736–2738,2743–2757,3049–3091 等精确拒因和 :2791–2858 实测费用、allowance、未知冻结依据及水位校验；不直供不记零、不推全额可用。下表每个标签独立比较，止点之前须有合法前缀，之后不得越门。

前缀按 QT `R27RuntimeTransport`:1640–1919 的同次 `calls`、`inventory_reads` 对实收变异：:2909–2923 的市场/类别 82 次、matches 两页而无旧详情，随后按 Q:1513–1548 依次核链头、`/account`、余额、OPEN、授权、activity、positions/退休、变化、末锚，截至首错。核实际顺序、页游标、末请求和重数；并发 RPC 按实际发起与返回区分，不虚构串行次序。

| QT 弱项 | 实际单变 → 首个须辨的事实及请求止点 |
|---|---|
| :2648–2672,2739 `wrong_account`、`freeze` | `/account` 分别为地址异户（`check_identity`）和额外 `frozen` 字段（账户响应不合定义）；同末请求不能互证。均止于账户，不到余额；后者不是已测冻结额。 |
| :2660–2661,3037–3048 `gas`、`allowance`、`short` | `eth_getBalance` 空结果，未到 OPEN，不是零余额；后两案 OPEN 已过，`A/runtime_claims/current_takeover.rs:302–317 check_incident_route → authorization_read` 的 allowance 调用分别返回 null、有效值低于 required 1 atom，均不到 activity。须辨调用对象、选择器与返回类别，数 `eth_call` 不够。 |
| :2732–2742 `activity_missing`、`activity_failed`、`activity`、`activity_loop` | Q:192–259 `incident_activity`：前三案在第一页分别因缺 data、success=false、`createdAt=opaque` 时间解析失败（`R28_ACTIVITY_TIME`）止步；循环须到第二页 `after=next` 重返 next，拒 `R28_ACTIVITY_CURSOR`，不取第三页。均不到 positions。 |
| :2673–2690 `denied`、`missing`、`timeout`、`decode`、`oversize` | 保留原 HTTP/页长和次数断言；均须第一页成功、第二页 `after=next`，分别实见 403、404、TimedOut、非法 JSON、101 行越界（原 `R28_PAGE_SIZE`），不进持仓。仅 `step=ACTIVITY` 不能区分超时与解码。 |
| :2758–2782 `expiry_*` | 对合法 `expiry` 第二页，`expiry_wrong_token`、`expiry_protocol` 分别核 token 不属该市场、协议不符，同为 `R28_ACTIVITY_MARKET`；`expiry_duplicate` 第二条、`expiry_pending` 改 CREATE、`expiry_amount` 附金额分别核失去唯一非资金例外后冷槽无归属 `R28_ACTIVITY_UNATTRIBUTED`；`expiry_redeem` 有交易定位但无本窗归属，核 `R28_REDEEM_OWNER`。均不到 positions。 |
| :3037–3048 `cursor` | 现仅 `capture` 组件。对照正常持仓页，须已过 activity，核 :1802–1805 含 lost/hidden 的 positions 首次空页带 `repeat`、续页实取同游标且再次返回 `repeat`，首拒为游标重复而非空持仓，无第三页或退休提交。缺 `reader_for` 同变异实收则不签原入口。 |
| :2732–2742 `receipt`、`failed`、`reorg`、`delta` | 对 :2938–2963 `transfer` 的 7 atoms 流入断言；四案在原入口均须过退休读。Q:842–942,966–1042 `incident_changes → cash_census_inner`：`receipt` 整块正常、单笔 null，核缺单笔（到 :1066 `charge_logs` 则 `RECEIPT_LOGS`）；`failed` 整块 status=0 仍带日志，`parse_receipt` 拒 `RECEIPT_STATUS`；`reorg` 整块回执块哈希不合头，拒 `RECEIPT_IDENTITY`，后二者不到单笔。`delta` 整块、单笔与归属复核均过，余额增 8 而非 7，拒 `R28_CHANGE_RESIDUAL`，不到末锚。 |

逐案在原错误返回处对首因、类型和 `code/step/reason`，另对 `src/bin/btc5m_reconcile.rs:160–167,243–315,751–763 account_snapshot_failure` 的公开映射及实际退出。例：未列入公开集合的 `R28_ACTIVITY_TIME` 与 `R28_ACTIVITY_CURSOR` 即使同为 `account_snapshot / UNCLASSIFIED` 也不能互证；映射值不是实测进程退出。无成功首读回执、部分 stage/proven 或安装，不进确认、FINAL、次读、派发；保留已发请求及失败记录，已覆盖的一次性 reader 再读不增请求。组件 `capture`、CLI 早拒不代原入口；仅有方法名、同码或外层报错，缺实际响应命中、首错分支、公开结果或效果者逐项记未知，不扩公开错误集。

### D28-05：两案连续性与正式实收分列

1. **行为证据。** PY:58–61 `test_r28_broker_handoff[r28-empty]`、`[r28-transfer]` 各沿 `_archived_main → _incident_first`（:425–482,626–650,735–740）、QT `r28_entry_native_probe`、BT `r28_broker_probe`:181–186,370–395。逐案以同来源、批、户、窗、run、I 和首读原件串起仅待确认回执 → 21 一次两部分（明确空或逐项核合及风险承接）→ 另次 22 → 唯一 FINAL → verify → 发布、CAS 恰一且查空、一次派发、原锁由同进程 controller 连续接管、ARMED 读回后拉起 child → 同 broker `B/live.rs:723–891 seed_predict` 历史提交后安装。三槽稳定事实一致，区间、块、请求及原始摘要各核。仅划转案实测异于旧值、已反映变化只列一次；两案基线与成功读均为实测 K0，夹具 `0 < B < K0`，初始净损益、开账领取和新增信用为零。不能换 broker 拼接，亦非要求全程一个 PID。
2. **正式证据。** 对每案分别标明可对应的同候选完整输入、隔离与原生结果，以及本次批准、两槽、发布、派发和实收关联；无对应处留缺。D3 前置域以 `P/btc5m_control.py:636–674 public_identity` 实测 C（双 HEAD、主件、完整 files）、INTENT 原字节与实际 Reader 身份分别对 20；两读各核 `P/local_signer.py:609–630 reconcile_account` 至 `src/bin/btc5m_reconcile.rs:749–763` 的实收与回执。21/22 后以同 C 和含完整唯一 FINAL 的公配 P 重算最终摘要，对 `P/btc5m_launch.py:2808–2836`、`P/btc5m_control.py:2202–2248` 实收、activation、context 和正式 child `src/config/controlled_live.rs:513–552 bind_live_context` 实际映像与加载公配。两域不互代。PY:156–162 合成身份、NativeBridge 与同一测试件的 child 探针只证测试入口；`test_r28_native_first` 止于控制器。现缺正式两件同候选实际消费及与两案对应的证据；历史构建、pin、参数、摘要自洽或分段成功均不能补签。不设计替代执行。

**最小差量（未授权）。** 若已有同候选、同输入、同条件独立证据足辨上述事实，直接对应，不重复取证。否则仅 09 缺 BT/QT 同源混合输入和同读非空计划、首笔入口与效果次序，10 缺 CT 单门成对前态至原发送观察及真实锁存消费关联，07 缺 QT 逐案前缀、响应与首因断言。若原测试可见面不足，尤其 `live.rs:1164–1173` 无从分辨未调用与回滚，须另报该处最小只读观察需求，不能假设现有探针可见。05 缺正式实收材料，不以改桥补齐。以上均不授权改测试、Rust、重编测试件或正式制品、改 pin/登记、扩读或恢复执行；不加工具、门禁，不重置一次性许可或非工时预算。保留 RR26/RR27 普通 E→N2→N3 各自原 E 与连续后继、T7 原 13 参数及三证、R27 v6b/v6c 旧身份专例与原断言、原 778 完整 nodeid 不减不换，第三叶和追加项另计，原失败、缺证和独立 Validate 均保留。A 仍 UNKNOWN，生产 HOLD。

<a id="r28-t9"></a>
## R28-T9：#6023 三个 Rust 测试文件的离线实施例外（2026-12-26）

这是 Pascal 在原 I4 `t_a7a32284` 批准的唯一增量，不恢复旧轮。仅就下列三件的测试修改、测试件重编和定向执行，取代 [T7](#r28-t7):4355「不得修改 Rust、重编开发测试件」、[T8](#r28-t8):4360 沿用旧禁令及 :4414「未授权」「不授权改测试、Rust、重编测试件」的相应限制。其余禁令与判据原样保留。T8 本身仍是设计，不是测试结果。仅按 T8:4364–4371 D28-09 首笔提交前拒绝、:4373–4389 D28-10 三对资金与粘性锁存、:4391–4407 D28-07 首因与请求止点取证；D28-05 不在例外内。

**写入。** 仅原开发者可改下表三件中仅测试编译可见的相关测试及文件内直接必要夹具。路径相对 BOT，前像为工作树原字节；T8 其余定位不授写权。不得改生产源文件（包括加 `cfg(test)` 观测点）、Python、共享默认行为、依赖、公开契约或原验收。

| 文件与角色 | BOT 路径 | 修前 SHA256 |
|---|---|---|
| BT：09 同 broker 混合批与效果、10 止损触发 | `src/bot/runtime/live_control/tests/startup_history/startup_equity/current_takeover.rs` | `7474242142d8bec054725dd592c4a506ad79b550992e07489b6d5da72696bb09` |
| CT：10 资金对照、原发送边界与锁存观察 | `src/bot/runtime/live_control/tests.rs` | `cf5d82c37c6bdd6e08d67653a59ef7c3eb30d69850fbf3a208f570040d65a533` |
| QT：09 同源输入、07 原生读弱断言 | `src/service/predict_fun/account/runtime_claims/current_takeover/tests.rs` | `9ba45bfcc06c09d7eba4c8cf911a8fa387b402ad81316cdaa166d11814c551cf` |

**构建与执行。** 原开发者自测与原独立 Reviewer 复验各自在原空根隔离内，无外网、无凭据。先核三件均非已封 `btc5m_reconcile` 和 `polymarket-toolkits` 两目标的编译（各自 `.d`）及登记输入；不符或无法核实即停相关分支。各用规范路径、新标签和独立空 target，仅离线重编测试 `libtest`，只在各自新测试件上执行已证可分离的纯合成定向用例。禁构建、绑定普通或正式制品，禁改登记、pin 或封存件；不接触账户数据、交易配置、档案、凭据、网络、服务、数据库，不做模拟或真实交易。既有拒绝和不可分离方向继续冻结，不换形重放。

**逐项止点。** 09 无法观察同读首笔提交入口次序、10 无法证明某对实达或真实锁存至拒重授、07 无法区分某案首因、止点或实际公开结果，均按 T8 止于实证段。凡须改生产代码或超界才能补证，停该项及依赖项，报具体位置、缺失观测与未证断言，仅续安全独立项。未知不填零，不以末态代时序，不伪造、不降级，停项不算通过。

**身份与复验。** 固定实际差量和前后 SHA，逐件核 `LIVE_PATHS` 等身份关联；受影响者按最终字节依 D3/D4 重核完整身份与消费者，超出本例外仍列缺证。旧证据按候选、输入、条件分版；旧 PASS、自测或新测试件均不代签正式 Reader 与 child 双域实收。原独立 Validate `t_c2e512d0` 只读核最终源差量、双目标排除及隔离，独立重编复验，分别留测试件身份、完整 selector、实际命中、原生退出及逐案 T8 证据。保留 T8:4414 所列全部验收、历史失败和正式域缺口；Design Gate 不代 Validate。#5997 工时限制已由 #6077 取消，一次性许可不重置，A 仍 UNKNOWN，生产 NOT_AUTHORIZED / HOLD。

<a id="r28-t10"></a>
## R28-T10：#6039 D28-10 止损保护组件的第二阶段离线例外（2026-12-26）

Pascal 在原 I4 `t_a7a32284` #6038 后批准的 #6039 **仅及 [T8](#r28-t8):4389**。本阶段以如下单件追加、新例重编自测与独立复验、条件式原组件取证，取代 [T9](#r28-t9):4419–4433 的相应范围、前像与执行限制及 T7:4355、T8:4360,4414 等更早对应禁令；不取代止点、身份核验和验收义务。不重开三对资金、09/07/05。run5004 仅 T9 静态 Gate，5005/5006 仅局部自测；禁止旧名重放或改名复跑。

**Rust。** 仅原开发者在 BOT `src/bot/runtime/live_control/tests/startup_history/startup_equity/current_takeover.rs`（BT，1155 行，SHA256 `33a38e1ee0970743f821bfd6b4ea4cc89da58cf968dd3553c243cc886280d41c`）末尾追加新测试与必要私有夹具。既有字节、CT（已有 +129/−2）、QT、Python 和其它代码均不改。原独验者仅对最终候选只读独立复验。双方各按 T9:4429–4433 先核双目标排除、登记及 `LIVE_PATHS`，各在原无凭据、无外网空根隔离用新标签、独立空 target 仅离线重编测试 `libtest`，仅跑已证可分离的新增合成定向个案。

CT:401 的 `legacy()` 在 BT:1080–1095 只换 B、R，留下 total 10 > B 9、order 1 < 旧 r0 约 4.45（USDT）。须在预占前使实际参数与合成公配同源，`0 < target ≤ order ≤ market ≤ total ≤ B ≤ K0`；逐笔核合成成交量价、现金及份额费用、净仓、r0 预占与释放、累计占用均相容且合限，不只改公配，不声称过真实发送。以同次合成首读 K0 按 T8 整数 2000 bps 向下取整至微 USDT，公配与完整账基数取 B、阈值取 R。净亏损 R−1 atom 仅过止损门；R、R+1 atom 分别经原记账及 `refresh_live_risk` 首次锁存，核 `loss_trigger` 为首次触发的 `net_pnl`、停新增、`prepare_lifecycle` 原生 `loss_latch`、`stop` 各一次；同 broker 价格恢复后核净损益已回升、首值不变、不清锁、不重发。

**Python 先证分离。** 仅各自私有一次性取证工装可在上述隔离内调用未改的 BOT `tools/predictfun/btc5m_launch.py:1912–2017` 所在完整 `_read_predecessor_protection(existing, old_bytes, safety, now, recovery=None)`，不进 launcher 主流程或恢复取档。导入前核原模块解析、全传递依赖及顶层与调用副作用，包括 `btc5m_live_guard`、`btc5m_live_events → btc5m_control → local_signer → eth_account/jeepney`；核 `__file__` 推导的 ROOT、扫描与写端只见隔离合成树。原校验硬需的公开固定标识、存储常量仅作内存/临时夹具比对，不查真实账户、取密钥、签名、接总线或连库。不得替换导入、校验器或摘抄函数。不能证明与既拒方向完全分离即停 Python 及依赖项，仅续可独立的 Rust，不假定可跑。

**同次交接。** 每案单独捕获新测试原生输出，逐帧对同次账、run、窗、序号和时间；仅去 `BTC5M_EVENT ` 前缀，保留原序、原字节与换行，不从 `R28_LEDGER` 等投影重建、不拼案。隔离 `ROOT/data/reports` 下唯一匹配的 `evidence/<run>` 仅置临时合成 `started.json`、`public-config.json`、`live-context.json`、`ended.json`、`events.jsonl`。旧激活原字节、guard、safety 与五件的候选及公配摘要、授权引用、部署、账户、资产、gas 和时窗一致；合成标识不代表真实授权。按 started 时点验激活，`started_at ≤ event_time ≤ now`。无 final 严走 :2004–2015 不完整分支：`final_event_seq`、`final_accounting` 均 null，`audit_complete=false`，有效非 NONE 不完整原因；退出原因用原允许的非锁存值，不预填退出锁或伪造 final。

**判别。** 同轮 R−1 无锁正控须由原组件返回五件快照（:2066–2070）；生命周期零帧须对同次账与序号，不能证明读帧。等于、超过及各自恢复后（保留首触发原帧）须在 :2016–2017 首拒 `LOSS_LATCH`，排除退出字段及其它来源，仅归于同次原生帧及其账，不声称分别命中短路条件。另以命中案隔离副本仅变一帧序号，核合法前缀、:1990–1992 首错与 :2071–2072 `RESTART_OCCUPANCY_UNKNOWN`；仅去事件流内容作独立来源负控，应不再报锁且返回快照。副本不作原生证据。错门、应有帧缺失或不可归因均止于已证段。仅留脱敏摘要、命中、原生退出与逐案效果，不留原件。

组件返回不证正式资格，组件拒绝不证原入口拒重授或未进 seed。:4444–4448 行号和无 final 案仅述 T10 原组件；按 T14 另核同源入口，不把两证拼作一次直达。T8:4389 核销、确认、换窗或换 K0 不清锁、不增 B、不重授、拒后不进 seed 及既成效果仍须完整实证；T8:4414 全部验收、正式双域缺证和一次性限制不变，#6077 仅取消工时限制。本节不放行 I4 或启动原独验，不改公开契约。原拒绝及不可分离方向、旧 Python 套件、普通/正式制品及绑定、登记、pin、档案、交易配置、账户、网络、服务、数据库、凭据、模拟/实盘和生产均冻结；事故 A 仍 UNKNOWN，生产 HOLD。

<a id="r28-t11"></a>
## R28-T11：#6062 D28-10 止损只读路径延迟导入（2026-12-26）

**范围。** Pascal 在原 I4 `t_a7a32284` #6062 同意最小源码优化、必要身份复核与受影响回归，在 `t_d0f29e93` #6066 批准同文件兼容改动，沿原卡审查、实施并验证；工时按 #6077。仅就此处取代 [T10](#r28-t10):4440 及更早不改 Python 的对应限制、:4444 将控制器链列为必经导入的前提，不取消隔离。原开发者已仅在 BOT `tools/predictfun/btc5m_live_events.py`（修前 SHA256 `b68534fd1cf05a5cb67380e59a1c25cb77f321205d8f881ceda02bac7721b1f3`，下述源码行号沿用修前定位）将 :16 `from btc5m_control import candidate_input_error` 移至 `LiveRelations._apply` 有候选的非 EVALUATE decision 分支 :436 `require(prior is not None)` 后、:437 唯一调用前，并配套新增下述模块级 `__getattr__`。除此之外，原函数、调用、拒绝、异常处理、状态机、交易与风控不变。BT 当前 SHA256 `8fa1b431832a6e3686a94e7bbe492da216401eecac248d3c4579ea4b2d3dc64f`；BT/CT/QT 及其余源码和测试均不改。

**兼容约束。** `tools/predictfun/tests/test_btc5m_control.py:2420–2423` 在 decision 前即要求 `live.candidate_input_error is control.candidate_input_error`。单移只产生局部名，模块属性消失；事后赋值太晚，包装函数不是原对象。此为静态冲突，未跑旧例，不能按单移实施。按 #6066，模块级 `__getattr__` 仅在显式取 `candidate_input_error` 时惰性导入并返回控制器原对象；未知名不加载控制器，直接抛 `AttributeError`。不扩至其它导出，不预断模块字典、星号导入或其它消费者等价。若该链原依赖缺失且无其它入口先行导入，首错从加载 `btc5m_live_events` 时移至首次显式取该名或首次到达 :436 后、:437 前的局部导入，以先到者为准；仅止损读取不应触发该链。须核真实调用方、首错及副作用，不吞错或改判通过。

**身份。** `btc5m_control.py:76,636–674` 将该文件纳入 live `public_identity`；按 D3/D4 核修前后单件、完整文件集与双 HEAD、制品身份，追至 `control:2157,2187,2212`、`btc5m_launch.py:1647,2086` 的新候选与复核。`live_events:783–786` 以候选和公配身份合算摘要；`launch:1962` 核旧前驱自身绑定，不以新换旧。逐项记录前后摘要与证据适用性，旧签收不转移；不改 `LIVE_PATHS`、绑定、pin、登记或封存，不为核验调用正式流程。不可核即停相关项。

**回归前提。** 各路径在导入、执行前分别证明原模块解析、全传递依赖、原生库初始化、顶层及调用副作用与 #5965/#5966/#5984 等旧拒绝可分离；沿用 T10 最小空根，禁挂宿主命令目录，`__file__` 所定 ROOT 仅见合成树。任一未证即不导入、不执行该项及依赖项；不换形重放，不用替身、摘抄或静态推断代动态结果。仅分列下列受影响证据、首因、效果与原生退出：

- 原生校验与身份：核 decision 前显式取名的对象同一性及未知名行为；`control:755–782` 原比较一致返回 `None`，单改市场或侧别冻结事实分别返回 `CANDIDATE_INPUTS`、`CANDIDATE_SIDE`，不借旧套件取证。
- 合法与非法 decision：经 `LiveRelations.stage` 原校验，合法 EVALUATE → PRE_SUBMIT 推进；缺 prior 在导入前拒，具 prior 且通过结构校验但冻结事实不符在原比较处拒，均核 `LiveInvalid(OUTPUT_INVALID)`、原索引不推进。实达比较原需控制器及签名器依赖（仅后者按 [T13](#r28-t13) 隔离），不能以只读路径代证。
- 仅止损读取：独立冷启动核原 `launch:1912–2017` 及 guard 不加载 `btc5m_control → local_signer → eth_account/jeepney`。按 T10:4444–4448 完整组件与同次原帧，R−1 返回五快照，R、R+1 及各自恢复后首拒 `LOSS_LATCH`，单帧错序首拒 `RESTART_OCCUPANCY_UNKNOWN`，仅清空流的副本返回快照。run5009 RED 保留；5011 仅 Rust 开发自测 3/3，未留原流，不单跑 Rust 充数；5012/5013 止于导入前，一次许可不复用。

T10:4450 及完整验收义务保留。旧拒绝及不可分方向、旧套件、档案、正式和普通制品及绑定、05/07/09、交易配置、账户、服务、网络、凭据、DB、模拟/实盘、部署生产均 HOLD；事故 A UNKNOWN。run5016 仅对原 T11 设计独立静审 PASS；I4 #6072、#6076（5017 止损保护组件、5018 缺 prior 与控制器缺失首错）仅开发自测，一次许可均已用尽。原对象同一性、原比较、合法推进及冻结事实不符拒绝、整链拒重授仍未证。原双 HEAD `32227eca/e2a19b32` 仅作历史；2026-12-27 双 main `dfd5f880/2f058a06` 已含 CT、BT 及 events 后像（SHA256 `f30798c98ced1267c02e2e3a52daf21e6ad8973e9c5b79736593b5cf765d93d0`），不换 pin、不转签，不解锁 I4 或最终独验，不构成放行。

## 版本记录
| 版本 | 日期 | 内容 |
|---|---|---|
| V1.92 | 2026-12-28 | 配 RFC V1.85 / SPEC V1.86；仅同步普通末检冲突，候审未生效，保留 R28-T15；非 07-010 设计或实现授权。 |
| V1.91 + R28-T15 | 2026-12-27 | #6131，配 RFC V1.84 / SPEC V1.85。[R28-T15](#r28-t15) 区分历史复现与新窗证据，净移出零。修前 V1.90 + T14 SHA256 `502c7476c8ff27172d9cdf93a74fc37f00e5bcd8ef43a6de61a4927fabe36201`；旧轮自引按各自快照。 |
| V1.90 + R28-T14 | 2026-12-27 | #6101，配 RFC V1.83 / SPEC V1.84。[R28-T14](#r28-t14) 仅修订四项验收证据；修前 V1.89 含未提交 T13，SHA256 `746566c9f4260c56f539db9f8ce9658cecd16c6e72a3182236247295d1cdb3d8`；T12/T13 中原 :45xx、:46xx 自引指此前像。 |
| V1.89 + R28-T1 + R28-T2 + R28-T3 + R28-T4 + R28-T5 + R28-T6 + R28-T7 + R28-T8 + R28-T9 + R28-T10 + R28-T11 + R28-T12 + R28-T13 | 2026-12-27 | [R28-T13](#r28-t13) 仅同步 #6088 加载时机、首拒与隔离回归；修前 Design（含 T12）SHA256 `8aa45789dcd2e0bd838c261346da8b69f2a4eb79aa69350f4eaa8e57be452d46`；RFC V1.82 / SPEC V1.83 不变。 |
| V1.89 + R28-T1 + R28-T2 + R28-T3 + R28-T4 + R28-T5 + R28-T6 + R28-T7 + R28-T8 + R28-T9 + R28-T10 + R28-T11 + R28-T12 | 2026-12-27 | [R28-T12](#r28-t12) 仅同步 #6080 的测试及只读例外，不放行实施或独验。修前 Design（run5019 同步后）SHA256 `e1366b27537f0c64564829e1ef25efbf43543d02be075537526e36110244a29b`；RFC V1.82 / SPEC V1.83 不变。 |
| V1.89 + R28-T1 + R28-T2 + R28-T3 + R28-T4 + R28-T5 + R28-T6 + R28-T7 + R28-T8 + R28-T9 + R28-T10 + R28-T11 | 2026-12-26；2026-12-27 同步 | [R28-T11](#r28-t11) 同步 #6062 延迟导入与 #6066 已批准的同文件按名惰性重导出，保留身份及回归判据；修前 Design（含 T10）SHA256 `028e49aabfa582b7475afee94c00e9cc660b4ef200d2e2546ea0935525ced647`。#6077 仅撤销历次 R28 工时限制并同步基线；run5016 仅独立静审通过原 T11（SHA256 `a7219e73d1e90ea0485baec45c425e4a6319a8e52f08a23466c453346bb482ed`），5017/5018 仅开发自测，非独验或放行；RFC V1.82 / SPEC V1.83 不变。 |
| V1.89 + R28-T1 + R28-T2 + R28-T3 + R28-T4 + R28-T5 + R28-T6 + R28-T7 + R28-T8 + R28-T9 + R28-T10 | 2026-12-26 | [R28-T10](#r28-t10) 仅同步 #6039 对 T8:4389 的 BT 追加及有条件离线原组件取证，非实施或验收；修前 Design（含 T9）SHA256 `10ddd5b6f9009756dfa684b82aa84b916b1c0ab1ff29ff3e5377c4c5b1d8a031`，RFC V1.82 / SPEC V1.83 不变。 |
| V1.89 + R28-T1 + R28-T2 + R28-T3 + R28-T4 + R28-T5 + R28-T6 + R28-T7 + R28-T8 + R28-T9 | 2026-12-26 | [R28-T9](#r28-t9) 仅同步 #6023 对 T8 的 D28-09/10/07 三文件离线测试例外，非实施或验收；修前 Design（含 T8）SHA256 `b9463640cdbc0c963804393e4c646a09271b41dccafd27540a216d6125cac71d`，RFC V1.82 / SPEC V1.83 不变。 |
| V1.89 + R28-T1 + R28-T2 + R28-T3 + R28-T4 + R28-T5 + R28-T6 + R28-T7 + R28-T8 | 2026-12-26 | [R28-T8](#r28-t8) 仅补 D28-09/10/07/05 测试证据判据，不授权实施或实测；修前 Design SHA256 `ec3e532fc5e5f2f6591b1e0d347845053333e4dc9fc0cbfa3a78d1a621ef8e1b`，RFC V1.82 / SPEC V1.83 不变。 |
| V1.89 + R28-T1 + R28-T2 + R28-T3 + R28-T4 + R28-T5 + R28-T6 + R28-T7 | 2026-12-25 | #5958 后拆分旧严格订单上界、事故约束及零详情、verify/seed 晚拒三项测试判据；修前 Design SHA256 `a04bd5b59cf07d6075403bafd1be9edcbd4b5126e16cfe5982f6eb520c2f3536`，RFC V1.82 / SPEC V1.83 不变。 |
| V1.89 + R28-T1 + R28-T2 + R28-T3 + R28-T4 + R28-T5 + R28-T6 | 2026-12-25 | #5953 后离线固定栈、单叶临时源码漂移与等价边界反例；修前 Design SHA256 `d121b8baf43b0b27d4c55e4970cc3377d8d2af0c495e7f026f9fd5352338814c`，RFC V1.82 / SPEC V1.83 不变。 |
| V1.89 + R28-T1 + R28-T2 + R28-T3 + R28-T4 + R28-T5 | 2026-12-25 | #5948 后仅测试时钟、旧归档迁移、RR26 连续状态及一次中断续接；修前 Design SHA256 `9791a66bdeeccc2ea6f6dd1690d132818213c18b789cbb1daf5d697fc62293b2`，RFC V1.82 / SPEC V1.83 不变。 |
| V1.89 + R28-T1 + R28-T2 + R28-T3 + R28-T4 | 2026-12-25 | 仅按行为界定 RR26/RR27 合成身份与冷启动测试修正；修前 Design SHA256 `f6587b704a0a730241955479c2d73cdb4beb6fe1fe3a7160cee24801be119dec`，RFC V1.82 / SPEC V1.83 不变。 |
| V1.89 + R28-T1 + R28-T2 + R28-T3 | 2026-12-24 | YQuant 据 Pascal 批准 #5932 后方案限定合成身份与权限异常分类；修前 Design SHA256 `aee41973a6e0283536ca9a59a74aee8097c94e588acfd9617fc526ec07a3f947`，RFC V1.82 / SPEC V1.83 不变。 |
| V1.89 + R28-T1 + R28-T2 | 2026-12-24 | YQuant 据 Pascal 批准 #5927 后方案补记；修前 Design SHA256 `795e04aabf8c84ac30a6e6a6587f930b09e1c89ca8dfcecd5e494aad72389b6d`。仅非对象明确拒绝及三测试叶例外，RFC V1.82 / SPEC V1.83 不变，不授生产。 |
| V1.89 + R28-T1 | 2026-12-24 | Pascal 批准 #5917 两测试叶例外。基线 Design SHA256 `f1117ef639ea22a7dd067f0bbd484cf0d083e195e9dc4c9aa3de60191bc47ec9`；RFC V1.82 / SPEC V1.83 不变，不授生产。 |
| V1.89 | 2026-12-24 | #5818 配 RFC V1.82 / SPEC V1.83，R28.D1–4 限定读面、分段对照、快照开账与可达正反控。修前 Design V1.88 SHA256 `ed996691311210a4f10e3be7cdffb2ef32e87d4aade1ba64672e9deefc9235d7` 仅为 run4935 只读对照；本版待独审，#5787、预算及生产 HOLD 不变。 |
| V1.88 | 2026-12-23 | #5787 配 RFC V1.80 / SPEC V1.81；仅取消 232827 离线研发与双制品构建的 403 前置条件，上线前核验资格；运行拒绝、另次准启、D28-01–10 和预算不变。run4912 PASS 仅对应旧版 SHA，本版待独审。 |
| V1.87 | 2026-12-23 | #5782 配 RFC V1.79 / SPEC V1.80；仅修 R28.D1–4 首读前身份与 FINAL 后摘要、历史四键与直接资格五键及相应反例。run4908 对 V1.86 的 REVISE 保留，修订复核计原预算，未实施或放行。 |
| V1.86 | 2026-12-23 | #5780 配 RFC V1.78 / SPEC V1.79；R28.D1–4 仅直接事故一次，独验旧批、当窗实核、连续独占与撤回排序、提交前整批判否。替代 V1.85 路线与估算，不改历史止点，未实施或放行。 |
| V1.85 | 2026-12-22 | 配 RFC V1.76 / SPEC V1.77；#5772 原入口及历史 helper、首次与后继并集、机器读域、一次确认和停新增排序；规划候选，未独审或放行。 |
| V1.84 | 2026-12-22 | 配 RFC V1.75 / SPEC V1.76；#5767、#5769 重核 R28.D1–4：来源预算、机器覆盖、一次确认与失效传播。NOT_IMPLEMENTABLE/HOLD，旧止点仅留历史，R27 不变。 |
| V1.83 | 2026-12-22 | 配 RFC V1.73 / SPEC V1.74；按 #5760 重评 R28.D1–4，区分可补接线、未验事实与来源缺口。必要事实无安全映射，NOT_IMPLEMENTABLE/HOLD；保留旧裁定与 R27。 |
| V1.82 | 2026-12-22 | R28 配 RFC V1.71 / SPEC V1.72：当轮入口与 H/T/A 可达性、拒绝和最小补证；NOT_IMPLEMENTABLE/HOLD，不改 R27 原证据。 |
| V1.81 + E1–E11（含 E6a） | 2026-12-15 | #5311：Current 每槽零赔付与已验证 Q1 绑定、相关回归及一次性离线版本同步；不改变上游契约或生产权限。 |
| V1.81 + E1–E10（含 E6a） | 2026-12-15 | #5301：D6g 剩余缺证的测试输入、故障注入和同次观察，沿原独验；不修改业务、验收或生产授权。 |
| V1.81 + E1 + E2 + E3 + E4 | 2026-12-13 | #5158 后批准原 Cargo 消费者最小离线闭包与受监督 Unknown 测试装配；不变更生产、验收标准或旧结果。 |
| V1.81 + E1 + E2 + E3 | 2026-12-13 | Pascal 批准 D6g 单测试叶显式拒绝收尾及限域独验；#5143 的 clock[300] 失败保留，不扩生产或执行许可。 |
| V1.81 + E1 + E2 | 2026-12-13 | Pascal 批准本轮 D6g §3 第 1、6 步的双 HEAD、四处测试常量及独验清单同步；不扩展原门禁结论、生产授权或后续版本许可。 |
| V1.81 + E1 | 2026-12-12 | Pascal 批准 #5120：仅校准四处测试异常栈行号；RFC V1.68、SPEC V1.69、生产行为及独立验收不变。 |
| V1.81 | 2026-12-12 | #5100 配 RFC V1.68 / SPEC V1.69：D6g 同次被动 SEED、唯一 v6c 顺序与精确身份边界、G6 七项首门和差量；旧候选、失败及独验不变。 |
| V1.80 | 2026-12-11 | #5018 仅增 D6f 单一 R27 续跑反例叶路径与 G7 两参数原入口测量设计；旧2384行文件字节不变、模块别名复用原装配、不迁旧用例/扩框架/改生产/豁免行数；RFC/SPEC不变，原独验与HOLD保留。本次仅Design静态交接，不宣称动态PASS。 |
| V1.79 | 2026-12-11 | #5008 配 RFC V1.67 / SPEC V1.68；仅两个原测试文件/精确probe接线，真实测量/拒绝/fault/seed及replace→identity-verify→fsync→cas-unknown顺序；原图/独验/HOLD保留，静态合同不代动态PASS。 |
| V1.78 | 2026-12-11 | 配 RFC V1.66 / SPEC V1.67；新增双 manifest 唯一选择与离线 Unknown 注入节：实测事实、五路径写范围、无环顺序与停止条件。仅设计，不改 run4554 的失败。 |
| V1.77 | 2026-12-11 | 配 RFC V1.65 / SPEC V1.66；定义原生到期与否决锁存、完整收尾、严格消费者及新普通制品的文件范围。仅设计，不改 run4554 的失败。 |
| V1.76 | 2026-12-11 | 配 RFC V1.64 / SPEC V1.65；真实入口首读前严格 E/N、日志文件属性、九项早拒、合法起点及 CL2/5/6 适用性。仅文档，未签实现或独验。 |
| V1.75 | 2026-12-10 | 配RFC V1.63/SPEC V1.64，D6.5.4原位同步Pascal已批唯一公开node单条断言例外，四参数故障注入前严格COMPLETE/NONE，旧合法INCOMPLETE独立回归与全部原保护保留；原run4539 REVISE/open0/1/0及comment4944不改判。两ordinary实际.d均含live_events.rs，沿原recovery-m2-v1 fresh locked/offline真实build/真实.d/create-new全身份闭包，不复用旧reader冒新候选。原投影/现金分域/十二路径/G3不扩、proof/Gas不重议；仅静态契约同步，不写报告/源码/测试/制品，工程INCOMPLETE_NOT_FOR_RELEASE、生产HOLD。 |
| V1.74 | 2026-12-10 | 已批M2精确同步，配RFC V1.62/SPEC V1.63，以V1.73-A1为历史基线。D6.5.4仅两锚定冲突ledger：live_events.rs共用持仓投影/保原始零赔审计；估值COMPLETE/NONE与cash未完成/ended FACT_INCOMPLETE分域，launcher窄资格保原其它门，会计/严格reader/控制核心只读。原11+该Rust共12路径与G3边界、受影响create-new ordinary/真实.d/manifest/公开source union/公配/attempt精确重绑，未影响才复用v3；原四卡/独验及全部历史失败保留。run4537墙钟超时、41PASS/1FAIL仅开发子集，本卡仅三文档静态检查、非工程PASS/生产许可。 |
| V1.73 | 2026-12-10 | Pascal“我确认”后只集中校正M1/M2，配RFC V1.61/SPEC V1.62。D6.5.1a人工逐组回源G0–G7/ordinary：原字段/reason/读序/预算/时间/声明、G5原HANDOFF tuple及发布/CAS尝试和结果/读回/guard/证据/dispatch先后，G6纯两调用、G7原入口跨窗拒绝；ordinary原0500/真实.d/Cargo/上限/create-once/输出与新增检查分列。D6.5.4冻结仅cfg(test) PredictFunTrader关联构造器完整可命名返回类型/导入/每槽及全部bot调用，仍两注册父项/两新叶不扩可见性。唯一ledger保CL1–6三栏，待实施动态NOT_RUN/历史未证分开；原run4525候选/run4526 REVISE及全部旧结果/生产HOLD不变。仅三文档候选，不建源码stub，不跑编译/业务，不自签Gate或恢复下游。 |
| V1.72 | 2026-12-10 | Pascal已批准分层收敛，配RFC V1.60/SPEC V1.61：A旧固定成功UNPROVEN/本次不支持，B原wrapper调用同一安全段、C当前真实PRE_NATIVE_CONTROL_CHANNEL_EXIT E→N→直接后继及G0–G7逐原断言止点；M2选定raw S2＋原两发送A2、共同raw运输/现金锚、原writer合法origin/目标原_main、真实原ACK与完整CASH_PENDING/FACT_INCOMPLETE及四case/新增反控。精确未来白名单/测试注册/身份依赖分支见唯一D6.5；全为planned，作者静态检查不代原独立Gate/最终Validate。仅三文档，无新卡/实现/制品/敏感读取或生产许可，原run4522/4524及所有旧结果保留。 |
| V1.71 | 2026-12-10 | Pascal“同意纠偏和修改”下集中纠偏，配RFC V1.59/SPEC V1.60。校正CASH_PENDING须takeover=true及ended/accounting FACT_INCOMPLETE，定位两路由全发送后结算→原finish_controlled_live/prepare_final→同store/reader。M1严格wrapper实际顺序/新E不入anchored链及M2 history-only sign/POST哨兵证明现有fixture不能直接合并，精确缺口仍OPEN并blocked，非Gate候选；补未来文件治理/身份影响，不扩权限，旧finding及被拒记录保留。 |
| V1.70 | 2026-12-10 | 同卡有界续修配RFC V1.58/SPEC V1.59：D6.5.1a公开原node完整参数组/逐原断言及consumer/producer止点，ordinary manifest分离；D6.5.4以合法S＋本run ACCEPTED有序去重得D恰4，回源原两路由/真实broker/emitter及CASH_PENDING/audit合取，不误要求四新发送。M1同consumer公开正输入/M2合法seed与终态selector仍未闭，记CLOSURE_DOCS_BLOCKED_M1_M2，本作者卡blocked不done。自动静态node提取被拒NOT_EXECUTED、不绕过；旧run4521/run4522 REVISE与全部原结果保留。仅三文档，原图/代码/制品/平台/生产权限不扩。 |
| V1.69 | 2026-12-10 | t_22f51117按comment4900与Pascal“好的 请尽快完成”收敛D6.5六项ledger及D7：逐consumer/file:line、命题/证据/公开输入权限/原node替代/退出；含真实retry构造段最小接缝、A4原链与来源/身份反控、历史R3/018精确回放未证与通用映射、runner安全闭包及最终独验scratch构建/fresh消费者。原D5已交基线只读复用，不重建v3/自增v4；原失败/冻结/被拒动作保留，缺合法材料/等强度未证明确DECISION_REQUIRED。配RFC V1.57/SPEC V1.58，仅有界文档候选、非Gate/业务PASS，生产HOLD不变。 |
| V1.68 | 2026-12-10 | Pascal明确批准、原Implement comment4896登记D5.5：仅既有startup_equity测试两处旧HEAD常量对齐冻结实测HEAD，保留严格等式及其它全部断言；历史五源码和五v3制品全部只读，复用原图，不重构/构建/重开RFC/SPEC，不豁免runner/A4/旧材料/legacy/最终独验缺口；INCOMPLETE_NOT_FOR_RELEASE及账户/生产HOLD不变。 |
| V1.67 | 2026-12-10 | t_ad10b739依comment4888批准的已告知delta同步RFC V1.56/SPEC V1.57：D5.4单次cfg(test)hook接口、Rust隐私边界内opaque原状态/真实check_history_scope冲突→原stage拒绝、receipt后取消及放行对照、非test零行为差量证明与精确5源码路径；D5.1固定recovery-v3双普通ELF/两真实.d/manifest五路径、旧v2/v1只读、双pin/有限双表及无环冻结；D5旧24路径/D5.2/D5.3历史权限不累加，D6.4/D7测试/状态同步。已有取消自测不重写，旧失败/必需NOT_RUN不豁免；只交文档待fresh静态Gate/主控签收，不构建不解锁，账户/生产HOLD不变。 |
| V1.64 | 2026-12-09 | t_9390954d，依Pascal comment4867两项局部授权：D3b.1入口exact＋恢复槽限定失败清理保留原cache成功消费者/断言与join-stage-commit；D5原22＋特准测试＋唯一recovery=24路径/G3当前行数；D5.1有限release producer-selector-manifest重复消费者、旧支持/拒绝及recovery-v2普通reader/live/真实depfile/双pin无环闭包；D6.4反控与未完实质验收、D7/来源RFC V1.55/SPEC V1.56同步。旧RED/证据/业务/风控不变；仅文档交付，待新的独立delta Gate，非实现/独验/账户/生产完成。 |
| V1.63 | 2026-12-09 | t_afe924aa第3轮候选，承run4497 REVISE和Pascal重锚：01a旧candidate/guard无LF、新I/S/E/R单LF及raw域分列；01b唯一7语义digest/blob核＋2包装器登记＋3测试path仅存在性；02a 7归档+1fixture、0942仅对照、232827 guard/activation原验、新S3有限确认、完整D来源等式、L1单hash全入口与L2多未决原始输入/实际共用消费者及止点。RFC V1.54/SPEC V1.55必要同步测试合同；02b闭合设计保留，全部动态NOT_RUN。DESIGN_READY_FOR_REANCHORED_GATE非独审/业务/账户PASS，不生成fixture/不Implement，现实HOLD不变。 |
| V1.62 | 2026-12-09 | t_b42d0823 T2窄修（第1次，承接t_1832e0e8/run4495独立Gate REVISE 0/2/0），只改Design，RFC V1.53/SPEC V1.54字节未动（SPEC R27.1/R27.3已冻结同义务，I/S/E/R/F3/P1/A4键集与拒绝语义未变）。R27-GATE-01：D3a.1旧/当前候选分域、`candidate_digest(started)`等式、9条path冻结摘要白名单（7条语义path须等于`bot_head` blob，`control.py`/`launch.py`仅记录值）、`source_pins`布尔降级、缺项/冲突/未识别fail-closed；D3b识别前置与唯一费率(G,C,M)关系。R27-GATE-02：D3a.2归档232827旧拒绝输入接缝（8原件冻结SHA、脱敏渲染严格重建、字节账1400、D2谓词、同一I期望）、D2末段A/B流分列、D6归档夹具与S3由原`_read_startup_safety`计算＋四层覆盖分列、D5 bin组装点结构化提取最小delta、RR27-01/07/08/09/12与D7顺序同步。静态文档自检与真实SHA在Kanban；NOT_RUN，独立Gate V2未签，not-found/403/账户/生产仍HOLD |
| V1.61 | 2026-12-09 | t_29b1af2a局部续接，仅Design；承接已独审RFC V1.52/SPEC V1.53业务（本次管理版本RFC V1.53/SPEC V1.54）。A复用，B原native核旧约束与全未决/全声明、I/S/E/R分域、F3/P1/A4精确键及旧新严格拒绝、原Q1/S3/总v2不变、双槽/seed/写前与制品pin闭包；G3及RR27-08/09/11/12细化。DESIGN_READY_FOR_INDEPENDENT_GATE仅工程设计，run4491阻塞保留，not-found/403/账户及生产仍HOLD；业务/构建NOT_RUN。 |
| V1.60 | 2026-12-09 | t_29b1af2a/run4491仅T2 R27.D1–D7：核真实producer/accounting与consumer原子性，A严格一次UNKNOWN观测对及4文件必要闭包，RR27-01..12真实入口/边界映射；B精确列成功v2/Q1丢失逐hash终态/原经济约束与现金细目、无not-found闭合，完整接线DESIGN_BLOCKED_B_PROJECTION_CAPABILITY。保留R26已验范围/原件/历史FAIL；RFC V1.51/SPEC V1.52仅管理同步，业务NOT_RUN，账户NOT_ESTABLISHED、生产HOLD。 |
| V1.59 | 2026-12-08 | t_d48add72补R26-MANUAL-GATE-01：D3a直接前驱五原件独立负面扫描、真实latch/first-stop/TOTAL_CAP producer与固定拒因，冻结首检字节/身份并在activation/rotate/dispatch前复核；D6/D7及测试入口/副作用矩阵一致，S3不变机器反证与0942同形无N/E正控并存。1生产＋2测试/零Rust与普通制品pin差量，RFC V1.49/SPEC V1.50管理性同步；planned/NOT_RUN，待新独立Gate t_34c97b47，账户NOT_ESTABLISHED/生产NOT_AUTHORIZED / HOLD。 |
| V1.58 | 2026-12-08 | t_492c3e40人工新轮T2：承接RFC V1.48/SPEC V1.49（T1业务不变），校准D1/D2现树及旧行政HOLD，冻结launcher三接缝解耦、独立共同复核、无资格record/直接B后继；1生产＋2colocated测试、普通制品/pin零改但完整候选身份变化。RR26-13/04/14及严格历史受影响回归/完整native selector/隔离计数已设计，业务NOT_RUN；旧D3–D9明确历史归档，旧FAIL/0942三false/PnL未知保留。待独立Design Gate，账户NOT_ESTABLISHED，不授权生产。 |
| V1.57 | 2026-12-08 | t_c837f5cf仅R26-GATE-01：同步RFC V1.46 / SPEC V1.47，取代不可达E族及旧投影，冻结路径通过后的CONTROL_CHANNEL真实因果、完整流/exit规范化回执、原producer/普通ELF无procfs正控→原资格→新轮三槽与反控。D3门/Q/N/动态OLD/资金保护和7+7/4不扩；0942缺证且非本族拒绝，run4470 REVISE保留，fresh独立Gate与实现/业务planned。 |
| V1.56 | 2026-12-08 | 主控同步RFC V1.45/SPEC V1.46来源版本/SHA与用户知情范围决定；保留V1.55详细算法及0942缺证拒绝，7生产+7测试闭包不变。独立Design Gate尚待签收、Implement行政HOLD，无业务或生产执行。 |
| V1.55 | 2026-12-08 | t_b9d409bf：仅Design承接RFC V1.44 / SPEC V1.45 R26，R26.D1–D9冻结四层路径/最终T与durable写前真实argv、Q/N/有界E及真实collector因果、Python/外层Rust/Current/seed动态直接前驱、原Current正常record解码、同代码A→B→C与RR26-01..12、7生产+7测试最小提案/G3/双制品四selector。0942严格E缺真实child argv及完整退出捕获，保持原失败/账务未知；旧严格分支与历史均保留。本T2仅文档静态，待独立主控Design Gate；Implement t_a2de048d行政HOLD，账户NOT_ESTABLISHED，生产NOT_AUTHORIZED/HOLD。 |
| V1.54 | 2026-12-07 | t_096e8d7e启动接缝局部Design：承接RFC V1.42 R25.3e / SPEC V1.43 R25.2e.5，冻结ST.1..7的validate_live_start纯接口/错误次序、真实argv写前L与controller自身C终检、冻结T/D/boot、5路径最小allowlist/真实身份及G3、ST25-01..08原consumer/隔离执行。容量及旧Current证据保留原范围，不重建Rust/切pin或重开旧账；仅文档静态自查，待主控Design Gate/T3/独立T4，账户NOT_ESTABLISHED、生产NOT_AUTHORIZED/HOLD。 |
| V1.53 | 2026-12-06 | t_f218fd61容量局部Design：配RFC V1.41 / SPEC V1.42 R25.2e.4，冻结CAP.1..6的单订单/单token不变量、同S3双端声明数量门、精确最小源码/测试allowlist、D+1分层及CAP25原消费者/资源负例、隔离命令、双普通release/四selector闭包。原Current已验基线与旧失败保留，不重做N25或改Strict32；T2自查不代主控Design Gate/T3/独立T4或账户/生产PASS，HOLD保持。 |
| V1.52 | 2026-12-04 | t_0661b7ef/run4414续接：按Pascal批准comment4662收敛，旧继续运行义务退役而非补齐producer；配RFC V1.40 / SPEC V1.41冻结S3/F2/A3/Q1、三槽当前资格、精确allowlist/cfg(test)/G3/N25，保留正常本轮claim/原守恒与失败门，当前必需设计open=0待主控Gate。无业务构建/测试/账户/生产通过；新接管NOT_IMPLEMENTED，账户NOT_ESTABLISHED，生产NOT_AUTHORIZED/HOLD。 |
| V1.51 | 2026-12-04 | 历史t_0661b7ef/run4413受限T2：R25.N记录当前机器producer/三冷接缝/原runtime与发送门审计，B-N25-01旧窗到现金腿的权威归属producer未闭合；新schema/exact allowlist/G3增长及cfg(test)集合未冻结，设计阻塞，不派Implement。RFC V1.39/SPEC V1.40仅同步状态/来源；T1政策及历史证据不变，无业务执行/账户/生产通过。 |
| V1.50 | 2026-12-04 | t_72c25545/run4406：R25.D冻结标准direct CTF三腿、CTF-only历史code及原预算、最小叶/测试桥/fixture allowlist和G3、DCT25及新6+原7真实raw回归；4694431原函数级native RED=Ok(None)，设计open=0。RFC V1.37/SPEC V1.38同步；helper/四pin落地保留，生产HOLD。 |
| V1.49 | 2026-12-04 | t_11c5250f/run4396：R25.C独立核部署源码/runtime、七笔calldata及owner H；以完整串行请求/Batch元素/delta语义关闭B-01，冻结唯一最小算法、精确source/tests/8fixtures、G3、cold code读预算/调用闭包、B25矩阵与回退。RFC V1.36/SPEC V1.37同步；R1 BLOCK/RED保留，0open仅设计，候选Rust/独立Validate未执行，T3仍待主控Gate/生产HOLD。 |
| V1.48 | 2026-12-04 | t_11c5250f/run4395：只对齐父RFC V1.35/SPEC V1.36并记7份完整raw可行性审查；唯一等额五腿不是完整调用归属证明，给未知route初始储备的可计算证据反模型并区分经济归属/事件来源强度。B-01=open，BLOCK/待主控裁定，未发布Implement allowlist或成功算法，不称问题修好；原函数级RED复用、生产HOLD/旧裁定不变。 |
| V1.47 | 2026-12-03 | t_025181c7/run4379：只修R25.3/3a/4/7/8的producer→frame/final→原private prove_cash→两冷槽/seed→审计闭包；新增受限child、真实历史锚点/累计限长读取、精确allowlist/G3/反例，RFC V1.34 / SPEC V1.35同步。原path/hash不作付款、原只读限制精确取代，不复制算法/不续U；run4377五文件增量不重做，run4378 BLOCK/旧失败与混合模型例外原样保留。Design待主控Gate，非业务或独立Validate PASS，生产未授权。 |
| V1.46 | 2026-12-03 | R25：依据已独立签收RFC V1.33 / SPEC V1.34，落实原锁内首槽typed只读观察、首读后一次final/v2物化、严格第二读/原seed、整数百分比loss及mode/duration固定时钟全链；列逐文件真实缺口/allowlist/G3、D25-01–10原消费者测试与两新普通ELF身份计划。仅文档和静态验证，待主控Design Gate，不放Implement或production；旧作者/fallback/失败及已验R24证据保留。 |
| V1.44 | 2026-12-01 | 仅 §R23.11（DRAFT / NOT EFFECTIVE）：修正 run 4283 评论 4431 的离线夹具时序；原 POST ACK 后先供同单成交对账响应，原账务应用及首单闭窗证实后才变更盘口并开放续单触点。V1.43 的测试量值、计数、原取证及 V1.40 行为基线均不变。 |
| V1.43 | 2026-12-01 | 仅 §R23.11（DRAFT / NOT EFFECTIVE）：替换 run 4281 揭示的不可达空仓首单签后等号断言；拆为首读前资格负控、合法首单和实际新窗亏损后的续单阈值对照。不改 V1.40 行为基线、RFC/SPEC、既有裁定及 HOLD。 |
| V1.42 | 2026-12-01 | 仅 §R23.11（DRAFT / NOT EFFECTIVE）：补 run 4277 评论 4418 的离线 `first_poll` 原 stderr 旁录、逐单归属及缺证拒绝；不改生产实现、RFC/SPEC 或既有裁定。 |
| V1.41 | 2026-12-01 | 仅 §R23.11（DRAFT / NOT EFFECTIVE）：补 run 4275 剩余的 scratch-only SpotFeed 主报价回环、双 ELF 原入口正反例；不改生产源码、四 pin、旧裁定及 HOLD。 |
| V1.40 | 2026-11-30 | 仅 §R23.11（DRAFT / NOT EFFECTIVE）：闭合 run 4273 的逐槽链腿/transport 计量和原 native 跨 crate/双制品接缝；不改旧裁定及 HOLD。 |
| V1.39 | 2026-11-30 | 仅 §R23.11（DRAFT / NOT EFFECTIVE）：改为计时外独立验证 C 与双源逐槽短尾，明确同哈希读、容量、刷新与失败边界；保持旧裁定及 HOLD。 |
| V1.38 | 2026-11-30 | 仅 §R23.11（DRAFT / NOT EFFECTIVE）：纳入历史锚的桥接等价证据，收口原入口来源、边界及反例；不授权实现、取证或实盘。 |
| V1.37 | 2026-11-30 | 仅 §R23.11（DRAFT / NOT EFFECTIVE）：吸收主控固定块点核，证明 v2 外围不绑定原内层余额，精确界定缺失的历史现金锚绑定；不授权实现、取证或实盘。 |
| V1.36 | 2026-11-30 | 仅 §R23.11（DRAFT / NOT EFFECTIVE）：落实本窗现金等式差分、原入口实达消费者与首个证据缺口；不授权实现、取证或实盘。 |
| V1.35 | 2026-11-30 | 仅修订 §R23.11（DRAFT / NOT EFFECTIVE）：采用本窗操作者历史裁定，明确旧风险与原双读资金两处缺口，点核原预算；不授权实现、取证或实盘。 |
| V1.34 | 2026-11-30 | 仅追加 §R23.11（DRAFT / NOT EFFECTIVE）：限定 1d6a 的旧风险、同读终局/资金、连续锁/CAS 及实际发送门接线，记录 EXACT_BLOCKER；保留历史与 NO-GO/HOLD，不授权实现、取证或实盘。 |
| V1.33 | 2026-11-30 | 仅追加 §R23.10（DRAFT / NOT EFFECTIVE）：对唯一 1d6a 窗一次性人工收尾给出冻结证据、逐项缺口及等风险 NO-GO；交独立设计审查，不改正式合同、实现或生产准入。 |
| V1.32 | 2026-11-29 | R23 窄续接：保留本窗 discovery-only；追加未来逐单私有投影、独立资金/Gas 取证与原件写入时外锚方案及待裁定范围。仅离线 Design，不改原准入、不派实现，实盘 HOLD。 |
| V1.31 | 2026-11-29 | R23：对齐 RFC V1.24 / SPEC V1.25；区分不可变原件、内部 native 校验、可消费投影和逐笔到账。记录锚例 discovery-only、权威缺口、条件性 Python 范围、原双读/最后 CAS 验证与 D23-01–08；不放行实现或实盘，R22 和已发布特例不变。 |
| V1.30 | 2026-11-28 | D22-05 仅授权既有私有 RPC 解码接线及原夹具回归，对活跃 R22 保留真实临时读失败分类；不改准入、预算、保护、其他消费者、G3 或独立验收。 |
| V1.29 | 2026-11-28 | G3 收尾：只明确在原有两条测试路径间无损迁移 A0 审计用例；R22 业务语义、验收矩阵、文件上限、独立验收和实盘 HOLD 不变。 |
| V1.28 | 2026-11-28 | 冻结最终恢复范围：保留原事故与已实测的 C 段单笔独立派彩；其余组合按原规则保护性停机。资金来源、时限、独立验收和实盘 HOLD 不变。 |
| V1.27 | 2026-11-28 | 按 Pascal 确认，D22-05 改为现有原请求 typed HTTP 429、原读失败预算与 lane/在途截止验收。R19 第③项继续暂停，不实施或验收共享额度、冷却或配额排队；原槽、硬停、资金门禁、G3 和上线前实测不变。 |
| V1.26 | 2026-11-28 | Pascal 批准的 D22-01 离线夹具范围补正：`controlled.rs` 仅准该场景 test-only 手续费接缝，硬上限 1200；`r16_cash_drive.rs` 上限由 1450 提至 1600。RFC V1.21 / SPEC V1.22 只更新 Design 互引；原验收和生产 HOLD 不变。 |
| V1.25 | 2026-11-28 | 按 Pascal 确认，仅补原成交逐腿证据的来源与已应用读代绑定、`fills.rs` 私有桥接及 `account.rs` 窄提取；不加 RPC、公共接口或历史读。沿用 D22-01–07、120s/停机与独立门禁；run 4210 的原生 RED 保留，未部署。 |
| V1.24 | 2026-11-28 | D22-01 时序澄清：相对派彩前可信 A0 证精确增量，A 已证到账但不核销，第二槽按原提交与审计闭合且只计一次；不增加跨 A 路由。对齐 SPEC V1.22，RFC V1.21 仅同步互引；D22-02–07、失败分类、G3 和实盘 HOLD 不变。 |
| V1.23 | 2026-11-28 | T2 窄复核 REVISE：Broker 成功提交及审计后才推进 A0；分别验 tx 全集与单 receipt 日志全集；统一两段等式、冲突与暂缺、双时钟、G3 与原生反例。原子兑付补证支持提前到账对照，不足以关闭 D22-01 的真实 C 段新增目标款正例；保持 RFC/SPEC V1.21 不变、实盘 HOLD。 |
| V1.22 | 2026-11-28 | R22 来源合同闭合（PASS 内容；本 run 为 fallback 模型，未签收）：以主控补证（SHA-256 `f0241dbd…`）把 D22-04 定为「持久化完整观测锚 + `(A0,A]`/`(A,C]` 两段有界现金 census + 同一 tx condition/token/Q/P 兑付腿绑定」，给出 header/bloom/`eth_getBlockReceipts` 覆盖、逐腿归属、初始残差/同额外来入金、96 块/32 候选/20s 上界与 fail-closed；兼容面仅 `rpc` +1 方法与 `ChainRead` 保留 hash，私有 anchor/marker 不进入 `venue.rs`/wire；同步 `predict_fun.rs`/`account.rs` allowlist 与 D22 矩阵「既有/新增」。RFC/SPEC 仍 V1.21 不改；未实现、未跑测试、未授权实盘。 |
| V1.21 | 2026-11-28 | R22 窄修订：当前 run 精确差异的原 lane 有界只读、R3/R16 独立及 D22-01–07/严格审计。D22-04 来源证据不足，Design BLOCKED；未改实现、未验收、未授权实盘。 |
| V1.20 | 2026-11-27 | R21：只冻结指定旧窗下单前异常退出的原件/原生因果、旧 C0 与有序声明、原 anchored 双读和多重集、activation/全 guard CAS/单次交接及失败副作用；对齐 RFC/SPEC V1.20 和 D21-01–07，限定 G3/候选身份与独立离线验收。仅改 Design，未实现、未验收、未授权实盘。 |
| V1.19 | 2026-11-26 | R20最小算术Design：仅cumulative逐腿floor候选+原settled逐tx实额/转账精确核对；closed/Final/remaining/expiry/市场不变；实读G3、两路径allowlist、原Scenario的D20-01/02与同源双制品/四pin同步边界。仅追加本Design，RFC/SPEC只读；未实现、未跑业务测试或真实账户、不部署、不恢复旧窗口。 |
| V1.18 | 2026-11-26 | R19仅③Design：原REST唯一transport及安全观测、同进程双部署共享S/H/G/有限多窗与429头到冷却、task-local caller/页批、mark前同步quota与首次poll、原读120s/取消适配；四小生产叶、精确allowlist/G3/LIVE_PATHS和D19-01–08原消费者RED/GREEN/strict reader。RFC/SPEC仅指针/阶段元数据同步，需求语义不改；无代码/业务测试/生产动作，Implement行政HOLD。 |
| V1.17 | 2026-11-26 | R18第①项：原seed全部成功/STARTUP flush后提交同run启动已核清历史，原账户历史解释命中、完整matches新事实/经济/身份保护、无TTL与本runclaim隔离；冻结双默认seam、单生产叶G3迁移、精确source/test/LIVE_PATHS allowlist与D18-01–06原消费者RED/GREEN、计数/回滚边界。仅本Design，无代码/业务实测/生产四pin或旧proof变更。 |
| V1.16 | 2026-11-24 | R17 Light delta：复用BoundOrder.expiration的唯一默认只读seam，固定双时钟OrderWait、原drive/mark/账务接线，G3仅相关小段提取/相邻新测试；封闭tracing→原run-log不改wire，D17-01–06真实native消费者回归。只文档，无源码/业务测试/运行或生产动作。 |
| V1.15 范围补充 | 2026-11-23 | Pascal明确批准主控直接接手及唯一既有Python测试文件的必要迁移；§R16.6.2限定nullable diagnostic历史兼容和差1 atom硬停后未核销持仓断言，总范围27→28；保留全部旧用例/资金安全反例，RFC/SPEC业务契约、独立Validate及生产禁区不变。 |
| V1.15 | 2026-11-23 | R16 Design：对齐RFC/SPEC V1.15，保留R13/R14/R15离线基线；新增封闭order诊断与真实T0→ACK后最终permit测量映射、三minor闭合、同次账户bound证据/全量atoms核销/唯一credit提交、600s双时钟现金等待与原drive续轮/硬stop优先、精确allowlist及实测G3最小子模块/原消费者反例。同版范围修正t_ea1ed5d7：正文/allowlist/G3/矩阵允许两处tests.rs硬停预期、claim_wait typed fixture/现金先到与失配终态、opening历史收益测试按§R16.6.1迁移；27路径、tests.rs≤3596/<3600、全部旧case/安全覆盖不变，不新增业务语义/版本。旧候选和生产selector不变，仅文档，无实现/业务测试/上线或资金动作。 |
| V1.0 | 2026-11-19 | 冻结同core live薄适配、末次await/耐久ACK后原子发送许可、实际原子量投影、单账户Mongo拒绝屏障与人工现金暂停、当前paper隔离、精确allowlist/G3及24项离线验收映射；只交设计 |
| V1.1 | 2026-11-19 | 仅live_events有界拆分：新增types.rs/tests.rs两路径、allowlist由30到32；同步§4/7模块/wire归属、父re-export/import/私有可见性、§9保护/候选身份、§10物理文件G3和§11原8例保全/迁移/受影响Rust回归/真实producer终链；RFC/SPEC仍V1.0、wire仍btc5m-controlled-live.v1，经济/字段/恢复/授权不变；不实现/运行、不解triage/hold |
| V1.3 | 2026-11-22 | R2 窄修复同步：§3.1 Python 与 native 三消费者分别共用 mode-aware 6h/24h 方法；§5.2 实际敞口≥10u 的黏性停止/原 drive 返回及只刷新敞口的必要 waiter wiring，保留在飞/未知/paper 语义；严格官方与历史 token-side 绑定并阻止缓存污染后再作零兑付解释。旧记录及 98/1/1/10/20/allowance100 不变，不新增文档阶段/运行授权。 |
| V1.4 | 2026-11-22 | 公开 run JSON 参数化（Light）：C0/恒等式与 public_config_identity 改为取本 run 配置冻结值（legacy/历史示例 98/1/1/10/20）；事件与 ended 账务读者按该 run 的 budget/loss 校验，元数据读者保留 public==limits 与 target≤order。不改经济、wire、恢复或授权。 |
| V1.5 | 2026-11-22 | R7 Validate 文档校正（MINOR-1/2）：§5.2 C0 改为取本 run 冻结预算（legacy 98，早期 100 仅历史示例）；预算/caps 行号指针更新为 live.rs:746–754、taker.rs:419–436、live_control.rs:386–395；常量/上限指针一并校正为 live_accounting.rs:30（MIN_ORDER）、32（BUDGET_C0）、34（MAX_ORDER）、38（MAX_TOTAL）、40（MAX_LOSS），taker.rs:429–436；不改代码/额度/授权语义 |
| V1.6 | 2026-11-22 | R12 窄修订：§5.1 startup 要求预算逐 atoms 等于启动时观察到的 collateral（budget_usdt 支持≤18 位小数的十进制字符串、按 atoms 精确映射，不截断、不容差；±1 atom 即启动前 CASH_BUDGET_MISMATCH 拒绝）；不改经济、wire、恢复或授权语义 |
| V1.7 | 2026-11-23 | R13 窄修订：确认的正兑付 claim 在官方结果已确认后，按官方结果的 claim_value_atoms 与已兑付份额核对；claim 未确认前不入账为现金 |
| V1.8 | 2026-11-23 | R13b 窄修订：官方结算先到、精确 claim 后到的顺序下，本 run 内允许把该精确 claim 清回 READY；差 1 atom、结果未确认、foreign token 仍停窗 |
| V1.9 | 2026-11-23 | R13c 窄修订：claim 先判定后入账（账户读回只记为已证明待兑付，已确认官方结果逐 atoms 精确相等才入账为现金）；canonical reader 与 Rust 侧对同一合法流给出一致结论（已兑付持仓不进终态 positions、reader 观察 CASH_CONFIRMED 后不再视为停窗） |
| V1.10 | 2026-11-23 | R13d 窄修订：reader 收到 payout `CASH_CONFIRMED` 且该等待由 `CASH_PENDING` 造成时同步解除 `stopped`（其它原因停止仍黏性，并以 producer→reader 双用例覆盖续单与反例）；逐 atoms 预算门等指针改为符号锚定（`seed_predict` 的 `cash_matches_budget_and_claims` 不等即 bail `CASH_BUDGET_MISMATCH`，行号仅辅助）；移除 `live.rs` 未使用的 `cleared_waits`；不改经济、额度或授权语义 |
| V1.11 | 2026-11-23 | R13e 微修：停窗原因首因胜出——reader 的 payout `CASH_PENDING` 仅在 `stop_reason` 为空或已是 `CASH_PENDING` 时写入停窗，`CASH_CONFIRMED` 只撤销由 `CASH_PENDING` 造成的停；补一条 wire 级反例用例（stop DATA_UNAVAILABLE → payout CASH_PENDING → CASH_CONFIRMED → 后续 RESERVE/FINAL_SEND 仍被拦）；不改经济、额度或授权语义 |
| V1.12 | 2026-11-23 | R14 窄修订：`drive` 与 `wait_controlled_stop` 以 `must_end()`（仅停或输出损坏）结束，降级不再结束窗口；`ControlledLiveState` 新增按类别的连续失败计数与 `READ_FAILURE_BUDGET`(120s)，降级期间 `may_add_risk` 为假但继续观察、成功即清零；`resolve_blocked_candidate` 的 `NothingToRead` 归为 Ok、仅 `Expired` 停；`refresh_live_risk` 将 `UnknownMark` 估值缺口降级、事实缺口与 `Conflict` 保持停机；live 子进程 stderr 与非事件行写入本次 run 有界脱敏日志；不改经济、额度、授权、stop reason 词汇或逐 atoms 门 |
| V1.13 | 2026-11-23 | R14b 窄修订（文档对齐 + 守护断言）：R14 行为补注把「行情读」从 `READ_FAILURE_BUDGET` 降级列举中移除，并注明行情/报价读保持既有 drive `failed_ticks` 路径（`MAX_FAILED_TICKS` 达上限只撤挂单、不退出窗口，不使用 `READ_FAILURE_BUDGET`）；C 项用例断言 degraded 窗口的 drive 不提前返回、复位故障后一次 `check_runtime_account` 即恢复（`degraded=false`、`may_add_risk=true`、`stop=None`、`account_read.is_some()`）；补 Read/Execution 两类 `clear_failure` 用例并保持 per-kind 纹互不清；不改经济、额度、授权、stop reason 词汇或生产行为 |
| V1.14 | 2026-11-23 | R15 窄修订（延迟，不改门禁）：`submit_live_candidate` 不再自读账户（原第二次全量读删除），`place_controlled_tracked` 经 `ControlledSendGuard::account_snapshot()` 使用 tick 在输入前取回并已对账的那次读，`check_locked` 仍逐次复验 receipt 完备/身份/generation/attempt 绑定/10s 新鲜度；`read_account_snapshot` 以 `tokio::join!` 并发五腿并在其后按原序校验、持仓链证明用 `join_all` 并发；关闭历史订单按 hash 记忆化净贡献（新历史仍由 `/orders/matches` 每轮发现）；发送路径 join(book, chain_read) 与 join(balances, authorize)，token/签名/ACK/POST 串行。测试：新增记忆化+新未解释历史用例；探针（`send_timing_benchmark`, RTT=170ms, 9 runs）实测 book→final check 3.262s→0.860s、发送窗口 net_calls 46→24、end_to_end 4.636s→2.234s；候选 `candidate-r15-final` sha256 `bcb5a8c0…`（本卡重试轮对并发后的错误优先级做了两处原位补正：`balances?` 回到 `check_preparation` 之前、每持仓 `market_for_token` 留各自 future 内，仍按持仓原序判定） |

2026-11-22 原位修复补注：`apply_snapshot_detailed` 对"已有ACCEPTED且带venue_order_id、closure非FINAL"的在飞订单不再停机（保持attempt pending、会计仍为INCOMPLETE，观察循环继续），无ACK/身份或账本不匹配/签名hash不符/风控触发仍硬停，订单FINAL或超期仍无法证明时仍停并携带既有码；该路径的停机统一走stop_with_detail，只承载已有码，不新增分类、事件或自由文本。

2026-11-22 R2b事实补注：`signed_hash`只用于事件投影口径（`live_events.rs`按hash把事件归属本窗口订单）；账户delta的`open_orders`规则只认`venue_order_id`（`live.rs::only_in_flight_order`：恰好一个已ACK、持有venue_order_id且未闭合的attempt），hash命中不解锁任何挂单；两者不一致时按fail-closed拒绝，不放行。

2026-11-22 数值口径统一（V1.2）：§4.4/§5.2 的当前生效契约统一为 C0=98*S、0.5*S≤w≤1*S、K_m+P_m+w≤1*S、K+P+w≤10*S、B=98*S+R−K、net_pnl=NAV−98*S，启动可用 USDT≥98，配置身份为 98/1/1/10/20 且最小下单门槛 0.5（`live_accounting.rs:30–40`、`live.rs:746–754`、`taker.rs:419–436`、`live_control.rs:386–395`、`btc5m_control.py:307–308,319,1709`）；§4.4 中“单笔恰2 USDT”的历史算术向量按原值保留并加取代说明，不再代表可发送尺寸。仅文档数值对齐，不改代码/经济公式/授权语义。

2026-11-23 R14 行为补注：候选在本窗口没有任何未决订单事实时被拒（例如 ROUND_TOO_LATE 在提交前拒绝），不构成致命事实缺失，只记录 blocked 事件并继续该窗口，只有确有一个在飞订单、其事实到既有 `UNREAD_FACTS_BUDGET` 仍不可见才以 `FACT_INCOMPLETE` 停窗。live 读路径（账户读、执行读）的瞬时失败改用 paper 的连续失败计数加预算语义：期间禁止新增风险但继续观察，成功即自动清零并恢复，只有连续失败超过具名 `READ_FAILURE_BUDGET`（120s，沿用 `UNREAD_FACTS_BUDGET` 的既有常量风格）才以既有 `READ_UNAVAILABLE` / `DATA_UNAVAILABLE` 停机；行情/报价读保持既有 drive 的 `failed_ticks` 路径（`MAX_FAILED_TICKS` 达上限只撤挂单、不退出窗口，不使用 `READ_FAILURE_BUDGET`），run 内行情侧唯一既有的 `ReadUnavailable` 是 guard 的空候选簿拒绝，未改动。`refresh_live_risk` 中缺新鲜 mark 的 `UnknownMark` 属可恢复的估值缺口、按上述降级处理，而现金/gas 等事实缺口与 `Conflict` 保持原有停机语义（`DATA_UNAVAILABLE` / `FACT_CONFLICT`），不因缺 mark 而降级事实缺口。

<a id="r28-t12"></a>
## R28-T12：#6080 D28-07/09 新合成测试与 05/10 只读例外（2026-12-27）

**适用域。** Pascal 同意 #6079 整批提案（原 I4 `t_a7a32284` #6080）。本次独立静审通过、主控核定续接后，仅原 I4 按 [T8](#r28-t8):4364–4371、4391–4407 和 [T9](#r28-t9):4419–4433 恢复下述可分离的 09/07 测试域，另限下述只读工作。仅在这两类工作范围内取代 [T10](#r28-t10):4438、4440 的不重开、仅 BT 止损追加及 QT 不改，[T11](#r28-t11):4455、4467 的测试不改及 05/07/09 HOLD，和 T7:4355、T8:4360、4414 相应禁令。T9 的写入范围与前像以下列清单为准，不恢复旧轮复验执行权；T10/T11 历史、#6077 和各项验收不变。

**同一写者。** 以 :4467 双 main `dfd5f880/2f058a06` 为准，以下为 BOT 当前路径和修前 SHA256，T8 源码旧行号只作定位。仅原开发者可写前两件的相应 Rust 测试及同文件直接必要的私有夹具，必要修复同限；保留旧断言、止损既有字节与共享默认行为。

- BT（09）：`src/bot/runtime/live_control/tests/startup_history/startup_equity/current_takeover.rs`，`8fa1b431832a6e3686a94e7bbe492da216401eecac248d3c4579ea4b2d3dc64f`。
- QT（07、09 同源输入）：`src/service/predict_fun/account/runtime_claims/current_takeover/tests.rs`，`9ba45bfcc06c09d7eba4c8cf911a8fa387b402ad81316cdaa166d11814c551cf`。
- CT **不改**：`src/bot/runtime/live_control/tests.rs`，`aaff4337faad51ac8e02eff217f6307de990ae50bf3033145894169bbbb3a033`。

**隔离与自测。** 按 T9:4429 先核三件均不在已封双目标各自 `.d` 及登记输入中；不符或未证即停相关分支。沿用原无凭据、无外网空根隔离与规范路径，仅用新标签、独立空 target 离线重编测试 `libtest`，只在新件定向自测已证可分离的新增纯合成用例。QT:2399–2405、2594–2615、2632–2636 的旧装配依赖档案，不得照跑或换名重放；不能隔离即停。

- **07**：按 T8 逐案经原 `ReadOnlyRestartReader::observe`，核合法请求前缀、实际响应命中、原始首因、请求止点及已发生与未达效果。同末请求或同外层码不互证。公开映射、进程实收与原生退出另列，`libtest` 不代签，缺证止于已证段，不实跑 bin。
- **09**：先在同来源、同 broker、同读的原路径证明 `preflight_batch` 前有可新装的 `official` 和非空 `fresh`，实见提交、安装成功读、入账一次，重见不重复入账。BT:109–123 预装结果、仅付款或等待早返均不算；不得手填批。不可达即报首个未满足谓词，停依赖组。可达后按 T8 分测单独、同读混合、可相抵者净额相抵与晚撤回；逐案以同读有序证据核首笔提交前拒绝，`commit_r22_official` 入口零调用，安装、授信及锚推进均无新增。不能以末态未变排除先记后撤，不能用零 POST 代首次 poll；缺 `live.rs:1164–1173` 入口次序或同 broker 首次 poll 观测即分项留缺，不加观测点。

**只读。** 05 仅对 T8:4411–4412 两案连续性和正式双域实收、10 仅对 T8:4373–4389 资金对照和真实锁存的入口拒重授、保护读取两证（T14），核既有去敏材料的对应与不足；不新增取证，不以测试桥或组件代整链。T11 在 #6080 下仅静态评估原依赖及副作用可分离性，不导入、不执行、不改 Python；#6088 唯一例外见 [T13](#r28-t13)。

**止点与身份。** 沿用 T9:4431–4433，逐案留测试件身份、完整 selector、实命中、原生退出与证据边界；核实际差量、前后 SHA、`LIVE_PATHS`（QT 在 `btc5m_control.py:107`）及 D3/D4 最终身份与消费者，超界仍记未证，不转签。拒绝及依赖不重试、不换形；缺证或须越界即停该项及依赖，报位置与缺口，仅续独立获准项。T8:4414 全部义务、失败与缺证保留，原独立 Validate `t_c2e512d0` 仍须独立复验；本次不解锁 I4 或独验，不新增独验执行许可。

其余继续冻结：不恢复旧轮、旧名、旧套件或已用许可；除 [T13](#r28-t13) 指定加载点外不改生产源码（含 `cfg(test)` 观测点），不改依赖、配置、pin、登记或绑定，不触档案、普通或正式制品、账户、凭据、网络、服务、DB、交易、模拟或实盘。事故 A UNKNOWN，生产 NOT_AUTHORIZED / HOLD。

<a id="r28-t13"></a>
## R28-T13：#6088 T11 纯比较隔离与原入口提前拒绝（2026-12-27）

**适用域。** Pascal 同意原 I4 `t_a7a32284` #6088。仅本节独立静审通过且主控核准续接后，原开发者才可在 BOT `tools/predictfun/` 调整 `btc5m_control.py`（下称 control）:35–36 的加载时机及直接必要的同文件兼容、`btc5m_launch.py`（launch）原入口必要的提前检查，并作下述隔离自测。仅此取代 [T11](#r28-t11):4455–4457、4464、4467 与 [T12](#r28-t12) 前像 :4602、4606（现 :4603、4607）的对应禁改、必载和静态限制；T12 其它范围不变。本项不改 `local_signer.py`、`btc5m_live_events.py`（events）、比较函数、测试源码或其它文件，不改交易、风控、校验、异常和公开契约。下文源码行号指切入前像。

**一个加载点，两种调用。** `events:23–29,443–447` 显式取名和有 prior 后局部导入都要取 control:755–782 原函数；它只比较输入，签名链来自模块顶层而非函数。普通冷导入 control 不导入 signer；按与同目录 `local_signer:27`、launch:26–31 相同的 `Path(__file__).resolve().parents[2]` 先定 BOT，保留 `BOT.parents[4]` 及 control:54–57,137 三条模块级固定路径、后续路径和 pin，不探测目标、不读文件内容、不取 cwd 或环境兜底。核原解析同目录同根、层级足够、无换源或别名分身；BOT 按路径值等价，不主张 Path 对象同一，不在迟载时覆盖 BOT（见 `tests/test_btc5m_control.py:359`）。

control 在原导入处设私有 `_require_signer()`：沿原顺序真实 `import local_signer`、`from local_signer import BOT, Failure, INHERIT_ENV`，先用局部名完整取得，再一次发布模块全局 `local_signer`、`Failure`、`INHERIT_ENV` 原对象，成功后复用；缺模块、传递依赖或导出原错直抛，不部分发布、不重试。模块 `__getattr__` 仅这三个缺名触发同一加载并返回原对象，未知名直接 `AttributeError`。不复制环境白名单、不替代异常类或代理模块；不承诺冷模块字典或星号导入等价。模块内裸名不走 `__getattr__`，故以下入口主动先加载，不能只改属性访问。

- **control。** 脚本模式在原 :35–36 处、派生路径前即加载；导入后直调 `main:2458` 在 :2460 try 外、`run:2301`（含 unsigned）在 :2304 采时、解析和复制环境前、`run_live:2140` 在 :2144 局部导入及 try/finally 前，均首句确保已加载。`check_environment:581` 在禁项判断及 :590 文件回退前、`child_environment:598` 在遍历前同样处理。对可独立进入的配置、取密、路径和候选实读、监督、写证据（:247、571、605、636、906、677/627、2011/2028/2047），仅在各入口原首个动作前复用该检查；如 `tests/test_btc5m_paper72.py:70,264–286`、`test_btc5m_r16_integrated.py:173–174` 不经 run，不能靠上层必经。只前置**导入**，不前移 :2337 取地址、:2156/2351–2352 环境及来源检查、:2237/2377 取密或其它业务调用。保留 :593–595 API 冲突/来源、:2353–2354 ENV_CONFLICT、:2272–2273 KEYRING_UNAVAILABLE 与 :2431、2462–2468 原捕获范围，导入失败不转成这些结果或 LAUNCH_FAILED。
- **launch。** 不顶层加载。紧随原局部 `import btc5m_control as control` 恢复同一检查：`main:2874` 在 live/guard、解析及 try 前，`_main:2539` 在读配置、扫描、环境、锁和建目录前；`prepare_account:2378`、`_prepare_startup_equity:2200` 在读改配置、建件及两读前；`preflight:252` 在 :254 前，故直调 `launch:398–401` 仍先导入 events、取时和求参，再经原 preflight 先拒，早于 :403 改参、:410 首个业务回调及 :473–490 写入、轮换、取密和派发，不能等 :457。保持 :2879–2886 原分支，:2881 匹配时 `control.local_signer.Failure` 已就绪，绝不在异常匹配中首载或吞掉首错。
- **分支与别名。** 可独立进入的 launch 原局部导入点 :121,147,1066,1571,1593,1796,2022,2078 同位恢复检查，尤其 :1796 在读 Reader 路径前、:2078 在 `read_guard()` 前；不得越过原先的早拒或把 :1571、:2022 提到函数头，:2022 仅 recovery 且 OUTPUT_INVALID，不能污染 :1912–2017 止损读取。:556 自有直接导入不动。检查随原函数体走，覆盖 :2830/2836 派发及保存的函数引用（`tests/test_btc5m_control.py:1278–1288`、`test_btc5m_reusable_restart.py:1586–1609`、`test_btc5m_rr27_input_binding.py:43,133,372`），不靠入口改名或包裹。`local_signer:579` 回引已在自身依赖之后；`btc5m_observer.py:968–995` 只读校验和 control:821 纸面比较不需要签名，冷导入不再因缺 signer 中止，原判定及纸面专用参数不动，非启动许可。

**仅新合成定向回归。** 沿 T11:4461，逐项先证与旧拒绝分离；无网无凭据最小空根、规范层级、只见核过字节的原模块和所需解释器/标准库，禁宿主命令目录、真实数据、字节码落盘及路径替身。先核顶层路径解析、正则、dataclass、ContextVar、默认参数及全传递/原生初始化；分别用新冷进程，记录实际解析路径、摘要、调用命中、首错、可观察效果和原生退出。不注入模块、不改导入器、不摘抄判定、不加测试桥。以下是待验证判据，不是结果：

1. 只导入 events，未知名不带入 control；decision 前显式取名与规范 `import btc5m_control as control` 比 `is`（`tests/test_btc5m_control.py:2420–2423`，不跑其后 Cargo 或旧例）。核 `sys.modules` 同一真实模块、原函数定义来源、重复取名及 control 未知名。另起进程不预取名，由原 `LiveRelations.stage` 触发 :444，核 EVALUATE 后尚无 control、比较时实际命中同一函数。两路全程以被动导入记录和模块表前后对照确认无 `local_signer/eth_account/jeepney` 及子模块加载或尝试，不只看末态。
2. 按 events:172–212,232,269–289,315–343 完整构造同 run/window、连续序号 1/2、非空同候选与市场、完整侧别和深度、同一合法未锁账的 decision。经 :415–456 原校验，接回 EVALUATE 返回的新索引再送 PRE_SUBMIT；一致直比 `None`，返回新索引 seq=2、原候选阶段推进，输入索引仍为 seq=1/EVALUATE。分别从该未变前态仅换合法市场 ID、仅换一侧合法 `limit_price`，先证结构通过且 prior 命中，原直比分别 `CANDIDATE_INPUTS`、`CANDIDATE_SIDE`，stage 均在 :446–447 首拒 `LiveInvalid(OUTPUT_INVALID)`；核整个原索引深快照不变，无新索引提交。不以缺 prior、结构早拒或相同外码代证。
3. 缺依赖另隔离：空根自然不提供 `local_signer`，先证解析不可达且止于导入，才可分别显式取三个名、用无业务输入（如空 argv）触发原入口的首拒段；记录 `ModuleNotFoundError.name == 'local_signer'` 及原调用栈，先于参数拒绝、业务读取、回调、写入或启动，无半绑定和错误改映射。不得进入实际业务；需越过安全止点、无法独立触发或观测的直调、CLI、传递依赖失败、成功加载后对象及异常映射只列静态依据和动态未证，不以缺模块推证缺 `eth_account/jeepney` 或成功路径，不执行签名器。

**候选与止点。** 沿 :4467 双 main，control/launch 修前 SHA256 分别 `64df4b6ecb6771036377c8947314f0656ba875cc56c118708a62b8acd8e70ac7`、`fbe93f016346993d7d5fc2ad4d78e518657229965891813128bde3a43d738cf6`。核实际差量、双 HEAD/gitlink、单件前后及装入字节；control 在 :638–652 基础清单（亦影响 paper），launch 在 :82 `LIVE_PATHS`，连同 :76,78,107 等按 :669–671 取实际 live 并集，不能只查扩展表。依 D3/D4、T8:4412 与 T11:4459 追 launch:1647,2086,2603,2712,2857、control:2157,2187,2212、events:792 的新候选与最终摘要；launch:1107–1128,1962 旧来源和前驱仍核自身。实物、完整 C、Reader/child 两域及旧固定身份断言不据局部回归转签，不调用正式流程补证。

保留 5017/5018 适用的局部自测、#6086/#6087 及 05/07/09/10 缺口、T8:4414 和 T12:4605 原独验义务。无安全等价解、来源不一、分离未证、被拒或须扩权即停该项及依赖，报具体调用点和最小缺口，不换形、不降验；未发布只弃候选。#6077 不变，不重派 5022，不恢复旧轮、套件、档案、历史输入或任何已用许可；:4607 其余冻结不变。本节不解锁 I4 或原独验。事故 A UNKNOWN，工程 INCOMPLETE_NOT_FOR_RELEASE，生产 NOT_AUTHORIZED / HOLD。

<a id="r28-t14"></a>
## R28-T14：#6101 四项验收的来源、消费者与止点（2026-12-27）

按 RFC R28.4、SPEC R28.4–5。沿用 T8:4362 缩写，L = `P/btc5m_launch.py`，E = `P/btc5m_startup_equity.py`，以下源码行指 :4467 双 main 加 5025 control/launch、5027 QT 的工作树，亦为 :4389 的 L 定位。:124 的恒拒仅指 #5817 时点，不作当前判定。T13 原静审 5024 不覆盖 T14；5026 `data/reports/2026-12-27-btc5m-r28-evidence-plan/report.md` 是此前方案，不是实测。#6092 的 5025 仅 T13 开发自测，#6098/#6099 的 5027 仅普查开发自测。以下均为验收判据，不是执行许可。

**共用前提。** 各案先对最终候选、装入字节、原输入及依赖、隔离和时效；专项按 D1–4 核真实来源、批准与同一尝试，普通及组件只核自身适用来源，不互代（见 T15）。版本、户、部署、路由、窗、代及各槽证据按各自适用域匹配。`A/manual_restart_1d6a/current_takeover.rs:511–658,1505–1542` 的原件与绑定、`A/runtime_claims/current_takeover.rs:279–298 verified_sources` 的重开及 `A/startup_history.rs:287–308,888–911` 的热读承接不可手填。缺材料不判灭失，不重开第 51 笔核销，A UNKNOWN 不填零。独立可测项只签实达性质；事故来源、正式入口或后续效果缺一即列首个未证谓词及受阻段，不拼案。原独立证据只在上述条件仍适用时复用，不以作者自测代独验。

### D28-10：锁存同源，入口和保护读取分别必验

替代修前 T8:4389、T10:4446–4450、T12:4603 中把「真实锁存至整链拒重授」理解为一次启动必达 `LOSS_LATCH` 首拒的要求。保留入口拒重授的实际效果和保护函数的明确拒因，两者都要有，不改 `Refused`、公开码或次序。T8:4373–4387 三对 W 与 W−1 仍逐对实达；孤立 `check_live_entry`、中断组或缺签名依赖早拒不能证明从原发送入口到同编号首 poll 的差异，缺合法前态就停在该对。

1. **产出与对接。** 依 :4389、:4442 同一合规基数和真实记账路径，取 `B/live_control.rs:1724–1746 refresh_live_risk` 完整投影；R−1 未锁，R 与 R+1 各自首次 `loss_trigger=net_pnl`、锁存、停新增。核 `B/live_events.rs` 的 `prepare_lifecycle` 原生 loss_latch、stop 各一次，价格恢复后同 broker 首值、锁与禁新增不变、不重发。每个锁案两端必须追溯到该案同一次触发，匹配原帧字节、序时、对应账、最终账及退出（如有）、候选及公配摘要、旧激活原字节与摘要、直接 guard、账户/部署/资产、run/窗/授权和来源摘要；前驱与拟开新窗分别核，不要求彼此同号。仅可按 :4446 无损去传输前缀，在原有效条件内对同源只读副本重放，逐端能复核未换件、未改时序与入参差异；不得改名、补 final、移窗续期或从投影造帧。旧脱敏摘要不足回连时不推定可重放。
2. **原支持入口。** 同一路由先证完整未锁前驱能通过目标门并进入下一步，再只变真实损失及其必然投影。普通 `/3` 的 N 对照应实过 `L:2662,2679,2683–2697,2709`；锁案明报 `old_loss_latched=true` 在 `E:474–476 → L:1611–1617` 先拒 `RESTART_OCCUPANCY_UNKNOWN`，只证声明，不能改成假清白来通关。若能合法抵达 :2679，按 :1447–1462 `_qualify_predecessor → _stopped_window` 验实际早拒。另一个**条件对照**是原本就适用普通非专项自动准备的前驱（`E:300–307` LEGACY、`L:151–152,2555–2595,2635–2659,2715–2735`，无 restart、非特例 run），原入口直读 `_stopped_window`；必须独立证明该路由和前驱确受支持，未锁实得 HEALTHY。不得删专项字段、降版或给 232827 后继改道；该对照不证明 `/3` 或事故资格。
   路由举例不增验收项，不跨路配对。按实达处核唯一来源、原声明与预算锚、完整事件与账、退出及 final（`L:1161–1257,1329–1335`，`P/btc5m_live_events.py:430–431` 锁不可回退）。排除无 final、破损、错户、过期、别门恒拒等干扰；完整锁账在 L:605–608 先归 REFUSE，核 :1335–1345 的例外，仍 REFUSE 在 :1392–1393 拒 `HISTORY_REQUIRES_TAKEOVER`，其它非 N/E 按实际分支记，不倒填 :2024。E 类要求空事件，旧 `/2` 另限身份，均不替代。核 :2891–2901 公开原因与原生退出（上述 Refused 为 `REFUSED_NO_RETRY`、退出 1）。若无同一路由正反控实读与第 3 项同源材料，入口关联仍未证。
3. **保护读取。** 独立对原 `_read_predecessor_protection` 五件实读（`L:1919–2026`），核唯一前驱、metadata、activation、逐帧及 ended 一致性；与入口共享完整来源时须同一 final、末账及退出，原样核对 :2015–2018，不拆去 final。仅重放前驱事实，不重用启动许可；按原函数要求核 guard、旧激活和 safety 对应字段，分清外部复核与函数实际读取，不假称已过 `validate_safety`。同源已锁案在 :2023–2024 明确拒 `LOSS_LATCH`，早于冲突与恢复。未锁对照须过此门；对齐原始 loss_latch、账和自然产生的退出，单独退出码不够，不由短路推称各条件均命中。沿 :4446–4448 另辨 `recovery=None` 无 final 组件：仅按不完整分支，排除退出字段代锁；未锁返回五件快照，单改序号在 :1993–1999、2079–2080 拒 `RESTART_OCCUPANCY_UNKNOWN`，仅移走事件流的无 final 副本不再锁。变异副本只作反控；无 final 组件、零帧或合成锁标记不作 N 对照，不证后续恢复或入口已读。
4. **错代与效果。** `E:34,443–446` 事故必须固定 232827；新窗冒名先失事故资格，保留旧名换事件则在相应身份检查（`L:1967–1972,1995–1999`）不符。各对合法前缀另验，不能抵第 2、3 项；事故真路径仍经 :2707、:1825。对核销、确认、换窗、换 K0 分别核锁未清、B 未增、未重授、未进新 seed；入口首检拒无新 Reader、attempt、发布、CAS、派发或发单，原 guard 和 activation 不变。未到的动作不报执行；晚拒按 SPEC R28.4 保留已写、可能在途、预占、审计及尾查。无同源两证或不可区分首因，整项未证。

### D28-05：两案各核行为及正式离线双域

按 :96–130、:4411–4412，空与划转各自跑通原链才证行为，不要求全程同 PID；首读后 21 两部分、另次 22、唯一 FINAL、verify 顺序不变，三槽核共同输入、稳定事实和各自新鲜读。已反映划转不重记，基线和读值为 K0，夹具 B 独立且较小，不改预算规则。正式证据须将每案对到同一最终候选：`P/btc5m_control.py:132,667–702` 的 C 含双 HEAD、主件和完整 files（含 QT），与 INTENT 原字节和实际 Reader 分别对 20；`src/bin/btc5m_reconcile.rs:751–763` 两读各对实际输入、映像与回执。最终域以同 C 和含唯一 FINAL 的完整公配重算摘要；对 `L:2811–2844` 的 CAS 恰一、查空、唯一派发与同锁交接，`P/btc5m_control.py:2195–2286` 的身份复核、ARMED 读回、实际启动，`src/config/controlled_live.rs:513–552` 正式 child 的 `/proc/self/exe` 实际映像、加载公配与 activation/context，直至 `B/live.rs:723–891` 同 broker seed 安装。不能以参数、pin、桥或测试件代实收；QT 即使仅改测试也改变文件身份，旧身份不转签。

单换来源、槽、金额 1 atom、身份、锁或 CAS 读回，按 SPEC:94–101,115 核最早拒绝及既成效果：查空未证不派发，锁断不进 seed，seed 失败不装账或发单。两案行为连续性与正式双域分别列缺，未证不得移至实盘补验。

### D28-07：普查子段不是首读

- **可分段。** QT:3305–3443 一个测试内六案，`cash_census_inner(..., true)` 用相邻 0x122→0x123，逐阶段对参数、返回、发起与完成。transfer 与 delta 均应普查成功、非 short、实见 7 atoms；failed、reorg 在整块分别拒 `RECEIPT_STATUS`、`RECEIPT_IDENTITY` 不取单笔，receipt 单笔空拒 `RECEIPT_LOGS`，route_conflict 两路不合拒 `RECEIPT_READ_DISAGREEMENT`。仅证该层，不证 HTTP、事故来源、余额归属或上层退出。
- **原入口。** 保留 SPEC:107,117 和 :4393–4407 全表、T12 原 observe。沿 Q:1541–1548、842–884，首读 `first_changes=None`，余额未变可直接空返；变动取右端块号 checked 减 96，核左端时序及旧余额后才进普查，后槽按已定位行复开区间。不得把相邻锚塞给首槽。delta 须实际过整块、单笔及归属，Q:925–942 对 7 与增 8 首拒 `R28_CHANGE_RESIDUAL`，不进外层末锚；更早拒只认其止点。逐案取合法请求前缀、实际响应、首因、未达与无部分成功效果；须见共用首读成功只待确认，再接 08、05。另对 reconcile 原公开映射、进程实收与原生退出，不能以相同外码或 libtest 代签。缺事故绑定、逐案命中或正式退出仍未证。

### D28-09：先有可提交批，再判断首笔前拒绝

1. **前态与条件轨迹。** :4368–4371、T12 的合法同源事故 seed、同 broker/lane、可信现金锚、本窗真实成交与完整归属先成立。独测付款、等待或结算等式不证可达。仅一种待证路径：唯一已闭合正持仓、无预占及既装结果，原生官方确认；W 已付、链零、REST 迟报仍有仓，核唯一 owner、区间款及扣回后残差，建等待不装结果；Z 在预算内经真实探测或官方读，原 owner、代与目标不变，REST 与链双零，同笔早付足额、新段不重付，重核旧块、端点及 bound claim。对 Q:1652–1718,1803–1856、`B/live/order_wait.rs:644–682`、`B/live/claims.rs:222–265`；无冻结 owner、等待早返或预装均不算。QT 原付款同时撤 REST 行、BT:109–123 预装，不能据此报 W→Z 已通。
2. **同读正控。** 对 `B/live.rs:1123–1228`、`B/live_accounting.rs:989–1097` 的市场、attempt、代、量价及款与前像；:1164 前须既有可新装 official 又有非空 fresh，:1170 末检后 :1172 实进 `commit_r22_official` 并新增结果、:1173 安装、:1178–1186 转正或授信一次，重见幂等。刷出后按 `B/live_control.rs:1638–1684` 逐项验锚推进条件与 :1228 实效，区分已安装后失效。非空正控未证即停依赖组。
3. **负控。** SPEC:119 每项单变后保持合法款叠加，同读混合及可相抵者另对净零逐腿。只见输入共存不算同读；早撤核读门，晚撤选同一非空批预检、准备后至 :1170 前，不用 W 建等待替代。实证首笔入口零次、零新增安装/转正/信用/推锚，逐键保留旧账与结果、废许可、停新增转人工；同 broker 对撤回与首次 poll 次序，零新增预占、签名、首次 poll 和 POST，已在途按原规则尾查。不由末态相等推无调用，不借别的 sender；无入口、锚或首次 poll 有序观测即留缺，不加探针。

**交付边界。** T8:4414 全回归、旧失败与缺证不变；T12/T13 只在原边界内有效，不恢复 #6080/#6088/#6094 或任何旧轮。#6077 无累计工时要求。#6101 仅文档与独立静审，不解锁 I4、最终独立 Validate 或任何取证、构建、绑定与运行。工程 INCOMPLETE_NOT_FOR_RELEASE；账户 NOT_ESTABLISHED；实际合规接入、API 交易权限及另次上线启动授权分判，生产 NOT_AUTHORIZED / HOLD。

<a id="r28-t15"></a>
## R28-T15：#6131 不重演事故，但须证明接管依据（2026-12-27）

按 RFC R28.4、SPEC R28.1–5。下表 R/S/D 行号为 Run 5029 三前像，D2 位号指来源而非 D28 用例。源码沿 T8:4362、T14 的缩写和 :4467 双 main 工作树，含 5025、5027、5031、5035 的局部自测差量；M = `A/manual_restart_1d6a/current_takeover.rs`，V = `A/runtime_claims/current_takeover.rs`，Hst = `A/startup_history.rs`。只修验收归属，不把代码检查说成独验。**净移出零**：旧全史原已排除，其余或决定可信前态，或本就是新窗行为。

### 禁读冻结档案时的止点

1. **先缺准入依据。** 未有适用于同一候选、原批与条件的独验交付，禁读下不能新核 D2:47–53，不能签出可信 20。PY:81–127 的合成清单、贡献和摘要不证明旧双读实际消费；连 PY:889–900 的桥也先取归档。此为证据止点，不是已执行的退出码。
2. **即便前置齐备仍须读。** L:2887,2551,2563–2566,2608–2664 保留 signer、重放/查重、身份、锁内 guard 与旧激活；L:1595–1655、E:434–477 核 S4、08/20，缺所列文件在 L:1641–1642 拒 `RESTART_APPROVAL_DRIFT`。先假定这些均合法。L:2674 → :1776–1797 在独立交付前查同事故复投与跨日标识，匹配到的旧 context（含可见的 03）已需读取，打开报 OSError 按 :1679–1699 拒 `RESTART_APPROVAL_DRIFT`。不可见未匹配不等于读错。即使查重过，L:2707 → :1800–1829 → :1919–1963 必须唯一定位旧目录并读 01–05；零目录、多目录或这里缺件读错按 :2079–2080 拒 `RESTART_OCCUPANCY_UNKNOWN`。再核保护、06/07、08/20 和整批绑定（:1991–2073）；01–07 有固定摘要，重造同形不够。首检拒则无 :2239–2246 首读配置与调用，更无新机器 attempt、发布、CAS、派发或 seed。L:2891–2901 的上述 Refused 对应 `REFUSED_NO_RETRY`、退出 1；不预断现场最先命中哪项。
3. **跳过启动器也不能取代来源。** V:107–158,279–298 冷槽先在原 reports 根重开 I 与 S 的联合来源，M:511–658,721–782 核 232827、87、生产者、公配与绑定，重导声明、未决、贡献、核账和旧实测锚，再验路线；测试父目录切换在后。缺件止于原源，不得推断 Q:1509–1554 的账户结果（正式 Reader 可能已作外层链头读取）。Hst:287–308,412–443,888–938 与 Q:1533 要求同 scope、输入、FINAL、首读覆盖与变化、已提交 proof 及腿，热读不是第二个冷入口。V:162–199 另开本轮 attempt、确认、许可与首读，不能用旧批替代。

### 原句 → 最短验收链和区分反例

以下是原矩阵的依赖顺序，非新增执行许可。每次仅变一因及必然投影，保留其它合法前置。可比较的当前余额、空仓、空挂单即使相同，也要能区分下列旧事实；互斥输入不能硬拼成同一合法前态。首个依赖未证即停该段，T8、T14 的完整反例及实收要求不减。

| 修前原句 / D28 | 分类、消费与最小剩余证据 | 同投影反例或缺证止点 |
|---|---|---|
| R:28「无需还原旧现金全史」S:41「无需重建旧逐单事件链」S:59「无需重复确认」 | 原已免。D2:61–65、M:245–261,746–782 用实测锚和可比变化核差，不从旧腿滚算 K0。无需重造事故输出、补旧费底稿、再核销或再次释放。 | 82 不证停机终值；同额仍可能有 A 迟付或抵销腿。可比冲突、实际占用和当期是否已反映仍须核。#51 原处置不变，A UNKNOWN，未知不补零。 |
| S:111「独验一次核原件至实际消费」01 | 保留、缺证。按 D2 从 09–13 两读及批准、14–15 独立留存与程序、16–19 轮换派发核至 01–07 实收，绑定四键批、全序 H、Q1 与 D/A 到 20。L:1852–1916、M:511–586 只核其中清单等绑定，不重开 09–19。 | 同余额换次读、程序或派发就不能证明同批被用；同 token 已领与未领影响退休和重复授信。换贡献、换序或删清单行拒。不能由清单格式反签来源，容量边界仍验 D4:123。 |
| S:114「当轮专项取证批准及同形原件」04 | 保留、缺证。按上述首检核独立批准、五键及 guard、退出与进程已退、87 许可和被拒 88 同一性、唯一 A；只准取证。 | 同户同余额换 18 代 08、换窗复投、多一未决或原锁存均拒。L:2665–2666 对合法 S3 但前驱 232827 拒 `RESTART_APPROVAL_REQUIRED`；E:444 不接受换名前驱。 |
| S:112–113「全页相容旧腿再现」「已反映的停机期划转」02/03 | 保留、缺事故首读实证。Hst:888 起、Q:1509–1554：H+A 原序、T 空，H/A 零详情但全页核腿费、A 严格过界、同块现金/Gas、适用 allowance、挂单、持仓库存、退休、未决、在途与适用回执。无变化与已反映划转各到待确认；仅定义不直供的资金分项及不可穷尽尾险按 S:73 留未知。 | 空列表不排除隐藏仓；单变 A 到期等号、旧腿新增、待撤、冻结、费用差或已计入款再加，首次可知即拒，不等确认。 |
| S:117「原 observe 逐案核请求前缀」07 | 保留、缺原入口实证。与 02/03 共用首读，按 T14 核原 observe 与正式公开退出。Q:842–884,925–942 首槽变化用右减 96 与旧余额、时间约束；实增 7 对收据 7 只列一次，增 8 在归属后拒余差，不达 :1548。 | 同余额未必同来源，Q:845 可早返；单变缺页、403 或漏核占用均不得签成功。QT:3305–3443 普查、:3446–3568 无绑定归属仅组件，不是原首读、进程退出或记账。 |
| S:118「一次确认两部分」08 | 保留、缺同次控制证据。L:2284–2294，21 本人已知操作与有限承接、另次 22，缺一不得 FINAL；V:184–199、`B/live_control.rs:1977–2034,1138–1184` 核同件、同代、管道、期限及短锁。 | 同读换确认、预签、撤回、失联或到期等号，逐门证 D4:127。先撤不新增安装、预占、签名、许可或首次 poll；已入 poll 只留该次及 UNKNOWN、预占和尾查，晚拒不倒报零写。 |
| S:115「两次 native 读、连续独占交接、同 broker seed」05 | 保留、缺两案正式双域。各按 :4411–4412、T14 从同一 C、INTENT、实际 Reader 首读接 08，唯一 FINAL 后完整公配、verify、发布、CAS 恰一查空、一次派发、原锁交接、ARMED、正式 child 实收至同 broker 安装。K0 三槽实测相等、0 < B < K0，划转不重加。 | L:2330–2351,2811–2844、control:2250–2286、controlled_live.rs:513–552、live.rs:856–891。单换候选文件、同 C 换 FINAL、差 1 atom、断锁或查空未知，按所到门停。桥不能证正式映像。 |
| S:119「同读可新增 official 且 fresh 非空」09 | 保留、缺事故 seed 及非空正控。接 05，T14 的 W 等待 → Z 同 owner 双零仅条件轨迹。`B/live/claims.rs:222–292`、`B/live.rs:1123–1228` 须实有事故 gate、同读可新增且有未记款，末检后首笔提交、安装、记一次、重见幂等，另核刷出后锚。 | 同额款已记与未记、合法款混迟到旧款或净零异向腿不同。单独、混合、相抵、早撤及非空批 :1170 前晚撤均按 T14 证 :1172 零入口及以后零新增。BT:1406–1416,1510–1555 普通五案无专项批准，正例分次装结果；无 :1161–1173 专项次序证据。 |
| S:120「同次真实锁存的入口及保护读取」10 | 保留、缺合法同源两证及三对适用实证。按 T8:4377–4389、T14，E:344–351 以 K0 算 2000 bps 向下至微 USDT；R−1、R、R+1，等号即锁。`B/live_control.rs:1743–1746` 首锁原账及事件，一端同路未锁过、锁案实读最早拒重授，另一端 L:2015–2024 同源保护拒 LOSS_LATCH。 | 同余额但曾触线，回升、换窗/K0、核销、确认均不解锁、不增 B、不重授、不进新 seed。E:474–476 声明早拒不够。`B/taker.rs:223–230,465–478` 三对足额实到隔离签发、短侧首拒不足；CT:3181 起仅局部，B=W−1 且总限≥W 不合 E:333，缺合法前态不转签。 |
| S:116「无专项材料的原 E→N2→N3」06 | 保留原回归，非本案代路。L:1187–1207,1329–1345,1447–1462,2679–2710 核各自直接前驱、严格发送前退出 E 或健康 N、普通保护；按 :126,4414 验原两组连续后继、三槽严格覆盖及早晚拒。 | 同余额但非空发送前缀不可当 E，不完整无 final 不作健康 N。漏详情、缺终态或错用 1d6a 仍拒。独立普通证据不能从组件自测推出，也不能靠换前驱绕专项。 |

**另决边界。** 维持禁读即保持专项未证；如仍要求在完全不读事故原件下通过，须另决是否重新审定直接资格及受信来源政策，连同查重、保护、冷槽、热读依赖一并评估。不是验收删项能解决的问题，本版不选替代、不扩读、不恢复旧许可。仅交主控复核后独审；T8:4414 原全回归、旧失败与未证、最终独立 Validate `t_c2e512d0`、合规与 API 交易权限、另次生产授权不变，不能实盘补验。工程 INCOMPLETE_NOT_FOR_RELEASE，账户 NOT_ESTABLISHED，生产 NOT_AUTHORIZED / HOLD。
