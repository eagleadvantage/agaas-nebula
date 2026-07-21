---
name: slack-post
description: >-
  Governed Slack POST for any fleet agent (incl. Paperclip personas). Routes
  through the sanctioned n8n `asa-tool-post-to-slack` webhook so every agent post
  is auditable. The write counterpart to the read-only slack-read skill.
version: 1.0.0
author: ASA
trigger-phrases:
  - "post an update to slack"
  - "let the team know in slack"
  - "post my status to a channel"
  - "announce this in slack"
  - "send a slack update"
---

# slack-post -- Governed Slack Posting for Agents

## What This Skill Owns Exclusively

- agent-slack-post-path (the single sanctioned write pipe any persona can call)

## Anti-scope

- Reading Slack -> [[slack-read]] (read-only).
- Channel/user ID lookup -> [[slack-workspace-map]].
- The PR-announcement REQUIREMENT itself -> AGENTS.md hard gate (this skill is only
  the mechanism used to satisfy it).

## Why webhook, not raw token

Posting is outward-facing, so it goes through ONE auditable pipe: the existing n8n
webhook `asa-tool-post-to-slack` (`{"channel": "<name>", "message": "<text>"}`).
This keeps agent posts consistent with the PR-announcement doctrine and avoids
scattering raw `chat.postMessage` calls. Do NOT add a direct-token send path here.

## Usage

```bash
# post an update (channel by NAME; the webhook resolves it to an ID)
python3 skills/slack-post/bin/slack_post.py --channel dispatch --message "EPIC-42 handed off to review."

# message from stdin (for multi-line / generated text)
some_command | python3 skills/slack-post/bin/slack_post.py --channel projects
```

Endpoint resolves from `$N8N_BASE_URL` / `$N8N_INSTANCE_URL` (default
`http://localhost:5678`, public fallback `https://<YOUR_N8N_HOST>`).

## When to use it

- Agent status updates, "done"/handoff notes, escalations that a human should see.
- Anywhere a workspace skill or workflow already calls for a Slack post.
- To satisfy the PR-announcement hard gate: post to `#projects` after `gh pr create`.

## Guardrails

- Be deliberate -- posts are visible to the team. No chatter, no per-step narration.
- Refuses empty messages and refuses to send anything matching a secret/credential
  pattern (tokens, keys, private-key blocks). Never paste secrets into Slack.
- Post to the RIGHT channel (use [[slack-workspace-map]]); ops noise goes to
  #dispatch/#dispatch-pulse, PR/EPIC news to #projects, proposals to #watcher.
- If the webhook is unreachable (n8n down / kill-switch), the tool reports FAILED --
  do not fall back to a raw token; surface the failure instead.
