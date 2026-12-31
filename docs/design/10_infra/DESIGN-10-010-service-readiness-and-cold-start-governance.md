# DESIGN-10-010：冷启动巡检：DSA 与共享 Gateway 双通道

## 元数据

| 项 | 值 |
|---|---|
| 状态 | Draft（T2 设计；非实施或停服回执） |
| 作者 | YQuant-Principal |
| 创建日期 | 2026-07-26 |
| 最后更新 | 2026-12-31 |
| 版本号 | V0.4 |
| 所属模块 | 10_infra（基础设施 / 服务治理） |
| 来源 RFC | [RFC-10-010 V0.4](../../rfc/10_infra/RFC-10-010-service-readiness-and-cold-start-governance.md) §1、§4–§6、§9 |
| 来源 SPEC | [SPEC-10-010 V0.4](../../spec/10_infra/SPEC-10-010-service-readiness-and-cold-start-governance.md) §3–§7 |
| 适配 Agent | yquantdeveloper、yquantreviewer（独立 Validate） |
| 标签 | #infra #readiness #dsa #gateway #cold-start #systemd #wsl #design |

## 版本历史

| 版本号 | 日期 | 更新内容 | 负责人 |
|---|---|---|---|
| V0.1 | 2026-07-26 | 初始四服务 readiness 设计 | YQuant-Principal |
| V0.2 | 2026-07-27 | DSA endpoint/port 校正到 `127.0.0.1:8888` | YQuant-Principal |
| V0.3 | 2026-07-27 | 收敛为 DSA-only：固定 `14s + 10s = 24s` 预算、MainPID/port/cgroup ready 证据；并澄清 cap 仅约束 deadline 前可完整执行的轮数，`failed` 唯一由 `now >= deadline AND consecutive_failures >= 3` 裁决，deadline 时不启动新 probe；撤销未授权的 TA-CN/Gateway/unit/schema 扩展 | YQuant-Principal |
| V0.4 | 2026-12-31 | §1–§8：替换历史 DSA-only 范围和接线示例，保留预算机制；同轮校验共享进程与两路写者，隔离历史报告，限定依赖差异及回退 | YQuant-Principal |

## 1. 结论与范围

### 1.1 生效顺序

`--all` 只派发 `DSA` 和 `hermes-gateway`。后者只有一个轮询器；同一次进程观察、同一份状态快照下，`yquant:feishu` 和 `yinglong:feishu` 均独立确认才 ready。两次单路成功不能拼成一次整体成功。TA-CN 退出默认集合，手动诊断保留。

按 [RFC-10-015 V1.2](../../rfc/10_infra/RFC-10-015-gateway-multiplex-migration-acceptance.md) D3、[SPEC-10-015 V1.2](../../spec/10_infra/SPEC-10-015-gateway-multiplex-migration-acceptance.md) §1，迁移对 010 的覆盖止于历史 V0.3。本轮以 010 V0.4 为准；[DESIGN-10-015 V1.3](DESIGN-10-015-gateway-multiplex-migration-acceptance.md) 保留迁移证据。T1 所记“待 T2”及旧 Design 版本是撰写时点，本次两份 Design 承接，不反改上游，不重签旧验收。

### 1.2 T3 唯一变更清单与真实缺口

定位基于 `72c727ccec83130ffafce07c729f2d09ba339e45` 工作树静读；下文行号指改前版本。已有代码不等于本轮已经验收。

| 既有文件 | 已有能力与缺口 | 最小差异及回归 |
|---|---|---|
| `scripts/service_readiness/readiness_probe.py` | :40–69,496–502,1261–1263,1316–1359 共用 unit，但 choices 与四项派发耦合；:378–446,695–738 每个 profile 自读、只比 PID；:989,1055 以名称前缀分支；:1083–1247 同 boot 合并 | §2–§5 分开选择与派发、共享采集和逐路投影、处理两项报告；改相应帮助与旧提示。S、B、V 各组 |
| `scripts/service_readiness/cold_start_report_schema.json` | :5–39 只收四项，按枚举不能保证名称各一次 | §5 在原 Draft-07 中分开新旧数组，限制嵌套与状态；V-002/003 |
| `scripts/service_readiness/tests/test_readiness_probe.py` | :768–1133 单路夹具无启动代次；:1136–1233 按两个旧名派轮、默认含 TA-CN；:1236–1253 用空对象测锁 | §8 改对应注入点和预期，补共享次数、时间线、真实 argv、schema 与写保护反例；保留旧名诊断和历史输入测试 |

T2 仅改两份 Design。T3 不动上述三文件以外的路径，尤其不改 `__init__.py`、文档、真实日志、unit、启动脚本、应用、Hermes、profile、依赖及 SPEC §5.5 排除项。无 wrapper、常驻监控、自动恢复或另一个报告生成器。新智能投研量化金融 Agent App 未定，Vibe-Trading、OpenAlice 等只属候选；不接入启动、巡检、路由、部署，不建选型任务，不作为前提。

## 2. CLI、并行观察与 DSA 窗口

### 2.1 选择与派发

- 保留 `main → _build_arg_parser → _validate_args`。`ALL_SERVICES` 固定为有序二元组 `("DSA", "hermes-gateway")`，仅它驱动 `_probe_all`。单独的 `--service` choices 再加 `TA-CN`、`gw-yquant`、`gw-yinglong`；与 `--all` 必选互斥。无参、未知名或冲突均在任何 I/O 探测前退出 3。
- `_unit_for_service` 将整体和两别名都映射到 `GW_UNIT`。以这三个名称的显式成员关系替代所有 `startswith("gw-")` 判断，特别是 degraded 是否继续；`GW_SERVICE_PROFILES` 仍只映射两别名。`--service hermes-gateway` 查两键，别名只查对应键；不从状态文件枚举目标。默认不创建 TA-CN 任务，不查其 unit、8000 或 API，不输出占位，不参与计时、计数、退出或报告。
- 保留 `--timeout` 默认 10 秒、范围 `(0,10]`，`--interval` 默认 5 秒、非负，均为有限数；`--max-retries` 默认 3、整数 ≥1（首轮计入，记 N）；`--dsa-budget-seconds` 缺省或数值等于 24。按 SPEC §3.2.5 拒绝非法输入，注意 :1288 的负数比较漏 NaN、:1300 的容差并非严格等值。`--boot-id`、`--report` 见 §5。原 audit 实参不是 CLI 默认值。

### 2.2 截止与并行

复用 :29–33,110–138,968–1016,1316–1336 的单调时钟、线程局部截止、daemon 线程与 Future。`--all` 派发前一次确定 `audit_deadline = monotonic() + 80s`；两项立即并发，按各自观察开始计 elapsed，互不等候即可发出结果。DSA 固定 `14s + 10s = 24s`，其余单项 120s；并行时还受共同截止约束。每次 `_run` 至多 10s、GET 再受 timeout 约束，全都裁到剩余时间；无余额不启动命令。等待固定 `min(interval, remaining)`，不退避、不重置。统一 join 到共同截止加 2s，不逐线程累加；最迟 82s 的观察收尾目标距原 90s 外限有 8s 余量，不是补探预算或宿主时序保证。超宽限或 worker 异常退出 10，不写部分报告。

### 2.3 复用 DSA，不调参

保留 `_probe_round_dsa → _evaluate_dsa`（:543–674）：无代理 GET `http://127.0.0.1:8888/health` 失败才试 `/api/health`，任一 HTTP 200 **且** MainPID 存活、该地址唯一监听 PID 等于 MainPID、cgroup 一致且属 `daily-stock-analysis.service` 才 ready。缺证不能用端口或 active 替代。:206–213 将空/非法状态折成 0 并视为成功，不能用这条测试捷径证明 HTTP 200；非 JSON GET 仅 200 通过，相应成功桩显式给 `200`，不改端点和选路。

`_dsa_max_probes_before_deadline`、`_probe_dsa_with_budget`、`_build_dsa_deadline_state` 已存在（:795–965）。t0 为本次 DSA 开始，正常窗口 B=24；沿用 `slot=min(B,max(timeout+interval,1e-9))`，`cap=max(1, floor((B-timeout)/slot)+1)`。这是排程上限，不是必达轮数或强制的起点间距；一轮可含多个命令。

| timeout / interval / N | cap | 持续未就绪时 |
|---|---:|---|
| 2 / 2 / 3（旧离线夹具） | 6 | 模拟起点 0、4、8、12、16、20s；若第六轮 22s 完成，仍等至 24s 裁决 |
| 5 / 5 / 6（原 audit） | 2 | 到期不足 6，最终 starting，不承诺 14s 后必再探 |
| 10 / 5 / 3（现有 DSA 单项默认） | 1 | 到期不足 3，最终 starting，不把旧夹具当部署实参 |

1. 每次先判 `now >= deadline`，到期不调 round 或子命令；否则有配额才起轮。
2. 完整证据首次通过即终止，截止前启动、恰在截止完成的成功轮仍优先 ready。
3. 窗口内失败只发 starting，记录最近具体错误与连续数，绝不因达到 N 提前 failed。
4. 到期仅据缓存裁决：仍未就绪且连续数 ≥ N 才发一次 failed，否则最终 starting；不增加轮次。用本项 ContextVar 保留错误，不受并发输出覆盖。
5. cap 耗尽只等待截止再按规则 4 判，不以 cap 触发失败。以真实轮次而非 `_run` 次数验边界。历史 14s 来自 RFC §1 的单次观测，不是 SLA。

显式 TA-CN 沿用 :273–302,677–692：8000 监听、PID 活、readyz 200 且辅助 health 的 `success is True` 或错误为 `timeout` 才 ready；监听、PID 通过但 readyz 失败且 health 为 `success_false` 则 degraded 并结束；其他 starting，按 §4 收束。不启动或同步。

## 3. Gateway：先固定一轮输入，再按键判定

### 3.1 身份来源与采集次数

主控 2026-12-31 09:10（北京时间）只读核实：单 `hermes-gateway.service`；根 `~/.hermes/gateway_state.json` 的 `pid/start_time` 与该进程 `/proc/<pid>/stat` 第 22 字段所标识的代次相符，两条命名记录各自 `writer_pid/writer_start_time` 同源；裸 `feishu` 旧项不算。仅证明现场字段及时基，不固定读数。上游 `hermes-agent/gateway/status.py:462–494,1091–1103,1132–1134` 确认 Linux 启动标识为本次开机以来的整数 clock ticks，根与本次更新的条目取自同一写者；其余条目可能沿用旧值。不导入或改上游，不读 profile 配置。

`_poll_service → _probe_round_gwy(service, …) → _evaluate_gwy` 保持单一路径。每个真实轮次创建局部结果，唯一采集者为 round，别名也走此路径：

1. `probe_gwy_p1(GW_UNIT)` 查一次 active；`_unit_main_pid(GW_UNIT)` 查一次 MainPID，去外层空白后须为单个十进制正整数。无效不调用 `ps` 或 stat，尤其不把 None 传给会重新查询的 `probe_gwy_p2`（:315–329）。有效则传入已解析 PID，查一次 `ps -p`；存活才取一次启动标识。各步骤受预算约束。
2. 本机只读 `/proc/<MainPID>/stat`；核首字段 PID，按最后一个 `)` 分隔 comm（可含空格及括号），余下从字段 3 开始，取零基下标 19 的十进制 ticks。读取失败、错 PID、截短或不能解析时 `process_identity_unknown`。不换算成秒或 UTC，不以 `ActiveEnterTimestamp`、mtime、TTL、根文件或两路互相比对代替当前进程身份。
3. 对外 `process` 仅 `{active, main_pid, alive, error}`。确认 active/存活为 true，明确 inactive/死亡为 false，未测或命令异常为 null；PID 只给正整数或 null。按 active → PID → 存活 → 启动身份取首错：`inactive`、`no_main_pid`、`pid_dead`、`process_identity_unknown` 或对应 `systemctl_not_found/systemctl_timeout/show_failed/ps_not_found/ps_timeout`。全部通过才 error=null；ticks 仅留本轮内部。进程不通过则跳过文件和 journal，所查各路均 `unknown/null/process_unavailable`。
4. 进程通过才调一次 `_read_gateway_state()`（:378–398），只打开根路径一次，读成功只解析一次。把同一个 payload 或读取错误连同本轮 `(MainPID, ticks)` 传给 `probe_gwy_p3` 的逐键逻辑，移除 :420 的每路自读；它不再查系统、文件或 journal。整体模式两键都计算后才汇总，不能让第一路失败短路第二路。
5. 保留 `P-GWY-3J` 为独立内部辅证，最多一次；有余额且可定位本次 active 起点才按 `_SYSTEMD_USER_UNIT=hermes-gateway.service` 取该段，不能用旧轮起点作为启动身份。命中、缺失、跨 boot、超时或解码失败都不进入状态、错误、证据、stderr 或报告，不为辅证补轮。每轮丢弃上轮输入与单路结论；不承诺系统与文件跨源原子读取。

### 3.2 严格按 SPEC §4.3 的首错顺序

以下为每个所查键的裁决；失败一律 `platform_connected=unknown`、`platform_evidence=null`，`error` 非空。共享文件失败分发同一原因，不把它记成进程死亡。文件内容视为不可信，先验类型再比值，不回显原文。

| 次序 | 输入与判据 | 失败码 |
|---|---|---|
| 1 | 文件不存在、不可读（含编码）、JSON 非法、根非对象、`platforms` 缺失或非对象 | 依次 `gateway_state_missing`、`gateway_state_unreadable`、`gateway_state_invalid_json`、`gateway_state_invalid_payload`、`gateway_state_no_platforms` |
| 2 | 严格按 `platforms[目标 profile + ":feishu"]`，区分缺键与值非对象；若条目显式标明归属，须与目标 profile、飞书平台一致 | `platform_not_found`、`platform_invalid`、`platform_owner_mismatch`。不推测额外必填键；裸键、其他 profile/平台和 `served_profiles` 不能补位 |
| 3a | `writer_pid` 缺失（沿用 :432–434，含 null）、非严格正整数（含 bool、浮点、字符串等）、与 MainPID 不同 | `platform_writer_pid_missing`、`platform_writer_pid_invalid`、`platform_state_stale` |
| 3b | 逐条 `writer_start_time` 必须是可比的整数启动 ticks（非 bool，非负），与本轮 stat 相等；根 `pid/start_time` 若有也不得与本轮冲突 | 缺写者启动标识、非法或不可比 → `platform_identity_unknown`；可比但代次或 PID 不同 → `platform_state_stale`。根显式冲突作用于两路，不能以根匹配补写者缺证 |
| 4 | 最后才验本条 `state`：必须是字符串且严格等于 `connected` | 缺失或非字符串 `platform_state_invalid`；其他字符串 `platform_not_connected`。旧 PID 加断线仍先报 stale |

归属以命名键为准。上游 :1116–1134 未保证另有归属字段；只作冲突防护，例如离线反例在 yquant 条目内另标 `profile=yinglong` 或 `platform=telegram`，均报 `platform_owner_mismatch`。缺这些附加声明不能拒绝合法条目，更不能由它们反推缺失的命名键。

通过才置 `confirmed_at_boot`、`error=null`。`updated_at` 仅作可选证据：只接收完整可解析的 ISO 日期时间，校验整个字符串、日历与时间分隔符，不接受夹带文本；从解析值重建时间戳，拼固定 ` [connected (profile: <目标profile>)]`，总长 ≤128 字。缺失或无效置 null，不改变确认。不能沿用 :443–446 对任意值 `str()` 后切前缀的做法。证据不证明飞书收发 E2E。

## 4. ndJSON、状态与退出

沿用 `_build_state` 与 `_emit`（:216–253）的公共字段、逐行锁与 flush；以本次调用每项最后一行作末态，行序可交错。每轮从 1 起加一，耗时为本项观察开始至该次观察的单调秒数（保留三位小数）；注意 DSA :844–845,909 的轮前读数不能充当慢轮完成耗时。截止或同轮转 failed 不增次数，不造零次记录。未能在截止前开始首轮则不补探、不伪造末态，按内部异常处理。

- 公共字段为 `service/status/probe/probe_http_status/probe_error/probe_count/elapsed_seconds/platform_connected/platform_evidence/side_effect_free`，最后一项恒 true。DSA、TA-CN 保留检查目标、HTTP 结果及错误，两个连接字段为 null。
- 整体每行（包括 starting/failed）另带 §3 的 `process` 和 `channels`。后者固定且仅 `yquant:feishu`、`yinglong:feishu`，每键仅含 `platform_connected/platform_evidence/error`，均必填。Gateway 非 HTTP，`probe_http_status=null`；整体 `platform_evidence=null`，不泄漏内部 ticks 或快照。进程错时 `probe` 指对应进程检查，否则为 `gateway_state:platform_connected`。不走 :749–766 的任一成功覆盖错误逻辑。
- `gw-yquant`、`gw-yinglong` 分别只投影 yquant、yinglong 该路，保留别名 `service` 和公共字段，不发另一项或嵌套对象；与整体复用同一裁决，以下“全部”对别名仅指所选一路。

| 本轮输入 | status / 顶层连接 | probe_error 与下一步 |
|---|---|---|
| 共享进程未通过 | starting / null，证据 null | 取进程首错；连续 starting 达 N 当轮再发 failed 并结束 |
| 进程通过，所查未全部确认 | degraded / unknown，证据 null | 取所查键中首个非空错误（整体依 yquant、yinglong），两路细节独立保留；清零连续 starting 数，允许超过 N 轮 |
| 进程通过，所查全部确认 | ready / confirmed_at_boot | null；立即结束本项，别名保留本路脱敏证据 |

非 DSA 循环先看截止再开轮（:1017–1070）：到期依据最新整行更新 elapsed，starting 转 failed，Gateway degraded 保持 degraded；保留具体原因，无原因才 `total_timeout`。不追加采样、重置预算或混用前轮成功。显式 TA-CN 的 starting 同样达 N 或截止转 failed，degraded 立即结束。

`main` 按 SPEC §3.2.5 保留优先级：非法参数 **3** → 内部异常 **10** → 任一末态 failed **1** → 存在非 degraded 且 `probe_error=total_timeout` **2** → 其他 **0**。不为命中 2 改写具体错误。单纯 degraded 或 DSA 最终 starting 且无该超时标记都可退出 0；systemd 成功不能证明全部 ready。

## 5. 显式报告：双读、单写

1. 保留 `REPORT_PATH`（项目根 `logs/cold-start-report.json`），仅接受展开、解析后相等的路径；选项缺参、空路径、无法解析或其他路径均退出 3，不能用 :1306 的真值检查漏过空串。无 `--report` 不碰报告；所有 `--service … --report <canonical>` 仅 stderr 提示跳过，去掉 :1358 的四项提示，stdout、退出不变。只有显式 `--all --report <canonical>` 且两项皆返回才可写，非 ready 也要如实记录。
2. `_build_report` 仅取本次按派发顺序返回的末态，顶层仅 `boot_id/services/total_wait_seconds/side_effect_free`。非空 `--boot-id` 优先，沿用 `_boot_id()`（内核 boot_id，不可用则 UTC 时间）；总耗时等于两项 `elapsed` 的最大值，不累计、不读旧值。`_report_service` 将 `service/elapsed_seconds/probe_error` 映射为 `name/elapsed/error`，同值保留 `status/probe_count/platform_connected/platform_evidence/side_effect_free`；仅整体 Gateway 再原样投影 `process/channels`。不抄 `probe/probe_http_status`。
3. 同一 Draft-07 顶层封闭并要求四字段，非空 boot_id、非负耗时、各层已有 `side_effect_free` 恒 true。`services.oneOf` 用下表两个互斥分支；不加版本字段，不用 `uniqueItems` 代替名称唯一。双读指 schema 接受两种合法档案，不要求写者读取前件。

| 分支 | 数组与字段约束 |
|---|---|
| 新写且可读 | 长度恰 2，Draft-07 元组 `items` 顺序以 `const` 锁定 DSA、hermes-gateway，禁止额外项。每个对象封闭、上列对应字段全部 required；DSA 仅 ready/failed/starting，连接与证据均 null；Gateway 仅 ready/degraded/failed，嵌套逐层封闭。用条件分支对应 §4：成功进程与两路确认、成功进程与至少一路 unknown、进程失败与两路 process_unavailable；通道确认无错，未知无证据且有原因 |
| 历史只读 | 长度恰 4，沿用原 :13–36 的封闭单项、必需/可选字段、状态和值域；以 `allOf` 中四个 `contains` 分别要求 DSA、TA-CN、gw-yquant、gw-yinglong，允许旧顺序，无新增嵌套。历史 L1 零计数是异常，不放宽或改写 |

4. 写前以 stdlib 在现有投影/写入边界严格校验**完整新分支**，不依赖宿主安装 jsonschema。替换 `_complete_service_record` 的缺项补值与 `_merge_reports` 的同 boot 合并；不得靠补默认、按名称去重或过滤非法项让坏候选通过。两项顺序、精确键集、类型（计数和非空 PID 为严格正整数，非 bool；时间有限非负）、状态、连接、错误优先序、证据归属/长度与总耗时均核对；Draft-07 不能表达的跨字段相等由写前检查和测试保证。只校验本次结果，不再读取旧文件。
5. 把投影、校验及持久化错误纳入仅告警边界；有效候选复用 :1178–1235 目录非阻塞锁（等待上限 2s）、同目录临时文件、flush/fsync、`os.replace` 与失败清理。锁内整份替换，任一时刻只能看到旧件或一次完整新结果；同 boot、损坏旧件或并发均不得继承旧字段、通道、错误、耗时。候选无效、锁忙、落盘/替换失败保留原件，stderr 仅给安全原因，不改变观察退出码。不回填、迁移或清理其他历史档案。

## 6. 真实消费者与唯一依赖差异

以下据 T1 现场文件证据（SPEC §5.1），不是本卡运行结果。`/home/pascal/.config/systemd/user/` 下：

- `yquant-boot-readiness-audit.service:3–4,7–12,15` 为原 oneshot，`/usr/bin/python3.12` 调本项目 `scripts/service_readiness/readiness_probe.py --all --timeout 5 --interval 5 --max-retries 6`，`TimeoutStartSec=90s`，`WantedBy=default.target`。stdout 追加 `logs/boot-readiness-audit.log`，stderr 入 journal，未传 `--report`。核对本次追加区间的两主项末行及双通道，不拼历史日志，不拿磁盘旧报告代替；未知外部四名解析器不保证兼容。
- `daily-stock-analysis.service:10` 的 `ExecStartPost=-` 用 `--service DSA --dsa-budget-seconds 24 --report <canonical>`，不是 2/2/3；`tradingagents-cn.service:10` 的 `ExecStartPost=-` 用 `--service TA-CN --report <canonical>`。两者均独立、忽略失败且跳过聚合写入，不更改或触发。

仅主控后续按授权对原 audit 作如下差异；`Wants` 可重新拉起 disabled 服务，`After` 只排序，必须分别去掉 TA-CN。其余行（含描述、参数、日志、启用方式）原样保留；不禁用 audit，不加 profile unit。

```diff
-Wants=daily-stock-analysis.service tradingagents-cn.service hermes-gateway.service
-After=daily-stock-analysis.service tradingagents-cn.service hermes-gateway.service
+Wants=daily-stock-analysis.service hermes-gateway.service
+After=daily-stock-analysis.service hermes-gateway.service
```

## 7. 操作、停止与回退边界（主控另行，非工程卡）

1. 独立 Validate 通过后，主控按已批范围核准本轮前像并保存原 unit、启用/运行状态、对应探针/测试/schema 版本。两项探针就位后对照 §6；同时核原件差异及 `systemctl --user show yquant-boot-readiness-audit.service -p Wants -p After` 生效视图，相关依赖只余 DSA、共享 Gateway，允许系统隐式项。缺读回、前像漂移或仍会回拉则停手。工程卡不应用或重载。
2. 不早于 **2026-12-31 19:30 北京时间** 申万同步任务结束；主控核当日业务日期、申万一级真实入库去重代码集合与预期 31 个代码完全相等。到点、日志成功、相同行数或旧数据均不足。缺证、在途分析/同步、依赖未解除都不停止或禁用，不自动补数。
3. 按 SPEC §5.3 引用的停服影响报告 §1–§3 复核 unit、PID/cgroup、8000/3000/3001/5173 端口与连接。归属不清或涉及无关进程即停手。只由主控按授权停止并禁用 `tradingagents-cn.service`，不删除、不 mask、不清库、不动其他服务。核 inactive/disabled、原进程与监听消失、无 audit 回拉，分别核 DSA、共享进程及两路，记录既存降级。TA-CN 界面、股票池入口与内置增量任务会中断；历史可读不等于新鲜，不自动换源。
4. 异常即停并记实态，不循环重试。工程回退按本轮前像配套恢复三文件；旧探针会重查 TA-CN，其失败不是启动指令。恢复依赖、启用或启动可能恢复调度与写入，须有对应批准且端口安全；只恢复本轮 audit 原件和原启用/运行状态，再核文件与生效依赖、前后端及股票池只读入口。不得套用 015 迁移前双 unit 备份；进程恢复不证明数据补齐。

## 8. 实现顺序与离线验收

### 8.1 入口、隔离和记录

先在既有测试固定 §8.2 的正反例，再分开选择/派发，接共享 round 和投影，最后同步报告 schema 与写者。按 SPEC-10-015 F-CON-3 的既有入口，在项目根执行（后续 T3 自测与 T4 独验各自记录，T2 不运行）：

```sh
env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy .venv/bin/python -m pytest scripts/service_readiness/tests/ -q
```

复用 `monkeypatch`、`tmp_path`、`capsys`、轮次 spy 与可控单调时钟。替换 subprocess、proc/stat、cgroup、状态路径、boot_id 和报告根，不碰真实状态或服务；测试用现有项目环境的 `jsonschema.Draft7Validator` 校验实际 schema 与输出，不新增运行依赖。`main(argv)` 穿过原解析、调度、判定和投影，分别记录返回值或参数错误 SystemExit 与 pytest 原生退出码，不把模拟 argv 称为宿主实跑。记录候选、参数、命令/轮次/读取次数、时间线、逐路末态和未测范围；独验不复用历史迁移通过结论。

### 8.2 最小可证伪矩阵（全部为预期）

| 对应 SPEC §6 | 场景与断言 |
|---|---|
| S-001/002/002a、B-002a/b | 两个真实入口参数与 2/2/3 夹具分测；主败备成、双非 200、空状态、PID/监听/cgroup 不符。模拟 14s 后第 16s 成功；另测第六轮未到期仍 starting、24s 无新 round/子命令、恰好完成成功优先、达 N 只一次 failed、未达最终 starting。保留 :161–179 的 round spy，不以底层命令总数替代 |
| S-003/004、V-001/005/006 | 原 audit argv 只得字面集合 `{DSA, hermes-gateway}`，双好 0，无报告；拦截任何 TA-CN 派发、命令或 URL。显式 TA-CN 覆盖正常、辅助超时例外、降级、停服失败。核 curl `-q --noproxy '*'`、本机只读 GET、无写库/外发/交易/同步/控制服务；静态比对 §6 两行，生效视图另验 |
| S-005/007 | `--all`、整体单项各用不同的双路时间戳，若二次采集则返回另一身份/快照；在真实 round 下 spy active、MainPID、ps、stat、文件读和解析各一次，journal ≤1，首轮 count=1。别名各测正反，仅本路决定结论，名称与字段不变 |
| S-006、B-003 | 从同轮双好逐一变异 §3.2 全部错误，两个方向互换；单坏不污染好路，双错细节并存，摘要保持顺序。含同 PID 旧 ticks、旧 PID 加断线、裸键、错归属、根冲突、非法时间与恶意长串。文件错两路同因且不重读；journal 正反、旧 boot、超时均不改结论，stdout/stderr/报告无原文 |
| B-002/004 | inactive、空/零 PID（无 ps）、死亡、stat 缺失或截短、comm 含空格和括号；文件即便报好也不能覆盖进程失败。原 audit 连续 6 次 starting 转 failed、退出 1；夹入 degraded 则清零。两键轮流好、切 PID 或复用 PID 换代，整轮重取；第 7 轮才双好则 ready，否则持续缺证到期 degraded、退出 0；截止仍 starting 则 failed，不增 count |
| B-001/005 | 受控阻塞与慢命令，分验 24/80s 并行、120s 单项、命令和 sleep 裁剪、统一 2s 宽限与超限 10 无部分报告。注入末态组合验证 1 优先于 2、单独非 degraded 的 total_timeout 为 2、仅 degraded 为 0；互斥冲突、非 24、非法范围退出 3 |
| V-002/003 | 双好、单坏、进程失败及 DSA 最终 starting：逐字段比末行与报告，耗时取最大。合法新旧正控、重名/混排/缺项/多键/计数零或 bool/通道矛盾反控；同 boot 高耗时旧四项、旧成功新失败、损坏旧件均不可混入；合法旧档也不能作为候选写入 |
| V-004 | 各单项合法路径告警跳过，非法路径/缺参退出 3。锁忙测试改用完整合法候选以抵达锁，验证 2s；无效候选、写入/替换失败核原件字节、告警和主退出不变。两个相同 boot、结果不同的并发写者只能留下其中一整份 |

`test_all_boot_budget` 原 `stale/recover/both/slow/failed/alternate` 分支改在共享轮次输入注入，逐行断言，不再与实现常量自比。将旧默认 TA-CN 慢路径移至显式测试；保留单 unit、单路错误、journal 选择器、预算和锁竞争断言。单路正控须补本轮启动 ticks，否则断线用例会提前止于身份缺证。DSA 夹具按命令给出真实格式的模拟响应，按事件推进假时钟，避免 :338–425,503–631 的固定读时序列因新增耗时读数错位；内部缩短窗口的用例不代替 24s CLI 验证。上述验证不替代真实冷启动、飞书收发、数据连续性或主控停服核验。
