"""批次写作单时序检查工具。

用途：
- 检查 `90-内部工作稿/批次写作单-EPxxx-EPxxx.md` 的 mtime
  必须早于该批所有 `02-剧本/第XXX集.md` 的 mtime
- 防止"先写正文、再回填批次写作单"的事后伪装
- 不参与质检放行；只发现工艺顺序问题

使用：
    python3 check_batch_plan.py projects/<slug>
    python3 check_batch_plan.py projects/<slug> --range EP001-EP005

退出码：
    0 = 全部批次时序合规
    1 = 至少一批批次写作单 mtime 晚于其覆盖正文集 mtime（事后回填）
    2 = 输入异常（路径不存在、格式不对）

约定：
- 批次写作单文件名格式：`批次写作单-EPxxx-EPxxx.md` 或 `批次写作单-001-005.md`
- 正文文件名格式：`第XXX集.md` 或 `EPxxx.md` 都接受
- 批次写作单的 EP 范围必须可解析；解析不到时报错并退出
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


BATCH_PLAN_FILENAME_RE = re.compile(
    r"^批次写作单-(?:EP)?(\d{1,4})-(?:EP)?(\d{1,4})\.md$"
)
EPISODE_FILENAME_RE = re.compile(r"^(?:第|EP|ep)(\d{1,4})(?:集)?\.md$")


@dataclass(frozen=True)
class BatchPlan:
    path: Path
    start_ep: int
    end_ep: int
    mtime_ns: int


@dataclass(frozen=True)
class EpisodeFile:
    path: Path
    ep: int
    mtime_ns: int


def find_batch_plans(project_dir: Path) -> list[BatchPlan]:
    inner_dir = project_dir / "90-内部工作稿"
    if not inner_dir.exists():
        return []
    plans: list[BatchPlan] = []
    for path in sorted(inner_dir.glob("批次写作单-*.md")):
        match = BATCH_PLAN_FILENAME_RE.match(path.name)
        if not match:
            continue
        start_ep = int(match.group(1))
        end_ep = int(match.group(2))
        plans.append(
            BatchPlan(
                path=path,
                start_ep=start_ep,
                end_ep=end_ep,
                mtime_ns=path.stat().st_mtime_ns,
            )
        )
    return plans


def find_episodes(project_dir: Path) -> list[EpisodeFile]:
    script_dir = project_dir / "02-剧本"
    if not script_dir.exists():
        return []
    episodes: list[EpisodeFile] = []
    for path in sorted(script_dir.glob("*.md")):
        match = EPISODE_FILENAME_RE.match(path.name)
        if not match:
            continue
        ep = int(match.group(1))
        episodes.append(
            EpisodeFile(
                path=path,
                ep=ep,
                mtime_ns=path.stat().st_mtime_ns,
            )
        )
    return episodes


def check_one_batch(plan: BatchPlan, episodes: list[EpisodeFile]) -> list[str]:
    """返回违规列表（空列表 = 该批次合规）。"""
    covered = [ep for ep in episodes if plan.start_ep <= ep.ep <= plan.end_ep]
    violations: list[str] = []
    for ep in covered:
        if ep.mtime_ns < plan.mtime_ns:
            violations.append(
                f"  [BATCH-PLAN-LATE] {plan.path.name} mtime 晚于 {ep.path.name}；"
                f"批次写作单可能是事后回填，不是事前设计"
            )
    if not covered and (plan.end_ep - plan.start_ep + 1) > 0:
        violations.append(
            f"  [BATCH-PLAN-NO-EPISODES] {plan.path.name} 覆盖范围 EP{plan.start_ep:03d}-EP{plan.end_ep:03d}，"
            f"但 02-剧本/ 下未发现对应集"
        )
    return violations


def parse_range(value: str) -> tuple[int, int] | None:
    if not value:
        return None
    match = re.match(r"^(?:EP)?(\d{1,4})-(?:EP)?(\d{1,4})$", value)
    if not match:
        sys.stderr.write(f"[ERROR] --range 格式不对：{value}（应为 EP001-EP005）\n")
        sys.exit(2)
    return int(match.group(1)), int(match.group(2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="批次写作单 mtime 时序检查（防止事后回填）",
    )
    parser.add_argument("project_dir", help="项目根目录路径")
    parser.add_argument(
        "--range",
        default="",
        help="只检查指定批次范围（如 EP001-EP005）；不指定则检查所有批次",
    )
    args = parser.parse_args(argv)

    project_dir = Path(args.project_dir).expanduser().resolve()
    if not project_dir.exists() or not project_dir.is_dir():
        sys.stderr.write(f"[ERROR] 项目目录不存在或不是目录：{project_dir}\n")
        return 2

    plans = find_batch_plans(project_dir)
    if not plans:
        sys.stderr.write(
            f"[INFO] 90-内部工作稿/ 下未发现 `批次写作单-EPxxx-EPxxx.md`；"
            f"如果项目还在策划阶段属正常\n"
        )
        return 0

    range_filter = parse_range(args.range)
    if range_filter:
        start, end = range_filter
        plans = [p for p in plans if p.start_ep == start and p.end_ep == end]
        if not plans:
            sys.stderr.write(
                f"[ERROR] 指定 --range EP{start:03d}-EP{end:03d}，但未找到对应批次写作单\n"
            )
            return 2

    episodes = find_episodes(project_dir)
    has_failure = False
    for plan in plans:
        violations = check_one_batch(plan, episodes)
        header = f"\n=== {plan.path.name} (EP{plan.start_ep:03d}-EP{plan.end_ep:03d}) ==="
        print(header)
        if not violations:
            print(f"  [PASS] mtime 早于本批所有正文集；批次写作单是事前设计")
        else:
            for v in violations:
                print(v)
            has_failure = True

    print()
    if has_failure:
        print(
            "[OVERALL] 至少一批发现批次写作单 mtime 晚于正文；"
            "重新更新批次写作单（含戏剧单位深拆）后再 touch 一次或重写"
        )
        return 1
    print("[OVERALL] 全部批次写作单时序合规")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
