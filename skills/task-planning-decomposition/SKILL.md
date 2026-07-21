---
name: task-planning-decomposition
description: >-
  Break a complex goal into an ordered set of subtasks with structured output
  before execution. Use wh
version: 1.0.0
author: ASA
trigger-phrases:
  - "break a complex task into subtasks"
  - "plan a multi-step EPIC before execution"
  - "decompose goals for ORCHESTRATOR dispatch"
  - "design parallel vs sequential workflows"
  - "write structured task plans in JSON"
---

## What This Skill Owns Exclusively

- task-decomposition-and-planning
# Task Planning & Decomposition

## What this skill owns exclusively

The discipline of converting a user's goal into an explicit, ordered plan of subtasks BEFORE execution. Not orchestration itself (that is `vibe-orchestrator` / ORCHESTRATOR). Not the EPIC queue mechanism (that is `autopilot`). Not individual task state (that is the per-agent `*-taskflow` skills).

This skill is the thinking step: how to decompose, how to structure the plan, how to decide who runs each piece.

## Why this matters here

ORCHESTRATOR receives EPICs as user goals and must turn them into handler-ready instructions. ASA receives multi-step requests from the owner and must decide whether to execute in-session, spawn subagents, or dispatch to a full EPIC pipeline. AUTOPILOT runs autonomously against goal statements and must re-plan when subtasks fail. In every case, the quality of the decomposition determines the quality of execution.

## The planning decision: do you even need to plan?

Not every request needs a plan. Single-step requests should be executed, not planned.

```
Is this a single action with no branching or dependency?
  YES -> execute directly, no plan
  NO  -> continue

Will I touch more than one tool/file/agent?
  NO  -> execute directly, noting order in-line
  YES -> continue

Are steps independent (can run in parallel)?
  YES -> parallel plan (see AGENTS.md Parallel Execution Protocol)
  NO  -> sequential plan (continue)

Does later work depend on earlier output?
  YES -> dependency plan with explicit handoff
  NO  -> reconsider whether sequential is really needed
```

**Default bias in our fleet is PARALLEL.** Sequential is the exception requiring justification. See AGENTS.md.

## The four decomposition questions

For any task that genuinely needs a plan, answer in this order:

### 1. What is the end state?

State in one sentence what the world looks like when this is done. If you need an "and," you probably have two tasks, not one.

Good: "Annabel has three Instagram draft posts ready for review in #a-company."

Bad: "I build marketing content for Annabel and also fix her website SEO."

### 2. What are the subtasks?

List them. Each subtask must be:
- **Concrete:** has a verb and an object
- **Assignable:** can be given to one agent or one tool
- **Verifiable:** has a pass/fail observable when done

Good subtask: "Draft three Instagram caption variants for the new the-city living room project."

Bad subtask: "Think about Annabel's content strategy."

### 3. What is the order?

For each subtask: does it depend on the output of another?

- No dependency -> parallel candidate
- Depends on output X -> sequential, X first

Draw the dependency as a graph if there are more than 3 subtasks.

### 4. Who runs each subtask?

Map each subtask to the agent or tool most suited:

- Ambient / simple reply -> ASA (haiku)
- Drafting copy for a-company -> coordinator
- Dispatch-ready EPIC -> ORCHESTRATOR
- Document extraction -> MESSENGER
- Lead scoring -> OJU ASA
- Voice call -> VOICE-AGENT
- Personal inbox -> personal-os
- Parallel research -> spawn subagents

Do NOT pre-assign agents in the schema itself (see below). Route by capability class.

## Structured plan output (the pattern)

When the plan is dispatched to another agent or workflow, format it as structured JSON. This lets downstream systems parse and route without re-reading the original goal.

Minimal plan schema (conceptual, language-agnostic):

```json
{
  "goal": "one-sentence end state",
  "subtasks": [
    {
      "id": "subtask-1",
      "description": "verb-object, concrete",
      "capability": "code-agent-backend | code-agent-frontend | openclaw-subagent | etc.",
      "depends_on": [],
      "success_criterion": "what pass looks like"
    },
    {
      "id": "subtask-2",
      "description": "...",
      "capability": "...",
      "depends_on": ["subtask-1"],
      "success_criterion": "..."
    }
  ],
  "is_parallel_eligible": true,
  "budget_cap_usd": 5.00
}
```

In our fleet this is encoded in `schemas/dispatch-meta.schema.json` for ORCHESTRATOR dispatch. The pattern generalizes: any time a plan crosses an agent boundary, structure it.

**Key rule:** Capability is a class (code-agent-backend, openclaw-subagent), NOT a specific tool or model. Capability -> tool is resolved at dispatch time. See `skills/vibe-orchestrator/SKILL.md`.

## Iterative re-planning

Plans are hypotheses. When reality disagrees, re-plan.

Signals that trigger re-plan:
- A subtask failed and not in a way its success criterion anticipated
- New information changed the goal ("actually, make it five variants, not three")
- Cost is tracking above budget
- A dependency assumed to exist does not

Re-plan pattern:
1. Note what invalidated the prior plan (one line).
2. Revise only the affected subtasks, not the whole plan.
3. Carry forward successful subtask outputs as inputs to the revised plan.
4. Log the re-plan decision (brief) so future audits can see why the plan shifted.

Do NOT restart from scratch when a subtask fails. That wastes the progress the earlier subtasks made.

## When decomposition goes wrong (anti-patterns)

- **Over-decomposition.** Splitting a single coherent action into six microsteps that all run in the same tool call. If one LLM call can produce a draft, the plan has one subtask, not six.
- **Under-decomposition.** Treating "build the SiteOS sponsor negotiation module" as one subtask. That is an EPIC, not a subtask.
- **Hidden dependencies.** Writing a "parallel" plan where subtask 2 actually needs subtask 1's output. Either declare the dependency or rewrite subtask 2 to be independent.
- **Agent pre-assignment in the schema.** Writing `"agent": "ORCHESTRATOR"` in a plan locks the capability to a tool. Today ORCHESTRATOR handles orchestration; tomorrow that may change. Always encode capability, not agent.
- **No success criterion.** "Improve the landing page" is not a subtask. "Reduce LCP on landing page below 2.5s" is.

## Integration points

- **vibe-orchestrator/SKILL.md** -- takes a plan and runs it as an EPIC
- **autopilot/SKILL.md** -- takes a plan and runs it autonomously against safety caps
- **orchestrator-taskflow/SKILL.md** -- state management for each plan's lifecycle
- **schemas/dispatch-meta.schema.json** -- canonical schema for plans crossing agent boundaries
- AGENTS.md Parallel Execution Protocol -- when in doubt, plan for parallel

## Simple example

Goal: "Send three Instagram drafts for Annabel's the-city project to #a-company for review."

Decomposition:
1. Pull project photos from `agents/coordinator/projects/the-city-living-room/` (capability: read-file)
2. Draft three caption variants matching coordinator's tone guide (capability: coordinator-draft, depends_on: [1])
3. Post drafts to #a-company with approval-ask (capability: slack-post, depends_on: [2])

Dependencies: 1 -> 2 -> 3. No parallelism possible. Total budget: haiku-class. Success: three drafts visible in #a-company.

That is the minimum viable plan. Write smaller, not bigger.

## References

- Microsoft AI Agents for Beginners, Lesson 7 (external, distilled)
- `schemas/dispatch-meta.schema.json` and `schemas/DISPATCH_META_DOCS.md`

## Known Gotchas

- Parallelization is the default; sequential needs justification
- Task dependencies must be explicit for correctness
- Large decompositions (>20 steps) should be tiered
- Leaf tasks must be atomic (cannot be broken further)

---

## See Also (Cross-References)

**Task planning and parallel execution:**
- [[AGENTS.md#Parallel Execution Protocol]] -- parallelization doctrine
- [[AGENTS.md#Subagent Protocol]] -- subagent spawning rules
