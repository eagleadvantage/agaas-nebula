---
name: apple
description: >-
  Route Apple-platform automation to the correct Apple sub-skill. Use when a task
  involves Apple Notes, Reminders, iMessage, Find My, or related Apple service
  workflows housed under this namespace.
version: 1.0.0
author: ASA
trigger-phrases:
  - "Apple platform automation"
  - "Notes or Reminders"
  - "iMessage workflow"
  - "Find My device"
  - "Apple service routing"
---

## What This Skill Owns Exclusively

[See metadata.owns for the authoritative list]


# Apple Skill Namespace

This directory is a dispatcher skill for Apple sub-skills.

## Sub-skills
- `apple-notes`
- `apple-reminders`
- `imessage`
- `findmy`

Open the relevant sub-skill before acting.

## Known Gotchas

See references and operational notes for known limitations.

---

## See Also (Cross-References)

**macOS and Apple platform integration:**
- [[AGENTS.md#Skills (mandatory recall step)]] -- skill discovery protocol
- [[USER.md#Technology Stack]] -- Mac Mini server environment
