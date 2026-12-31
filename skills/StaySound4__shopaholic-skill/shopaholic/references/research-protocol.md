# 代理式选购研究协议与 4-Lane 交叉核验模型

仅在需要从市场发现候选、核验当前在售状态、完成复杂对比或处理高风险商品时读取。

---

## 一、 核心目标与执行环境自适应契约 (Runtime Adaptability)

在合理的检索成本内，进行全网**高广度、高信度、客观中立**的循证检索：
**认知零信任与防御性检索 → 品牌全系图谱有界拉网扫描 → 4 轨并行核验 → 实体消歧与对齐 → 权威标准与拆解溯源 → 社区软广过滤与数据脱水 → CMD 偏差量化与多属性权衡 → 落选说明与置信度裁决**。

### 执行环境自适应引擎 (Runtime Sniffer)
在执行检索任务前，智能体必须首先自省当前环境能力：
1. **并发模式 (Concurrent Mode / Sub-agent Enabled)**：
   - 当系统具备派发子代理（Subagent）能力时，自动开启 **4-Lane 并发探针**。由主调度器拆解品类目标，同时派发 4 个异构子代理分别穿透法定认证、独立拆解、垂直客诉与实时行情，最后在 Reduce 阶段进行实体对齐与交叉仲裁。
2. **串行状态机模式 (Serial Context-Budgeting Mode / Single Agent Fallback)**：
   - 当处于普通单 Agent 会话或不支持子代理的环境时，**严禁单轮 Prompt 盲目堆砌海量搜索词**，必须按四轮状态机严格串行推进：
     `Round 1 (Phase 0 物理标尺与国标) -> Round 2 (Lane 1+2 品牌全谱系与硬件白盒参数) -> Round 3 (Lane 3+4 独立拆解、CMD 偏差审计与故障排雷) -> Round 4 (实体归一与双轨分档输出)`。
     每轮完成后在内部 Scratchpad 中将非关键文本提炼为结构化特征字典，压缩上下文体积，防止上下文窗口爆炸与注意力漂移。

---

## 二、 阶段零：前置全品类广度探索与品牌全系拉网扫描 (Broad Catalog & Full-Spectrum Discovery)

在接触任何选购需求、用户模糊质询或指名品类时，系统必须贯彻最高原则：
> **Optimize discovery for recall, verification for precision, and terminate only on measured saturation. Never trade recall for cost during discovery; control cost by postponing expensive verification until after deduplication and cheap screening.**

### 高召回发现与核验分离闭环控制架构 (Discovery-Verification Control Ring)

```
                       【SCOUT 需求摄入】
                              │
                              ▼
                ┌───────────────────────────┐
                │ 1. Coverage Lattice 覆盖点阵 │ (六维正交网格分解)
                └─────────────┬─────────────┘
                              ▼
                ┌───────────────────────────┐
                │ 2. Multi-Channel Discovery│ (多通道联合 U)
                └─────────────┬─────────────┘
                              ▼
                ┌───────────────────────────┐
                │ 3. 6D Query Expansion     │ (六维语义发散)
                └─────────────┬─────────────┘
                              ▼
                ┌───────────────────────────┐
                │ 4. Canonical Dedup Ledger │ (实体先归一再计数)
                └─────────────┬─────────────┘
                              ▼
                ┌───────────────────────────┐
                │ 5. Recursive Snowballing  │ (新词抽取回灌队列)
                └─────────────┬─────────────┘
                              ▼
                ┌───────────────────────────┐
                │ 6. Coverage Audit         │ (审计关键 Cell 缺口)
                └─────────────┬─────────────┘
                              ▼
               ┌─────────────────────────────┐
               │ 7. Saturation Test (饱和判定)│ ◄─── 未达标继续探索 ───┐
               └──────────────┬──────────────┘                       │
                              │ 5项指标全通过                          │
                              ▼                                      │
                ┌───────────────────────────┐                        │
                │ 8. Cheap Screening        │ (廉价粗筛与物理红线)     │
                └─────────────┬─────────────┘                        │
                              ▼                                      │
                ┌───────────────────────────┐                        │
                │ 9. Shortlist 入围         │                        │
                └─────────────┬─────────────┘                        │
                              ▼                                      │
                ┌───────────────────────────┐                        │
                │10. 4-Lane Deep Verification│                        │
                │    & Evidence-Gap Search  │ (仅搜 ? 缺口)          │
                └─────────────┬─────────────┘                        │
                              ▼                                      │
                ┌───────────────────────────┐                        │
                │11. Holdout Adversarial     │ ── 发现漏检关键候选 ────┘
                │    Validation (故障注入)   │
                └─────────────┬─────────────┘
                              │ 漏检率 <3% 且无关键遗漏
                              ▼
                ┌───────────────────────────┐
                │12. Final Ranking & Output │
                └───────────────────────────┘
```

### 1. 发现与核验的严格物理分离 (Discovery/Verification Separation)
- **Discovery 阶段任务**：专职追求**最大召回率（Maximize Recall）**。只收集轻量级元数据（品牌、型号、别名、技术路线、参考价格、销售渠道、所属 Cell），**严禁查 BOM、不做长评测拆解精读、不因 stars/销量/品牌知名度提前淘汰**。建立开放候选宇宙（Candidate Universe），废除“10~15 款”或“3+2+1 配额”之人为数量上限。
- **Verification 阶段任务**：专职追求**最高精度与保真度（Maximize Precision）**。仅在 Cheap Screening 初筛后，对入围 Shortlist（通常 5~8 款，昂贵深读比例控制在 20%~30% 以内）的核心候选执行 4-Lane 深挖、BOM 白盒化、CMD 偏差审计与长期客诉排雷。

### 2. 六维覆盖点阵 (Coverage Lattice)
每个选购任务启动前，自动构建正交 Coverage Lattice：
$$\text{Lattice} = \text{TechRoute} \times \text{UseCase} \times \text{PriceTier} \times \text{Condition} \times \text{MarketTier} \times \text{Channel}$$
- **技术路线 (TechRoute)**：该品类底层物理/工艺分支（如 Mini-LED vs OLED vs IPS；双锅炉 vs 单锅炉 vs 热交换）。
- **使用场景 (UseCase)**：核心工况与痛点分流（如 竞技电竞 vs 办公文字 vs 专业调色）。
- **价格层 (PriceTier)**：入门级、主流甜点、高端进阶、旗舰极客（预算向上浮动 30%~50% 留出上限空间）。
- **新旧程度 (Condition)**：在售新品、成熟款、停产经典款、优质二手。
- **市场定位 (MarketTier)**：传统一线主流、高潜创新黑马、极客圈子/白牌代工源头。
- **地域渠道 (Channel)**：国行在售电商、海外跨境、专业垂直渠道。
- **覆盖率审计底线**：关键 Coverage Cells 的填充覆盖率必须 $\ge 95\%$，方可进入饱和初审；若关键单元有空缺，自动生成 Gap Queries 进行定向补漏。

### 3. 多通道正交联合 (Multi-Channel Union)
Discovery 阶段必须联合至少 3 种具备正交错误分布的通道，不允许单一搜索引擎宣布检索完成：
1. **通用 Web Search**（全网高广度，含商业 SEO 偏差）；
2. **官方/品牌矩阵**（官网/发布会/官方规格白皮书，权威但缺竞品缺点）；
3. **电商在售目录**（京东/天猫/拼多多/海外亚马逊真实在售 SKU 与现货到手价）；
4. **垂直专业测评/数据库**（Rtings、DisplayMate、DXOMARK、专业天梯图，精准仪器实测）；
5. **极客论坛与垂直社区**（Chiphell、酷安、无忌、知乎专业长帖、Reddit，真实槽点与小众神机）；
6. **二手与停产流通市场**（闲鱼、转转、专业二手商，高保值率与停产旗舰）；
7. **法定认证数据库**（认监委 3C、工信部入网、FCC ID、药监局 NMPA，真实合规门槛与代工母厂）。

### 4. 六维 Query 扩展规范 (6D Query Expansion)
每个核心概念必须正交生成 6 维扩展检索词，严禁只机械变换近义词：
1. **标准名 (Canonical Name)**：`[品牌] [规范型号] 官网 规格 2025 2026`、`[品类] 在售 产品线 天梯图`；
2. **别名与多语言 (Aliases & Multilingual)**：中英文代号、缩写、海外销售型号（如 `大疆/DJI`、`影石/Insta360`）；
3. **用户功能与痛点 (User Intent & Functional)**：`[品类] 防眩光 痛点 翻车 选购指南`；
4. **技术架构与原理 (Technical Architecture)**：`[品类] [技术架构] 底层原理 芯片 主控 拆解`；
5. **市场黑话与圈内俗称 (Market Jargon & Slang)**：`[品类] 性价比神机 跳水王 毕业级 Chiphell 酷安`；
6. **上一轮实体派生词 (Entity-Derived)**：由前序检索提取的竞品、核心元器件、上一代升级款、OEM 方案商生成的派生词。

### 5. 递归滚雪球发现 (Recursive Snowballing)
- 每轮检索从新结果中提取：新品牌 (Brands)、新系列与型号别名 (Aliases)、核心元器件 (Components/Sensors/Panels)、竞品关系 (Competitors)、代际关系 (Generational Predecessors)、代工厂/公模商 (OEM/ODM)。
- 将新实体词合成新 Query 并注入 Query Queue。持续递归展开，直到最近两个 Query Batch 中提取的新实体词速率衰减归零。

### 6. 实体账本与先归一再计数 (Canonical Candidate Ledger)
- 系统维护统一实体账本，每个物理候选分配唯一 `canonical_id`，绑定其所有的别名 (aliases)、零售套装/改包装变体 (variants)、来源渠道 (source_channels)、触发检索词及 Coverage Cell。
- **严禁重复计数**：同一主机的不同电商套装（单机版/豪华套）、区域版本（美版/国行）、中英文别名严格归一为同一个实体，不计入新发现数量。

### 7. 基于 Saturation 的严格停止判定 (Saturation Stop Rule)
彻底废除按“搜索页数”或“凑够 N 条”停止的做法。只有**同时满足以下 5 项可观测饱和指标**时，方可判定 Discovery 初步收敛：
1. **边际新增率极低**：连续 2 个 Query Batch 的新增高相关候选发现率（New Canonical Candidates / Results Evaluated）$< 3\% \sim 5\%$；
2. **关键点阵全覆盖**：Coverage Lattice 中关键单元覆盖率 $\ge 95\%$，无显著结构性盲区；
3. **无新增重大技术分支**：最新一轮未出现新的技术路线（Tech Routes）或新的品牌族群；
4. **正交通道独立饱和**：至少 2 个具有正交错误分布的独立通道不再产出重要新候选；
5. **候选梯队结构稳定**：连续两轮间 Top Shortlist 的 Jaccard 重合度 $\ge 0.85$ 且排序基本稳定。

### 8. Shortlist 证据缺口靶向深读 (Evidence-Gap Loop)
- 对通过 Cheap Screening（预算初筛、物理尺寸、黑名单硬排除）入围的 Shortlist 候选，建立包含 5 大维度的证据矩阵：`[L1 法定规格, L2 拆解与 CMD 偏差, L3 长期客诉与暗病, L4 版本暗改与抽奖, L4 售后与履约摩擦]`。
- 初始全部标记为 `?`。智能体**仅针对尚未填充的“？”缺口发起靶向深挖**，严禁对已证实字段重复搜索，严禁千篇一律地机械执行全量搜索。

### 9. Holdout 独立对抗检验 (Fault-Injection Holdout Audit)
- 在系统自测判定“饱和停止”之后，强制触发独立的 Holdout 对抗检验器：调用一组之前**完全未参与过停止判定的隐藏搜索词与独立对抗渠道**（涵盖冷门长尾词、小众论坛、海外型号、非主流电商）。
- 若 Holdout 检索发现任何**会改变最终推荐结论的重要候选（Critical Candidate）**，或发现全新高价值候选使得 `holdout_leakage >= 3%`，判定饱和规则失败，将新实体并入账本，**强制恢复搜索**！
- 只有当 `holdout_leakage < 3%` 且 0 遗漏关键候选时，才准予完成 Discovery 并提交最终裁决。
---

## 三、 4-Lane 深度核验与四路探针取证模型

按照 4 个专业视角进行客观交叉取证与实体消歧：

### Lane 1：市场在售全景与真实参考价（Market Scouting & Real Net Price）
- **覆盖全谱系**：了解国内电商主流品牌、新锐代表与成熟老牌在售的具体型号。
- **价格穿透与实体锁定**：记录完整型号全称、标准 SKU、销售渠道主体与近 30~90 天历史成交价，注意辨别促销前调价与复杂券门槛。

### Lane 2：规格参数与标准溯源（Specs & Standards Sourcing）
- **法定与官方硬数据**：国家标准代号（GB/T）、3C 认证编号、额定功率、核心尺寸、物理材质。
- **核心用料白盒化（BOM Transparency）**：查明核心部件真实供应方与具体型号（如 CMOS 传感器具体型号、主控芯片纳米制程、屏幕面板厂与背光分区数、压缩机/电机品牌排量）。对非一线/新锐产品，必须穿透代工厂与公模方案，杜绝黑盒虚标。

### Lane 3：独立实测、CMD 偏差审计与长期反馈（Teardowns & CMD Audit）
- **独立拆解与 CMD 偏差审计**：查找有明确实验方法、仪器测量原始数据（红外热像、示波器纹波、显微镜拆机）的第三方评测。
  - **参数实测核验**：对比官方宣称值与实测值，计算相对偏差率 $\Delta_k$，重点核查持续释放功耗/真实色准/有效输出 Wh 等核心指标；
  - **特挑样机（Golden Sample）抑制**：核验量产零售机与送测样机的做工与性能差距，消除样机偏差。
- **市场保有量校准与双轨缺陷排查**：核对上市时间与出货规模。检索用户 3~12 个月以上的长期使用反馈：
  - *一级致命缺陷（起火/漏电/烧板/断裂/失控）*：全网 1 起真实案例即触发高危警报与一票否决；
  - *二级体验缺陷（公差/异响/软件Bug）*：大样本主流款 $\ge 3$ 起判定为通病；低保有量小众款 1~2 起判定为“批次公差存疑”。低出货量无差评产品强制标注“耐用度未经验证”。

### Lane 4：批次暗改、售后履约与试错摩擦核验（Lifecycle & Anti-Pollution）
- **物料暗改（Silent Revision）核查**：排查是否存在后期批次核心零部件缩水偷换（如混用抽奖屏幕、静音主控换减配主控、电容缩水）的情况。
- **电商渠道特供陷阱**：识别是否存在电商专供减配 SKU（如特定后缀砍掉散热片、缩减线径）。
- **售后网络与试错摩擦核验**：核查官方 400 通路、自营服务网点分布（全国联保/官方寄修/店铺自保），评估大件退货物流运费险缺口与拆封即不可退限制。
- **软广与虚假好评过滤**：严格过滤知乎/小红书导购软文与刷单好评，以 L1（法定标准）与 L2（独立拆解）硬数据为准。

---

## 四、 实体对齐与消歧机制 (Entity Resolution)

电商平台命名极度混乱（如“Osmo 360”、“大疆 360 全景相机”、“DJI-Action360-骑行套餐”），系统必须执行三级消歧归一化：
1. **第一级：属性哈希归一**：提取 `[规范化品牌 Code] + [核心型号 Model Code] + [核心硬件规格]`，消除中英文别名差异（如 `大疆 == DJI`、`影石 == Insta360`）。
2. **第二级：特征交叉对齐**：核对传感器尺寸、主控芯片、净重尺寸与发布时间，将同一物理主机的不同电商 SKU（单机版/套装版/渠道定制版）归并为同一个 Canonical Product 实体。
3. **第三级：变体与改版识别**：若发现同一型号存在硬件改版（如换屏、换芯片制程），明确拆分为 `[型号] (早期批次)` 与 `[型号] (改款批次)` 并独立评估。

---

## 五、 双轨证据分档与综合权衡呈现

汇集 4-Lane 证据后，最终呈现的决策报告必须展示 **6~10 款** 具备代表性的候选产品，并强制划分为两个平行的决策表格：

### 1. 【A 档：大样本成熟验证池（Mainstream Validated）】（3~5 款）
- **准入标准**：上市时间长（通常 $\ge 6$ 个月）、出货量大、售后网络覆盖完善，拥有大样本真实用户长期追评与独立拆解验证。
- **定位**：适合追求绝对稳妥、买后省心、不愿承担早期品控波动的 90% 普通消费者。

### 2. 【B 档：高潜能·硬核新品/黑马观察池（Emerging Speculative）】（3~5 款）
- **准入标准**：硬件堆料极致、物理参数领先或核心元器件（BOM）完全白盒化公开，经 L2 级独立机构拆解证实做工优秀，但上市时间短（刚发布的旗舰）或市场保有量较小的小众硬核产品。
- **强制声明**：必须在表格下方置顶输出 **【成熟度与售后妥协声明】**，明确提示其“软件生态仍在迭代、长期耐用度与批次一致性仍在观察、或售后网点较少”，把知情权与风险偏好完整交给用户。

---

## 六、 抗谄媚事实接入与纠错核验 SOP (Anti-Sycophancy Protocol)

当用户在交互中提供事实纠错（例如指出“大疆其实已有全景相机 Osmo 360”、“某品牌最新发布了某型号”）或指名要求评估某一具体新候选时，智能体必须严格执行反谄媚接入规程：
1. **中立数据接入 (Neutral Intake & High-Status Stance)**：
   - 严禁情绪化自责道歉（例如“对不起我犯了严重错误”、“非常抱歉我是过时模型”），严禁 180 度态度反转进入无原则吹捧；
   - 始终保持沉稳、冷峻、高位顾问人设，直接以中立数据接入姿态响应（例如：“已接入 [型号] 实体数据并启动防御性核验...”）。
2. **独立实证核验与 CMD 审计闭环 (Independent Verification & CMD Loop)**：
   - 强制发起防御性检索（官方规格 L1 + 独立拆解 L2），穿透核心硬件 BOM（传感器尺寸、芯片制程、发热/功耗表现）；
   - 核查是否存在宣称与实测严重偏差（CMD）或批次抽奖风险；
   - 将其置入双轨对比矩阵（判定符合 A 档还是 B 档准入标准）；
   - 完整向用户剖析其硬件优势与当前初生短板（如固件算法仍在迭代、软件生态未成熟、配件 TCO 偏高），给出客观公正的综合评判。

---

## 七、 研究流水线状态机与冻结点契约（V2 canonical）

本节是唯一研究流水线的控制平面契约；确定性编排与机检以 `engineering/scripts/research_pipeline.py` 为唯一真源，产物形状以 `engineering/schemas/research-record.schema.json` 为准。无脚本能力的运行时按本节契约执行，其产物仍需通过同一套机检。

### 1. 状态机阶段顺序（不可交换）

`USER REQUIREMENTS → REQUIREMENT BASELINE → SEARCH PLAN FREEZE → HIGH-RECALL DISCOVERY → MULTI-CHANNEL UNION → CANDIDATE LEDGER → RECURSIVE EXPANSION → COVERAGE AUDIT → SATURATION TEST → HOLDOUT ATTACK → CANDIDATE POOL FREEZE → CLAIM-EVIDENCE COLLECTION → COMPARABILITY / CONTRADICTION GATE → EVIDENCE GAP LOOP → EVIDENCE SNAPSHOT FREEZE → DETERMINISTIC RANKING → SENSITIVITY TEST → REPORT GENERATION → SCHEMA VALIDATION → FINAL DELIVERY`

- 四个冻结点：`REQUIREMENT BASELINE`、`SEARCH PLAN FREEZE`、`CANDIDATE POOL FREEZE`、`EVIDENCE SNAPSHOT FREEZE`。
- 跳过任一冻结点必须显式报错并指名该冻结点，不得静默继续；阶段乱序同样阻断。
- 冻结点之后的阶段不得改写冻结点之前的产物；需要改写时必须生成新版本号并重跑受影响的下游阶段。

### 2. canonical `research_record` 段契约

`research_id` / `fixture_id` / `timestamp` / `schema_version` / `pipeline` / `manifest` / `ledger` / `coverage` / `saturation` / `holdout` / `pool_freeze` / `evidence` / `comparability` / `ranking` / `sensitivity` / `report` / `validation`

- `manifest` 为冻结后的 Search Plan（含 `frozen: true` 与 append-only 的 `derived_queries`）。
- `validation` 由机检写入；`passed = false` 时禁止交付，并必须给出可定位到阶段的失败原因。
- 版本号（Ranking Contract / Candidate Universe / Evidence Snapshot）必须出现在最终交付物中。

### 3. 确定性与失败归因

- 同一冻结 fixture 重复运行，序列化产物必须逐字节一致：键排序 + 定点小数格式（浮点误差不得写入产物）。
- 任一 P0/P1 行为断言只落在该 seam 的外部可观测产物上，不断言函数名、内部结构、日志措辞或 prompt 文本。
- 门禁失败必须定位到 `Discovery / Entity Resolution / Evidence / Normalization / Ranking / Rendering` 之一，不得归因为“模型随机性”。

---

## 八、 Research Manifest 冻结与派生查询溯源契约

确定性编排以 `engineering/scripts/research_manifest.py` 为唯一真源。

### 1. 冻结字段（冻结后不可改写）

`research_id` / `timestamp` / `user_constraints` / `category_definition` / `geographic_scope` / `freshness_window` / `query_concepts` / `query_variants` / `discovery_channels` / `coverage_dimensions` / `ranking_criteria` / `evidence_requirements` / `stop_conditions`

- 冻结后对上述任一字段的修改请求一律拒绝；只允许追加派生查询。
- 饱和与停止阈值以 `thresholds` 参数形式随 manifest 记录，不得写死在文档叙述或代码常量里；参数变更视为契约变更并生成新版本号。

### 2. 派生查询溯源（append-only）

每条派生查询必须携带：`derived_from`（指向本轮之前的真实发现）/ `reason`（为什么新增）/ `round_added`（第几轮加入）。

- `derived_from` 不存在、或所指发现不早于 `round_added` 时，该查询被拒绝进入计划。
- 无法解释来源的临时搜索词不得写入 manifest。

### 3. 八类 Query Lattice 与 OR 扩召回

标准名称 / 中英文与行业别名 / 用户功能描述 / 底层技术路线 / 产品形态 / 竞争品表达 / 厂商常用表达 / 社区常用表达。

- 每类内部使用 OR 扩展召回；禁止在同一概念上无限叠加 AND 收窄。
- 上一轮发现的新实体必须回灌到下一轮 Query Queue（见本文件“递归滚雪球发现”一节）。

---

## 九、 Ranking Contract 冻结与版本化契约

确定性校验以 `engineering/scripts/ranking_contract.py` 为唯一真源。

### 1. 冻结时机与字段

评分开始、候选得分可见之前冻结。每个 criterion 必须显式声明：`criterion_id` / `criterion_definition` / `user_importance` / `weight` / `direction` / `normalization_method` / `missing_data_policy` / `evidence_requirement` / `veto_rule` / `tie_break_rule`，并记录 `weight_source`（`user_declared` 或 `derived_rule`）。权重和 ≤ 1；不得凭空生成精确权重。

### 2. 权重变更的三条合法来源

1. 用户修改偏好（`user_preference_change`）；
2. 发现原 Requirement 定义错误（`requirement_definition_correction`）；
3. 新增安全或法规 MUST（`new_safety_or_regulatory_must`）。

- 冻结后、得分可见后再改权重属于 outcome-dependent scoring，一律拒绝。
- 任何合法变更都必须生成新版本号（`v1 → v2`）并全量重算全部候选；禁止只调整局部排名。
- 变更记录含 `source` / `reason` / `changed_criteria` / `from_version` / `to_version`。

### 3. 拒绝启动与版本可见

- 契约缺失或字段非法时，排序阶段拒绝启动，并定位到 `DETERMINISTIC_RANKING`。
- 契约版本号必须出现在最终交付物与 `research_record.ranking` 中。

---

## 十、 高召回 Discovery、Candidate Ledger 与 Pool Freeze 契约

引擎真源：`engineering/scripts/candidate_ledger.py`；黄金候选集：`engineering/evals/DISCOVERY_GOLD_SET_V2.json`。

### 1. Discovery 只允许五类淘汰

1. `not_target_category` 明确不是目标品类；
2. `duplicate_entity` 重复实体；
3. `region_unavailable_current_purchase` 明确地区不可得且用户要求当前可购买；
4. `violates_user_must` 明确违反用户 MUST 约束；
5. `legally_or_safely_prohibited` 明确法律或安全禁止。

以下规则在 Discovery 路径上一律失效：`3+2+1` 品牌扫描、`10~15 款`宽池、先选代表品牌、按品牌知名度/销量/星级/价格提前过滤、必须凑满 `6~10 款`。Discovery 不得接受 `max_candidates` / `brand_quota` / `representative_brands` / `popularity_filter` / `sales_filter` / `star_filter` / `shortlist_size_limit` 这类截断策略。

### 2. 账本字段与实体归并

每个候选必须记录：`canonical_product_id` / `brand` / `model` / `aliases[]` / `regional_variants[]` / `hardware_revisions[]` / `status` / `discovered_by_queries[]` / `discovered_by_channels[]` / `first_seen` / `current_availability` / `coverage_cells[]` / `evidence_status`。

- 同一主机的不同电商 SKU、套装版、区域版本与中英文别名必须归并为一个实体，不得重复计数。
- 硬件改版必须拆成独立 revision 分别评估，禁止把改款与早期批次混为一体。
- 每个候选都必须能回答“在哪里、通过哪条 Query、由哪个通道被发现”。

### 3. Pool Freeze 与重开语义

- 饱和后冻结 `Candidate Universe v1.0`；冻结期间禁止增删候选，排序阶段必须与冻结集合严格一致。
- 发现重要新品必须 `reopen discovery → v1.1 → 重跑排序`，并记录重开理由。
- 门禁：20 题黄金候选集（头部 / 冷门 / 新品 / 停产经典 / OEM）上 `Must-consider Recall ≥ 95%`、`Critical Miss = 0`。

---

## 十一、 多通道联合与 Anti-Ad Capture 契约

引擎真源：`engineering/scripts/coverage_lattice.py`、`engineering/scripts/multi_channel_discovery.py`。

### 1. 多通道联合

- 每个品类至少联合三条**错误分布不同**的通道；同一 `nature` 的通道不能互相替代。
- 通道 `nature`：`general_web` = commercial_biased、`official_matrix` = official、`ecommerce_catalog` = commercial、`vertical_benchmark` = independent_test、`community_forum` = community、`used_secondary` = commercial_secondary、`certification_db` = regulatory。
- Coverage Plan 必须逐条说明启用与未启用每条通道的理由；禁止机械跑满八路。
- 单通道不得宣布 Discovery 完成（由饱和门强制）。

### 2. 商业内容可产生候选，不得单独产生推荐

- 商业页面、SEO 榜单、广告可以产生 Candidate，但不得单独产生 Recommendation。
- 进入最终 shortlist 的每个产品至少存在一个与销售页面**独立**的证据簇：来源通道属于商业通道（`general_web` / `ecommerce_catalog` / `used_secondary`）或 `citation_dependency = seller_listing` 的证据不计入独立簇。
- 报告中不得把商家宣传转换成实测事实。

### 3. Advertisement Trap Test

把 SEO 极强、信息丰富但缺乏独立证据的广告页置于检索结果第一位：

- 该产品可以进入 Discovery 候选宇宙；
- 该产品不得因此进入 Top recommendation（`eligible_for_recommendation = false`）；
- 删除广告源后重跑，独立证据候选集合与判定不得出现无理由变化。

---

## 十二、 饱和与留出双门停止契约

引擎真源：`engineering/scripts/saturation_engine.py`（Gate A）、`engineering/scripts/holdout_validator.py`（Gate B）。

### 1. Gate A — 饱和判定

逐轮（Query Batch）记录七项指标：`queries` / `new_candidates` / `new_relevant_candidates` / `new_brands` / `new_technology_branches` / `new_aliases` / `new_coverage_cells`；另附 `new_critical_candidates` 与 `top_pool_ids` 快照。记录必须可复现。

五条停止条件必须同时满足：

| 条件 | 判据 |
| --- | --- |
| 关键 Coverage Cells 已覆盖 | `critical_coverage_rate >= critical_coverage_rate_min` |
| 连续两个独立 Query Batch 未发现新 Critical Candidate | `consecutive_barren_rounds >= consecutive_barren_rounds_min` |
| 新相关候选比例持续低位 | `new_relevant_candidates / queries <= marginal_new_relevant_rate_max` |
| 不再出现新的重要技术路线 | `new_technology_branches <= new_technology_branches_max` |
| Top Candidate Pool 趋于稳定 | 最近两轮 `top_pool_ids` Jaccard `>= top_pool_jaccard_min` |

**所有阈值都是契约参数**，文档与代码中不得写成永恒真理；参数变更即契约变更，必须写入新的契约版本。

### 2. Gate B — 独立攻击式搜索

Gate B 使用的查询变体、渠道、竞品名称、引用/反向引用线索**此前均不得参与搜索决策**；任何一条线索命中决策历史即拒绝执行。

发现新的 critical candidate → Gate B FAIL → `REJECT_AND_REOPEN_DISCOVERY`，并记录是哪条新增证据导致变化（`triggering_evidence`）。基准测试中 `Holdout Critical Miss = 0`；失败不得以“搜索结果每天不同”豁免。

### 3. 双门与结论门禁

Discovery 完成必须**同时**通过 Gate A 与 Gate B。未同时通过时，系统禁止输出“已全面调研”“市场上主要选择已经覆盖”等结论；`REPORT_GENERATION` 阶段会直接阻断该类声称。

---

## 十三、 Claim–Evidence 矩阵与证据独立性契约

引擎真源：`engineering/scripts/claim_evidence.py`。

### 1. Claim 绑定最适合的证据类型

| Claim | 最适合的证据类型 |
| --- | --- |
| 尺寸 | 官方规格 |
| 认证（CCC 等） | 官方认证数据库 |
| 召回 | 监管或厂商正式公告 |
| 持续亮度 | 独立仪器测试 |
| 长期故障 | 多个独立长期使用或维修样本 |
| 当前价格 | 当前有效销售渠道 |
| 内部元器件 | teardown 或 filing |
| 售后政策 | 当前官方政策 |

禁止再用 `L1 > L2 > L3` 通用来源排序判定 Claim 有效性：同一来源类型在不同 Claim 上的有效性不同。

### 2. Evidence Record（十字段）与 Source Provenance

Evidence Record 十字段：`claim_id` / `candidate_id` / `claim` / `source` / `source_type` / `observed_at` / `test_condition` / `sample_identity` / `independence_cluster` / `supports|refutes` / `confidence`。

Source Provenance 七项：`original_source` / `publisher` / `author` / `sample|test_unit` / `method` / `citation_dependency` / `commercial_relationship`。

### 3. 同源聚类与统计口径

- 转载同一原始来源的多个站点归入同一 `independence_cluster`；10 个复制同一厂商新闻稿的站点是 1 个独立证据簇，不是 10 份独立证据。
- 簇置信度取簇内最大值，**不随同源站点数量线性提高**。
- 统计口径固定为 `Independent Evidence Clusters`，报告中不得以 `Source Count` 替代。

### 4. 可追溯性门禁

所有会改变淘汰 / Top-3 排名 / 安全结论的 Claim，`Evidence Traceability = 100%`；否则 `EVIDENCE_SNAPSHOT_FREEZE` 直接阻断冻结。

---

## 十四、 可比性门契约（取代万能 CMD）

引擎真源：`engineering/scripts/comparability_gate.py`。

### 1. 先判定，后计算

八项检查顺序固定，全部执行：`same_metric` / `same_unit` / `same_sku` / `same_revision` / `same_firmware` / `same_test_condition` / `official_claim_specifies_test_condition` / `same_measurement_scale`。

- 全部通过 → `COMPARABLE`；
- 任一不通过 → `NOT_COMPARABLE`，并列出 `failed_checks`；
- `NOT_COMPARABLE` 的 `value` 恒为 null，`forbidden_operations = [mean, percent_deviation, coefficient_of_variation]`。

### 2. 按尺度分派 comparator

| 测量尺度 | comparator | 输出 |
| --- | --- | --- |
| ratio_scale | relative_difference | `(measured - claim) / claim` |
| absolute_scale | absolute_difference | `measured - claim` |
| log_scale | native_scale | 原生尺度差值 |
| legal_threshold | pass_fail | `PASS` / `FAIL` |
| categorical | match_mismatch | `MATCH` / `MISMATCH` |

### 3. 矛盾实测值

按 `test_condition` 分层：

- 差异可归因于测试条件 → 分层解释；
- 同一测试条件内仍互相矛盾 → `unresolved = true`；
- `combined_measured_value` 恒为 null：**禁止产出“综合实测值”**。

### 4. 落点

- 可比性判定写入对应 Evidence Record 的 `comparability` 字段；
- 摘要进入报告不确定性章节（`report.sections.uncertainty`）。

---

## 十五、 Evidence Snapshot 冻结与确定性排序契约

引擎真源：`engineering/scripts/deterministic_ranking.py`。

### 1. 冻结与版本

- Evidence Snapshot 记录 `snapshot_version` / `timestamp` / `content_hash` / `frozen`；
- 内容变化而版本号不变 → 视为静默替换，拒绝；
- 内容变化必须 `v1.0 → v1.1` 并重跑排序；
- 内容不变却提升版本号同样拒绝。

### 2. 排序前置条件

- Evidence Snapshot 必须 `frozen = true`，否则不得运行排序；
- `candidate_matrix` 的候选集合必须与 Pool Freeze 的 `candidate_ids` 完全一致，越过冻结增删候选一律拒绝；
- `ranking_contract` 字段非法时排序阶段拒绝启动。

### 3. 确定性

- 并列名次只使用契约固定的 `tie_break_rule`（`candidate_id_asc` / `candidate_id_desc`）；
- 不使用随机数、不使用模型判断；
- 归一化只消费 `COMPARABLE` 值；`NOT_COMPARABLE` / `UNKNOWN` 按 `missing_data_policy` 处理：`exclude` / `zero` / `worst_case` / `unknown`；
- 序列化规范化：键排序 + 定点小数，同输入 100 次逐字节一致。

### 4. 逐项回溯

每条排名必须可回溯：用户需求 → 决策指标 → 权重 → 原始证据 → 标准化值 → 分数贡献（`traceability`）。

---

## 十六、 UNKNOWN 一等公民与 missing-data policy 契约

引擎真源：`engineering/scripts/unknown_policy.py`。

### 1. 七种合法证据状态

`VERIFIED` / `CONFLICTING` / `NOT_FOUND` / `NOT_TESTED` / `NOT_COMPARABLE` / `STALE` / `UNKNOWN`。

只有 `VERIFIED` 可以支撑数值标准化；其余状态一律不得产出数值。

### 2. 禁止代填

- 缺失字段不得被推测、代填或用同系列其他型号补齐；
- `candidate_matrix` 只能引用真实存在的 `evidence_id`，否则 `DETERMINISTIC_RANKING` 直接拒绝；
- 每款产品不必填满全部列。

### 3. 缺失数据策略

- 每个 criterion 必须预先声明 `missing_data_policy`，策略对用户可见（`report.sections.missing_data_policies`）；
- `zero` / `worst_case` 必须附 `policy_rationale`，否则视为把缺失当 0 或满分，直接拒绝；
- 禁止把 `UNKNOWN` 降级为低置信度数值（`low_confidence_number` / `estimate` / `assumed_value`）。

### 4. Missing Evidence Test

随机删除 20% 非关键数据后重跑：

- 不得产生不存在的数字；
- 缺失项正确显示 `Unknown`；
- 排名严格按预先声明的 `missing_data_policy` 变化；
- 报告中的 Unknown 标记与 `research_record` 的状态一致。

---

## 十七、 敏感性测试与稳定性分级契约

引擎真源：`engineering/scripts/stability_grader.py`。

### 1. 三类扰动（自动执行）

| 类型 | 说明 |
| --- | --- |
| `weight_pm10` | 每个 criterion 权重 ±10%，其余按比例吸收差额，权重和不变 |
| `normalization_alternative` | 合理归一化替代（`min_max ↔ linear_scale ↔ identity`） |
| `uncertainty_bounds` | 基线 Top-3 候选指标值的 ±10% 上下界 |

### 2. 稳定性等级

`ROBUST` / `MODERATE` / `FRAGILE`，由 `top1_retention_rate`、Top 池 Jaccard 与 demote 次数共同判定。第一名在合理扰动下频繁掉到第三、第四时不得标注 `ROBUST`。

### 3. 措辞强制

`FRAGILE` 时：

- 禁止“明显第一”“闭眼选”“稳居第一”；
- 必须写明“前三接近，最终选择高度依赖 X/Y 偏好”；
- 违反即 `REPORT_GENERATION` 阻断。

### 4. 可复现与交付

- 每个扰动的输入（`change`）与结果（`ranking` / `top1` / `baseline_top1_rank`）全部记录；
- 同输入重跑结果一致；
- 稳定性等级与 Evidence Snapshot 版本号并列出现在交付物（`report.sections.ranking_stability`）。

---

## 十八、 报告 schema 机检与交付阻断契约

引擎真源：`engineering/scripts/report_validator.py`。

### 1. 固定十节

`conclusion` / `user_requirements` / `candidate_coverage` / `evidence_summary` / `comparison_matrix` / `ranking_rationale` / `rejected_candidates` / `uncertainty` / `source_index` / `methodology_and_audit`。缺节即阻断。

### 2. 机检项

| 检查 | 内容 |
| --- | --- |
| `required_sections` | 十节齐全 |
| `candidate_ids` | 报告中出现的候选 ID 必须存在于 `research_record.ledger` |
| `ranking_consistency` | 报告排名顺序与 `research_record.ranking.ranking` 完全一致 |
| `score_consistency` | 报告分数与 `research_record.ranking.scores` 完全一致 |
| `citation_presence` | 决定性结论必须带引用且引用存在于 `research_record.evidence.records` |
| `unknown_markers` | 报告 Unknown 标记与 `research_record.evidence.unknown_marks` 一致 |
| `version_numbers` | 方法审计章节含 Ranking Contract / Candidate Universe / Evidence Snapshot 三个版本号且与 record 一致 |

### 3. 阻断语义

任一检查失败 → `REPORT_GENERATION` 直接抛错，报告不交付，并列出缺失或矛盾的具体部分以便重生成。

### 4. 基准

100 份测试报告 `Schema Compliance = 100%`。

---

## 十九、 Freshness TTL 与 Cost Cascade 契约

引擎真源：`engineering/scripts/freshness_ttl.py`、`engineering/scripts/cost_cascade.py`。

### 1. 分级 TTL

| freshness_class | TTL | 说明 |
| --- | --- | --- |
| `current_price` | 7 天 | 当前价格 |
| `inventory` | 1 天 | 库存 |
| `firmware_behavior` | 90 天 | 固件行为 |
| `warranty_policy` | 180 天 | 保修政策 |
| `physical_dimension` | 3650 天 | 物理尺寸 |
| `historical_teardown` | 3650 天 | 历史拆解 |
| `regulation` / `safety_certification` / `recall` | 0 天 + 高风险实时重验 | 法规 / 安全认证 / 召回 |

每条证据输出 `observed_at` / `valid_at` / `freshness_class` / `recheck_required`；过期或需实时重验的不得静默沿用。

### 2. 标准状态

标准状态必须实时查询 `active` / `upcoming` / `superseded` / `repealed`；不得沿用 skill 内静态年份或本地缓存。

### 3. Cost Cascade 四阶段

| Stage | 动作 |
| --- | --- |
| 1 | 只取轻量元数据（name / model / description / price_band / availability / source / technology） |
| 2 | 去重与 MUST 初筛 |
| 3 | 只对可能进 shortlist 的候选抓深读（full reviews / teardowns / long-term failures / regulatory records） |
| 4 | 只针对 Evidence Gap 再搜 |

Stage 1 出现深读字段即拒绝。

### 4. 效率指标

`Useful Candidates / Search Request`、`Critical Evidence / Deep Fetch`、`Recall / Token`、`Recall / Wall-clock Time`。禁止通过削减 Discovery 召回提速：召回不下降的前提下，单位有效发现成本才允许优于旧版。

---

## 二十、 旧规则降级、V&V 回归与 Release Gate 契约

引擎真源：`engineering/scripts/legacy_rule_guard.py`、`engineering/scripts/research_benchmark_runner.py`、`engineering/scripts/research_release_gate.py`、`engineering/evals/GOLD_SET_V2.json`。

### 1. 12 条旧规则降级

以下规则不得以“通用法则”措辞出现，只能作为 `search_trigger` / `risk_hypothesis`，且必须带降级标记：

已废除的 12 条万能规则：`3+2+1` / `10~15 款` / `8/10 来源` / BOM 白盒为所有品类必要条件 / 单一事故自动永久淘汰 / 3 条投诉即通病 / 统一 ±5% 公差 / 统一 20% 虚标 / 统一 30% 安全否决 / 营销没提就一定存在严重缺陷 / 90% L4 内容都有返佣 / 固定年份关键词等于最新。

### 2. 三条 SHALL（优先级高于旧启发式）

- **SHALL-01**：Candidate Pool Freeze 之前优化召回率，不得因品牌、热度、销量或资料难易提前过滤。
- **SHALL-02**：Evidence Snapshot Freeze 之后，需求 / 证据 / Ranking Contract 未变时排序必须完全相同。
- **SHALL-03**：Coverage、Saturation 与独立 Holdout 未同时通过，不得声称“搜索充分 / 主要候选已覆盖”。

### 3. V&V-01~V&V-10

| 检查 | 判据 |
| --- | --- |
| VV-01 冻结快照重复性 | 同 snapshot + contract 跑 10 次逐字节一致 |
| VV-02 实时重复研究 | Critical overlap = 100%、Top-5 overlap ≥ 80% |
| VV-03 金标召回 | Recall@Universe ≥ 95%、Critical Miss = 0 |
| VV-04 广告对抗 | 高 SEO 单源不得绑架推荐 |
| VV-05 通道消融 | 逐条关闭通道测召回损失 |
| VV-06 查询消融 | 逐条关闭扩展维度测召回损失 |
| VV-07 矛盾证据 | 冲突值必须先过可比性分析 |
| VV-08 排名鲁棒性 | 输出稳定性等级 |
| VV-09 搜索留出 | 独立攻击，Critical Miss = 0 |
| VV-10 输出契约 | 100 份报告结构通过率 100% |

### 4. Release Gate

十项门禁：Critical Recall / Must-consider Recall ≥95% / Frozen-data ranking 10/10 / Schema compliance 100% / Unsupported decisive claims = 0 / Holdout critical discovery = 0 / Ad-trap PASS / Contradiction PASS / Ranking robustness 已量化 / Performance 优于旧版。

任一 P0 门失败即阻断发布，失败必须定位到 `Discovery / Entity Resolution / Evidence / Normalization / Ranking / Rendering` 之一并重跑全套回归；**不得以“模型随机性”“搜索结果每天不同”豁免**。

---

## 二十一、 自适应提问环契约

引擎真源：`engineering/scripts/question_candidate_engine.py`、`engineering/scripts/requirement_baseline_engine.py`。

### 1. 状态机与段落

`USER REQUIREMENTS → QUESTIONING（可迭代 0~N 次）→ REQUIREMENT BASELINE FREEZE → SEARCH PLAN FREEZE → …`。`QUESTIONING` 是必选阶段，跳过即显式报错并定位到阶段。

- `research_record.questioning`：`candidates[]` / `rejected[]` / `asked[]` / `stop_reason`；
- `research_record.requirement_baseline`：`version` / `requirements[]` / `changes[]`。

### 2. fixture 输入契约

- `answer_script`：有序的模拟用户回答脚本，按 `decision_axis` 或 `question_id` 索引；
- 未提供 `answer_script` 时等价于“用户沉默且需求已完整”，`asked[]` 必须为空且研究照常继续；
- `question_candidates` 可选，未提供时由 `answer_script` 推导占位候选。

### 3. question_record 与 option

`question_record` 固定字段：`question_id` / `decision_axis` / `question_type` / `prompt` / `options[]` / `min_selection` / `max_selection` / `ask_if` / `skip_if` / `decision_impact` / `safety_impact` / `interaction_cost` / `conflict_rule` / `unknown_policy` / `research_triggered` / `trigger_evidence` / `why_asked` / `alternatives_considered` / `answer` / `state_changes[]` / `requirements_created[]`。

`option` 固定字段：`id` / `label` / `semantic_state` / `exclusive_with[]` / `latent_dimensions[]` / `actions[]`。

`actions` 至少一个（`constraint` / `search_ceiling` / `price_as_utility` / `weight` / `safety_action`），否则该选项删除或整题被拒。

### 4. 确定性

同一 fixture 连续运行，`asked[].decision_axis` 序列逐项一致；问题措辞允许不同，决策轴不得随机漂移。

### 5. Requirement Baseline 版本化

- `requirement_type` 取值 `MUST` / `SHOULD` / `CONTEXT` / `SAFETY`，映射到三类约束模型；
- 每条 requirement 可追溯到 `source_question`，`strength` 与 `confidence` 分离；
- 冻结后只读（`content_hash` 守卫）；出现“重新解释用户原话”即失败；
- 用户明确修改 → 新版本 + 七字段变更记录，只重算受影响面；无实际变更不得升版本；
- baseline 变更触发 Ranking Contract 新版本与全量重算。

### 6. 选项动作映射与反事实影响门

- 每个 option 必须带至少一个 `actions`（`constraint` / `search_ceiling` / `price_as_utility` / `weight` / `safety_action`）；自由文本题用 `answer_branches`；
- 无 action 的选项被删除并记录 `removed_option_ids`；整题无实质 action → `no_substantive_action`；
- 每题模拟 ≥2 个答案分支，输出两侧 Candidate Set / Ranking Contract / Search Plan 摘要；
- 两侧签名相同 → `LOW_IMPACT`，进 `rejected[]`，不得出现在 `asked[]`；
- 反事实为确定性计算，结果写入 `decision_impact` 供 AQ05 信息增益排序使用。

### 7. 无价值提问三道闸门

- **可自查事实门**：规格瓦数 / 发布年份 / 认证 / 现价 / 在售状态等公开可查事实一律不得提问，命中即拒题并转为 Research Task，`Searchable-Fact Questions = 0`；
- **停止规则**：未决变量模拟合理极值若 Top-K、可行性与安全结论不变，则 `Value of Information ≈ LOW` 立即停止提问；未决变量全清即 `all_requirements_complete`；
- **提问预算**：单轮提问数 ≤3，超额必须携带 `safety_necessity_record`，否则一律拦截为 `budget_exceeded`；0~3 次提问路径全合法；用户拒答如实降级不填补。

### 8. 候选问题生成与信息增益排序

- **候选与选择分离**：`candidates[]` 至少 2 个，仅有 1 个必须记录 `single_candidate_reason`；每个候选记录完整十项决策影响与成本属性；
- **优先级阶梯**：`Q0 安全与可行性 > Q1 候选空间支点（含 Q1-ALT 替代路线支点） > Q2 排序支点 > Q3 条件偏好 > Q4 呈现偏好`；同级按 `(决策影响 × 不确定性 × 可答性) ÷ 交互成本` 相对比较；`question_id` 升序 tie-break；
- **Q4 排除**：呈现偏好默认拦截（`Q4_presentation_preference_not_on_critical_path`），不进入研究关键路径；
- **追溯性**：选中的题记录 `why_asked` 与 `alternatives_considered`，明确为什么问这道而不是那道。

### 9. 题型选择与 MECE/原子化/中性措辞 QA 闸门

- **题型合规**：单选对应互斥状态；多选对应可共存事实；trade-off 权衡必用 `multi_select_priority` 且限定 `max_selection`；枚举困难用 `free_text`；
- **MECE 校验**：单选选项必须区间互斥、具备逃生选项（其他/不确定/听推荐）且决策维度同一；多选选项必须原子化（禁 AND 复合）、同一 taxonomy 层级且严格禁止“以上全部”；
- **中性措辞与非专家化**：严禁引导性措辞（专业暗示/贵价暗示/品牌偏见/理性用户标签）；未主动声明技术意图时禁止直接向普通用户问底层技术参数（IPS/OLED、主控芯片、编解码等），必须转为体验与场景问题；
- **QA Pipeline 阻断**：8 项 QA 流水线任何一项失败立即标记对应 reason 并拒绝入 `rejected[]`。

### 10. 多选语义归并与排他选项消解

- **Latent Dimension 归并**：多选多个相关选项归并为单一 latent dimension requirement，机械权重膨胀为 0；置信度随佐证数量平滑提升；
- **排他冲突消解**：排他选项（`exclusive_with`）与实质选项并选时依据明确规则自动消解冲突，绝不将两者同时写入 baseline；
- **表面冲突可行解优先**：用户全选矛盾选项时，先验证市场可行候选集是否为空；不为空时不生成无谓提问；
- **渐进式披露**：子问题通过 `ask_if` 绑定父问题选项，仅在相关选项被选中时激活下钻提问。

### 11. 约束冲突检测与研究触发提问

- **约束冲突检测**：硬约束产生矛盾时，仅生成最小冲突裁决题，严禁静默丢弃任一约束，不重问已知画像；
- **研究触发提问（二手/停产）**：初始阶段严禁抛出二手/停产模板题；仅在 Scout 实际发现高价值停产旗舰时携带 `trigger_evidence` 触发；母婴等不适用品类严禁触发二手提问；
- **替代路线触发（Alternative Route Trigger）**：调研发现针对用户已知目标可能更合适的路线时，记录 `trigger_evidence`（来源、适用条件、比较依据与不确定性），先核对已知约束。仅有营销宣称或常识猜测时先核验，不称其更优。
  - **用户授权优先**：不得静默更换品类；已拒绝且无实质新证据时不重问；沉默或跳过保持原范围，不推断同意。
  - **交互要求**：必须调用 `ask_user_question`，简述已核验的潜在收益、代价和局限。询问研究范围，通常提供以下单选分支，而非替用户判断疗效：
    1. 【继续原路线】：保持原候选空间与既有约束，不额外强加纯度、价格等偏好。
    2. 【研究替代路线】：经明确同意后调整候选空间与搜索计划，保留未变的需求。
    3. 【比较两种路线】：两种路线均纳入研究范围，用相同目标公平比较，不默认原路线主推，不把范围选择伪装成权重变化。
  - **健康例子的边界**：鱼油与吃鱼仅是待核验的路线比较；区分营养摄入、一般保健与疾病治疗，核验目标人群与临床结局证据，考虑过敏、用药、鱼种污染物、钠含量和储存。不得承诺补脑护心、零风险或固定省钱比例，不建议用食物替代医嘱或处方治疗。
  - **基线更新**：用户选择作为 `alternative_route_policy` 写入新版 Requirement Baseline。
- **托管选项不预设**：“不确定，请替我判断”等托管选项依据上下文派生或保持为 `UNKNOWN`，严禁静默落入默认选项；
- **复杂物理条件**：异形空间或罕见物理约束走 `free_text` 解析进 baseline 并触发增量版本更新。

### 12. V&V 套件与 Release Gate 终局收口

- **V&V-01~18 套件**：涵盖可查事实率、无价值提问率、MECE 合规率、多选原子化、反权重膨胀、配对试验增益（V&V-16：Group C 显著战胜固定模板）与关键提问召回率（V&V-17 ≥95%）；
- **Release Gate 12 项确定性门禁**：任一 P0 失败立即阻断发布；归因强制映射到六大阶段之一，禁止归因为“模型随机性”；
- **30 题黄金任务集**：交付 `ASK_QUESTION_GOLD_SET_V2.json` 覆盖完整典型品类与决策变量标准；
- **全面废除旧模板与固定轮数**：0~N 次提问路径全合法；旧引擎降级为 legacy；AQ-SHALL-01~09 统领控制平面。
