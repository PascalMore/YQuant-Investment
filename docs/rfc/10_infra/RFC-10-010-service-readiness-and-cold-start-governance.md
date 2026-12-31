# RFC-10-010：冷启动 Readiness 与无副作用依赖等待治理

## 元数据（Metadata）

| 项 | 值 |
|---|---|
| 状态 | 草稿（Draft） |
| 作者 | YQuant-Principal |
| 创建日期 | 2026-07-26 |
| 最后更新 | 2026-12-31 |
| 版本号 | V0.4 |
| 所属模块 | 10_infra（基础设施 / 服务治理） |
| 依赖RFC | RFC-10-003（infra 架构）、RFC-10-008（submodule 升级器） |
| 关联SPEC | [SPEC-10-010 V0.4](../../spec/10_infra/SPEC-10-010-service-readiness-and-cold-start-governance.md) |
| 关联迁移 | [RFC-10-015 V1.2](RFC-10-015-gateway-multiplex-migration-acceptance.md) D3、[SPEC-10-015 V1.2](../../spec/10_infra/SPEC-10-015-gateway-multiplex-migration-acceptance.md) §1；仅取代后续巡检冲突条款 |
| AI适配 | yquantprincipal → yquantdeveloper → yquantreviewer（独立 Validate） |
| 标签 | #infra #readiness #cold-start #systemd #service-governance #wsl |

## 版本历史（Changelog）

| 版本号 | 日期 | 更新内容 | 负责人 |
|---|---|---|---|
| V0.1 | 2026-07-26 | 初始创建：定义冷启动 readiness 状态模型、四服务探针哲学、无副作用依赖等待约束与验收准则 | YQuant-Principal |
| V0.2 | 2026-07-27 | T2.1 同步修订：DESIGN/SPEC 的 DSA 端口已按 live 证据（PID 272 监听 8888）修正，本 RFC 无实质冲突；更新元数据反映三文档一致性 | YQuant-Principal |
| V0.3 | 2026-07-27 | T1 冷启动窗口修订：纳入 DSA 真实启动时间线；为 DSA 固定最小 readiness 时间预算与 `starting` 治理边界，消除连续失败阈值早于已测 API-ready 的误报 | YQuant-Principal |
| V0.4 | 2026-12-31 | §1、§4–§6、§9：按 Pascal 决定改为两主项、共享进程双通道；TA-CN 可逆退出默认巡检，保留手动诊断与历史证据 | YQuant-Principal |

---

## 1. 执行摘要

**默认 `--all` 只观察 DSA 和一个 Hermes Gateway。** Gateway 是一个现有 `hermes-gateway.service` 进程，服务 `yquant:feishu`、`yinglong:feishu` 两条独立通道。每轮只采一份进程身份和一份根状态文件快照；两条连接都属于该进程且同时正常，Gateway 才 ready。串行读两次、按 profile 各跑一个轮询器再合并，均可能拼出从未同时成立的结果。不合并进程、不改 Hermes。

**决策与取代范围**（Pascal 已确认；下列行号均指修订前 `72c727ccec83130ffafce07c729f2d09ba339e45`，文件名沿元数据链接）：

| 旧条款原文摘录（历史） | 本轮替换规则 |
|---|---|
| RFC-10-010:84「对四项受治理服务分别定义只读 probe」、SPEC-10-010:235–236 `"minItems": 4`、`"maxItems": 4` | 默认目标和新聚合报告均为 `DSA`、`hermes-gateway` 两项；旧四项只读，显式单项保留。取代原四项流程、示例、schema 与验收断言。 |
| SPEC-10-015:31–35「冻结起被本 SPEC §3 的 F-GWY / F-JRN 规格取代」、:46「`gw-yquant`、`gw-yinglong` 两个 service 条目」 | 原覆盖只针对旧版 010。今后以 SPEC-10-010 V0.4 §3.2.3–§3.2.4、§4.3 为准，继承 015 §2 的唯一状态源、先验归属、journal 仅辅证；旧名仅作单通道诊断或历史识别。 |
| SPEC-10-015:69「`… daily-stock-analysis.service tradingagents-cn.service hermes-gateway.service`」、:90「每次涉及 gateway 拓扑或 readiness 探针的变更后」、:98「四服务（DSA / TA-CN / gw-yquant / gw-yinglong）status=ready」 | 本次只从原巡检 Wants/After 去掉 TA-CN；按 010 新两项验证，不重做迁移验收、代理或模型实测。历史六项结论及遗留不改判。 |

停服影响核查 `data/reports/2026-12-31-tacn-stop-impact/report.md` §1–3 是变更前依据，不采纳其中三目标或提前停服选项。停服会中断 TA-CN 界面、股票池入口和内置增量任务；Mongo 历史可读不等于数据新鲜，Unified Data、Argus 等不会因此自动换源。不接管数据、不建替代工作台。主控另按获批范围执行，最早在 **2026-12-31 19:30（北京时间）任务结束且当日申万一级 31 个代码真实入库核验通过后**，不以日志成功代替入库；条件不足保持原服务。文档不是执行回执。

**本次 DSA 运行时证据（2026-07-27）**：在已成功完成的 Option B 恢复路径 `stop → :8888 无监听 → start` 中，当前仅 DSA MainPID `5052` 监听 `127.0.0.1:8888`，且 `GET /health=200`。最新启动 journal 显示 22:27:02 开始、22:27:12 systemd 标记 Started、22:27:16 Uvicorn/API ready，即从启动到 API ready 约 14 秒。现有单服务 `ExecStartPost=-...readiness_probe.py --service DSA --report ...` 在约 10 秒、3 次 probe 后以 `status=failed, probe_error=consecutive_failures` 结束；其前导 `-` 忽略退出失败，服务随后仍变为可用。该事实证明的是**probe 时间预算不足**，不是 probe 创建、保留或杀死进程的证据。

本 RFC 定义统一的四状态模型（`starting` / `ready` / `degraded` / `failed`）、每项服务的只读探针语义和零副作用的依赖等待治理边界。目标是以最小变更面（不新增平行 wrapper、不修改 Hermes core、不涉及统一数据层/策略/风控/组合/交易执行），使 Design/Implement 阶段能以现有 user-systemd unit 和既有启动入口实现可控、可观测的冷启动编排。

---

## 2. 背景与动机

### 2.1 历史痛点（2026-07，非当前拓扑或依赖清单）

#### 2.1.1 systemd Type=simple active 的 readiness 鸿沟

四项服务的 systemd unit 均使用 `Type=simple`（见当前 unit 定义）：

- **DSA**（`daily-stock-analysis.service`）：`ExecStart=.venv/bin/python3.12 main.py`，FastAPI 应用在 uvicorn 绑定端口后 systemd 即标记 active，但应用内部可能仍在完成首次数据加载、模型初始化或前端的 `_check_frontend_assets_consistency` 检查。
- **TA-CN**（`tradingagents-cn.service`）：`ExecStart=start_all.sh`，脚本本身包含多阶段启动流程（pre-flight → graceful stop → spawn backend → 端口等待 → `/openapi.json` 健康检查 → scheduler jobs 校验 → smoke → frontend），systemd 在 start_all.sh 启动后即标记 active，但真实就绪需等完整个脚本周期。
- **Hermes Gateway yquant/yinglong**：`ExecStart=hermes gateway run`，`gateway status` 只证明进程运行，平台连接（Telegram/飞书/Lark）需要额外的 `connected` 信号。

**实测数据**：Type=simple active 到本地服务可就绪的时间差约 37-56 秒（基于 TA-CN `start_all.sh` 的 `BACKEND_STARTUP_TIMEOUT=90` 和 DSA 的 FastAPI lifespan 初始化耗时）。

#### 2.1.2 network-online.target 的 WSL 局限

当前所有 unit 的 `After=network-online.target` 在 WSL user-systemd 下不构成外部网络/飞书就绪证据。WSL 的 `network-online.target` 在 Windows 宿主网络栈初始化后即触发，不等待外部可达性。因此依赖该 target 做冷启动顺序编排不可靠。

#### 2.1.3 依赖等待的无契约现状

- 服务间无显式 readiness 查询契约：DSA 的 cron 报告依赖 TA-CN 的数据就绪，但触发时间基于硬编码 cron，而非 readiness 信号。
- 无统一降级状态：服务异常（如 MongoDB 连接失败、飞书 API 不可达）时只有 `active` 或 `inactive` 二元状态，中间态不可见。
- 启动日志分散：没有中心化的启动确认记录（unit started → local ready → gateway connected → 总等待时间）。

### 2.2 为什么不直接修复

- `Type=notify` 要求服务进程实现 systemd 通知协议，对 Python 应用侵入大且需引入 `systemd-python` 或 sd_notify 封装 —— 不在本 RFC 范围内。
- `ExecStartPost` + 轮询脚本可绕过 readiness 鸿沟，但须精确限定为只读 GET/TCP/probe，不得引入 POST/写库/同步 side effect。
- 修正 Hermes core 的 gateway status 语义或 unit definition 过时问题是独立审计项，本 RFC 不得顺带处理。

### 2.3 业务价值

- **减少人工干预**：冷启动后服务自动等待真实就绪，不再需要 Pascal 手动 `curl` 验证或 `journalctl -f` 盯着日志。
- **启动顺序可靠**：下游依赖（如 cron 报告）有可查询的 readiness 状态，不再依赖硬编码等待秒数。
- **状态可观测**：统一状态输出字段使 Dashboard 或告警系统能区分"启动中"和"可就绪"。
- **零副作用保障**：依赖等待路径严格约束为只读探针，排除冷启动时无意触发的 POST sync、写库、消息推送。

---

## 3. 目标与非目标

### 3.1 必须目标（Must-Have）

- [ ] 定义并暴露真实 readiness 统一状态模型：`starting` / `ready` / `degraded` / `failed`。
- [ ] `systemd active`、PID 存活或端口监听均不能单独作为 ready 证据。
- [ ] 两主项分别报告；共享进程失败与任一通道缺证可区分，不能用另一路成功掩盖异常。
- [ ] 使用现有 user-systemd unit 和既有启动入口实现无副作用的依赖等待，不新增平行 wrapper、无限循环、自动级联重启、POST sync、写库、交易、飞书消息或其他外部副作用。
- [ ] 每项 probe 必须是 GET/TCP/status-only，零 POST、零 Mongo 写、零同步、零飞书消息、零交易。
- [ ] 以本轮 ndJSON 和退出码观察结果、次数、耗时、错误与通道证据；仅显式聚合写报告。不得把观察时间等同实际开机或首次连接时间。

### 3.2 非目标（Out of Scope）

新智能投研量化金融 Agent App 尚未选定。Vibe-Trading、OpenAlice 等仅为候选，无默认替代品。退役与巡检不依赖选型，不将候选纳入启动、检查、数据路由或部署，不新增选型任务。

- [ ] 不修改系统级 systemd 配置（`/etc/systemd/`）、Windows/WSL 全局启动配置（`/etc/wsl.conf`、`/mnt/c/` 启动脚本）、Hermes profile config 或 cron。
- [ ] 不修改 Hermes core 代码（gateway status 语义、unit definition 过时、platform connection 协议）。
- [ ] 不修改 Unified Data（`03_data`）、策略（`strategies/`）、风控（`risk/`）、组合（`portfolio/`）、交易执行（`execution/`）、DSA 分析/报告业务逻辑（`daily_stock_analysis/`）或 TA-CN 数据业务路由与 scheduler sync 逻辑。
- [ ] 不改、不调用 TA-CN `start_all.sh`，巡检不产生启动或同步副作用。
- [ ] 不新增平行 wrapper 脚本、无限制等待循环、自动级联重启或外部 sidecar。
- [ ] 不清理、覆盖、暂存、提交或纳入当前工作树已有的无关变更（`docs/operations/restart-tradingagents-cn.md` 删除状态、`scripts/t4_preflight/` 和 `tests/scripts/t4_preflight/` 下的 smoke 文件）。
- [ ] 不改统一数据模型、MongoDB schema、TA-CN 业务代码、Hermes gateway 插件或 provider 配置。

---

## 4. 整体设计

### 4.1 核心设计哲学

**真实就绪 > 进程活跃**：应用层证据不可由系统进程状态或端口监听替代。按主项判定，不把通道再计为服务。

**零副作用探针**：所有 readiness probe 必须是只读操作。冷启动依赖等待路径不允许触发任何业务逻辑、数据写入、外部消息或状态变更。

**最小侵入**：优先复用服务已有的 health endpoint（如 TA-CN 的 `/api/readyz`、DSA 的 `/health`），仅在现有端点无法表达 readiness 时才考虑在项目内新增只读 status/probe helper。

**复用现有入口**：仅调整既有巡检脚本、报告约束、测试及原 audit 的两行依赖；不加 wrapper 或启动钩子。

### 4.2 状态模型

```
                    +-----------+
                    |  starting |
                    +-----+-----+
                          |
                    probe 判定
                   /    |    \
                  v     v     v
            +-------+ +-------+ +-------+
            | ready | |degraded| |failed |
            +-------+ +-------+ +-------+
                |         |
                +---->----+  (degraded 可恢复为 ready 或转为 failed)
                |         |
                +----<----+  (ready 进入 degraded 当 probe 降级条件触发)
```

| 状态 | 定义 | 转换规则 |
|---|---|---|
| `starting` | 进程未确认或仍在初始化，不以 active 为进入前提。 | DSA 窗口内未满足完整判据只能保持 starting；截止按已有连续失败次数裁决。 |
| `ready` | 该项完整判据已满足。 | 终止该项本次观察，不承诺后续持续可用。 |
| `degraded` | Gateway 进程正常但所查连接未全部确认，或显式 TA-CN 满足其降级条件。 | Gateway 继续有界观察，可恢复 ready 或因进程异常转 starting；TA-CN 结束观察。 |
| `failed` | 观察达到相应失败条件。 | 本次观察终止，不触发恢复动作。 |

状态图表示可能的观察结果，不要求持续监控。实际轮询在 ready 时结束；Gateway 进程不就绪时也进入 starting，进程正常但通道缺证为 degraded，并不承诺部分可用。截止转换以 §5.3 和 SPEC §3.1 为准。

### 4.3 受治理服务与边界

#### 4.3.1 DSA（`daily-stock-analysis.service`）

- **已有端点**：`/health`（返回 `status: "ok"` + timestamp）。
- **当前局限**：`/health` 返回的是简单静态响应，不反映应用内部初始化状态（如数据加载、子模块就绪）。
- **readiness 判定**：必须证明以下条件全部满足：
  1. HTTP 200 on `/health`（或 `/api/health`）。
  2. 以应用可响应上述请求作为 API 初始化的观察依据，不另接内部生命周期信号。
  3. systemd MainPID、`127.0.0.1:8888` 的监听 PID 与该 unit cgroup 归属一致，避免以其他进程的端口/health 响应误判 ready。
- **备选条件**：`/health` 失败才查 `/api/health`；无 degraded 分支，遵守 §5.3.1。
- **platform_connected**：DSA 不直接连接外部消息平台，不适用。
- **端口隔离约束**：保持 `127.0.0.1:8888`，不使用 TA-CN 的 8000，不新增配置读取。

#### 4.3.2 TA-CN（`tradingagents-cn.service`，仅显式 `--service TA-CN`）

- **已有端点**：`/api/readyz`（返回 `{"ready": true}`）、`/api/health`（返回服务状态 + 版本）、`/health`。
- **当前局限**：`start_all.sh` 默认路径会执行 POST `/api/sync/stock_basics/run`（端到端 smoke），这是冷启动时必须避开的副作用。
- **诊断**：沿用 SPEC §3.2.2 的端口、readyz、辅助 health 与 PID 判定；不启动服务，不因退役伪报 ready。
- **platform_connected**：TA-CN 是 Web API 服务，不直接连接外部消息平台，不适用。
- **冷启动**：默认不拉起、不等待、不探测；既有禁 smoke 约束不构成启动授权。

#### 4.3.3 Hermes Gateway：共享进程

每轮共同检查一次 unit active、有效 MainPID、存活和进程启动身份。共享层失败时不采信任何连接；不得分别按 profile 查进程或沿用上一轮成功。

#### 4.3.4 Hermes Gateway：独立通道

同一份 `~/.hermes/gateway_state.json` 的 `platforms` 精确匹配两条命名键，先验归属与本轮写者生命周期，再验 `state=connected`。拒绝裸 `feishu`、错归属和旧进程记录（含 PID 复用）。按键分别保留结果及原因；只从相应 `updated_at` 派生脱敏证据。journal 仅内部辅证，不能补证、否决或进入输出。`gw-yquant`、`gw-yinglong` 各自只诊断对应通道及共享进程，不代表整体。

### 4.4 零副作用探针契约

所有 probe 必须遵守以下约束：

| 约束 | 说明 |
|---|---|
| HTTP Method | 仅允许 GET |
| 传输层 | 允许 TCP 端口检查（`ss -tlnp`） |
| 状态查询 | 允许 systemd/shell 只读状态查询（`systemctl --user is-active`、`ps`、`journalctl --since`） |
| 禁止行为 | POST/PUT/DELETE、MongoDB 写操作、数据同步、飞书/Telegram 消息推送、交易执行、文件修改、env 写入、cron 变更 |
| 超时 | 单次命令超时 ≤ 10 秒，按剩余窗口裁剪；`--all` 并行观察共用 80 秒，DSA 独立 24 秒 |
| 重试 | 允许固定间隔轮询，不得使用无限制回退或指数退避（避免冷启动时无限等待） |

---

## 5. 详细设计

### 5.1 冷启动业务流程

```text
原 audit oneshot → --all（80s，外限 90s）
  ├─ DSA（24s）：本机 health + MainPID、监听者、cgroup
  └─ hermes-gateway：一次共享进程观察 + 同一快照
       ├─ yquant:feishu
       └─ yinglong:feishu
两主项各自输出 ndJSON → 按最终观察退出；不发送通知
```

### 5.2 状态输出最低字段

stdout 的每条 ndJSON 状态包含以下字段；显式报告按 SPEC §4.2 投影，不把状态行原样写成报告：

| 字段 | 类型 | 说明 | 约束 |
|---|---|---|---|
| `service` | string | 主项标识 | DSA / hermes-gateway；仅单项另接受 TA-CN / gw-yquant / gw-yinglong |
| `status` | string | 当前 readiness 状态 | starting / ready / degraded / failed |
| `probe` | string | 最后一次 probe 目标 | URL 或检查名 |
| `probe_http_status` | int 或 null | HTTP probe 的状态码 | null 表示非 HTTP probe |
| `probe_error` | string 或 null | 最后一次 probe 的错误消息 | null 表示无错误 |
| `probe_count` | int | 从 starting 到当前状态的总 probe 次数 | ≥ 1 |
| `elapsed_seconds` | float | 从该主项本次观察开始计时 | 单调时钟，秒 |
| `platform_connected`、`platform_evidence` | string 或 null | 连接结论与脱敏证据 | 聚合不混用两条证据，详见 SPEC §4 |
| `process`、`channels` | object | `hermes-gateway` 专有 | 一个进程结果和两个精确命名的独立结论 |
| `side_effect_free` | boolean | 标识是否零副作用路径 | 必须为 true |

### 5.3 超时与错误语义

| 场景 | 行为 |
|---|---|
| 单次超时 | 保留具体错误，按主项规则继续有界观察；journal 超时不影响连接结论 |
| 连续 N 次 probe 失败 | DSA 只在 §5.3.1 到期时用窗口内累计的连续失败数裁决；预算内仅记录失败并保持 `starting`。 |
| Gateway 进程检查失败 | starting 连续达阈值或截止仍 starting → failed；进程正常但任一通道异常 → degraded，重试到双通道同轮恢复或截止，不按进程失败计数 |
| 退出 | 保持 SPEC §3.2.5；仅 degraded 不引起非零，exit 0 不证明双通道 ready |

#### 5.3.1 DSA 冷启动预算与 false-failed 治理

DSA 的 read-only readiness probe 采用下列可计算、有限的时间预算：

```text
DSA_READINESS_BUDGET_SECONDS
  = DSA_MEASURED_COLD_START_SECONDS + DSA_SAFETY_MARGIN_SECONDS
  = 14 + 10
  = 24 seconds
```

- 计时基准是本轮 probe 开始观察 DSA 时的单调时钟，禁止混入前次启动或跨服务时间戳。
- `14` 是上述已测 journal 中“开始 → Uvicorn/API ready”的边界，不是估计值；`10` 秒是明确的安全余量，用于正常冷启动抖动，不能被隐式缩减。
- 在 `[0, 24s)` 内，P-DSA-1/P-DSA-2 非 200、连接拒绝、单次超时或达到连续失败阈值，都只能输出/保持 `starting` 和最近 `probe_error`，并在固定间隔继续只读 probe。
- 到达或超过 24 秒后，只有 DSA health 备选集合仍全失败**或** PID/端口/cgroup 归属条件未满足，且达到 DSA 的连续失败阈值，才可输出 `failed`。首次成功必须立即输出 `ready`；禁止无限等待。
- `probe fail` 是一次观察结果，不等同于应用最终 failed；最终裁决必须同时遵守时间预算、服务特定连续失败规则和现有 ready 证据。

窗口到期不补探；未达连续失败阈值则以最后的 `starting` 结束，不虚构 failed。本次不调整 DSA 参数、endpoint、端口或 `ExecStartPost=-` 的容错策略。

### 5.4 冷启动验收记录格式

原 audit 只追加 stdout 至 `logs/boot-readiness-audit.log`，stderr 入 journal。仅显式 `--all --report` 可按 SPEC §4.2 写入 `logs/cold-start-report.json`；每次仅取本次两主项末态，不能把旧结果补入新报告。

**历史示意（非 schema、非实测、不得用作新输出）**：

```
cold-start-report:
  boot_id: <UUID 或 timestamp>
  services:
    - name: DSA
      status: ready
      probe_count: 3
      elapsed: 42.5
    - name: TA-CN

      status: ready
      probe_count: 5
      elapsed: 51.2
    - name: gw-yquant

      platform_connected: confirmed_at_boot
      platform_evidence: "2026-07-26T08:15:23.456Z gateways/worker.py telethon session connected"
      probe_count: 8
      elapsed: 65.0
    - name: gw-yinglong

      platform_connected: unknown
      probe_count: 10
      elapsed: 70.0
      error: "no platform_connected evidence found in 70s"
  total_wait_seconds: 70.0
  side_effect_free: true
```

---

## 6. 变更范围与回退

复用 `scripts/service_readiness/` 既有探针、schema 和同目录测试。主控在获批操作中仅从原 `yquant-boot-readiness-audit.service` 的 `Wants=`（拉起）与 `After=`（排序）移除 `tradingagents-cn.service`，保留 DSA、共享 Gateway 和巡检本身。仅禁用 TA-CN 不能阻止 Wants 再拉起。实施前保存本轮前像和启用状态，失败停止、据前像回退；恢复依赖或启动可能恢复调度与写库，不得自动执行。详见 SPEC §5。

### 6.1 历史 A–D 候选（至 §7 前均非现行授权）

以下仅保留原始方案背景，旧 profile unit 已删除；原禁止范围继续保留。

#### A 组：user systemd unit（4 个，只读引用）

1. `~/.config/systemd/user/daily-stock-analysis.service`
2. `~/.config/systemd/user/tradingagents-cn.service`
3. `~/.config/systemd/user/hermes-gateway-yquant.service`
4. `~/.config/systemd/user/hermes-gateway-yinglong.service`

**作用**：为现有 unit 添加只读 probe 相关配置（如 `ExecStartPost` 调用 probe 脚本），不修改 `ExecStart`、`Type` 或其他运行语义。

#### B 组：TA-CN 启动入口

- `skills/apps/TradingAgents-CN/start_all.sh`

**作用**：确保冷启动路径使用 `--no-smoke` 参数，跳过 POST `/api/sync/stock_basics/run`。不得修改 `start_all.sh` 的默认行为（完整 smoke 保留供人工使用）。

#### C 组：DSA 代码（仅当现有 `/health` 无法表达 readiness 时）

- `skills/research/daily_stock_analysis/api/app.py`

**作用**：如果调研发现现有 `/health` 端点的静态返回无法区分"应用已初始化"和"应用正在启动"，可在此文件扩展现有 health check handler，添加初始化完成标志位的检查。不得修改任何业务路由或分析流程。

#### D 组：项目内只读 status/probe helper

- `scripts/` 或 `skills/` 下一文件

**作用**：仅当现有启动入口（systemd unit、start_all.sh）无法满足探针需求时，新增一个项目内的只读 Python 脚本。该脚本必须是零副作用（只读 GET/TCP/file check），不得引入第三方依赖，不得持久化状态。

**禁止候选**：以下模块在本 RFC 中明确排除，不得出现在 allowlist 中：

- `docs/operations/`（已有删除状态的 `restart-tradingagents-cn.md` 不得纳入）
- `skills/data/unified_data/`（Unified Data 层）
- `skills/strategies/`、`skills/risk/`、`skills/portfolio/`、`skills/reports/`
- `skills/apps/TradingAgents-CN/app/services/`（数据业务路由）
- `skills/apps/TradingAgents-CN/app/routers/`（API 路由）
- `skills/research/daily_stock_analysis/src/`（DSA 分析业务）
- Hermes core（`/home/pascal/workspace/hermes-agent/`）
- Hermes profile config（`~/.hermes/profiles/yquant/`、`~/.hermes/profiles/yinglong/`）
- 当前工作树的无关变更文件

---

## 7. 风险与应对

| 风险 | 概率 | 影响 | 应对方案 | 降级策略 |
|---|---|---|---|---|
| 旧依赖重新拉起 TA-CN | 未量化 | 意外启动与同步 | 核对文件及生效依赖，不改启动脚本 | 不一致则暂停停服 |
| 旧进程、混轮或 journal 误报在线 | 未量化 | 漏报单路异常 | 共享快照逐键绑定本轮身份 | 缺证保持 unknown，保留原因 |
| DSA 仅 health 成功 | 未量化 | 误认其他进程 | 保留监听与 cgroup 验证 | 依 §5.3.1 观察 |
| DSA 冷启动超过旧 probe 窗口但最终可用，被提前标为 failed | 已发生 | 中 — 产生 false-failed readiness，误导运维判断 | 以已测 14 秒加固定 10 秒余量形成 24 秒有限预算；预算内保持 `starting`，预算耗尽后才适用连续失败裁决 | 若 24 秒仍不足，以新增真实启动证据修订 RFC/SPEC；不得以无限重试规避裁决 |
| WSL 环境差异导致 probe 路径不一致 | 低 | 中 — 跨环境不可复现 | 所有 probe 设计为路径无关（通过相对路径或 systemd WorkingDirectory）；不依赖 WSL 特有命令 | 在 Design 中注明 WSL 特定假设及其检测保护 |
| systemd 运行配置修改引入生产副作用 | 低 | 高 — 意外的自动重启或配置漂移 | Design 阶段逐项固化最小变更、回滚、验证和禁止自动重启策略 | 先在 staging/systemd --user test 环境验证 |

---

## 8. 历史备选方案（非本次实施选项）

### 8.1 方案 A（推荐）：只读 probe + 现有 systemd unit

- **思路**：不改变 systemd `Type=simple`，通过在 `ExecStartPost` 中调用项目内只读 probe 脚本来确认 readiness。
- **优点**：变更面最小、回滚简单、不需要修改服务代码、不依赖第三方库。
- **缺点**：`ExecStartPost` 的执行结果不影响 systemd 的 active 状态（仍需要外部观察者来消费 readiness 输出）。
- **选择原因**：与"最小侵入"哲学一致，完全在现有基础设施内完成。

### 8.2 方案 B：Type=notify 改造

- **思路**：将服务改为 `Type=notify`，在服务进程中实现 sd_notify 协议。
- **优点**：systemd 原生支持 readiness 通知。
- **缺点**：需要在四个服务的 Python 进程中都嵌入 sd_notify 调用（DSA、TA-CN 后端、两个 gateway），侵入大；Python sd_notify 在 WSL 上的行为不可预期；Hermes gateway 是第三方代码不可修改。
- **放弃原因**：侵入过大，且 WSL user-systemd 对 sd_notify 的支持有限。

### 8.3 方案 C：外部 sidecar 健康检查器

- **思路**：新增一个独立服务，轮询所有受治理服务的端口和 HTTP 端点，统一输出 readiness 仪表盘。
- **优点**：解耦检查逻辑和业务服务。
- **缺点**：新增平行 wrapper 服务违背"不新增平行 wrapper"约束；需要独立部署和维护；冷启动时的鸡生蛋问题（检查器本身何时就绪）。
- **放弃原因**：不必要的复杂性。

---

## 9. 验收标准

### 9.1 功能验收

1. 默认恰好两主项，显式单项与历史别名仍能独立诊断。
2. 冷启动验收记录输出格式符合 §5.4 定义，含所有要求字段。
3. `platform_connected` 对于 Gateway 服务可区分 `confirmed_at_boot` 和 `unknown`。
4. 默认无 TA-CN 探测、拉起或排序依赖；不删除服务、环境、代码或数据。
5. 探针均无 POST/PUT/DELETE、无 Mongo 写、无同步、无飞书消息、无交易。
6. 已测 DSA 冷启动边界（开始至 API ready 约 14 秒）下，readiness probe 在 API ready 前不输出最终 `failed`；API ready 后仅在 health=200、MainPID/端口/cgroup 归属一致时输出 `ready`。
7. 单服务 `--service --report` 不写 canonical aggregate report 仍是预期行为；该行为不得被本修订改变。

### 9.2 非功能验收

1. 单次 probe 超时 ≤ 10 秒。
2. 验收记录的 `side_effect_free` 字段（每次冷启动执行）值为 `true`。
3. 观察共用 80 秒上限，报告耗时不累加并行分支。
4. Design 阶段输出文件级变更清单时，无 allowlist 以外的文件被标记为待修改。
5. 旧四项报告保留可读，混合、重复、缺项及同 boot 旧结果不得进入新输出。
6. DSA readiness 等待始终有 24 秒有限预算；不得以重试、间隔或 timeout 配置形成无限等待。

### 9.3 边界条件

| 条件 | 期望行为 |
|---|---|
| 所有服务正常启动 | 所有状态为 ready，验收记录完整 |
| 某主项达到失败条件 | 该项 failed，另一项独立裁决 |
| Gateway journal 缺失或误报 | 只按共享进程和两键证据判定；一好一坏仍 degraded |
| 总等待时间超时 | 按 §5.3 分项收束，保留最新独立结果和原因 |
| 观察结束后服务变化 | 不追改既有记录；再次显式生成报告时仅用新调用结果 |

---

## 10. 落地计划

本轮 T1 仅修订 010 RFC/SPEC 及 015 冲突指针；[DESIGN-10-010 历史 V0.3](../../design/10_infra/DESIGN-10-010-service-readiness-and-cold-start-governance.md) 与 [DESIGN-10-015 V1.2](../../design/10_infra/DESIGN-10-015-gateway-multiplex-migration-acceptance.md) 未同步，待 T2。实现后独立 Validate 用 SPEC §6 的离线反例和消费者检查，不以真实重启或外发为条件。

**以下 §10.1–§11 均为原轮历史，不是本轮任务、授权或待决项。**

### 10.1 阶段划分

| 阶段 | 内容 | 预期产物 |
|---|---|---|
| T1 — RFC/SPEC（本卡） | 定义状态模型、探针语义、零副作用约束、A+B allowlist | RFC-10-010 + SPEC-10-010 |
| T2 — Design | 细化实现方案：probe 脚本设计、systemd unit 最小变更、启动入口切换路径、验收记录生成方式 | DESIGN-10-010 |
| T3 — Implement | 按 Design 实现所有文件变更 | implement 完成 + unit test |
| T4 — Verify | 全流程冷启动 smoke 测试，验证零副作用和 readiness 状态输出 | verify report |
| T5 — Review | 独立审查变更文件、side-effect 轨迹、验收记录 | review sign-off |

### 10.2 本卡任务清单（已由 Pascal 授权推进）

- [x] 上下文调研：四服务的 systemd unit 定义、health endpoint、启动流程
- [x] 定义统一状态模型、转换规则、最低输出字段
- [x] 定义每项服务的 probe 目标和成功/降级条件
- [x] 定义 `platform_connected` 语义
- [x] 定义零副作用探针契约
- [ ] （由本卡交付）RFC + SPEC 两文件，相互引用，职责边界清晰
- [ ] Design 阶段票（由下一 kanban card 接手）

---

## 11. 开放问题

1. **TA-CN 冷启动入口**：现有 `start_all.sh` 支持 `--no-smoke` 参数。Design 阶段需确认是否需要新增独立脚本（如 `start_no_smoke.sh`）而非依赖参数。倾向：复用 `start_all.sh --no-smoke` 以减少文件变更。
2. **DSA health endpoint 扩展必要性**：当前 `/health` 返回简单静态响应。Design 阶段需调研 DSA 的 FastAPI lifespan 事件中是否存在足够长的阻塞操作（如首次数据加载），决定是否需要扩展。
3. **Gateway journal 连接证据的精确匹配模式**：`journalctl --since` + `grep "connected"` 可能产生误配。Design 阶段需确定 `_UNIT=hermes-gateway-yquant.service` 过滤和精确字符串匹配规则。
4. **验收记录载体**：写入标准日志文件（如 `logs/cold-start-report.json`）、发出 journal 结构化日志、或写入 MongoDB 集合？设计阶段权衡。

---

## 12. 参考资料

- [systemd.service(5) — Type=simple vs Type=notify](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)
- [systemd.service(5) — ExecStartPost=](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html#ExecStartPost=)
- [Kubernetes Container Probes (readinessProbe / livenessProbe concept)](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#container-probes)
- WSL user-systemd 限制：当前 unit After=network-online.target 在 WSL 下不等外部可达性
- TA-CN `start_all.sh` 退出码表：0=完全成功 / 11=pre-flight 失败 / 31=端口未 listen / 41=health 失败 / 61=smoke 失败
