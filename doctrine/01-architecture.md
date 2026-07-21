# 01 -- Architecture: The Three Layers (all swappable)

A mature agentic OS in this pattern has three layers. You do NOT need all of
them on day one -- add each only when the system strains without it. The
products named are the reference implementation; the **pattern** is what
matters, and any equivalent substitutes.

```
                 ┌─────────────────────────────────────────┐
   human  <───>  │  GATEWAY / RUNTIME                       │
  (chat,         │  routes inbound -> right agent persona   │
  approvals)     │  holds each agent's model chain          │
                 └───────────────┬─────────────────────────┘
                                 │ approved intentions
                 ┌───────────────▼─────────────────────────┐
                 │  WORK / TASK BOARD                       │
                 │  tracked, one-at-a-time execution        │
                 │  with proof-of-work                      │
                 └───────────────┬─────────────────────────┘
                                 │ scheduled + event-driven
                 ┌───────────────▼─────────────────────────┐
                 │  WORKFLOW ENGINE                         │
                 │  automations that outlive any one chat   │
                 └─────────────────────────────────────────┘
```

## Layer 1 -- Gateway / Runtime

The front door. It receives messages (from chat, webhooks, schedules), decides
**which agent persona** should handle each, and runs that persona with its
configured model chain. Reference stack: an **OpenClaw-style gateway** in front
of a **Hermes-style agent runtime**. Substitute anything that can (a) map an
inbound surface to a persona and (b) run that persona against a chosen model.

Key idea: **an agent is a persona + a boot file + a model chain + a home
surface**, not a hardcoded program. See [[doctrine/03-agent-design.md]].

## Layer 2 -- Work / Task Board

Chat is ephemeral; real work needs tracking. A task board turns an approved
intention into a unit of work that is executed **one at a time**, produces
**proof** it happened, and cannot silently vanish. Reference: a Workboard-style
SQLite-backed board. This is where "the human approved X" becomes "X was done,
here is the receipt."

Why one-at-a-time matters: concurrency without coordination is how you get
double-executed actions. A single executor with a lock is boring and correct.

## Layer 3 -- Workflow Engine

Some automations must live outside any chat session: run at 6am, fire on a
webhook, poll an API every 5 minutes. A workflow engine (n8n-style, self-hosted)
owns these. Reference stack keeps structural workflow changes going through the
engine's own tooling and treats hand-editing a live workflow as dangerous.

## What to build when

| Phase | Layers you actually need |
|---|---|
| Vibe -> AgaaS | Often just a script + a model call + a place to print output. Maybe a thin runtime. |
| Let there be order | Add the gateway (personas + routing) and a task board once you have more than one agent or more than one kind of job. |
| Loop engineering | Add the workflow engine + a monitoring layer once you have scheduled/event-driven loops that must survive without you watching. |

## The cross-cutting layer: monitoring

Independent of the three, once you have loops you need a **registry** of every
scheduled job, daemon, and webhook, plus a health check that reads it. A job
not in the registry is a job nobody is watching. See
[[doctrine/06-loop-engineering.md]].

## The non-negotiable: everything is configuration

No layer hardcodes a vendor. Models are config ([[doctrine/02-model-router.md]]).
Agents are boot files ([[doctrine/03-agent-design.md]]). The gateway routes by a
table, not by `if agent == "..."`. This is what lets your friend run the exact
same architecture with local Ollama models and completely different agent names.
