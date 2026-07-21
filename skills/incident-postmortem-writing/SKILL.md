---
name: incident-postmortem-writing
description: >-
  Write post-mortems the fleet can execute on: causal chain, lessons as rules,
  and placement where future sessions will actually re-read them. Use after any
  production incident, ban, outage, or silent-failure discovery.
version: 1.0.0
author: ASA (principal-engineer handoff, 2026-07-06)
trigger-phrases:
  - "write a post-mortem"
  - "document this incident"
  - "capture lessons learned"
---

## What This Skill Owns Exclusively

- postmortem-format-and-placement

# Incident Post-Mortem Writing

A post-mortem's audience is a FUTURE AGENT SESSION with zero memory of the
incident. If the lesson isn't where that session will look, it doesn't exist.

## Placement (in priority order)

1. **The config that embodies the decision** -- `_evidence`/`_note` fields
   (threads' `_disabled_note` carries its own ban post-mortem; nobody can
   re-enable it without reading why it died).
2. **The commit message of the fix** -- full causal chain, in prose. `git log`
   is the fleet's most-read history.
3. **The relevant doctrine/skill file** -- if the incident changes how anyone
   should BEHAVE, the rule goes in the doctrine, dated, with the incident named.
4. **Memory files** -- operational context repos can't hold.
5. Slack is for NOTIFICATION only -- nothing lives there.

## Format (short, causal, actionable)

- **Symptom** as the user saw it ("Month Spend read $0.00 for a month").
- **Causal chain, numbered, ALL causes** -- stacked causes are the norm, and a
  post-mortem listing one cause of three is a trap for the next debugger.
- **Why it was silent** -- which sensor was missing (this is the most reusable
  line in the whole document).
- **The fix + its survival mechanism** -- what re-applies/re-checks it
  (heal script, watchdog, audit). A fix without a mechanism gets its own
  follow-up issue, not a "done."
- **Rules extracted** -- each lesson as an imperative a future agent can obey
  ("run the gate UNPIPED; a pipeline's exit code is the tail's").

## Anti-patterns

- Timeline theater (20 timestamps, no causality).
- Blaming the trigger instead of the latent condition (the update didn't break
  the adapter; the missing reapply mechanism did).
- "Action items" assigned to nobody with no fingerprinted issue behind them.
