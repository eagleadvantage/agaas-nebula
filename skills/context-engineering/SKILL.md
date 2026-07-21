---
name: context-engineering
description: >-
  Manage the agent context window as a living system, not a static prompt. Use
  when context is approaching limits, when agent behavior is degrading
  mid-session, when building workflows that accumulate history across many turns,
  or when diagnosing context failures (poisoning, distraction, confusion, clash).
  Covers scratchpads, memories, compression, isolation, and the four canonical
  context failure modes. This skill is the canonical home for context window
  discipline across the fleet -- it is the layer above memory (stored state) and
  below prompt engineering (single-call instructions).
version: 1.0.0
author: ASA
trigger-phrases:
  - "manage context window"
  - "context pressure"
  - "session degradation"
  - "compression"
  - "context failure modes"
---

# Context Engineering

## What this skill owns exclusively

The discipline of managing what is IN the context window over a session. Not what is stored outside it (that is `agent-memory-patterns`). Not what the first system prompt says (that is `system-prompts`). Not how the agent critiques its own output (that is `metacognition-self-audit`).

Context engineering is making sure the right information reaches the model at the right step, and the wrong information gets out of the way.

## Why this matters here

Our fleet hits context pressure constantly. ASA's subagent protocol in AGENTS.md already encodes part of this ("spawn at 80%, not 105%"). The footer self-audit in SOUL.md encodes part of this (drowsy drift after silence). But the full discipline -- types of context, how to manage each, and the four canonical failure modes -- belongs here.

## Types of context to manage

1. **Instructions** -- system prompt, SKILL.md body, BOOT.md, CHANNEL_BOOTSTRAP.md. Loaded at session start. Owned by `system-prompts` for structure; this skill only cares about load order and total budget.
2. **Knowledge** -- retrieved facts (RAG), daily memory notes, governance docs. Sources live in `memory/`, `MEMORY.md`, `docs/`. Retrieval pattern lives in `rag-anything` and `agent-memory-patterns`.
3. **Tools** -- MCP servers, function schemas, tool descriptions. Quality owned by `tool-schema-design`. Loadout management owned here.
4. **Conversation history** -- inbound messages, prior turns. Hydration pattern owned by `slack-history-boot`.
5. **User preferences** -- things learned about the owner, Annabel, Joel, Nick. Storage in `MEMORY.md` or agent-specific memory files. Retrieval strategy owned by `agent-memory-patterns`.

## The core discipline

Before any complex turn, ask in this order:

1. **What outcome is this turn producing?** State it in one line.
2. **What context does the model genuinely need to produce it?** Not what would be nice to have. What is required.
3. **What can be pruned, summarized, or isolated?** Default to removing, not adding.
4. **Where will information the model doesn't need RIGHT NOW live?** Scratchpad, separate subagent, memory file, or sidecar script output.

This is not prompt engineering. Prompt engineering is static. Context engineering is dynamic across a session.

## Management strategies

### Scratchpad (session-scoped, external)

When the agent needs to track notes during a long task, write them to a file (or `/tmp/scratch-YYYY-MM-DD.md`) rather than keeping them in context. The agent reads back only what the next step needs.

Use for: long multi-step builds, debugging sessions with many hypotheses, iterative research.

### Compression

When context is growing, actively summarize older history. Slack history older than the last 10 turns can be compressed to 3 bullet points. Subagent reports can be compressed to their conclusion + key data points + link to full report file.

Use for: sessions approaching 70% context. By 80%, either compress or spawn a subagent (AGENTS.md rule).

### Isolation via multi-agent

Each subagent has its own context window. The parent holds strategy; the subagent holds tactical detail. See the parallelization protocol in AGENTS.md. The key insight: context per sub-task is cheaper than one swollen context.

### Runtime state objects (containers)

For complex pipelines (ORCHESTRATOR dispatch, AUTOPILOT autonomous loops), keep per-subtask state in JSON files (`state/`, `autopilot-queue/<EPICID>-DISPATCH-META.json`). Each step reads only its relevant slice. The ORCHESTRATOR_STATE.md pattern is this at the workspace level.

### Tool loadout

Do not load every MCP tool every turn. If a subtask is "read a file and summarize," the `read` tool alone is sufficient; do not pull `github__*`, `n8n__*`, or `slack__*` into context. Today this is implicit because tools are filtered by policy; treat the filter as a context-engineering lever, not just a security lever.

## The four context failure modes

Named after Microsoft AI Agents for Beginners Lesson 12; the principle is universal.

### 1. Context Poisoning

**Symptom:** A hallucinated or erroneous fact entered context early and is now being cited as ground truth in later turns. Agent pursues impossible goals.

**Example in our fleet:** A subagent reports that workflow `1wAQYMp0q1OQ1FP6` has "ACTIVE status" when it is actually DRAFT. Parent ASA now plans around a non-existent active workflow.

**Fix:**
- **Validate before persisting.** Before any "state claim" enters MEMORY.md or ORCHESTRATOR_STATE.md, ground-truth it against primary source (n8n API, SSH to server, file system) per the `workflow-debugging` ground-truthing doctrine.
- **Quarantine.** If poisoning is detected mid-session, reset or compact, re-read source-of-truth files, do not carry forward the bad claim.

### 2. Context Distraction

**Symptom:** Context is so large that recent, relevant information gets drowned by older, irrelevant chatter. Model starts repeating mistakes or ignoring direct instructions.

**Example in our fleet:** A 3-hour Slack thread with 50 messages accumulates. At turn 51, ASA misses a critical instruction in turn 48 because turns 1-40 dominate.

**Fix:**
- **Summarize.** At turn 30+, compress turns 1-20 into 5 bullets, keep 21-30 verbatim.
- **Reset on topic change.** When the owner says "new topic" or the conversation surface shifts, compact.
- **Detect silently.** Drowsy drift after silence is a distraction symptom -- the model is anchoring on stale context from before the gap.

### 3. Context Confusion

**Symptom:** Too many tools, too many partially-relevant docs, too many overlapping instructions cause the model to pick the wrong one.

**Example in our fleet:** ASA is asked a SiteOS question with 65 skills in the catalog descriptions loaded. Model picks `messenger-taskflow` when `messenger` was the right pointer, because the descriptions overlap.

**Fix:**
- **Trim tool loadout.** Only load tool schemas relevant to the current surface.
- **RAG over skill catalog.** When skill count grows large enough, use semantic search (via `rag-anything` or embeddings) to retrieve only the top 3-5 relevant SKILL.md bodies, not all of them.
- **Clear description boundaries.** See `skill-creator/references/mece-principle.md` -- MECE at the skill level prevents confusion at the context level.

### 4. Context Clash

**Symptom:** Two instructions in context contradict. Model must choose one; it may choose wrong or oscillate.

**Example in our fleet:** SOUL.md says `haiku` is the brain; a transient instruction earlier in the session said "stay on opus for this block of tasks." Model now has two rules and picks one inconsistently.

**Fix:**
- **Prune on contradict.** When a new instruction contradicts an earlier one, explicitly mark the earlier one as superseded. Do not let both ride.
- **Offload reconciliation.** Use a scratchpad to reason through which rule wins; do not reason in main context where the clash lives.
- **Return to canonical.** Canonical files (SOUL.md, AGENTS.md, SKILL.md) win over transient instructions unless the owner explicitly overrides.

## Context budget heuristics

- **<40% used:** business as usual, no compression needed
- **40-70% used:** trim scratch, stop accumulating peripheral context, start summarizing tangents
- **70-80% used:** compact now or spawn subagents for new complex tasks (AGENTS.md rule)
- **>80%:** you are in the danger zone. No new complex work in-session.
- **>100%:** context was exceeded silently by the runtime. Your next reply may be degraded. Compact immediately.

## Integration points

- **memory loading** -- see `agent-memory-patterns/SKILL.md` for what to pull from storage and when
- **subagent spawn** -- see AGENTS.md Subagent Protocol for when to isolate context into a child session
- **Slack boot** -- see `slack-history-boot/SKILL.md` for the silent history hydration pattern
- **drift detection** -- see `metacognition-self-audit/SKILL.md` for recognizing when context has drifted

## References

- `references/context-failure-playbook.md` -- expanded examples of each failure mode with recovery steps
- Microsoft AI Agents for Beginners, Lesson 12 (external course, distilled here)

## Known Gotchas

See references and operational notes for known limitations.

---

## See Also (Cross-References)

**Context optimization and model routing:**
- [[skills/model-router/SKILL.md]] -- model classification and selection
- [[AGENTS.md#Context threshold (80% is the trigger)]] -- context management rules
