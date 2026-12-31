#!/usr/bin/env python3
"""策划与立项产物的反作弊红线机械检查（不参与质检放行）。

用途：
- 扫描 `00-立项/`、`01-策划/`、`03-交付/` 下所有 `.md` 文件
- 对 `- 字段名：值` 形式的字段做"违禁词 / 空值 / 未替换模板标记"机械检查
- 输出 FAIL 报告作为独立质检的"硬阈值证据附件"
- 不替代戏剧判断；不能单独作为阶段放行

SKILL.md 与 references/19 规定的反作弊红线：
- 不允许把字段值填成 `待定 / 暂略 / 后补`
- 不允许把模板标记 `[MUST] / [SHOULD] / [MAY]` 留在已落盘文件里没去掉
- MUST 字段不允许空值

使用：
    python3 check_planning.py projects/<slug>             # 扫整个项目
    python3 check_planning.py path/to/项目设定.md         # 扫单个文件

退出码：
    0 = 全部通过
    1 = 至少一处违禁
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


# ===== 反作弊违禁词 =====

# 完全匹配（去除两端空白后）
FORBIDDEN_EXACT = frozenset(
    {
        "待定",
        "暂略",
        "后补",
        "待补",
        "待补充",
        "待定中",
        "tbd",
        "tba",
        "n/a",
        "na",
        "todo",
        "占位",
        "占位符",
        "留空",
        "（待定）",
        "(待定)",
        "（暂略）",
        "(暂略)",
    }
)

# 子串匹配（值里包含这些就算违禁）
FORBIDDEN_SUBSTRINGS = (
    "[must]",
    "[should]",
    "[may]",
    "<待填>",
    "<待补>",
    "<占位>",
)

# 默认扫描的目录（相对项目根）
DEFAULT_SCAN_DIRS = ("00-立项", "01-策划", "03-交付")

# 字段行正则：`- 字段名：值` 或 `- 字段名: 值`（含全角/半角冒号）
FIELD_LINE_RE = re.compile(r"^-\s+(?P<label>[^：:]+?)[：:]\s*(?P<value>.*)$")


# MUST 字段允许列表（按落盘文件名匹配）。`--strict-must` 时除"违禁词 / 模板标记"外，
# 还会校验下面这些字段的值不为空。值匹配按 label 包含字符串判断（容许前后加点缀）。
# 单一真相源：assets/templates/00-项目简报模板.md / 02-锁题摘要模板.md / 25-正式策划产物骨架模板.md
# 中标了 [MUST] 的字段。修改模板时同步更新本表。
MUST_FIELDS: dict[str, tuple[str, ...]] = {
    "项目简报.md": (
        "项目名",
        "发行平台",
        "目标市场",
        "对白语言",
        "内容形态",
        "AI 制作风格",
        "剧本格式",
        "目标受众",
        "题材类型",
        "选题策略",
        "核心设定",
        "常规单集时长",
        "总集数",
        "是否长线项目",
        "AI 制作口径",
        "改编来源",
        "母体来源市场",
        "合规风险预判",
        "用户明确确认原话",
        "确认日期",
        "对应锁题摘要",
        "当前平台/市场判断",
        "当前同质化风险",
        "当前差异化抓手",
        "是否已具备进入锁题摘要的必要信息",
        "会影响后续创作的硬约束",
    ),
    "锁题摘要.md": (
        "项目一句话定义",
        "用户明确确认原话",
        "确认日期",
        "发行平台",
        "目标市场",
        "对白语言",
        "目标受众",
        "题材",
        "选题策略",
        "AI 风格",
        "剧本格式",
        "总集数",
        "常规单集时长",
        "核心卖点 1",
        "为什么这个组合能连载",
        "为什么这个组合适合 AI 竖屏呈现",
        "连载引擎一句话",
        "核心压迫来源",
        "阶段回报节奏",
        "最终采用的市场判断结论",
        "最终差异化抓手",
        "最终最大同质化风险",
        "开篇阶段要先兑现什么",
        "开篇阶段最重要的钩子",
        "合规风险预判",
        "必须保留",
        "禁止跑偏",
        "本地化要求",
        "母体来源市场",
    ),
    "项目设定.md": (
        "一句话题眼",
        "发行平台",
        "目标市场",
        "对白语言",
        "目标观众",
        "选题策略",
        "目标市场原生承诺",
        "母体来源市场",
        "观众为什么点开",
        "连载引擎一句话",
        "核心压迫来源",
        "压迫→爽点映射",
        "观众为什么追",
        "阶段回报节奏",
        "AI 制作风格",
        "角色识别锚点",
        "视觉系统与规则后果",
        "高复用资产策略",
        "题材原生压迫机构",
        "主流爽点",
        "价值观红线规避",
    ),
    "世界观设定.md": (
        "世界观一句话",
        "时空与覆盖范围",
        "公众秩序",
        "私密秩序",
        "明规则",
        "潜规则",
        "阵营与权力结构",
        "代价与禁忌",
        "世界如何压迫主角",
    ),
    "故事梗概.md": (
        "类型与题眼",
        "主角与开局困境",
        "主目标",
        "主要对手与核心对抗",
        "主卖点与续看理由",
        "中段升级",
        "终局兑现",
    ),
    "故事大纲.md": (
        # `全剧升级链一句话` 是顶层字段；`开篇与卷入 / 第一阶段推进 / 中段升级 /
        # 后段失控 / 结局收束` 五段是 H2 标题，由 check_story_outline_sections() 单独校验
        "全剧升级链一句话",
    ),
    "人物小传.md": (
        # `三链对照表` 是 H2 section（## 〇、三链对照表）；由 check_section_present() 单独校验
        "主关系一句话",
        "主角压力来源",
        "核心对手压迫方式",
        "核心关系位拉扯方式",
    ),
}


# 需要按 H2 标题存在性校验的产物（标题中包含子串即视为存在）
MUST_SECTION_HEADINGS: dict[str, tuple[str, ...]] = {
    "人物小传.md": ("三链对照表",),
}

# 故事大纲.md 五段结构 + 每段六字段
STORY_OUTLINE_STAGES = (
    "开篇与卷入",
    "第一阶段推进",
    "中段升级",
    "后段失控",
    "结局收束",
)
STORY_OUTLINE_STAGE_FIELDS = (
    "阶段目标",
    "主要阻力",
    "推进方式",
    "关键翻面",
    "阶段回报",
    "接口遗留",
)


def detect_must_fields_for_file(path: Path) -> tuple[str, ...]:
    """按文件名匹配 MUST 字段列表；未匹配的文件返回空 tuple。"""
    return MUST_FIELDS.get(path.name, ())


def detect_must_sections_for_file(path: Path) -> tuple[str, ...]:
    """按文件名匹配 MUST 段落标题列表；未匹配返回空 tuple。"""
    return MUST_SECTION_HEADINGS.get(path.name, ())


def check_section_present(text: str, heading_keyword: str) -> bool:
    """检查文件里是否有 ## 二级标题（或更高）包含给定关键词。"""
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#") and heading_keyword in stripped:
            return True
    return False


def check_story_outline_sections(text: str) -> list[str]:
    """对 `故事大纲.md` 校验五段 × 六字段结构；返回缺失项（中文描述）列表。"""
    missing: list[str] = []
    lines = text.splitlines()
    # 收集所有 H2 标题
    h2_lines: list[tuple[int, str]] = []
    for index, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("## ") and not stripped.startswith("###"):
            h2_lines.append((index, stripped))

    # 每段必须有对应 H2
    stage_to_section_index: dict[str, int] = {}
    for stage in STORY_OUTLINE_STAGES:
        match_idx = None
        for idx, (line_no, heading) in enumerate(h2_lines):
            if stage in heading:
                match_idx = idx
                break
        if match_idx is None:
            missing.append(f"缺少 H2 段落 `## {stage}`")
        else:
            stage_to_section_index[stage] = match_idx

    # 每段下面六字段都要存在
    for stage, section_idx in stage_to_section_index.items():
        start_line = h2_lines[section_idx][0]
        end_line = h2_lines[section_idx + 1][0] if section_idx + 1 < len(h2_lines) else len(lines) + 1
        section_blob = "\n".join(lines[start_line:end_line - 1])
        for field in STORY_OUTLINE_STAGE_FIELDS:
            field_re = re.compile(r"^[-*]?\s*" + re.escape(field) + r"\s*[:：]", re.MULTILINE)
            if not field_re.search(section_blob):
                missing.append(f"段落 `## {stage}` 下缺字段 `- {field}：`")
    return missing


@dataclass(frozen=True)
class Violation:
    """单条违禁记录。"""

    severity: str  # "FAIL"
    rule: str
    field: str
    value: str
    file: str
    line: int


def is_forbidden_value(value: str) -> tuple[bool, str]:
    """判断字段值是否命中违禁规则。

    返回 (是否违禁, 命中的规则名)。
    """
    stripped = value.strip().lower()
    if not stripped:
        # 空值单独由调用方根据上下文判断；这里只检"被填了违禁词"
        return False, ""
    if stripped in FORBIDDEN_EXACT:
        return True, "forbidden_exact"
    for substr in FORBIDDEN_SUBSTRINGS:
        if substr in stripped:
            return True, "forbidden_substring"
    return False, ""


def check_file(path: Path, strict_must: bool = False) -> list[Violation]:
    """扫描单个 .md 文件的字段值。

    `strict_must = True` 时，按 MUST_FIELDS 配置校验该文件的 MUST 字段不为空。
    """
    violations: list[Violation] = []
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    must_labels = detect_must_fields_for_file(path) if strict_must else ()
    seen_must_labels: set[str] = set()

    for index, raw_line in enumerate(lines, start=1):
        # 跳过 HTML 注释段（简单启发式：行首是 `<!--`）
        if raw_line.lstrip().startswith("<!--"):
            continue
        # 跳过表格行
        if "|" in raw_line and raw_line.lstrip().startswith("|"):
            continue
        # 解析字段
        m = FIELD_LINE_RE.match(raw_line.strip())
        if not m:
            continue
        label = m.group("label").strip().replace("`", "")
        value = m.group("value").strip()

        # 去掉值末尾的 [MUST]/[SHOULD]/[MAY] 注释（落盘文件应该已经去掉，但容错）
        value_no_marker = re.sub(r"\s*\[(MUST|SHOULD|MAY)[^\]]*\]\s*$", "", value).strip()

        forbidden, rule = is_forbidden_value(value_no_marker)
        if forbidden:
            violations.append(
                Violation(
                    severity="FAIL",
                    rule=rule,
                    field=label,
                    value=value,
                    file=str(path),
                    line=index,
                )
            )

        # 单独检"留了模板标记没去掉"
        if re.search(r"\[(MUST|SHOULD|MAY)\b[^\]]*\]\s*$", value):
            violations.append(
                Violation(
                    severity="FAIL",
                    rule="template_marker_left",
                    field=label,
                    value=value,
                    file=str(path),
                    line=index,
                )
            )

        # MUST 字段空值检查（仅 --strict-must）
        if must_labels:
            for must_label in must_labels:
                if must_label in label:
                    seen_must_labels.add(must_label)
                    if not value_no_marker:
                        violations.append(
                            Violation(
                                severity="FAIL",
                                rule="must_empty",
                                field=label,
                                value="（空）",
                                file=str(path),
                                line=index,
                            )
                        )
                    break

    # MUST 字段缺失（整个字段没出现在文件里）
    if must_labels:
        for must_label in must_labels:
            if must_label not in seen_must_labels:
                violations.append(
                    Violation(
                        severity="FAIL",
                        rule="must_missing",
                        field=must_label,
                        value="（字段缺失）",
                        file=str(path),
                        line=0,
                    )
                )

    # MUST 段落标题缺失（如人物小传的"三链对照表"）
    if strict_must:
        for heading_keyword in detect_must_sections_for_file(path):
            if not check_section_present(text, heading_keyword):
                violations.append(
                    Violation(
                        severity="FAIL",
                        rule="must_section_missing",
                        field=heading_keyword,
                        value="（H2 段落缺失）",
                        file=str(path),
                        line=0,
                    )
                )

        # 故事大纲.md 五段 × 六字段结构校验
        if path.name == "故事大纲.md":
            for missing_msg in check_story_outline_sections(text):
                violations.append(
                    Violation(
                        severity="FAIL",
                        rule="story_outline_structure",
                        field="故事大纲结构",
                        value=missing_msg,
                        file=str(path),
                        line=0,
                    )
                )

    return violations


def collect_target_files(target: Path) -> list[Path]:
    """根据输入路径收集要扫描的 .md 文件。"""
    if target.is_file():
        return [target] if target.suffix == ".md" else []

    # 目录：按默认目录列表收集
    files: list[Path] = []
    for dirname in DEFAULT_SCAN_DIRS:
        sub = target / dirname
        if sub.exists() and sub.is_dir():
            files.extend(sorted(sub.rglob("*.md")))
    return files


def format_report(violations: list[Violation]) -> str:
    """输出可读报告。"""
    if not violations:
        return "[OVERALL] 反作弊红线全部通过（这只代表违禁词检查；MUST 字段是否实质有内容仍由独立复检判断）"

    by_file: dict[str, list[Violation]] = {}
    for v in violations:
        by_file.setdefault(v.file, []).append(v)

    out: list[str] = []
    for file, vs in by_file.items():
        out.append(f"\n=== {file} ===")
        for v in vs:
            out.append(
                f"  [{v.severity}] {v.rule} @ L{v.line}: 字段 `{v.field}` 值 `{v.value}` 命中违禁规则"
            )
    out.append("")
    out.append(f"[OVERALL] 共 {len(violations)} 处违禁；建议先按提示修后再交独立质检")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="策划与立项产物的反作弊红线机械检查（不参与质检放行）",
    )
    parser.add_argument(
        "target",
        help="项目根目录（如 projects/<slug>）或单个 .md 文件",
    )
    parser.add_argument(
        "--strict-must",
        action="store_true",
        help="额外校验 MUST_FIELDS 配置里的字段不为空 / 不缺失（按文件名匹配；详见 references/19-质量门禁.md）",
    )
    args = parser.parse_args(argv)

    target = Path(args.target).expanduser().resolve()
    if not target.exists():
        raise SystemExit(f"Target not found: {target}")

    files = collect_target_files(target)
    if not files:
        raise SystemExit(
            f"No planning .md files found at: {target}\n"
            f"（项目模式下扫描 {' / '.join(DEFAULT_SCAN_DIRS)} 子目录）"
        )

    all_violations: list[Violation] = []
    for path in files:
        all_violations.extend(check_file(path, strict_must=args.strict_must))

    print(format_report(all_violations))
    return 0 if not all_violations else 1


if __name__ == "__main__":
    raise SystemExit(main())
