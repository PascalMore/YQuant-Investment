# SPEC-10-010：冷启动 Readiness 与无副作用依赖等待治理

## 元数据

| 项 | 值 |
|---|---|
| 状态 | Draft |
| 作者 | YQuant-Principal |
| 创建日期 | 2026-07-26 |
| 最后更新 | 2026-12-31 |
| 版本号 | V0.4 |
| 来源 RFC | [RFC-10-010 V0.4](../../rfc/10_infra/RFC-10-010-service-readiness-and-cold-start-governance.md) §1、§4–§6、§9 |
| 目标模块 | 10_infra（基础设施 / 服务治理） |
| 适配 Agent | yquantdeveloper、yquantreviewer（独立 Validate） |

---

## 版本历史

| 版本号 | 日期 | 更新内容 | 负责人 |
|---|---|---|---|
| V0.1 | 2026-07-26 | 初始创建：定义四项服务只读 probe 契约、A+B allowlist、状态输出 JSON schema、platform_connected 匹配规则、冷启动验收记录 schema、测试矩阵与零副作用规则 | YQuant-Principal |
| V0.2 | 2026-07-27 | T2.1 修订：将 DSA probe 端口从 8000 校正为 8888（§3.2.1），与 live systemd/ss/curl 证据对齐。确凿证据：DSA PID 272 监听 127.0.0.1:8888，8000 为 TA-CN PID 366 | YQuant-Principal |
| V0.3 | 2026-07-27 | T1 冷启动窗口修订：为 DSA 固化 `14s + 10s = 24s` 有限预算、预算内 `starting` 与预算耗尽后的连续失败裁决；限定后续 Design 的服务特定参数 allowlist | YQuant-Principal |
| V0.4 | 2026-12-31 | §1–§8：默认两主项与显式诊断分离，同轮双通道、报告新旧隔离、原 audit 两行依赖与可逆停服边界 | YQuant-Principal |

## 1. 需求摘要

默认 `--all` 恰好两个主项：`DSA` 和 `hermes-gateway`。后者包含一个共享进程与 `yquant:feishu`、`yinglong:feishu` 两个独立结果。不把通道计作进程，也不在输出前才合并两个独立观察。

**取代**：本版 §3–§6 替换本文件原四项、分 unit、journal 判定、TA-CN 启动候选与相关验收；按 [SPEC-10-015 V1.2](SPEC-10-015-gateway-multiplex-migration-acceptance.md) §1，旧覆盖止于历史 V0.3。迁移已完成，不重做。初始 `72c727c` 的 `readiness_probe.py:44–69,401–446,695–726,1261–1263,1316–1344` 已共用 unit 名，却仍将 CLI 可选项当作默认全集、按 profile 分别读状态并只验 writer PID；`:1129–1175` 同 boot 合并可能带入旧目标。以下是修订目标，不是已部署事实。

---

## 2. 范围

### 2.1 In Scope

- `--all`：两主项独立、有界并发；不查询 TA-CN unit、端口或 HTTP，不建对应任务、占位或跳过行，不计入等待、失败和退出。
- `--service`：保留 `DSA`、`TA-CN` 和两个历史别名，允许 `hermes-gateway` 诊断整体。显式诊断不改变默认集合。无参不隐式执行巡检。
- 更新原 ndJSON、可选聚合报告及回归断言；定义主控另行操作的依赖差异、前提、验证和回退。

### 2.2 Out of Scope

- [ ] T1 只修订契约；T2 同步设计，不直接修改脚本或 systemd 配置。
- [ ] 不在本次实现验收记录生成器。
- [ ] 不改 TA-CN 启停脚本，不接管数据、调度、交易或外发。新智能投研量化金融 Agent App 未定；Vibe-Trading、OpenAlice 等仅为候选，无默认替代，不加入启动、检查、数据路由或部署，不新增选型任务，也不以选型为退役或巡检前提。
- [ ] 不在本次引入第三方依赖（probe 使用 stdlib + `curl`/`systemctl`/`journalctl` 等已有工具）。
- [ ] 不在本次修改任何现有代码或运行配置。
- [ ] 不在本次新增 systemd timer、cron 或其他调度入口。
- [ ] 不在本次修改 Hermes core、profile config、MongoDB schema、统一数据层、策略、风控、组合、交易执行。

---

## 3. 功能规格

### 3.1 readiness 统一状态模型

| 编号 | 行为 | 输入 | 输出 | 错误/边界 |
|---|---|---|---|---|
| R-001 | 进程未就绪 | 含 inactive、PID 无效或死亡 | starting，保留原因 | 不能因非 active 跳过本项 |
| R-002 | 满足对应完整判据 | 同轮证据 | ready，立即结束该项 | 不等待另一项才报告，不复用较早轮的连接 |
| R-003 | 单次检查超时 | 受剩余预算约束 | 按失败层次保留具体错误 | journal 除外；不重置截止时间 |
| R-004 | 非 DSA 截止 | 最新状态 starting | failed；有具体原因则保留，否则 total_timeout | 不增加计数，不发起新一轮 |
| R-004a | Gateway 截止 | 进程正常，至少一条所查通道不通过 | degraded / unknown，保留逐路错误 | 不伪造进程失败；单独 degraded 退出 0 |
| R-004b | DSA 冷启动预算 | 从本次 DSA 观察开始计时：`14s` 已测 API-ready 时间 + `10s` 显式安全余量 | 窗口内未就绪为 starting，首次满足判据立即 ready | 24 秒为固定、有限预算；预算内禁止因 `consecutive_failures` 输出 `failed`；不得无限等待 |
| R-005 | 进程正常但通道缺证 | 一路或两路异常 | degraded，清零连续 starting 计数，固定间隔重试 | 可超过 N 轮，直到同轮全好、进程失败或截止；TA-CN 显式 degraded 则直接结束 |
| R-006 | 连续 starting 达 N | N 为本次 `--max-retries`，首轮计入 | 非 DSA 立即 failed（保留原因） | DSA 仅到期裁决；任一健康备选成功仍需 P-DSA-3/4 |

### 3.2 各服务只读 probe 契约

#### 3.2.1 DSA（`daily-stock-analysis.service`）

| 编号 | 检查项 | 方式 | 成功条件 | 降级条件 (degraded) | 失败条件 (failed) |
|---|---|---|---|---|---|
| P-DSA-1 | HTTP health check | `curl -sf -o /dev/null --max-time 10 http://127.0.0.1:8888/health` | HTTP 200 | — | 非 200 或超时 |
| P-DSA-2 | HTTP API health check (备选) | `curl -sf -o /dev/null --max-time 10 http://127.0.0.1:8888/api/health` | HTTP 200 | — | 非 200 或超时 |
| P-DSA-3 | PID 存活 | `ps -p "$(systemctl --user show -p MainPID daily-stock-analysis.service --value)"` | exit 0 (running) | — | 非零 (not running) |
| P-DSA-4 | MainPID / port / cgroup 一致性 | 只读比对 unit MainPID、`:8888` 监听 PID 与该 unit cgroup 成员 | 三者归属同一 DSA unit；不接受仅端口存在或仅 PID 存活 | — | 监听 PID 不等于 MainPID 或不属于该 unit cgroup |

**readiness 判定条件**：
- ready ← (P-DSA-1 或 P-DSA-2 PASS) AND P-DSA-3 PASS AND P-DSA-4 PASS
- failed ← 预算耗尽、仍不满足 ready 且连续失败达 N，三者缺一不可
- degraded ← 不适用（DSA 无可区分降级条件）

**platform_connected**：不适用（DSA 不连接外部消息平台）。

**DSA 冷启动窗口与状态转换（强制）**：

| 阶段 | 条件 | 必须输出/行为 |
|---|---|---|
| 窗口内 | `0 ≤ elapsed_seconds < 24` 且未满足 ready | `status=starting`；记录最后一次 `probe_error` 与累计 `probe_count`；即使达到连续失败上限也继续固定间隔的只读 probe |
| 窗口内成功 | `elapsed_seconds < 24` 且 `(P-DSA-1 OR P-DSA-2) PASS AND P-DSA-3 PASS`，并确认 MainPID、`127.0.0.1:8888` 监听者与该 unit cgroup 一致 | `status=ready`，停止本次 probe |
| 窗口耗尽 | `elapsed_seconds ≥ 24` 且未满足 ready | 不启动新轮；按已累计连续失败数，达到 N 才输出一次 failed，否则最终 starting；均保留最后错误并结束 |

`24` 秒严格为已测 API-ready 边界 `14` 秒加安全余量 `10` 秒。两种入口均从本次开始观察 DSA 的单调时刻起算；仅 P-DSA-1 失败时走 P-DSA-2。保留现有排程上限，轮次用尽只能等到期，不能提前失败；到期前开始且恰在截止完成的成功轮优先 ready。

#### 3.2.2 TA-CN（`tradingagents-cn.service`，仅显式 `--service TA-CN`）

| 编号 | 检查项 | 方式 | 成功条件 | 降级条件 (degraded) | 失败条件 (failed) |
|---|---|---|---|---|---|
| P-TACN-1 | TCP 端口检查 | `ss -tlnp` 检查 `:8000` | 已监听 | — | 未监听 |
| P-TACN-2 | HTTP readyz | `curl -sf -o /dev/null --max-time 10 http://localhost:8000/api/readyz` | HTTP 200 | — | 非 200 或超时 |
| P-TACN-3 | HTTP health | `curl -sf --max-time 10 http://localhost:8000/api/health` | 返回 JSON 中 `success` 为 true | 解析成功但未确认 true，记 `success_false`，按下方组合裁决 | 请求或解析失败，超时例外见下 |
| P-TACN-4 | PID 存活 | `ps -p "$(systemctl --user show -p MainPID tradingagents-cn.service --value)"` | exit 0 (running) | — | 非零 |

**readiness 判定条件**：
- ready ← P-TACN-1、2、4 均 PASS，且 P-TACN-3 PASS 或其错误码为 `timeout`。
- degraded ← P-TACN-1、4 均 PASS，P-TACN-2 FAIL 且 P-TACN-3 错误码为 `success_false`。
- 其余为 starting，依 R-004/R-006 有界收束，不启动或恢复 TA-CN。

**platform_connected**：不适用（TA-CN 是 Web API 服务）。

#### 3.2.3 Hermes Gateway：一次共享观察

每个真实轮次，P-GWY-1 只取一次 `hermes-gateway.service` 的 active 结果；P-GWY-2 只解析一次 MainPID（正整数）、检查一次其存活和当前启动身份。无有效 PID 不调用存活检查。共享层不通过时以进程错误为主，两路均无可确认连接，按 R-001/004/006；允许短路不读状态。不能因状态文件看似正常而提升进程判定。

进程正常时，P-GWY-3 仅读取并解析一次根 `~/.hermes/gateway_state.json`，两路各按 §4.3 独立判定。失败也不得为另一路重读；P-GWY-3J 最多一次。每次重试重新采集整轮，包括先前成功的一路；PID 或启动身份变化时禁止继承旧证据。一次快照表示同轮共享输入，不承诺 OS 与文件的跨源原子性；可见冲突不得判 ready。

#### 3.2.4 聚合与别名

- `hermes-gateway`：进程通过 **且** 两键本轮均确认 → ready / confirmed_at_boot；进程通过但任一未确认 → degraded / unknown；进程未通过 → starting 或 failed，顶层连接为 null。保留两份通道结果，不取最好一路，也不将缺证等同进程退出。
- `gw-yquant` → `yquant:feishu`，`gw-yinglong` → `yinglong:feishu`。显式别名复用相同判据和重试，只要求所选一路，stdout 保留原 `service`、单路连接、证据与错误字段，不发另一项。别名不再指向独立 unit。

#### 3.2.5 探针执行与退出（保持既有语义）

- `--all` 与 `--service NAME` 必选且互斥。保留 `--timeout`（秒，默认 10，范围 (0,10]）、`--interval`（秒，默认 5，非负）、`--max-retries`（默认 3，整数 ≥1）、`--dsa-budget-seconds`（仅 24）、`--boot-id`、`--report`。实际 audit 参数见 §5.1，不将其当 CLI 默认值。
- `--all` 自派发前共用单调 **80s** 观察截止，DSA 独立 **24s**；二者不串行。非 DSA 单项仍为 120s。每次命令上限 10s，GET 另受 timeout 限制；命令和固定等待均裁到剩余时间。截止不增轮、不重置预算；保留观察线程最多 2s 收尾宽限，不作为补探时间，不无限 join，留足 90s 外限余量。
- `readiness_probe.py:1339–1368` 的退出优先序：参数非法 → **3**；内部异常（含观察线程超出宽限）→ **10**；有末态 failed → **1**；否则存在非 degraded 且 `probe_error=total_timeout` → **2**；其余 → **0**（包括单纯 degraded、DSA 到期不足阈值且无上述超时标记）。保留具体错误优先，不为触发 2 改写错误。退出 0 不等于全部 ready；报告写入失败仅告警。

---

## 4. 数据与接口契约

### 4.1 readiness 状态输出（ndJSON）

每行是一个主项的一次观察或截止裁决，行间顺序不固定。消费本次调用内各 `service` 最后一行，不能数行推断目标数。`probe_count` 从 1 起，每真实轮加 1，截止或同轮转 failed 不加；Gateway 两路共用该计数及耗时。以下公共字段均必需，另按 `service` 强制附加本节定义的结构。

```json
{
  "$schema": "https://json-schema.org/draft-07/schema#",
  "title": "ServiceReadinessStatus",
  "type": "object",
  "required": ["service", "status", "probe", "probe_http_status", "probe_error", "probe_count", "elapsed_seconds", "platform_connected", "platform_evidence", "side_effect_free"],
  "properties": {
    "service": {
      "type": "string",
      "enum": ["DSA", "hermes-gateway", "TA-CN", "gw-yquant", "gw-yinglong"],
      "description": "服务标识"
    },
    "status": {
      "type": "string",
      "enum": ["starting", "ready", "degraded", "failed"],
      "description": "当前 readiness 状态"
    },
    "probe": {
      "type": "string",
      "description": "最后一次 probe 的目标 URL 或检查名称"
    },
    "probe_http_status": {
      "type": ["integer", "null"],
      "description": "HTTP probe 的状态码，非 HTTP probe 时为 null"
    },
    "probe_error": {
      "type": ["string", "null"],
      "description": "最后一次 probe 的错误信息，无错误时为 null"
    },
    "probe_count": {
      "type": "integer",
      "minimum": 1,
      "description": "从 starting 到当前状态的总 probe 次数"
    },
    "elapsed_seconds": {
      "type": "number",
      "minimum": 0,
      "description": "从本项观察开始到本次状态的耗时（秒）"
    },
    "platform_connected": {
      "type": ["string", "null"],
      "enum": ["confirmed_at_boot", "unknown", null],
      "description": "Gateway 连接证据状态（仅 Gateway 适用）"
    },
    "platform_evidence": {
      "type": ["string", "null"],
      "description": "单路确认的脱敏 updated_at 证据；非 Gateway 与整体 Gateway 均为 null"
    },
    "side_effect_free": {
      "type": "boolean",
      "const": true,
      "description": "标识本探针路径是否为无副作用。必须为 true。"
    }
  }
}
```

仅 `service=hermes-gateway`（含非 ready）必须另有以下两个对象，字段均必需，不接受额外键：

| 路径 | 类型及约束 |
|---|---|
| `process` | `active`、`alive` 为布尔值或 null（未能判定）；`main_pid` 为正整数或 null；`error` 为进程错误码或 null。仅 active、alive 均 true、PID 有效且启动身份可核时通过，error 为 null；否则保留 `inactive`、`no_main_pid`、`pid_dead`、`process_identity_unknown` 或具体命令错误。 |
| `channels` | 固定且仅两个对象键：`yquant:feishu`、`yinglong:feishu`，即使未取到记录也不得省略。 |
| `channels[key]` | `platform_connected` 为 `confirmed_at_boot` 或 `unknown`；`platform_evidence` 为 §4.3 的字符串或 null；`error` 为该路错误码或 null。确认时无错；未确认时证据 null、原因非空；共享进程失败时均 unknown、`error=process_unavailable`。 |

整体 `probe_http_status`、`platform_evidence` 均 null；`probe_error` 优先取共享进程错误，否则按 yquant、yinglong 顺序取首个非空通道错误，全好为 null。两路细节不可被摘要覆盖。别名不带聚合对象，按所选键投影连接与证据，进程失败仍以进程错误优先；DSA、TA-CN 的连接与证据均 null。

### 4.2 冷启动验收记录（Draft-07，双读、单写）

1. `--report` 仍只接受解析后等于项目 `logs/cold-start-report.json` 的路径。仅 `--all --report <canonical>` 可写；未指定 `--report` 不写；`--service … --report <canonical>` 仅 stderr 提示跳过，stdout 和退出不变。错误路径或缺参数退出 3。
2. 新写入仅有 `boot_id`（非空字符串，保留显式覆盖及原缺省来源）、`services`、`total_wait_seconds`（本次两项 `elapsed` 最大值，非负秒）、`side_effect_free=true`。`services` 固定顺序 `[DSA, hermes-gateway]`，各一次。每项仅有 `name/status/probe_count/elapsed/platform_connected/platform_evidence/error/side_effect_free`，Gateway 另必带 §4.1 原样 `process/channels`。从本次末态将 `service/elapsed_seconds/probe_error` 分别映射到 `name/elapsed/error`，其他同名字段原值；不复制 `probe`、`probe_http_status`。DSA 允许 ready、failed、到期不足阈值的 starting；Gateway 允许 ready、degraded、failed。计数正整数且非布尔，状态、原因、脱敏及嵌套一致性同 §3–§4.1。
3. 既有 `cold_start_report_schema.json` 在同一文件中按互斥结构区分新格式与历史格式，不能只放宽数组长度。历史四项只读：`DSA`、`TA-CN`、`gw-yquant`、`gw-yinglong` 各一次，按旧字段约束，不允许新嵌套。下方保留旧字段示意，另沿用原文件的封闭键集与非空 boot_id。拒绝重复、缺项、混排新旧、未知项；历史 L1 零计数日志保留为历史异常，不据此放宽 schema 或伪造计数。
4. 写前只接受完整的新分支；不迁移、不回填旧档。即使同 boot、并发、已有四项或异常旧文件，也不得将旧服务、错误、通道、时间或额外字段带入；锁内整份原子替换，只可能是某次完整新结果。保持目录锁等待上限 2s；候选不合规、锁忙或写失败保留旧文件、stderr 告警，不改变探针主结论。历史日志和另存报告不改写。

**历史四项字段示意（只读；不是新写入 schema）**：

```json
{
  "$schema": "https://json-schema.org/draft-07/schema#",
  "title": "ColdStartReport",
  "type": "object",
  "required": ["boot_id", "services", "total_wait_seconds", "side_effect_free"],
  "properties": {
    "boot_id": {
      "type": "string",
      "description": "冷启动标识，可使用 ISO 时间戳或 UUID"
    },
    "services": {
      "type": "array",
      "minItems": 4,
      "maxItems": 4,
      "items": {
        "type": "object",
        "required": ["name", "status", "probe_count", "elapsed", "side_effect_free"],
        "properties": {
          "name": {
            "type": "string",
            "enum": ["DSA", "TA-CN", "gw-yquant", "gw-yinglong"]
          },

          "status": {
            "type": "string",
            "enum": ["ready", "degraded", "failed"]
          },
          "probe_count": {
            "type": "integer",
            "minimum": 1
          },
          "elapsed": {
            "type": "number",
            "minimum": 0,
            "description": "该服务从 unit active 到确认状态的总耗时（秒）"
          },
          "platform_connected": {
            "type": ["string", "null"],
            "enum": ["confirmed_at_boot", "unknown", null]
          },
          "platform_evidence": {
            "type": ["string", "null"]
          },
          "error": {
            "type": ["string", "null"],
            "description": "如果状态为 failed/degraded，记录原因"
          },
          "side_effect_free": {
            "type": "boolean",
            "const": true
          }
        }
      }
    },
    "total_wait_seconds": {
      "type": "number",
      "minimum": 0,
      "description": "从首个 unit active 到最后一项服务就绪的总耗时（秒）"
    },
    "side_effect_free": {
      "type": "boolean",
      "const": true
    }
  }
}
```

### 4.3 `platform_connected` 证据匹配规则

仅在共享进程通过后，按下列顺序逐键裁决；命中失败即该路 unknown，不因另一键成功而跳过，不把原始不可信值拼入错误。

| 顺序 | 判据 | 失败原因 |
|---|---|---|
| 1 | 根文件可读、合法 JSON 对象，`platforms` 为对象；一次失败适用于全部所查键 | `gateway_state_missing`、`gateway_state_unreadable`、`gateway_state_invalid_json`、`gateway_state_invalid_payload`、`gateway_state_no_platforms` |
| 2 | 只认与目标完全相等的命名键及对象值；裸 `feishu`、其他 profile、其他平台、`served_profiles` 均不能替代。若条目自带归属信息，不得与目标冲突 | 缺键 `platform_not_found`；非对象 `platform_invalid`；归属冲突 `platform_owner_mismatch` |
| 3 | 先验该路 `writer_pid` 为严格正整数（非 bool、非字符串、非浮点）且等于本轮 MainPID；核写者启动身份与该 PID 当前 `start_time` 属同一生命周期，不能只比较两路是否相等 | PID 缺失/非法分别 `platform_writer_pid_missing` / `platform_writer_pid_invalid`；PID 不同或同 PID 不同启动代次 `platform_state_stale`；写者启动身份缺失、非法或不可比 `platform_identity_unknown` |
| 4 | 再验该路 `state` 严格等于 `connected` | 显式非连接 `platform_not_connected`；缺失或类型错误 `platform_state_invalid` |

`start_time` 指可比的进程启动标识，不是连接时间、unit active 时间或文件 mtime。T2 按宿主已核实的写者字段位置与时基绑定本机只读进程身份，不臆造 JSON 键、不要求 Hermes 改格式。不能证明归属时不得只凭 PID、`updated_at`、任意 TTL 或旧轮证据判在线。

全部通过才报 `confirmed_at_boot`（沿用字段名，仅指当前进程连接证据，不承诺消息 E2E）。`platform_evidence` 只允许由本键可用的 `updated_at` 时间戳与固定类别、目标 profile 脱敏生成，最多 128 字；缺失或不合法则 null，不回显原值，也不据此改变连接状态。journal 可按 `_SYSTEMD_USER_UNIT=hermes-gateway.service` 自本次 active 后取内部辅证；命中、缺失、跨 boot、超时均不影响状态、原因或证据，内容不进入任何输出。

### 4.4 zero-side-effect 验证规则

每条 probe 执行前和执行后，必须验证以下断言：

| 断言 | 验证方式 |
|---|---|
| 未执行 POST/PUT/DELETE HTTP 请求 | 审计 probe 脚本中无相关调用 |
| 未操作数据库 | 静态审计与离线调用记录，不查生产库 |
| 未发送飞书/Telegram 消息 | 无相关 API 调用（脚本级审计） |
| 仅允许既有日志输出及显式聚合报告写入 | 离线临时目录核对 §4.2；不得修改网关状态文件 |
| 未执行 `git commit/push/checkout` | 无 git 命令调用 |

---

## 5. 真实消费者、操作边界与回退

### 5.1 现有入口（文件静态基线，非运行验收）

- `/home/pascal/.config/systemd/user/yquant-boot-readiness-audit.service:3–4,7–12,15`：原 oneshot 以 `/usr/bin/python3.12` 调用本项目 `scripts/service_readiness/readiness_probe.py --all --timeout 5 --interval 5 --max-retries 6`，`TimeoutStartSec=90s`，`WantedBy=default.target`。systemd 消费退出码，stdout 追加 `logs/boot-readiness-audit.log`，stderr 进 journal；无 `--report`，不可把磁盘上旧 JSON 当作本次结果。验收按本次追加区间逐项取末行，不跨调用拼接。
- 同目录 `daily-stock-analysis.service:10` 的 `ExecStartPost=-` 实际用 `--service DSA --dsa-budget-seconds 24 --report <canonical>`，未显式传 timeout/interval/retries；保留忽略失败前缀及不写聚合文件的行为。旧 Design 示例的 2/2/3 不是此处的实参。
- 同目录 `tradingagents-cn.service:10` 自身的 `ExecStartPost=-` 使用 `--service TA-CN --report <canonical>`；这是独立启动时的显式调用，不是 audit 默认目标。保留该入口兼容性，不修改或触发该 unit。
- 显式 CLI 使用者消费 ndJSON、退出码及可选报告；仓内定向检索未发现模块外另一个受版本控制的报告解析程序，不保证未知外部解析器兼容。依赖四个顶层名称的读者须按 §4 区分版本，不能从旧日志推断新状态。

### 5.2 原 audit 唯一配置差异（主控另行执行）

两行原值都含 `daily-stock-analysis.service tradingagents-cn.service hermes-gateway.service`。仅去掉中间的 TA-CN；`Wants` 会拉起已 disabled 的服务，`After` 只管排序。目标为：

```ini
Wants=daily-stock-analysis.service hermes-gateway.service
After=daily-stock-analysis.service hermes-gateway.service
```

不改其他行、启用方式、路径、参数和时限，不禁用 audit，不增 profile unit。主控按授权保存原件、启用/运行状态与对应代码版本，核对变更前像；在两项探针就位后核对文件和用户管理器生效依赖（只比相关依赖，允许系统隐式项），不得残留 TA-CN 拉起或排序。无生效读回不称完成；工程卡不应用、重载或控制服务。

### 5.3 TA-CN 可逆退役与回退（不由探针执行）

1. 主控仅在 **2026-12-31 19:30 北京时间** 的任务结束后，以当日业务日期核对申万一级实际入库的去重代码集合与预期 31 个代码完全一致；不以时间已到、成功日志、记录行数或旧数据替代。缺证、缺码、在途分析或同步、依赖未解除均不停止或禁用，不自动补数。
2. 依据 `data/reports/2026-12-31-tacn-stop-impact/report.md` §1–§3，复核原 unit、PID/cgroup 及停止路径可能涉及的 8000、3000、3001、5173 端口与连接；归属不清或涉及无关进程则停手。只由主控按已批范围停止并禁用 `tradingagents-cn.service`，不删除或 mask，不清库、不动其他服务。核验 inactive/disabled、原进程与监听消失、无巡检回拉，分别核对 DSA、共享进程与双通道，不掩盖既存降级。
3. 异常即停止后续操作并记录实际状态。探针、测试和报告 schema 按变更前版本配套回退；旧探针会重新检查 TA-CN，不能把其误报当作启动指令。恢复拉起依赖或启用/启动可能恢复原调度与写入，只能在获相应批准、端口安全后恢复本轮原件及原状态，核对生效依赖、前后端与股票池只读入口。不得用 10-015 迁移前双 unit 备份；恢复进程不证明数据已补齐。

### 5.4 后续实现范围（非 T1 写权限）

| 既有路径 | 本次差异 |
|---|---|
| `scripts/service_readiness/readiness_probe.py` | 分离默认与显式集合；单轮共享、逐键判定、ndJSON 与报告投影、隔离旧合并、修正四项提示 |
| `scripts/service_readiness/cold_start_report_schema.json` | §4.2 互斥读分支和新写约束，不是数据库 schema |
| `scripts/service_readiness/tests/test_readiness_probe.py` | §6 离线回归，重定向旧四项断言，保留手动诊断与历史样本 |

### 5.4.1 DSA 冷启动窗口的最小实现参数 allowlist

下表保留 DSA 专项的历史参数用途，本次只回归既有 24 秒窗口，**不再调整参数、应用或 unit**：

| 参数类别 | 允许目的 | 明确边界 |
|---|---|---|
| `--max-retries` / 等效连续失败阈值 | 在 24 秒窗口耗尽后才用于最终 failed 裁决 | 预算内不得触发 failed；不得影响 TA-CN 或 Gateway 默认值 |
| `--interval` / 等效固定轮询间隔 | 在有限预算内重复只读 probe | 固定值；必须保证 API-ready 后仍至少有一次 probe 机会；不得指数退避或无限循环 |
| `--timeout` / 单次请求 timeout | 限制一次 GET/PID/端口/cgroup 检查的时长 | 不得超过 RFC 单次 probe 上限 10 秒；不得改变 endpoint 或 HTTP method |
| DSA 总预算/截止时间参数或等效本地常量 | 固化 `24s = 14s + 10s` 的窗口 | 仅 DSA；不得被通用全局默认值缩短；不得扩大为无限等待 |
| DSA `ExecStartPost` 调用参数 | 将上述 DSA 专用参数传入既有单服务 probe | 保持现有 `ExecStartPost=-` 容错策略；不得修改 endpoint、端口、其他服务调用或 `ExecStart`/restart 语义 |

不得借此扩展 §5.4，不得新增自动 restart、kill、POST、写数据库、消息发送或交易动作。

### 5.5 强制不动文件清单

以下文件在本任务中绝对禁止创建、修改、删除或纳入任何变更：

```
docs/operations/restart-tradingagents-cn.md       # 已有删除状态
scripts/t4_preflight/smoke_sector.py
tests/scripts/t4_preflight/test_smoke_flow.py
tests/scripts/t4_preflight/test_smoke_sector.py
tests/scripts/t4_preflight/test_smoke_sentiment.py
```

以下范围在本任务中绝对禁止创建、修改、删除或纳入任何变更：

```
skills/data/unified_data/                          # Unified Data 层
skills/strategies/                                 # 策略模块
skills/risk/                                       # 风控模块
skills/portfolio/                                  # 组合管理
skills/reports/                                    # 报告生成
skills/apps/TradingAgents-CN/app/services/         # TA-CN 数据业务路由
skills/apps/TradingAgents-CN/app/routers/          # TA-CN API 路由
skills/research/daily_stock_analysis/src/          # DSA 分析业务
docs/rfc/03_data/                                  # Phase 3 文档
docs/spec/03_data/                                 # Phase 3 文档
docs/design/03_data/                               # Phase 3 文档
docs/design/README.md                              # 全局设计模板
```

---

## 6. 测试矩阵

### 6.1 主项与显式诊断（后续离线验收）

使用既有 `scripts/service_readiness/tests/`，隔离真实服务、时钟、状态文件与报告目录，从 CLI 到 stdout、退出及报告核对。旧 `test_all_boot_budget` 的四项键、双 profile 分轮和默认 TA-CN 断言由下列两项断言取代，不能放行新旧任选；原有单路、预算、代理绕过、脱敏和锁竞争覆盖保留。取证记录候选、参数、调用次数、时间线、逐路结果与原生退出码。以下均为预期，不是运行报告。

| 编号 | 场景 | 预置条件 | 操作 | 预期结果 |
|---|---|---|---|---|
| S-001/002/002a | DSA | 既有 2/2/3 夹具模拟约 14s 后成功；另测主备切换、PID/监听/cgroup 不符 | 单项与 `--all` 各按实际参数回归 | 完整证据才 ready；不足时按 24s 截止，不提前 failed；排程上限依参数而变，不假定宿主必在 14s 后补探 |
| S-003/004 | TA-CN | 正常、readyz 失败且 health 为 false、停服 | 显式单项；再用默认集合 | 单项依次 ready、degraded、按阈值 failed；默认零调用，不启动 |
| S-005 | 同轮共享 | 双键有效；若二次读取则返回不同 PID 或快照 | `--all`、整体单项分别统计 | 每轮 active、MainPID、存活/启动身份、文件读解析各一次，journal 至多一次；两路独立证据，首轮成功 count=1 |
| S-006 | 单路故障双向互换 | 逐一注入 §4.3 第 2–4 步异常、裸键、其他 profile、错归属、同 PID 旧启动、旧 PID 加断线、恶意文本 | 正常进程下观察 | 单错时另一键仍独立确认；错误键 unknown、具体原因、证据 null；旧 PID 优先于断线，整体 degraded；双错均保留，无原文泄漏 |
| S-007 | 兼容别名 | 一好一坏，交换方向 | 分别调用两个旧名 | 各只反映本路及共享进程，原名称和字段保留；整体不因一路成功而 ready |

### 6.2 冷启动验收记录验证

| 编号 | 场景 | 操作 | 预期结果 |
|---|---|---|---|
| V-001 | 原 audit 参数 | 用 §5.1 原 argv 跑模拟入口，解析本次追加行 | 只有 DSA、hermes-gateway 两种 service；双好退出 0，无报告写入，不能只与实现自身常量比较 |
| V-002 | 显式报告 | 覆盖双好、单坏、进程失败、DSA 最终 starting | 新两项报告符合 §4.2，逐字段对应末行；保留两键及原因，耗时取最大值 |
| V-003 | 历史隔离 | 新旧合法样本、重复/混合/缺项、同 boot 四项旧档含更大耗时、异常旧档 | 验证器双读且拒绝非法；写者只收新两项，无旧字段、旧计时或旧成功补入 |
| V-004 | 写保护 | 测各单项带合法报告路径、非法路径、锁忙、写失败、并发替换 | 单项跳过；非法参数退出 3；锁限 2s，失败警告不改主结论或原件；并发不交叉拼接 |
| V-005 | 无副作用 | 核命令调用与写入轨迹 | 满足 §4.4、§7；不访问真实服务、DB 或消息接口 |
| V-006 | unit 差异 | 静态对照 §5.1–§5.2 原件与目标 | 只删两处 TA-CN token，保留其余内容；停服前提和生效读回由主控另验，不以测试代替 |

### 6.3 probe 边界测试

| 编号 | 场景 | 操作 | 预期结果 |
|---|---|---|---|
| B-001 | 慢命令或线程卡住 | 假时钟及受控阻塞 | DSA 24s、整体 80s 并行，命令和 sleep 不超剩余预算；线程超宽限退出 10，不写部分报告 |
| B-002 | 进程不可用 | inactive、空或零 PID、死亡、身份不可核，文件仍报 connected | 不确认任一路；连续 starting 达 6（原 audit）或截止 failed，退出 1；与 degraded 交替时重置连续数 |
| B-002a | DSA 预算内连续失败 | 模拟或注入连续失败达到阈值、但 `elapsed_seconds < 24` | 仍输出 `starting`，不得输出 `consecutive_failures` 的最终 failed |
| B-002b | DSA 预算耗尽后连续失败 | 使 DSA 未满足 ready 且 `elapsed_seconds ≥ 24` | 仅在连续失败阈值满足后输出 failed；流程在有限窗口后停止，不无限等待 |
| B-003 | journal 与快照矛盾 | 模拟新旧 connected 日志、无日志、超时和 §4.3 第 1 步各类失败 | 错误或缺失快照两路均 unknown；好快照不受 journal 影响，输出不含 journal |
| B-004 | 跨轮反例 | 两键交替好坏、换 PID、超过 6 轮后才同时成功或持续缺证 | 不缓存单路成功；同轮确认才 ready，否则截止 degraded，单纯降级退出 0；截止不增计数 |
| B-005 | 退出优先级 | 注入 §3.2.5 各末态组合、互斥参数冲突及非 24 预算 | 核 0/1/2/3/10，含 failed 优先于 total_timeout、degraded 不单独触发 2 |

---

## 7. 强制约束

### 7.1 零副作用红线

Implement 阶段中，以下行为**绝对禁止**：

1. POST/PUT/DELETE HTTP 请求到任何服务。
2. MongoDB/Redis 写操作（插入、更新、删除）。
3. 调用 TA-CN 的 `/api/sync/*` 路径。
4. 调用 Hermes 的 `send_message`、`send_notification`、`send_alert` 等消息推送 API。
5. 执行 `git commit`、`git push`、`git reset --hard`、`git checkout` 等 git 写入操作。
6. 在工程实现或验证中修改 systemd 配置、控制服务或重启主机。
7. 修改 cron 条目。
8. 修改 `.env` 或 profile config。

### 7.2 约束检查清单

评审时必须逐项检查：

- [ ] 仅本机无代理 GET、TCP 及必要的只读系统、状态文件与 journal 检查。
- [ ] 无 import 或调用任何写入类 lib（`pymongo`、`motor`、`redis`、`httpx` POST client）。
- [ ] 无任何 POST URL 字符串（即使注释中也不出现生产 POST 路径）。
- [ ] systemd unit 修改（如有）在 Design 中附有精确 diff 和回滚指令。
- [ ] journal 不参与连接判定或输出；按 §4.3 精确归属，不输出凭据或原始状态内容。
- [ ] 验收记录 `side_effect_free` 硬编码为 `true`，不由运行时推断。

---

## 8. 依赖与引用

- **来源**：RFC-10-010 V0.4；迁移归档 [RFC-10-015 V1.2](../../rfc/10_infra/RFC-10-015-gateway-multiplex-migration-acceptance.md) D3，适用顺序见 §1。
- **关联 Design**：[DESIGN-10-010 历史 V0.3](../../design/10_infra/DESIGN-10-010-service-readiness-and-cold-start-governance.md) 与 [DESIGN-10-015 V1.2](../../design/10_infra/DESIGN-10-015-gateway-multiplex-migration-acceptance.md) 均未同步本轮，待 T2。旧 DSA-only allowlist、四项输出、迁移时依赖与实测不作为本轮实施指令。
- **引用文件**：
  - `~/.config/systemd/user/daily-stock-analysis.service`
  - `~/.config/systemd/user/tradingagents-cn.service`
  - `hermes-gateway.service`（共享 user unit）、`~/.hermes/gateway_state.json`
  - `~/.config/systemd/user/yquant-boot-readiness-audit.service`
  - `skills/apps/TradingAgents-CN/start_all.sh`
  - `skills/apps/TradingAgents-CN/app/routers/health.py`（TA-CN `/api/readyz`、`/api/health`）
  - `skills/research/daily_stock_analysis/api/app.py`（DSA `/health`、`/api/health`）

---

## 9. 历史附录（2026-07 原始估计与旧部署，不作现行要求）

### A. 迁移前 systemd unit 关键属性汇总（只读参考）

| 服务 | Type | ExecStart | WorkingDirectory | Restart | RestartSec |
|---|---|---|---|---|---|
| DSA | simple | `main.py`（via venv python3.12） | `skills/research/daily_stock_analysis/` | always | 30 |
| TA-CN | simple | `start_all.sh` | `skills/apps/TradingAgents-CN/` | always | 30 |
| Gateway yquant | simple | `hermes gateway run --profile yquant` | `~/.hermes/profiles/yquant` | always | 5 |
| Gateway yinglong | simple | `hermes gateway run --profile yinglong` | `~/.hermes/profiles/yinglong` | always | 5 |

### B. TA-CN `start_all.sh` 启动阶段时间估计

| 阶段 | 预计耗时 | 副作用 |
|---|---|---|
| pre-flight（env/settings 验证） | 1-2s | 无 |
| stop（清理残留进程） | 1-3s | 进程 kill |
| spawn backend | 1s | 无 |
| 端口等待（90s 超时） | 5-30s（首次冷启动） | 无 |
| `/openapi.json` 健康检查 | 1-3s | GET（只读） |
| scheduler jobs 校验 | 3-5s | 读日志文件 |
| POST smoke（默认开启） | ~60s（SMOKE_TIMEOUT） | **POST /api/sync/stock_basics/run** |
| 前端启动 | 5-15s | 无 |

冷启动路径必须跳过 "POST smoke" 阶段，使总启动时间从 ~90s 降至 ~30s。
