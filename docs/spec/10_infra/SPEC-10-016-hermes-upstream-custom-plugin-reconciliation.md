# SPEC-10-016：Hermes 官方合并与定制插件兼容契约

## 元数据

| 项 | 值 |
|---|---|
| 状态 | Draft：供主控 RFC/SPEC 门禁；非 Implement/Validate/上线结果 |
| 作者 | YQuant-Principal |
| 创建日期 / 最后更新 | 2026-12-02（Asia/Shanghai） |
| 版本号 | V1.0 |
| 来源 RFC | [RFC-10-016 V1.0](../../rfc/10_infra/RFC-10-016-hermes-upstream-custom-plugin-reconciliation.md) |
| 目标模块 | 10_infra / 隔离 Hermes core + Feishu 定制插件候选 |
| 适配 Agent | yquantprincipal（Design）、yquantdeveloper（Implement）、yquantreviewer（独立 Validate） |

## 1. 需求摘要与适用关系

固定官方 core/插件身份，在隔离候选 merge 官方后迁移必要本地增量，保持 M3.1 Anthropic、interactive 表格和知识卡确定性桥接。官方鉴权、SDK、scope 为主体；知识桥接保持 owner 与可信事件边界。最终验收对象是配套 core/plugin/overlay/测试身份，不是 Git 冲突是否消失。本链不部署，生产业务链未验证不得写成 PASS。

10-013 继承 M3.1 行为，不照搬其历史候选 SHA、行数 diff 或旧 Claude 策略；非目标 provider 以本次固定官方为基准。10-015 历史真实点击/冷启动证据不是当前候选 fresh 验收，也不授权本链读取实际 profile 状态、凭据或发送。10-006 及 PM 修复能力只读复用，不改历史文档、升级器或补丁 YAML。报告 §9 优先于其早期生产执行建议。

## 2. 范围、路径及身份

### 2.1 本阶段文件 allowlist

本卡只新建以下两个契约文件，必要静态证据仅可落到 §2.2 同主题 evidence；不创建 Design、不改源代码、模板、配置或旧契约。

- `docs/rfc/10_infra/RFC-10-016-hermes-upstream-custom-plugin-reconciliation.md`
- `docs/spec/10_infra/SPEC-10-016-hermes-upstream-custom-plugin-reconciliation.md`

项目工作目录固定 `/home/pascal/workspace/yquant-investment`。下一阶段独立交付目标为 `docs/design/10_infra/DESIGN-10-016-hermes-upstream-custom-plugin-reconciliation.md`，本阶段仅声明路径，不以链接存在冒充文件已交付。

### 2.2 后续候选范围（须 Design 精确化，不是本卡写授权）

| 对象 | 约束 |
|---|---|
| 候选根默认位置 | `/home/pascal/workspace/yquant-investment/data/reports/2026-12-02-hermes-local-patch-merge-assessment/evidence/candidate/` |
| core / feishu 默认目录 | 上述根下 `core/`、`feishu/`；Design 定义完整插件仓库与 `feishu/` 子树的确切层次，不能把 12 份快照作为完整源码 |
| 生产 core | `/home/pascal/workspace/hermes-agent` 只读，不改文件/refs/index，不添加 worktree、不共用 objects/alternates，不改现有 submodule |
| 固定身份 | L=`580394c03c84f8c347a7681150429bd6fb4de4bb`；U=`2ec6d6b36735b3d67b60c638ec1df351bb88a774`；B=`47676981f55de91231fdeef2f0eec47e7c209e78`；P=`5704038b05eb6ff476036b2eef03c02aed6a91c6`（NousResearch/hermes-official-plugins / feishu） |
| core 最小定制范围 | 相对官方合并结果只补 `agent/anthropic_endpoints.py`、`agent/anthropic_adapter.py` 的 M3.1 分类和对应 `tests/agent/test_minimax_provider.py` 回归；官方 merge 的其它文件变化不误算新增定制范围 |
| 飞书最小定制范围 | 官方插件内 settings/owner 快照、有限 action routes、表格 send/builder 接缝、独立知识桥接/渲染叶模块和必要回归；Design 必须列精确相对路径，不允许“任意 feishu 文件” |
| 超长文件 | 已知 P 的 `feishu/adapter.py` 为 4355 行（静态快照）；禁止默认扩张。相对 P 保持不增行并采用最小叶模块/接缝；其它超长触及文件也适用 AGENTS G3。不得压成无意义长行作弊，不做无关大拆分；无法满足先申请具体豁免 |
| 临时环境/探针 | 当前执行 profile scratch；有效候选与交付证据不只放 24h 清理的 scratch |
| 禁改 | Yinglong 项目/profile、运行插件、生产 PM/launcher/profile/unit/DB/交易/cron；项目升级器和 YAML 只读 |

候选本地分支保持 `main`；独立复制/clone 不允许 `--shared`、对象 alternates、运行 `.git` 链接或在运行 repo 建 worktree。候选 merge 必须能追溯 L/U 两历史，内容以 U 为主；不 reset 抛弃本地提交，不跟踪移动 upstream/main。T1 不执行 clone/merge/commit。

## 3. 功能规格

### 3.1 固定合并和插件来源

| 编号 | 行为 | 通过条件 / 错误边界 |
|---|---|---|
| F-I01 | 固定身份与顺序 | 固定 L/U/B/P → 独立候选 merge U/解决冲突 → 新官方基线迁本地增量 → 配套组合验证 → 另行生产落地。漂移报告并停相关分支，不擅改 pin |
| F-I02 | 官方迁出飞书 | 接受旧 `plugins/platforms/feishu/adapter.py` 及迁出测试删除；不得恢复内置 adapter 或 `tools/feishu_doc_tool.py` 绕过官方 inactive guard |
| F-I03 | 单一完整插件 | 完整 P 树及 manifest/依赖/注册模块可解析；隔离 loader 中单一 Feishu adapter 和官方既有工具注册，无 legacy 遮蔽、无第二服务 |
| F-I04 | 最小差异 | 自动合并 endpoints/tests 同样审查；不整文件 ours/theirs，不逐提交重放所有历史，不复制旧线程/scope/弱鉴权 |
| F-I05 | 可复现制品 | 完整固定官方源码 + 有序本地 patch overlay + hash 清单；在另一干净隔离目录按同序重建得到同样定制文件哈希和行为，不能只交付手改安装目录 |
| F-I06 | 更新保护 | 定制来源清楚标识 U/P/overlay；正常官方迁移/更新不得默默覆盖为未定制 catalog 插件。Design 指定实际固定版本支持的保留/拒绝方法并离线验证；不假定存在某个未核实的 `pin` 参数，不改通用 loader/update 内核 |

官方 catalog 安装是 per-profile 且可能自动迁移/延迟安装。候选采用隔离 HOME/插件目录，只触达候选制品；不把“迁移会自动安装”当定制 overlay 已部署的证明。若官方现有配置无法提供所需保护，手册须采用可验证的受控安装来源和更新前差异检查/停止步骤，不建设通用平台；没有可信保护路径不得放行候选交接。

### 3.2 MiniMax M3.1 Anthropic

| 编号 | 输入 | 必需输出 / 约束 |
|---|---|---|
| F-M01 | model 字符串 | strip/lower/取最后 `/` 后段后，精确等于 `minimax-m3.1` 或 `minimax-m3-1`，或以前缀加 `-` 起始才匹配；非 str/空值 False；不得修改 wire model 字符串 |
| F-M02 | M3.1 + enabled True + low/medium/high/xhigh/max | `thinking.type=adaptive`，`output_config={effort:原档位}`；thinking 无 `budget_tokens` |
| F-M03 | M3.1 + enabled True + minimal | effort 映射为 low，不用默认 max |
| F-M04 | M3.1 + enabled False | kwargs 同时省略 thinking/output_config；不发 `thinking.type=disabled`。此 off 不证明服务端停止思考 |
| F-M05 | M3/M2.x、Claude/Kimi 等 | M3/M2.x 保留 manual；Claude/Kimi 等采用 U 当前策略并通过相应回归，不以旧 adapter 覆盖 U 新模型规则 |
| F-M06 | OpenAI-compatible provider | 不新增 M3.1 OpenAI route、不改官方已有其它 provider 路由、fallback 或 profile 模型配置 |

必测正例含 `MiniMax-M3.1`、`MiniMax-M3.1-Flash`、`minimax/MiniMax-M3.1-Flash`、`MiniMax-M3.1-Flash-Preview`、带 vendor 的 Preview、`MiniMax-M3-1` 及横杠 Flash-Preview。反例含 M3、M3-Flash、M31、m30、M3.10、m3.11-Flash、m3-10、m3-1x、not-minimax-m3.1、空串、None。这些是输入样本而非保证当前 provider 服务可用。

### 3.3 表格消息与分片

| 编号 | 输入 | 必需输出 / 约束 |
|---|---|---|
| F-T01 | 本地既有 pipe-table 识别样本 | 保留 `_MARKDOWN_TABLE_RE` 语义 `^\|.*\|\n\|[-|: ]+\|` + MULTILINE，不借本次增加一般 Markdown parser |
| F-T02 | 表格或 prefer_interactive | msg_type=`interactive`；JSON 为 schema `2.0`、config.width_mode=`fill`、body.elements 为包含该分片原文的 markdown 元素；prefer_post 不得覆盖表格路径 |
| F-T03 | 整条格式化消息含表格 | 在 truncate 前整体计算 interactive 偏好，传播给每片；即使后片无 Markdown marker 也必须 interactive、schema/width 一致，分片正文不得丢失/混入其它片 |
| F-T04 | 非表格 Markdown / plain | 保留 P 对应 post/text 格式、官方 send/retry/reply_to/metadata 行为；不能把全部消息强制卡片化 |

一次性移植 regex + send + payload 和回归；只改 builder 或只测 builder 不通过 F-T03。替换上游“表格必须 post”的冲突断言为本契约，不同时要求互斥结果；其它官方非表格断言保留。

### 3.4 知识卡路由、owner 和授权

| 编号 | 行为 | 必须满足 |
|---|---|---|
| F-K01 | SDK 同步入口 | `_on_card_action_trigger` 可达知识专用 handler；接受 event/action_value/loop 关键字；官方四种 routes 优先序不变，知识路由在 synthetic 前，不能把知识点击变 `/card` COMMAND/agent turn |
| F-K02 | owner 快照 | adapter 在正确官方 profile scope 内构造时解析 `knowledge_action_handler`、`knowledge_action_chat_id` 和 owner scripts 根；回调使用该快照，不在 SDK 线程读 scoped env/home。extra 非空值优先，兼容旧 `FEISHU_KNOWLEDGE_ACTION_HANDLER` / `FEISHU_KNOWLEDGE_CHAT_ID` 的官方 scoped 读取 |
| F-K03 | 路径边界 | expanduser/resolve 后为 owner scripts 根内普通文件；路径外、目录、不存在或 symlink 逃逸都不启动子进程。允许根内合法 resolved 文件，不按扩展名改变解释器 |
| F-K04 | 可信身份 | payload=dict(action_value)，再以 operator.open_id/context.open_chat_id/context.open_message_id 覆盖 actor/chat_id/message_id；按钮伪造值不可胜出，缺字段不能用按钮值补齐 |
| F-K05 | 官方鉴权 | 复用 P 的 `cards/authz.py::is_operator_authorized` 等既有能力；从可信 event 传 open_id/user_id/union_id 和实际 chat。叠加配置 required_chat，缺 actor、缺实际 chat、chat 绑定不符、官方拒绝均不启动 handler；不得复制旧空集合默认允许 helper |
| F-K06 | 合法用户兼容 | 显式 admins/allowed users、多 ID、gateway pairing、DM/group/chat cache 分支按官方判定通过/拒绝；不能只测拒绝，也不能为旧隐式放行取消官方授权。缺生产配置证据标未验证，不猜用户名单 |
| F-K07 | 去重 | 复用 P 的 callback token 去重及既有 TTL 窗口；窗口内已登记的 token 再次到达（含前次失败）不重复启动，过期/空 token 保留官方行为，不伪造业务幂等键；不新增全局并发或跨重启 exactly-once 保证 |
| F-K08 | fail closed | handler 未配置、坏路径、身份/授权拒绝、重复、子进程失败/超时/坏输出都返回有界失败/提示响应，不能回落 synthetic/LLM；不自动 retry handler |

可信 message_id 缺失时保持覆盖为空、不伪造 token/UUID。桥接不得凭空声称可更新原消息；下游要求 origin 绑定的动作按自身契约拒绝/降级，不增加新的业务写入授权。F-K05 对 actor/chat 非空的要求来自当前消费者绑定边界，不是扩展一个新的通用授权系统。

知识输入 key 存在但为空/非法时仍应 fail closed，不能因普通 truthiness 判断漏到 synthetic；未知非知识按钮保留官方 synthetic 行为。遇同时携带官方 action 和 knowledge_action 的值保持官方四 routes 优先，测试明确不会多路执行。

### 3.5 子进程协议与响应

| 编号 | 输入 / 状态 | 结果 |
|---|---|---|
| F-H01 | 合法 handler 调用 | 固定 Python（既有 `sys.executable` 协议）、argv 为解释器+resolved handler，shell=False，text stdin 单个 JSON；capture stdout/stderr，timeout=8 秒，check=False；不按 `.sh` 调 bash，不从 payload 拼命令 |
| F-H02 | returncode=0 + stdout 单个 dict JSON | 接受对象；card 字段若有则传 SDK card，toast 为 dict 或兼容旧 string；card-only、toast-only、card+toast 均支持 |
| F-H03 | ACK 如 `{ok:true}`，无 card/toast | 只返回空 callback ACK，不替换卡，不宣称业务完成；已有 detached worker 可继续，但本链不启动真实 worker |
| F-H04 | toast-only | 返回 toast，不设置 replacement card；不得误替换原审阅卡 |
| F-H05 | 非零退出、timeout、OSError、非 dict/多 JSON/非法 JSON/空 stdout | 不作为业务成功；有界通用失败提示，无 LLM fallback；不得暴露原 stderr、秘密/正文，不承诺“绝未写入” |
| F-H06 | rc=0 + 空 stdout/STOP | 空 stdout 不是合法 JSON，即便真实业务用 stderr STOP，也不能当成功或重放；仅保留 adapter 层失败语义，不解析任意 stderr 为新业务协议 |
| F-H07 | 子进程上下文 | 不把 contextvars 继承当事实；不全量导出 secret scope，不在共享 gateway `os.environ` 中切 profile。确需最小 env/cwd 必须由已核接口支持、单次调用设置并测试，不能修改外项目来补齐 |

F-H02 的 card/toast 按旧协议类型处理；错误类型不应触发未捕获异常/agent turn，Design 给出确定性有界拒绝细节，不引入通用 JSON RPC 或新 schema。有效空 dict 可作 ACK；空 stdout 与 `{}` 不等价，不沿用 `stdout or '{}'` 将空输出伪装成功。同步入口与异步业务完成是不同层次，“不回落 LLM”约束 adapter 分派，不禁止既有业务消费者在独立授权下按原模型流程工作。

## 4. 消费者与 bootstrap 接口

### 4.1 静态核查结论（非当前 E2E）

实际 profile shim 为 `/home/pascal/.hermes/profiles/yinglong/scripts/jmap_card_action.sh`，不是任务线索的 `.py`。shim 是 Python，固定项目 venv re-exec 后运行 `/home/pascal/workspace/yq-yinglong/skills/knowledge/scripts/wrapper/jmap_card_action.py`；未读取实际 FEISHU_* 配置，不能宣布当前启用它。

真实 wrapper 已有同步导航与 placement/save detached worker。其 `wrapper/jmap_placement_bindings.py:207–251` 每次用 `shutil.which('hermes')` → launcher `--print-runtime-command --module agent.auxiliary_client` → JSON argv（要求 `-c` 和 `import hermes_bootstrap; ` 标记），按单次 env 绑定 owner HERMES_HOME，再通过既有 auxiliary call_llm 路由。U 的 `hermes_cli/_launchers.py:39–84,506–520` 保留上述接口；生成命令清理 PYTHONHOME/PYTHONPATH/VIRTUAL_ENV，采用安装所属 Python/bootstrap。不能把它改成项目 venv 直接 import Hermes 依赖或固定某一 PM generation。

receipt/helper 与 origin-update 路径另有 owner env loader，已有导出值优先；因此“缺 Python contextvars”不能证明原消费者无 bootstrap，同样不能证明所有 inherited env 的 owner 隔离成立。不得把这些 loader 改写成在 gateway 全局环境切 profile。

### 4.2 必须保留的消费者数据边界

| 对象 | 合约 |
|---|---|
| 扁平 callback | 保留 `knowledge_action`、`action`、`card_id` 等原按钮业务字段，可信 transport 最后覆盖；wrapper 已支持 actor/chat_id/message_id 白名单 |
| 导航闭集示例 | detail→detail、defer→next；不改成仅 `candidate_id`，不允许缺 action 时由桥接猜测；未知动作由消费者已有拒绝处理 |
| origin message | 传真实点击 message_id，不以 synthetic UUID/token 替代；现有 sealed origin mapping 的授权/TTL/内容验证仍属消费者，不在 adapter 复制 |
| ACK 与终态 | 同步 ACK 不等于保存/placement 完成；不能因 handler 超时假定未产生业务副作用或重新提交 |
| native bootstrap | launcher/runtime/model 端口是既有消费者边界；测试以假 owner、假 launcher 或隔离候选 launcher、stub model 路由验证，不调用生产 `hermes` 或真实 handler |

Design 必须安排无业务 I/O 的兼容夹具，按已核真实代码接口构造，记录真实源码版本/哈希或片段位置；不能仅写一个与真实消费者无关的“打印 owner”假脚本便宣布 E2E。可以验证选定纯边界函数/源生成接口，不得 import/运行真实 handler 顶层来碰真实状态、env 或 detached worker。若要运行真实消费者/修改其源码，先请求独立授权；本链不能假借只读验证执行真实业务。

## 4.bis 持久化与制品契约

无新增业务持久化需求：模型 kwargs、分片策略和 callback envelope 都在内存/子进程管道中；既有业务状态/回执不迁移。token 去重沿用 P 的内存机制，生命周期与 adapter 相同，不新建 DB/队列。

Design 为同主题 evidence 定义固定候选来源清单，最少字段如下；这是可复现制品/验证记录，不是新的 Kanban 状态镜像：

| 字段 | 类型 | 必填 / 派生 | 生命周期 / 隐私 |
|---|---|---|---|
| schema_version | int | 固定 1 | 随本次候选保留；工程元数据 |
| local_core / official_core / merge_base | string | §2.2 三个完整 SHA | 同上，不存凭据 |
| official_plugin_repo / official_plugin_commit / subdir | string | NousResearch/hermes-official-plugins / P / feishu | 同上 |
| candidate_core_head / core_branch | string | 实际候选 HEAD；main | 同上，不能写假 commit |
| core_dirty_files / plugin_files | array | 相对路径与 SHA-256；记录未提交差异及插件完整内容身份 | 验收前保留；不纳入 profile/.env/state |
| overlays | array | 每项 path、sha256、order；core 与 plugin 分别标明目标 | 实际补丁不可只记名称；验收前保留 |
| dependency_identity | object | 候选解释器、官方 lock/manifest 或隔离依赖选择身份 | 不能混为生产 PM 已准备，不记录 secret env |
| checks | array | id、argv、cwd、native_exit、结果分类、证据路径、覆盖/缺口 | 随候选保留；输出仅脱敏 fixture 与有界类别 |

上述字段命名是本交付格式，Design 选择文件精确路径并沿用，不让不同 worker 重命名。结果分类为 PASS/FAIL/NOT_EXECUTED/NOT_VERIFIED；可选被拒动作可注明 OMITTED，不能转换成 PASS。验证绑定候选内容哈希，改动后重验受影响项，未提交变更不能只用 HEAD 代表。

候选与证据在本项目 `data/reports/2026-12-02-hermes-local-patch-merge-assessment/evidence/` 下，不存放 docs/临时任务目录，不自动公开/推送。保留至本链交接完成且主控确认后续处置，不自动 TTL 删除有效候选；敏感数据、真实 actor/chat/message_id、原消息正文不进入清单与日志。数据忽略规则不变，本地存在不等于远程备份。未来生产一致性备份由授权部署阶段执行，不能将本清单代替它。

## 5. 验收标准与裁定

| 编号 | 阶段 | 必需验收 | 证据方式 |
|---|---|---|---|
| A-DOC | T1 | 两独立文件存在、互引、身份/保留/非目标/矩阵齐全，无隐藏需求冲突；不创建 Design/实现 | 文件静态核查；两文档定向原生 diff --check |
| A-DES | Design | 精确路径/修改文件 allowlist/隔离方法/完整 P 来源/overlay/不增行接缝/测试 argv/更新保护/部署恢复手册闭合 | 三层文档一致性，主控阶段门禁；缺具体豁免先 block |
| A-ID | Implement + Validate | 固定 L/U/B/P、独立 repo、main、双历史可追溯、运行 repo 未写、无 legacy 注册遮蔽 | Git 原生只读身份/关系及候选源/overlay 哈希、保护范围比对 |
| A-REP | Implement + Validate | 完整插件可重建、相同 overlay 顺序得相同定制哈希、更新不静默覆盖 | 干净隔离重建/加载/受控更新保护反例，不接生产 bot |
| A-M | Implement + Validate | F-M01–06 | §6 的 M 矩阵，目标和官方非目标请求构造回归 |
| A-T | Implement + Validate | F-T01–04 | builder + 实际 send fake transport；不只 AST/函数摘录 |
| A-K | Implement + Validate | F-K01–08、F-H01–07 | 实际 SDK dispatcher fake event → fixture handler → SDK 回执；路由/鉴权/失败/去重/owner 反例 |
| A-C | Implement + Validate | §4 消费者 bootstrap/字段边界与官方 scope 集成 | 与真实源码接口关联的隔离 fixture；fake native router，不调用真实业务；分别报告静态/运行覆盖 |
| A-SDK | Implement + Validate | 官方 SDK context/WS/重连/回放与四种卡路由不回归 | 官方定向测试 + A→B→A/无 scope/错误 scope 矩阵，fake SDK/transport |
| A-SCOPE | 全链 | 修改范围/行数/副作用限制/证据真实 | scoped diff、行数对比、命令 native exit，禁止生产测试或权限绕行 |
| A-HANDOFF | 候选交付 | 组合身份、全部必需离线结果、部署与完整恢复边界、生产 NOT_VERIFIED 清楚 | 独立 reviewer 裁定；不得以开发者自测或历史测试替代 |

本阶段仅执行 A-DOC；其它行是后续必需交付，不能在 T1 勾选 PASS。候选 PASS 要求所有适用离线必需项通过，任一缺失/拒绝为阻塞，不削弱矩阵。生产 E2E/服务启动/真实模型不在候选授权内，必须明确未验证，不能要求为候选 PASS 越权运行。无依据新增的可选建议不是门禁。

## 6. 测试矩阵与执行要求

以下是后续测试规格，不是本阶段测试结果。Design 先在完整固定树核实现存测试入口，给精确解释器/argv/cwd，必要新增回归落入明确 allowlist；不捏造测试名或依赖已装。保留官方有关用例，冲突表格断言按本契约修改。

| ID | 正例 / 反例 | 必需断言 |
|---|---|---|
| M1 | §3.2 正例 × 五档、minimal、off；型号近似反例 | adaptive/effort/no budget；off 两字段均缺；不改 wire model |
| M2 | M2.x/M3、U 的 Claude/Kimi 相关场景 | 官方当前行为不回归；不新增 OpenAI M3.1 逻辑 |
| T1 | 单表格、prefer_post+表格、普通 Markdown/plain | schema/width/正文结构正确；后两类保持 P |
| T2 | 长消息表格在首/中/末片；后片无 marker | 所有片 interactive、按官方分片次序且正文一致；reply_to/metadata/发送错误仍按 P |
| K1 | SDK 正常入口四官方 route、知识、未知非知识 | 官方优先序/知识零 agent turn/未知保留官方处理；知识非法值不回落 |
| K2 | actor/chat/message_id 三字段按钮伪造；缺可信字段 | 可信覆盖或空值，不信按钮身份；actor/chat 缺失不执行；缺 message_id 不伪造，origin 动作不被误称成功 |
| K3 | 显式 admin/allowlist 用 open/user/union ID；pairing 允许和拒绝；DM/group/cache miss | 官方 helper 真正被调用且输入为 event IDs + chat；合法分支通过，未授权/空 actor/错误绑定拒绝 |
| K4 | handler 未配置、路径外/不存在/目录、根内合法、symlink 逃逸 | 仅合法普通文件可启动；扩展名不选择 shell |
| K5 | token 首次/窗口内重复/TTL 过期；空 token；handler 启动后失败再重复 | 复用官方窗口内去重，过期/空 token 保持官方语义；不把内存 helper 宣称并发事务锁或业务 exactly-once |
| H1 | 无副作用 Python fixture：card-only/toast-only/card+toast/ACK | SDK 回执结构；toast-only/ACK 无 replacement card；无 synthetic/model |
| H2 | rc 非零、坏/多 JSON、list/null、空 stdout/STOP、timeout/OSError、错误类型 | 有界失败，不暴露 stdout/stderr 内容、不 retry、不回落；不能断言“业务未写入” |
| O1 | A/B adapter 在各自官方 scope 构造；A→B→A SDK callback；SDK thread 无 scope/错误 scope | handler/chat/scripts owner 快照不漂移；父 gateway env 未因桥接改变；错误 owner 不启动错误脚本 |
| O2 | executor/WS/回放/重连/池关闭重建与主动关闭 | 采用官方测试断言，copy_context 传播；无自造线程实现；不把 owner 属性当调用方 context |
| C1 | 真实 shim/flat fields/native-router 的源码接口夹具 | Python 内容而非 bash；字段映射兼容；逐次解析 launcher，argv `-c`/bootstrap 标记/输入输出被实际验证 |
| C2 | 以假 A/B HOME、父 ambient 错 profile、无 scope，候选 native bootstrap + stub router | per-call owner 身份不串；只在子进程 env 设置最小身份，不导出 secrets，不改共享 env；缺 launcher/坏 argv/缺标记/timeout 均 fail closed |
| P1 | 完整插件隔离 loader，临时 fixture HOME，fake SDK/无网络 | 单 Feishu 注册；原工具可注册；无旧 core guard 遮蔽；不接真实 bot、不加载运行 profile/plugins |
| P2 | 按 U/P+overlay 清单重建；模拟默认更新覆盖风险 | 哈希一致；定制差异可识别且保护流程拒绝无提示覆盖；不执行真实插件更新 |
| G1 | 精确候选 diff/触及超长文件行数/完整制品身份 | >3600 文件相对固定官方基线不增长或先有具体豁免；运行 repo、旧 dirty 与其它项目/profile 未写 |

无凭据的 SDK event/subprocess fixtures 可以在隔离环境运行；真实 handler、detached 业务、真实模型/发送/状态不在测试范围。C1/C2 不能偷换为真实业务 E2E，也不能因禁止真实业务就跳过真实消费者接口核对。依赖缺失先报告，不默认安装/升级生产依赖；仅在后续明确授权的隔离环境准备必要依赖。所有后续测试记录实际 argv、cwd、解释器/依赖、候选哈希、计数、native exit；pipeline 尾码、启动回执、AST 相同不算测试通过。使用 fake SDK/transport 的测试必须如实命名覆盖。

## 7. 实现约束、授权矩阵及部署恢复手册

### 7.1 授权矩阵

| 动作 | 本 T1 | 后续本链 | 另行生产阶段 |
|---|---|---|---|
| 读固定证据/正式契约、允许范围源码 | 允许 | 允许 | 按新授权 |
| 写 RFC/SPEC | 仅 §2.1 | Design 对 RFC/SPEC 只读；修订另行授权 | 非默认 |
| 写 Design、源码/候选/测试 | 不允许 | 对应阶段按 Design/卡面精确 allowlist | 非默认 |
| 独立 clone/merge/overlay、隔离 HOME/fake SDK/fixture handler | 不执行 | Design 门禁通过后允许本地候选研发；不写运行 refs/index | 非默认 |
| 只读真实消费者源码及明确依赖 | 允许，仅接口核查 | 允许，仅接口核查 | 按新授权 |
| 执行真实 handler/业务 worker、修改 Yinglong 项目/profile | 禁止 | 禁止 | 须单独明确授权 |
| 生产 checkout/插件安装激活、PM prepare/select/publish、launcher 替换 | 禁止 | 禁止 | 精确组合及恢复方案核准后另行授权 |
| 服务 restart/stop、unit/Dashboard 入口修改、gateway 接管 | 禁止 | 禁止；已有入口修正仅后续收尾 | 明确 unit/窗口/恢复范围授权 |
| 真实模型、外部消息、真实客户端测试 | 禁止 | 禁止 | 独立授权及真实结果读回，不以历史替代 |
| DB/schema、交易、cron、依赖升级、大范围重构、清旧 venv、推送 | 禁止 | 禁止 | 本契约不授予，分别请求确认 |
| 读 .env/凭据值、外项目 USER/MEMORY/session | 禁止 | 禁止 | 不因部署手册自动授权 |

本卡面许可不覆盖 runtime 拒绝。可选日志步骤被拒记 NOT_EXECUTED/OMITTED，仅继续不依赖的授权工作；必需验收缺失须 block。不换工具、解释器、包装、路径、后台或主控代跑相同被拒动作，不放宽工具权限。普通 patch/测试/陈旧写保护错误在原范围纠正，不减断言求绿。

### 7.2 升级器既有能力边界

只读源码核对：`verify_patches_against_upstream():573–634` 仅 commit 可达性/manifest 声明核对；`upgrade():2752–2785` 为 merge→patch check→PM install/verify→可选 restart。`data/hermes_patches.yaml` 仅旧表格记录，不能作为定制插件安装/迁移清单。PM 修复由既有独立链验收完成，本链不重写/重测其全部机制。

`create_zip_backup():1019–1050` 遍历 repo 并排除特定目录/文件；`rollback_from_manifest():2927–2968` 主要 Git/源码恢复及版本检查，不覆盖整套 PM/插件/profile/unit。后续手册不得把脚本提示“回滚完成”引用成全栈恢复成功，不在本链调用生产 upgrade/rollback，即使加 `--no-restart` 也不许可。

### 7.3 Design 必须交付的部署/恢复对象表（本链只编写、不执行）

| 对象 | 未来落地前必须具备的实际恢复锚点 | 验证/边界 |
|---|---|---|
| core Git/源码 | 旧 HEAD/dirty 保护、候选 HEAD+完整差异/哈希、旧源码备份和定向恢复步骤 | 不临场追新 U；源码写入可能影响旧进程后续 import/CLI；保留本地历史 |
| 定制插件 | 旧安装来源/完整内容、P+overlay、实际 per-profile 安装位置与开关、更新保护 | loader 确认实际定制身份、单平台/工具，无旧 adapter；不能上线裸官方后补 |
| PM 依赖/解释器 | 旧 selected generation 与可执行入口、候选依赖身份、旧环境可用恢复路径 | 源码 ZIP 不包含它；不删除旧 venv/generation，不无依据升级依赖 |
| launcher/运行选择 | 原发布入口及其绑定、将发布的候选入口、回退选择方式 | source HEAD 不等于进程加载版本；新子进程也须绑定正确 core/owner |
| profile 配置/授权/插件发现 | 实际受影响 profile 的最小变更和受保护恢复材料，合法 actor/chat 的授权验证方法 | 不把旧隐式放行当官方授权；秘密不入 docs/evidence；本链未读实际配置 |
| profile/state/schema | 首次启动迁移清单或“无迁移”的证据，必要的一致性备份、旧版本可读性与失败停止点 | 现在未知，不编造 DB 迁移；不能自动覆盖切换后用户新数据 |
| unit/进程/Dashboard | 已授权现有 unit 的旧配置与恢复入口，旧 PID 退出/单实例/实际版本检查 | 不新增服务；Dashboard 仅独立收尾；当前不 restart/daemon-reload |
| 实际业务链 | 合法真实点击、toast/card/导航、原消息更新、双 profile 与服务健康的最小授权验收 | 候选 fixture 不替代；记录真实状态读回；失败不得说“已上线成功” |

本表要求 Design 给出与实际工具能力一致的手册及缺口，不能编造已存在的 backup ID/路径或“零风险回滚”。本链不因缺生产备份而越权创建它；候选交付需明确哪些锚点在未来部署前生成。若未来生产步骤缺恢复前提，不执行该步骤；不以更大的通用升级平台作为解决方案。

## 8. 开放问题与交接条件

无未决需求或互斥行为：interactive 优于旧 post 表格；官方鉴权优于旧弱授权；同步入口保留已有 detached 消费者；候选 PASS 不等于生产 PASS。

待 Design 完成的是工程细化：完整 P 获取/层次、overlay 清单精确路径、接缝不增行方案、candidate loader/依赖隔离和真实消费者接口夹具、更新保护方法、部署恢复手册。不可让 Implement 自行决定这些跨卡接口。若在冻结范围无法满足，停止相应分支并回报；不能把真实必需缺口标成可选建议。

本阶段未执行 clone/merge/插件安装/业务测试，未证明生产消费者配置、合法用户名单、旧状态格式兼容、真实模型/客户端效果或完整恢复资产。T1 完成只供主控读回 RFC/SPEC 门禁后释放既有 Design 卡；不是自动部署许可，也不取消后续独立 Validate。

## 版本记录

| 版本 | 日期 | 更新内容 | 负责人 |
|---|---|---|---|
| V1.0 | 2026-12-02 | 固定身份/最小行为/消费者 bootstrap/测试与授权矩阵，区分候选验证和生产恢复边界 | YQuant-Principal |
