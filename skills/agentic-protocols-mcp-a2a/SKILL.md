---
name: agentic-protocols-mcp-a2a
description: >-
  Work with agentic protocols -- Model Context Protocol (MCP) and Agent-to-Agent
  (A2A) -- when building, consuming, or integrating external agent capabilities.
  Use when connecting an agent to an MCP server (like our n8n MCP at
  localhost:5678/mcp-server/http), when exposing capabilities as an MCP server,
  when thinking about how agents across organizations should communicate, or when
  designing agent-to-agent handoffs. Covers MCP core (tools, resources, prompts),
  A2A core (agent card, executor, artifact, event queue), and how both fit our
  fleet architecture. The canonical home for "how do agents talk to tools and to
  each other at the protocol level" in this workspace.
version: 1.0.0
author: ASA
trigger-phrases:
  - "consume MCP server"
  - "understand model context protocol"
  - "design A2A integration"
  - "expose agent capabilities"
  - "cross-agent communication"
---

# Agentic Protocols: MCP and A2A

## What this skill owns exclusively

The agent-facing understanding of Model Context Protocol (MCP) and Agent-to-Agent (A2A) protocols. How to consume them, how to expose them, and how they map onto our existing fleet.

Not the implementation of specific MCP servers we use (that is covered in the relevant tool's skill, e.g. `skills/n8n/SKILL.md` for the n8n MCP server). Not individual tool design (that is `tool-schema-design`). Not multi-agent coordination at the business-logic level (that is `vibe-orchestrator`).

## Why this matters here

We consume MCP daily. The n8n MCP server at `http://localhost:5678/mcp-server/http` is how OpenClaw discovers and invokes n8n workflow tools. OpenClaw itself surfaces tools via MCP-shaped primitives. When we understand MCP, we make better decisions about tool organization, security boundaries, and integration.

A2A is less common for us today (our fleet is mostly intra-workspace), but as Eagle Advantage and SiteOS mature, we will increasingly need cross-organizational agent communication -- that is A2A's problem space.

## Model Context Protocol (MCP)

### Core architecture

MCP uses a client-server model:

- **Host** -- the LLM application (e.g., OpenClaw, VSCode, Claude Desktop) that starts connections
- **Client** -- the component inside the host that maintains a one-to-one connection with each server
- **Server** -- a lightweight program that exposes capabilities in a standard way

### Three MCP primitives

1. **Tools** -- callable actions (e.g., "run this n8n workflow," "get weather," "send a Slack message"). Each tool has a name, description, and input/output schema.
2. **Resources** -- read-only data items (files, database rows, log files). The server offers them; the client retrieves on demand.
3. **Prompts** -- predefined templates the server can offer for common workflows.

### What MCP gives us over raw APIs

- **Dynamic discovery.** The client asks the server "what tools do you have?" -- no hard-coded integrations.
- **LLM interoperability.** Switch the underlying model without rewiring tool access.
- **Standardized auth.** One auth pattern across many servers instead of N bespoke API key schemes.
- **Integrate once.** A tool added to the server is automatically available to every client that connects.

### How we use MCP today

- **n8n MCP server** (`http://localhost:5678/mcp-server/http`) -- OpenClaw's n8n tools (`n8n__search_workflows`, `n8n__create_workflow_from_code`, etc.) come from this server. Auth is Bearer via `N8N_API_KEY` in `.env`.
- **OpenClaw tool surface** -- the tools listed in the system prompt (read, write, edit, exec, slack, github, etc.) are surfaced MCP-style by OpenClaw's runtime.
- **Filesystem and memory tools** -- exposed as MCP-shaped primitives (`filesystem__*`, `memory__*`).

### Consuming an MCP server (pattern)

1. Configure the server URL and auth in the host's MCP config.
2. Host connects, discovers tools.
3. On a user request, the LLM sees tool names + descriptions in context.
4. LLM picks a tool, passes arguments.
5. Host invokes the tool via MCP, returns the result.

See `skills/n8n/SKILL.md` for the specific n8n MCP configuration pattern ("MCP-First, Not Raw REST" section in AGENTS.md is canonical).

### Exposing an MCP server (when we would)

If a fleet agent develops a reusable capability that other agents or external clients should consume, wrapping it as an MCP server is the standard pattern. We do not have custom MCP servers beyond what n8n provides today; if one is proposed, design must cover:

- Discovery (tool names, descriptions, schemas)
- Auth (Bearer token, OAuth, or mTLS)
- Resource boundaries (what data is exposed, what is not)
- Rate limiting and cost caps

## Agent-to-Agent Protocol (A2A)

### Core concept

A2A is the protocol for agents in DIFFERENT organizations or tech stacks to collaborate on a shared task. MCP connects an agent to tools; A2A connects one agent to another agent.

### Four A2A components

1. **Agent Card** -- the "business card" of an agent. Contains:
   - Name
   - Description of general tasks
   - List of specific skills (when and why to call this agent)
   - Endpoint URL
   - Version and capabilities (streaming, push notifications, etc.)

2. **Agent Executor** -- the component that receives a task from another agent, passes context to its own LLM, and executes using internal tools.

3. **Artifact** -- the output of a remote agent's work, returned to the requesting agent. Contains result, description of what was completed, and text context.

4. **Event Queue** -- handles long-running task updates so connections do not drop during extended work.

### Why A2A matters

- **Cross-vendor collaboration.** An Eagle Advantage lead-scoring agent built by us can cooperate with a lender's credit-decision agent built by a different company.
- **Model flexibility per agent.** Each agent picks its own LLM; A2A does not force a shared model.
- **Built-in auth.** The protocol has auth baked in, not bolted on.

### A2A vs our fleet today

Our fleet is currently intra-workspace (ASA, ORCHESTRATOR, coordinator, etc. all share one filesystem and one agent runtime). We do not need A2A for intra-fleet coordination -- that is handled by:

- `vibe-orchestrator` / ORCHESTRATOR dispatch for structured EPIC handoff
- Slack channel routing per BOOTSTRAP.md for conversational handoff
- Subagent spawning for context-isolated work

**When A2A becomes relevant:**
- Exposing an Eagle Advantage agent for external contractors to query
- Integrating with a third-party clinical research agent on behalf of a-company
- Wrapping VOICE-AGENT voice capabilities for external caller systems

At that point, this skill will be the starting point; implementation details will go into a dedicated skill (e.g., `eagle-advantage-a2a`).

## NLWeb (briefly)

NLWeb brings natural-language interfaces to websites. Each NLWeb instance is ALSO an MCP server, so AI agents can query the site's content directly.

In our fleet: **not currently in use.** Future application: Acme Co or a-company websites could expose NLWeb so AI agents discover inventory, availability, or content without scraping. This is speculative -- do not build unless the owner requests it.

## Decision guide: MCP or A2A or neither?

```
Is this about an agent using an external tool or data source?
  YES -> MCP (wrap as tool on an MCP server, consume from client)

Is this about one agent invoking ANOTHER AGENT's reasoning?
  YES -> A2A (if cross-organization) or direct orchestration (if intra-fleet)

Is this about giving a website a natural-language surface for agents?
  YES -> NLWeb (speculative, get approval first)

Is this intra-fleet coordination?
  YES -> use vibe-orchestrator, not a new protocol
```

## Integration points

- **skills/n8n/SKILL.md** -- n8n MCP server specifics
- **tool-schema-design/SKILL.md** -- how to write MCP tool descriptions agents can actually use
- **vibe-orchestrator/SKILL.md** -- intra-fleet orchestration that does not need A2A
- **security/SKILL.md** -- MCP auth and tool-trust boundaries
- AGENTS.md "MCP-First, Not Raw REST" -- fleet doctrine

## Anti-patterns

- **Calling raw n8n REST when MCP would do.** AGENTS.md mandates MCP-first. Raw REST is for cases MCP does not cover.
- **Pre-emptive A2A design for intra-fleet work.** Do not build A2A between ASA and ORCHESTRATOR when they share a runtime. Over-engineering.
- **Exposing MCP tools without auth.** Even on localhost, tools that write to state should require tokens. Assume MCP servers are discoverable.
- **Treating MCP tool descriptions as internal docs.** The LLM reads them to decide invocation. Write them FOR the LLM, not for human readers. See `tool-schema-design/SKILL.md`.

## References

- Microsoft AI Agents for Beginners, Lesson 11 (external, distilled)
- MCP spec: https://modelcontextprotocol.io
- A2A overview: https://google.github.io/A2A

## Known Gotchas

See references and operational notes for known limitations.

---

## See Also (Cross-References)

**MCP and agentic protocols:**
- [[AGENTS.md#Session Startup (HARD GATES)]] -- bootstrap protocol
- [[BOOTSTRAP.md]] -- startup gates
- [[skills/orchestrator-mcp/SKILL.md]] -- a concrete self-hosted MCP server (n8n MCP Trigger) in production
