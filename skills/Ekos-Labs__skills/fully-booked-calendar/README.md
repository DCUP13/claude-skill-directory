# Fully Booked Calendar

Outbound that starts from a buyer's problem instead of a cold list.

## What you get

1. **Your ICP as problems.** Three to five problems your buyers have, who feels each one, and which of your offers solves it.
2. **The buying signals for each problem.** What to look for in public, why it means now, and when it is too old to use.
3. **Leads who show those signals.** Found through your Ekos account, with the reason next to each person.
4. **First messages that start a conversation.** Short, one question, no pitch, and never "I saw you are hiring".

The problem map and the signals need no account and no keys. Finding leads and sending from your LinkedIn run through [Ekos](https://www.ekoslabs.com/leads).

## Install

Claude Code:

```bash
git clone --depth 1 https://github.com/Ekos-Labs/skills.git /tmp/ekos-skills
mkdir -p ~/.claude/skills
cp -r /tmp/ekos-skills/skills/fully-booked-calendar ~/.claude/skills/
```

Claude (claude.ai or desktop): [download the zip](https://github.com/Ekos-Labs/skills/raw/main/downloads/fully-booked-calendar.zip) and upload it under your skills.

Other agents: copy the `skills/fully-booked-calendar` folder into that agent's skills folder. See the [install guide](https://www.ekoslabs.com/skills/install).

## Use it

```text
Use the fully-booked-calendar skill. My website is acme.com.
My three best customers are A, B and C, and this is what was going wrong before they bought: ...
```

It asks before it spends credits or sends anything.
