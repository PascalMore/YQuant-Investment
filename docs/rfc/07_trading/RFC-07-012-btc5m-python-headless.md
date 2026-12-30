# RFC-07-012｜Predict.fun BTC 5m 单边方向：Linux 前台回测

版本号：V0.3 · 最后更新：2026-12-30（UTC+08:00）· Full T2 续接 · 待独立 Gate，未生效、未实现，不放行 T3。

[验收契约 SPEC V0.3 §1 原版先行](../../spec/07_trading/SPEC-07-012-btc5m-python-headless.md#baseline) · [设计 DESIGN V0.3 §1 文件边界](../../design/07_trading/DESIGN-07-012-btc5m-python-headless.md#scope)

| 版本 | 日期 | 来源与变更 |
|---|---|---|
| V0.3 | 2026-12-30 | §3 明确启动、预热、时效和成员异常的验收边界；保留 run 5061 REVISE，须重新独审。 |
| V0.2 | 2026-12-30 | t_35022e21：沿用 T1 决策，正式落入主仓，校准 WSL 证据、两仓分工和真实复现边界。 |
| V0.1 | 2026-12-30 | t_cf9bcb5b 附件 #18，原 T1 候选，仅附件、不改主仓是当轮交付范围。 |

<a id="decision"></a>
## 1 决策与授权

Pascal 确认继续个人非商业研究学习。首验只回答：同一真实历史日、同一预热和参数，在无桌面、无凭据、断网的 Linux/WSL 上，前台 `backtest` 能否复现合法持有固定版的 Q2.1 五核回放？保留原策略、`strategy_runtime.py`、原回测与 `execution_model.py`，不抽出方向后另算固定金额。无需等待旧系统恢复；旧停机及同账户禁入不变。

- YQuant 主仓只承载本组三份工程文档和先前获准的子模块登记；已暂存 `.gitmodules` 与 gitlink 属环境准备，不是本轮变更。子模块根 `skills/trading/auto-trading/prediction-markets/predict-btc5m-python`，原版基准为本人 Fork `PascalMore/btc` 的 `main` 在 `5004660c1b83462a09ba48dcf89104cf7d6ebec9` 的字节，不跟浮动分支。
- 审核后另派实现时，只拟在该 Fork 新增 `btc5m_cli.py` 和 `tests/test_btc5m_cli.py`，经原接口调用。不抄改策略和引擎、不修采集器自检、不恢复已删策略，不改上游、旧 Rust、其他项目或交易配置，不投稿、不分发。商业许可未明不阻塞原创工具、接口和隔离测试准备；个人用途、合法持有和 Fork 不推定改编或再分发权。若必须改原文件、另取权限或改变业务语义，先停报，逐项核必要性、权利与授权。
- 不建桌面、Web、桥、守护、凭据平台、采集器或统一数据层；不联网，不读账户、签名、模拟盘或实盘。历史其他命令只属后续非目标，见 [SPEC V0.3 §5](../../spec/07_trading/SPEC-07-012-btc5m-python-headless.md#later)。

<a id="facts"></a>
## 2 固定版与已知证据

以下源码定位相对上述提交，G 指 `btc_simulator_gui.py`。静态可达不等于运行通过。

1. G:28–53、99–110、1696–1704、2112–2143：默认 GUI，`--headless` 只回测。先排除真实凭据自测及普通自测；首次写空策略配置，读时强制 `window`，无策略目录先失败。安全、整目录策略先于数据库、输出、日期覆盖；后者不能替代隔离配置。G:1639–1693 默认在库旁生成报告且清理旧时间目录，须预设全新独占根并禁用持久缓存。`strategy_selector.py:3`、`calendar_views.py:5` 仍导入 Tk；无窗口不等于免 Tk。
2. `有效策略/Q2.1_纯物理五核全天候.py:80–128`、同目录 `_pool_engine.py:98–138,242–320`：B4/B3/B1/A4/E1 反向冲突放弃，同向按池序归属，按共振、深度和资金约束动态计算金额。E1 经 `_core_runtime.py` 动态取原策略库 B5 的两个分支。成员和池都可能吞错；注册、单跑一个成员或摘要有收益都不能证明五核参与。动态依赖必须在执行前按固定提交核定，不能运行任意目录再筛选。
3. 2026-12-30 主控核定的 Fork 独立 `.venv`：CPython 3.13.13、Tk 9.0、NumPy 2.5.0、SQLite 3.50.4、websocket-client 1.9.2、无 orjson。`data/reports/2026-12-30-btc5m-recorder-linux-offline/report.md:3–14` 和同目录 `evidence/checks.json` 的 `ref`、`verified_files`、`original_selftest`、`fixture_readback`、`writer_loop`、`synthetic_Q21`、`fixture_type` 另证 WSL 隔离专项；不把临时挂载当固定环境，也不从 JSON 推断未记录的包版本。
4. `live_recorder.py:890–895` 仍指定缺失的 `有效策略_新版/P5.0_正交三核防锁死池.py`，892 调 G:663 即失败，原 `--selftest` 退出 1，未到 893 回测。scratch 合成库专项验证局部写读和单轮 Q2.1 直调，`metadata` 为空；不是原版 `--headless` 对照、真实覆盖、在线采集或收益证据。该失败原样保留，不以换策略改判。

<a id="proof"></a>
## 3 何时才算复现

先以明确标记、隔离的 fixture 做离线开发和机制验证，不给正式入口增加旁路。真实对照仍缺合法、静止的原版行情 SQLite、可追溯采集方式、目标日与足够预热。先独立核来源、窗口和当时可知元数据，再以同一输入做原入口空配置负控、独立预置正控重复冷跑，最后对照 CLI。五表只是读取条件，须核应有轮、逐点可见的 Chainlink 与现货、双边深度、方向、时效、费率和结算；原始成交逐档复算，逐轮查拒因、额度、风险、现金和净损益。细则见 [DESIGN V0.3 §3 数据](../../design/07_trading/DESIGN-07-012-btc5m-python-headless.md#data) 与 [SPEC V0.3 §4 裁定](../../spec/07_trading/SPEC-07-012-btc5m-python-headless.md#acceptance)。

装配或同条件只读实查失败就不启动，不记 CLI 退出码。参考与现货预热按首个可能判点分别固定，不因首点跳过而缩窗。保留原生分支时限，源时效另由同期证据判定，不能证明则不放行。五核只将明确的可空日风险转换与异常降级区分，须追到后续算额；这些验收规则不改变原生决策。

缺数不报收益；无成交不证成交链，错窗不算复现，不能把报告、合成或单轮成功外推为作者业绩。原 T1 引述的 2026-12-29 `btc5m-q21-adoption:28–35`、`predict-live-directional:9–18` 仅作历史背景，不能补足连续参考价、盘口或场馆兼容证据。独立 Gate 只审设计，真实独验另需独立复现；均不授权交易。

## 4 为什么不直接包装面板（历史风险，不是本期任务）

沿用原 T1 风险判断：`real_trader.py:949,1125–1183,1342,1454–1472,1557–1618,1684–1708` 后台可直接入账，GUI tick 仍消费启动、回报、错误和停机；删窗口可能漏停或重复入账。其 99–229 依赖 Windows 凭据，288、588 固定 v1，699–714、1366–1368 普通停止可能扫撤全账户 OPEN；`realtime_core.py:142–175` 的进程间锁不能外推到 Linux。README 提日停不证明已有日停，`safety.py:23–31,205–227` 的真实限额不是本次批准额度。将来若另议 PaperSession、RealLedger 或 PredictRealClient，须重新核实上述约束；当前不拆 Tk、不改回报路径或独占机制。
