# T1 RFC/SPEC 独立放行审计清单

适用：涉及数据模型、持久化、外部 Provider、查询路径或生产授权的 Full Flow T1 完成后、创建 T2 Design 之前。

## 原则

`task=done`、worker handoff、文件存在、`git diff --check` 只证明交付和基础格式，不证明 RFC/SPEC 可安全派生 Design。T2 必须等待 orchestrator 的独立只读审计 PASS。

## 最小审计

1. **范围与阶段事实**：复核 name-status 与 diff-check；T1 仅含 allowlist 文档；计划/候选/待验证内容不得写成已实现、已注册、已通过或已激活。
2. **静态基线交叉核对**：被引用的接口、配置落点、registry API、TTL语义、测试目录和已有能力名必须与代码一致；不可引用不存在API、错误注册点或不可达配置键。若结论依赖“复用原reader/只补接线”，先按`design-baseline-reconciliation`的逐事实追链流程核到最终副作用门，不能只查函数存在或旧测试PASS。
3. **契约自洽性**：摘要、schema、`from_dict`、验收和测试计划的字段数/字段名一致；代码式 dataclass/签名语法可用；唯一键覆盖市场、时间、标的/记录 scope，市场级与标的级记录不可共用含混主键。
4. **读写与治理边界**：标准 query 默认只读，cache miss/fallback fetch 不能隐式 Mongo/Cache 物化写入；物化仅发生在显式 refresh/ETLV ingest。记录级 provenance/quality 标记须与冻结的 QualitySummary 明确区分。
5. **外部与生产 Gate**：Provider 覆盖、许可证/token、频率、timeout、限速、字段映射均是待验证项，除非可追溯证据已存在。每个真实 API probe、DDL、DML/canary 须独立列明目标、最小样本/最大请求量、影响、停止与回滚条件；“临时集合/测试库”不自动豁免真实 Mongo 授权。
6. **分期一致性**：独立子阶段与 Gate 前置条件必须一致；并行计划态文档不可被描述为已完成前置。

## 决策

1. **先核现有图。** 读取本链exact task的状态、parents、children与最后有效run；已有修订、独审或可复用Design时不重复创建。
2. **无阻断且尚无T2：** 主控签收后创建Design，挂真实已完成契约门；若已有独立审计任务，也将其作为真实parent，不能仅在正文引用PASS。
3. **发现当前合同阻断：** 先向用户说明必要性、现有功能影响及替代方案，按主技能取得所需修订确认；再建仅文档allowlist修订及新独立审查。优先挂已完成的实际审计；若只有blocked Design的发现，以已完成且适用的契约阶段为修订parent，引用阻塞证据，不形成循环。
4. **有效Design仅待修订决定：** 保留原卡及已落盘部分，把新独审连为其真实parent。独审PASS后由主控核版本、SHA和零未闭合finding，写续接评论明确覆盖旧输入与旧禁止项的范围，再unblock原卡；不因一个表示问题重做整段设计。合同已授权的精确schema/layout设计不再作为同一阻断重报，超出合同的新政策仍须停止。
5. **执行中断且无产物：** 核最近一轮、工作树与回执，区分缺登记、缺裁定和确无产物。保留失败记录，不把中断当作契约退回。前提已恢复且原卡可续时只补缺项；仅在确认原卡不可续时按主技能的 Worker-Crash Replacement Gate 替换该节点，避免重复派发。

## 静态检查的基线与上下文

1. 用原生文件工具保存允许路径的开工前像，并记录逻辑文档路径和SHA；将累计工作树diff与本次前像增量分开归属。
2. 比较前像/后像的相对链接时，始终以原文档目录解析。前像搬到scratch后的磁盘位置不是文档语义位置；不要把因此新增的找不到链接计入修订缺陷。
3. 对链接分别核实际文件与fragment目标；对表格分别核变更行与已知基线残余。使用同一检查规则和原目录上下文比较前后，不为求绿修改共享checker、放宽断言或扩改无关历史正文。
4. 保留通用checker的真实native exit及findings，并逐项说明基线/增量和当前消费者影响；定向链接/锚点/增量检查成功不等于全文ALL CLEAN。作者检查计数和未由reviewer重跑的脚本，不作为独立执行计数。
5. 完成时对精确文档路径执行`git diff --check -- <paths>`、`git status --short --untracked-files=all -- <paths>`和`sha256sum <paths>`，记录实际argv/cwd/native exit；这些命令只证明格式、范围和候选身份，不能代替语义审查或业务测试。
