# DESIGN-10-017: 项目目录收敛与无损迁移

## 元数据

| 项 | 值 |
|---|---|
| 状态 / 版本号 | 草稿 V0.2，Full 本次 P0 仅迁档限定修订，待复核；不是迁移、上线或验收记录 |
| 作者 / 目标模块 | YQuant Principal / 10_infra |
| 创建日期 / 最后更新 | 2027-01-01 / 2027-01-01 |
| 来源 RFC | [RFC-10-017 V0.2](../../rfc/10_infra/RFC-10-017-project-directory-layout.md) §2–4，含 §3.2 一次性例外；SHA-256 `711fee46be4ccf392ea7f509f475ac34aa609ae926bdfd0abb14821379be8d31` |
| 来源 SPEC | [SPEC-10-017 V0.2](../../spec/10_infra/SPEC-10-017-project-directory-layout.md) §2–5，含 §4.1、A0；SHA-256 `ff3f84971e8ac4dfb5dd9595cfa64de82fc2b344d0d5a0c54bf82ba7826c589e` |

## 1. 设计摘要与实施顺序

**每批同时交付路径、可恢复实物和消费者。** P0 原始输入 → P1 历史取件 → P2（a 版本材料、b 报告与状态，合并裁定）→ P3 统一数据锁。每批 Implement 后由独立 Validate 核实物和行为，主控核准 PASS 才进入下一批。失败只回退受影响批，不动已签收批。仅在相应批切换后适用 RFC §3.1 的路径替代，回退恢复原落点而非消费权限；历史裁定不变。

原 T2 源码定位基于本仓 main `d09f045e3002b16810bc7d35de32acaa948e4c13`，上游文档按工作树字节而非 HEAD 取件。下文 `W` 为项目根，`D` = `skills/data/data-pipeline`，`U` = `scripts/unified_data`，`T` = `skills/data/unified_data/tests`。花括号只展开所列文件；以下各批与 SPEC §3 取交集，不是目录授权。除明确列出的测试与 P0 路径小函数外不建模块；无 UI、业务协议、数据库或采集流程变更。

**本次 P0 只迁档，不放行消费。** 依据 `t_bcb9d9ea` 中 Pascal 的补充确认及 RFC §3.2。`t_3a427949` 附件 #23 是已验的隔离候选，未落入 W，不是切换结果。原 T4 `t_b8497e1f` #6213–#6215 保留；2422 仅是一次形状匹配数，不是处理数或阈值。主控核对和独立复核本修订后，仍须满足 §2、§3.2 才能真实迁档，切后由原 T4 独立验收，不自动进入 P1。

## 2. 共享工作树的交接与恢复

1. **主控先划窗口。** 在任何会被运行入口或自动收录看见的改动前，固定本批文件前像、HEAD、路径级索引（含 mode、对象 ID、stage）、未跟踪项、读写者及恢复顺序。核手工入口、在途任务、驻留/缓存副本、可再启动来源和 [auto_push.sh](../../../scripts/auto_push.sh):90–98。须有覆盖写入、核验和回退的排他窗口；“当前没跑”“目录已忽略”均不够。不能保证就保持原状，只可在隔离区推演；不靠启停服务、改调度或运行自动提交脚本腾窗口。
2. **主控私存。** 在仓外受限位置逐件保存原件、索引前像及映射。递归不跟链接，含隐藏项、空目录；记录旧相对址、类型、归属、目的相对址或私存号、权限及时间戳，文件另记长度与 SHA-256。先读回私本，再复查源；源变化先停，重新保全核同才可续。未知项、越界、未解释的链接/重名、权限不足均停。实物不进 scratch；一次性枚举或核对程序如需使用，只在执行者自己的临时 scratch，不入仓、不常驻。
3. **开发者仅改本批列出的源码、测试和现用指针。** 先以隔离夹具证伪旧行为，再改最小差异；仅在主控确认可见顺序安全时落共享树，P3 必须先完成 §6 的同 inode 准备。交出逐文件差异、候选摘要、命令及原生退出。不搬私件、不办 Git 索引、不读主控 profile。主控按下文次序以“不存在才落位”安放并核目标，保留原时间戳和不弱于原件的访问保护；确认入口、引用、索引及回退源再撤旧。多文件切换靠持续隔离，不声称跨文件原子。
4. **独立核同。** 按原定位将私本和目的端反投影到同一集合，分别核双向差集、重复目的、类型、逐件长度/摘要、可读性与保护；别名与私存分流单列，不能比总数代替。reviewer 独立指定复核输入、比较规则和缺件/错件反例，核最终代码及索引。私件由获授权保管人在私侧对同一批实物按独立核法重新枚举、逐件复算；reviewer 核两侧独立结果、候选绑定、原生退出和差异，不以搬迁者一句“已备份”签收。只交脱敏统计、差异类别及非敏感凭据引用；不传逐件表、敏感名称、原文、全量快照或私存路径。缺少可独立核实的实物证据即停。
5. **中断先对账。** 原址、私本、目标和当前索引逐项对前后像；仅同源、同址、同归属、同字节可只核不写。部分完成只在确认唯一恢复方向后处理未完成项，分叉不择新、不覆盖。切后增量先单独保全，再按反向映射合回并读回；不能无损合回就保留双方、隔离入口并报主控。仅撤本批可证明的差异，不恢复整仓、不销毁备份。锁不用文件副本恢复。

## 3. P0 / A0：Smart Money 只写一个根

`O = W/skills/data/source/smart-money`，`N = W/data/source/smart-money`，旧处理清单 `K = W/.smart_money_processed.txt`。会话先按接收日归档；运行入口产生的原件副本、调试件、Excel 和 pending 沿原目录规则进入 N。§3.1 描述候选的路径与行为，只在合成隔离中验证；§3.2 的真实操作只保全和迁移，绝不借验证消费实物。

### 3.1 最小改点（以下脚本相对 `D/scripts/`）

| 文件与判定点 | 实施差异 |
|---|---|
| 新 `smart_money_paths.py` | 只放无 I/O 副作用的根构造、路径换址与键规范化；普通脚本按文件 `parents[4]` 得 W，提取器为 `parents[5]`；从 `scripts/` **目录**算是 `parents[3]`。复用现有 scripts 导入方式，无服务或配置开关 |
| `run_{image,trade_image,unified_image}_pipeline.py` | 在 `main` 和 `run_pipeline` 的首次读图、构造提取器前统一 input、source_root 与显式 output_dir；`archive_image`、`save_excel` 及 debug 共用本轮选定路径。保留图片无 `--date`，缺省 `folder_date` 取系统日，业务日取原内容 |
| `batch3_run.py:9,34,44–49` | 修正目录起点；现有多传的 `None` 使 `SOURCE_ROOT` 占了 `folder_date` 又重复传参。`process_one` 以 `image_path`、`source_root=SOURCE_ROOT`、`folder_date=FOLDER_DATE`、原 `dry_run` 具名接线，不改历史批次/输入/结果位置，不运行该批 |
| `run_{message,unified_message}_pipeline.py` | 只对文件输入（前者 `--file`、后者 `--input`）换址，不处理原始文本。前者仍用必传 `date_str` 存 TXT/Excel；后者 CLI 传系统日为 `folder_date`，API 未传时仍取 `date_str`，保留消息日期补值规则 |
| `extractors/{minimax_image_extractor,message_portfolio_extractor}.py` | 构造期在 `debug_dir.mkdir` 前选定输出，保留显式 `output_dir` / `source_dir`；`extract`、`validate_source` 对显式图、表路径作相同映射，保留已有日期目录散表查找，不按新日期重排 |
| `load_pending_confirmed.py`、`audit_pending_unmigrated.py` | `load_all_pending_for_date` 与 `audit_pending_csvs` 从 N 扫原日期 `review_pending`；审计按 `date_dir/review_pending/csv` 拼回。单件 CLI、`_process_single_csv`、`load_pending_positions/trades` 首次读表前及 `_mark_json_resolved` 取同一实际 CSV，不能只改批模式 |
| `check_pending_pipeline_runs.py:46–48,134–140`、`refresh_smart_money_portfolio.py:72,155,223–235` | 去硬编码项目根，`DEFAULT_REPO`、`SM_ROOT` 和实际 `--repo` 拼接一致，跨日扫描只用该 repo 的 N；`--source-root` 是源根而非项目根。`aggregate_source → excel_files` 仍递归读取两类 Excel；不触发刷新写入 |
| `smart_money_watcher.py`、根 `.gitignore` | `SMART_MONEY_ROOT`、`SOURCE_ROOT` 同指 N；先验 K，再按下述隔离分支验证建日目录、监听、两种扫描和传入 pipeline 的根。原基线 K 路径未跟踪且未忽略，不证明实件存在。切前复核，仍如此则仅加 `/.smart_money_processed.txt`，保留原第 76、81 行两条保护；不创建 K |

**换址规则。** 默认从模块 `__file__` 定 W，不从 cwd 推测。先按路径段识别 W 下 O/N 的绝对形式和项目相对形式，O 下原后缀原封不动接到 N；合法独立显式路径保持原调用语义，不能因中间含同名片段就重写。先检查规范化归属、日期子段和已有祖先，拒绝歧义、穿越或链接绕回旧树；旧引用只读映射后的实件，缺件显错，不试旧址、不搜索同名件。写端仅在选定有效根内创建新输出，不重建 `skills/data/source/`。读写两端都覆盖 CLI 与直接 Python 调用。

**pending 回路。** 两个统一入口把实际归档图/TXT、Excel 和同轮根/日期传给 `transformers/asset_identity_review.py:save_pending_review`。JSON 内是 `source/excel/csv`；`json` 和 `apply_command` 属返回值。`build_review_summary → batch_report.py` 及 `image_batch_state.py` 只核透传。`load_pending_confirmed.py` 在单件与按日公共取件处按实际 CSV 的 `with_suffix('.json')` 找伴件；对旧 JSON 中声明的路径只作内存读视图，逐个换址、核所指 CSV 正是本件及原图/表可回查；错误不得改成空成功。保留本就无伴件的 CSV 规则和原筛选范围；重名带序号件按返回的精确 `--csv` 取。迁移/只读追溯不写 JSON；既有业务确认的 `loaded > 0` 状态更新不作换址器。不执行存档命令、不改外部记录。

**Watcher 入口（仅合成隔离）。** #23 的 `smart_money_watcher.py` 路径与 CLI 片段（补丁 :323–327、650–658）：`main` 在常驻、`--once`、`--scan-all` 分流前经 `paths.checked` 定位 K，按 UTF-8 读行并经 `paths.local_path` 换址。缺失、不可读、空清单、非绝对键或换址后越出 N 均拒绝，不能以空集合继续。此检查不证明历史清单可信，真实迁档不调用该入口。手动定向参数和精确路径解析不走 Watcher。

**有效旧键回路（仅合成隔离）。** 原基线事件与扫描用 `str(path)` 分别判重，扫描还按路径子串分流；`save_processed` 仅两条扫描分支调用。`main` 读入旧行时，把 O 与 N 下同后缀投影为同一 N 绝对键；原行保留，不按 basename、内容散列或日期合并。`on_created`、`_processing`、`process_existing_files` 与保存统一用该键。`run_watcher` 仅订阅 N 一次，递归并严格筛 `<日期>/{image,message}/<文件>`，取代 :297–328 错用 handler 日期方法、重复订阅父目录的分支。`scan_existing_files` 沿用事件的目录与扩展名判定，排除 xlsx/debug/pending；取根下日期段传 `process_image/message`，不取今天。同步 Observer 分发线程内用 `asyncio.run` 完成本次调用，不依赖线程已有事件循环；扫描仍直接 await。

单一分发者先查已处理和在途键。完成后（含 `partial_success`、`pending_review`，不等于已确认），在下一事件前把输入及返回 `source` 确认的同根派生图/TXT 键追加到原键文件并更新内存集合，避免自产副本重入。原 :349 用换行拼接、末行可能无换行，追加须先补分隔；扫描和事件同规。失败不登记成功，结果不明或保存失败则停下核查，不声称崩溃后恰好一次。

**操作指针。** 仅 `D/SKILL.md` 及 `D/references/{image-pipeline-workflow,agent-overengineering-anti-patterns,image-pipeline-multi-batch-2026-06-27,image-failure-postmortem}.md` 的现用归档、示例和回查路径随改，历史引文标适用期。只核 `start_smart_money_watcher.sh`，不改启动器、`run_trade_message_pipeline.py`、历史修复和快照脚本。

### 3.2 主控切换与回退

旧键缺失且历史处理归属不明时，仅本次 P0 满足 RFC §3.2 全部条件才可离线迁档，否则停；均不得据此消费。

1. **先核窗口和缺失前像。** 切前主控核旧 Watcher 已退出、无未落盘处理结果或待发旧批次、无另一入口同时投递。不改现有定时任务，不启停服务；依 §2 持续排除自动收录、在途任务和并发写入。首检须在可核的 W 下确证 K 路径本身不存在，私下记录缺失，不能用未跟踪、被忽略、空文件、断链或读失败代替。K 自始至终须缺失；初检存在、途中出现或变化、异常或不可读、在途或新写不清、排他或自动收录不可控，立即停并保全现场，不得为继续迁档而修改或删除 K。
2. **核私本，再安放。** 按 SPEC §4.1 复核已交接私本（6751 文件、271 子目录、1102393138 字节）与 O 当前整树，含散件。私下以 `git ls-files --stage -z` 与获批的 **25 项精确集合** 比较，等量换名也停。按 §2 不覆盖地安放 N，逐件读回，双向核同并核忽略保护。私有实物清单与 K 分开；历史处理状态未知且保持未知，不建空清单、空键，不全标，不从数量或产物反推已处理、已确认、未处理或可重放。
3. **只退批准项，同步入口再撤旧。** 再核窗口、前像和 K 缺失。仅由具备索引权限的主控对这 25 项退跟踪；核限域索引差量恰为该集合删除，O、N 与 K 均零跟踪。按 §2 同步入口和引用，核落位字节与已验候选一致、回退源可靠后才撤 O 和已空的 `skills/data/source/`。再核 N、索引、旧址不回生和 K 仍不存在，另记缺失后像交原 T4；不提交、不推送、不改历史。
4. **切换、切后和回退均禁消费。** 真实 Watcher（常驻、`--once`、`--scan-all`）、自动监听、批量扫描和历史批量处理均不得启用。手动定向入口只保留，不执行；不重新识别、不确认、不补跑、不写数据库，零业务写。文件核同不是业务扫描。

**失败回退。** 先保持隔离，按 §2 对账并另存增量，核清归属后无覆盖地恢复原树、原入口和引用，合回增量再读回。恢复入口文件不启动旧版 Watcher；复核 K 缺失，不造键、不把合成键或反向投影写入真实清单。若出现 K，保全实件和差异并停，不删除或覆盖；失去排他或不能无损合回时保留双方及失败证据，报主控。持续保留私密忽略保护，**不把数据重新加入 Git**。

## 4. P1 / A1：移走旧管理目录，保留取件能力

先私存 `data/tasks/` 整树（active 13、done 17，共 30 主题，含模板 668 文件）及 `data/memory/` 两件。主控在 `data/reports/2027-01-01-project-directory-layout/evidence/legacy-locations.md` 仅写一次两列：**唯一旧定位（主题及相对路径）→ 项目相对证据址或私存索引号**。敏感定位以受限代号表示，解码关系及摘要只在私侧。覆盖全部主题、模板、逐件取件及被引别名，不含状态、进度、责任人、正文或同步逻辑。

| 所见引用 | 处理与否决条件 |
|---|---|
| 现用裁定、证据 | 主控按原主题送 `data/reports/<原日期-主题>/evidence/`，保留子路径，原有 `evidence/` 不重复套层。已有同名先核来源和摘要，不以内容相似合并。开发者只接收必要非敏感链接目标；敏感原件只走受限定位，不把取件表当裁定正文 |
| active 已转 done | 旧定位与实际 done 定位分别入表，按主题、完整相对后缀、移交依据和实件摘要核为同一原件再指向同一目标；实件只计一次。两侧冲突、无依据的同名或缺实际证据，停，不推算哪版有效 |
| 历史路径与原本不存在的示例 | 历史范围、命令、旧失败/拒绝原样保留，由表查所属原档。例：DESIGN-07-001:430–432 的撤销示例先要求目标不存在，不是曾经产出的文件；标为历史示例并定位到原说明，不造空件。曾声明存在的件找不到则是缺证，不能降为示例 |
| 只私存 | 原模板、管理交接等不在 reports 翻建整套；仍需回查者由受限索引取原件。主控逐一核对已交接的 8 张 blocked 卡、6 主题与实际取件，必要定位提示仅由主控处理；正文、状态、依赖及未决验收义务不动 |

开发者逐处分类 `docs/{rfc,spec,design}/` 下 `03_data/03-018`、`06_strategy/06-002`、`07_trading/07-001、07-002` 三层以及 `06_strategy/06-001` 仅 RFC、Design（按编号取同名文件；基线 14 份、66 匹配行，不等于 66 个目标）。展开一行多链、花括号、相对/绝对路径和纯文本；仅纠正有效取件目标，保留标签、章节与历史语境。03-018 RFC:11、SPEC:10、Design:10 的链接统一为 `../../../data/reports/2026-11-11-yquant-data-history/evidence/correction-plan.md`，按同一原件核摘要。主控将 `verify-hermes-upgrade-v2-t3.md`、`verify-hermes-upgrade-v2-t3-v5.md` 原名并存于 `data/reports/2027-01-01-hermes-upgrade-v2-history/evidence/`。

逐条打开有效目标、双向核表和私本后才撤 `data/tasks/`、`data/memory/`。回退按真实原定位恢复两树和指针，不从别名制造第二套文件；复核原卡无变化。不碰根 `memory/`、`skills/data/unified_data/tasks/`、现行管理规则或模板，不导出看板。

## 5. P2 / A2a、A2b：一个批次，两组验收

### 5.1 P2a：冻结版本材料，不执行升级

主控按 SPEC §4.3 四行逐件比对工作树 SHA-256、索引和 HEAD 的 mode/blob（基线均 `100644`），将 `patches/hermes/10-016/` 下三件等字节跟踪迁至 `R = scripts/upgrade/patches/hermes/10-016/`，`data/hermes_patches.yaml` 等字节跟踪迁至 `scripts/upgrade/hermes_patches.yaml`。预查目标无异物、无过滤改写；核新索引四件可取、mode/blob 一一相等、旧四项无跟踪且无实件、根 `patches/` 无余项再撤。用新旧路径集合判定，不依赖 Git 猜出 rename。

- `tests/infra/hermes_10_016/test_candidate_identity.py:27` 从文件 `parents[3]` 定位 R；所有 `PATCH_DIR` 取件共用它。[DESIGN-10-016](DESIGN-10-016-hermes-upstream-custom-plugin-reconciliation.md) §2.1、:114–116、196 的 **U 仅 `0001-core-m31.patch`；P 依次 `0002-feishu-table.patch` → `0003-feishu-knowledge.patch`**。此处 U/P 指原冻结提交。`_core_rebuild_root()/core` 仍为候选 `rebuild/takeover-r1/core`，`_rebuild_root()` 仍为 `rebuild/fix-k4-plugin`；E/C/Q、历史回执与最终候选不搬、不重新 apply。
- `scripts/upgrade/upgrade_hermes_agent.py:2998,3012` 仅改帮助和示例（标明从项目根取清单）。`--patches-manifest` 仍默认 `None`，显式才走原检查。`tests/scripts/test_upgrade_hermes_agent_v2.py:27,292–306,526–554` 两处真实清单均取 `SCRIPT_PATH.parent / 'hermes_patches.yaml'`，缺件断言失败而非 skip；不改业务 best-effort、V1 兼容或清单内容。它只记原表格补丁，不驱动 R 的重建。

### 5.2 P2b：证据 E 和状态 S 从同一输入解析

以下 `B = U/sector_ranking_rollout`，`Q = U/quote_metadata_governance`，此处 E/S 均相对 W，日期固定。主控按原专题内相对路径分流，基线 68 件，不执行任何归档脚本。

| 原 `data/rollout/` 专题 | E：除右列外全部 | S：仅指定状态 |
|---|---|---|
| `sector-ranking/` | `data/reports/2027-01-01-sector-ranking-rollout/evidence/`（58） | `data/runtime/rollout/sector-ranking/` 下 `binding_state.json`（1） |
| `index-daily-quote-governance/` | `data/reports/2027-01-01-index-daily-quote-governance/evidence/`（8） | `data/runtime/rollout/index-daily-quote-governance/` 下 `quote-governance-checkpoint-<run_id>.jsonl`（基线 1） |

`B/common.py:372–453` 和 `Q/common.py:165–254` 各在原函数旁放私有纯路径判定，文件 `parents[3]` 定 W；不互相引入专题依赖。`REPORT_DIR_DEFAULT` 为各自 E 的项目相对字符串。**先分流再 mkdir**：缺省、显式本专题 E、原标准根（项目相对或绝对）均得同一绝对 `(E,S)`；独立自定义 `--report-dir=C` 得 `(C,C)`，相对自定义仍按调用 cwd。再次传回 E 或 C 结果不变。按完整路径段识别，不能借 `..`、链接、退役目录子路径、状态根或另一专题冒充独立输出；歧义直接拒绝，CLI `EXIT_PARAM=1`。不凭文件存在选择根。

`resolve_report_dir` 仍建并返回报告目录字符串；`write_report`、`log_jsonl` 直调也取报告侧。只在写状态时建状态父目录。保持原最新 JSON/MD 名称、payload、脱敏和日志追加；时间戳 JSON 副本以排他创建保留，同秒碰撞用不覆盖的顺序后缀，不能覆盖失败或被替代版本。迁入的最新件在后续更新后仍可从私本回查。同步两专题 CLI 帮助中的默认和自定义语义。

| 文件与判定点 | 改什么、保留什么 |
|---|---|
| `B/gate1_smoke.py`、`B/gate2_ddl.py`、`B/gate3_backfill.py`、`B/gate4_activate.py` | Gate1 `_default_reference_path` 为报告侧 `reference/sw_l1_reference.csv`，`reference_path` 仍只供交叉核对。Gate2 仅路径/帮助。Gate3、4 `_load_expected_report` 读 `--expected-file`，Gate3 `--range-file` 同法；Gate4 `--calendar-file` 在 `load_calendar_evidence` 与 `sha256_file` 前只映射一次。旧标准证据前缀换 E 加完整后缀，自定义输入按原路径，不自动改为默认。缺参考保留原提示，缺必需输入按原参数/日历失败分支，不生成替代件 |
| `B/prod_repository.py:166–192,240–247`、Gate4 所有绑定调用 | `load_binding(report_dir)`、`write_binding(report_dir, enabled)` 在内部从同一个报告参数求 S；`previous`、写后 `ProdRankingReader` 回调、disable 与失败回滚都走该处。读取不创建文件；缺失、不可读、坏编码/JSON、非对象、缺失或非布尔 `enabled` 一律返回 `{"enabled": False}`，不从旧根或 E 取 true。合法记录保留原字段；关闭时 `get` 在读集合前抛 `BindingDisabledError` |
| `B/gate4_activate.py:62–77,216–275,507–535` | `BASELINE_MANIFEST` 只把原目录项换为板块 E、S 两个项目相对目录（尾 `/`），其余 7 脚本、6 测试/夹具原样，14 → 15。默认 Git 取数锚定 W，保留 `_collect_scope_entries → _in_manifest` 全树分类、`scope_diff` 写前检查。清单内受跟踪脏项触发 `G4-S-003`，清单外只记录，`??` 两类均不计；不扩大到整个 reports/runtime，不靠 Git 验被忽略资料 |
| `Q/common.py:CheckpointStore`、`Q/govern_quote_metadata.py:apply_mutation` | 不改构造签名。`store.report_dir` 留报告侧供批日志，只有 `store.path` 改用状态侧加原 run 文件名；run_id 是单个文件名组成部分，不得逃逸。`load` 取最后有效记录，`save` 追加，成功才推进；失败批有日志不等于已 checkpoint。复用原 `--run-id`、有序输入及批界，从最后成功 `batch_end_id` 后继续，新 run 独立；不改分类、统计、重试或批算法 |
| `Q/govern_quote_metadata.py:905–917,1164–1197,1222–1243` | `_load_previous_report` 只从报告侧读 `quote-governance-report.json`，在本轮 `_emit` 前供 verify 比对。缺前报表仍 `EXIT_PARAM=1`，不取 S、旧根、历史副本或断点补位；保留 V17-004~006 和原失败码 |

**主控切换。** 隔离两专题读写者，先核 S 原字节与可读性，再核 E（含参考、日志、历史辅助件、失败版本及前报表），还原原集合比较。已交接 `enabled=true` 必须原字节延续，不能把故障关闭当作迁移成功；也不能以调用 Gate4 或 `write_binding` 验证迁移。已有断点须按原 run 核文件、行序和最后成功位置，缺失或不可读不能把 `load()` 的 `None` 当作新 run。入口、四件版本材料及两专题均核符再撤 `data/rollout/`。失败在隔离下逆映射受影响的 P2 实物和入口，四件按原索引对象及模式复位，核原绑定、报告及断点含新增记录；不启停开关、不升级、不重跑补证。

## 6. P3 / A3：先同一 inode，再换默认名

只改 [U/ud_lock.py](../../../scripts/unified_data/ud_lock.py):28 的 `LOCK_PATH` 和 :3,9,34 的说明（BUSY 码由调用者决定），以及 `U/tests/test_ud_lock.py`。`O = W/data/locks/yquant-data-history.lock`，`N = W/data/runtime/locks/yquant-data-history.lock`。保留 `acquire_ud_lock(path=None)`、显式隔离 path、原 `mkdir`、`O_CREAT`、`LOCK_EX` 加 `LOCK_NB`、`UDLockBusy`、异常释放和关闭时不 unlink。**没有按存在性选锁的分支。**

### 6.1 人工切换次序（主控，仅后续获准窗口）

1. **先封入口，未证不动。** 对下表六入口及各自手工、队列、定时、常驻、自动拉起及旧版本可达路径，逐一取得入口控制者对窗口内不新启、不重试的依据，核全部已派任务结束、已导入未取锁者及子进程退出、无在途 open/锁描述符或可再启动的旧副本，恢复时只能加载选定版本。涵盖代码落盘前至验证/回退结束。进程快照、一次非阻塞成功、空文件、等待时长都不能替代。无持续排除依据、不能确认加载版本或需重启/改服务调度才可控，则 **O 和旧代码原样停止**。
2. **旧代码仍在时准备别名。** 只核 UD 两条精确路径及父级归属；O 须为已确认的单链接普通文件，N 不存在，父级无链接替换、同一可硬链接文件系统，旧目录无未知余项。记 O 的 `(st_dev, st_ino)`、链接数、模式。只在许可范围内备好 N 父目录，以不覆盖的 `link(O,N)` 一次发布同一 inode；双名 `lstat` 必须同原身份且链接数为 2。禁止先建空 N、复制、持锁换件、先撤 O 再补链接。已存在 N 仅在本批中断记录与双名身份完全相符时核验续接；异物、跨设备、身份不明或不支持则停，不修锁。
3. **再让新代码可见。** 主控确认别名后开发者才将候选置于共享入口，核源码与隔离实测同摘要、所有启动来源只会装入新版本。保持双名直到再证排空和身份未变。若此时失去证明，保留同 inode 双名并停，不收旧、不放行；若发现分叉，保持隔离上报，不挑一把继续。
4. **最后撤旧。** 在排他窗口内仅由主控撤 O 这个目录项及已空的 `data/locks/`，复核 N 仍为原 inode、模式和预期链接数，旧入口不可再来；不在真实锁上做竞争试验。兼容双名不是终态。回退也须先封入口、排空并核身份；若 O 已撤，先从 N 同设备无覆盖硬链接恢复 O，核同后才恢复旧代码；确认无新入口后才撤本批新增名。不能保证单锁即保持隔离，不用快照替换锁文件。

`data/runtime/btc5m-live/locks`、交易账户锁及其路径身份、守卫、交易代码全部排除；不遍历、试锁、重建、移动或修改其目录及祖先权限。只核本批路径与差异，不能以清理整个 runtime 达标。

### 6.2 隔离中的真实竞争与入口验证

`U/tests/test_ud_lock.py:46–49` 改为 `LOCK_PATH == PROJECT_ROOT / 'data/runtime/locks/yquant-data-history.lock'`。保留显式路径回归，另用临时同一项目根的 `scripts/unified_data/` 下两个独立普通模块文件，分别装入旧版和候选**原字节**（不同文件名、相同目录深度，不用指回真仓的软链）。旧版固定取 `d09f045e3002b16810bc7d35de32acaa948e4c13:scripts/unified_data/ud_lock.py`，SHA-256 `35cbcef76ee10b1d9373bfffd467912ab4fdf84083600939e658a91ca5fdd689`，不取浮动 HEAD；候选逐件绑定。独立解释器按绝对模块文件加载，先断言 `PROJECT_ROOT` 是隔离根及各自默认名，再无参取锁，不注入同一路径、不继承持有 fd。

- 旧子进程先 import，回 `READY(旧路径)` 后等待；隔离区从 O 建硬链接 N。持有者进入上下文后回 `HELD(路径,dev,ino)`，收到释放信号前保持。另一进程须在持有者仍在临界区时返回 `UDLockBusy`，未进入临界区；有界等待超时判失败，不用 sleep 猜时序。跑旧持新拒、新持预载旧拒、新持新拒。预载者未退出时即使没持锁也必须拒撤 O。
- 测正常退出、上下文抛错及持有子进程异常退出后另一进程可取且身份未换。独立负控故意让两个名字各有文件，观察同时双获锁并拒切；另在隔离副本提前撤 O 后唤醒预载者，证明其可重建旧名，不能把瞬时空闲当退场。正控排空后撤旧，仅新入口反复取放不回生；逆切再测双向互斥。
- 用隔离树内实际 `scripts.unified_data.ud_lock` 作唯一规范导入，确认各调用者绑定它；另一进程持有默认锁时进入下表真实分支。拦截外部调用并计数，除本地参数准备外临界区、HTTP、DB、业务写入均为零；核 BUSY 原因和退出码，不能以参数错误替代。

| 只核不改的入口 | 进入取锁点的隔离输入 | BUSY |
|---|---|---|
| `U/migrate_ud_database.py:723–770` | `main` 的 `apply --manifest <合成件> --apply`；先以空集合替身 `build_manifest` 生成有效临时索引和清单，经 `_load_manifest`，禁止 `_open_databases` | 30 |
| `D/scripts/run_btc5m_history.py:267–275` | `backfill` 给原有效 UTC 起止及 `--apply`，禁 `_run_ingestion`、`_open_store` | 30 |
| `U/audit_{rollout,smoke}.py` | 分别 `main(['--apply']) → run_apply`，禁 `_run_apply_unlocked` 与 client | 各 4 |
| `B/gate{2_ddl,3_backfill}.py` | 分别 `main` 带 `--apply --yes` 和临时报告根，Gate3 另传 `--expected-file`；禁 `_main_unlocked` 与 client | 各 `EXIT_STOP=2` |

## 7. 离线回归与交付判据

P0 的隔离证据仅在候选、输入和条件一致时逐项复用，缺项或差异须独立补验。A0 实物核验不属于下述测试命令，不能用合成结果替代。

以下是后续开发自测和 reviewer 在同一最终候选上独立重验的范围。用项目 `.venv/bin/python -B -m pytest -p no:cacheprovider` 加下列精确文件/节点。**收集前即隔离**：在各自 scratch 镜像所需代码层级和合成项目根，隔绝真实 data、旧源树、HOME、配置、凭据和网络；项目导入先核来源，不靠改 cwd。图入口导入会查 profile，`image_batch_state` 导入会建目录，诊断脚本另有 `DEFAULT_IMAGE_CACHE`，均须在隔离侧指向空或合成位置。外部 OCR、主数据、客户端、推送、observer 等用注入计数/拒绝替身；不用真实 CLI 作业或 `dry-run` 假定零副作用。P2a 只读本仓四个版本件。隔离、前像或必要依赖不足即停。

| 独验 | 定向范围与可证伪断言 |
|---|---|
| A0 / 合成隔离 | `D/tests/test_{run_unified_image_pipeline,run_unified_message_pipeline,smart_money_watcher,asset_identity_review}.py`、`D/scripts/test_load_pending_confirmed.py`、`D/tests/test_smart_money_paths.py`。换 cwd，默认、显式独立根、旧绝对/相对和相似非前缀互测；接收日、运行日、业务日互异，历史扫描按文件日。合成 CSV/JSON/Excel 落盘回查，跨日比对、提示及命令参数指向正确件；旧 JSON 字节不变 |
| A0 / 有效合成键 | 旧键末行无换行，混入同日新件及异日同名件，事件、`--once`、`--scan-all` 和重新加载串测：同后缀新旧键等价、旧零次、新各一次、自生副本零次、旧根零创建，原行保留。注入失败不误记成功，结果不明或保存失败即停，不再分发后件 |
| A0 / 合成缺键 | 合成 N 有可匹配图和消息、无 K；分别以常驻、`--once` 加合法日期、`--scan-all` 的有效参数进入隔离候选 CLI 的 `main`。核首拒是 K 缺失、非零退出，Observer 订阅、扫描、分发、回放、业务写均为零，K 仍缺失；不能用参数或导入错误代替。另验空清单、坏键或不可读时拒绝。相同无 K 环境下，手动定向图、消息和 `--csv` 只验参数与路径解析到预期单件，止于处理前 |
| A0 / 实物核验 | 切前按 §2、§3.2 核条件：源多一件、映射缺件或自动收录不可控均拒切；键不明仍拒切，仅对满足 RFC §3.2 全部条件的本次 P0 离线迁档例外。切后原 T4 按 SPEC §5 独立复核最终候选、私本与目标读回、25 项精确退跟踪、入口、撤旧、缺失前后像、禁消费及可回退证据；不启动真实入口 |
| A1 | 不新增测试模块。用合成转档别名、同名异件、仅私存、历史失败、未执行示例和实缺件逐条核分类；对应 §4 全部文档及主控实物核同，三链同一摘要，两版记录均可取，不得有任务镜像或改判 |
| A2a | 单独进程保留 `offline_guard`，定向运行 `test_candidate_identity.py::test_each_patch_carries_the_files_it_claims` 全参数。新增同文件断言：从 R 实读，按测试取件序列逐位对照 §5.1 基线、文件名和 SPEC §4.3 冻结摘要，不排序后自比；隔离副本缺件、换序或改一字节均失败。`test_upgrade_hermes_agent_v2.py` 的 `test_load_patches_manifest_v2_schema`、`test_parse_real_manifest_regression` 分别实读新址走 `load_patches_manifest` 与 `_parse_simple_patches_yaml`，同为 V2 单条 `feishu-markdown-table`，保留字段断言；核帮助、默认 None 与显式路径。不跑依赖外仓、私有候选的重建或升级测试，不把顺序核对称为实际重建 |
| A2b | `T/test_sector_ranking_rollout_{common,gate1,gate2,gate3,gate4}.py`、`T/test_quote_metadata_governance.py`。替换 `test_sector_ranking_rollout_common.py:412` 旧根断言；两专题互测缺省、显式新旧相对/绝对、独立自定义根、越界、同秒归档、日志追加。注入参考、范围、expected、日历并核实际读件及摘要；S 真值读回后移除、损坏或拒读，E/旧址放 true 诱饵仍关闭。另起初态 false 的合成 Gate4，分别注入 E/S 内 M、A、D，均退出 2、记录命中且无写 true；相邻专题只记不阻、`??` 忽略；保留日历失败及写后失败回滚断言 |
| A2b 续跑 | 扩展 `TestDMatrix::test_d12_apply_mid_failure_then_resume`：合成批长 4，第二批失败退出 2，断点仅第一批成功，末端 `id000004`。用独立自定义根产生旧同址布局，再按 §5.2 分流到隔离 E/S。把同一首批后合成库状态交给新进程，复用 run-id，断言只续第二批、`resumed=true`、原 JSONL 前缀不变、批日志仍在 E；换 run-id 不复用。另以前报表验证 V17-004~006，缺 E 前报表而 S 有断点仍退出 1 |
| A3 | 运行 §6.2 全部；回归 `U/tests/test_audit_{rollout,smoke}.py` 的 `test_file_entry_delegates_once_to_canonical_main`、`T/test_sector_ranking_rollout_common.py::TestConnLoader::test_ut04_apply_shared_lock_busy_before_any_client` 及 `D/scripts/btc5m_history/tests/test_cli.py` 的 `test_ut15_busy_lock_exits_30`、`test_ut15_busy_precedes_database_open`。旧替身/显式锁测试不代替默认名多进程竞争；不启动采集、审计或交易作业 |

每批交接只在 Kanban：HEAD 与限域候选摘要、含 `??` 的路径差异与索引结果、命令/原生退出、实物核同和回退证据、未验项。独验不通过或必需证据缺失不得推进。最终由主控核 `data/` 顶层严格为 `source/`、`reports/`、`runtime/`，无散件、旧别名或新增跟踪数据；不为达标清理未知项。禁改面包括其他输出、交易及账户锁、采集链、服务、调度、运行配置、依赖、其他仓/子模块及 `.gitmodules`；不提交、推送、改历史或改看板旧卡。

## 版本记录

| 版本 | 日期 | 更新内容 | 负责人 |
|---|---|---|---|
| V0.1 | 2027-01-01 | 依 RFC/SPEC V0.1 细化四批改点、切换与恢复顺序、隔离验证及独立交接 | YQuant Principal |
| V0.2 | 2027-01-01 | 依 RFC/SPEC V0.2 限定一次性 P0 离线迁档顺序与回退；缺失保真、禁消费，分列 A0 隔离行为和切后独验 | YQuant Principal |
