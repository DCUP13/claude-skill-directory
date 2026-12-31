# Surveys (hybrid testing)
> Based on the Reforge Growth Marketing program, Module 3: Metrics and Measurement (bonus section: hypotheses and testing).
## TL;DR
- Surveys are a hybrid: they turn qualitative questions into quantitative answers by aggregating responses, and can mix closed choice questions with open-ended ones.
- Two common uses: brand performance (awareness, perception) and attribution ("how did you hear about us?").
- Surveys are easy to misuse and over-trust, giving false confidence.
- Before launching or approving any survey, check four elements: **length, accuracy, audience, output**.
- Great marketers start from the decision the survey must inform and reverse-engineer the questions, pre-building the synthesis with fake data first.

## Key concepts & definitions
| Term | Definition |
|---|---|
| In-product / pop-up survey | Built into an existing flow to measure reaction to a specific event. |
| Action follow-up | Sent after a major event such as a purchase. |
| Broad email survey | Emailed to broad, untargeted groups. |
| Targeted email survey | Emailed to specific customers with tailored messaging. |
| Incentivized survey | Respondents are compensated for their time. |
| Screener question | Verifies the respondent is in the intended audience (demographics; brand use or awareness). |
| Response-validity test | A fake answer option; respondents who pick it are filtered out. |
| Survey synthesis | The dashboard, summary slides or charts the survey results will feed. |
| Average importance survey | Rate each dimension's importance; tends to say everything matters. |
| MaxDiff | Respondents compare key performance criteria (KPCs) against each other, producing relative importance scores that separate options more sharply. |

## Framework / process

### 1. Length
Quality drops sharply as surveys get longer (skipped questions, thin open answers, faked answers). There is no universal limit; it depends on the distribution channel and question types. Course guidance:

| Survey type | Typical maximum length |
|---|---|
| In-product / pop-up | Under 1 minute |
| Action follow-up | Under 2 minutes |
| Broad email | About 5–6 minutes |
| Targeted email | Up to about 10–12 minutes |
| Incentivized | Up to about 15 minutes (beyond 15, quality drops even with pay; incentives don't guarantee quality) |

Ways to shorten:
- Ask only what only the survey can answer (don't repeat open questions already covered by concurrent interviews).
- Tie every question to a key decision; cut questions kept out of habit.
- Rotate questions (especially open-ended ones) so each person answers a few but the whole sample covers all.

### 2. Accuracy
- Any question aggregated into a number (e.g. % aware of the brand) needs an adequate sample, just like an A/B test.
- Size the sample from the margin of error you can accept, at a 5% p-value (95% confidence). Survey tools (SurveyMonkey, SurveyGizmo, Qualtrics) calculate this.
- Example: 2,500 respondents, 60% aware → true awareness most likely 58–62%.
- "What brought you here today?" incrementality surveys: respondents often name a channel they used recently even if they never saw you there. Worst for high-reach channels such as TV.

### 3. Audience
Why not just blast it widely: the right respondents beat more respondents; people answer better when they feel they are the target; and surveys leak, exposing strategy to competitors. Combine three tactics:

| Tactic | Guidance |
|---|---|
| Screener questions | Required for any survey longer than a few questions. Demographics (age, gender, location); familiarity/use ("Which of these brands have you used / are you aware of?"); response-validity tests with fake answers, especially for incentivized surveys. |
| Incentives | Not a default: they can lower quality as people rush for the reward. Types: cash or gift cards, product coupon codes, charity donations, sweepstakes/lottery entries. Match the incentive to the friction (busy business professionals need more than a broad consumer audience). |
| Vendors | Qualtrics, Dynata and others have pre-screened panels and can distribute, incentivize and screen. Expensive, so use only for hard-to-reach audiences. |

### 4. Output
Survey flow: user responses → survey synthesis → informed decision.
1. Start from the decision the survey must inform.
2. Pre-build the synthesis (dashboards, summary slides, charts) with fake data showing what you expect, *before* collecting anything.
3. Write questions so their answers drop straight into that synthesis.
4. Choose question formats that produce actionable output (e.g. MaxDiff instead of average importance when you need tiers).

## Worked example(s)
- **Brand awareness accuracy:** 2,500 respondents, 60% aware → about 58–62%.
- **Messaging KPCs:** an average importance survey suggested every dimension mattered, which was not actionable. The real need was to sort KPCs into Tier 1, Tier 2 and Tier 3 for messaging, so a MaxDiff design, with its relative importance scores, fits better.
- **TV attribution surveys:** inflated by respondents naming a recently used high-reach channel.

## Common pitfalls
- Over-long surveys for the channel's level of intent.
- Questions included out of habit, or duplicating interview questions.
- Reporting aggregated numbers from too few respondents.
- Trusting "what brought you here today?" answers uncritically.
- Maximizing reach instead of reaching the right people; leaking strategy.
- Defaulting to incentives; incentivized surveys without screeners or validity checks.
- Paying vendors for audiences you could reach yourself.
- Launching an expensive survey, then discovering a vague question can't be synthesized.

## Apply it: checklist / questions to ask
- What decision will this survey inform? What does the synthesis (chart/slide/dashboard) look like with fake data?
- Which survey type and channel is it, and does the length fit that type's limit?
- Is every question one only the survey can answer and tied to a decision? Can open questions rotate?
- What margin of error is acceptable, and how many completes does that require? Can we reach that number?
- Who exactly is the audience? What screeners and validity checks filter it?
- Is an incentive needed to overcome the friction, and which type fits?
- Is a vendor panel truly necessary (hard-to-reach audience) given the cost?
- Could the survey leak sensitive strategy?
- Did interviews ([04-user-interviews.md](04-user-interviews.md)) supply the answer options, so no key choice is missing?
- If it's an attribution survey, how will we correct for respondents naming high-reach channels they didn't see us on?
