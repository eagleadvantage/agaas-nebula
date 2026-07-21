# n8n-workflows/

The workflow engine (Layer 3 in [[doctrine/01-architecture.md]]) owns
automations that must live outside any chat session: scheduled jobs, webhook
handlers, event-driven pipelines.

## Why templates, not exports

This kit ships **clean, generic templates** rather than real production
workflow exports. Real n8n exports embed credential references, webhook paths
tied to a specific domain, channel IDs, and business logic -- exactly the
things that must never travel. The templates here show the *pattern*; you
import one, point it at YOUR credentials and surfaces, and adapt.

## The two workhorse patterns

| Template | Pattern |
|---|---|
| `templates/scheduled-digest.template.json` | Schedule Trigger -> build a message in a Code node -> post it to a surface via HTTP. The shape of every "run at 7am and report" loop. |
| `templates/webhook-to-agent.template.json` | Webhook -> route on the payload in a Code node -> respond. The shape of every "something happened, wake the right agent" entry point. |

## How to use

1. In your self-hosted n8n: **Import from File** and pick a template.
2. Replace the placeholder credential and the placeholder URL/host with yours.
3. Register the new workflow in your loop registry (see
   [[doctrine/06-loop-engineering.md]]) so it is monitored.

## The n8n discipline (from the reference stack)

- Structural changes go through n8n's own editor/API; do not hand-edit a live
  workflow's JSON blind.
- Every workflow that acts on the world needs a circuit breaker (rate-limit
  respect, idempotency, a kill condition).
- A returned HTTP 200 is not proof of delivery -- verify the real success
  signal downstream ([[doctrine/06-loop-engineering.md]]).
