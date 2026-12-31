# 攻击命中与昏迷落地标注

默认用 `scripts/mark_events.py`：先完成四类动作的整理并保存，或者直接对用户指定的、已经整理过的动画补标。

```powershell
python skills/meowa-frame-postprocess/scripts/mark_events.py prepare --ids <动画ID> --out work/postprocess_events_<任务名>
# 实际看完所有图板（必要时看原帧）后填写 review.json，pending 不接受
python skills/meowa-frame-postprocess/scripts/mark_events.py apply --plan work/postprocess_events_<任务名>/plan.json --review work/postprocess_events_<任务名>/review.json
python skills/meowa-frame-postprocess/scripts/mark_events.py verify --plan work/postprocess_events_<任务名>/plan.json
```

plan／review 的 schema 是 `meowa-selected-event-review-v1`，不能和轮廓整理或旧试标混用。review 保留 `plan_id` 和全部待审 ID；每条填 `status=ready`、`frame=<当前播放 P 号，从 1 开始>` 和实际看到的 `reason`，例如：

```json
{"id": "实际 ID", "status": "ready", "frame": 6, "reason": "P5 张嘴前扑，P6 咬合闭嘴，P7 回收"}
```

看不清时填 `needs_review`，没有可见事件可以填 `no_event`，这两种都不写标记；不要用 0 充当缺失。

- 攻击只写 `contact`，昏迷只写 `landing`。准备和写入时都跳过当前正式资产、已有任何标记的动画和不适用的动作；远程攻击（`ranged_attack=true`）不写命中，也不改远程属性。
- 回执里同时记录 P 号、F 号和累计开始时间，标记只能落在已勾选的帧上。
- 只更新 `markers`、`revision` 和 `updated_at`，其他字段和所有媒体哈希必须保持。已有执行回执时不重复 apply，先 verify 并核对剩下的条目。
- 保存后在帧图工具里看一眼读到的标记是否一致。用户的视觉验收和正式确认是另外的步骤。

## 旧流程：额外的视觉事件试标

入口 `scripts/pipeline.py`，只在用户明确要求额外试标（例如挥击、释放）时使用：

- `inventory [--species ...]` 只列动画；`prepare --ids ... --out ...` 只创建工作目录和图板，不改动画；`apply` 才另存候选；`verify` 只读核对。四个命令都可以用 `--library` 或 `--pending`／`--official` 指定库。
- `prepare` 不猜版本，要求具体的动画 ID；输出的 plan.json 和 review.json 已经包含各条身份。review 模板里的 `pending` 必须由看过图的 AI 改成 `ready`、`needs_review`、`no_event` 或 `preserve`，并填理由。待命和受击自动是 `no_event`。每张图板最多 16 帧，长序列分多页，所有页都要看。

```json
{
  "schema": 1,
  "plan_id": "准备结果中的 ID",
  "targets": [{
    "id": "真实动画 ID",
    "status": "needs_review",
    "preprocessing": "run",
    "reason": "F6 蓄势结束后开始前挥，F7 是主要打击姿势；F6／F7 的出手边界需要播放复核",
    "markers": {"swing": 6, "contact": 7}
  }]
}
```

- 这里的 `markers` 填的是**准备序列的 F 号，从 1 开始**，可以只填新增的，也可以带上没变的已有项；和原标记值不同会被拒绝。写进 `asset.json` 时仍是从 0 开始的索引。施法只新增 `release`，昏迷只新增 `landing`，待命和受击不新增；攻击允许 `swing`、`contact`、`release`。
- `preprocessing` 填 `run` 或 `skip`。计划里已经发现整理证据时 `run` 会被拒绝；模板默认 `skip`。只做过其中一步的动画不要填 `run`，先用帧图工具做对应的单步处理、保存后重新 prepare。
- `apply` 先校验全部审阅项、冻结算法和来源，再逐条执行；失败不影响其他包，返回非零并写 `results.json`。重跑会核对同名结果的来源指纹、版本和审阅标记，一致才复用。
- `verify` 检查来源指纹、所有输出包哈希、PNG／来源帧／事件映射和时序；`--url` 只接受本机回环地址。拿不准和无事件的条目会在 report.md 里突出显示。

这不是无人值守的识别器：判断由使用技能的 AI 实际看图完成，不需要额外的付费生成。
