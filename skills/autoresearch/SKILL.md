---
name: autoresearch
description: >-
  Run autonomous goal-directed iteration using the autoresearch pattern. Use when
  a user invokes autoresearch modes, wants iterative improve-and-verify loops, or
  asks for self-driving debugging, planning, shipping, security review, or
  scenario generation.
version: 1.9.12
author: ASA
trigger-phrases:
  - "/autoresearch"
  - "autonomous iteration"
  - "goal-directed debugging"
  - "self-improving loop"
  - "trigger phrase 5"
---

## What This Skill Owns Exclusively

[See metadata.owns for the authoritative list]


# Claude Autoresearch -- Autonomous Goal-directed Iteration

Inspired by Karpathy's autoresearch pattern. The operating loop is always modify, verify, keep or discard, repeat.

## When to activate

Use this skill when the user:
- types `/autoresearch` or any autoresearch subcommand
- asks for bounded autonomous iteration with a goal and metric
- wants iterative debugging, fixing, security review, shipping, planning, reasoning, prediction, or scenario generation
- wants the agent to keep improving until a stop condition is met

## Interactive setup gate

Before any execution phase:
1. Check whether the user supplied the required context inline.
2. If required context is missing, ask the missing setup questions first.
3. Do not start the loop until the setup gate is satisfied.

## Core loop

1. Restate the goal, scope, metric, and stopping condition.
2. Make the smallest promising change.
3. Verify with explicit evidence.
4. Keep the change only if it improves the target metric or satisfies the constraint.
5. Repeat until the bounded iteration cap, success condition, plateau rule, or human stop signal is reached.

## Available modes

- `/autoresearch`
- `/autoresearch:plan`
- `/autoresearch:debug`
- `/autoresearch:fix`
- `/autoresearch:security`
- `/autoresearch:ship`
- `/autoresearch:scenario`
- `/autoresearch:predict`
- `/autoresearch:learn`
- `/autoresearch:reason`

Read `references/subcommand-reference.md` when a specific subcommand is invoked or when you need its exact workflow and examples.

## Critical rules

- No execution before setup is complete.
- No unverifiable claims of improvement.
- No hidden retries or silent scope expansion.
- Prefer small deltas over sweeping rewrites.
- Surface blockers quickly when they affect the loop outcome.

## Known Gotchas

See references and operational notes for known limitations.

---

## See Also (Cross-References)

**Automated research and evidence gathering:**
- [[skills/exa/SKILL.md]] -- web search patterns
- [[AGENTS.md#Model Router Protocol]] -- research task classification
