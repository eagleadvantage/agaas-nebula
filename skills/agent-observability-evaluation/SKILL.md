---
name: agent-observability-evaluation
description: >-
  Instrument and evaluate agents and workflows in production. Use when deploying
  a new agent, n8n workflow, or recurring pipeline that will run unattended; when
  diagnosing recurring failures; when tracking cost trends; or when setting up
  success criteria before launch. Covers traces, spans, metrics (latency, cost,
  errors, user feedback, accuracy), offline evaluation (test datasets), and online
  evaluation (live monitoring). The canonical home for "is this agent actually
  working" and "how do I know" across the fleet. Distinct from workflow-debugging
  (reactive diagnosis) -- observability is proactive, debugging is reactive.
version: 1.0.0
author: ASA
trigger-phrases:
  - "instrument an agent"
  - "set up observability"
  - "define success metrics"
  - "track agent cost"
  - "measure agent accuracy"
  - "monitor workflows"
---

# Agent Observability & Evaluation

## What this skill owns exclusively

The discipline of making agent behavior VISIBLE and MEASURABLE during normal operation. Not debugging when something has already broken (that is `workflow-debugging`). Not runaway-loop defense (that is `anti-runaway-loops`). Not model benchmarking (that is `researcher` + model-router benchmarks).

This skill is: traces, spans, metrics, evaluation loops. What to log, what to measure, when to look at it, and how to turn measurement into better agents.

## Why this matters here

Our fleet runs unattended: ORCHESTRATOR dispatch, AUTOPILOT autonomous loops, MESSENGER daemons, personal-os triage, n8n schedules. Every one of these can drift silently if unobserved. Costs can spiral. Errors can cascade. Success rates can degrade across model updates. Without instrumentation, we find out from bills or missed work.

## Two modes: online and offline evaluation

### Offline evaluation

**Question:** Does this agent pass a known-good test suite?

**When:** Before deploying a new workflow, before merging a PR that touches agent behavior, monthly on critical paths.

**How:**
- Curated test cases with known-good outputs (e.g. "classify these 20 emails correctly")
- Run the agent against the fixture, compare to expected
- Pass/fail + cost + latency per case
- Store as `tests/` inside the relevant agent or skill directory

**In our fleet:** RESEARCHER benchmark reports (`skills/model-router/references/benchmarks/`) are offline evaluation. The local-toolcalling benchmark scaffold is offline eval for local models.

### Online evaluation

**Question:** Is the live agent still doing what it was designed to do?

**When:** Continuously, in production.

**How:**
- Log every run with trace + span structure
- Aggregate by day/week
- Alert on trend shifts (cost spike, error rate up, latency up)
- Solicit feedback (emoji reactions, thumbs, explicit flag)

**In our fleet:** n8n execution logs, `ROUTER_AUDIT_LOG.md`, `logs/asa-model-log.md`, known-bugs/known-drifts entries are online eval artifacts.

## The six core metrics

| Metric | What it answers | Where we track it |
|---|---|---|
| Latency | Is the agent fast enough? | n8n execution duration, subagent run timing (AGENTS.md estimate-vs-actual rule) |
| Cost | Is this run economically justified? | Footer on every Slack reply, `logs/asa-model-log.md`, RESEARCHER monthly audit |
| Errors | Is the agent failing? | n8n Error Workflow, known-bugs catalog |
| User feedback | Are humans satisfied? | Slack emoji reactions, explicit flags in threads |
| Implicit feedback | Are users repeating or rephrasing? | Thread length, repeat questions, "actually" / "no" corrections |
| Accuracy | Is the output correct? | Offline test suites, known-good fixtures, sampled manual review |

## Traces and spans (the unit of observability)

A **trace** is one complete agent task from inbound to final output. A **span** is one step inside that trace (an LLM call, a tool invocation, a state write).

In our fleet, trace boundaries are typically:

- n8n workflow execution: one trace per execution, one span per node
- Slack session reply: one trace per user message, spans for each tool call and subagent spawn
- ORCHESTRATOR dispatch: one trace per EPIC, spans for instruction-writing, dispatch, handler run, review, merge
- Subagent run: one trace (with its own nested span tree), linked to parent trace via shared EPIC id or report filename

We do not currently run a dedicated observability platform (Langfuse, Foundry). Our substrate is n8n execution logs + workspace report files + audit logs. That is sufficient for current fleet size. Revisit if volume grows beyond human review capacity.

## The instrumentation contract

Before deploying any new agent or workflow:

1. **Define success.** What counts as a good run? Write it down in the agent's SKILL.md or in the workflow's design doc.
2. **Define the trace shape.** What steps are one-span? Where does one trace end?
3. **Pick the metrics that matter.** Not all six metrics apply to every agent. AMBIENT tasks do not need accuracy metrics if they cannot be wrong; they need latency and cost.
4. **Pick the storage.** n8n execution log? Report file in `reports/`? Audit log? Decide before launch.
5. **Pick the review cadence.** Daily, weekly, monthly. Who reviews? RESEARCHER, ASA, a specific agent owner?
6. **Pick the action threshold.** At what metric shift do you alert a human? Silent drift is not observability; it is theater.

No agent is "launched" without all six answered.

## Cost management strategies

Lifted and adapted from Lesson 10:

- **Smaller models for simpler tasks.** Intent classification, parameter extraction, simple summarization -> nano or local. Reserve sonnet/opus for genuine reasoning. The router encodes this; the audit catches drift.
- **Router model.** The haiku routing brain IS this strategy. A cheap fast model triages so expensive models only run on work that needs them.
- **Caching.** For repetitive queries (e.g. "what is in MEMORY.md for context X"), cache the result instead of re-reading every turn. MEMORY.md is loaded once per session; do not reload mid-session unless edited.
- **Cap per-run cost.** `anti-runaway-loops/SKILL.md` owns this defense for loop workflows. Single-shot agents should still declare a budget in their SKILL.md.

## Integration points

- **workflow-debugging/SKILL.md** -- when observability surfaces a failure, debugging takes over
- **anti-runaway-loops/SKILL.md** -- circuit breakers are a kind of observability (counting attempts, tripping on threshold)
- **model-router/SKILL.md** -- classification decisions are logged as observability data
- **researcher/SKILL.md** -- monthly aggregate analysis of observability data

## Anti-patterns

- **Dashboards nobody reads.** If a metric is not tied to a review cadence and an action threshold, it is noise.
- **Metrics without ground truth.** "99% success rate" is meaningless if "success" was never defined before launch.
- **Cost tracking without cost discipline.** Knowing a workflow cost $200 last month is useless if nothing changes in response. Observability feeds decisions, not reports.
- **Instrumentation added after a failure.** Every failure that observability would have caught earlier is a planning gap. Fix the gap, not just the bug.

## References

- Microsoft AI Agents for Beginners, Lesson 10 (external, distilled)
- n8n execution log patterns: see `skills/n8n/SKILL.md`
- Monthly router audit pattern: see `skills/researcher/SKILL.md`

## Known Gotchas

See references and operational notes for known limitations.

---

## See Also (Cross-References)

**Agent observability and evaluation:**
- [[AGENTS.md#Debugging Doctrine (CRITICAL)]] -- debugging and observability
- [[skills/workflow-debugging/SKILL.md]] -- debugging patterns
