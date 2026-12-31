# Audience strategies for new customers (fueling loops)
> Based on the Reforge Growth Marketing program, Module 2: Prioritize and Invest (bonus section).
## TL;DR
- Narrow "new customers" with extra segmentation layers (use case, price sensitivity, motivation, interests, location), and define **anti-segments**: who you will not target.
- With new users you depend on the **paid channel's targeting**. Prefer **advanced targeting** (lookalikes, pixel tracking) over **pre-existing targeting parameters** (interest or adjacent content).
- Reach decisions go beyond channel choice: **bidding strategy, frequency, duration**, scaled to how valuable the segment is.
- What you say follows the **ELMR** framework (emotion, logic, motivation, reward) along the **decision hill**.
- Validate lift against a generic touchpoint, and count the **full** acquisition cost across overlapping campaigns.

## Key concepts & definitions
| Term | Definition |
|---|---|
| Sub-segment | An extra layer on "new customers" that enables tailored reach or messaging. |
| Anti-segment | Audiences deliberately excluded: existing and churned users (they get their own touchpoints), and people whose attributes differ from the target. |
| Advanced targeting | Lookalike models and pixel tracking. |
| Lookalike model | You provide a seed audience; the channel uses its own user data to find a larger similar audience. |
| Pixel tracking | Captures on-site behavior so you can target people with ads based on it (e.g., retargeting). |
| Pre-existing targeting parameters | Simpler targeting by interests or adjacent content. |
| Bidding strategy | How much you are willing to pay for the audience. |
| Frequency | How many messages are needed to reach them over a period. |
| Duration | How long you focus on them. |
| ELMR | Emotion, Logic, Motivation, Reward: the four elements in every decision (from Reforge's Growth Series). |
| Decision hill | The consideration journey as a climb; the needed element shifts with position on the hill. |

## Framework / process

### Step 1: Identify the audience
Segmentation layers for new customers:
| Layer | Informed by |
|---|---|
| Use case | The use case map (product-marketing, `references/use-case-map.md`) |
| Price sensitivity | Behavior on the channel or channel targeting capabilities |
| Level of motivation | Ad and site interactions: long dwell on pricing page, zooming product images, other near-conversion signals |
| Interests and preferences | Channel data |
| Location | Channel data |

Then list **anti-segments**:
- Existing and churned users and customers (recognize the relationship separately).
- Segments whose attributes differ from the target (non-buyers, poor-fit users).

### Step 2: Determine how to target
1. **Bias toward lookalikes** over interest/adjacency parameters because:
   - Platforms hold far more data than marketers can access, giving better performance and scale.
   - They're more precise; they may narrow the audience but improve performance and cut waste.
2. Seed advanced targeting with your **most valuable customers**, ideally from **transaction data** (common traits among highest-LTV customers).
3. Without transaction data, infer value or intent from early interactions:
   - High intent: zooming product images, reading reviews or marketing content, dwell time on pricing pages, onboarding sign-up info.
   - Low intent: quick bounce from a pricing or landing page.
4. Use pre-existing parameters (interest, content adjacency) where advanced options are unavailable.

### Step 3: Customize how you reach them
1. Choose channels with the channel assessment framework (channel-evaluation) and the prioritization framework (prioritize-invest).
2. Set **bidding, frequency, duration** by segment value: higher-value segments justify higher bids, more touchpoints, and longer campaigns.

### Step 4: Customize what you say (ELMR along the decision hill)
| Element | When | Customization options |
|---|---|---|
| Emotion | Early; gets them onto the hill | Show how the product helps them gain, or avoid losing, a core desire |
| Logic | After emotional resonance | Four logical appeals: **features, statistics, reliability, price** |
| Motivation | Decided but not yet acting | Boosts: **credibility, urgency, scarcity, belonging** |
| Reward | After deciding | Confirm the right choice so they take the next step. **Extrinsic** (time, money, information), **intrinsic** (completion, mastery, joy), **social** (recognition, confirmation, competition) |

### Execution considerations
- **Validate lift** of customized touchpoints against a generic one. Segmentation and personalization cost effort (creative, segment structure), even with automation. Measure incrementality (incrementality).
- **Count full CAC**: as segmentation grows, several campaigns may touch the same user. Sum cost across all of them.

## Worked example(s)
**NerdWallet (full four steps):**
1. Audience: segmented by use case and picked **credit card selection** (vs financial education), then narrowed to **highly motivated** people actively researching points, rewards, and benefits for a near-term decision. Casual browsers would need more touchpoints.
2. Targeting: early on, too little transaction data, so they used **internal signals** (pages visited, time on site sections, traffic sources before transacting) and **external inferences** (content performance, hypotheses about top content consumers, threads with most interest, SEO capture to find what people search for).
3. Reach: paid search, content marketing, and SEO for active searchers; **TV** for general brand awareness, since motivated users might not know a product like NerdWallet could help.
4. Say: emotion via the security and liberation of mastering finances ("Nothing Beats Knowing"); logic via differentiating features (payments firewall, partner ecosystem, personalized recommendations); motivation via credibility and transparency in comparisons; reward via the extrinsic benefits of the chosen card.

**Anti-segments:**
- **Brightwheel** (childcare management): targets school administrators (purchasers, decision makers) and excludes staff and parents, who are users but not buyers.
- **Zapier**: excluded people unlikely to look for new apps or ways of working and people easily frustrated by new tech. It could help them, but those hurdles would block early success.

**Targeting examples:** LinkedIn and Huel using lookalikes on Facebook; Burrow using pixel retargeting of site visitors, or (pre-existing parameter) advertising on HGTV for decor-interested viewers; Asana getting better results from a lookalike seeded with site visitors who clicked "Get Started" than from a generic mid-size B2B employee parameter.

**Tonal and Guru (template):** see `templates/audience-strategies-examples.md`. Tonal segments new customers by use case, price sensitivity, motivation; Guru by use case and motivation. Tonal targets via lookalikes, channel targeting, pixel tracking; Guru via channel targeting, lookalikes, historical marketing interaction data.

## Common pitfalls
| Pitfall | Example | Fix |
|---|---|---|
| Lookalikes reinforce your current base | **Tango** (workflow documentation): lookalikes find more small, early-stage starter/pro customers but miss enterprise buyers and the new customer-facing use case | Use other targeting or separate seeds when the goal is a broader customer profile |
| Optimizing to equal-value conversion events | **SurveyMonkey**: if free sign-up and paid plan are valued the same, the platform drives cheap free sign-ups | Assign different values to conversion events |
| Overlapping lookalikes erode incrementality | **ClassPass**: "more male members" and "new market" lookalikes may bid on the same people | Set exclusions between lookalikes |
| Skipping lift validation | Heavy personalization effort with no proven gain | Test vs generic touchpoint |
| Underestimating CAC | Multiple campaigns touch one user | Sum cost across campaigns |

## Apply it: checklist / questions to ask
- Which use cases and segments are in scope? What are the anti-segments, and are existing/churned users excluded?
- Is there transaction or LTV data to seed lookalikes? If not, which early-interaction signals show intent?
- Do conversion events carry different values in the ad platforms?
- Are exclusions set between overlapping lookalike audiences?
- Which channels fit each segment, and what bid, frequency, and duration does the segment's value justify?
- For each segment, what is the emotional hook, the logical proof (features, stats, reliability, price), the motivational boost, and the reward?
- How will lift vs a generic touchpoint be measured, and how is full CAC tracked across campaigns?
