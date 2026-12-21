# Provider 可用性分诊（派卡前 / 降级判定）

适用范围：orchestrator 或任一 worker profile 报模型错误、需要判断"是模型不可用、密钥失效、代理出口被拦，还是配额耗尽"时；以及需要确认一张卡"实际由哪个模型服务"时。

## 1. 先分类，再动作

| 返回特征 | 层级 | 判定 | 正确动作 |
|---|---|---|---|
| HTTP 403 + **HTML** 正文（含 `Unable to load site`、`Ray ID`、CDN 品牌页） | 网络/WAF，请求未到鉴权层 | 代理出口 IP 被目标 CDN 判为异常 | 换代理节点/退出 VPN（修复点在 Windows 侧代理客户端）；WSL 内的 proxy 配置、no_proxy、unit 改动都无效 |
| HTTP 403 + **JSON** 正文 | 鉴权层 | 凭据过期/权限不足 | 查凭据；不要去调代理 |
| HTTP 429 + `Usage limit reached ... reset at <time>` | 配额层 | 该 provider 额度耗尽 | 等 reset 或换 provider；重试同一 provider 无意义 |
| `Provider said: ... upstream blocked` | 网络/WAF | 同第一类 | 同第一类 |
| `Unknown skill(s): X` | 初始化 | P-1b / P-1c，不是模型问题 | 走 skill 可见性诊断 |

关键点：**HTML 403 与 JSON 403 的处置完全相反**，先用响应体类型分流，不要一看到 403 就去改密钥。

## 2. 探测命令（按需组合，不做整仓扫描）

```bash
# A. 看 profile 实际服务模型 + 是否触发 fallback（stderr 的 "Model fallback:" 行）
hermes -p <profile> chat -q '只回复 OK'

# B. 锁定单个 provider，排除 fallback 干扰
hermes -p <profile> chat --provider <provider> -m <model> -q '只回复 OK'

# C. 看真实响应体是 HTML 还是 JSON（决定 WAF 还是鉴权）
curl -sS -o /tmp/probe.html -w 'HTTP=%{http_code}\n' <endpoint>
head -c 300 /tmp/probe.html

# D. 确认出口是否走代理，以及代理地址
env | grep -i proxy
```

## 3. 出口 IP 被拦的确认与排除

- WSL 内直连目标域名常常不通（该域名必须走代理），因此 `curl --noproxy '*'` 超时**不能**用来判定目标不可用，只能说明直连路径不存在。
- 反向确认：`curl` 同一域名经代理返回 HTML 403 + Ray ID，且响应正文出现目标出口 IP，即为出口 IP 被拦；此时其他走同一代理的正常站点通常仍可用。
- WAF 类拦截在 WSL 侧不可修复，只能通过更换 Windows 侧代理节点/关闭 VPN 改变出口 IP。

## 4. 与 fallback 链的关系

fallback 是**透明**的：worker 不会报错，卡片状态照常变 done。判定一次探测的真实服务模型，只能靠 stderr/日志里的 fallback 提示行：

```
grep -E "Fallback activated|Model fallback" ~/.hermes/profiles/<worker>/logs/agent.log
```

因此：

- `hermes -p <profile> chat -Q -q '只回复 OK'` 会只回文本、把 fallback 提示行压掉：stdout 干净不能证明走了 primary。确认方法是在同一次探测后立刻 `grep 'API call' ~/.hermes/profiles/<profile>/logs/agent.log | tail -3`，看最新一行的 `model=` / `provider=` 是否为主链；同时顺手确认该 profile 的 `skills.external_dirs` 含目标项目 skills 目录。
- **高价值卡的派发前**至少探测一次 assignee profile 的 primary provider 是否真正响应；若 primary 不通而靠 fallback 承接，须在卡 body / 验收记录里写明"本阶段实际服务模型为 X"。
- **资金、风控、实盘放行前的独立 Validate 若由弱模型承接**，其结论强度下降，必须在验收结论中显式标注，不得以"卡片 done"等同于"强模型独立验收通过"。
- 修 provider 优先级高于改 fallback 顺序：把弱模型提前只是临时妥协，不能替代恢复 primary。

## 5. 派卡前最小检查清单

1. assignee profile 的 primary provider 是否真的响应（不是仅配置存在）。
2. 该卡是否属于"结论强度依赖模型能力"的高价值类别（独立 Validate、交易放行、安全裁定）。
3. 若依赖 fallback 承接：是否已在 body/验收记录标注实际模型，以及是否需要 Pascal 决策降档放行。
