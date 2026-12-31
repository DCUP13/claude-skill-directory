# 性能优化与可观测性

## 性能优化（performance-optimization）

**第一步该做什么**：建立基线测量（合成 Lighthouse + 真实用户 RUM web-vitals 双轨），没有基线的优化是玄学。

流程：MEASURE → IDENTIFY → FIX → VERIFY → GUARD。
- 复测必须与基线**同命令、同条件、同预算**；一次只改一件事。
- 提升必须超过运行间方差（±5% 内的 3% 不是收益）。
- **中性即回退**：没赢的优化照弃——留下的代码要永久维护。连被回退的尝试也记台账（PR 描述或 PERF.md），防止下季度重试死主意。
- 测试变红的"优化"必回退。

Web 性能目标：LCP <2.5s、INP <200ms、CLS <0.1。

## 可观测性（observability-and-instrumentation）

**第一步该做什么**：先写下 2-4 个 on-call 凌晨会问的问题（"为什么下单变慢了？"），再决定插什么桩。没有问题的插桩是装饰。

- 三支柱分工口诀：指标告"是否有事"、trace 告"在哪"、日志告"为何"。
- 指标：RED（Rate/Errors/Duration，端点与外部依赖）+ USE（Utilization/Saturation/Errors，资源）；直方图看 p95/p99，**不取平均**。
- 日志：结构化 JSON + 稳定事件名 + 关联 ID（request_id/trace_id 贯穿）。
- **标签基数炸弹**：标签只允许小固定集合（route 模板、status_class）；user_id、裸 URL、错误文本做标签 = 爆炸。
- 告警只告症状不告原因；每条告警可行动 + 带 runbook；只设 page / ticket 两级。

## 如何证明性能工作有效

① 优化前后各一次完整基线对比，提升 > 方差且测试全绿；② 已建立守护（性能回归测试或 CI 预算），防止下个迭代悄悄退化；③ on-call 问题能在 10 分钟内用现有面板/日志定位到服务级。缺 ③ = 可观测性欠债，先补再谈性能。
