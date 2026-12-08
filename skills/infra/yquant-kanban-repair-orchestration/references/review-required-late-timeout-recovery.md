# 迟到 timeout：按当前任务与 run 恢复

## 适用范围
实现已提交交接、进入独立验收或已经完成后，又收到 timeout、iteration-budget 或 will-retry 通知。通知只触发核验，不证明任务被重新排队。

## 只读核验顺序
1. `kanban_show(<实现卡>)`：读取当前 `task.status/current_run_id/completed_at`、runs 的 outcome/metadata、completed 与 timeout 事件时间线；字段以实际响应结构为准。
2. `kanban_show(<既有验收卡>)`：核真实 parents、当前状态及最新裁定，区分排队、运行、PASS 与 REVISE；不要因实现完成就推导验收通过。
3. 需要校准实物时，只检查原 allowlist 的路径过滤 diff、候选清单及既有原生回执；共享树其他 dirty 不归本卡，不为迟到通知重复跑全矩阵。

## 判定表
| 当前事实 | 动作 |
|---|---|
| 实现 done、有效 run completed、无新 run | 记录迟到 lifecycle 事件；保持终态，沿既有验收推进，不重试、不 unblock、不建恢复卡 |
| 实现因等待验收而 blocked、无新 run、候选稳定 | 保持既有交接与依赖；按当前受支持流程续原独立验收，不仅凭 timeout 解锁 |
| 实际存在新 retry | 核是否为同候选的重复实现及有无写入；仅冻结重复执行，保留有效候选、原生结果和事件，不清理共享树 |
| 当前确有未完成工作或候选漂移 | 按主技能恢复协议定位剩余缺口，不把旧 completed 交接当当前候选已通过 |

## 交接与图卫生
- 复用真实 Implement → Validate 依赖；背景来源写在 body，不为绕过阻塞而虚挂 Design 父边。
- 同一卡 completed 后的迟到 timeout 不撤销既有证据；独立验收后来发现的真实反例仍可使整体 REVISE，二者分开裁定。
- 只有真实缺陷需要新候选且原卡不能安全续接时才追加最小 Fix → 独立 Validate；先查已有后代并读回精确卡面，不重建规划设计。
- 面向用户给当前阶段、已验证实物、下一真实依赖和生产边界；不把创建回执、心跳或单一 timeout 文本当成功或失败结论。
