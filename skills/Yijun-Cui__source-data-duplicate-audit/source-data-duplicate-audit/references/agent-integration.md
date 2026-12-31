# Agent 通用接入

接入依赖的是文件和进程能力。Agent 需要读取项目与 XLSX 文件，在本机或已授权的运行环境调用 Python，并读取输出。查重引擎使用 Python 3.10 及更新版本的标准库。

## 1. 获取与加载

从 [GitHub 仓库](https://github.com/Yijun-Cui/source-data-duplicate-audit) 克隆，或从 [Releases](https://github.com/Yijun-Cui/source-data-duplicate-audit/releases/latest) 下载 ZIP。首次获取需要网络，解压后的查重过程可以离线运行。

通用入口为根目录的 [AGENTS.md](../AGENTS.md) 和 [SKILL.md](../SKILL.md)。将 [通用任务提示词](../prompts/audit-request.md) 交给 Agent，并给出真实的项目路径、源文件路径和输出目录。

| 环境能力 | 接入方式 |
| --- | --- |
| 可读文件、可运行终端的 Agent | 读取通用入口，直接调用 Python CLI |
| 可自动发现 `SKILL.md` 的 Agent | 将完整项目复制到该宿主的技能目录，再按宿主方式加载 |
| 自建 Agent、工作流或 Python 应用 | 用进程参数列表调用 `--json` 接口，读取返回文件 |
| 只能聊天或浏览网页的助手 | 读取规范，由用户在本机执行命令并回传结果 |

Claude Code、Gemini CLI、Cursor、Cline、OpenHands 和 Codex 等应用均可采用“显式读取文件＋终端调用”的接入方式，前提是当前会话已开放这些能力。仓库附带 `CLAUDE.md`、`GEMINI.md` 和 Codex 元数据入口，实际自动发现方式由各宿主版本决定。

本项目测试的是通用执行接口、安装和输出，不把这些测试表述为每款 Agent 产品的实机认证。无文件或进程权限的环境需要用户执行命令，或由使用者提供受控的工具桥接。

## 2. 安装到任意目录

直接从下载目录执行即可，安装属于可选步骤。需要复制到某个宿主时，在项目根目录运行：

```text
python -B -X utf8 scripts/install-skill.py --target-dir /path/to/agent-skills/source-data-duplicate-audit
```

`--target-dir` 是完整目标目录；其名称由使用者选择。`--skills-dir` 则表示父目录，脚本会自动追加 `source-data-duplicate-audit`：

```text
python -B -X utf8 scripts/install-skill.py --skills-dir /path/to/agent-skills
```

路径包含空格时加引号。Windows 使用实际的盘符路径，macOS 和 Linux 通常使用 `python3`。安装会复制白名单中的完整文档、脚本和模拟数据；目标已存在时停止，不覆盖旧版本。

不带目标参数时，安装脚本继续使用原有 Codex 默认目录，并尊重 `CODEX_HOME`。这只是兼容入口，查重引擎不读取 Codex 配置。

## 3. 命令与状态

通用命令保持原来的 4 个子命令。机器调用把全局参数 `--json` 放在子命令之前。

```text
python -B -X utf8 scripts/data-audit.py --json inspect --input source.xlsx --out runs/run-01/inventory.json
python -B -X utf8 scripts/data-audit.py --json draft-map --input source.xlsx --out runs/run-01/groups-draft.json
python -B -X utf8 scripts/data-audit.py --json audit --input source.xlsx --map groups.json --out runs/run-01/result
python -B -X utf8 scripts/data-audit.py --json demo --out demo-run
```

`inspect` 清点结构。`draft-map` 写入 `reviewed: false` 的简单列式草稿。Agent 或研究者核对最终映射后再运行 `audit`。`demo` 只生成模拟数据，不能代替真实工作簿的结构检查。

执行成功时，标准输出为一个 JSON 对象，退出码为 `0`。已处理的参数、输入和审查失败返回 `ok: false`，退出码为 `2`；标准错误保留诊断信息。`--help` 是面向人的帮助输出。

```json
{
  "interface_version": "1.0",
  "version": "1.1.0",
  "rules_version": "1.0.0",
  "ok": true,
  "command": "audit",
  "status": "complete_for_mapped_rules",
  "findings": 161,
  "source_sha256": "9f31d0b36c2ec977d4ad5bb91825fe07845d0d91ae65a77060c574700b65edc3",
  "outputs": {
    "workbook": "/absolute/path/review.xlsx",
    "report": "/absolute/path/report.md",
    "analysis": "/absolute/path/analysis.json",
    "coverage": "/absolute/path/coverage.json",
    "mapping": "/absolute/path/mapping-used.json",
    "verification": "/absolute/path/verification.json"
  }
}
```

上例中的 `161` 是附带模拟数据的规则命中数，不是独立问题数。实际数量以运行结果为准。正式响应格式见 [JSON Schema](agent-response.schema.json)；完整匹配证据保存在 `analysis.json`，不全部塞入标准输出。

失败响应的 `outputs` 为空。失败过程中可能留下 `coverage.json` 等诊断文件，但这些文件不构成完整结果。遇到非 `0` 退出码、缺少 JSON 或 `ok: false`，均停止成功交付流程。

```json
{
  "interface_version": "1.0",
  "version": "1.1.0",
  "rules_version": "1.0.0",
  "ok": false,
  "command": "audit",
  "status": "failed",
  "outputs": {},
  "error": {"code": "audit_failed", "message": "Coverage incomplete: ..."}
}
```

参数解析失败时，`command` 为 `null`，错误代码为 `invalid_arguments`。引擎级失败使用 `audit_failed`。无法启动 Python、进程被中断等情况由调用端根据退出码和缺失响应处理。

## 4. 在自建 Agent 中调用

使用参数列表和 `shell=False`，让文件名保持原样，不把路径拼成 shell 指令。

```python
import json
import subprocess
import sys
from pathlib import Path

project = Path("source-data-duplicate-audit").resolve()
source = Path("source.xlsx").resolve()
mapping = Path("groups.json").resolve()
output = Path("runs/run-01/result").resolve()

process = subprocess.run(
    [sys.executable, "-B", "-X", "utf8", str(project / "scripts/data-audit.py"),
     "--json", "audit", "--input", str(source), "--map", str(mapping), "--out", str(output)],
    capture_output=True, text=True, encoding="utf-8", shell=False,
)
if process.returncode != 0:
    raise RuntimeError(process.stdout or process.stderr)
response = json.loads(process.stdout)
if not response["ok"]:
    raise RuntimeError(response["error"]["message"])
analysis = json.loads(Path(response["outputs"]["analysis"]).read_text(encoding="utf-8"))
verification = json.loads(Path(response["outputs"]["verification"]).read_text(encoding="utf-8"))
```

映射审查发生在调用 `audit` 之前。`ok: true` 表示已映射规则执行完成；结论仍需结合图注、实验记录、样本 ID 和计算口径解释。

## 5. 迁移与权限

原来的 `python scripts/data-audit.py audit ...` 用法保持有效。`install-skill.py` 不带目标参数的 Codex 行为也继续保留。工具版本升级为 `1.1.0`，查重阈值口径保持 `1.0.0`。

项目不要求 Agent 使用某个供应商的 SDK、账号或联网服务。宿主本身如何处理上传文件和提示词，取决于使用者的部署方式。真实数据只有在用户授权后才应发送给外部模型或服务。
