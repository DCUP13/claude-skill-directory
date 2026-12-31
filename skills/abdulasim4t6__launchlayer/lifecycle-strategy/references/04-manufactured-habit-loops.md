# Building manufactured habit loops: trigger and delivery
> Based on the Reforge Growth Marketing program, Module 4: Strategy and Optimization.

## TL;DR
- A manufactured loop = manufactured trigger → delivery (channel, message, destination) → core action → reward.
- Five manufactured trigger types: time, location, change, peer (network), programmatic. Pick the one that is authentic to the use case's problem and motivation, not every one you can build.
- Choose channels on three criteria: audience reach, trigger fit, user state. Overuse causes channel fatigue; inappropriate use causes channel loss.
- Paid media/remarketing is an underused lifecycle channel and often outperforms acquisition campaigns.
- Messaging motivates (highlights the reward with persuasion principles); teaching happens in product. Destination should be the exact place to take the action: deep link first, product build second, out-of-product enablers last.

## Key concepts & definitions
| Term | Definition |
|---|---|
| Manufactured trigger | A cue created by growth marketing or product, pushed to users via delivery. |
| Delivery | Channel (where you reach the user) + messaging (content that compels entry) + destination (where in product they land). |
| Channel fatigue | Each send reduces a channel's effectiveness; users become desensitized. |
| Channel loss | Users block you on a channel used inappropriately for the message; the channel is gone for good. |
| Deep link | Link into an existing in-product page closely aligned with the core action. |
| Out-of-product enabler | Marketing content that explains how to complete the action because no good destination exists. |

## Framework / process

### Step 1: Pick the manufactured trigger
| Type | Definition | Examples |
|---|---|---|
| Time | An action the user took/will take + a time offset; can be proactive. | Stitch Fix: email 1 day after box delivery to customize next box. Gusto: email at month 11 of a 12-month subscription summarizing value before renewal. |
| Location | Current or past user location. | Starbucks push near a favorite store; Yelp personalized nearby recommendations. |
| Change | A change in the product or user's environment. | Credit Karma: credit score changed. Gametime: Giants tickets dropped $20. |
| Peer / network | Someone in the user's network takes an in-product action. Most common for social/collaborative products. | Medium: someone you follow posted. Instagram: notify followers of a new post. |
| Programmatic | User action outside your product that is relevant to it. | Dropbox prompts photo backup when a phone is plugged in. |

Decision rule: derive the trigger from the use case map. Ask, "What manufactured triggers are relevant to the problem this use case solves and the motivation to solve it?"
- Figma (problem: collaborate on designs): a daily 9am time trigger is irrelevant; a peer trigger when a collaborator comments is authentic.
- Lyft drivers (financial motivation): change trigger "surge pricing is on" is authentic; "your Facebook friend joined Lyft" is not.
- DoorDash could use time, location and delivery-fee change triggers, but firing all of them trains users to ignore or disable notifications.

Pressure-test with stakeholders: "What is the most relevant trigger if we want the user to take this core action in product?"

### Step 2: Choose the channel
**Eight common channels**
| Channel | Properties / best use |
|---|---|
| Email | Room for long, detailed messages; easily lost in inbox noise. |
| Mobile: push | Limited real estate; best to drive an action in the app. |
| Mobile: SMS | Very personal; urgent or sensitive info (shipping status, 2FA). |
| In-product | In-app notifications; best for high natural-frequency products. |
| Platforms | Other products users live in, via partnerships/integrations (Slack, Twitter, Jira, Notion). |
| Browser notifications / extensions | Good if users access the product through a browser (mostly Chrome). |
| Desktop | Desktop apps (Slack, Dropbox) reaching users on desktop but outside the app. |
| Direct mail | Catalogs/postcards; offline element, non-urgent messages. |
| Paid media & retargeting | Google, Facebook, other ads; underused in lifecycle. |

**Three selection criteria (in priority order)**
1. **Audience reach**: which devices/channels the user has granted, and their device- and trigger-level notification settings (Pinterest lets users choose channels per trigger).
2. **Trigger fit**: urgent → push over desktop/browser; sensitive → SMS/email over push (Bank of America fraud alerts via SMS, email, phone). Non-urgent digests → email (Slack weekly activity).
3. **User state**: minimize friction where the user is now (Figma desktop user gets in-app, not email; Yelp location trigger goes to mobile).

**When to use paid channels for lifecycle**
1. To surface the trigger where the user is paying active attention (e-commerce retargeting on Instagram/Facebook).
2. When owned channels are degrading or limited in scale (falling opens/clicks, rising unsubscribes).
3. To resurrect churned or at-risk users who turned off owned channels.
Evaluate fit with the channel assessment pyramid from Module 1 (`channel-evaluation`). Expect friction: lifecycle may have no media budget and acquisition teams own those channels.

### Step 3: Write the message
- Messaging = content that compels users to respond; a restatement of the core value prop that motivates the core action.
- Highlight the reward: what will users get if they enter and complete the action?
- Don't teach the behavior inside the notification (out of context); teach it in product.
- Use at least one persuasion principle per message:

| Principle | What it does | Course example |
|---|---|---|
| Scarcity | Urgency via deadline or limited volume | Zoom: "This month only, upgrade to Pro and enjoy 30% off your first year" |
| Exclusivity | See something before others | Mayfair Group SMS: early access to new merchandise |
| Novelty | New product/feature | Loom: "Just launched: transcripts and closed captions" |
| Personalization | Curated offering that sparks curiosity | Spotify: upcoming concerts near you by artists you love |
| Self-interest | Learn about yourself / personal benefit | Jumbo Privacy: "What does Google know about you?" |
| Relevance | Based on connections, location, interests | Citizen: fire reported 0.3 miles away |

Exceptions where the message may carry more: (a) no good destination exists and product can't build one (see destination); (b) product and marketing agree to test a value prop in the touchpoint first (Strava manually building heart-health visuals in an email to gauge interest). Use sparingly to avoid fatigue.

### Step 4: Choose the destination
Never dump users on a generic dashboard (Miro: a comment notification that lands on the dashboard instead of the board/comment). Options in order:
1. **Deep link** to an existing page aligned to the action (Hopper: price-drop push → search results with dates pre-filled). Preferred: no build needed.
2. **Product build** of a new destination. Needs data to win roadmap space: attrition data on entry, or a painted door test forecasting lift. Build in buffer time.
3. **Existing destination + marketing levers** (out-of-product enablers) to reduce friction. FanDuel (Reforge EIR Stephanie Kwok): beginners landed in a confusing lobby, so a ToolTips series explained entering a lineup, terms like contest and salary cap, and features like Guru lineup recommendations. Use only when an in-product fix isn't possible.

## Worked example(s)
| | Slack | Instacart |
|---|---|---|
| Problem | Talk to my team to get work done efficiently | Need groceries, no time to go to the store |
| Trigger | Peer: DM or mention | Time: 10–12 days since last order (users buy every 10–14 days); change: item on list/cart running out of stock |
| Channel | Logged in → in-product; idle → desktop; not on desktop app → push. Email reserved for non-urgent digests. | App users → push (drops into reorder flow); web → desktop/browser/email; not urgent enough for SMS |
| Message | Novelty + relevance (new message for you) | Relevance + scarcity (items you viewed close to selling out) |
| Destination | Deep link to the exact DM/mention; type and send | Deep link to the item in a nearby store; add to cart and check out |

**Canva paid lifecycle math**: acquisition campaign to 30M prospects at 0.05% = 15,000 sign-ups. Lifecycle campaign to 5M existing users at 3% = 150,000 users completing a first design (the aha moment), which also raises the chance of habit formation and Canva Pro upgrades.

**FanDuel template example (manufactured loops)**: game-time reminder (push; implicit benefit + scarcity; deep link to contest summary), weekend games preview (SMS; relevance; deep link to a lobby tab by preference), free-to-play reminder (email; deep link to Free to Play page).

## Common pitfalls
- Using every trigger you can build (DoorDash) and desensitizing users.
- Triggers not tied to the use case problem (Figma at 9am; Lyft friend joined).
- Blasting all channels: fatigue (Duolingo daily push, Moon Juice email frequency) and channel loss (Instagram SMS for likes would get blocked).
- Teaching product behavior inside the email instead of in product.
- Landing users on a general dashboard.
- Asking product for a build without impact data.
- Ignoring paid channels for lifecycle.

## Apply it: checklist / questions to ask
- What is the use case problem and motivation? Which single trigger type is most authentic?
- What channels has each segment opted into, at device and trigger level?
- Is the trigger urgent? Sensitive? Where is the user when it fires?
- Are owned channels degrading (opens, clicks, unsubscribes)? Is there budget or a partner for paid remarketing?
- What reward does the message highlight, and which persuasion principle does it use?
- Does a deep link exist to the exact action? If not, what data supports a product build?
- Who designs, builds, launches, or is affected by each loop?
