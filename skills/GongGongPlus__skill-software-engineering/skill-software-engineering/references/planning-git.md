# 计划、规格、Git 与迁移

## 写计划（writing-plans）

**第一步该做什么**：确认规格存在（六要素：目标 / 命令含完整 flag / 项目结构 / 代码风格——一个真实片段胜三段描述 / 测试策略 / 三级边界 Always-Ask first-Never）。没有规格先做 spec-driven 四阶段门禁。

计划模板：每步 = 一个 2–5 分钟动作，五步循环模板：写失败测试 → 跑到红 → 最小实现 → 跑到绿 → commit。
- 任务分档 XS(1 文件) ~ XL(8+ 文件必拆)；标题含 "and" 或验收标准 >3 条即拆。
- 每 2–3 任务设检查点；高风险任务前置。
- 计划禁写 TBD、"适当错误处理"、"类似 Task N"（No Placeholders）。
- 完成后自查三件：规格覆盖 / 占位符扫描 / 跨任务类型签名一致。

模糊需求处理：显式列假设清单请人纠正；"让 dashboard 更快"重述为 LCP<2.5s 等可测判据。

## Git 工作流（git-workflow-and-versioning）

- trunk-based 为主；原子提交（一个提交一个意图）；conventional commit types（feat/fix/refactor/test/chore...）。
- Save-Point 模式：每个验证通过的节点打 checkpoint 提交，允许安全回退。
- 发版：semver + tag + changelog。危险操作（push --force、reset --hard）默认 dry-run 告知影响再执行。
- worktree 隔离并行任务：`git worktree add ../proj-feature -b feature`；先检测是否在 worktree 内，防 submodule 误判。

## 数据库迁移：Expand/Contract（deprecation-and-migration）

每步独立可部署可回滚：
```
1. 加可空新列（Expand）
2. 双写（新旧列同写）
3. 分批 backfill（LIMIT 循环，勿锁表；大索引用 CONCURRENTLY）
4. 切读新列（单独 deploy）
5. 观察一个周期后 drop 旧列（Contract，最后一步）
```
- 每个迁移先写好并测试 down 路径。
- 禁止原地 rename/drop 列；禁止无 down 路径的迁移。
- 弃用旧 API：advisory（告警不改行为）→ compulsory（限期强制），两阶段之间留迁移窗口；Strangler 模式逐端点接管。

## API 设计（api-and-interface-design）

- 契约先行：先写 schema/接口文档再写实现。
- Hyrum 定律意识：所有可被观察的行为终将被依赖——只暴露你愿意永久支持的。
- 统一错误格式（全 API 一种，含 code/message/details）；加法优先于修改（新端点/新字段，不旧字段改名）。
- 分页、幂等键、速率限制在 v1 就设计进去，事后补是破坏性变更。

## 如何证明计划可执行

① 任何一步都能说出"完成的验证命令"；② 无占位符词（grep TBD/适当/类似）；③ 依赖顺序成立（每步的前置步骤已在前文定义）。三问任一答不上，计划未完成。
