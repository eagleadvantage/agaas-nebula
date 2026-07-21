---
name: model-routing-operations
description: >-
  Operate (not just believe in) the model-routing doctrine: change fleet models,
  add class-pinned personas, keep ids out of prose, pass the hourly audit. Use
  when changing any agent's model, adding router classes, or debugging "wrong
  model ran."
version: 1.0.0
author: ASA (principal-engineer handoff, 2026-07-06)
trigger-phrases:
  - "change the model an agent runs on"
  - "add a router class / class pin"
  - "wrong model executed"
  - "model doctrine audit failing"
---

## What This Skill Owns Exclusively

- model-change-operational-chain
- class-pin-mechanics

# Model Routing: Operations

(`model-router` owns the doctrine and class definitions; THIS skill owns how to
change things without breaking the fleet.)

## The three mechanisms that actually control runtime models

A Paperclip/gateway run executes on its agent's model, period -- in-run "class
switching" is prose (Drift-19). Model-correctness therefore comes ONLY from:
1. **defaults** (`openclaw.json agents.defaults.model.primary` == router GLOBAL),
2. **class pins** (router class declares `agents: [...]`; those agents MUST be
   pinned to the class primary -- audit enforces BOTH directions),
3. **per-task injection** where a wrapper launches the tool (autopilot-queue handlers
   pass the router-selected model into aider).

## Changing a model (the chain -- skip a link and you get silent fallback)

1. Edit `skills/model-router/router-config.json` -- **the REAL file. `config/
   router-config.json` is a SYMLINK; `git add` on the symlink stages nothing
   and your change silently misses the PR** (burned PR #243).
2. Write the WHY into `_evidence` (see first-principles-decisions).
3. Model id form: OpenRouter-routed ids need the `openrouter/` prefix
   (`openrouter/deepseek/...`); direct-vendor ids bare (`anthropic/claude-...`).
   Verify with `openclaw models list` -- an unresolvable id = silent fallback.
4. Ensure the id is in `agents.defaults.models` (allowlist) + a provider serves it.
5. Apply pins to `openclaw.json` (backup first) + `launchctl kickstart -k
   gui/$(id -u)/ai.openclaw.gateway` (defaults read at startup). NOTE: kickstart
   KILLS in-flight runs -- expect recovery noise; time it accordingly.
6. Run `tools/model-doctrine-audit.py` -- exit 0 or you're not done.
7. Verify EMPIRICALLY: next run's `usageJson.model` (evidence-over-prose).

## Standing rules

- Zero model ids in prose/docs/footers -- point at the config.
- Vendor-direct: direct key => direct API; aggregator for keyless vendors and
  fallback slots only (audit flags violations on primaries).
- Sticky session `/model` overrides survive /new and defeat routing -- the audit
  strips them (`--fix`).
- HEARTBEAT class: fast CLOUD models only, never local (local inference stalls
  and times out the gateway on this hardware).
