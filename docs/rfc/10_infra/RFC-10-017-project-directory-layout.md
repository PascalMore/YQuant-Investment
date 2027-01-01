# RFC-10-017: 项目目录收敛与无损迁移

## 元数据

| 项 | 值 |
|---|---|
| 状态 / 版本号 | 草稿 V0.2，Full 既有契约限定修订，待复核；不是迁移、激活或验收记录 |
| 作者 / 所属模块 | YQuant Principal / 10_infra |
| 创建日期 / 最后更新 | 2027-01-01 / 2027-01-01 |
| 决策来源 / 基线 | Pascal 专项授权；原 T1 路径基线 main `6e535504e59bd31fe438f6dfd2a2e740e80d0cde`；本次补充确认见 §3.2，`t_bcb9d9ea`，main `d09f045e3002b16810bc7d35de32acaa948e4c13` |
| 派生规格与设计 | [SPEC-10-017 V0.2](../../spec/10_infra/SPEC-10-017-project-directory-layout.md) §4.1、§5；[DESIGN-10-017 V0.2](../../design/10_infra/DESIGN-10-017-project-directory-layout.md) §3、§7 |

## 1. 决策与动机

按用途和读写者划分目录。项目 `data/` 最终只常驻 `source/`（原始输入及其同批追溯材料）、`reports/`（结果与证据）、`runtime/`（运行必需的状态、断点、互斥锁）。受版本控制的升级材料随脚本；任务状态只在 Hermes Kanban。

仅搬目录可能让 Watcher 把历史文件当新输入、使历史裁定失联，或让写进程各拿一把锁。仅改默认值也不够：显式路径、已存引用和长驻进程都可能继续指向旧根。成功以原件可核、获准的读写行为连续、无旧根回生及可无损回退为准，不以目录变空为准。**本次 P0 将迁档和消费分开：可有条件地离线搬档，历史处理状态保持未知，不放行消费。**

## 2. 归属与范围

| 决策 | 迁位边界 | 必须保留 |
|---|---|---|
| P0 原始资料 | `skills/data/source/smart-money/` 整树 → `data/source/smart-money/`；技能只留操作入口和代码。本次仅按 §3.2 离线迁档 | 图片、消息、Excel、调试及 pending 原件同批同相对路径；归档日、运行日和业务日不互换。只退出原批准的 25 个数据项的版本跟踪，不改写历史 |
| P1 历史资料 | `data/tasks/` 完整私存后整体退役；仍需查阅的裁定和证据归原主题；`data/memory/` 仅两份旧验收记录归报告 | 原件、引用关系、失败、拒绝、未决验收义务和卡片依赖不变。一次性留定位索引，不在别处重建 active/done |
| P2a 升级材料 | `patches/hermes/10-016/` → `scripts/upgrade/patches/hermes/10-016/`；`data/hermes_patches.yaml` → `scripts/upgrade/hermes_patches.yaml`；退役根 `patches/` | 三补丁与一清单字节、版本跟踪和消费语义不变；清单不是三补丁的安装清单 |
| P2b 发布资料 | `data/rollout/` 两专题退役；报告、日志、参考件和历史辅助材料归相应主题 `evidence/`，仅 binding 与续跑断点归 `data/runtime/rollout/` 相应专题 | 已有绑定原值、故障关闭、同 run 续跑、前报表及显式输入可读；不启动任何 Gate |
| P3 数据写锁 | 仅 UD 的 `data/locks/yquant-data-history.lock` → `data/runtime/locks/yquant-data-history.lock` | 同机同一把非阻塞锁；旧代码仍可能取锁时不得拆开锁身份。`data/runtime/btc5m-live/locks` 及交易锁、守卫、交易代码原封不动 |

正式报告沿用 `data/reports/YYYY-MM-DD-short-topic/report.md`，支撑材料在同主题 `evidence/`。原件只在既有私密边界内保全；忽略规则不是备份或公开许可。临时探针不进项目。保留根 `memory/`、各 RFC 模板及原有 Argus、日报等其他输出。限本仓，不动其他仓库、子仓、宿主配置或共享规则；不建任务文件系统、通用框架、服务、调度、数据库或新审批机制。

## 3. 路径替代与一次性迁档例外

### 3.1 仅替代下列路径条款

下表行号和引文按原 T1 路径基线。Pascal 已明确选择本次迁位；下表是对应批次的**限定修订**，不是旧约原已允许的动作。按 §4 分批核准，未切换或已回退的批次仍以原落点为准；恢复原落点不解除 §3.2 的消费禁令。旧文档的阶段、历史命令、当时授权、成败和证据均不追改。

| 旧依据与冲突片段 | 新适用文字及保留项 |
|---|---|
| [data-pipeline/SKILL.md](../../../skills/data/data-pipeline/SKILL.md):567、579、663、761–762 的 `skills/data/source/smart-money/{archive_date}/image/` 等；[操作手册](../../../skills/data/data-pipeline/references/image-pipeline-workflow.md):16、292–300 | P0 只换项目源根为 `data/source/smart-money/`；新写单根，历史前缀可回溯，不重新分日、去重、确认或入库 |
| [AGENTS.md](../../../AGENTS.md):255–257「不因本条自动删除、迁移、改写或批量归档历史任务及其证据」；[README.md](../../../README.md):40、[流水线](../../../skills/infra/ai-coding-pipeline/SKILL.md):18 同义 | P1 仅凭本次另行授权把“原目录保留”替换为“原件完整私存、必要证据归位、旧址可查”。不放宽日常禁令，不重做已验收的新任务管理 `t_0f15c20f` |
| 03-018 [RFC](../03_data/RFC-03-018-yquant-data-history.md):11、[SPEC](../../spec/03_data/SPEC-03-018-yquant-data-history.md):10、[Design](../../design/03_data/DESIGN-03-018-yquant-data-history.md):10 的「裁定来源」「唯一裁定」均指向旧 `correction-plan.md` | P1 只换定位为 `data/reports/2026-11-11-yquant-data-history/evidence/correction-plan.md`；同一裁定、同一字节。其余旧引用区分现行取件指针与历史叙述，不重开旧任务 |
| 已采纳 [SPEC-10-006](../../spec/10_infra/SPEC-10-006-hermes-upgrade-script-v2.md):51、488、502「V2.0 `data/hermes_patches.yaml` 维持不变（路径、schema、内容）。」；[Design](../../design/10_infra/DESIGN-10-006-hermes-upgrade-script-v2.md):62、680、793「禁止修改」 | P2a 只解除旧路径固定：`scripts/upgrade/hermes_patches.yaml` 的 schema、内容维持不变。原卡禁改范围不倒推扩权，`--patches-manifest` 仍须显式选择 |
| [RFC-10-016](RFC-10-016-hermes-upstream-custom-plugin-reconciliation.md):124「只读」、[SPEC](../../spec/10_infra/SPEC-10-016-hermes-upstream-custom-plugin-reconciliation.md):228「仅旧表格记录」；[Design](../../design/10_infra/DESIGN-10-016-hermes-upstream-custom-plugin-reconciliation.md):37 固定 R、114–116、196 固定顺序 | P2a 当前 R 取项目内 `scripts/upgrade/patches/hermes/10-016`；清单用上行新址。E/C/Q 不搬；U 上独立 0001，P 上 0002 → 0003，不改变候选及部署边界 |
| 03-016 [RFC](../03_data/RFC-03-016-historical-sector-ranking-production-rollout.md):239、422「所有 report 写入 `data/rollout/sector-ranking/` 固定路径」；[SPEC](../../spec/03_data/SPEC-03-016-historical-sector-ranking-production-rollout.md):79–80、440、480、578；[Design](../../design/03_data/DESIGN-03-016-historical-sector-ranking-production-rollout.md):788「位于 report-dir 下」、1048–1051 | P2b 按规格 §4 的板块证据根与状态根替代单根，原 manifest 中该目录项等效覆盖两处。保留 G0-C-007/008 产物、G4-B/C 写前检查、失败回滚及审计；历史激活记录不代表本次开关指令 |
| 03-017 [RFC](../03_data/RFC-03-017-sw-index-daily-quote-schema-governance.md):236；[SPEC](../../spec/03_data/SPEC-03-017-sw-index-daily-quote-schema-governance.md):75–76、157、214「`data/rollout/index-daily-quote-governance/` report/audit/checkpoint」；[Design](../../design/03_data/DESIGN-03-017-sw-index-daily-quote-schema-governance.md):241、471–473 | P2b 按规格 §4 的行情证据根与断点根替代单根；保留 C17-007/008、B17-004/006、V17-004~006 的内容、追加、恢复、核验与原保留约束，不借迁位清理到期材料 |
| [Design-03-018](../../design/03_data/DESIGN-03-018-yquant-data-history.md):116 原修复要求「锁路径与语义/CLI参数和退出码全不变」；[ud_lock.py](../../../scripts/unified_data/ud_lock.py):3、28、51–56 固定旧名；[SPEC-03-018](../../spec/03_data/SPEC-03-018-yquant-data-history.md):67–68「同机写入口共用非阻塞 flock」 | P3 仅改 UD 默认路径，不改互斥、BUSY、无请求/无写和各入口退出码。`runtime/` 是既有本地目录，不是 03-018 排除的后台运行系统 |

### 3.2 本次 P0 仅迁档：旧清单自始不存在，历史处理状态保持未知

**单列批准项（2027-01-01）。** 原 T4 `t_b8497e1f` #6213–#6215 的隔离验收后，Pascal 对「历史文件完整迁移至 data/source/smart-money/；历史处理状态保留为未知，不伪造已处理记录；不重新识别、不补跑、不写入数据库；缺少可信清单时禁止自动监听和批量扫描，保留手动定向处理入口；不修改现有定时任务，选择安全窗口完成迁移」明确回复「同意」。这是对 V0.1 的一次性修订，不是旧约已有许可。`t_3a427949` 附件 #23 是已验的隔离候选，未落入项目工作树，不代表已切换。2422 只是一次按文件形状匹配的数量，不是已处理数、迁移范围或验收阈值。

**同时满足以下条件才适用：**

1. 从本次首检起，主控确证项目根下旧处理清单 `.smart_money_processed.txt` 持续不存在，迁前、迁后在私有核对记录中分别记明缺失；历史处理状态未知且保持未知。不建空清单、不补空键、不全标、不从文件数、路径或产物反推已处理、已确认、未处理或可重放。私本的逐件清单仍必需，不能充当处理记录。
2. 旧 Watcher 已退出，排除在途、待发、未落盘结果及并发投递；不改定时任务，只选能持续排他并排除自动收录的安全窗口。清单初检已存在、出现或变化、异常或不可读、缺失无法确证、在途或新写不清、排他或自动收录不可控，任一即停；不得删改清单来满足例外。
3. 全程只迁档，不重新识别、不确认、不补跑、不写数据库，零业务写。真实 Watcher（常驻、`--once`、`--scan-all`）、自动监听、批量扫描和历史批量处理均不得启用。保留手动定向入口不等于执行；切后和回退同禁，不启动旧版、不虚构键。此例外不延伸到其他批次、后续迁移或恢复消费。

以下按原工作树 V0.1 取行，非按 HEAD 或修订后行号。历史 SHA-256：RFC `d29f42c4ee62aa6250061a098689c660488846ca3b3d59cc9fd7e46a249a2af5`，SPEC `f6fa9a9cd38afb59c6b13e91542e4b6f2670c30e73d32197f20a48610dd4e4dc`，Design `da7a87413dc9b6a585c993abdd59890d63364c70c17df73c84dac8f3e787ed11`。**只改两处对本次迁档的阻断，其他拒绝条件不变。**

| V0.1 原文件与行 | 旧版冻结原句（历史，不再单独适用） | V0.2 精确替代 |
|---|---|---|
| `docs/design/10_infra/DESIGN-10-017-project-directory-layout.md:50` 末句 | 旧键缺失且历史处理归属不明时停，不用全标已处理、全量补跑或文件数推断。 | 旧键缺失且历史处理归属不明时，仅本次 P0 满足 RFC §3.2 全部条件才可离线迁档，否则停；均不得据此消费。 |
| `docs/design/10_infra/DESIGN-10-017-project-directory-layout.md:139` A0 拒切条款 | 源多一件、映射缺件、键不明或自动收录不可控均拒切 | 源多一件、映射缺件或自动收录不可控均拒切；键不明仍拒切，仅对满足 RFC §3.2 全部条件的本次 P0 离线迁档例外 |

## 4. 风险、取舍与放行

- **私密资料泄露或丢失**：先有可恢复私本再迁，迁前复核漂移，按清单逐件比对。拒绝用 Git 当备份；[自动提交脚本](../../../scripts/auto_push.sh):90–98 会收集工作树变更，忽略规则挡不住已跟踪文件。不运行或改动它；无法排除并发自动收录时停。
- **历史重放或漏处理**：缺清单不等于空队列。仅用合成隔离输入验证有效旧键映射、混批去重和错误停机；缺键时三类 Watcher 入口均拒绝、无回放、零业务写，另验手动定向解析可用。回退先保全增量，恢复原件和路径，不把恢复入口当作准启。
- **误断历史、错开开关**：不用全量看板导出、永久兼容目录或双写代替取件映射；地址改变不授权重跑、补录、启停、升级或重置状态。保留一条可验证的原件回路。
- **双锁**：旧进程可以缓存旧路径并重新建目录和文件。仅在能持续排除旧入口和在途访问时收掉兼容名；不能证明就维持原安全态，P3 未完成。
- **按批止损**：共用一套三层契约；P0 → P1 → P2（a、b 同批）→ P3。每批最小实施、独立 Validate 核对实际候选、消费者、反例及回退，主控核准后才进入下一批。失败只回退受影响批，保留增量与失败证据；不能无损恢复则停止并报主控。四批均通过且最终目录和禁改面核符才可收尾。

本修订须经主控核对和独立复核。真实 P0 仍须按 §3.2 和规格核窗口、私本、目标读回及索引权限，仅对获批 25 项退跟踪，同步入口后撤旧，保留可回退证据。切后由原 T4 独立验收，不以隔离结果替代；不提交、不推送、不改历史、不自动进入 P1。本文不证明上述事实已成立，也不执行切换。

## 版本记录

| 版本 | 日期 | 更新内容 | 负责人 |
|---|---|---|---|
| V0.1 | 2027-01-01 | 初始提案：目录归属、限定替代、逐批验收与停止条件 | YQuant Principal |
| V0.2 | 2027-01-01 | §3.2 依 Pascal 补充确认限定本次 P0 仅迁档例外；保留未知状态、消费禁令与切后独验 | YQuant Principal |
