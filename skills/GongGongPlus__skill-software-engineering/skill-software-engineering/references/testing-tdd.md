# TDD 与测试质量

**第一步该做什么**：探测本仓库的测试栈（package.json / gradlew / Makefile / pytest.ini，分清单测命令与全量命令），禁止假设 `npm test`。

## RED-GREEN-REFACTOR

1. **RED**：写一个失败的最小测试。
2. **GREEN**：最小实现让它过（允许丑）。
3. **REFACTOR**：在绿灯保护下重构，测试不变。

垂直切片：一轮"一测试→一实现"，**禁止**先写全部测试再写全部实现（水平切片验证的是想象中的行为）。

## Prove-It 模式（bug 修复标准流程）

bug 报告 → 先写复现测试（必须红）→ 修 → 绿 → 跑全量。red-green 验证法加强版：写测试→跑绿→**revert 修复→跑必须红→还原修复→跑绿**。只有经历过红的回归测试才守得住回归。

## 测试质量判据

- 断状态不断交互（重构不该破坏测试）；DAMP 优先于 DRY（测试宁可重复也要可读）。
- **同义反复测试**永久通过且与代码一致（`expect(add(a,b)).toBe(a+b)`）——期望值必须来自独立真源：已知字面量、手算例子、或规格。
- 测试替身偏好序：真实实现 > fake > stub > mock。mock 只用于慢、非确定、副作用边界（mocking.md：只在边界 mock）。
- 测试金字塔：多单测、少集成、极少 E2E；每个 bug 修复对应一个回归测试。

## 完成验证门函数（verification-before-completion）

1. IDENTIFY：找出能证明完成的命令。
2. RUN：完整跑（不截断、不看缓存结果）。
3. READ：读完全部输出 + 退出码。
4. VERIFY：结论与宣称一致。
5. 然后才允许声明完成。

"测试通过" = 本轮输出 0 失败；"UI 正确" = 浏览器/截图证据；"agent 完成" = 查 VCS diff。linter 过 ≠ 编译过 ≠ 测试过。

## 如何证明测试套件本身可信

① 随机挑 3 个测试，人为注入 bug 看试套件是否变红（抓不出 bug 的测试是装饰）；② 全量套件在干净环境（新 clone）能跑绿；③ flaky 率 <1%，否则先修 flaky 再谈覆盖率。

## TDD Iron Law（全网深挖，来源 superpowers·test-driven-development）

- **Iron Law：没有失败测试就没有生产代码**。写了代码再补测试 → 删除从头再来，不保留、不看、不"改编"。
- 红绿双验证 MANDATORY：验证失败原因是"功能缺失"（非拼写错误）；测试通过说明在测已有行为 → 修测试；输出必须 pristine（无 errors/warnings）。
- 测试名含 "and" 即拆；不 mock（除非不可避免）；"测试难写 = 设计难用"。
- 完成检查 8 项：每个新函数有测试、亲眼看失败、失败原因正确、最小实现、全绿、输出干净、真实代码、边界与错误路径覆盖——任一未勾即"你跳过了 TDD"。

## 增量实现纪律（来源 addyosmani·incremental-implementation）

- **每写 ~100 行代码前必须测试**；切片循环 Implement→Test→Verify→Commit。
- 反模式红旗：>100 行未测；无代码变更却重复跑同一验证命令（重复跑不加信息）。
- 范围纪律：绝不"顺手清理"相邻代码，记录 NOTICED BUT NOT TOUCHING。
