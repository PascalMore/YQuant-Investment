# DESIGN-10-016：Hermes 官方合并与定制插件兼容

## 元数据

| 项 | 值 |
|---|---|
| 状态 | Draft：Design 交付候选，待主控读回门禁；不是实现、离线组合或生产 PASS |
| 作者 | YQuant-Principal |
| 创建日期 / 最后更新 | 2026-12-02（Asia/Shanghai） |
| 版本号 | V1.0 |
| 来源 RFC | [RFC-10-016 V1.0](../../rfc/10_infra/RFC-10-016-hermes-upstream-custom-plugin-reconciliation.md) |
| 来源 SPEC | [SPEC-10-016 V1.0](../../spec/10_infra/SPEC-10-016-hermes-upstream-custom-plugin-reconciliation.md) |
| 目标模块 | 10_infra / 隔离 Hermes core 与 Feishu 定制插件 |
| 阶段 | Principal Design → 主控门禁 → Developer Implement → 独立 Reviewer Validate |

## 1. 设计摘要

在独立、非共享对象的 core 仓库 main 合并固定 U，接受内置飞书迁出，在新官方基线上保留 M3.1 最小分类；在完整 P 的 feishu 子树上应用表格与知识卡 overlay。新增两个插件叶模块，保留官方 SDK、scope、鉴权和发送框架。4355 行官方 adapter 只留不增长接缝，不进行无关大拆分。

插件采用“完整固定来源 + 有序补丁 + 受控目录制品”交付，而不是手改运行安装目录。选择 U 已支持的 user directory 插件发现；交付目录不携带 Git checkout 或 catalog 安装身份，普通 update 因无 Git/source 拒绝，自动迁移识别现存用户树不重装。保留完整内容清单及更新前差异检查；不是伪造官方 catalog pin，也不是修改通用更新器。显式强制重装仍能替换目录，所以未来运维必须走本手册重建/复验，不声称不可覆盖。

本阶段仅写本文件，RFC/SPEC 和所有源码只读。本链不执行生产 checkout 写入、PM 准备/选择发布、运行插件安装激活、服务重启或真实消息/handler/model。实际业务、当前生产配置/授权和完整恢复资产继续 NOT_VERIFIED。

## 2. 已核实接口与约束

### 2.1 冻结身份与来源

| 符号 | 精确值 |
|---|---|
| L | `580394c03c84f8c347a7681150429bd6fb4de4bb` |
| U | `2ec6d6b36735b3d67b60c638ec1df351bb88a774` |
| B | `47676981f55de91231fdeef2f0eec47e7c209e78` |
| P | `5704038b05eb6ff476036b2eef03c02aed6a91c6` |
| 只读运行 core | `/home/pascal/workspace/hermes-agent` |
| 官方插件仓库 | `https://github.com/NousResearch/hermes-official-plugins.git`，P 的 `feishu/` |

固定证据根 E 为 `/home/pascal/workspace/yquant-investment/data/reports/2026-12-02-hermes-local-patch-merge-assessment/evidence`，后文 E/C/R/Q 是精确路径简写，不是让实现者另选目录：C=`E/candidate`，R=`/home/pascal/workspace/yquant-investment/patches/hermes/10-016`，Q=`/home/pascal/workspace/yquant-investment/tests/infra/hermes_10_016`。

已读本主题 report §9、local-net.patch、inventory、sdk-thread-impact 和固定源码。官方 tree JSON 的 `truncated=false`，P 的 feishu 子树含 56 个 blob；现存 12 份快照只供静态参照，不能作为安装内容。完整树/数量最终以实际 P Git tree 再核对，不以本数值跳过任何文件。

10-013 只继承 M3.1 行为，不复用旧 SHA/行数门禁；10-015 真实点击和冷启动仅历史；10-006/已完成 PM 修复只是工具能力边界，升级器和 YAML 不在实现改动范围。

### 2.2 固定源代码锚点

| 来源 | 已核接口 / 对设计的约束 |
|---|---|
| P `adapter.py:1307–1357,1430–1436` | 官方构造/设置镜像、回调 token 状态已存在；知识设置独立在构造时初始化，不扩张现有 settings 大块 |
| P `adapter.py:1661–1710,3487–3498` | send 先格式化/分片，调用 builder，post 失败才降级 plain；采用官方 send_chunks/partial delivery，表格新增整条偏好 |
| P `adapter.py:2206–2224` + `adapter_choice_cards.py:30–35` | 四 routes 为 truthy 判定；知识 key 即使空值也要截获，普通 routes 原语义不变 |
| P `adapter.py:2244–2260,2366` | SDK card/toast 和 token 去重可复用；无需新增 SDK 绑定或去重存储 |
| P `cards/authz.py:20–59,124–133` | 多 ID、显式列表、gateway pairing、真实 chat cache；根本不复制旧弱授权 helper |
| P `register.py:80–109` | 内置 adapter/doc tool 仍存在则插件 inactive；保留 guard，不能改 guard 求绿 |
| P `tests/conftest.py` / `pytest.ini` | 官方测试使用 `feishu_plugin` 包别名、真实 PlatformEntry 注册、逐测试临时 HOME；只靠此别名测试不足以证明真实 loader |
| U `hermes_cli/plugins_discovery.py` | collect_directory_manifests → resolve_manifest_winners → gate_manifest，user HOME 与 opt-in project 来源分离 |
| U `plugins_cmd_update.py::_pull_plugin_update` | custom pinned 先拒绝；非 Git 且无 source 拒绝；catalog 路径另走 re-pin，因此不能把定制树保留为 catalog 安装身份 |
| U `default_plugins.py::_settled` | 用户放置的树在无未完成自动安装标记时 settled；存在安装失败/未完成标记则不能仅凭目录保证不被重新安装 |
| U `left_core_migration/homes.py::_installed_for_good`、`migrate.py::_pending` | 现存用户树、无 owed 状态，或已有显式启/停选择则跳过安装；仍可能记录迁移/工具集配置，非“升级零写” |
| U `hermes_cli/_launchers.py::runtime_command,print_runtime_command` | 输出 JSON argv；`-I/-c` + `import hermes_bootstrap; `；清理 PYTHONHOME/PYTHONPATH/VIRTUAL_ENV；不能固定 PM generation |

U 的 left_core_migration 是包（`hermes_cli/left_core_migration/__init__.py`），不是同名 `.py` 文件；初次对旧形状的 git show 返回 128，不是模块缺失或产品故障。

官方文档（2026-12-02 查阅）为 <https://hermes-agent.nousresearch.com/docs/developer-guide/plugins> 与 <https://hermes-agent.nousresearch.com/docs/user-guide/messaging/feishu>；背景事实以最新指南为准，本次函数/API/行为以 U/P 固定源码为准，不跟移动 main。

## 3. 方案设计

### 3.1 精确落点、获取和保护范围

| 精确目录 / 文件 | 内容及写入边界（仅后续 Implement） |
|---|---|
| C`/core/` | 独立 Git repo，main；只从运行 repo 复制 Git 历史对象，不复制工作树 dirty、venv、profile、PM 状态或 submodule；官方合并本身可改变 U 所改变的路径 |
| C`/feishu/` | 完整官方插件仓库 clone 根，不是插件安装根；固定 checkout P，实际插件包为 C`/feishu/feishu/` |
| C`/dist/feishu/` | 从上行完整 feishu 包导出的定制目录；包含 manifest/pyproject/LICENSE/所有包文件，排除 `.git`、bytecode、测试缓存；不制造 catalog sidecar |
| C`/test-venv/` | 本链专用依赖环境；不使用 `--system-site-packages`，不链接生产解释器的 site-packages/PM store，不调用生产 launcher |
| C`/rebuild/` | 第二份独立重建，core 内容从 U + core patch，插件从 P + 两个 plugin patch；不得覆盖初始候选 |
| E`/candidate-manifest.json` | SPEC §4.bis 的 schema_version=1 来源、内容、依赖和 checks 清单 |
| E`/candidate-core.bundle` | 从候选生成的 Git 历史 bundle，携带实际 main 合并 HEAD、L/U/B；不是运行 repo 备份 |
| E`/candidate-core-U.patch` | 最终相对 U 的三文件完整 core 差异，内容必须与 R/0001 相同 |
| E`/candidate-feishu-P.patch` | 最终相对 P 的定制子树净差异；等于按顺序应用 R/0002、0003 的合成结果 |
| E`/candidate-source-files.json` | Git tree 原始相对路径/blob/mode 与最终文件 SHA-256，含完整 P 子树与新增文件；不包含任何运行 profile |
| E`/candidate-consumer-boundary.json` | §3.6 指定源码的 SHA-256、提取符号/行范围和夹具覆盖说明；不保存私密业务状态/全文 |
| E`/candidate-checks/implement.json`、`validate.json` | 对应执行者 argv/cwd/解释器/候选哈希/native exit/计数/分类；不存完整环境变量 |
| E`/candidate-checks/` 下 `core.xml`、`feishu.xml`、`integration.xml`、`identity.json`、`rebuild.json` | 本次测试 JUnit/结构结果；重验不覆盖其它执行者，Validate 使用 `validate-` 前缀同名文件 |

所有 E/C/R/Q 均位于本项目；不改既有 submodule 或忽略规则。候选/源码/证据保留至主控确认后续处置，不只放 24h 清理 scratch。临时 HOME、handler fixture、测试 basetemp、下载/解析临时探针均置执行者自己的 `$TMPDIR/hermes-10-016/`；不得共享 principal 的 scratch 当永久环境。

获取顺序：

1. 后续 worker 先只读核 L/U/B 与运行 repo 无新漂移，保存保护摘要（运行 HEAD、refs/index/status 的非秘密身份及现有 dirty 文件哈希）；禁止 fetch 或任何写操作落在运行 repo。
2. 用 `git clone --no-local --no-checkout /home/pascal/workspace/hermes-agent C/core` 独立复制完整历史（经传输复制，非硬链接/alternates）；仅在候选建立 main 指向 L。核 `.git` 是本地目录、无 commondir/alternates、对象不是指向运行 repo 的链接；禁止 `--shared`、`--reference` 和 git worktree。clone 的 remote 指向运行 repo 只作来源，后续不得 push。
3. 在 C/core 核验 L/U/B 对象及 merge-base；若 U 未复制到，不动运行 refs，不改 pin，停止报告。仅候选 merge U；不拉移动分支，不让 git hook 或自动 maintenance 访问生产；候选禁 push。
4. `git clone --no-checkout https://github.com/NousResearch/hermes-official-plugins.git C/feishu`，在此独立 repo checkout P（detached）；不以 clone 默认 HEAD 作来源。若 commit 未获则仅在此 repo fetch 精确 P；网络/对象缺失停止，不改用最新。核 P 的完整 tree 与原 evidence tree，所有 blob/mode 校验，子树导出必须全量。
5. 下载/clone 只获取公开源码，不运行其 install/setup。完整插件依赖声明为 `lark-oapi>=1.7.5,<2`、`qrcode>=7.4.2,<8`、Python >=3.11；U core Python >=3.11,<3.15。固定来源后才生成任何 overlay。

不得覆盖已有候选目录重来；续接先比 manifest/实际 dirty 与既有证据，缺口定向补齐。若不是本链可确认的已有产物，停止让主控决定归属。

### 3.2 源码及测试精确 allowlist

以下相对路径均相对各自表头根；“完整获取官方树”不等于允许任意改文件。新增文件名在此冻结。

| 根 | 文件 | 操作 / 职责 |
|---|---|---|
| C/core | `agent/anthropic_endpoints.py` | 保留 M3.1 helper/常量，与 U 已有 predicates 并存 |
| C/core | `agent/anthropic_adapter.py` | 最小 import + adaptive classifier OR 分支，修正相关过时注释；thinking 主函数采用 U |
| C/core | `tests/agent/test_minimax_provider.py` | 迁移/增强 M3.1 矩阵；自动合并也审查 |
| C/core | `plugins/platforms/feishu/adapter.py`、`tests/gateway/test_feishu_approval_buttons.py`、`tests/gateway/test_feishu_table_markdown.py` | 仅接受 U 删除，不恢复；其它 U 迁出删除照 U 合并，不作为本地新定制 |
| C/feishu | `feishu/adapter.py` | 两叶模块 import/mixin、单次知识状态初始化、send 偏好/传参、builder 薄转发、知识 key 存在性特例；净行数不增 |
| C/feishu | `feishu/adapter_choice_cards.py` | 在四条官方 routes 后追加 knowledge_action 一条，不改原四 handler |
| C/feishu | `feishu/adapter_table_rendering.py`（新） | 表格 regex、整体偏好、interactive/post/text builder；不做通用 parser |
| C/feishu | `feishu/adapter_knowledge.py`（新） | FeishuKnowledgeCardsMixin，构造快照/路径/官方 authz/同步子进程/card-toast，单一业务桥接 |
| C/feishu | `feishu/tests/test_feishu_table_markdown.py` | 将互斥的 post 表格断言改为 interactive；保留非表格测试，新增首/中/末表格及 send 分片/失败回归 |
| C/feishu | `feishu/tests/test_feishu_knowledge_actions.py`（新） | K/H/O 矩阵、SDK dispatcher 入口、无 synthetic/agent turn |
| C/feishu | `feishu/tests/test_feishu_knowledge_sdk_hops.py`（新） | 构造 A/B owner、无/错 scope、回放及重连后知识分派 |
| C/feishu | `feishu/tests/test_feishu_profile_scope_hops.py` | Pascal 于 2026-12-02 批准的唯一新增修改路径：将旧同步测试接缝适配固定 U 的异步调用链；保留原 profile 隔离断言及真实 scope 正反例，不改 scope 生产逻辑 |
| R | `0001-core-m31.patch` | U → 最终 core 定制三文件的最小标准补丁 |
| R | `0002-feishu-table.patch` | P 上表格叶模块、adapter 表格接缝、表格测试 |
| R | `0003-feishu-knowledge.patch` | 紧接 0002 的知识叶模块/adapter 接缝/routes/两新测试，以及上行已批准的 profile scope 测试接缝适配 |
| Q | `offline_guard.py`（新） | 在收集前的 pytest 插件：断网、阻真实 HOME/profile/生产源码导入、阻真实 handler/model/launcher/PM side effects；允许 fixture 的有限子进程 |
| Q | `test_candidate_identity.py`（新） | L/U/B/P、独立 repo/main、文件范围/G3、内容哈希/重建一致性 |
| Q | `test_plugin_loader_and_update_guard.py`（新） | 实际 U PluginManager 注册、工具、迁移/更新拒绝与无覆盖反例 |
| Q | `test_consumer_boundary.py`（新） | 真源码受限提取、扁平字段闭集、native launcher/bootstrap + stub router |
| Q | `fixtures/knowledge_handler.py`、`fixtures/native_launcher.py`（新） | 无业务 I/O 的 Python fixtures；测试时复制到假 owner scripts/bin，不执行原 profile shim |

R 的 patch 必须包含新增文件，不能仅 `git diff` 漏 untracked。Q 不新增包级 `__init__.py`，避免与 core 的 tests 包冲突；以 Q 目录加入 PYTHONPATH，`-p offline_guard` 加载。上表之外 core 的文件变化只允许来自 U 的原样 merge，不允许附加修复；官方 `register.py`、`cards/authz.py`、SDK/scope、插件 manifest/pyproject/conftest 保持 P，core loader/update/launcher 不改。依赖环境/清单和 dist/rebuild 是上节受限派生产物，不是额外业务源码范围。

本次授权范围补充仅修正测试清单遗漏，不改变 RFC/SPEC 的行为或验收语义。固定 P 的 `test_drive_comment_agent_turn_binds_the_unscoped_launch_profile` 替换旧同步入口，而固定 U 的实际路径为 `async_launch_profile_scope_if_multiplexed`；适配须保留原期望值，并由既有真实 scope 用例及假 HOME/合成凭据验证实际异步绑定，不能只替换整个异步作用域工厂来证明其正确。不得删除、skip、xfail 或放宽隔离断言，不改 `feishu_comment.py`、core scope、固定 U/P 或工具权限；已发生的安全拒绝和流程偏离不因本授权追认为合规。

### 3.3 G3 接缝与模型/表格控制流

G3 不增长比较对象是 P 原始 `feishu/adapter.py`（4355 行），不是本地旧 adapter。采用如下职责内收敛而非大拆分：

- 把 P 原 `_build_outbound_payload` 的 12 行方法体/相关说明替换为约 5 行同名薄方法（含 `prefer_interactive=False`），转发叶模块。叶模块在函数调用时引用 facade 的 `_MARKDOWN_HINT_RE`、`_build_markdown_post_payload`，不在导入期循环导入 adapter。
- send 的原整体 post 判定说明及赋值替换为简洁的整体偏好调用。`outbound_preferences(formatted) -> tuple[bool,bool]` 按 `(prefer_post, prefer_interactive)` 返回；必须在 truncate_message 前判定，再按 P 分片。删除的说明只限因本次表格行为已失真的段落，不删无关注释凑行数。
- 新增叶模块 import、mixin、`self._init_knowledge_card_state(config.extra or {})` 和知识 key 特例使用上述同职责缩减空间；不把多个语句压成无意义长行。最终真实总行数 ≤4355 且可读性不退化，记录 U/P、合并后及最终行数；任何其它触及超长文件同样检查。无法满足先请求针对具体文件的 Pascal 豁免，不做未授权拆分。
- 知识设置不加到 P 的 FeishuAdapterSettings 或其大 `_load_settings` 中，避免增长；叶模块在构造期通过官方 scoped getter 解析两个设置，仍镜像为兼容属性 `_knowledge_action_handler`、`_knowledge_action_chat_id`、`_knowledge_scripts_root`。

M3.1：保留 `_model_name_is_minimax_adaptive(model)` 精确两前缀 + `-` 边界，规范化只用于判定。只加 classifier import/OR，复用 U effort/minimal/off 和 Claude/Kimi 分支；U 的 `thinking.display=summarized` 等非本地新增字段不被旧实现覆盖。请求 model 的既有 U normalize 路径不改，“不改 wire model”指本补丁不额外重写，不取消 U 原有 provider 前缀处理。

表格：`^\|.*\|\n\|[-|: ]+\|` + MULTILINE；整条 formatted 含表格则 prefer_interactive=True、prefer_post=False。叶 builder 的 interactive 优先于 prefer_post，返回 msg_type=interactive、schema=2.0、config.width_mode=fill、body.elements=[markdown 原分片正文]。非表格 post/text 逐字复用 P 构造 helper。send/retry/reply_to/metadata/send_chunks/partial failure 不改；interactive 错误不冒充成功或降级 post。edit_message 因同一 builder 能处理表格，保留 P update 调用/错误行为，不扩展编辑分片/流式发送。

### 3.4 知识 callback 控制流与接口

SDK `_on_card_action_trigger(data)` → 四条官方 routes（原顺序/原 truthy）→ 知识 route（key 存在即进入）→ 仅其它按钮 synthetic。routes 追加一项，同时把 dispatcher 判定改为“原 truthy，或当前 key 为 knowledge_action 且 key 存在”。含官方有效 action + knowledge key 时只执行前者；知识空串/None/非字符串一律专用拒绝，不回 synthetic。loop 不可用时保留官方空 ACK、不启动任何处理。

新 mixin 签名：`_init_knowledge_card_state(extra: dict) -> None`、`_handle_knowledge_card_action(*, event, action_value: dict, loop) -> Any`、`_knowledge_callback_response(result: dict) -> Any`。其它小 helper 可在叶模块内实现，不新增公共平台 API。

构造期：

1. 正确官方 profile scope 下快照 owner_home=`get_hermes_home().resolve()` 与 scripts 根，额外保存 `_knowledge_owner_home`；不主动切 scope。
2. extra 两字段的非空设置优先，否则官方 scoped getter 读取 `FEISHU_KNOWLEDGE_ACTION_HANDLER`、`FEISHU_KNOWLEDGE_CHAT_ID`。字符串 strip；不能把 dict/list 等非法配置 stringify 成可执行路径。
3. handler expanduser 后保存绝对路径；每次 callback 再 resolve/relative_to(owner scripts)/is_file，防 symlink 逃逸，resolve 失败按路径拒绝。构造期坏配置只标不可用，不使整个官方 adapter 初始化崩溃。路径检查不是 OS 沙箱，也不新增 TOCTOU 完全消除保证。

知识路由：校验非空字符串 knowledge_action → 配置/路径 → 从 event 读取可信 IDs/chat → 拒绝空 actor/chat、required_chat 不符 → 调用 P `is_operator_authorized(self,open_id,user_id=...,union_id=...,chat_id=实际chat)` → 使用 P `_is_card_action_duplicate(token)` → 启动 handler。拒绝/异常统一零 agent turn。token 在启动前登记，启动后失败仍不移除；TTL/空 token 原样复用 P。未到合法调用前的校验拒绝无需登记为已执行。

输入为 `payload=dict(action_value)` 后最后覆盖 actor/chat_id/message_id（分别 trusted open_id/open_chat_id/open_message_id；无 message_id 覆盖为空）。不加 user_id/union_id/owner 等新业务键，它们仅用于 transport 鉴权；真实 wrapper 扁平白名单不接受这些额外键。保留 knowledge_action/action/card_id 等原字段，不将其改写 candidate_id，不在桥接猜 action。

执行仍为 `[sys.executable, str(resolved_handler)]`，显式 shell=False，stdin 单 JSON、text=True、capture_output=True、timeout=8、check=False，不因 `.sh` 后缀改解释器。单次 env 从已有 OS 环境复制且仅覆盖 HERMES_HOME 为 `_knowledge_owner_home`；不修改父 os.environ，不导出 secret scope，不增加任意 payload 环境键，不改 cwd。该最小身份端口与真实消费者单次 owner HERMES_HOME/native bootstrap 兼容，C2 验证父 ambient 错 HOME。既有环境其它值的继承不是“完整密钥隔离已证明”；真实消费者自身 env loader 已导出值优先的风险仍属未来生产核验，不能据 fixture 宣称解决。

### 3.5 子进程结果、失败和回执

| 情况 | 确定性处理 |
|---|---|
| rc=0 + stdout 单 JSON dict | 解析成功后再验证 card/toast；不使用 `stdout or '{}'` |
| card 缺失/None | 不设置 replacement card；否则必须 dict，原样交 P `_card_response` |
| toast 缺失/None/空字符串 | 不设置 toast；不凭空宣称业务成功 |
| toast 为 string | SDK toast.type=success，content 原文本；不是业务终态证明 |
| toast 为 dict | 按旧转换语义 type 默认 success，content 默认空，标量转 str；嵌套容器值拒绝，防错误类型未捕获；不另造 JSON RPC |
| toast 为其它类型或 card 非 dict/None | 整个响应拒绝，不先发部分 card 再抛异常 |
| card-only / toast-only / 两者 | 原 SDK 响应组合；toast-only 不能替换原卡 |
| `{}`、`{ok:true}` 等无 card/toast dict | 仅空 SDK ACK；不代称异步业务完成 |
| 非零、超时/OSError、空 stdout、非法/多 JSON、list/null、坏字段 | 通用有界 warning toast（如“知识审阅执行结果未确认，请检查回执。”），不回 LLM、不自动重试、不解析任意 stderr STOP 为成功 |
| 未配置/非法路径/身份拒绝/重复 | 固定短 warning toast，重复提示已处理或处理中；原卡不变，不能提示“绝无业务副作用” |

失败日志只记固定类别（configuration/path/auth/duplicate/subprocess/timeout/invalid_result），不写原 stdout/stderr/异常全文、原卡/按钮正文或真实 IDs。成功 card/toast 按协议传递，不追加跟踪字段。本设计只界定失败提示有界，不给成功业务 card 另加通用尺寸/schema 门禁。

### 3.6 真实消费者的无业务 I/O 夹具

源路径只读、禁止 import/执行顶层：

- `/home/pascal/.hermes/profiles/yinglong/scripts/jmap_card_action.sh`：Python shim，50–61 行固定项目 venv re-exec + runpy。旧 `.py` 线索不作为真实入口。测试只 AST/文本验证这种解释器协议，不运行 shim。
- `/home/pascal/workspace/yq-yinglong/skills/knowledge/scripts/wrapper/jmap_card_action.py`：150–151 行 flat 字段集合，`_project_flat_callback`（530–574）。
- 同目录 `jmap_weekly_review.py`：`_ACTION_MAP`、`map_action_name`（400–415）、`_CALLBACK_VALUE_FIELDS`、`extract_v2_callback_payload`（538–561）。
- 同目录 `jmap_placement_bindings.py`：`_NATIVE_ROUTER_CODE`（190–204）、`_native_host_router`（207–257）、其明确依赖的 timeout 常量及 `_extract_content`。这些是已有同步入口/异步业务消费者的边界，不能重做 detached 服务。

Q/test_consumer_boundary.py 用 AST 定位上述明确符号、保存源码 hash/符号范围；只提取受核常量与纯投影函数到内存最小命名空间，以 Mapping/Any/Optional 和只含真实 map_action_name 的 `_wrapper_module` 替身满足依赖，不 import 真 wrapper。未知 AST 形状/依赖增加即停止，不 execute 模块级其它语句。

运行 flat callback（detail→detail、defer→next、缺 action/card_id、错对应、额外非白名单键），真实 actor/chat/message_id 不变。源提取只证明字段/解析边界；adapter/loader 实际运行不允许用 AST 摘录代替。

native router 另提取已审阅的函数和固定代码字符串，注入假 `_CARRIER_STATE_ROOT`、fixture `shutil.which` 和受控 subprocess；不读取真实 carrier/root 或调用真实 handler。launcher 解析正反例实际经过其 JSON list、-c、bootstrap marker 逻辑，并检查每次重新解析、超时/坏 JSON/缺 marker/缺 launcher。第二层使用来自候选 U 的真实 `_launchers.runtime_command` 生成 argv，显式传隔离 Python、假 HOME，以及仅含 stub 模块的假安装根为 repo_root（不是 C/core，更不是运行 repo）。因此其清理 PYTHONPATH 后的 sys.path.insert 仍指向假安装根，仅导入 stub `hermes_bootstrap` 与 stub `agent.auxiliary_client.call_llm`。断言生成器自身来自 C/core、两个子进程模块来自假安装根，不加载真实 PM/bootstrap/model；该测试是“源码接口 + 生成命令兼容”，不是完整 PM/bootstrap E2E。

fixtures/native_launcher.py 只输出上述候选生成的 JSON argv；fixtures/knowledge_handler.py 从 stdin 接受 SDK 传来的扁平 payload，调用上述受限 fixture 端口，返回可核的 card/toast/ACK。均复制到假 owner 的 scripts/bin 后以固定 Python 执行。A/B/A、无 scope、ambient 错 HOME 验证 owner 不串；父环境不变；拒绝路径断言没有 handler/router/LLM 调用。不会运行真实 project venv re-exec、env loader、origin-update、navigation/store、detached worker 或真实模型；这些明确 NOT_VERIFIED，不能将本测试名写成业务 E2E PASS。

### 3.7 可复现制品、更新保护与持久化

无新增业务持久化需求；仅内存 token 去重和 stdin/stdout。制品清单不作 Kanban 第二状态源。

补丁顺序固定：core 独立应用 R/0001（基线 U）；plugin 按 R/0002→R/0003（基线 P）。不对最终候选再重复 apply。core 在 merge 冲突解决/自动合并语义审查后形成实际 main 合并 HEAD M，必须包含 L/U 双祖先；相对 U 的定制净差异只含 §3.2 三文件。候选合并所需本地 merge commit 留在隔离 core，不改 YQuant main 或运行 refs，不 push，不额外提交无关更改。Git bundle 保留 M 历史；内容重建从 U 导出完整树 +0001，与 M/实际 dirty 的对应文件及完整 tracked tree 对照；内容重建不声称生成了同一 commit SHA。插件保留 P HEAD 与有内容 hash 的 dirty overlay，不用 P HEAD 冒充未改源码。

清单由 Q/test_candidate_identity.py 的显式候选取证/重建用例生成；测试只写上节 E 文件、C/rebuild 和自己的 scratch。字段名严格沿 SPEC：schema_version、local_core、official_core、merge_base、official_plugin_repo、official_plugin_commit、subdir、candidate_core_head、core_branch、core_dirty_files、plugin_files、overlays、dependency_identity、checks。文件项为 path/sha256，overlay 项为 path/sha256/order/target；增加 merge parents、完整树 mode/blob、dist hash、consumer source hashes、G3 对比和重建摘要，不记录 secret env。checks 含 id/argv/cwd/native_exit/result/evidence/coverage/gaps，结果类 PASS/FAIL/NOT_EXECUTED/NOT_VERIFIED；可选拒绝附 OMITTED，native_exit 未取得用 null，不能填工具拒绝码充测试 exit。

受控目录来源方式：从 C/dist/feishu 复制到“假 HOME/plugins/feishu”进行 loader/更新保护测试；未来真实落地才按另行授权复制到实际受影响 profile 的同层目录。保留 P 原 manifest 名/version 兼容，只在外部 candidate-manifest 明确这是 P+overlay 定制；不冒充官方原件。安装目录无 `.git`、无自行编造的 `.install-metadata.json` catalog/source 记录，正常 CLI/dashboard custom update 应拒绝无来源的非 Git 目录。不得沿用原 catalog 的真实安装 row：未来需要由受支持操作受控转换来源，保存旧树/记录和 PM 锚点，不能只覆盖原 catalog 树后留下可 re-pin 身份。

离线必须运行以下真实 U 分支并对前后目录 hash 断言不变：

1. 目录发现/真实 PluginManager load，源是 fixture HOME/user，不是生产 profile；官方迁出 guard 不误触发。
2. `_pull_plugin_update` 和 dashboard update 的无 Git/source 拒绝路径；替身禁止所有 clone/publish/PM/activation，不能只模拟一个预设错误字符串。
3. `default_plugins._settled` 及 left_core `_installed_for_good` 对用户树的正常分支；调用 install_defaults/migrate_home 时把 install callback 置为若调用即失败，并只提供 fake home/feishu row。此专用用例在独立测试子进程中临时使假 HOME 的 lazy policy 允许、移除其 HERMES_DISABLE_LAZY_INSTALLS，所有目录/rows/catalog/installer 仍为 fixture，外网与真实安装保持禁止；必须实际走“已有用户树”分支，不能因总开关禁用而早退充数。允许其在假 HOME 写迁移标记，断言未替换插件。
4. 陈旧 catalog record、未完成自动安装标记、目录缺失/内容 hash 漂移的反例必须被本手册的更新前核对识别并 STOP；不得假称这些危险输入也天然受目录保护。实际生产这些状态未知，不为测试读取它们。

任何未来官方升级/插件重装前，先对完整 dist 与清单验 hash、核其安装是受控用户树且没有 catalog/source/owed 状态、核目标 U/P 是否仍为本组合。发现新版本/新依赖/本地差异，停止并在新隔离候选重建+复验；禁止 `plugins install feishu --force`、catalog re-pin 或直接手改运行文件“保定制”。这是一份本次运维的受控操作规程，不建设通用 updater、不更改自动更新全局策略。其效果必须由以上离线反例验证后才可交付候选。

## 4. 实现顺序与依赖环境

1. 主控读回三文档后释放既有 Implement 卡，确认允许范围及原有 dirty；T2 不执行后续步骤。
2. 固定 L/U/B/P → 独立 clone → core main merge U/逐冲突处理 → 接受飞书迁出 → 在新官方内容上最小 M3.1 分类。endpoints/tests 即使自动合并也复核；不逐历史提交重放、不整文件 ours/theirs。
3. 完整 P → 0002 表格 → 0003 知识/owner/authz；用薄接缝保持 adapter 不增长。建立无生产来源的 dist 和 Q 夹具，输出实际 patch，不是 stub。
4. 报告依赖缺失后，仅在后续卡已授权的 C/test-venv 准备必要测试依赖；禁止自动升级生产/系统依赖或调用生产 PM。U 的 pyproject/uv.lock 不改，采用其中 core、dev/test 依赖组（pytest、pytest-asyncio、anthropic 等），插件依赖采用 P 声明；解析后记录具体解释器/包版本、lock/manifest SHA 与安装 argv。若官方 lock 所需环境不可满足，停止报告，不随手换版本。已有用户态工具缺失先报告，不默认装 uv/升级 Python。
5. 核心测试、插件官方定向回归 + 新 K/H/O、实际 loader/消费者边界/更新保护/重建 → 清单冻结 → 独立 Validate 以同一内容 fresh 运行必需离线项；修复则重验受影响项和组合身份，不反复重复无影响用例。

测试期间不执行 `hermes` 主 CLI、gateway run/connect、plugin install/enable/doctor 或 PM install：这些可能触发自动发现/安装/激活；直接候选模块与真实 PluginManager 通过测试入口调用。外网只用于授权的固定公开源码/隔离依赖准备，测试本身无网络。fake SDK 不等于不安装 SDK：正常回执结构和官方请求 builder 回归需要候选环境的 lark-oapi，缺它导致关键 skip 是门禁缺口。

## 5. 离线测试矩阵、argv 与证据

### 5.1 统一启动环境

精确解释器 PY=`/home/pascal/workspace/yquant-investment/data/reports/2026-12-02-hermes-local-patch-merge-assessment/evidence/candidate/test-venv/bin/python`。Implement/Validate 必须先验证它符合上节并记录实际依赖；这里是计划路径，不代表已安装。

每次用干净子进程环境，不从 worker os.environ 原样传下去。只传 PATH（候选 venv/bin 与 /usr/bin:/bin）、HOME（自己的 `$TMPDIR/hermes-10-016/os-home`）、HERMES_HOME（同根 fixture-home）、TMPDIR（同根 tmp）、LANG=C.UTF-8、PYTHONDONTWRITEBYTECODE=1、PYTEST_DISABLE_PLUGIN_AUTOLOAD=1、HERMES_DISABLE_LAZY_INSTALLS=1、HERMES_ENABLE_PROJECT_PLUGINS=0、PYTHONPATH=C/core:Q。创建的空路径全在本 worker scratch；不继承真实 FEISHU/API/proxy/HERMES runtime/profile/managed backend 环境。pytest config 明确 `plugins.enabled=[feishu]`、`security.allow_lazy_installs=false` 仅在假 HOME，不能禁用待测 loader 本身。

在 pytest 收集前通过 `-p offline_guard` 加载 Q 的 guard；阻真实网络/模型与非 fixture 业务子进程、阻读取真实 profile/.env/state/真实 PM store、断言主测试进程所有 agent/gateway/hermes_cli 源模块来自 C/core，插件来自候选或假 HOME/plugins/feishu。§3.6 的模型端口子进程是明确例外：agent 与 bootstrap 只能来自假安装根的 stub，不能 import 任一真实模型实现。身份/重建用例另允许固定候选 Git 命令，以及运行 repo 的只读身份/保护摘要核验，禁止写运行 Git；不能用此许可执行生产 launcher。实际测试用到第三方库可来自 C/test-venv；标准库和解释器允许。SDK WS/event builder 使用 fake event/SDK transport，loopback/bot 也不连接；线程/协程资源测试结束清理。Q 中消费者源码只允许 §3.6 明确文件的只读解析，原文件顶层不能执行。

### 5.2 固定执行入口（以下是未来 argv，不是本阶段结果）

共同参数 `-p offline_guard -p pytest_asyncio.plugin -o cache_dir=<本 worker scratch>/pytest-cache`；全部 argv 中的 PY/C/Q/E/scratch 必须在结果清单展开为绝对值，不把省略号留作执行记录。

| 组 | cwd | PY 后面的精确测试参数（再附共同参数） | 绑定 SPEC |
|---|---|---|---|
| CORE | C/core | `-m pytest tests/agent/test_minimax_provider.py tests/agent/test_anthropic_adapter.py tests/agent/test_kimi_coding_anthropic_thinking.py -q --junitxml=E/candidate-checks/core.xml` | M1/M2、A-M |
| FEISHU | C/feishu/feishu | `-m pytest tests/test_feishu_table_markdown.py tests/test_feishu_knowledge_actions.py tests/test_feishu_knowledge_sdk_hops.py tests/test_feishu_approval_buttons.py tests/test_feishu_card_action_gateway_authz.py tests/test_feishu_clarify_choice_cards.py tests/test_feishu_sdk_executor.py tests/test_feishu_profile_scope_hops.py tests/test_feishu_ws_multiplex_isolation.py tests/test_plugin_packaging.py tests/test_tool_availability.py -q --junitxml=E/candidate-checks/feishu.xml` | T1/T2、K1–K5、H1/H2、O1/O2、A-T/K/SDK |
| INTEGRATION | C/core | `-m pytest Q/test_plugin_loader_and_update_guard.py Q/test_consumer_boundary.py -q --import-mode=importlib --junitxml=E/candidate-checks/integration.xml` | C1/C2、P1/P2、A-C/REP |
| IDENTITY / REBUILD | C/core | `-m pytest Q/test_candidate_identity.py -q --import-mode=importlib` | G1、A-ID/REP/SCOPE；写 identity.json/rebuild.json |

官方文件名已核 P 完整 tree；新 Q/知识测试明确为 Implement 新建，不能假装已存在。首轮 --collect-only 可用于核入口但不算运行 PASS；实际输出计数按 JUnit 解析，不把参数组合数当 pytest tests。不得用 -k 排掉失败、skip/mocking 掩盖关键 SDK/loader/消费者验收；官方相关测试因依赖跳过先补环境或 block。CORE 不发真实 provider 请求，相关客户端全部 fixture/mock。

### 5.3 必需断言与反例

| SPEC IDs | 必须实际覆盖 |
|---|---|
| M1/M2 | SPEC 全部型号正反例 ×五档/minimal/off；wire 不新增改名，M3/M2.x manual、Claude 新旧/mandatory/between-tools 与 Kimi 继续 U 断言；OpenAI M3.1 路由无新增 |
| T1/T2 | 实际 builder + 实际 send fake transport；首/中/末片表格，纯正文续片，一条消息每片 schema/width/原文/顺序一致；prefer_post 不覆盖；非表格 post/text、reply_to/metadata、首失败/部分失败不被后成功掩盖 |
| K1/K2 | `_build_event_handler` 注册指向真实 `_on_card_action_trigger`；四官方优先、知识、未知按钮、知识 key 空/非法；trusted actor/chat/message 覆盖按钮伪造，缺 actor/chat 不启动，缺 message 空且不伪造；零 synthetic/agent turn 计数 |
| K3 | P authz 真函数，不只 mock True/False；admin/allowlist 以 open/user/union 命中、gateway pairing 允许和拒绝，DM/group/forum/cache miss；required_chat 额外绑定，空 actor/chat 拒绝 |
| K4/K5 | 未配置/根外/不存在/目录/symlink 逃逸/根内合法，`.sh` Python fixture；token 首次/重复/TTL/空 token，前次 handler 失败再重复不启动；不声称并发事务或跨重启幂等 |
| H1/H2 | card-only/toast-only/card+toast/ACK 的 SDK 对象；非零/8s timeout/OSError/坏多 JSON/list/null/空 stdout/STOP/错误字段类型；原卡不误替换、失败有界不泄漏、不自动 retry |
| O1/O2 | A/B 正确 scope 构造，A→B→A SDK 回调、无 scope/错 scope；owner handler/chat/scripts/HOME 快照保持、父环境不变；官方 executor copy_context/关闭重建/主动关闭拒绝、WS 重连和 replay 后同一知识入口 |
| C1/C2 | §3.6 真源码 hash 关联的 flat parser/native router，假 A/B HOME、错 ambient、fresh launcher JSON/-c/marker、stub model I/O、缺 launcher/错误 argv/timeout 拒绝；不称完整业务 E2E |
| P1 | 新进程真实 U PluginManager → 候选 user 插件 register；恰一 Feishu adapter；实际适配器/工具函数来源路径正确，原 manifest 的五个 doc/drive 工具可注册（假配置值，不发请求）；无 legacy guard 遮蔽、无生产插件 |
| P2 | 干净 U/P+有序 overlay 重建 hash 一致；真实更新拒绝/迁移已存在树跳过，stale record/owed/diff 的停止反例；不执行线上更新 |
| G1 | L/U/B/P、main 双祖先/独立对象、完整树/overlay/dirty hash、精确 diff、adapter ≤4355；运行 repo 保护摘要和项目既有 dirty 前后一致 |

官方测试若未覆盖某个本表必要输入，在 §3.2 新测试补入，不靠历史 AST 探针代替。测试 H2 超时可用 mock TimeoutExpired 断言 timeout=8，另用无副作用 fixture 验实际 stdin/stdout 子进程；不必真实空等每个 8 秒。所有结果绑定最终内容清单；有任何必需 FAIL/NOT_EXECUTED/NOT_VERIFIED 不交付候选 PASS，生产未验证项则按授权边界独立列明。

## 6. 部署手册与恢复锚点（仅编写，另行授权后执行）

### 6.1 最小受控落地顺序

本节不是 T3/T4 的操作许可。部署前由主控/Pascal 明确候选组合、实际受影响 profile/unit、窗口、允许真实测试及恢复对象；未批准不能运行下面动作。

1. 接收独立候选 PASS 的 M + 工作树/完整插件/overlay/依赖 hash，不再 fetch 最新 main；保留旧运行内容和本地历史。枚举实际调用运行 core/PM 的入口，源码目录写入可能影响后续 import、CLI 和子进程，不能将 --no-restart 当零影响。
2. 在任何生产写入前备齐 §6.2 锚点，先查第一次启动的 config/state/schema 迁移及旧版可读性。未确认的格式迁移禁止猜为无迁移；存在不可逆写入且未具备恢复/停止方案则不切换。
3. 受控窗口内，按已审阅固定 M 落入运行 main，保留旧 dirty/refs；不能临场运行通用 upgrade 追踪 upstream/main。既有 upgrade 脚本只可在新授权精确目标/参数下复用其适用的 PM 安装/验证能力；manifest 可达性不是插件移植。若其公开入口不能消费精确候选且保证不产生未经审阅 merge，停止，另行确认最小执行方式，不在本链重写脚本。
4. 受影响 profile 配套落入验收 dist，不能先启动裸官方再补。若原安装为 catalog/Git，先备旧树/来源及依赖选择，再通过受支持 remove/放置/enable 流程转换为受控目录来源；remove/enable 可触发 PM、配置与 gateway 激活，必须属于本次另行授权和停机窗口。禁止只覆盖树却留下 catalog row；没有受支持且可恢复的转换方式就不操作。
5. 检查 owed/installing/placed 标记和来源冲突：不能用“删标记”伪称完成；解决需由实际安装/启用操作核实。受控目录须在新 core 首次普通启动前到位；核实际插件 isolation/managed policy 是否允许平台，不能自动放宽权限。PM 只在授权环境准备/验证，官方保护/依赖冲突保持拒绝，不移除不兼容插件求绿。
6. 发布对应 launcher/PM selection 后核 `--print-runtime-command` 安装所属 core/Python/home；只重启已授权既有 unit，不新建服务/第二 bot。核旧 PID 退出、单实例、实际加载组合、两个实际 profile 的合法授权正反例。Dashboard 现有入口修正仅独立收尾，不能混入本候选任务。
7. 在新授权下做最小真实点击/导航/card-toast/message_id 原消息更新、表格长回复和实际模型测试，逐项读回实际结果；检查服务健康与 profile writer PID 新鲜度，不能用旧 connected 状态充数。候选 fixtures 不代替这一步。

### 6.2 分对象恢复表

下表中的“部署记录”指未来授权部署阶段的受保护本地记录，不是本链已存在资产。涉及凭据的备份由授权操作者以既有安全机制保管，只记句柄/存在性，不复制到 docs/E/Kanban，也不授权本链读取秘密。

| 对象 | 生产写前必须生成/核实的锚点 | 失败时操作顺序与验证 |
|---|---|---|
| core Git/源码 | 实际旧 HEAD/main/refs、dirty 完整保留材料、可恢复源码副本、部署 M/完整 dirty hash、候选 bundle | 停止新写入与新启动，保留失败现场；按已批准路径定向恢复旧源码/refs/dirty，不 reset/clean 丢未知工作；核旧 HEAD 与内容，不仅 `hermes --version` |
| Feishu 插件/来源 | 每个实际 profile 的旧完整树、原启停/来源/安装元数据、旧依赖声明、dist hash/overlay | 与 core 配套恢复，旧 core 内置/旧插件 guard 关系也恢复；核单一平台注册/工具来源，不能新 core + 裸旧插件混搭 |
| PM 解释器/依赖 | 旧 selected generation 和 store Python 的实际位置/可用性、候选依赖选择、还原选择的受支持接口和旧环境保留 | 停新子进程，再恢复旧 selection/入口，核安装绑定解释器及依赖；不删除旧 generation/venv；源码 ZIP 不包含这些 |
| launcher/命令 | 实际已发布 shim、所属 repo/Python、PATH 解析结果、旧可用入口及恢复句柄 | 恢复原发布入口和选择，再验证机器 argv/bootstrap 所属；不能靠旧长驻 PID 仍活着推断新子进程正确 |
| profile 配置/授权/发现 | 实际受影响 profile 的最小配置差异、受保护恢复材料、合法 actor/chat 授权核验方法、实际 plugin policy/来源 | 保留官方授权，不恢复隐式空名单放行；恢复配置须与插件来源/PM 联动，不重放真实 callback；不向日志输出秘密 |
| profile/state/schema | 已核首次启动迁移列表或无迁移证据、状态一致性备份、旧版读取检查、切换后新数据保留/处理规则 | 格式未兼容则停止旧程序读取新状态；新数据先保护，不整目录覆盖或自动恢复旧 DB；需要业务数据恢复/新授权时保持停机报告 |
| unit/进程/Dashboard | 实际 unit 配置/入口/环境文件引用的安全备份和旧启动路径、旧 PID/单实例基线 | 按已授权范围停止失败实例、恢复既有 unit/入口并定向启动；验证新 PID/单实例/真实代码；不自动 daemon-reload、扩 unit 或创建新服务 |
| 真实业务链 | 授权测试输入和真实状态读回的最小证据，避免真实 PII 入公开记录 | 超时/坏结果可能已产生副作用，先核既有回执/业务状态再人工决策；不因失败重放知识动作，不把源码 rollback 称业务撤销 |

恢复顺序为“停止新增副作用 → 保留现场/新状态 → 判断状态兼容 → core+插件+配置配套 → PM/launcher → unit → 实际身份/健康/业务读回”。任一对象缺锚点时不进行依赖它的生产动作。现有 create_zip_backup 只遍历源码 repo 且有排除，rollback_from_manifest 以 Git/源码为主；脚本 exit 0/‘回滚完成’不等于全栈恢复。

### 6.3 候选失败处理与未验证风险

| 风险 | 当前控制 | 失败处理 |
|---|---|---|
| 固定来源缺失/漂移 | 固定身份与完整树比对 | 留候选现场 block，不改 U/P |
| G3 不能不增长 | 两叶模块/有限接缝 | 先报具体豁免，不扩大拆分 |
| 官方鉴权收紧 | 真实 helper 的正反例 | 不复制弱授权，真实配置待部署授权核验 |
| 更新/自动迁移覆盖 | 受控用户树、无 catalog/Git/source、hash 与 owed 检查 | 反例不满足则 block，不删门禁或改通用更新器 |
| 消费者字段/bootstrap 不符 | 真源码关联的纯边界 fixture | 不改外项目；确需外项目改动请求新范围 |
| 依赖/工具/runtime 被拒 | 必需测试原生结果 | 必需缺口 block；可选诊断记 OMITTED，不换工具/包装/解释器重放被拒动作 |

生产实际 handler 配置、合法用户名单、密钥继承优先序、PM/插件/profile/unit 完整锚点、首次启动状态兼容、真实模型和客户端显示均 NOT_VERIFIED。它们不靠本链越权取证；也不能把当前必需离线测试缺口混到这些生产未验证项中。

## 7. Design 自检与交接

### 7.1 本阶段验证与证明边界

T2 只交付本 Design。RFC/SPEC V1.0 保持只读；静态检查需核三文件存在、互引/相对链接、四个固定 SHA、字段/矩阵映射、allowlist 与非目标、无尾空格/缺终止换行，执行定向 git diff --check，并对未跟踪新文件补无 index 的空白检查。实际 argv/native exit 和文件 hash 登记在本卡 completion，不把本表未来测试写成已运行。

本阶段未 clone/merge、未创建完整候选/overlay/环境、未运行 CORE/FEISHU/INTEGRATION/IDENTITY 矩阵，也未验证生产。实现门禁前无需要另作需求裁定的开放 blocker/major/minor；后续按矩阵真实结果裁定，工程失败不能以本句话免验。

### 7.2 交接条件

- 交付三层独立文档的一致 Design，工程选择以本文件精确路径、文件表、函数边界、补丁顺序、测试与恢复手册为准；主控读回后才释放既有 T3，不由 Principal 自行启动实现。
- 实现者可在精确文件内自行选择小 helper/fixtures 组织、定向检索及修正常规测试错误，不得另选插件来源/注册方式、改变字段/鉴权、扩大文件范围或运行副作用。
- 全部适用离线 A-ID/REP/M/T/K/C/SDK/SCOPE/HANDOFF 需独立 Validate；必需项缺失则 block，不称候选 PASS。无开放 blocker/major/minor 才可完成阶段。
- 本卡已存在下游 Implement/Validate 链，Design 完成用 kanban_complete 交接，不新增同卡 review 或重复阶段；不修改下一卡的 blocked 门禁，不创建新任务正文镜像。

## 版本记录

| 版本 | 日期 | 更新内容 | 负责人 |
|---|---|---|---|
| V1.0 | 2026-12-02 | 固定候选层次/完整来源、两叶模块不增行接缝、可信知识桥接、真消费者边界 fixture、受控目录更新保护、离线 argv 和分对象生产恢复手册 | YQuant-Principal |
| V1.0 范围补充 | 2026-12-02 | Pascal 同意新增唯一候选测试修改路径 `feishu/tests/test_feishu_profile_scope_hops.py`，纳入 0003；行为、隔离断言、官方版本和生产禁区不变，RFC/SPEC 不改 | Pascal 授权 / YQuant 登记 |
