# SPEC-10-015：Hermes 网关多路复用迁移验收契约

| 项 | 值 |
|---|---|
| 状态 | 已冻结 |
| 作者 | YQuant-Principal |
| 创建日期 | 2026-10-28 |
| 最后更新 | 2026-12-31 |
| 版本号 | V1.2 |
| 来源RFC | RFC-10-015-gateway-multiplex-migration-acceptance（V1.2） |
| 目标模块 | 10_infra（基础设施 / 服务治理） |
| 适配Agent | YQuant-Test-Engineer（独立验证）；实现侧零代码，无 Developer 适配 |

关联文档：
- [RFC V1.2](../../rfc/10_infra/RFC-10-015-gateway-multiplex-migration-acceptance.md) D3
- [DESIGN V1.2](../../design/10_infra/DESIGN-10-015-gateway-multiplex-migration-acceptance.md)（历史证据，本轮未同步，待 T2）

---

## 版本历史

| 版本号 | 日期 | 更新内容 | 负责人 |
|---|---|---|---|
| V1.0 | 2026-10-28 | 初始创建：双层就绪判定（F-GWY-1~7）、journal 辅证降级（F-JRN-1）、冷启动 audit unit 引用（F-AUD-1~2）、六项验收标准（F-ACC-a~f）、回归基线记录要求（F-REG-1）、强制约束（F-CON-1~4）；显式声明对 SPEC-10-010 §4.3 / §3.2.3 / §3.2.4 的取代关系 | YQuant-Principal |
| V1.1 | 2026-10-28 | T3 修复：F-JRN-1 外发契约修正——journal 命中 `P-GWY-3J` 只被计算、不写入任何输出字段；`platform_evidence` 唯一来源为 `gateway_state.json` 条目 `updated_at` 经有界脱敏 | YQuant-Principal |
| V1.2 | 2026-12-31 | §1、§2.1、§2.3、§2.5–§2.6：后续两主项巡检回归 010 V0.4，迁移验收证据不变 | YQuant-Principal |

---

## 1. 与 SPEC-10-010 的关系（取代声明）

**历史**：2026-10 迁移后，本文件 §2.1–§2.2 的 F-GWY / F-JRN 取代旧 SPEC-10-010 V0.3 §3.2.3、§3.2.4、§4.3 的双 unit 与 journal 判定。该覆盖不延伸到新版本。

**后续巡检**：按 [RFC-10-010 V0.4](../../rfc/10_infra/RFC-10-010-service-readiness-and-cold-start-governance.md) §1 和 [SPEC-10-010 V0.4](SPEC-10-010-service-readiness-and-cold-start-governance.md) §3–§6。由后者取代本文件旧双 service 独立采样与汇总、F-AUD-1 的 TA-CN 依赖、F-REG-1 对本轮的范围及 §2.6 四项预期。保留单 unit、精确命名、先验写者、journal 仅辅证、文件与生效视图一致等约束。历史 F-ACC-a~f、迁移结论和遗留不转签，也不要求本次重跑。

---

## 2. 功能规格

### 2.1 双层就绪判定（gateway service）

下表保留迁移时单通道判据。后续 `gw-yquant`、`gw-yinglong` 仅为历史标识和手动别名。F-GWY-1/2 每轮共享一次；F-GWY-3/4/6/7 用同一快照分键校验，另验本轮启动身份。F-GWY-5 是单路判定，不可用一路成功代表整体；两路同轮均通过才使 `hermes-gateway` ready。F-JRN-1 的证据来源约束作用于各自通道，聚合不共用一条证据。

| 编号 | 行为 | 输入 | 输出 | 错误边界 |
|---|---|---|---|---|
| F-GWY-1 | unit 层判定：目标 unit 必须处于 active | `systemctl --user is-active --quiet hermes-gateway.service` | exit 0 → unit 层 PASS；计入状态机 P-GWY-1 | 非 active（inactive/failed/activating）→ unit 层 FAIL，服务进入 `starting` |
| F-GWY-2 | unit 层判定：MainPID 必须存在且存活 | `systemctl --user show -p MainPID hermes-gateway.service --value` + `ps -p <pid>` | PID 非 0 且 `ps` exit 0 → PASS；计入状态机 P-GWY-2 | PID=0 / 空 / 非数字 → `no_main_pid`；`ps` 非零 → `pid_dead` |
| F-GWY-3 | profile 层判定：`~/.hermes/gateway_state.json` 的 `platforms["<profile>:feishu"].state == "connected"` | 读 gateway_state.json | 条件成立 → profile 层 PASS；计入状态机 P-GWY-3 | 文件缺失/不可读/JSON 非法 → `gateway_state_missing` / `gateway_state_unreadable` / `gateway_state_invalid_json`，profile 层 FAIL（判无证据，不抛异常） |
| F-GWY-4 | 陈旧防护：`platforms["<profile>:feishu"].writer_pid` 必须等于当前 `hermes-gateway.service` 的 MainPID | 同上状态文件条目 + F-GWY-2 的 MainPID | `writer_pid == MainPID` → 证据新鲜 | `writer_pid` 缺失 / 非正整数 / 不等于 MainPID → `platform_writer_pid_missing` / `platform_writer_pid_invalid` / `platform_state_stale`；陈旧记录一律判**无证据**（unknown），绝不判 connected |
| F-GWY-5 | 就绪裁决：`status=ready` ⇔ unit 层 PASS（F-GWY-1 且 F-GWY-2）且 profile 层 PASS（F-GWY-3 且 F-GWY-4） | 各层结果 | `{status: "ready", platform_connected: "confirmed_at_boot"}` | 任一层 FAIL 但 unit 层 PASS → `degraded` / `unknown`；unit 层 FAIL → `starting`（超时后 failed） |
| F-GWY-6 | 陈旧防护优先序：先验 `writer_pid`，后验 `state` 字段 | 同 F-GWY-3/4 | 陈旧时直接判无证据，不读 `state` 值 | 若先读 `state` 后验 PID，会把陈旧 `connected` 误判在线；实现必须保持先 PID 后 state 的顺序（readiness_probe.py `probe_gwy_p3` 实际顺序） |
| F-GWY-7 | 状态文件读取是唯一 per-profile 事实源；不新增其他归因机制 | — | — | 禁止用 journal、进程参数扫描或其他启发式替代 profile 层判定 |

### 2.2 journal 辅证（降级）

| 编号 | 行为 | 输入 | 输出 | 错误边界 |
|---|---|---|---|---|
| F-JRN-1 | unit journal 的 `connected` 匹配仅作辅证：命中行经脱敏（时间戳 + 有界类别）构成 `P-GWY-3J`，**只被计算、不写入任何输出字段**；journal 命中既不是 per-profile 判决的依据，也不是 `platform_evidence` 的来源——`platform_evidence` 是 `gateway_state.json` 条目 `platforms["<profile>:feishu"].updated_at` 经有界脱敏的字符串（含 profile 名，128 字上限）；journal 不参与 per-profile 判决，不得使 ready/degraded 翻转 | `journalctl --since=@<unit_active_ts> _SYSTEMD_USER_UNIT=hermes-gateway.service` | 无对外输出字段（`P-GWY-3J` 仅内部计算）；`platform_evidence` 由 F-GWY-3 路径产出，journal 缺失不影响 F-GWY-5 裁决 | journal 不可读/超时 → 仅影响内部辅证计算（无输出字段受影响）；单 unit journal 无法区分 profile，任何试图以 journal 判定单 profile 就绪的实现均违反本契约 |

### 2.3 冷启动 audit unit 引用

| 编号 | 行为 | 输入 | 输出 | 错误边界 |
|---|---|---|---|---|
| F-AUD-1 | `~/.config/systemd/user/yquant-boot-readiness-audit.service` 的 `Wants=` 与 `After=` 各仅移除 `tradingagents-cn.service` | 读 unit 文件 | 两行均保留 `daily-stock-analysis.service hermes-gateway.service` | 残留 TA-CN、旧 profile unit 或删除其他依赖均 FAIL；迁移时原值见历史 Design §3 |
| F-AUD-2 | systemd 运行时视图与文件一致 | `systemctl --user show yquant-boot-readiness-audit.service -p Wants -p After` | 按 010 §5.2 比较相关依赖，不要求隐式项或顺序逐字相同 | 不一致 → 判 FAIL（未 `daemon-reload` 或文件被回退）；本契约只读验证，不授权执行 `daemon-reload` |

### 2.4 六项验收标准（历史迁移专用）

判定所需实测证据（命令 + 实际读数）由 Design §4 承载；本节定义可测标准。
T1 自测与 T2 独立验证必须分开标注来源（见 F-CON-3）。

| 编号 | 验收项 | 通过标准 |
|---|---|---|
| F-ACC-a | default unit + 8 profiles | `systemctl --user show hermes-gateway.service` → `ActiveState=active` 且 `MainPID != 0`；`gateway_state.json` `served_profiles` 恰含 `default, yinglong, yinglongdesigner, yquant, yquantdeveloper, yquantprincipal, yquantreviewer, yquanttester` 共 8 个 |
| F-ACC-b | 双 bot 在线、不串号 | `platforms["yquant:feishu"]` 与 `platforms["yinglong:feishu"]` 均 `state=connected` 且 `writer_pid` = 当前 MainPID；两 profile 各自凭据调用 `bot/v3/info` 返回的 app_id 互不相同（凭据与 app_id 值不得写入任何文档） |
| F-ACC-c | 知识卡片真实点击 E2E | 真实点击「详情」「下一条」后：handler 经 `subprocess.run([sys.executable, handler])` 真实执行；产生导航 JSON（含 `issued_at`/`expires_at`/`entry_ref`/`binding_integrity`）；`review_v2/receipts.jsonl` 新增 txn 且 `action=defer`/`state=deferred`；origin-card-update 映射同步更新；无 `knowledge card handler failed` 告警、无红卡降级 |
| F-ACC-d | 代理 + 真实模型调用 | 网关进程 environ 含 6 个 proxy 变量；api.openai.com 经代理返回 401（到达鉴权层）、example.com 经代理 200、api.minimaxi.com 经 NO_PROXY 直连；yinglong 与 yquant 两侧 `hermes -p <profile> -m gpt-6.1-sol -z …` 真实调用各一次成功（exit 0） |
| F-ACC-e | cron 数量 | `~/.hermes/profiles/yquant/cron/jobs.json` → total=6, enabled=6；`~/.hermes/profiles/yinglong/cron/jobs.json` → total=2, enabled=2 |
| F-ACC-f | WSL 真冷启动 | 重启前后 `/proc/sys/kernel/random/boot_id` 变化（真冷启动，非保活挂住的假重启）；冷启动时序：boot → 双 bot WS connected ≤ 90 秒（实测 85 秒，无 3 分钟盲区）；boot-readiness audit `Result=success` exit 0；journal 唯一 "lock" 命中为 Kafka 客户端无害重试，无 Kanban/systemd 抢锁 |

### 2.5 回归基线记录要求

下表为原迁移全量基线。此次不改拓扑、代理或模型；本轮 F-REG-1 按 010 §6 记录两项输出、共享身份与双路归属、时限、消费者及反例，未实测的宿主时序不作结论。沿用历史基线作对照，不触发外呼、重启或配置复查。

| 编号 | 行为 | 要求 |
|---|---|---|
| F-REG-1 | 每次涉及 gateway 拓扑或 readiness 探针的变更后，必须记录可复现回归基线 | 至少含：冷启动时序（关键节点时间戳）、unit 状态（ActiveState/MainPID）、`gateway_state.json` 结构（served_profiles + 双 platform 条目）、代理路由（proxy 变量数、直连/代理分流各一例）、模型 fallback 链、探针 `--all` 输出。基线格式参照本卡 Design §5 |

### 2.6 探针实测命令（只读，零副作用）

```
python3 scripts/service_readiness/readiness_probe.py --all --timeout 5 --interval 5 --max-retries 2
```

历史迁移预期为四服务 ready、exit 0；上例是归档参数，非现行 unit 参数。新 `--all` 成功样例只有 DSA 与 hermes-gateway 两主项 ready，双通道同轮确认；仅凭 exit 0 不足。无 `--report` 不写聚合文件。

---

## 3. 强制约束

| 编号 | 约束 |
|---|---|
| F-CON-1 | 零副作用：验收与回归动作只允许读命令（`systemctl --user show`、`journalctl`、读 JSON 文件、探针不带 `--report`）；禁止服务重启/停止、systemd 写操作、生产数据库写入、真实模型调用（配额消耗类证据只允许引用既有一次性实测） |
| F-CON-2 | 只读优先：能读文件/`show` 的不得用写操作验证；`daemon-reload`、`restart` 等不在本契约授权内 |
| F-CON-3 | 区分 T1 自测与 T2 独立验证：引用测试输出必须标注来源；pytest 全集命令固定为 `env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy .venv/bin/python -m pytest scripts/service_readiness/tests/ -q`（默认解释器无 pytest 会 exit 1；带代理变量会污染代理作用域测试）。T1 首次 run 3316 iteration budget 超时的记录不得追认为成功 |
| F-CON-4 | 凭据红线：bot token、app_id 明文、代理凭据一律不得写入文档；app_id 只允许以「两个互不相同」的脱敏形式描述。数字必须来自实测，不得编造 |

---

## 4. 依赖与引用

- 来源：RFC-10-015（V1.2）
- 关联 Design：DESIGN-10-015（V1.2，历史实测证据）
- 历史取代与现行 SPEC-10-010 V0.4 适用范围见 §1。
- 引用实现：`scripts/service_readiness/readiness_probe.py`（commit `15238e4`）、
  `scripts/service_readiness/tests/test_readiness_probe.py`
- 引用本机配置（只读）：`~/.config/systemd/user/yquant-boot-readiness-audit.service`、
  `~/.hermes/gateway_state.json`、`~/.hermes/profiles/{yquant,yinglong}/cron/jobs.json`

---

## 版本记录

V1.0（2026-10-28）：初始创建（事后归档）。取代声明仅覆盖 010 的 gateway 探针相关章节；
全部数字来自实测，凭据零写入。

V1.1（2026-10-28）：T3 修复（Kanban t_368a7769）。F-JRN-1 修正外发契约：journal 命中
（`P-GWY-3J`）只被内部计算、不写入任何输出字段；`platform_evidence` 的唯一来源是
`gateway_state.json` 条目 `platforms["<profile>:feishu"].updated_at` 经有界脱敏的字符串
（含 profile 名，128 字上限）。判定语义不变（F-GWY-5 不受影响）。

V1.2（2026-12-31）：仅调整后续巡检适用范围与互引，不重写迁移实测。
