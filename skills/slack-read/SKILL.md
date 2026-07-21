---
name: slack-read
description: >-
  Read-only Slack access for any fleet agent (OpenClaw or Paperclip persona).
  List channels, read recent channel history, read a thread, or search -- to
  gather the context an agent needs before acting. No posting; read-only by design.
version: 1.0.0
author: ASA
trigger-phrases:
  - "read a slack channel"
  - "what was said in #channel"
  - "check slack history for context"
  - "read the thread in slack"
  - "pull slack context before acting"
---

# slack-read -- Read-Only Slack Context for Agents

## What This Skill Owns Exclusively

- agent-slack-read-access (the guaranteed, token-based read path any persona can call)

## Anti-scope

- Posting / sending to Slack -> that is other tooling (e.g. `paperclip_issues.post_slack`,
  messenger slack_poster). This skill NEVER writes.
- Channel/user ID lookup doctrine -> [[slack-workspace-map]] is the source of truth for IDs.
- Session-start history hydration policy -> [[slack-history-boot]].

## Why this exists

Paperclip personas run through the custom gateway adapter, so the shared Slack MCP
tools are not guaranteed to reach every persona's tool surface. This skill is a
self-contained fallback: one Python CLI that uses `SLACK_BOT_TOKEN` directly, so
**every** agent can read Slack for context regardless of MCP wiring. The token is
resolved from `$SLACK_BOT_TOKEN` or, if the shell never sourced it, from
`~/.openclaw/workspace/.env`. The token is never printed.

## Usage

```bash
# list the channels the bot can read (optionally filter by name)
python3 skills/slack-read/bin/slack_read.py list [--match dispatch]

# read a channel's recent history (name or ID; default last 48h)
python3 skills/slack-read/bin/slack_read.py history --channel watcher --hours 72

# read a thread (get the ts from `history`, which marks threaded parents)
python3 skills/slack-read/bin/slack_read.py thread --channel projects --ts 1783350398.362

# search (may require a user token on some workspaces; falls back with a hint)
python3 skills/slack-read/bin/slack_read.py search --query "merge conflict"
```

Add `--json` to any command for machine-readable output.

## When to use it

- Before acting on a task, read the relevant channel (#dispatch, #projects, #watcher,
  the agent's own channel) to learn what is already solved vs still pending.
- To interpret a failure: read the thread around the alert instead of guessing.
- Use [[slack-workspace-map]] to get the right channel/user IDs.

## Guardrails

- Read-only. There is no send path in this tool; do not add one here.
- Do not paste channel contents containing secrets into PRs, issues, or public output.
- The bot only sees channels it is a member of; "channel not found" usually means the
  bot must be invited, not that the name is wrong.
