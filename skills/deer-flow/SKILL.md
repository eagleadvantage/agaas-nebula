---
name: deer-flow
description: >-
  Super-agent harness that orchestrates sub-agents, memory, and sandboxes for
  long-horizon tasks. Use when a task is too complex for a single agent, requires
  parallel sub-agent execution, needs persistent memory across steps, or involves
  multi-step research + code + document generation pipelines. Triggers on phrases
  like "orchestrate agents", "multi-agent pipeline", "long-horizon task", "spawn
  sub-agents", "complex research pipeline", or "coordinate multiple agents".
  Primary users: ORCHESTRATOR (orchestrating EPIC execution), AUTOPILOT (complex autonomous
  task loops), WATCHER (capability evolution pipelines).
version: 1.0.0
author: ASA
trigger-phrases:
  - "orchestrate agents"
  - "multi-agent pipeline"
  - "long-horizon task"
  - "spawn sub-agents"
  - "complex research pipeline"
  - "coordinate multiple agents"
  - "deer-flow"
---

# DeerFlow

ByteDance's open-source super-agent harness. Orchestrates sub-agents, memory, and sandboxes for long-horizon tasks. Powered by LangGraph. Integrates with Slack, Telegram, and other IM channels. 65.9k stars.

## Deployment (Linux/Docker recommended)

```bash
git clone https://github.com/bytedance/deer-flow.git
cd deer-flow

# Development (local, 4 vCPU / 8 GB RAM minimum)
make setup
make dev

# Docker development (recommended)
make docker-init
make docker-start

# Production (8 vCPU / 16 GB RAM / 40 GB SSD)
make up
```

> **macOS note:** macOS is a development/evaluation environment only. For persistent server, use Linux + Docker.

## Configuration

Copy and edit the environment file:
```bash
cp .env.example .env
```

Key env vars:
```bash
OPENAI_API_KEY=...
ANTHROPIC_API_KEY=...
LANGSMITH_API_KEY=...  # optional, for tracing
```

## MCP Server Configuration

Edit `extensions_config.json` to add MCP servers:

```json
{
  "mcpServers": {
    "filesystem": {
      "enabled": true,
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "~/.openclaw/workspace"]
    },
    "github": {
      "enabled": true,
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {"GITHUB_TOKEN": "$GITHUB_TOKEN"}
    }
  }
}
```

## Chat Commands

| Command | What it does |
|---|---|
| `/new` | Start a new task |
| `/status` | Check current task status |
| `/models` | List available models |
| `/memory` | View/manage persistent memory |
| `/help` | Full command reference |

## Slack Integration

DeerFlow integrates natively with Slack. Configure in `.env`:
```bash
SLACK_BOT_TOKEN=...
SLACK_APP_TOKEN=...
```

> **Important:** When running in Docker Compose, IM channels execute inside the gateway container. Do not point channel config to `localhost` — use the Docker service name.

## Agent-Specific Use Cases

### ORCHESTRATOR (EPIC Orchestration)
Use DeerFlow to orchestrate complex EPICs that require multiple sub-agents working in parallel. ORCHESTRATOR dispatches the EPIC to DeerFlow, which spawns and coordinates the sub-agents.

### AUTOPILOT (Autonomous Task Loops)
Use DeerFlow for overnight tasks that require research + code + documentation in sequence. DeerFlow's persistent memory ensures context is maintained across steps.

### WATCHER (Capability Evolution)
Use DeerFlow to run capability evaluation pipelines — research a new tool, test it, document findings, and propose integration.

## Blast Radius

**Upstream:** Docker, Node.js ≥18, Python ≥3.11. OpenAI/Anthropic API keys.

**Downstream:** DeerFlow spawns sub-agents that can write files, call APIs, and execute code. **High blast radius** — always run in a sandboxed environment for untrusted tasks. Never give DeerFlow write access to production systems without explicit approval from the owner.

**Cost:** Orchestration overhead + sub-agent model calls. Can be expensive for long-horizon tasks — set budget limits in `.env`.

## Meta-Tool Review

1. DeerFlow is overkill for simple tasks. Use it only when a task genuinely requires multi-agent coordination.
2. Always set `max_iterations` and budget limits before starting a long-horizon task.
3. Use LangSmith/Langfuse tracing for observability — required for debugging multi-agent failures.
4. DeerFlow 2.0 shares no code with v1 — do not apply v1 knowledge to v2.

## Known Gotchas

- DeerFlow 2.0 is a ground-up rewrite — v1 docs/configs are incompatible.
- Linux + Docker is the only supported production deployment target.
- Docker Compose IM channels must use service names, not localhost.
- Minimum 8 vCPU / 16 GB RAM for production. macOS is dev/eval only.

## See Also

- [[skills/n8n/SKILL.md]] — for simpler workflow orchestration (use n8n before DeerFlow)
- [[skills/autopilot/SKILL.md]] — autonomous execution loops
- [[skills/orchestrator-taskflow/SKILL.md]] — EPIC orchestration patterns
- [[skills/security/SKILL.md]] — MANDATORY before running DeerFlow on any external task

## Verified Install (2026-05-07)
- **Repo**: `~/tools/deer-flow`
- **Config**: `~/tools/deer-flow/config.yaml` (from config.example.yaml)
- **Docker**: v29.4.0 (OrbStack) 
- **Launch**: `cd ~/tools/deer-flow && make docker-start`
