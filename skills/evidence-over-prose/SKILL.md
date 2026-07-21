---
name: evidence-over-prose
description: >-
  Trust recorded ground truth over self-reports -- agents parrot stale docs,
  models hallucinate their own names, wrappers misjudge success. Use when
  auditing agent behavior, verifying claims, or writing anything other agents
  will read as fact.
version: 1.0.0
author: ASA (principal-engineer handoff, 2026-07-06)
trigger-phrases:
  - "verify what model/tool actually ran"
  - "is this footer/report accurate"
  - "audit agent behavior"
  - "prose drift"
---

## What This Skill Owns Exclusively

- ground-truth-verification-doctrine
- prose-drift-prevention

# Evidence Over Prose

## The founding incident (Drift #19)

Agents reported running "haiku" in their footers for weeks. Session stores proved
they ran doctrine deepseek the whole time -- the models were PARROTING stale
model ids from three prose sites in SKILL.md/AGENTS.md. The fleet now has a rule:
**model ids live in ONE config file; prose points at it; footers copy from the
JSON read this session or are omitted.**

## Where ground truth lives (check these, not the narration)

| Claim | Ground truth |
|---|---|
| "ran on model X" | run `usageJson.model` / session store, never the footer |
| "command succeeded" | the RESULT (dest exists, non-empty, parses) -- exit codes mislead both directions |
| "the PR merged" | `gh pr view --json state` -- not the bot message saying so |
| "the workflow ran" | execution list / ledger entries -- webhooks can 202 and vanish |
| "the config says" | read the file NOW -- memory of a config is prose |
| "that path/flag exists" | `ls` / `--help` it -- especially before writing docs |

## Rules for WRITING (you are someone else's prose)

1. Never embed a fact that a config already owns -- link/point instead. Every
   copied value is a future lie.
2. Date your claims ("as of 2026-07-06") so staleness is detectable.
3. When documenting behavior, paste the evidence (command + output), not your
   summary of it.
4. If you must state something unverified, mark it "UNVERIFIED" -- an honest gap
   outranks a confident guess that another agent will act on.
