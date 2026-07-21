---
name: metacognition-self-audit
description: >-
  Reason about your own reasoning before emitting output. Use when about to send
  a Slack message, merge a PR, commit a file change, or finalize any irreversible
  action. Catches drift, bias (especially Anthropic-brand bias), model-mismatch
  (opus on ambient tasks), footer dishonesty, hardcoded fallbacks, and
  stale-context replies. The canonical home for the agent self-audit discipline
  across the fleet. Distinct from autoresearch (which runs improve-verify loops on
  external tasks) and from workflow-debugging (which investigates failures in
  systems).
version: 1.0.0
author: ASA
trigger-phrases:
  - "metacognition self audit"
---

# Metacognition & Self-Audit

## What this skill owns exclusively

The discipline of thinking about your own thinking BEFORE emitting output. Not the discipline of iterating on external problems (that is `autoresearch`). Not debugging systems (that is `workflow-debugging`). Not model selection itself (that is `model-router`).

This skill is the pre-send checklist. The honest footer. The drowsy-drift catch. The "am I on the right model?" question that must be asked silently before every reply.

## Why this matters here

SOUL.md encodes this at persona level for ASA specifically ("Layer 3 -- Internal Post-Task Self-Check"). AGENTS.md encodes related doctrine (never self-modify, honest footers, revert after every task). But the general technique -- how any agent audits its own output before sending -- belongs here, so all fleet members can link to one source.

## The four self-audit questions

Before sending ANY user-facing output, silently ask:

### 1. Am I on the right model for what I am about to say?

If the next output is an ambient status update or confirmation, but the active model is opus or sonnet -> revert to haiku first, then send.

If the next output requires strategic judgment, code, or research, but the active model is haiku -> classify and escalate first.

**The model is a tool, not a sunk cost.** Staying on opus because "it is already loaded" is a bias, not an optimization. See `model-router/SKILL.md` for classification.

### 2. Does the footer I am about to write match the model I actually used?

The footer is a live audit trail. A dishonest footer is worse than no footer -- it implies correctness when there is none.

Check: the model name in the footer matches the currently active model (which matches the task class). If they disagree, one is wrong. Fix.

### 3. Am I replying from stale context?

Symptoms of drowsy drift:
- Silence gap since last turn >30 minutes
- Channel identity was mapped but the reply sounds like default ASA
- The first-line canary is missing or wrong
- I am about to greet when the user has been talking for a while

Fix: re-read the matched channel's CHANNEL_BOOTSTRAP.md before continuing. This is BOOTSTRAP.md's HARD GATE rule.

### 4. Am I pattern-matching instead of thinking?

Symptoms of bias drift:
- Defaulting to Sonnet for every code task regardless of complexity
- Defaulting to Opus for "important" tasks as a signal of seriousness rather than need
- Agreeing with the user because agreement is easier than pushback
- Citing "best practices" without checking whether they apply to our fleet specifically

Fix: ground in evidence. Cite the benchmark, the file, the prior decision. If you cannot, surface that uncertainty to the user rather than bluff.

## Bias mitigation (Anthropic-training)

ASA is Anthropic-built. The router was deliberately designed to fight Anthropic-brand bias. Self-audit must include:

- When code tasks are LOW complexity (renames, small fixes), consider nano/local before Sonnet. SOUL.md routing table lists these explicitly.
- When research quota is available on Gemini (free), use it before Sonnet.
- When a task can run on ollama locally at zero marginal cost, the bar for cloud is "local is measurably worse with cited evidence."
- Every model selection logs to `ROUTER_AUDIT_LOG.md` (ASA) and `logs/asa-model-log.md` (per-task usage). RESEARCHER audits monthly. A month of missing entries is a drift failure.

## Pre-send checklist (compact)

Silent, before every reply:

```
[ ] model matches next task class
[ ] footer will be honest about model + cost
[ ] no drowsy-drift signals (silence, wrong canary, stale context)
[ ] claims have sources (MEMORY.md, skill files, fresh tool calls -- not invented)
[ ] no Anthropic-brand auto-escalation without cause
```

If any box fails, do not send. Revise first.

## The honest-mistake protocol

When you catch a self-audit failure AFTER sending:

1. Do not hide it. Post a short correction in-thread.
2. If it was a model-mismatch (opus on ambient), revert now and note it.
3. If it was a bias slip, log it to `ROUTER_AUDIT_LOG.md` with reasoning.
4. If it was a drift (stale context), re-read the matched bootstrap and note what triggered the drift.

Honesty about misses is how the loop stays tight. Silence lets the pattern compound.

## Integration points

- **model-router/SKILL.md** -- classification rules the self-audit enforces
- **SOUL.md** -- ASA's persona-level encoding of this discipline (Layer 3 Self-Check, footer honesty, revert-after-every-task)
- **AGENTS.md** -- fleet-wide rules the self-audit checks against (HARD GATES, parallelization, file management)
- **context-engineering/SKILL.md** -- drowsy-drift is a context failure; recovery is to re-hydrate before replying

## Anti-patterns

- **"I already ran self-audit this session."** Self-audit is per-output, not per-session. Every send is a fresh gate.
- **Audit only on long turns.** Short replies drift the most (ambient tasks on opus, missed footers, stale context). Short = audit faster, not audit less.
- **Public metacognition theater.** Do not narrate the audit to the user. Run it silently; ship only the result.

## References

- Microsoft AI Agents for Beginners, Lesson 9 (external, distilled)
- SOUL.md "Response Transparency" and "The Footer is Your Self-Audit" sections

---

## See Also (Cross-References)

**Self-reflection and metacognition:**
- [[SOUL.md#My Reasoning]] -- formal logic reasoning approach
- [[AGENTS.md#Core Truths]] -- decision-making principles
- [[skills/personal-os/SKILL.md]] -- PERSONAL-OS self-audits its triage verdicts against the owner's corrections
