---
name: agent-memory-patterns
description: >-
  Choose the right memory type and storage pattern for an agent task. Use when
  designing how an agent persists information across turns, sessions, or
  deployments -- working memory for a single task, short-term memory for a
  session, long-term memory for persistence, persona memory for identity, episodic
  memory for what was tried and what worked, entity memory for
  people/places/things, or structured RAG for queryable knowledge. This skill is
  the canonical home for memory architecture decisions across the fleet.
  Complements but does not duplicate context-engineering (which manages what is IN
  the context window) or system-prompts (which defines persona via files).
version: 1.0.0
author: ASA
trigger-phrases:
  - "design agent memory"
  - "choose memory type"
  - "plan persistence strategy"
  - "multi-session memory"
  - "RAG for knowledge"
  - "episodic memory"
---

# Agent Memory Patterns

## What this skill owns exclusively

Memory ARCHITECTURE for agents in our fleet: the types of memory, when to use each, how to store and retrieve them, and the canonical storage locations.

- NOT the content of specific memory files (that lives in `MEMORY.md`, `memory/YYYY-MM-DD.md`, agent-specific memory directories).
- NOT context window management (that is `context-engineering`).
- NOT retrieval pipelines for multimodal documents (that is `rag-anything`).

## The six memory types

Each type answers a different question. Map your task to the type before choosing a storage pattern.

### 1. Working memory

**Question:** What do I need to remember WITHIN this current task step?

**Duration:** Seconds to minutes. Not persisted.

**Storage:** The context window, or an in-process scratchpad file.

**Examples in our fleet:**
- ASA holds a list of files to touch during a cleanup task.
- ORCHESTRATOR holds the current EPIC's acceptance criteria while generating instructions.
- personal-os holds an email's claimed metadata while classifying it.

**Rule:** If it is not needed after this step, do not write it to disk.

### 2. Short-term memory

**Question:** What do I need to remember within this conversation or session?

**Duration:** One session (minutes to hours).

**Storage:** Context window + optional `/tmp/` scratchpad + Slack thread history (auto-hydrated via `slack-history-boot`).

**Examples in our fleet:**
- "The user said 'flights to Paris' earlier; now they ask 'how much?' -- same destination."
- coordinator references a design preference Annabel mentioned 10 messages ago.

**Rule:** Use the channel or thread itself as the durable short-term store. Do not create memory files for single-session state.

### 3. Long-term memory

**Question:** What must I remember across sessions, forever (until explicitly revised)?

**Duration:** Permanent unless pruned.

**Storage:** `MEMORY.md` (main ASA session only) + `memory/YYYY-MM-DD.md` (daily logs, rotated monthly).

**Examples in our fleet:**
- The 8 companies the owner owns.
- Annabel is the owner's wife and owner of a-company.
- Dara has SOC 2 boundary: no data stored anywhere in workspace.

**Rule:** Long-term memory is CURATED. Distilled insights, not raw logs. AGENTS.md Memory section is canonical for rotation policy.

### 4. Persona memory

**Question:** Who am I, consistently, across sessions?

**Duration:** Permanent. Rarely revised.

**Storage:** `SOUL.md`, `IDENTITY.md`, and each agent's `skills/<agent>/SKILL.md`.

**Examples in our fleet:**
- ASA: Hawk. Two-eyed. Strategic. No em-dashes.
- coordinator: Dove. Warm, non-technical for Annabel.
- OJU ASA: Eyes of the Hawk. Monitor-and-report only.

**Rule:** Persona memory is the floor of every session. Read it first. Do not drift.

### 5. Episodic memory (workflow / what-was-tried)

**Question:** What have I tried before, and what happened?

**Duration:** Permanent, pruned as lessons are generalized.

**Storage:**
- `skills/workflow-debugging/references/known-bugs/` -- catalog of bugs encountered, root causes, fixes
- `skills/workflow-debugging/references/known-fixes.md` -- operator quick-reference for past fixes
- `skills/workflow-debugging/references/known-drifts.md` -- false conclusions to avoid repeating
- `archive/reports/` -- subagent investigation reports (>7 days old)
- `ROUTER_AUDIT_LOG.md` -- model selection decisions and outcomes

**Examples in our fleet:**
- Bug #47 multi-item drop: tried X, failed; fixed via Split In Batches.
- Drift #5: "expression syntax failure looked like a bug, was actually v1 vs v2 syntax confusion."

**Rule:** When a bug is fixed, write an entry. When a lesson is learned, write an entry. Do not rely on session memory to carry forward.

### 6. Entity memory

**Question:** What structured facts do I know about specific people, companies, or things?

**Duration:** Permanent.

**Storage:** `MEMORY.md` Companies and Relationships sections + agent-specific facts in `skills/<agent>/SKILL.md` or `agents/<agent>/BOOT.md`.

**Examples in our fleet:**
- Nick: a-company owner, 34% Eagle Advantage, results-oriented, wants phones ringing.
- Joel: a-company owner, strategic, short attention, needs brevity.
- Acme ticket: $12K-$35K average.

**Rule:** Entity facts go in long-term memory. When a fact about a known entity changes, update the canonical record, do not add a second record that contradicts.

## Decision flow: which memory type for a new fact

```
Is this fact needed after the current step?
  NO  -> working memory (context or /tmp)
  YES -> continue

Is this fact needed after the current session?
  NO  -> short-term memory (channel history)
  YES -> continue

Is this a fact about who the agent IS?
  YES -> persona memory (SOUL.md / SKILL.md)
  NO  -> continue

Is this a record of something that was attempted?
  YES -> episodic memory (known-bugs / known-fixes / reports)
  NO  -> continue

Is this a structured fact about a specific entity?
  YES -> entity memory (MEMORY.md sections)
  NO  -> long-term memory (MEMORY.md or memory/)
```

## Storage backends we use

| Backend | What fits here |
|---|---|
| Canonical root files (SOUL, USER, MEMORY, AGENTS) | Persona, long-term, entity |
| `memory/YYYY-MM-DD.md` | Daily logs, raw session notes |
| `skills/<agent>/SKILL.md` | Per-agent persona + scope |
| `skills/workflow-debugging/references/` | Episodic (bugs, fixes, drifts) |
| `archive/` | Retired artifacts, rotated daily logs |
| `state/` | Machine-readable runtime counters |
| `ORCHESTRATOR_STATE.md` | EPIC backlog state (canonical) |
| Agent-specific: `agents/<agent>/BOOT.md` | Operational state (daemons, capabilities) |
| `rag-anything` index | Multimodal documents, queryable across corpus |

## Self-improving agent pattern

The "knowledge agent" pattern (Microsoft AI Agents for Beginners, Lesson 13) is what WATCHER does at workspace level and what daily/monthly memory rotation does at fleet level.

Our implementation:

1. **Observe** -- daily memory log captures raw events.
2. **Extract** -- during monthly MEMORY.md rotation, distill recurring patterns, decisions, and lessons.
3. **Store** -- write distilled truth to MEMORY.md (long-term) or known-bugs/known-drifts (episodic).
4. **Augment future queries** -- AGENTS.md HARD GATES ensure every new session reads the curated memory.

This is our native memory loop. It does not require Mem0, Cognee, or any external memory service. Do not introduce one without the owner approval and a clear gap in the native pattern.

## Anti-patterns

- **Writing "mental notes" instead of files.** If it is worth remembering, write it. See AGENTS.md `Write It Down` section.
- **Duplicating entity facts.** Nick owns 34% of EA. Write it ONCE in MEMORY.md. Do not paste it into every agent's SKILL.md.
- **Long-term memory of ephemeral state.** "This PR is mid-review" is NOT long-term memory. It is short-term. Do not pollute MEMORY.md with active-session state.
- **Persona drift via scattered edits.** If SOUL.md says "no em-dashes" and a SKILL.md says "use em-dashes for emphasis," persona memory has split. Consolidate in canonical file, link from others.

## Integration points

- `context-engineering/SKILL.md` -- how to PULL memory into context without blowing the window
- `system-prompts/SKILL.md` -- how to write persona memory (SOUL.md, SKILL.md persona sections)
- `rag-anything/SKILL.md` -- when memory is large enough to need embedding-based retrieval
- `workflow-debugging/SKILL.md` -- the episodic memory contract (known-bugs/known-fixes must be updated together)
- AGENTS.md Memory section -- canonical rotation policy

## References

- Microsoft AI Agents for Beginners, Lesson 13 (external, distilled)
- See `references/memory-rotation-playbook.md` for step-by-step monthly rotation

## Known Gotchas

See references and operational notes for known limitations.

---

## See Also (Cross-References)

**Agent memory architecture:**
- [[MEMORY.md]] -- memory layer architecture
- [[AGENTS.md#Memory]] -- memory protocol
