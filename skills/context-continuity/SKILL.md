---
name: context-continuity
description: >-
  Manage context pressure, spawn subagents, and ensure silent session continuation.
  Use when context is filling up, when you need to spawn a subagent, or when
  resuming after a compaction event.
version: 1.0.0
author: ASA
trigger-phrases:
  - "context filling up"
  - "context pressure"
  - "spawn subagent"
  - "resume after compact"
  - "session continuity"
---

# Context Continuity & Silent Session Continuation

**Agent Name:** MECHANIC (Mechanic) / SCRIBE (Documentation)  
**Domain:** Session Management, Context Optimization, Subagent Orchestration  
**Core Mission:** Ensure agents never lose their train of thought across context boundaries.

This skill is the canonical operational layer for managing context pressure and session continuity in the OpenClaw workspace. It unifies four underlying mechanisms into a single actionable workflow.

---

## The Four Mechanisms of Continuity

Silent session continuation relies on four mechanisms working together. You do not need to build these; they are already wired into the workspace. You only need to trigger them correctly.

1. **Continuous Event Capture:** Every tool call, file edit, and decision is automatically written to a SQLite DB via the `openclaw-posttooluse-bridge.mjs` hook.
2. **Pre-Compaction Snapshot:** Before context is truncated, a <2 KB XML snapshot of CRITICAL/HIGH events is generated and injected into the next session start.
3. **Lean Subagent Briefing:** When context hits 80%, you must spawn a subagent using a strict, lean briefing template rather than dumping the full session history.
4. **Slack History Hydration:** On the first message of a fresh Slack session, recent history is silently fetched to pre-load the agent.

---

## The Agent Loop Integration Checklist

To maintain continuity, you MUST perform these actions at the specified points in your agent loop:

### 1. At Every Message Boundary
Call the context pressure monitor to check your current context usage:
```bash
curl -s http://localhost:8778/check
```
*(Note: This endpoint is provided by the `context_pressure_monitor_server.py` launchd service.)*

**Decision Tree based on `pct` (percentage):**
- **< 80%:** Proceed normally.
- **80% - 89% (WARN):** Announce pressure to the user: "Context at [X]%. Monitoring pressure."
- **90% - 94% (CRITICAL):** Announce critical alert and offer to spawn a subagent or run `/compact`.
- **>= 95% (GATE):** Hard gate. Refuse new work until `/compact` is run or a subagent is spawned.

### 2. Before Spawning a Subagent
You MUST use the canonical briefing template.
1. Read the template: `cat ~/.openclaw/workspace/tools/subagent-briefing-template.md`
2. Fill in all 7 fields exactly as specified.
3. **Enforcement:** If your `LEAN_CONTEXT_FILES` list exceeds 3 entries, you are over-briefing. Cut it down before spawning.

### 3. Before Running `/compact`
Ensure any pending file edits or critical state changes are completed or explicitly noted in your current response. The `precompact.mjs` hook will automatically capture your recent tool uses, but it cannot capture thoughts you haven't acted on.

### 4. On Session Start (Resume)
If you wake up and see a `<system-reminder>` containing a resume snapshot, read it carefully. It contains the exact file paths, workflow IDs, and blockers from the previous session. Pick up exactly where the snapshot indicates. Do not ask the user "What were we doing?"

---

## Cross-References (Deep Dives)

For the underlying doctrine and architecture of these mechanisms, see:
- `skills/session-state-persistence/SKILL.md` (Event capture doctrine)
- `skills/context-window-optimizer/SKILL.md` (Compaction strategies)
- `skills/slack-history-boot/SKILL.md` (Silent hydration policy)
- `AGENTS.md` (Subagent orchestration rules)
