# 问题分诊与代码审查协作

**第一步该做什么**：处理 issue 先分类再行动——每个 issue 恰一个类别（bug/enhancement）+ 一个状态角色（needs-triage / needs-info / ready-for-agent / ready-for-human / wontfix），冲突先问维护者。

## 分诊两查（分类前必做）

1. 冗余：按领域概念（非请求措辞）搜已有实现，已实现即 wontfix 并指位置。
2. 先前拒绝：读 `.out-of-scope/*.md` 概念相似即浮现，按概念相似匹配而非关键词。

## 验证声明（三态）

- bug 按报告者步骤复现；PR 检出 diff 并跑相关测试确认。
- 结果三态：已确认（带代码路径）/ 失败 / 信息不足（强 needs-info 信号）；确认过的才写强 agent brief。

## needs-info 评论模板

分"已建立事实"与"仍需你提供"两节；问题必须具体可行动，禁止"请提供更多信息"；已解决的历史疑问记入已建立段。

## Agent brief 六要素

Category / Summary / Current behavior / Desired behavior（含边界与错误）/ Key interfaces（类型与签名，不写文件路径与行号——会过时）/ Acceptance criteria（每条独立可测）/ Out of scope；描述 what 不描述 how。

## wontfix 三种关闭

已实现（指向位置，不写 .out-of-scope）/ 拒绝 bug（礼貌关闭）/ 拒绝 enhancement（写 `.out-of-scope/<concept>.md` 并链接后关闭）；.out-of-scope 按概念一文件，理由须实质（范围/技术约束/战略决策）。

## 发起代码审查

- 强制时机：子代理驱动每任务后、大功能完成、合 main 前；可选：卡住/重构前/修完复杂 bug。
- 派 reviewer 只给精确上下文：`BASE_SHA=$(git rev-parse HEAD~1)`、`HEAD_SHA=$(git rev-parse HEAD)`、DESCRIPTION、PLAN_OR_REQUIREMENTS；绝不传会话历史。
- 输出分级执行：Critical（bug/安全/数据丢失）立即修；Important（架构/缺功能/测试缺口）前进前修；Minor 记下稍后；reviewer 错则带代码/测试证据反驳。
- 评审意见标注三级：Nit（吹毛求疵）/ Optional（可选）/ FYI（仅供参考）；单次变更超 ~100 行或超出评审人 10 分钟可读范围时 MUST 拆分后再评审。

## 回应代码审查

- 六步：完整读反馈不反应 → 用自己话复述需求（或问）→ 对照代码库核实 → 评估对"本代码库"是否成立 → 技术确认或有据反驳 → 逐条实施逐条测试。
- 禁表演式同意："You're absolutely right!" "Great point!" 全部禁止；改为复述需求、问澄清、有据反驳、直接动手。
- 反馈含不明确项：先停下澄清全部不明确项再实施——条目可能相关，部分理解 = 错误实现。
- 外部审查者建议实施前五查：对当前代码库技术正确？破坏现有功能？现有实现的理由？全平台/版本可用？审查者掌握完整上下文？
- YAGNI 检查：reviewer 建议"正经实现"时先 grep 实际用法，未用即问"这端点没人调用，删掉？"
- 实施顺序：先澄清 → 阻塞性（崩溃/安全）→ 简单修（typo/import）→ 复杂修（重构/逻辑）；每条单独测试。
- 回应正确反馈用 "Fixed. 简述改了什么" 或 "Good catch - 具体问题. Fixed in 位置"；禁止感谢语，代码即证明。

## 如何证明分诊与审查有效

① 每个 issue 有单一类别+状态角色且验证声明为三态之一；② 审查意见有分级标签且 Critical 全部关闭后才合 main；③ 对每条反馈有"核实→确认/反驳→实施→测试"记录；④ wontfix 均有实质理由文件。缺任一项 → 流程结论标"待验证"。
