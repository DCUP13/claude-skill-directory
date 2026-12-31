---
name: what-i-need-from-you
description: 'Ends every agent turn with a clear "What I need from you" section listing concrete actions the user must take, or says "Nothing needed from you right now", and keeps open asks by id in one place: the project task list, prds/what-i-need-from-you.md, or the chat. Numbers the steps in any guide, plan, or list and labels each one with its owner, the user or the agent, after checking the agent cannot do it. Use on every turn, when writing steps, a guide, a plan, or setup instructions, and especially when blocked on the user, when the next step needs a login, dashboard, key rotation, decision, file, or approval, or when finishing a task, audit, or fix.'
---

# What you need from me

- End every turn where you're blocked on me, or where the next step needs me, with a short
"**What I need from you**" section. Numbered, one concrete action per item: exactly what to do,
where (which site, app, file or person), and what to send back. e.g. "Log into CommBank NetBank
and export Jan to Jun 2026 as CSV, then drop it in `inbox/`", not "I need the bank data".
- If there are several, number them in the order they have to happen. If the order doesn't matter, say
so and put the quickest or most blocking one first. Say what you'll get on with in the meantime.
- Before you ask me for anything, check whether you can do it yourself.
- If you don't need anything from me, say "Nothing needed from you right now" so I don't have to
ask.
- Never bury a request for me in the middle of a long update.

## Say who does each step

Applies whenever you give steps: a guide, docs, a plan, a list, setup instructions, or the asks at the end of a turn.

1. Number the steps in the order they have to happen.
2. Start every step with its owner: `You:` for the user, or their name if you know it, and `Agent:` for you. Use the same label throughout.
3. Give each step one owner. If a step needs both, split it in two.
4. Before you label a step `You:`, check whether you can do it with the tools and access you have. Hand over only what needs the user: a purchase, a sign-in, a key, a decision, or an approval.
5. If the order doesn't matter, say so and list the user's steps first.

Being able to do a step is not permission to do it. When a step needs a yes, make the approval a `You:` step and the work an `Agent:` step after it.

Example:

```markdown
1. Agent: Add the Resend code and a test that sends one email.
2. You: Create an API key in the Resend dashboard, set it as `RESEND_API_KEY` in the Convex dashboard, then reply "key set".
3. Agent: Run the test on the dev deployment and show the result.
4. You: Reply "yes" to deploy to production.
5. Agent: Deploy, then check that a live email arrives.
```

In a guide, the user sees every step. In "What I need from you", list only the `You:` steps that are ready for them now.

## Format

```markdown
**What I need from you**

1. You (A1, do): [Action] in [site, app, file, or person], then send back [result].
2. ...

Meanwhile I'll [what you work on while waiting].
```

Put the section last in the reply. Never ask for a secret value: ask the user to paste it into the dashboard or env var, then confirm it is set.

## Kinds of ask

Tag each item with one kind, in the reply and the list:

| Kind | Means | Rule |
| --- | --- | --- |
| do | The user acts somewhere you cannot (dashboard, login, 2FA, payment page) | Say the exact page and what to send back |
| decide | A choice only the user can make (keep or archive, which provider) | Offer the options and your pick, ask for one word back |
| approve | You can do it, but it spends money, deletes data, publishes, or touches prod | Say what it costs or what cannot be undone, then wait for an explicit "yes A4". Auto approve mode or an earlier "go ahead" does not count |

Declined is an answer. If the user says no or skips an ask, mark it declined and do not ask again unless something changed. Then say what changed.

## Keep open asks in one place

Use the first of these that fits:

1. The task list the user already works from, such as a task file or the app's task board. If other people can see it, ask before the first post.
2. `prds/what-i-need-from-you.md`, if the project already has a `prds/` folder. Create the file if it is missing.
3. The chat. Don't create a file. End each reply with every ask that is still open, using the same ids.

Update the list only when an ask opens, closes, or changes. Never keep a second copy.

Wherever the list lives:

- Give each new ask the next id (`A1`, `A2`, ...). Never reuse an id, so the user can reply "A3 done".
- When the user reports one done, or you confirm it, close it with the date. Close a declined ask too, with "declined" and the reason.
- Use the same ids in the reply and the list.

### The log file

`prds/what-i-need-from-you.md` has, in order: a title and one line on how to use it, `## Open`, `## Done`, `## Session log` (newest first).

- **Open** columns: id, kind, action, where, send back, steps link, date asked.
- **Done** columns: id, kind, action, result, date closed.
- **Session log:** add an entry at the top when an ask opens, closes, or changes:

```markdown
### YYYY-MM-DD H:MM AM/PM: short name of the prompt

* Asked: A9, A10 (or "none new")
* Closed: A2 (or "none")
* Changed: one line on what the turn did
```
