---
name: channel-routing
description: >-
  The canonical architecture for how Slack channels map to agent identities and
  boot sequences. Use when creating a new channel, modifying an existing channel's
  routing, or debugging why an agent booted with the wrong identity.
version: 1.0.0
author: ASA
trigger-phrases:
  - "channel routing"
---

# Channel Routing Architecture

This skill documents the **Sustainable Channel Bootstrap Architecture**. It defines how an incoming Slack message is routed to the correct agent identity and boot sequence.

If you are creating a new channel or modifying an existing one, you MUST follow this architecture. The previous plaintext routing table caused a fleet-wide nuclear reset due to silent corruption.

## The Three-Layer Architecture

Channel routing is governed by three layers:
1. The Source of Truth (`config/routing.json`)
2. The Boot Sequence (`CHANNEL_BOOTSTRAP.md`)
3. The Canary Line

See [[`references/architecture.md`]] for the detailed doctrine on each of these layers.

## How to Create a New Channel Route

When the owner asks you to set up a new channel for a specific agent, follow these steps:

1. **Create the Bootstrap:** Create `skills/[agent]/CHANNEL_BOOTSTRAP.md` following the template in `skills/skill-creator/SKILL.md`. Ensure it uses the Option C lazy loading table.
2. **Update Routing:** Run `python3 tools/routing_edit.py` to add the new channel mapping to `config/routing.json`.
3. **Validate:** Run `python3 tools/validate_bootstrap.py` to ensure the routing is clean.
4. **Commit:** Commit the new bootstrap and the updated `routing.json`.

## Integration with Agent Router

This skill governs *static channel routing* (what happens when a session boots in a specific channel). 
For *dynamic identity switching* (what happens when an agent needs to hand off a task mid-session), see `skills/agent-router/SKILL.md`.

## See Also
- `skills/skill-creator/SKILL.md` - For the exact template of a compliant `CHANNEL_BOOTSTRAP.md`
- `skills/metacognition-agent-loop/SKILL.md` - For the execution discipline required after boot
- `skills/skill-index/BASE_SKILLS.md` - The universal skills loaded by all bootstraps
- `skills/slack-workspace-map/SKILL.md` - Ground-truth source of all Slack channel IDs, user IDs, and bot IDs. Use this to resolve any ID before routing — never hardcode or guess.
