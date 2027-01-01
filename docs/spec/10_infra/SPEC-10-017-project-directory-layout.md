# SPEC-10-017: 项目目录收敛与无损迁移

## 元数据

| 项 | 值 |
|---|---|
| 状态 / 版本号 | 草稿 V0.2，Full 本次 P0 仅迁档限定修订，待复核 |
| 作者 / 目标模块 | YQuant Principal / 10_infra |
| 创建日期 / 最后更新 | 2027-01-01 / 2027-01-01 |
| 来源 RFC | [RFC-10-017 V0.2](../../rfc/10_infra/RFC-10-017-project-directory-layout.md) §2–4，含 §3.2 一次性例外；SHA-256 `711fee46be4ccf392ea7f509f475ac34aa609ae926bdfd0abb14821379be8d31` |
| 关联设计 | [DESIGN-10-017 V0.2](../../design/10_infra/DESIGN-10-017-project-directory-layout.md) §2、§3、§7；修订依据 `t_bcb9d9ea`（Pascal 补充确认） |

## 1. 范围与判定单位

只处理本仓 P0 → P1 → P2 → P3。每批独立实施与验收；P2a、P2b 都通过才算 P2 通过。仅本次 P0 在旧清单自始确证不存在、历史处理状态保持未知且 §2、§4.1 均满足时可离线迁档，不放行消费，不改变其他批次。日期型归档以原主题为先，新归档主题的 `2027-01-01` 是本次目录决策日，不改原业务日期和证据时间。

`t_3a427949` 附件 #23 只在隔离环境验过，未落入项目工作树。原 T4 `t_b8497e1f` #6213–#6215 的证据保留；2422 只是一次形状匹配数，不是处理数或阈值。本修订不是执行授权、切换记录或验收通过。

## 2. 共用无损契约

1. **先保全**。按批固定来源、目标、实际读写者及 Git 跟踪集合。主控在仓外私有保管可恢复原件与核对清单；切前排除并发写入、旧 Watcher/缓存入口与 `scripts/auto_push.sh` 自动收录窗口，复核源、私本、目标。发现漂移、权限不足、未知项、链接越界、重名异物或无法证明静止即停，不能边写边搬。变更后的来源须重新保全核同，不按旧计数截断。
2. **一一核对**。私有清单逐项记录原相对定位、类型、目标或私存定位，普通文件另记字节数和 SHA-256；包括隐藏文件、空目录，保留时间戳及不弱于原件的访问保护。核集合双向差集、逐文件摘要与可读性，不能只比总数。相同来源、目标、字节和归属的重入只核验，不覆盖、不去重合并；中断后先对账，缺件或两边分叉不自动选新。锁身份另按 §4.4，不能靠复制恢复。
3. **再切换**。读写入口、数据和必要引用作为同一批核验；目标读回、回退来源均可靠后才撤旧址。禁止长期双写、旧根回落、留空壳或永久链接。退跟踪、版本迁位须核对索引而非只看工作树删除；仅由后续具备明确权限的执行方办理，缺权限不报完成。不以提交、推送、改历史、放宽忽略规则或恢复全仓代替迁移。
4. **证据边界**。原始数据、逐件清单、敏感名称及私存路径限私有保管；对外只给脱敏统计、差异类别和非敏感证据引用。保留原保留期与访问限制，不因迁位自动清理；保全副本在主控另行决定前不销毁。无新增业务字段、库表、索引、服务或定时任务。

## 3. 必要文件范围

下表界定各批直接修改面和只核不改面，不是整目录授权。文件前缀 `D` = `skills/data/data-pipeline`，`U` = `scripts/unified_data`，`T` = `skills/data/unified_data/tests`。花括号仅展开列出的名称。本次仅修订契约，不扩大修改面，不为路径变更重写无关业务或旧验收。

| 批次 | 迁移对象以外的必要修改面 | 直接测试与只读核对 |
|---|---|---|
| P0 | `D/scripts/` 下 `run_{image,trade_image,unified_image,message,unified_message}_pipeline.py`、`batch3_run.py`、`extractors/{minimax_image_extractor,message_portfolio_extractor}.py`、`smart_money_watcher.py`、`{load_pending_confirmed,audit_pending_unmigrated,check_pending_pipeline_runs,refresh_smart_money_portfolio}.py` 的根定位和引用；需要共用时仅限同目录 `smart_money_paths.py` | `D/tests/test_{run_unified_image_pipeline,run_unified_message_pipeline,smart_money_watcher,asset_identity_review}.py`、`D/scripts/test_load_pending_confirmed.py`，缺口可补 `D/tests/test_smart_money_paths.py`。核 `D/scripts/transformers/asset_identity_review.py`、`batch_report.py`、`image_batch_state.py` 的路径透传；无根依赖的 `run_trade_message_pipeline.py`、历史 `_repair_*`/`_verify_snapshot.py` 不重写、不运行 |
| P0 操作入口 | `D/SKILL.md`、`D/references/{image-pipeline-workflow,agent-overengineering-anti-patterns,image-pipeline-multi-batch-2026-06-27,image-failure-postmortem}.md` 仅现用说明和示例；历史原话标明适用期 | 核启动脚本和直接示例，不启停 Watcher。`.gitignore` 保留第 76、81 行保护；仅为隔离 Watcher 写出的私密路径，若未忽略，只补 `/.smart_money_processed.txt` 精确排除，不动其他规则 |
| P1 | §4.2 的私存、证据及一次性索引；`docs/{rfc,spec,design}/` 中 03_data 的 03-018、06_strategy 的 06-002、07_trading 的 07-001/002 三层，另 06-001 仅 RFC、Design；只纠正仍需取件的链接目标 | 核原 14 份文档，不改历史叙述、命令、结论、模板、项目规则或看板。`skills/data/unified_data/tasks/` 是代码，不属旧档 |
| P2a | `scripts/upgrade/upgrade_hermes_agent.py` 仅帮助与示例；`tests/infra/hermes_10_016/test_candidate_identity.py` 的 `PATCH_DIR`、`tests/scripts/test_upgrade_hermes_agent_v2.py` 的真实清单定位与直接断言 | 核 `tests/infra/hermes_10_016/` 消费链及 RFC §3 引用的 10-006/016，旧 Design 的 R 依该修订解释，不改历史候选、证据和安装逻辑 |
| P2b | `U/sector_ranking_rollout/{common,gate1_smoke,gate2_ddl,gate3_backfill,gate4_activate,prod_repository}.py`、`U/quote_metadata_governance/{common,govern_quote_metadata}.py` 中的读写定位、范围及帮助 | `T/test_sector_ranking_rollout_{common,gate1,gate2,gate3,gate4}.py`、`T/test_quote_metadata_governance.py`；只改受影响路径断言和直接回归，不改业务判定 |
| P3 | 实现只改 `U/ud_lock.py`；直接回归 `U/tests/test_ud_lock.py`，旧第 46–49 行默认路径断言换为精确新路径，不接受新旧任选 | 核 §4.4 的现有调用者、`U/tests/test_audit_{rollout,smoke}.py`、`T/test_sector_ranking_rollout_common.py`、`D/scripts/btc5m_history/tests/test_cli.py`；不改调用者或交易模块 |

## 4. 路径、持久化与兼容契约

### 4.1 P0：原件与消费者

- 主控交接：2027-01-01 11:12 +08:00 已完成私有备份并独立逐字节哈希核同。`skills/data/source/smart-money/` 基线 **6751 文件、271 子目录、1102393138 字节**，原跟踪 **25 项**。T1 只核元数据，未读取备份。切前须与该批清单复比；只有该精确集合允许退跟踪。新根 `data/source/smart-money/` 零跟踪，旧根及空的 `skills/data/source/` 不再创建；不从 Git 历史清除或重新加入原件。
- 默认从本项目根解析，不依赖 cwd；核分段拼接、绝对常量和 `parents[]` 层级，尤其 `batch3_run.py:9,34` 的起点是目录而不是文件。合法 `source_root`、`--source-root`、`--repo` 和显式输出目录仍隔离有效。旧项目根下的精确前缀只按相对后缀映射新址，不能用全局字符串替换；歧义、越界或映射缺件显错，不重建旧根。
- 保留 `image/`、`message/`、`review_pending/` 与历史散件布局。会话以接收日归档，统一入口按 `folder_date` 落盘，跨夜允许不同；隔离验证中历史扫描用文件所在日期，原消息入口的 `date_str`/缺省规则不变。图片不恢复 `--date`；业务日取原内容及既有消息日期规则，不从迁移日期或目录反推。归档不等于处理或确认。
- 保留手动定向入口，图、消息和 `--csv` 精确取件不以处理清单为前提。仅在合成隔离中验证参数及路径、`--date` 按日取 pending、跨日比对、审计和 Excel 回溯。新 pending 的 `source/excel/csv`、同名 JSON、返回 `apply_command` 和批次提示指向有效新件；已存旧引用按前缀回查，不改原 JSON、外部记录或执行历史命令。

**仅迁档条件（全须满足）。** 旧处理清单指项目根 `.smart_money_processed.txt`，与 §2 必需的私有逐件核对清单不同。

1. 迁前、迁后分别留存缺失核验结果；从本次首检起始终能确证旧处理清单不存在。历史处理状态未知且保持未知，不创建空清单、空键或占位键，不全标、不从文件、数量、Excel、pending 等产物反推已处理、已确认、未处理或可重放。§2 禁止的未知实物、缺件和未明写入不在例外内。
2. 旧 Watcher 已退出，未落盘结果、待发投递、在途和并发写入均排除。定时任务不改，安全窗口覆盖核对、切换、验收和回退。清单起初存在、出现或变化、异常、不可读或无法证实缺失，在途或新写不清，排他或自动收录不可控，任一即停；保全现场，不删除清单或改按有键流程继续。
3. 真实 Watcher（常驻、`--once`、`--scan-all`）、自动监听、批量扫描及历史批量处理均不得启用；手动定向入口只保留、不执行。迁前、切后和回退均不重新识别、不确认、不补跑、不写数据库，零业务写。逐件核同只核实物，不向处理链投递。

**Watcher 兼容性只用合成隔离验证。** 有效旧清单下，两个根常量、建目录、监听和两种扫描均指向同一新根，旧绝对路径键与对应新键等价。缺失不能当作空集合开始处理；三类入口均须在监听或扫描前显错退出。有效合成键的通过结果不能证明真实历史归属，也不能用来准启。

### 4.2 P1：退役而非复制任务管理

- `data/tasks/` 的 active 13、done 17，共 30 主题，含模板共 668 文件，**全部**先私有保全并可逐件恢复。仅仍需引用的旧裁定和证据按主题进入 `data/reports/YYYY-MM-DD-short-topic/evidence/`。禁止整树翻版、逐卡交接镜像、同步状态或发布全量看板 JSON；敏感原件只留私存，必要时仅给脱敏定位。
- `data/reports/2027-01-01-project-directory-layout/evidence/legacy-locations.md` 只作一次性静态定位表。每条必填两列文本：唯一旧定位（含主题和相对路径）→ 证据相对址或私存索引号；两列均限本地、敏感项用受限代号，逐件摘要仅在私有清单。随证据保留，覆盖全部主题、模板和被引别名，不存卡正文、进度、责任人或可变状态，不设同步。已由 active 转 done 者按实际文件和摘要识别，不按目录猜裁定；同名冲突、缺件或引用无归属即停。
- 对基线 14 份中 `data/tasks/{active,done}/` 的链接及纯文本逐处分类。03-018 三层必须实指 `data/reports/2026-11-11-yquant-data-history/evidence/correction-plan.md` 同一原件。有效证据链接可打开，历史路径由表可查；未执行的命令示例标为历史，不造文件补链。主控提供的 8 张旧 blocked 卡涉 6 主题，逐卡核通旧址与实址；必要引用提示仅由主控后续处理，不改正文、状态、依赖，不解锁、不改判。
- `data/memory/verify-hermes-upgrade-v2-t3.md` 与同目录 `verify-hermes-upgrade-v2-t3-v5.md` 原名归 `data/reports/2027-01-01-hermes-upgrade-v2-history/evidence/`，两版共存。撤掉 `data/tasks/`、`data/memory/`，不碰根 `memory/`。

### 4.3 P2：版本材料和运行资料分开验

**P2a**：以下相对 `scripts/upgrade/`，由 RFC §2 原址等字节迁入，均保持 Git 跟踪及原模式。SHA-256 为本次基线的文件摘要，不是部署证明。

| 目标 | SHA-256 |
|---|---|
| `patches/hermes/10-016/0001-core-m31.patch` | `cee20a8cce25cc9b86481dd97bd8fb8d9727ae2012987c3837ce3143f48931c2` |
| `patches/hermes/10-016/0002-feishu-table.patch` | `872c91b1ad91abe98d51cf29fcedb9dc4e739c5d90919755b69ee069f43dbf97` |
| `patches/hermes/10-016/0003-feishu-knowledge.patch` | `139667e00c4973cbf4e6d46f6db12f75047cabc8a4e6ba0d1c1ab997ab69c140` |
| `hermes_patches.yaml` | `2a45a1a74895bf188283d9ed17957a1d8cf53f0a9b6fd61f7053c5013d23f2ae` |

旧 `patches/` 与 `data/hermes_patches.yaml` 消失。按 DESIGN-10-016:196 的基线记号，core U 仅用 0001，插件 P 依次 0002、0003。`--patches-manifest` 默认仍为 `None`；显式解析真实 V2 清单仍为原单条记录，非自动应用补丁。缺件不能靠 skip、复制旧址或改成空清单过关。

**P2b**：固定以下项目相对根，不按执行当天滚动。迁前按实际清单分类；下表各项保留原专题内相对路径，不执行归档中的脚本。

| `data/rollout/` 下原专题 | 证据根 E：其余全部 | 状态根 S：仅列明项 |
|---|---|---|
| `sector-ranking/`（59） | `data/reports/2027-01-01-sector-ranking-rollout/evidence/`（58） | `data/runtime/rollout/sector-ranking/`：`binding_state.json` |
| `index-daily-quote-governance/`（9） | `data/reports/2027-01-01-index-daily-quote-governance/evidence/`（8） | `data/runtime/rollout/index-daily-quote-governance/`：`quote-governance-checkpoint-<run_id>.jsonl`（基线 1） |

- 默认、显式本专题 E、显式旧标准根（项目相对或绝对）解析为同一 E/S 对，先识别再建目录。合法独立自定义 `--report-dir` 沿用指定根内报告、状态同址，读写不串入项目默认；不得借别名复建退役目录。歧义即停。两套 `resolve_report_dir`、`write_report`、`log_jsonl` 及 CLI 帮助一致；迁位不覆盖原件。后续最新 JSON/MD 可按原契约更新，但迁入版本须能从保全件回查；时间戳副本、失败及被替代版本不覆盖，日志只追加。
- 板块：Gate1 参考 CSV 留 E、仍仅供交叉核对；Gate3/4 `--expected-file`、Gate3 `--range-file`、Gate4 `--calendar-file` 可从迁后位置读取原证据，旧标准前缀可确定性换址，不凭空生成。`load_binding`、`write_binding` 和 `ProdRankingReader` 的绑定回调对同一 S 生效；保留主控交接的 `enabled=true` 及整个文件原字节，缺失、损坏或不可读时故障关闭，绝不从 E 或旧根捡回 true。迁位不调用 enable/disable，不用重写开关来修复搬迁失败。
- Gate4 `BASELINE_MANIFEST`（`gate4_activate.py:62–77`）仅将原数据目录项替为本专题 E 和 S，其他 7 个脚本和 6 个测试/夹具项不变；G4-V-109 的旧 14 项按此等效覆盖，不能删掉数据检查或放大到整个 reports/runtime。保留写前 `scope_diff`、清单外记录不阻断、原 `??` 规则、日历与失败回滚约束。Git 忽略不证明实际文件无漂移。
- 行情：`CheckpointStore` 从 S 按原 `--run-id` 读写并追加，同 run 从最后成功 `batch_end_id` 之后继续；不同 run 独立，不因换址从头开始。`store.report_dir` 所带批日志仍归 E。`_load_previous_report` 在同 E 取 `quote-governance-report.json` 供 verify 对照，缺前报表保持 `EXIT_PARAM=1`，不把断点当报告。原统计方程与失败语义不变。

### 4.4 P3：互斥连续性

- `data/locks/yquant-data-history.lock` → `data/runtime/locks/yquant-data-history.lock`。保留 `acquire_ud_lock(path=None)`、隔离测试的显式 path、`LOCK_EX` 加 `LOCK_NB`、`UDLockBusy`、异常/退出释放及释放时不 unlink。争用不进临界区，零 HTTP、零 DB；迁库 `U/migrate_ud_database.py` 与 `D/scripts/run_btc5m_history.py` 返回 30，`U/audit_{rollout,smoke}.py` 返回 4，板块 Gate2/3 返回 `EXIT_STOP=2`，不统一改成 30。
- **兼容期**：从任何新旧并存可能开始，到所有旧入口彻底退场为止。旧进程可在导入时缓存 `LOCK_PATH`，稍后 `mkdir` 和 `O_CREAT`。并存版本只能争用同一设备、同一 inode；新名字可见前须保证它不会被独立创建。不允许按存在性二选一、拆成两把锁、持锁换文件或丢失旧名后再补链接。
- **最终切换条件**：主控能在整个切换及回退窗口排除新启动，证明所有相关写者、旧代码驻留者（含已导入未取锁、排队、可重启副本）及在途打开/持锁者已退出，恢复入口只能加载新版本；再在静止期核同一锁身份、退役旧名和旧目录。不能用空文件、瞬时无持锁、进程快照或等待若干分钟作证明。无把握保持原互斥并停，临时兼容态不算完成。绝不触碰 `data/runtime/btc5m-live/locks`、交易锁路径与文件身份、守卫或交易代码。

## 5. 独立验收与回滚

每批由非实现者对最终候选核 §2 和下表。实物清单由获授权方私下逐件核验，行为用隔离目录、合成输入和实际入口，替换外部调用为计数或立即失败的测试替身。不得以替身证明存量核同或生产安全。记录候选、命令、原生退出、差异和未验项；必需证据不齐即停，不推进下一批。

| 编号 | 必须观察到的正例与反例 | 失败时恢复判据 |
|---|---|---|
| A0 / P0 真实迁档 | §2、§4.1 同时成立。源、私本和目标整树双向核同、目标逐件读回；仅获批 25 项退跟踪，入口与引用同步后撤旧。核清单前后缺失、历史仍未知、真实消费与业务写均为零。源多一件、映射缺件、同名异字节或任一停止条件命中均拒切 | 持续隔离，先保全增量，再按原定位恢复树与入口并读回。原本缺失的清单不造键、不恢复为空文件，不启动旧版或批处理。意外出现的清单单独保全并停；不把私有数据重新加入 Git |
| A0 / 合成隔离：有效旧键 | 从不同 cwd 走图、消息、Watcher、pending 与历史读取。构造跨日、显式隔离根、旧 JSON 路径、旧键与新件混批；事件、两种扫描和重载后，旧项和自产副本零重放，新项各一次，旧根零创建。结果不明或保存失败即停，不继续分发 | 不把失败登记为成功；核旧行未丢和有效键映射，不用合成键修复实物 |
| A0 / 合成隔离：缺键 | 有可匹配历史件、无处理清单时，常驻、`--once`、`--scan-all` 分别命中清单拒绝，非零退出；订阅、扫描、回放、业务写和造键均为零。相同缺失条件下手动定向参数可解析到指定新址，不执行处理 | 空、坏、不可读的清单不算确证缺失；未拒绝、误靠参数错误退出或定向解析被误封均不通过 |
| A1 / P1 | 668 件与两记录可逐件取回；14 份逐处复核，三层同件同摘要，8 卡 6 主题由主控核对。含转 done、同名异件、仅私存、历史失败反例；无任务镜像、全量看板外泄或改判 | 私本按原定位恢复，链接和原证据同批回退，重新核对清单与卡片不变；不按卡状态推算路径 |
| A2a / P2a | 四项新址可从版本集合取得，旧址无残留；身份测试实读新补丁，V2 常规与备用解析均实读新清单；缺件、错序或任一字节变化须被发现 | 四件、引用与版本跟踪共同还原，独立复比摘要和顺序；不运行升级 |
| A2b / P2b | 68 件全覆盖；默认、显式新旧、独立临时根互测。隔离下读 true、缺失/坏状态加旧 true 诱饵仍关闭；检查 E/S 各自脏项命中及无关路径不误阻。跨进程同 run 续接下一批、新 run 不复用；历史报告、前报表、参考与日历可读，缺前报表拒绝 | 停写后恢复原专题、默认和显式定位；原 binding 字节、最后成功断点与报告可读性均核同，不以激活或重跑代替恢复 |
| A3 / P3 | 隔离项目根中独立进程按旧版与候选各自默认路径实测 `flock`，不可都注入同一路径。等持有信号再竞争；旧持新拒、新持旧拒、新持新拒，正常及异常退出后可取。预载旧路径后延迟取锁须互斥且阻止提前退旧；故意分离 inode 须检出双获锁并拒切。终态只新名、旧根不再生；核六入口 BUSY，不探测真实锁 | 同样先封入口并排空，维持同一 inode，旧版可见前恢复旧名和一致入口，复核双向竞争；无法确保单锁则保持隔离并报主控 |

发现切后新写，先保全增量并核对归属，不用旧快照覆盖；无法无损合回就停止，保留双方和失败证据。最终 `data/` 顶层严格等于 `source/`、`reports/`、`runtime/`，无散件、旧别名或新增跟踪数据。未做真实核验不得签收。

## 6. 禁区与未决项

不触及其他输出、根 `memory/`、模板、其他项目/子仓、凭据、数据库、交易或模拟、外部数据、OCR、推送、生产作业、长期调度、依赖与运行配置。不执行自动提交脚本。本次修订须经主控核对和独立于作者的复核，真实切换后仍由原 T4 独立验收 A0；缺证不签收，不提交、不推送、不改历史、不自动进入 P1。

## 版本记录

| 版本 | 日期 | 更新内容 | 负责人 |
|---|---|---|---|
| V0.1 | 2027-01-01 | 从 RFC V0.1 派生四批范围、读写契约、正反例与回滚判据 | YQuant Principal |
| V0.2 | 2027-01-01 | 依 RFC V0.2 §3.2 区分一次性 P0 实物迁档与隔离验证，明确缺键拒绝、手动解析和不启旧版的回滚判据 | YQuant Principal |
