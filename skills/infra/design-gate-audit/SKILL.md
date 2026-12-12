---
name: design-gate-audit
description: 在 Implement 前审计 RFC/SPEC/Design 的阶段边界、文件范围与可计算契约；适用于含评分、阈值、存储方案、公开 trace 或生产副作用门禁的设计。
---

# Design Gate Audit

在 Full Flow 的 T2 Design 完成、T3 Implement 创建之前使用。本 skill 的目标是确认 Design 不只是“文件存在”，而是真正可由不同实现者无歧义地实现、可由测试者证伪，且没有越过阶段或生产边界。

后续新任务的实现后验收统一为 Implement → 独立 Validate（`yquantreviewer`）→ 主控 Closeout；本文 Review 指规划阶段 Design Gate 审查时仍保留原名，不等同于额外的实现后阶段。必要测试专项也由独立于实现者的 `yquantreviewer` 承担；退役 tester 的历史证据保留，不向其派发新任务。

## 触发条件

以下任一情况应在 T2 → T3 之间加载：

- Design task 只授权文档，却涉及 Python/API/config/test 文件清单。
- RFC/SPEC 包含评分公式、阈值、优先级、TTL、状态机、容量估算或行为矩阵。
- 变更影响公开结果字段、`source_trace`、warnings、错误语义或审计事件。
- 计划引入 MongoDB 集合、索引、audit/summary 写入，且生产启用尚未确认。
- T2 worker 的交付说明中出现“stub”“已验证 import”“候选默认值”或“待确认”。

## 审计步骤

### 1. 先校验三层文档与授权范围

1. 确认 RFC、SPEC、Design 都在目标项目的规定目录，编号和互引一致。
2. 读取 T2 task body，抽取“允许修改”和“禁止修改”的准确文件范围。
3. 检查工作树中实现目录与测试目录的新文件；将其与允许范围逐项比对。
4. 文档任务只应留下文档。伪代码、类型签名、fixture 示例可以写在 Markdown 中；可导入的 Python、配置和测试属于 Implement，除非任务明确授权。

若发现越界 stub：停止 T3，创建一个仅清理的 Design-correction task。清理卡只能删除精确列出的越界产物、保留合法文档、运行静态范围检查；不得顺便实现功能。

### 1a. 核验 canonical 路径与 Markdown 检查边界

文档中出现测试、fixture、脚本或产物路径时，不能只检查文档之间是否“写得一致”；还必须与当前工作树核对：

1. 先按文件矩阵区分“复用现存路径”和“计划新建路径”，再展开文档中明确声明的相对根与缩写；只对复用项要求当前存在，对新建项核目标目录、注册点及精确允许路径，不能把尚未实施的新叶缺失误报为路径漂移。复用项的旧路径不存在而真实新路径存在时，才视为阶段阻断项，即使三层文档都还引用旧路径。
2. 对三层文档做精确引用扫描，覆盖 file matrix、验收标准、命令示例、fixture/conftest 说明和附录。只允许同步路径，不得恢复旧目录、复制测试资产或改变测试语义。涉及主仓与嵌套仓时，先从实际 producer 与 native consumer 的路径构造代码确定相对根，再分别列出项目根、报告根、CLI evidence-root、run 目录与最终 context 文件；不要把源码的相对根当作运行证据根，或把报告根直接传给要求 evidence 子目录的参数。若原生消费者固定路径，沿同一次冻结的启动时间核对时区日期、默认/显式参数和真实 child argv，并把跨日反例及任何相关 durable 写入前的拒绝点写入契约；移动证据或放宽终检不能修复 producer 的路径错误。
3. 章节级静态安全扫描和 allowlist 提取都先定位真实标题与级别，再切到下一个同级或更高级标题；不要用未锚定的 `###` 子串匹配 `####`，也不要猜章节编号或用“匹配到文档末尾”的宽泛正则。先分离 Markdown 标记、精确路径 token 与职责注释，再比较范围；不要用 `\S+` 把无空格相连的中文括号注释吞进文件名。仅对正文已明确的注释语法做结构化剥离，不改写路径本身，也不靠截到扩展名猜路径。分别核原始条目数、唯一条目数、声明总数及双向集合差；有差项先打印其原文与解析值，排除解析错误后才裁定范围漂移，不修改授权正文让检查求绿。空结果先核切片/表格语法，不能当作无越界或缺少契约。命中写入型命令时，要报告其章节和用途：它可能是允许的 Activation smoke，而不是 readonly acceptance 的违规。
4. 若静态工具缺少所需正则能力，改用小型本地 Python 文本切片并让断言失败即失败；不得将工具错误或不支持的模式当作“未命中”。

5. 对跨页 `path#fragment`，先分离路径与片段，从引用文件所在目录解析路径并与正式目标比对，再在目标中核显式 `id` 唯一或按实际渲染器核标题锚点。逐对比对要求的引用方向、版本和变更记录；只计链接总数会漏掉重复方向或错页。不要把带 `#fragment` 的整串当文件名。
6. 通用检查非零时保留原始退出码，按文件、规则和实际目标或表格内容比较修前修后诊断，分开列新增问题、既有残余、已证解析误报和无法核实项。总数不变不证明没有回归；定向核验通过也不等于全文检查通过。缺少修前明细就说明差分未知，不追读越权材料。

仅对核实的契约问题退回限域文档修订；解析误报不触发改文或重建任务链。强制检查未满足时保留阻塞，修订后须独立复审新候选才能放行 Implement。

### 1b. 生产副作用的 Activation 交接

Design Gate PASS 只证明该候选满足进入离线 Implement 的技术前置，不自行扩大用户授权。先核当前批准范围：若明确仅限文档修订与 Gate，则签收后请求离线实现授权，不自动派发；若离线实现已在授权内，则复用既有任务图推进，不重复索要同一批准。它绝不是生产上线许可。若 Design 涉及真实 DDL/DML、外部写入、真实 smoke 或 canary，必须将它们保留为独立 Validate PASS 之后的独立 Activation 卡：用户须对精确动作、allow-list 范围、影响与停止规则明确授权；Activation 必须 dry-run 在前，apply 与 readonly verify 分离，且失败不重试有副作用步骤。凭据只能经冻结脚本做最小存在性 preflight，任何日志/metadata 不得含值。详见 `references/production-activation-transition.md`。

### 2. 审计契约可计算性

对每一个可量化的行为矩阵或示例：

1. 从 Design 提取公式、权重、边界和舍入规则。
2. 独立重算示例；分类必须按未舍入 raw value 判断，展示四舍五入不可改变阈值归类。
3. 将结果对照 SPEC 的 API 契约、冻结门禁、行为矩阵和测试预期。
4. 检查每个 Phase 内承诺的分支都仍可被实现和测试；不得把 SPEC 已承诺的分支悄然下沉到未来 Phase。
5. 对每个 warning/reason code/source trace 条目确认稳定格式、顺序和可断言性；不得用模糊子串断言替代公开契约。

发现冲突时，停止 T3，创建仅文档的 principal correction task，要求同步公式、tier、reason code、行为矩阵、fixture 预期和必要的 RFC/SPEC 文本。

### 2a. 简化设计后的语义单义化（防止“表简化、契约仍复杂”）

当用户要求简化数据模型或实现边界时，Gate 不只检查字段数和文件数，还要防止把复杂度转移到可选语义、协议层或未来路径中。

1. **每个失败类别只能有一种可测试结果。** 逐项区分：参数非法、无已物化记录、输入数据质量失败、完整性不足、查询筛选为空。每项必须冻结为唯一的异常/错误结果，或唯一的 empty + warning 结果；`error/empty`、`empty 或 warning` 一类措辞是契约冲突，必须先修文档。
2. **稳定 token 与顺序必须落字。** 若使用 warnings/source trace，定义其 token、顺序、是否写入以及对应 BuildOutcome 状态；测试要断言这些值，不得让 Implement 自行选择错误类型或 warning 文案。
3. **用户要求“最小实现”时，审计实现间接层。** 除最小 domain/repository/service/test 外，新 protocol、fake client、全量常量表、实时侦测、backfill、生产 adapter 或 facade 都必须有当前阶段的直接验收必要性；没有则移入明确标记的 Future Gate，且 T3 allowlist 禁止创建对应文件。
4. **完整性不得用百分比偷换。** 若正式横截面要求完整 universe，采用显式 `observed == expected` 等精确规则；期望集合若尚未经真实数据 Gate 验证，应由调用方/fixture 注入，不能硬编码成未经验证的生产常量。
5. **verdict 自洽优先于摘要词。** Review 的 summary 写 `PASS`/`APPROVE` 不能覆盖 metadata 中任何未闭合 MINOR/MAJOR/BLOCKING。即使标为“observation”，只要它要求 Developer 在 error/empty、字段、顺序或公共行为上自行裁决，就是真实 finding；Gate 必须 `REVISE`，先创建窄范围 Principal 文档修订并重新独立审查。

### 2a-1. 文件级 delta 边界必须能到达决定行为的代码（防“授权写了但实现者无路可走”）

Design 用文件级 delta 边界（某文件“净增 ≤N”“只改注册”“零 delta”“仅一行签名适配”）把实现范围钉死后，必须反向验证：**这些边界加在一起，能否到达真正决定该行为的代码路径。**

1. **从行为回溯到判定点。** 对每条必需行为，先定位“判定该行为成立与否”的具体函数与表达式所在文件，再核该文件是否在允许改动范围内，以及被允许的改动形式是否足以改写该判定。判定点落在**被禁止改动**的文件里，就是阻断项，不是实现者的自由度。
2. **“零 delta / 只许一行签名适配”与“必须改写硬编码比较式”不能同时成立。** 典型形态：判定逻辑与一个布尔开关、预算字段或精度常量焊在同一表达式中，仅替换该开关或参数类型无法实现新口径。此时应放宽该文件的 delta 边界，或把判定整体下沉到职责单一的私有模块、父文件只留注册与调用。
3. **先核事实生产者，再核 typed 载体。** 对每个“已核值”，先定位当前代码实际取得事实的 producer、原始输入与成功判据，再检查调用链每一环是否有显式、有类型、不依赖全局的载体。结构字段、opaque 类型或摘要只能传递与绑定已有事实，不能生产缺失的证据；只有派生金额、path/hash或人工断言时，不得将“补 typed 接口”当作事实核验已可实现。若链上缺载体，补齐结构字段、既有 options/上下文对象或构造点显式赋值；不得用运行时开关、余额配平或隐式全局绕过。
4. **载体必须是同一个值而不是同一个语义。** 多处消费同一已核值时，各处拿到的必须是同一个实例/同一绑定值（同一 opaque 类型 + 同一绑定）；否则各点各自解析会漂移，且无法证明“同一 K”被一致消费。
5. **新增结构字段的编译必需适配必须提前列。** Rust 等语言中新增字段后，所有结构字面量（含 `#[cfg(test)]` 模块内的构造器）都必须补初始化，且测试模块会被整体编译、selector 绕不开。Design 应把这类“机械适配”的文件与构造点数量写入 allowlist，避免实现期才撞上编译失败再回头扩范围。
6. **测试旁观也要核相位与制品身份。** 对比启用与禁用观测时的分支条件；若 task-local 槽的存在本身决定相位，该回执只能证明切换后的路径。要求在原成功判定点绑定同次调用、同一实例和实际消费结果，不能另读一次代替。再按每个普通目标的真实 `.d` 路径集、原始输入摘要和选择器核准改动；`#[cfg(test)]` 可不改变 ELF 却改变固定输入。区分普通目标与测试制品，核同 ELF 不同输入、异 ELF、跨组混搭、零匹配或多匹配的处置；不得借用旧清单或预填未构建的摘要。
7. **Gate 核对方法**：把每条必需行为列成“行为 → 判定点 file:line → 该文件被允许的改动形式 → 能否达成”，任一行“不能达成”即 REVISE，并同步修正 RFC/SPEC/Design 三层的边界描述；不要把矛盾留到 Implement 再由 worker 自行裁决。

### 2a-容量. 用业务集合推导容量：先证明上界，再替换常量

用户要求复用既有功能并避免容量增长反复发版时，先审查是否能由本次已验证输入推导业务边界；不要直接把固定上限提高到当前样本数量，也不要默认新增容量配置、分页或检查点平台。

1. **先定位全部实际判定点并区分分支。** 定向检索旧常量、集合长度比较及跨语言消费者，读取谓词所在函数；将当前目标分支与同值但不同契约的 legacy/严格证明分支分列，只修改获批分支，避免全局数字替换改变其它安全边界。
2. **沿真实数据流证明集合关系。** 从完整、去重且已绑定的输入集合，追到逐项归属、成交、净量汇总和最终去重输出；分别证明输出成员来自输入，以及每项输入最多贡献多少个输出成员。覆盖多次成交、买卖、重复成员、零净量与未成交；结构体只有一个成员字段或当前样本满足数量关系，均不能替代路径证明。发现反例时停止采用该公式并报告最小反例，不把候选不变量写成已证实能力。
3. **让各消费者使用同一绑定的权威集合。** 生产端从已验证请求取得边界，消费端从该请求绑定的安全事实取得相同边界；核清同名参数的业务含义，不把当前挂单列表误作完整声明订单。分类数组共用上界时检查去重后的合计并保留重复/交叠拒绝，不逐数组分别放宽。数量关系只约束容量，不能替代逐项归属、身份或事实核验。
4. **将业务容量与资源预算分开。** 保留既有字节、总墙钟和读取预算，超限失败关闭，不截断输入或删除声明。声明派生边界只能避免因合法集合增长而机械改常量，不能承诺任意规模均可执行；不要因数量检查放宽便提高资源预算。
5. **冻结可证伪的最小矩阵。** 在同一合法输入集合下测试旧边界、当前样本规模、超过当前样本但仍合法的规模，以及派生上界恰边界与加一；加入重复/交叠、零量、错误归属和输入集合漂移负例，并核资源超限拒绝。沿真实生产者→序列化→消费端执行必要回归；未执行的不变量证明或跨语言链明确标为待验证，不以相邻单测拼成全链通过。
6. **按容量 delta 收束交付。** 契约变化只局部同步现有 RFC/SPEC/Design；将必要私有载体、直接测试消费者及受影响制品/selector 纳入同一最小闭包，不重开已签收能力或创建平行实现。源码、离线制品、本地绑定、真实账户资格和生产授权分别报告，因为离线容量通过不证明账户已完成接管或可启动交易。

### 2a-2. 冷启动与历史资金事实：先证明证据可取得

涉及重启、历史结算或资金基准时，在放行 Implement 前按以下顺序检查；不要把公式正确、哈希一致或类型封闭当成账户事实闭合。

先把每项义务标为“当前冻结契约必需”“用户明确撤销”“仅保留的严格证明功能”。用户批准以当前机器终态和有来源的有限人工接管替代历史付款全链证明时，核降低后的信任边界、机器反证和未知即停；不得偷偷恢复旧证明前置，也不得将人工确认称为到账证明。若用户批准对无法解释的资金变化停新增并人工核对，则把自动归属后继续运行从本轮验收移除，不为被撤销的继续能力新增 producer、分类器或数据接口；历史能力缺口仍保留为历史事实。

1. **先分清要证明什么。** 将订单终态、应付金额、当前持仓、token 销毁、实际收款和资金归属分别列出。官方结果乘净份额只证明应付额；REST 缺仓、链上零余额或历史成交收据均不能单独证明后续派彩已到账。逐条指向能证明该事实的原始证据，不做语义替换。
2. **从全新冷 context 追当前契约的完整正例。** 检查 cleared/committed history、closed inventory、generation、cash anchor 等数据的初始化与取得路径，不能借热运行缓存或既有批准才能进入的分支证明冷首读可行。首读尚无实测基准时，不得用“实测余额等于自身”让现金解释通过。测试须含非空历史终态正例，不能只用零历史/零派彩绕过关键分支；严格付款证明分支须证明已到账，获批有限接管分支则须在无旧付款 proof 时通过其完整当前资格，并明确不宣称历史 paid。
3. **读复用 helper 的函数体，而不只看名称和可见性。** 列出证明器所需的左右锚点、交易/区块定位、账户/资产/数量绑定、其它现金腿及实际 RPC 调用。确认每个输入有真实 producer，读取集合和预算有界，缺失/不支持路径可明确拒绝。开放私有函数可见性不等于补齐输入；不能复制算法、伪造锚点或把无限历史扫描藏在薄接口后面。
4. **一次核齐全部冷消费者与阶段计数。** 对准备首读、独立复读和启动开账分别列“证据来源 -> 跨语言载体 -> native 核验 -> 拒绝点 -> 审计绑定”；摘要一致不能替代每槽独立读取，也不等于付款证明。按当前分支列缺证、错账户/token/金额、重复归属、当前义务未清及读取超限反例。沿真实入口区分首读失败不得物化/复读、复读失败不得派发控制器、seed 失败可能已派发一次控制器但必须零新发送；不能把所有失败都断言为零控制器。运行期还须有正常本轮交易/严格 claim 继续且幂等的正例，以及“合法 claim 与额外无法解释现金同读”在成功 account_read/credit 前整次失败、零新发送的反例，防止以先入账后补停冒充失败关闭。未定义取得路径或提交顺序就是 Design finding，不留给 Implement 猜。
5. **把能力设计与真实执行授权分开。** 任务书分别写明：允许离线设计/实现哪项读取能力、允许何种合成输入测试、何时才允许真实账户或网络读取。不得仅因未来实现会包含读取代码，就将文档阶段当成已经执行生产读取；也不得把离线研发授权解释为真实读取许可。确需新增能力或降低证据标准时，先指出超出现行契约的精确增量，再请求对应决定，不自行添加无依据的审批门。
6. **请求决定前先用业务语言解释必要性。** 用一个简短金额例子说明“现在能确认什么、还不能确认什么、会导致哪种误记或拒绝”，再区分用户目标本身与保留的历史核对门。最后给最小范围、明确不做项及不增加能力的后果；不要先堆 typed/RPC/anchor 术语，再让用户批准。用户追问原因是未作选择，不得当作授权继续。

### 2a-3. 可重复重启：审计资格与连续消费者，不增加逐轮特例

用户要求后续重启无需再次改代码时，按以下顺序审计，优先复用原入口、批准、账户屏障和核验链，不把需求扩展为自动恢复平台：

1. **先分准入路由，不从退出码推导安全。** 严格历史证明路由分列满足原条件的正常结束、可严格证明发生在交易动作前的有界早退，以及未知/保护停机；只有前两类可进入该严格链。若已批准独立的有限人工接管路由，另列其当前机器核验和人工确认边界，不把严格历史资格重新设为所有路由的统一前置。退出成功、存在 ended 或单个 complete 字段均不能替代对应路由必需的事实；新损益起点不等于清除真实保护锁存。
2. **沿直接前驱追完外层与内层。** 从真实屏障/activation 所指前驱，经 Python 准备/FINAL、Rust 外层批准、内层接管及 seed，逐项定位固定历史身份比较和版本路由。仅修改一个 helper 或删除一处常量不构成可复用；动态身份必须来自已验证前驱并全链绑定，不能信任任意 CLI 字符串，也不能全局替换旧严格分支的常量。
3. **早退必须有候选绑定的因果证明。** 核对原 run、实际候选制品/源码、配置、argv/context 与完整进程退出输出，再追该候选的真实调用顺序，证明所识别拒绝在任何交易动作可达前直接终止。错误文本加零事件、源码摘要一致或人工安全布尔都不足；缺证保留拒绝，不补造历史 seed、完整审计或零盈亏。历史事故须给出具体够证/缺证结论，不能只复述条件便声称已恢复。
   **先证正例可达，再证它足够安全。** 从同一候选的受支持原入口，依次列出写前预防门、真实 child argv、原生拒绝点、完整退出采集、资格消费者与下一轮准入；逐个核对谓词，证明至少一个输入能同时通过前置门、触发有限早退并满足资格。若上游已拒绝所有会触发下游错误的输入，该错误即使严格发生在交易前，也不能作为可重复重启的正控。不要用直接调用 supervise/helper、改写已检 argv、伪打印器或资格 mock 绕过原入口证明可达；旧制品缺少新采集回执时，也不能借旧失败拼成新候选正例。文档阶段给源码依据与后续可执行构造，明确未运行；实现后的独立 Validate 才执行原 producer→collector→资格消费者的正控，并保留错制品、错 argv、流不完整及未知发送反控。修正时优先选择路径正确后仍可达的既有有限拒绝来源，不能为求绿关闭预防门或暗中撤销早退能力承诺。
4. **以同一实现验证连续后继。** 要求原受支持入口与实际跨语言消费者执行离线 `A → B → C` 场景，每轮新身份/新批准，第二次绑定 B 而非祖先 A；禁止逐轮改源码、改固定 fixture 常量或用 scratch 主脚本冒充稳定入口。加入旧批准、已用 attempt、祖先身份和并发拒绝断言；fixture 可以提供不同轮次事实，但不得替换实际身份判定器求绿。
5. **解除历史资格前置时，单独追完仍须保留的机器保护。** 先读将删除或跳过的分支，列出其中夹带的保护事实 producer、原件、身份绑定和拒绝表达式，再核新的共同检查确实读取并判定这些事实；只保留 guard/activation 身份、来源摘要或人工安全 bool，不构成保护检查。设计须冻结锁内首检、不可刷新后自比的快照及关键写入前复核。测试构造必须保持人工允许值不变、只注入已绑定的机器锁存/硬停反证，断言有副作用写入前拒绝，并覆盖具体读失败、冲突和漂移；只把人工 bool 改成拒绝值不能证明反证优先级。同时保留单纯行政标签和获批历史缺证正控：历史账务缺失不能直接当成保护 false，也不能未经契约依据一律改名为保护 Unknown，从而暗中恢复已撤销的统一历史门。若正反控在现有事实来源下无法同时成立，报告精确契约矛盾并保持 Gate 关闭，不臆造 producer 或让实现者自行选政策。
6. **分别签收资格、运行与账务。** 新轮当前读取和新损益基准不抹除旧未知账务，也不清保护闩；离线准入通过不等于生产已启动。把已冻结待实现项与真实设计缺口分栏；尚未产出的详细设计不能因上游静态自查通过而获签收。

先核定上述真实消费者闭包，再估生产/测试改动量及工时；注明环境、证据与返工条件，不把初估当精确 allowlist、行数硬上限或交付承诺，因为尚未发现的外层消费者会改变必要范围。

### 2a-4. 来源证明、摘要与测试接缝

恢复、重放或“旧状态可证明”类设计，先核来源权威与样本实际能表达的场景，再核摘要、代际和测试接缝：

1. **布尔索引不是 provenance。** 只有 `run_pinned` / `sha_match` 一类布尔、没有 digest 的“已核来源”索引是结论，不是可复算证据。先枚举索引全部条目，再逐条冻结权威运行记录中的字段、路径映射、比较操作数与通过谓词；每项明确属于“参与机器证明”还是“仅索引、不参与放行”。测试文件和顶层汇总布尔也必须归类，不能只覆盖生产文件却声称全表已核。参与证明的缺项/冲突/未识别必须 fail-closed；仅索引项不得进入授权谓词。不得让布尔升级为 native 核验，也不得用当前候选的 repo head、二进制或文件 digest 顶替旧候选，因为来源登记与旧运行实际使用的字节不是同一事实。
2. **测试接缝必须在被测目标内可达。** 从真实调用方逐级核父模块可见性、类型/方法可见性与编译目标；叶函数标为 `pub(crate)` 不会自动开放受限祖先模块路径。优先复用既有公开类型的关联方法接缝，在获准新叶冻结完整签名、返回类型、构造参数来源和调用方表达式，不为测试默认扩大生产模块可见性；未编译时只称静态可达方案。库里的 `#[cfg(test)]` 构造器不会编进 `src/bin` 目标的 test build；唯一成功路径若构造凭据或网络客户端，就无法从 bin 自身测试离线到达。若 Design 同时承诺“生产零 delta”和“bin 原路径被测试”，必须改写其中一项：显式给出最小提取/注入 delta 并列入文件清单，或把断言范围收窄到接缝真正到达的位置。测试里重写一行等价的 attach 不算原路径覆盖。提取共用核验函数时，先按真实调用顺序列出入参何时取得、完整读取主体及返回类型，再冻结生产 wrapper 与测试入口：不要把尚未产生的链读结果作为前置入参，不要为测试增加第二次历史读取或移动原并发读取、qualify、stage、commit 的顺序。来源核验留在生产必经 wrapper，组件层可直接注入未验证原始约束，但必须执行同一完整业务判定主体；明确其不覆盖的来源门，不能将绕过来源门的组件成功称为全入口成功。
3. **修复不得自证旧故障。** 当修复改变的正是另一场景 fixture 的来源行为（例如修好后合法输入不再产生旧拒绝），两者不能共用一个 fixture：恢复/例外路径需要独立冻结、按旧身份 digest 绑定的历史输入，修复路径则证明新的接受行为。禁止由修复后的流伪造旧拒绝、手写拒绝帧或人工安全表。
4. **恢复夹具必须按直接前驱分代。** 为 B→C 测试准备 activation、guard、确认记录和完整声明时，逐字段证明它们绑定 B；B 启动时保存的 superseded activation 通常属于 A，不能仅因位于 B 目录便当作 B 的身份。声明还必须覆盖 B 新产生的全部未决 hash。原归档字节保持不变；若后继确认尚不存在，在获准的隔离测试边界内用原构造器生成明确标记 TEST_FIXTURE 的输入，再由原入口和校验器消费。读取/验证确认的函数不是确认事实的 producer；不得声称从旧 reservation 自动算出新人工授权，也不得用缺证即 HOLD 代替必需的可达正控。隔离输入不证明真实账户、授权或生产恢复。将 TEST_FIXTURE 标识放在隔离目录、外层 manifest 或测试元数据中；若被测对象要求精确键集或已参与摘要，不得向其添加标记字段，否则测试的将是另一个 wire 对象。原构造器只能生成格式与绑定，不能生成现实同意；无生成接缝时先报告设计缺口，不把读取器当 producer 或承诺尚未证明可达的正控。
5. **复用原测试须逐项保留真实谓词与副作用阶段。** 从原 selector 的函数体追到实际消费者，按参数化分支分别记录被变异对象、字段完整路径、变异操作、拒绝谓词、原断言和失败前已发生的副作用；不要按测试名推断。先标出故障注入位置：位于注入前的共同前置断言约束每个参数 case，不能因只有无故障 case 当前先失败，就将同一断言的合同修订误限于该 case。若新合同确实改变共同前置，只请求并记录精确 node、断言及适用参数的最小例外；用新合同的精确预期替换，不用宽泛 `or` 同时接受互斥结果。旧结果仍合法时保留独立回归，不改写固定历史证据；其它现金、风险、审计与故障拒绝断言不随该例外放宽。CLI 参数、嵌套 JSON、真实制品字节和文件链接不是可互换的变异；原函数直调也不能凭空附加入口调用计数。对发布、落盘、复读、派发及发送分别断言：某些晚期拒绝已发布或已派发，不可统一写成全零。新增反控与原测试分栏；不同变异即使最终错误相同，也不冒充原谓词的等强度覆盖。文档映射与原断言冲突先修文档，不改生产行为、expected 或 skip 迁就矩阵；明确获批的单条合同修订例外也不得扩为任意 expected 修改权。

6. **摘要域逐字节分开核验。** 旧 candidate、guard、公配等摘要的 canonical/no-LF 规则必须追到实际函数体；新 canonical-LF 域不得套用到旧记录。把输入对象、编码、排序、转义及末尾换行写成单义规则，并要求跨语言向量覆盖旧/新两域。来源表若要求“每条索引都比冻结摘要”，其量词必须与映射全集相符；非语义测试条目若仅登记，应明确收窄规则，不能用“已核相等”或布尔填补未定义映射。

7. **固定归档的覆盖分层必须先核样本，再获裁决。** 先从完整 accepted 历史按实际分类规则提取唯一未决集合，区分历史声明数、事件数、attempt 数和唯一未决对象数；同一对象的多条观测不算多个未决，单份样本也不能证明 producer 永远只产生一个。
   **先追计数断言的被计对象，再裁定 fixture 容量不足。** 打开原测试及最终消费者，追清 seed 初始化、历史继承、本轮追加、去重和保序规则。若输出是历史 seed 与本轮 accepted 的有序合并，输出恰 N 项不等于本轮必须新发送 N 单；现存 producer 只支持较少新单，也不能单独证明最终集合不可构造。先冻结合法 seed 的独立来源、交叠规则和期望集合，再决定是否需要新增路由或 producer；不能凭任意填充 seed 凑数量。静态集合关系仅纠正范围判断，不证明完整事件、财务终态或审计已可生成。
   若固定原件不能表达必需的多对象正控，先报告“样本绑定与验收场景不相容”，不增造历史、不扩声明冒充未决，也不为求覆盖新建通用历史生产平台。
   - **分开生产规则与测试证据层。** 需要改层级时，明确列出撤除的全入口承诺、保留的安全性质与未覆盖入口，取得对应验收变更授权；组件/跨语言测试不是原归档端到端覆盖的等价替代，允许合成 guard/确认也不自动授权合成历史。
   - **真实归档层保留完整入口与负控。** 用原分类器导出样本实际集合，经原入口和真实消费者验证，保留完整合法历史声明及其它历史对象的原核验；缺项、凭空增加、重复、错来源等入口负控不得全部下沉到组件层。
   - **多对象隔离层测试原始输入，不预填已核成功事实。** 在获准隔离范围内构造明确的测试用约束与外部响应，调用实际逐项核验及集合判定，覆盖 exact 集合、缺/多/重复、一项 Unknown 导致整次拒绝、摘要及跨槽绑定；不 mock 被测核验成功，不把手填成功载体当来源证明。冻结每层的输入生成/验证接缝、实际函数、断言、覆盖止点和未覆盖来源入口；接缝不可达就报具体缺口，不留给 Implement 绕过。
   - **批准后一次同步所有生效表示。** 在既有文档、矩阵和独立 Gate 中替换冲突旧条款，明确覆盖变更不降低生产全部未决 exact 核清规则；保留其它未闭合 finding，并将静态设计与后续实测分栏。使用 `references/design-gate-checklist.md` 的样本与层级表记录边界。

### 2b. 审计候选默认值与生产副作用

将每项设计参数分类：

| 类别 | T3 前处理 |
|---|---|
| 纯计算/内存默认值 | 可作为可覆盖候选实现；需在 Design 明示来源和覆盖优先级。 |
| fake/mongomock/noop 后端 | 可实施与测试；不得需要真实 URI、真实连接或 DDL。 |
| 真实集合、索引、TTL DDL、持久化写入、外部 smoke | 必须保留 Production Gate；没有用户明确确认不得实施或执行。 |

**放行前自检：Design 里是否有“看起来像作者自用约定”的例外。** 凡写成“只有 owner / 只有特定 worker / 只有那张卡能用”的字段、别名、路径或格式，且它又是其他阶段或另一个人完成任务所必需的，这不是例外而是**未记录的公共契约**。典型形态：某个格式键名、路径段或标识被当成实现者内部约定，但它同时出现在外部系统、跨语言 wire 或另一阶段的输入里——那它就是公共字段，必须在 RFC/SPEC 中定义，或在 Design 中明确声明“仅本模块内部可见、外部不得依赖”。未声明就放行，等于把一个隐式依赖留给下一个实现者去猜。

候选参数不能被写成已获生产批准。若参数有多解，Design 应明确决策人、决定时点与 Implement 的安全默认行为。

## Finding 归类与 verdict 自洽

Design Gate 必须区分两类内容，避免出现“APPROVE 但仍列 MAJOR”的伪放行：

1. **已在 RFC/SPEC/Design 明确排入 T3、具有精确 allowlist、实现顺序和可证伪验收的未实现工作**，应标为 `T3 backlog / planned implementation`，而非 Gate finding（不使用 BLOCKING/MAJOR/MINOR severity）。例如待新增的私有守卫、字段集定义或新测试，若其实现路径与验收在 Design 已完整定义，可以作为 T3 的输入。
2. **文档与代码事实不一致、缺少实现路径/测试语义、allowlist 不足、Phase/副作用边界冲突，或 Review 要求先修订文档/契约的事项**，必须是真实 finding。只要有未闭合 `BLOCKING`、`MAJOR` 或 `MINOR` finding，verdict 必须 `BLOCK/REVISE`；不得以“留给 T3 处理”为由 `APPROVE`。

审计输出须把 `planned implementation` 与 `findings` 分栏；若检查中发现原先被写成 Major 的内容其实是完整定义的 T3 backlog，应降为无 severity 的 implementation note，并在最终 verdict 中说明。否则先走 principal 文档修正 → 新独立 Gate，不得创建 T3。

## 放行条件

只有全部满足才创建 T3：

- [ ] 三层文档齐全、编号与引用一致。
- [ ] T2 的文件系统产物没有超越 task body 授权范围。
- [ ] 数值示例与阈值分类可复算且与行为矩阵一致。
- [ ] SPEC 的所有 Phase 内契约仍有明确实现路径和可证伪测试。
- [ ] 公开 trace/warnings/audit schema 的兼容性和断言强度已定义。
- [ ] fake/noop 与生产副作用边界明确；未确认的 DDL/真实写入均未放行。
- [ ] 静态范围检查和 `git diff --check` 已通过。

## 有界轮询 / deadline 状态机门禁

当 Design 定义“预算窗口、固定 cadence、最大轮次数（cap）、starting/failed 终态”时，不能只重算轮次数；必须把 **调度许可** 与 **终态裁决** 分开审计。尤其适用于 readiness、retry、health-check 与冷启动治理。

1. **写出唯一的时钟顺序。** 明确每次循环首先读取 monotonic `now`，在 `now >= deadline` 时必须先进入 deadline 分支；若 Design 禁止 deadline 后新 probe，则不得先调用网络、systemd、端口或任何 round helper 再判定 deadline。
2. **cap 不是终态触发器，除非文档明确如此。** `cap` 通常仅约束 deadline 前可排程/完成的最大轮数。若 RFC/SPEC 写成“仅 `elapsed >= deadline AND consecutive_failures >= threshold` 才可 failed”，实现不得用 `count >= cap` 或 retry counter单独提前失败。
3. **穷尽 deadline 三种测试。** 独立 Validate 必须要求并检查可执行测试，而非仅看 pytest 全绿：
   - `elapsed < deadline` 且 `count == cap`：严格断言 `starting`，没有 terminal `failed`；
   - 恰好 `now == deadline`：断言 round helper/网络/systemd 子调用次数不增加，即没有第 N+1 次 probe；
   - `now >= deadline`：仅根据缓存的最后状态裁决；分别覆盖 failure count 达阈值（一次 `failed`）与未达阈值（不得伪造 `failed`）。
4. **测试断言必须与 docstring 同强度。** 若文本写“预算内绝不 failed”，断言必须为 `status == "starting"`，不能写 `{ "starting", "failed" }` 这样的防御性集合。遇到这种不一致，即使全套 pytest PASS，也应列为 Gate blocker。
5. **以真实调用边界验证 cadence。** mock monotonic 时序应覆盖第六轮完成、sleep 到 deadline、deadline branch；不仅断言最终 JSON，还要断言 `_probe_round_*` 的调用次数和无额外 round。不得把底层 runner/subprocess 的原始调用数等同于业务 probe round：一个 round 可包含 health、PID、listener、cgroup 等多个子调用，失败路径也可能追加补偿检查。底层调用数如需覆盖，应单列为内部实现测试，不能承担“deadline 后无第 N+1 轮”的契约证明。报告中明确“轮次起点、最后允许完成时间、deadline observer”三个时间点。
6. **超时实现只算候选，不算交付。** 若 Developer 因 iteration budget 耗尽、timeout、gave_up 或未形成 `kanban_complete` handoff，尽管共享目录已有改动或事后评论声称本地全绿，也不得作为 Gate PASS 依据。保留共享树、不做 reset/revert；新建严格 allowlist remediation card，要求复现 RED、在 round-level seam 建立精确 spy、再产生正式 GREEN handoff。随后必须新建独立 Validate，不复用旧链探索性 Verify/Review 的结论。

此类问题若被 Gate 发现：先用一个严格 allowlist 的 Design Correction 同步 cap/deadline/threshold 定义，再由 Developer 按 RED→GREEN 修复代码与测试；旧链探索性 Verify 即使 PASS 也不得作为后续正式放行依据。修正后需重新独立 Validate，生产 activation 始终另行授权。

## 代码规模阈值（行数）变更审计

当需求把项目级文件行数上限从一个阈值调整到另一个阈值时，不能只改规则文本；这是一项会改变既有 RFC/SPEC/Design 约束力的治理变更。

1. **先确定统计边界**：以 Git 已跟踪的第一方源码与测试文件为样本；排除 `.venv`、vendor、生成依赖和子模块内部第三方代码。报告总文件数、各阈值区间的文件数，以及所有超过旧阈值的第一方文件清单。
2. **区分软/硬阈值**：优先设计为“常规目标阈值 + 需要架构说明的例外区间 + 绝对硬上限”，不要以一个过大的通用上限抹除模块化治理。例外区间必须写清 Principal Design、增长限制和拆分触发条件。
3. **做规约引用清单**：搜索并逐项处理项目规则、RFC、SPEC、Design、测试拆分计划和既有豁免记录。凡是以旧阈值判定“违规”或“必须拆分”的文档，都要改为当前决策下仍准确的语义。
4. **保留审计历史**：既有一次性豁免、当时的实际行数、风险判断与演化承诺不得直接删除；应标为被新治理版本 supersede，并保留原决策的时间点和适用范围。
5. **最小验收**：`git diff --check`；确认所有引用旧阈值的活跃文档已同步；重新统计第一方文件，验证没有文件超过新硬上限。规则变更本身没有运行时代码影响时，不应宣称业务测试证明了政策正确，只需运行受影响文档/质量检查。

## Shared-File 实现链编排

Gate 建议将实现拆成多张卡时，除按职责和单文件行数拆分外，还必须检查**写路径重叠**：

1. 若两张 Developer 卡都会修改同一个实现文件（例如同一个 Router），不得并行派发到共享 `workspace_kind="dir"`；后卡必须以先卡的真实 task id 作为 `parents`，形成串行链。
2. 可以在 Gate 后一次性预创建 Implement → 独立 Validate，由主控 Closeout（不另建默认 Closeout worker）；只能使用每次 `kanban_create` 成功返回的真实 id 建立依赖，不能用占位符或仅在任务正文写“等待上一卡”。
3. 每张 Implement 卡的 allowlist 必须明确到文件。必要测试专项卡应只创建与其职责对应的新测试文件；跨卡集成回归由下游独立 Validate 统一覆盖。
4. 对 Router/结果契约这类多出口代码，设计 handoff 要求 Implement 明确“统一出口 helper”或“每个 return 点覆盖”的选择，并令 Validate 检查不存在漏分支；不得把该选择留成不可证伪的泛泛表述。
5. Closeout 的结构化记录若因 worker 输出序列化异常而不完整，Orchestrator 必须在该 Closeout 卡追加一条可读的 `kanban_comment`，补齐 verdict、改动范围、实测计数、安全边界和残余风险；不能以乱码 summary 替代审计记录。

## 审查预算耗尽或无有效 verdict 的恢复

当单张 T2 Review 因范围过大而 `blocked`、timeout 或耗尽 iteration budget 时，**不得**把状态、clean exit 或 worker 摘要当作 `APPROVE` / `REVISE` / `BLOCK`。先读取该卡的 run、summary/metadata、评论、父卡和任何 synthesis 卡的真实证据；无明确 verdict 时，T3 仍冻结。

1. 保留原 blocked 卡作为审计轨迹，并用 comment 写明精确原因；不要无变化地重复同一预算与范围。
2. 按独立验收面拆成 2–3 张 reviewer 卡（架构/只读路径与注入；schema/freshness/provider；写语义/Gate/文档闭合），每张要求 `PASS` 或 `FAIL`、`severity + file:line + 是否阻断 + 最小修正验收`，并只跑 scoped whitespace/static checks。
3. 创建一个 synthesis reviewer 卡，以全部分段卡为 parents：任何 blocker FAIL 必须 `REVISE`；任何父卡无明确 PASS/FAIL 必须 `BLOCK`；仅当全部 PASS 且三层文档一致才可 `APPROVE`。
4. `REVISE` 后仅创建严格 allowlist 的 principal Design Correction；修订完成后必须重新独立复审，不能复用旧 verdict。

尤其要交叉核对：query 的只读承诺与真实 materialize/cache 分支、adapter 的现有 key model 与业务唯一键/多记录写入、provider-success 与 persistence-success 的区别、Cache Gate、dataclass 字段数与 provenance/序列化闭合，以及是否把改变 schema/路由的 OQ 不当推给 T3。详见 `references/review-budget-recovery.md`。

### Verdict 自洽性与下游隔离

Review 的状态、完成事件、`git diff --check` 或摘要中的 PASS/APPROVE 均不能覆盖正文或 metadata 中未闭合的问题：

1. 尚有待修的 BLOCKING / MAJOR / MINOR 时，verdict 必须为 `FAIL` / `REVISE`，不得写“PASS/APPROVE with findings”。不影响 Gate 的观察只能标为 `NOTE`，且不得要求 T3 处理或改变契约。
2. RFC、SPEC、Design 在签名、字段可选性、只读/写入路径、trace 或 Gate 语义上不一致，即为 Design Gate 失败；不得在 Implement body 中指定“以 Design 为准”或要求 developer 裁决。
3. 任一分段审查 FAIL，synthesis 必须 REVISE；synthesis 必须读父卡正文及 metadata，而非只读 verdict 字段。
4. 修订仅限明确 allowlist 文档；对修后摘要必须取得新的独立审查结论，不要求为尚未执行且可绑定该候选的审查重复建卡。新的 clean verdict 前，Implement、Activation、真实 Provider/Mongo、DDL/DML、生产写入持续关闭。
5. 对 `_materialize()` 等真实代码方法名，逐行对照当前调用点；不得把它泛化为“持久化”从而绕过 query 与显式 refresh 的副作用边界。

### APPROVE-with-OPEN-MAJOR pattern (orchestrator-side gate)

Observations from live Phase 3 Design cycle (2026-07-21): a Review card can complete with `verdict: APPROVE` while its `metadata.findings` / `metadata.major_detail` still lists MAJOR items that the reviewer "noted but did not block". This is **not** a PASS — it is a self-contradicting verdict and a defective gate. The orchestrator's responsibility is to refuse to pass it downstream and to drive the canonical close-loop below. Treating such a verdict as legitimate because it has the word "APPROVE" in `summary` is the failure mode this rule exists to prevent.

Detection (must run before creating any T3 card off a Review parent):

1. Read the Review card's full `summary`, `metadata`, `findings`, `comments`, and any attached synthesis card. If the verdict field says `APPROVE` / `PASS` while any item with severity MAJOR or BLOCKING appears in the findings and is not closed by this same iteration, treat as **broken verdict**.
2. File a `kanban_comment` on the offending Review card citing the exact MAJOR `file:line` from its findings; do **not** relabel `result` manually — that falsifies audit history. The corrected card will appear later in the chain.
3. Apply the canonical close-loop (NOT endless reviewer re-runs with the same body):
   - Create exactly one narrowly-scoped `Design Correction` card: assignee=`yquantprincipal`, allowlist = the single affected Design file (or RFC/SPEC when cross-doc residual), `parents=[broken Review card]`. Body must quote the unresolved MAJORs by `file:line` extracted from the broken review's findings.
   - Create exactly one fresh independent Review card with `parents=[correction card]`; it may be pre-created to wait on the real dependency. Require the full closure ledger and verdict self-consistency, not just a changed summary. The reviewer must be independent of the correction author and implementer; a fresh review of a changed candidate may use the existing reviewer profile and must produce its own evidence rather than inherit the old verdict.
4. **先建 closure ledger，再发一次修订卡。** 对同一公开契约（例如 `source_trace`）的一个 Gate finding，不要逐轮只修一处文本差异。Orchestrator 必须先汇总 RFC、SPEC、Design、伪代码和测试矩阵的全部等价表示，形成一张修订清单：枚举值域、分隔符/序列化格式、成功与失败路径、warning/error token、trace 顺序、元数据互引与逐字断言。Principal correction 必须一次性统一该清单；独立 Review 的 body 也必须检查整张清单。这样避免“修完值域 → 再发现分隔符 → 再发现成功行”的无限窄循环。
5. **以作者分离与新证据判定独立性，不以更换 profile 代替。** 正常、自洽的 REVISE 后，允许原 reviewer profile 在新卡复审已修订候选，不额外索要换人许可或修改 profile/model。若上一 verdict 本身自相矛盾，主控先机械核对完整 closure ledger，并要求新审查逐项闭合；确需额外审查者时说明具体缺口，不默认增设角色。禁止无候选变化重跑同一 body、沿用旧 PASS，或由修订作者自签通过。
6. Two independent review passes total is legitimate when a sub-decision shifted under correction. A **third consecutive** very-narrow correction on the same Design with the same class of residual = operating on a moving target; stop and re-anchor with the user before creating further corrections.
7. If the correction card itself crashes / times-out (clean `rc=0` exit with no `kanban_complete` or `kanban_block`, dispatcher `protocol_violation`), do not treat it as done. Annotate via `kanban_comment` and create a replacement correction card from the actual last successful planning parent — never re-use the crashed one.

### REVISE with cited findings (orchestrator-side)

A `REVISE` carrying `file:line` evidence is a claim, not a fact. Both unread directions are expensive: forwarding a mis-read finding burns a full correction cycle, and dismissing one you never opened launders a real defect downstream.

1. **Open every cited artifact before acting.** Read the exact source lines, evidence JSON and run records the finding names, and confirm the quoted behavior actually holds there. If a cited “already verified sources” index turns out to hold only booleans, that is itself the finding — say so explicitly instead of inheriting the citation.
2. **Record the verification on the verdict card.** One comment: what you opened, what it actually says, whether each finding holds, and the follow-up card ids. Later readers must be able to tell a confirmed gate from a contested one without replaying the session.
3. **Close it in one pass.** Bind the complete closure ledger to one authorized correction and one independent review of the revised candidate. Inspect the existing graph first: reuse suitable held cards where supported, preserving every prior verdict and requiring a fresh run for the changed candidate. A blocked verdict is not a completed prerequisite; do not make its own correction wait for it to pass. Use the supported return path or, when replacement is necessary, cite the verdict and link the actual satisfied prerequisite. Do not alter history, bypass the review hold or duplicate Implement/Validate.
4. **Reassess any effort estimate you already gave.** A pre-gate range is conditional on the consumer closure and test seams being feasible. After `REVISE`, identify which assumption changed and separate remaining design work from implementation and independent validation. If repeated findings invalidate the scope baseline, explicitly retire the old range and defer a replacement until the design closes; do not keep adding a small fixed surcharge to an unbounded estimate.

### Goal-judge failure containment for narrow document gates

For a narrow RFC/SPEC/Design correction or read-only review with deterministic acceptance, default its Kanban card to **`goal_mode=false`**. A goal judge is useful for genuinely open-ended work, but it adds an infrastructure dependency and must not turn a bounded document correction into repeated retries after the worker has already produced testable evidence.

If a `goal_mode=true` card has already written its allowed artifact and then `kanban_complete` repeatedly fails at the judge layer:

1. Preserve the artifact and add one concise `kanban_comment` containing the exact changed paths, verification commands/results, and the judge error class. Do not burn the iteration budget on repeated completion attempts.
2. Mark the card blocked with the infrastructure reason where the board permits it. A blocked/timed-out card remains **not done**; its worker self-report is never a pass verdict.
3. Create one fresh, **non-goal-mode**, independent read-only verification/review card with a tight acceptance checklist. It must inspect the shared-tree artifacts and run its own scope/diff/static checks; it cannot inherit PASS from the failed card.
4. Do not start T3 merely because the failed correction's files look right. Proceed only after the independent verification/review gives an explicit, self-consistent verdict and the orchestrator records its evidence. If that replacement card also cannot complete, surface the infrastructure blocker rather than recursively creating equivalent cards.

This is a bounded recovery pattern, not a waiver of role separation, production authorization, or a required Design Gate.

Why bounded cycles, not unbounded re-reviews:

- Verdict self-consistency is a stronger signal than "the review ran". Re-running the same reviewer against the same body rarely produces new evidence.
- A narrow correction card makes each unresolved residual **discoverable by `file:line`** in the audit trail — far easier to reference when the next design or the next operator needs to know "why was this changed?".
- A fresh independent card on the corrected file cleanly supersedes the broken verdict; the old card stays in history as evidence for **why** the correction existed.
- This pattern sits alongside `references/review-budget-recovery.md` (which handles the alternative case — review that ran out of budget without verdict, requiring fan-out by acceptance surface). Both replace unbounded reviewer churn with bounded, evidence-linked correction cycles.

## 历史实现与最新冻结契约的漂移检查

当 RFC/SPEC/Design 在某次 Provider smoke、用户裁决或安全收敛后覆盖了旧语义时，T2 文档齐全不等于现有实现已可进入下一张 T3。创建任何 Implement 卡前，执行一次**最新契约 → 当前代码**的反向核对：

1. 从最新三层文档提取不可协商的行为向量：capability 是 fail-stop/stub/real-mappable、字段必须恒为 `None` 还是允许填充、refresh 在各注入状态是否可 fetch/upsert、真实 Provider 是否允许注册/调用，以及 query 的写入禁令。
2. 只读检查现有 domain object、stub/default payload、fixture、service 的 query/refresh 分支和已有测试断言；不能只看文档互引，也不能把旧 task 的 PASS 当作当前语义的证据。
3. 若最新契约要求“字段恒 None”“writer 已注入仍 NotImplementedError”“不得 fetch/upsert”等安全收敛，而历史 stub/fixture、mapper 或 happy-path 仍允许相反行为，即判为**契约—实现漂移**。即使仅发生在 fake/mongomock 路径，也会误导后续实现和测试，属于 T3 前阻断项。
4. 发现漂移时，**不要**创建泛化 T3 或重复旧 Implement。先创建 Principal-only correction card，同步 RFC/SPEC/Design 的代码 allowlist、禁止路径和可证伪验收；随后运行新的独立 Design Gate。仅在 Gate APPROVE 后，才创建最小 allowlist 的 developer repair → fresh 独立 Validate 链。
5. 纠正卡必须把用户授权的副作用边界写成代码级行为：例如未注入 writer 的异常、已注入但未实现的异常，以及两条路径的 fetch/upsert 调用数均为零；不得用“只对真实 Mongo 禁止”偷换为“fake/mongomock 可以写”。

此检查特别适用于 capability 映射、fallback/stub、持久化状态机、Provider activation 和字段语义变更，可防止“旧离线实现先行、最新契约后置”导致的重复开发或安全边界回退。

## 生产 rollout 的参数与时间语义闭合

当 Design 定义受控 rollout、backfill 或生产 read activation 时，除通用副作用边界外，必须审计以下常见的“文档可读但不可执行”冲突：

1. **全量范围必须有唯一的可执行输入。** 若 backfill 需要日期范围，CLI synopsis、参数表、伪代码、默认行为、action plan 与测试矩阵必须逐字一致地定义范围来源（例如 `--range-file`、`--start/--end`）、至少一个输入是否必需、参数组合的优先级/互斥性、日期排序去重、最大范围及无输入时的退出码。不得一处要求范围而另一处的“全量命令”不传范围；也不得让 Developer 决定默认范围。
2. **交易时态不能错误归因给格式校验。** “未来日期”“当日未收盘”“已完成交易日”“非交易日”需要可注入的 `TradeCalendar` / `CompletedSessionPolicy` 一类明确 owner、时区/cutoff、输入输出与 fail-closed 行为。现有 service 若只校验日期格式，文档不得声称其判定收盘状态或抛相应 `ValueError`。离线 T3 以 fake calendar + fake clock 证伪；真实 calendar 读取只留到已授权的独立 Activation 卡。
3. **预算过滤规则必须单义。** 对 repository / BudgetReader 的过滤字段白名单、`find` 与 `aggregate` 首阶段校验、空 filter 的错误类型及负向测试，应在 SPEC 与 Design 只定义一套精确集合；不要把 `market` 等字段留在一层而从另一层漏掉。
4. **修订后的 provenance 也属于契约。** RFC/SPEC/Design 任一层版本改变后，重新检查三层 metadata、source-RFC/SPEC pointers 与 changelog。一个 Design 继续指向已修订前的 SPEC 版本，是阻断性漂移，不是文档装饰问题。
5. **日期表示一旦被探测，必须贯穿同一轮的全部 validator。** 若入口通过样本探测 `YYYYMMDD` / `YYYY-MM-DD`（或其他等价表示），Design 必须列出该值传给 coverage、缺失值检查、候选日筛选、canary 排除、报告格式化的全部 callsite；不得允许其中某个 validator 静默回退到硬编码默认格式。独立 Validate 至少要做两套 main/CLI 等价的 injected/mongomock 测试：每套均放入一个缺失 `close` 的 canonical symbol，并断言它既进入 `close_missing` 又不进入 canary；同时确认原默认格式路径未退化。仅测 helper 的显式格式参数不足以证明 main 调用链正确。

这些项任一不一致时，创建覆盖所有受影响 RFC/SPEC/Design 文件的单张 closure-ledger Principal 修订卡；其后重新独立 Gate。不可用多张零散修订把同一执行语义逐轮推给 Implement。

## 失败处置

- **越界 stub / 实现文件**：先清理卡，随后重新运行本审计。
- **数值、tier、行为矩阵冲突**：派 principal 文档修正卡，不派 Implement。
- **生产副作用未获确认**：可继续推进仅 fake/noop 的实现；真实写入任务必须拆分为确认后的受控阶段。
- **RFC/SPEC/Design 任一层不一致**：修正所有受影响层后重审，不可只把临时决定塞进 T3 body。

## 参考

- `references/design-gate-checklist.md`：可复制的审计证据模板与常见矛盾类型。
- 与 `yquant-ai-coding-pipeline` 一起使用：后者负责阶段编排，本 skill 负责 T2 的实质性放行审计。
