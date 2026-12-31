# Examples — before / after

These are one-off prompt rewrites for the named target. In explicitly enabled silent mode,
the model performs the task without showing the rewrite. Bracketed inputs remain unresolved
placeholders, not invented facts. The same clear prompt may work across several models.

## 1. Claude — long-document extraction

**Before**
> Summarize the payment risks in this contract in a table; cite clauses.

**After**
```text
Use only the contract below. Summarize payment risks in a table and cite the supporting clauses. Mark missing information instead of inventing terms.

<contract>
[contract]
</contract>

Which payment clauses create risks, based on this contract?
```

## 2. OpenAI GPT — outcome and output contract

**Before**
> figure out the time complexity of this function and whether it can be improved

**After**
```text
Goal: determine the function's time complexity and whether it can be improved.
Input: [function]
Define the variables used in the complexity bound. State any assumption that changes the result. If an improvement exists, explain its key idea and time complexity.
```

## 3. Qwen — natural Chinese

**Before**
> 写个正则匹配中国大陆手机号

**After**
```text
请编写匹配中国大陆手机号的正则表达式。[填写使用语言及是否需要完整校验现行号段。]
保留这两个待补充项，不擅自扩展成多语言实现。
```

## 4. Phi — preserve unspecified semantics

**Before**
> can you help me write a function that checks if a string is a palindrome, with comments

**After**
```text
Write a function that checks whether a string is a palindrome, with comments.
Language: [use the language established in context, otherwise clarify].
Matching rules: [clarify case, punctuation, and whitespace if they affect the intended behavior].
```

## 5. Cohere Command — grounded answer

**Before**
> Based only on these release notes, what changed in the auth module? Cite each finding.

**After**
```text
Using only the release notes below, summarize changes to the auth module. Cite the supporting passage for each finding; say when the notes do not establish an answer.

Release notes:
[release notes]
```

## 6. OpenAI GPT on Codex — authorized local work

**Before**
> add rate limiting to the API

**After**
```text
Goal: add rate limiting to the API.
Context: inspect existing middleware and project conventions before editing. Clarify the quota and scope if they cannot be established from the project.
Authorization: make the requested in-scope local edits and run non-destructive validation.
Boundaries: preserve unrelated behavior. Do not deploy or publish unless already authorized.
Verification: targeted tests should cover agreed limit behavior. Run the smallest relevant test and lint commands; report results.
```

## 7. Grok — current evidence without assumed search

**Before**
> AI startup growth feels like a bubble. Is this real or hype?

**After**
```text
Assess the evidence for and against a speculative bubble in current AI startup growth. Separate observed facts from interpretation and uncertainty.
Use current sources if search is available; otherwise state the evidence limit. Do not invent a date, metric, or source.
```

## 8. Kimi — selective document review

**Before**
> 帮我看下这份合同哪里有风险

**After**
```text
请根据下方合同找出可能的风险，并指出对应条款。若尚不清楚我方是哪一方，先确认该信息。区分文本明确规定的内容、缺失约定和需要外部核实的问题。

[合同全文]
```

## 9. GLM — coding task boundaries

**Before**
> build a crawler and dashboard for these supplier pages

**After**
```text
Build a crawler and dashboard for the supplied supplier pages. Inspect the project and supplied pages first. Clarify required fields and dashboard behavior if not established in context; do not invent supplier data.

[supplier URLs]

Use available tools within existing authorization. Verify the agreed behavior and report any unresolved requirements.
```

## 10. MiniMax — source-grounded support analysis

**Before**
> review this huge support export and tell me what we should fix

**After**
```text
Source: [support ticket export]
Task: identify recurring support problems and recommend fixes grounded in the tickets. Cite representative ticket IDs or passages where available.
Distinguish evidence from suggested priorities. Do not invent the product type, customers, issue owners, or commercial impact.
```

## 11. AI21 Jamba — IDH without invented policy

**Before**
> classify these refund messages and put them in a spreadsheet-friendly format

**After**
```text
Instruction: classify the refund messages using [provided policy and labels; clarify if absent].
Data: [refund messages]
Hint: return a spreadsheet-friendly table. Mark cases that the supplied policy or messages cannot resolve.
```

Native reasoning models do not need a chain-of-thought transcript. Configure **reasoning effort** separately only on a surface that exposes it.
