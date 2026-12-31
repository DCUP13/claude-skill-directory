# Agent-native CLI 开发范式

> 调用方是 AI agent，不是人类。所有设计服务于"agent 可靠解析 + 可自省 + 可纠错"。

## 目录

1. 第一原则：Agent 不是人类
2. JSON Envelope 输出契约（核心）
3. Error Code 命名规范
4. Schema 命令自省
5. Dry-run + --yes 两段式写入
6. 类型契约驱动写入
7. 命令分层与文件结构
8. Agent-native 测试范式
9. 依赖与性能原则
10. 何时不该用 agent-native 范式

---

## 1. 第一原则：Agent 不是人类

| 人类 CLI | Agent-native CLI |
|---|---|
| 彩色 TTY 输出 | 纯 JSON envelope |
| 进度条 / spinner | 单次 JSON 输出 |
| 交互式提示 | 必须非交互（agent 不响应 prompt） |
| 错误靠人读 | error.code 机器分支 |
| --help 文本 | schema 命令自省 |
| 自由写文件 | dry-run → --yes 两段式 |

---

## 2. JSON Envelope 输出契约（核心）

所有 stdout 必须是单一 JSON 对象，结构固定：

```json
{
  "ok": true,
  "data": { ... }
}
```

失败时：

```json
{
  "ok": false,
  "error": {
    "code": "document_not_found",
    "message": "Document not found: foo.",
    "hint": "Run `cli schema` ...",
    "confirm": "--yes",
    "issues": [...]
  }
}
```

**铁律**：
- stdout 永远只输出 envelope，不输出任何人类文本
- 退出码：0 = ok:true，非 0 = ok:false
- 人类可读信息放 stderr 或 `--human` 标志，绝不污染 stdout
- agent 靠 `error.code` 分支，**不解析 message**

---

## 3. Error Code 命名规范

稳定机器码，agent 靠它做控制流分支。

### 命名模式

- `<domain>_<problem>`：document_not_found / write_validation_failed
- 全小写 + 下划线
- 不要用 HTTP 风格（404_NOT_FOUND）也不要用 camelCase

### 标准错误码分类

| 类别 | 示例 code | 何时用 |
|---|---|---|
| 参数错误 | unknown_flag / missing_required_argument / invalid_argument | 参数解析失败 |
| 资源不存在 | document_not_found / command_not_found / skill_not_found | 找不到目标 |
| 状态错误 | document_ignored / non_target_document / route_not_found | 资源存在但状态不对 |
| 校验失败 | validation_failed / write_validation_failed | 契约不符 |
| 需要确认 | confirmation_required | 写入操作需 --yes |
| 运行时 | runtime_error | 兜底 |

**每个 error 必须带 hint**：hint 是给 agent 的可执行建议，不是给人看的解释。
好的 hint："Run `cli schema --command write`."
差的 hint："Please check your input."

---

## 4. Schema 命令自省

提供一条 `schema` 命令，返回所有命令的机器可读清单：

```bash
cli schema                     # 列所有命令
cli schema --command <id>      # 单命令详情
```

```json
{
  "ok": true,
  "data": {
    "commands": [
      {
        "id": "write",
        "summary": "...",
        "args": [...],
        "flags": [...],
        "branches": [
          { "code": "write_validation_failed", "when": "..." }
        ]
      }
    ]
  }
}
```

**设计要点**：
- `branches` 字段告诉 agent 这个命令可能返回哪些 error.code
- agent 跑陌生命令前先 `schema --command <id>`，类似 LSP
- 避免在 SKILL/skill prompt 里硬编码命令用法（schema 才是真相源）

---

## 5. Dry-run + --yes 两段式写入

写入类命令（create/update/delete）必须支持两段式：

```bash
cli write --type doc --name foo --body @body.md --dry-run
cli write --type doc --name foo --body @body.md --yes
```

**铁律**：
- 没有 --yes 时，如果 changes 含非 noop，必须返回 `confirmation_required` 错误
- agent 不能自动加 --yes，必须把 changes 给人审核
- dry-run 也要跑完整校验（`data.valid` + `data.errors`）

---

## 6. 类型契约驱动写入

写入前必须查询类型契约，不允许自由发挥：

```bash
cli types list                  # 列所有文档/资源类型
cli types describe <type>       # 单类型契约
```

```json
{
  "name": "architecture",
  "pathPattern": "docs/{type}/{name}.md",
  "requiresName": true,
  "requiresDescription": true,
  "hardLineLimit": 250,
  "sections": [...]
}
```

**设计要点**：
- 契约定义路径模板、字段必填、长度限制、章节要求
- 写入命令（write）必须按契约校验，违反则返回 `write_validation_failed`
- 契约可项目本地覆盖（`.cli/registry/types.json`），不硬编码在 skill 里

---

## 7. 命令分层与文件结构

```
src/
├── cli.ts                # 入口：解析参数 → 分发 → envelope 输出
├── commands/             # 每个命令一个文件
│   ├── schema.ts
│   ├── write.ts
│   └── ...
└── lib/                  # 核心模型层
    ├── envelope.ts       # 统一 JSON 输出
    ├── args.ts           # 参数解析
    └── ...
```

**铁律**：
- `cli.ts` 只做分发，不写业务
- `commands/` 调 `lib/`，绝不反向依赖
- `envelope.ts` 是输出层的唯一出口

---

## 8. Agent-native 测试范式

测试不再用 execaCommand 跑 --version 看文本，而是断言 JSON envelope：

```javascript
const { stdout } = await exec('cli read foo');
const envelope = JSON.parse(stdout);
assert.strictEqual(envelope.ok, true);
assert.strictEqual(envelope.data.name, 'foo');

// 错误路径
const { stdout } = await exec('cli read not-exist');
const envelope = JSON.parse(stdout);
assert.strictEqual(envelope.ok, false);
assert.strictEqual(envelope.error.code, 'document_not_found');
```

---

## 9. 依赖与性能原则

- **零框架**：避免 commander/yargs/inquirer（它们为人类设计）
- **零运行时依赖**或最小依赖（启动越快，agent 调用成本越低）
- 用 Node 原生 `util.parseArgs` 替代 commander
- 用 `process.stdout.write(JSON.stringify(...))` 替代 chalk/console

---

## 10. 何时不该用 agent-native 范式

强制回到人类 CLI 路径的场景：
- 最终用户是开发者（非 agent）
- 需要 TTY 交互（密码输入、列表选择）
- 主要价值在彩色输出和 spinner
- 纯一次性脚本（无 agent 复用价值）
