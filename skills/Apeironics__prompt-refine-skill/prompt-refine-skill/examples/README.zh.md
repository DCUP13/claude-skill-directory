# 示例：改写前后

以下是面向指定模型的单次提示词改写；明确开启静默模式后，模型直接完成任务而不展示改写。方括号是待补充输入，不是编造的事实。清楚的提示词可以适用于多个模型，无需强行改变格式。

## 1. Claude：长文档提取

从合同中提取付款风险并引用条款，不强制增加专家身份或思维过程。

**原始请求（保留原语言）**
> Summarize the payment risks in this contract in a table; cite clauses.

**改写结果**
```text
Use only the contract below. Summarize payment risks in a table and cite the supporting clauses. Mark missing information instead of inventing terms.

<contract>
[contract]
</contract>

Which payment clauses create risks, based on this contract?
```

## 2. OpenAI GPT：目标与输出要求

仅分析用户要求的时间复杂度；解释变量、关键假设和可能的改进。

**原始请求（保留原语言）**
> figure out the time complexity of this function and whether it can be improved

**改写结果**
```text
Goal: determine the function's time complexity and whether it can be improved.
Input: [function]
Define the variables used in the complexity bound. State any assumption that changes the result. If an improvement exists, explain its key idea and time complexity.
```

## 3. Qwen：自然中文

保留中文，并将会影响正则的语言、校验范围列为待补充信息。

**原始请求（保留原语言）**
> 写个正则匹配中国大陆手机号

**改写结果**
```text
请编写匹配中国大陆手机号的正则表达式。[填写使用语言及是否需要完整校验现行号段。]
保留这两个待补充项，不擅自扩展成多语言实现。
```

## 4. Phi：保留尚未确定的语义

不擅自假定 Python、忽略大小写或移除标点。

**原始请求（保留原语言）**
> can you help me write a function that checks if a string is a palindrome, with comments

**改写结果**
```text
Write a function that checks whether a string is a palindrome, with comments.
Language: [use the language established in context, otherwise clarify].
Matching rules: [clarify case, punctuation, and whitespace if they affect the intended behavior].
```

## 5. Cohere Command：来源约束

指令在前，材料在后；引用真实存在的段落。

**原始请求（保留原语言）**
> Based only on these release notes, what changed in the auth module? Cite each finding.

**改写结果**
```text
Using only the release notes below, summarize changes to the auth module. Cite the supporting passage for each finding; say when the notes do not establish an answer.

Release notes:
[release notes]
```

## 6. OpenAI GPT / Codex：授权内的本机工作

保留已有授权，先检查项目；没有授权时不部署或发布。

**原始请求（保留原语言）**
> add rate limiting to the API

**改写结果**
```text
Goal: add rate limiting to the API.
Context: inspect existing middleware and project conventions before editing. Clarify the quota and scope if they cannot be established from the project.
Authorization: make the requested in-scope local edits and run non-destructive validation.
Boundaries: preserve unrelated behavior. Do not deploy or publish unless already authorized.
Verification: targeted tests should cover agreed limit behavior. Run the smallest relevant test and lint commands; report results.
```

## 7. Grok：实时证据与工具条件

搜索能力是条件，不预设模型已联网，不写死今天日期。

**原始请求（保留原语言）**
> AI startup growth feels like a bubble. Is this real or hype?

**改写结果**
```text
Assess the evidence for and against a speculative bubble in current AI startup growth. Separate observed facts from interpretation and uncertainty.
Use current sources if search is available; otherwise state the evidence limit. Do not invent a date, metric, or source.
```

## 8. Kimi：有选择地审阅合同

先确定合同中我方的身份，再判断风险。

**原始请求（保留原语言）**
> 帮我看下这份合同哪里有风险

**改写结果**
```text
请根据下方合同找出可能的风险，并指出对应条款。若尚不清楚我方是哪一方，先确认该信息。区分文本明确规定的内容、缺失约定和需要外部核实的问题。

[合同全文]
```

## 9. GLM：编码任务边界

不擅自添加供应商字段、仪表盘功能或开启思考模式。

**原始请求（保留原语言）**
> build a crawler and dashboard for these supplier pages

**改写结果**
```text
Build a crawler and dashboard for the supplied supplier pages. Inspect the project and supplied pages first. Clarify required fields and dashboard behavior if not established in context; do not invent supplier data.

[supplier URLs]

Use available tools within existing authorization. Verify the agreed behavior and report any unresolved requirements.
```

## 10. MiniMax：基于工单的分析

不编造产品类别、客户、责任人或商业影响。

**原始请求（保留原语言）**
> review this huge support export and tell me what we should fix

**改写结果**
```text
Source: [support ticket export]
Task: identify recurring support problems and recommend fixes grounded in the tickets. Cite representative ticket IDs or passages where available.
Distinguish evidence from suggested priorities. Do not invent the product type, customers, issue owners, or commercial impact.
```

## 11. AI21 Jamba：不编造分类政策

分类依据缺失时询问或留占位符，不自创退款政策。

**原始请求（保留原语言）**
> classify these refund messages and put them in a spreadsheet-friendly format

**改写结果**
```text
Instruction: classify the refund messages using [provided policy and labels; clarify if absent].
Data: [refund messages]
Hint: return a spreadsheet-friendly table. Mark cases that the supplied policy or messages cannot resolve.
```

对于原生推理模型，不要求输出私有思维过程。仅在平台支持时，单独配置 **reasoning effort**。
