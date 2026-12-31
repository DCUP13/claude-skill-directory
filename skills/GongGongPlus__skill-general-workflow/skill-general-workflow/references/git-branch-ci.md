# Git 分支管理、worktree 与 CI

**第一步该做什么**：判断是否在 linked worktree 中——比较 `GIT_DIR` 与 `GIT_COMMON`（`git rev-parse`），不等且非 submodule（`git rev-parse --show-superproject-working-tree` 无输出）即已在 worktree，跳过创建。

## Worktree 使用

- 目录优先级：用户指令 > 项目已有 `.worktrees`（与 `worktrees/` 并存时 `.worktrees` 赢）> 默认 `.worktrees/`。
- 建前必须 `git check-ignore -q .worktrees` 验证已忽略；未忽略先加 .gitignore 并 commit，否则 worktree 整树会被误提交。
- 创建序列：`git worktree add "$LOCATION/$BRANCH_NAME" -b "$BRANCH_NAME"` → cd → 按清单装依赖（package.json→npm install；Cargo.toml→cargo build；requirements.txt→pip install；pyproject.toml→poetry install；go.mod→go mod download）→ 跑基线测试。
- 基线必须干净：不干净会让后续每个失败含歧义；测试失败即报告并问是否继续。
- 创建被沙箱拒时明说，改为就地工作并原位跑 setup 与基线测试。

## 合并冲突

- 解决顺序：看 merge/rebase 状态与冲突文件 → 为每个冲突找原始来源（读 commit message/PR/issue 理解原意图）→ 逐 hunk 解决。
- 尽可能同时保留双方意图；不可兼得时选与 merge 目标一致者并注明取舍；禁止发明新行为；**永不 `--abort`**。
- 解完跑 typecheck→tests→format 修复 merge 破坏的内容；rebase 则继续重放直至所有 commit 完成。

## 分支收尾

- 先跑全量套件，失败即停并报失败数；绿套件后才给选项（正常分支 3 选项：本地合并回 base / push 建 PR / 保持现状；detached HEAD 2 选项）。
- 合并前必须确认 base 分支（不确定就问"这分支从 <猜测> 分出，对吗？"）。
- 本地合并序列：`MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)` → cd $MAIN_ROOT → `git checkout <base>` → `git pull` → `git merge <feature>` → 跑测试。
- 合并失败即停：保留 worktree 与分支原地调查；合并绿后才清理并 `git branch -d <feature>`。
- 清理仅限 `.worktrees/`/`worktrees/` 下的 worktree（`git worktree remove <path> && git worktree prune`），从 worktree 外执行。
- push 被拒说明远端已前进，不得擅自 force-push；丢弃分支仅当用户显式要求（列出将删内容，要求键入 `discard` 才 `git branch -D`）。

## pre-commit 配置

- 按锁文件定包管理器（package-lock.json→npm、pnpm-lock.yaml→pnpm、yarn.lock→yarn、bun.lockb→bun）；装 devDependencies `husky lint-staged prettier`。
- `npx husky init` 生成 `.husky/` 并给 package.json 加 `prepare:"husky"`；`.husky/pre-commit` 三行：`npx lint-staged`、`npm run typecheck`、`npm run test`（无对应 script 就删该行并告知）。
- `.lintstagedrc`：`{"*": "prettier --ignore-unknown --write"}`；`.prettierrc` 默认 useTabs:false/tabWidth:2/printWidth:80/singleQuote:false/trailingComma:"es5"/semi:true/arrowParens:"always"。
- 验证：`.husky/pre-commit` 存在且可执行、prepare="husky"、`npx lint-staged` 能跑；以一次提交触发钩子做冒烟测试。

## CI 质量门禁（已确认，来源 ci-cd-and-automation）

- 门禁顺序 lint→typecheck→unit→build→integration→e2e(可选)→security audit→bundle size，一门不能跳过；lint 失败修 lint 不 disable 规则，测试失败修代码不跳过测试。
- 只对 main 的 PR 和 push 触发；postgres 服务容器加 `--health-cmd pg_isready --health-interval 10s` 再跑迁移与集成测试。
- 特征标志生命周期：Create→测试启用→Canary(1%→10%→100%)→全量→移除 flag 与死代码；创建时定清理日期。
- 渐进发布：合并→staging 部署→人工验证→生产部署→监控 15 分钟错误窗口→出错回滚；每次部署必须可逆，CI 不得持有生产密钥。
- 环境约定：.env.example/.env.test 提交（无真密钥）、.env 不提交、CI 与生产密钥放 secrets 管理器。
- 流水线超 10 分钟按影响序优化：缓存依赖→拆并行 job→路径过滤→matrix 分片→慢测试移出关键路径→更大 runner。

## 如何证明流程健康而非假象

① 基线测试绿是每一步的前提；② 每次合并后有全量测试证据；③ CI 门禁全绿有日志可查；④ worktree 状态与 .gitignore 一致（`git check-ignore` 通过）。缺任一项 → 流程结论标"待验证"。

## GitHub 批量建仓的令牌 403 绕过（已确认，来源技能仓库发布 2026-09-01）

- **GitHub App 安装令牌不能建仓库**：`gh repo create` / REST create_repository / 带 `GITHUB_TOKEN`/`GH_TOKEN` 的 curl 全部报 `403 Resource not accessible by integration`——App 令牌默认无 repo 创建权限，重试无用。
- 绕过顺序：先 `RequestAuthorization`（GitHub 连接器）拿到用户级令牌 → 用 GitHub MCP `create_repository` 建库 → 再 `git init/add/commit/push main`（作者信息用用户真实 git 身份）。
- 若授权返回"须新开会话重试"，不要在本会话硬试，告知用户新开会话后继续。
- 删除仓库前必须向用户确认删除范围清单（列出将删的仓库名与保留项），禁止凭"直接删"一句话全删。