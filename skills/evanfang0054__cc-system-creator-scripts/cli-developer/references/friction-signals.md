# Friction Signals 与 Intent 观测（进阶）

> 让 CLI 从"被动执行"升级为"可自我维护的系统"。agent 周期性消费这些信号，自动修复使用中暴露的质量问题。

## 目录

1. 为什么需要观测系统
2. 三种观测对象
3. Friction Signal 设计
4. Intent 观测系统
5. 周期性维护 Loop
6. 日志文件管理
7. 何时引入观测系统
8. 实现优先级

---

## 1. 为什么需要观测系统

普通 CLI：跑完就结束，问题只能靠人发现。

agent-native CLI：agent 会**反复调用**你的 CLI。每次调用都是一次"使用观测"。把摩擦记录下来，agent 周期性消费，就能自动纠错——这是 docs-harness 的核心创新。

---

## 2. 三种观测对象

| 观测对象 | 存储位置 | 描述什么 |
|---|---|---|
| Command run log | `.cli/logs/<date>/runs.jsonl` | 每次命令执行的 envelope 副本 |
| Friction signal | `.cli/logs/<date>/signal.jsonl` | 非阻塞质量问题（能用但不够好） |
| Intent observation | 从 run log 派生 | agent 调用时声明的"为何而调" |

---

## 3. Friction Signal 设计

### 3.1 什么是 friction

非阻塞问题——命令能完成，但暴露出可改进的质量信号。**不是 error**（error 阻塞并返回 error.code），是"事后可观测的优化机会"。

### 3.2 Signal 数据结构

```json
{
  "version": 1,
  "id": "sig_a3f2b9c1d8e0f4a2",
  "createdAt": "2026-06-29T10:30:00Z",
  "handled": false,
  "frictionPattern": "empty_route",
  "target": {
    "kind": "route",
    "path": "AGENTS.md",
    "name": "root",
    "line": 42
  },
  "impact": "This route cannot help agents discover any document.",
  "suggestion": "Add the relevant entries, or remove the route."
}
```

### 3.3 Friction Pattern 枚举设计

定义你领域的"质量反模式"，每个 pattern 配 impact + suggestion：

| Pattern | 触发场景 |
|---|---|
| `empty_<resource>` | 资源存在但内容为空 |
| `<resource>_unindexed` | 资源存在但不可被发现 |
| `<resource>_orphaned` | 资源被引用但不存在 |
| `fallback_used` | agent 拿到的是兜底结果 |
| `contract_violation` | 内容违反类型契约 |
| `duplicate_<x>` | 同名/同 ID 冲突 |

**设计原则**：
- 每个枚举值稳定不变（agent 代码会依赖）
- impact 描述"为什么这是问题"
- suggestion 描述"agent 该怎么修"
- **不要过度枚举**：从最痛的 5-10 个开始，按需扩展

### 3.4 Signal 写入时机

**不要在 error 路径写 signal**——error 是阻塞问题，应该直接返回让 agent 处理。

signal 应该写在**成功路径上发现的副作用**：

```javascript
writeSuccess(data);
if (detectedFriction) {
  await writeSignals({ root, signals: [buildSignal({...})] });
}
```

### 3.5 Signal 命令接口

```bash
cli signal list --unhandled --since 2026-06-28
cli signal mark-handled <id>
```

**铁律**：
- `list --unhandled` 只返回 handled=false
- `mark-handled` 必须校验当前 `cli validate` 通过（避免在系统损坏时标记完成）

---

## 4. Intent 观测系统

### 4.1 --intent 标志

读取/查询类命令支持 `--intent "<why>"`：

```bash
cli read foo --intent "排查 token 刷新 bug"
cli insight src/auth --intent "需要修改登录逻辑"
```

intent 不影响命令成功/失败/数据返回，**纯粹是使用证据**，写入 run log。

### 4.2 Intent 聚合命令

```bash
cli intent list --since 2026-06-28 --until 2026-06-29
```

返回按 target.name 分组的使用统计：

```json
{
  "targets": [
    {
      "name": "auth-module",
      "usage": [
        {
          "description": "Use when modifying login logic",
          "intent": "排查 token 刷新 bug",
          "count": 3,
          "evidence": ["read"]
        }
      ],
      "readCount": 3
    }
  ]
}
```

### 4.3 Drift Detection（漂移检测）

对比 5 个证据面，发现文档/资源与实际使用的偏差：

| 证据面 | 来源 |
|---|---|
| `name` | 资源稳定身份 |
| `usage.description` | metadata / 索引条目的"何时该用" |
| `usage.intent` | agent 实际为何用它 |
| 实际内容 | `cli read <name>` |
| 相关代码/配置 | 实现层 |

**漂移假设**（满足任一即认为有 drift）：
1. name 暗示的职责 ≠ 实际内容
2. description 比 intent 窄（用户意图超出描述范围）
3. description 比实际内容宽（描述夸大）
4. 内容过时或与代码不符
5. 一个资源承担多种职责（应拆分）

---

## 5. 周期性维护 Loop

通过 skill 形式提供维护流程（不是 CLI 命令，是 prompt）：

```
cli skills read schedule-quality-maintenance
```

Agent 读取该 skill 后执行：

```
Phase 1: Signal 修复
  → cli signal list --unhandled
  → 对每条 signal 按 suggestion 修复
  → cli signal mark-handled <id>

Phase 2: Intent Drift 分析
  → cli intent list --since <last-run>
  → 对每个 target 做 5 证据面比对
  → 修复真实漂移

Finish: cli validate + 汇报
```

**调度**：skill 本身不带调度器，由 agent 所在环境触发（Claude Code 的 /loop、cron 等）。

---

## 6. 日志文件管理

- 默认存储 `.cli/logs/<YYYY-MM-DD>/`，**默认 gitignore**
- 按日期分目录，便于按时间窗查询
- jsonl 格式（每行一 JSON 对象），append-only
- 写入用 atomic write（temp + rename），避免并发损坏

---

## 7. 何时引入观测系统

**不要默认引入**。满足以下条件之一才考虑：

- agent 会**反复调用**你的 CLI（一次性脚本不需要）
- CLI 管理的资源会**演化**（文档会过时、配置会漂移）
- 你想要"自我维护"能力（kasong 推文那个 loop）
- 已经有 agent 在跑周期任务（Claude Code / cron agent）

**不引入的场景**：
- 一次性数据转换脚本
- 纯查询类 CLI（无写入）
- 用户偶尔手动调用的工具

---

## 8. 实现优先级

如果决定引入，按这个顺序：

1. **Command run log**（最便宜，所有命令自动记录 envelope）
2. **Intent --intent 标志**（读取类命令加上，agent 调用时传）
3. **Signal 摩擦信号**（定义 5-10 个最痛的 pattern）
4. **Intent list 聚合**（数据够了再做聚合）
5. **Schedule maintenance skill**（最后包一层 prompt）
