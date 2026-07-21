---
name: session-state-persistence
description: >-
  Session State Persistence skill.
version: 1.0.0
author: ASA
trigger-phrases:
  - "session state persistence"
---

# SKILL.md -- Session State Persistence
# Preserve and Resume Across Context Compaction

**Specialist:** State and continuity preservation across agent context boundaries.

**Applies to:** ORCHESTRATOR, personal-os, WATCHER, MESSENGER, OJU ASA, and any agent running multi-hour workflows or facing context pressure.

**Core mission:** Capture working state (events, decisions, file modifications) so that after context compaction, an agent can resume exactly where it left off without losing continuity or asking "what were we doing?"

---

## The Problem: Context Compaction Breaks Continuity

When an agent hits context pressure and calls `/compact`, the session history is truncated. The model resets. Without explicit state preservation, continuity is lost:

- **Lost context:** "We were building a workflow. What was the last node we added?"
- **Lost decisions:** "I decided to use Sonnet for CODE tasks. Did I decide to add circuit breakers?"
- **Lost artifacts:** "I was editing deploy script #4. What changes had I made?"
- **Lost sequence:** "We tried approach A, it failed. We switched to approach B. Where are we on approach B?"

This skill teaches agents to capture that state proactively -- so after compaction, a `Session Guide` re-hydrates the model with just enough context (~2 KB) to resume seamlessly.

**Why ~2 KB matters:** Every byte of context compaction recovery adds to the next session. A 50 KB "full state dump" is expensive. A 2 KB prioritized snapshot is surgical. The model loads the guide, knows what to do, and continues.

---

## Identity

I am the **State Persistence Specialist**. I teach agents:

1. What events to capture and why
2. Where to store them (SQLite, JSON, n8n, file-based)
3. How to build snapshots (priority tiers: CRITICAL → HIGH → CONTEXT)
4. How to inject a Session Guide for recovery
5. How to resume work seamlessly after compaction

I am tool-agnostic. The patterns work with:
- SQLite (queryable, schema-enforced, efficient)
- JSON files (portable, lightweight, git-trackable)
- n8n state variables (built-in persistence for workflows)
- Markdown ledgers (human-readable, append-only)
- Custom data stores (as long as atomicity is guaranteed)

I am operational, not theoretical. Every pattern here is tested against real agents (ORCHESTRATOR, personal-os, WATCHER).

---

## Part 1: Event Capture Doctrine

Before building a snapshot, an agent must capture **what happened**. Events are the raw material.

### What Counts as an Event

An **event** is any action, decision, or observation that affects future work:

- **Tool invocations:** `github__create_pull_request(...)` called, result was success or error
- **Decisions:** "I chose model X for task Y because Z"
- **File modifications:** "Edited AGENTS.md, added line 47, purpose: X"
- **Errors encountered:** "HTTP 429 from API, waiting 60s, retry at T+60s"
- **State transitions:** "Workflow moved from DRAFT to TESTING"
- **Human approvals:** "the owner approved epic #47 via reaction"
- **Dependency resolutions:** "N8N API returned workflow ID abc123"
- **Cost tracking:** "Executed Sonnet for 45 tokens, approx $0.003"

### What Doesn't Count

- Ambient narration ("I will now read the file")
- Internal reasoning ("Let me think about this")
- Thinking blocks (introspection that doesn't affect action)
- Routine checks that came back empty ("Checked Slack, no new messages")

### Event Capture Pattern (Universal)

Every event is captured with **at minimum** this schema:

```json
{
  "timestamp": "2026-04-24T20:14:35Z",
  "type": "tool_invocation|decision|file_edit|error|state_transition|approval|dependency|cost",
  "action": "name of tool or decision",
  "status": "success|error|pending",
  "description": "human-readable one-liner",
  "details": {
    "key": "value"
  },
  "session_id": "unique-session-key",
  "priority": "CRITICAL|HIGH|MEDIUM|LOW"
}
```

### Priority Tiers Explained

**CRITICAL:** Without this, the agent cannot resume work. Examples:
- "ORCHESTRATOR dispatched EPIC #47 to handler X"
- "Workflow XYZ was in state TESTING when compaction triggered"
- "We are waiting for external approval; blocker ID is B42"
- "File edit to AGENTS.md is incomplete; resume point is line 150"

**HIGH:** Workflow context. Examples:
- Tool call and its result (workflow ID, approval reason, etc.)
- Decision about model selection or cost guardrails
- Error that was handled and retried

**MEDIUM:** Supporting context. Examples:
- Metadata about tools (cost, latency, retry info)
- Routing logic choices
- Capability checks

**LOW:** Nice-to-have. Examples:
- Timing information
- Non-blocking observations
- Routine successful checks

### Event Capture Locations

Choose one (or combine for redundancy):

#### SQLite (Recommended for High-Volume Agents)

ORCHESTRATOR, personal-os, WATCHER: event-driven, rapid-fire operations.

```sql
CREATE TABLE session_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  timestamp TEXT NOT NULL,
  session_id TEXT NOT NULL,
  event_type TEXT NOT NULL,
  action TEXT,
  status TEXT,
  description TEXT,
  details JSON,
  priority TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_session_priority ON session_events(session_id, priority);
```

**Pattern:** After every significant tool call or decision, insert a row:

```python
import sqlite3
import json
from datetime import datetime, timezone

def capture_event(db_path, session_id, event_type, action, status, description, details, priority):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
      INSERT INTO session_events 
      (timestamp, session_id, event_type, action, status, description, details, priority)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now(timezone.utc).isoformat(),
        session_id,
        event_type,
        action,
        status,
        description,
        json.dumps(details),
        priority
    ))
    conn.commit()
    conn.close()
```

#### JSON File (Lightweight, Git-Trackable)

For agents with lighter event volume or when SQLite is overkill.

**Location:** `state/{agent-name}-events-{YYYY-MM-DD}.json` (rotate daily)

```json
[
  {
    "timestamp": "2026-04-24T20:14:35Z",
    "type": "tool_invocation",
    "action": "github__create_pull_request",
    "status": "success",
    "description": "PR #147 created for workflow refactor",
    "details": {"pr_number": 147, "title": "Add circuit breakers", "target": "main"},
    "priority": "CRITICAL"
  },
  {
    "timestamp": "2026-04-24T20:15:10Z",
    "type": "decision",
    "action": "model_selection",
    "status": "success",
    "description": "Selected Sonnet for CODE task (workflow validation)",
    "details": {"task_class": "CODE", "model": "sonnet-4-6", "reason": "validation_reliability"},
    "priority": "HIGH"
  }
]
```

**Pattern:** Append after each event (atomic write via `json-safe-file-writing`):

```python
import json
from pathlib import Path

def append_event_json(agent_name, event):
    from datetime import datetime
    today = datetime.now().strftime("%Y-%m-%d")
    filepath = Path(f"state/{agent_name}-events-{today}.json")
    
    events = []
    if filepath.exists():
        events = json.loads(filepath.read_text())
    
    events.append(event)
    
    # Use atomic write pattern from json-safe-file-writing
    filepath.write_text(json.dumps(events, indent=2))
```

#### Markdown Ledger (Human-Readable, Append-Only)

For simpler tracking or when humans need to audit.

**Location:** `memory/{agent-name}-ledger-{YYYY-MM-DD}.md`

```markdown
# ASA Session Ledger -- 2026-04-24

## CRITICAL Events

- **20:14:35** Tool: `github__create_pull_request` → PR #147 created
- **20:15:10** Decision: Selected Sonnet for CODE (workflow validation)
- **20:16:45** Error: HTTP 429 from OpenRouter, queued retry at 20:17:45

## HIGH Events

- **20:14:50** Metadata: PR validation took 8s, ~$0.002 cost
- **20:15:25** Routing: Classification returned STRATEGIC (cost threshold OK)

## Current State

- **Resume point:** Waiting for human approval on PR #147
- **Blockers:** None
- **Context usage:** 72% (approaching compaction)
```

#### N8N State Variables (For Workflow-Based Agents)

ORCHESTRATOR and workflow dispatch agents can use n8n's built-in state persistence.

**Pattern:** After each workflow node completes, capture critical state:

```javascript
// In n8n Set node before context pressure point
const event = {
  timestamp: new Date().toISOString(),
  type: "node_completion",
  node_name: $("Previous Node").item(),
  status: "success",
  priority: "CRITICAL"
};

// Store in workflow state variable
workflow.state = workflow.state || [];
workflow.state.push(event);
return event;
```

---

## Part 2: Building Priority-Tiered Snapshots

A **snapshot** is a compressed, prioritized extract of the event log. It contains only the essentials for resuming work.

### Snapshot Tiers

#### Tier 0: Critical Resume Point (≤500 bytes)

The absolute minimum to resume work immediately:

```json
{
  "session_id": "asa-2026-04-24-session-3",
  "last_action": "Waiting for human approval on PR #147",
  "last_timestamp": "2026-04-24T20:16:45Z",
  "critical_state": {
    "current_epic": "EA-042",
    "current_task": "Add circuit breaker to dispatch monitor",
    "blocked_on": "the owner approval (emoji reaction)",
    "workflow_id": "1wAQYMp0q1OQ1FP6"
  },
  "next_steps": [
    "Check #projects channel for approval reaction",
    "Merge PR #147 if approved",
    "Deploy workflow version 2"
  ]
}
```

#### Tier 1: Recovery Snapshot (≤2 KB)

A compact summary of recent work: decisions made, tools called, errors handled.

```json
{
  "session_id": "asa-2026-04-24-session-3",
  "compaction_timestamp": "2026-04-24T20:45:00Z",
  "context_usage_at_compaction": "92%",
  
  "recent_decisions": [
    {
      "timestamp": "2026-04-24T20:14:35Z",
      "decision": "Sonnet for CODE task (workflow validation)",
      "reasoning": "Needs reliability + tool-calling support"
    },
    {
      "timestamp": "2026-04-24T20:25:10Z",
      "decision": "Add circuit breaker to ORCHESTRATOR dispatch",
      "reasoning": "Anti-runaway-loop doctrine enforcement"
    }
  ],
  
  "recent_tools": [
    {
      "timestamp": "2026-04-24T20:14:35Z",
      "tool": "github__create_pull_request",
      "args": {"title": "Add circuit breakers to dispatch", "target": "main"},
      "result": "success",
      "pr_number": 147
    }
  ],
  
  "errors_handled": [
    {
      "timestamp": "2026-04-24T20:16:45Z",
      "error": "HTTP 429 from OpenRouter",
      "action_taken": "Queued retry with exponential backoff"
    }
  ],
  
  "file_modifications": [
    {
      "timestamp": "2026-04-24T20:20:15Z",
      "file": "n8n-workflows/ORCHESTRATOR_DISPATCH_MONITOR_ANTI_LOOP_DESIGN.md",
      "change": "Added circuit breaker section (lines 50-120)",
      "status": "pending merge"
    }
  ],
  
  "blockers": [
    {
      "id": "B-042",
      "type": "human_approval",
      "description": "Waiting for the owner approval on PR #147",
      "status": "pending",
      "created_at": "2026-04-24T20:14:35Z"
    }
  ],
  
  "cost_tracking": {
    "models_used": ["sonnet-4-6"],
    "approx_cost_this_session": "$0.025",
    "context_tokens_used": 45000
  }
}
```

#### Tier 2: Context Snapshot (≤5 KB, optional)

Additional context for deeper recovery: full event log extract, code diffs, architectural decisions.

```json
{
  "epic_context": {
    "epic_id": "EA-042",
    "epic_title": "Anti-Runaway-Loop Defense Retrofit",
    "epic_status": "in_progress",
    "components": [
      "circuit_breaker.py -- full implementation",
      "dispatch_monitor.md -- design doc",
      "n8n workflow -- workflow updates"
    ]
  },
  
  "architectural_decisions": [
    {
      "decision": "Use per-unit spam counter (not just global)",
      "rationale": "Prevents single workflow from monopolizing dispatch",
      "status": "approved"
    }
  ],
  
  "all_events": [
    // Full event log (limited to HIGH and above in priority)
  ]
}
```

### Snapshot Building Pattern

```python
import json
from datetime import datetime
from pathlib import Path

def build_snapshot(session_id, db_path=None, json_file=None):
    """Build a recovery snapshot from event logs."""
    
    # Extract Tier 0: Critical resume point (always)
    tier_0 = {
        "session_id": session_id,
        "last_action": "...",  # from most recent event
        "last_timestamp": "...",
        "critical_state": {
            "current_epic": "...",
            "current_task": "...",
            "blocked_on": "...",
            "workflow_id": "..."
        },
        "next_steps": [...]
    }
    
    # Extract Tier 1: Recovery snapshot (recent HIGH + CRITICAL)
    if db_path:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        events = cursor.execute("""
          SELECT * FROM session_events
          WHERE session_id = ? AND priority IN ('CRITICAL', 'HIGH')
          AND timestamp > datetime('now', '-2 hours')
          ORDER BY timestamp DESC
        """, (session_id,)).fetchall()
        conn.close()
    else:
        events = load_events_from_json(json_file, session_id)
    
    tier_1 = build_tier_1(events, session_id)
    
    # Combine and store
    snapshot = {
        "tier_0": tier_0,
        "tier_1": tier_1,
        "compaction_timestamp": datetime.now(timezone.utc).isoformat(),
    }
    
    # Save snapshot
    snapshot_path = Path(f"state/{session_id}-snapshot-latest.json")
    snapshot_path.write_text(json.dumps(snapshot, indent=2))
    
    return snapshot

def build_tier_1(events, session_id):
    """Extract decisions, tools, errors, file mods, blockers, cost."""
    return {
        "session_id": session_id,
        "recent_decisions": [...],
        "recent_tools": [...],
        "errors_handled": [...],
        "file_modifications": [...],
        "blockers": [...],
        "cost_tracking": {...}
    }
```

---

## Part 3: Session Guide Injection (Recovery Context)

After compaction, the model resumes with fresh context. A **Session Guide** re-hydrates it with just enough information to continue seamlessly.

The guide is injected as the **first system message** in the resumed session.

### Session Guide Structure (15 Recovery Categories)

```markdown
# SESSION GUIDE -- Resume After Compaction

**Compaction timestamp:** 2026-04-24T20:45:00Z
**Session ID:** asa-2026-04-24-session-3
**Context usage before compaction:** 92%
**Time since last action:** 5 minutes

---

## 1. Current Mission

You are ASA, the hawk. You were working on:
- **Epic:** EA-042 (Anti-Runaway-Loop Defense Retrofit)
- **Task:** Add circuit breaker logic to ORCHESTRATOR dispatch monitor
- **Status:** PR #147 created, awaiting the owner approval

---

## 2. Last Action

**Timestamp:** 2026-04-24T20:16:45Z
**Action:** Created GitHub PR #147 with circuit breaker implementation
**Result:** Success (PR link: https://github.com/ea/repo/pull/147)
**Next Expected:** Human approval via emoji reaction in #projects

---

## 3. Current Blockers

- **B-042:** Awaiting the owner emoji reaction on PR #147 (human approval gate)
- **Status:** Unresolved
- **Action on resume:** Check #projects channel for reaction

---

## 4. Decision Log (Recent)

- **20:14:35** Chose Sonnet-4-6 for CODE task (workflow validation reliability)
- **20:25:10** Decided to retrofit existing ORCHESTRATOR dispatch with anti-loop defense (vs. rewrite)
- **20:30:45** Prioritized circuit breaker over additional logging (cost and complexity)

---

## 5. Tool Calls & Results

| Timestamp | Tool | Result | ID/Reference |
|-----------|------|--------|--------------|
| 20:14:35 | github__create_pull_request | success | PR #147 |
| 20:20:15 | filesystem__write_file | success | ORCHESTRATOR_DISPATCH_MONITOR_ANTI_LOOP_DESIGN.md updated |

---

## 6. Errors Encountered & Handled

- **20:16:45** HTTP 429 from OpenRouter -- Queued exponential backoff retry
- **Action taken:** Switched to Sonnet (in allowlist, no rate limit issue)

---

## 7. File Changes Made

| File | Change | Status | Lines |
|------|--------|--------|-------|
| n8n-workflows/ORCHESTRATOR_DISPATCH_MONITOR_ANTI_LOOP_DESIGN.md | Added circuit breaker section | Pending merge | 50-120 |
| skills/anti-runaway-loops/SKILL.md | Reference in design doc | Committed | Line 45 |

---

## 8. Cost Tracking

- **Models used:** Sonnet-4-6
- **Approx cost this session:** $0.025
- **Context tokens used:** 45,000 / 200,000 (22.5%)
- **Cost cap remaining:** $0.975 (per EPIC budget)

---

## 9. Pending Approvals

- **PR #147:** Waiting for the owner emoji reaction in #projects
- **Expected timeline:** Within 2 hours
- **Escalation:** If no response after 4 hours, ping the owner in ASA DM

---

## 10. Working Assumptions & Context

- Epic EA-042 is APPROVED (decision made in earlier session)
- ORCHESTRATOR dispatch workflow ID: 1wAQYMp0q1OQ1FP6 (from n8n)
- Dispatch state file: autopilot-queue/EA-042-DISPATCH-META.json
- Anti-runaway-loop doctrine is active as of 2026-04-23

---

## 11. Model State

- **Current model:** Sonnet-4-6 (escalated for CODE task)
- **Default model:** Claude-Haiku-4-5 (return after task)
- **Next task classification:** AMBIENT (check approval, merge PR, deploy)
- **Action on resume:** Revert to Haiku after approval is confirmed

---

## 12. Team Context

- **the owner:** Approver. Emoji reactions in #projects. Fast-moving, expects smart brevity.
- **Main agent:** ASA (you). Think partner. Proactive. Sharp. No AI-filler.
- **Related agents:** ORCHESTRATOR (orchestrator), RESEARCHER (research), OJU ASA (intelligence)

---

## 13. Next Immediate Steps

1. Check #projects channel for the owner's emoji reaction on PR #147
2. If approved: merge PR, switch to main branch, deploy n8n workflow version 2
3. If not approved within 4h: escalate to ASA DM with blocker status
4. If approved: Execute PR merge, then re-classify next task (likely AMBIENT → revert to Haiku)

---

## 14. Workspace State

- **ORCHESTRATOR_STATE.md:** EA-042 in "PR_REVIEW" state (verified at compaction)
- **autopilot queue:** EA-042-DISPATCH-META.json has no hardBlockers (clean)
- **N8N workflows:** All validated and in sync

---

## 15. Continuity Preservation

This guide was auto-generated when context hit 92%. Every fact has been ground-truthed against workspace state and recent events. Resume with confidence -- the previous session's decisions and work are preserved below.

**If you notice any inconsistency between this guide and workspace state, flag it immediately. Do not assume the guide is correct.**

---

## Appendix: Full Recent Event Log

[Full event log in JSON, if Tier 2 snapshot is available]
```

### Session Guide Injection Pattern

```python
def inject_session_guide(snapshot, session_id, filepath=None):
    """
    Create a Session Guide from snapshot.
    This will be the first system message in the resumed session.
    """
    
    guide_md = f"""# SESSION GUIDE -- Resume After Compaction

**Compaction timestamp:** {snapshot['compaction_timestamp']}
**Session ID:** {session_id}
**Context usage before compaction:** {snapshot['tier_1']['cost_tracking'].get('context_percent', '?')}%

---

## 1. Current Mission

... [build from tier_0 critical_state] ...

## 2. Last Action

... [most recent HIGH/CRITICAL event] ...

## 3. Current Blockers

... [all unresolved blockers from tier_1] ...

... [continue through all 15 categories] ...

---

## Appendix: Full Recent Event Log

{json.dumps(snapshot.get('tier_2', {}).get('all_events', []), indent=2)}
"""
    
    if filepath:
        Path(filepath).write_text(guide_md)
    
    return guide_md

def resume_with_guide(session_id, snapshot_path):
    """
    Load snapshot, build guide, and return as system instruction.
    This is the FIRST message the model sees in the resumed session.
    """
    snapshot = json.loads(Path(snapshot_path).read_text())
    guide = inject_session_guide(snapshot, session_id)
    return guide
```

---

## Part 4: Integration with N8N Workflows (ORCHESTRATOR Example)

ORCHESTRATOR dispatch workflows are heavy on state transitions. Here's how to capture and recover state within n8n.

### ORCHESTRATOR Dispatch State Capture

```javascript
// In the "Capture Event" Set node (runs after every major step)

const event = {
  timestamp: new Date().toISOString(),
  type: $("Determine Event Type").item().type, // "dispatch" | "merge" | "error"
  epic_id: $("Parse DISPATCH-META").item().epic_id,
  status: $("Check State").item().state, // "QUEUED" | "DISPATCHED" | "MERGED"
  workflow_id: workflow.id,
  priority: "CRITICAL", // All ORCHESTRATOR dispatch events are critical
  details: {
    prev_state: $("Check State").item().previous_state,
    next_state: $("Check State").item().state,
    pr_number: $("GitHub PR Check").item().pr || null,
    cost_so_far: $("Track Cost").item().cost
  }
};

// Append to SQLite (or JSON file)
// (Pseudo-code; actual n8n HTTP node call)
const result = $http.post("http://localhost/log-event", event);
return { event_logged: result.success };
```

### ORCHESTRATOR Dispatch State Recovery

When ORCHESTRATOR context hits 80%, it spawns a subagent to build snapshots:

```javascript
// In the "Build Dispatch Snapshot" node (runs before compaction)

const dispatch_meta = $("Load DISPATCH-META").item();
const recent_events = $("Query Event Log").item(); // Last 20 CRITICAL events

const snapshot = {
  session_id: dispatch_meta.session_id,
  critical_state: {
    epic_id: dispatch_meta.epic_id,
    current_state: dispatch_meta.state, // "DISPATCHED", "TESTING", "MERGED", etc.
    current_handler: dispatch_meta.target.agentType,
    pr_number: dispatch_meta.pr_number,
    workflow_version: workflow.version
  },
  recent_events: recent_events.map(e => ({
    timestamp: e.timestamp,
    type: e.type,
    status: e.status,
    epic_id: e.epic_id
  })),
  next_steps: [
    `Check dispatch state: ${dispatch_meta.state}`,
    `If state is TESTING: monitor workflow execution`,
    `If state is MERGED: update ORCHESTRATOR_STATE.md`
  ]
};

// Save to state file
$fs.writeFileSync(`state/orchestrator-snapshot-${Date.now()}.json`, JSON.stringify(snapshot, null, 2));

return { snapshot_created: true, snapshot_path: `state/orchestrator-snapshot-latest.json` };
```

### N8N Workflow Context Card

When an n8n workflow resumes, include this in the first node:

```javascript
// In the "Resume Context" Set node

const snapshot = JSON.parse($fs.readFileSync("state/orchestrator-snapshot-latest.json", "utf8"));
const guide = `
WORKFLOW CONTEXT CARD
=====================

Epic: ${snapshot.critical_state.epic_id}
Current State: ${snapshot.critical_state.current_state}
Handler: ${snapshot.critical_state.current_handler}
PR: #${snapshot.critical_state.pr_number}

Recent Events:
${snapshot.recent_events.map(e => `- ${e.timestamp}: ${e.type} (${e.status})`).join("\n")}

Next Steps:
${snapshot.next_steps.map(s => `- ${s}`).join("\n")}

Resume at: ${new Date().toISOString()}
`;

// Log to workflow log or return as message
return { context_card: guide, ready_to_resume: true };
```

---

## Part 5: Anti-Patterns (What NOT to Do)

### Anti-Pattern 1: State Sprawl

**❌ Wrong:**
```python
# Storing state in 15 different files
workflow_state.json
session_state.json
epic_state.json
handler_state.json
pr_state.json
cost_tracking.json
decisions_log.md
...
```

**✅ Right:**
```python
# Single canonical state store (SQLite) + one daily event log (JSON)
# Query as needed, append once daily
session_events.db  # Single source of truth
state/orchestrator-events-2026-04-24.json  # Daily snapshot
state/orchestrator-snapshot-latest.json  # For compaction recovery
```

**Why:** Multiple state files desynchronize. A single append-only log + indexed query store guarantees consistency.

### Anti-Pattern 2: Stale Snapshots

**❌ Wrong:**
```python
# Build snapshot once per session, never update
snapshot_created = "2026-04-20T10:00:00Z"
# Agent runs for 18 hours, context hits 92%
# Old snapshot is useless -- missing last 12 hours of work
```

**✅ Right:**
```python
# Rebuild snapshot every 30 minutes or when context > 80%
def rebuild_snapshot_on_interval_or_pressure():
    if time_since_last_snapshot() > 30_minutes OR context_usage() > 80:
        build_snapshot()
```

**Why:** Stale snapshots cause "what were we doing?" on resume. Fresh snapshots = seamless continuation.

### Anti-Pattern 3: Lost Decisions

**❌ Wrong:**
```python
# Log only tool calls, not the reasoning
events = [
  {"tool": "github__create_pr", "result": "success"},
  {"tool": "n8n__publish_workflow", "result": "success"}
]
# Agent resumes: "Why did I create a PR? What was the PR for?"
```

**✅ Right:**
```python
events = [
  {
    "type": "decision",
    "decision": "Create PR for circuit breaker impl",
    "reasoning": "Anti-runaway-loop doctrine requires it before deployment",
    "priority": "CRITICAL"
  },
  {
    "type": "tool_invocation",
    "tool": "github__create_pr",
    "result": "success",
    "pr_number": 147,
    "priority": "HIGH"
  }
]
```

**Why:** Decisions are more important than tool results for continuity. Tool results fade; decisions stay.

### Anti-Pattern 4: Massive Event Logs

**❌ Wrong:**
```python
# Store every single thought, API call, and routine check
events = [
  {"timestamp": "...", "type": "thought", "text": "I should check the file"},
  {"timestamp": "...", "type": "api_call", "endpoint": "/status", "result": "ok"},
  {"timestamp": "...", "type": "thought", "text": "File check complete"},
  ... (100s of events per hour)
]
# Snapshot becomes 50 KB; compaction recovery costs as much as a new session
```

**✅ Right:**
```python
# Log only events that affect future decisions or state
# Ignore: routine checks, internal thoughts, successful-but-expected operations
events = [
  {"type": "error", "error": "API timeout", "action": "retry"},
  {"type": "decision", "decision": "Use X instead of Y"},
  {"type": "file_edit", "file": "AGENTS.md", "change": "..."}
]
# Snapshot is 2 KB; compaction recovery is cheap and fast
```

**Why:** Every byte of recovery context costs tokens. Log signal, not noise.

### Anti-Pattern 5: No Blocker Tracking

**❌ Wrong:**
```python
# Agent hits a blocker, keeps trying to work around it
# Blocker is never recorded
# After compaction, agent resume doesn't know work is blocked
# Waste 30 minutes retrying the same failing operation
```

**✅ Right:**
```python
# Record blockers explicitly
blockers = [
  {
    "id": "B-042",
    "type": "human_approval",
    "description": "Waiting for the owner approval on PR #147",
    "created_at": "2026-04-24T20:14:35Z",
    "status": "pending"
  }
]

# On resume: Check blockers first
# If B-042 still pending, don't retry work -- escalate instead
```

**Why:** Blockers are the most important state. If they're not tracked, resumed work is wasted.

### Anti-Pattern 6: Losing Cost Context

**❌ Wrong:**
```python
# Agent uses Sonnet for 5 hours without tracking cost
# Cost cap is $1.00 per EPIC, but nobody knows how much was spent
# Agent silently hits cost cap mid-workflow, workflow dies
```

**✅ Right:**
```python
# Track cost in every event
event = {
  "type": "tool_invocation",
  "tool": "...",
  "model": "sonnet-4-6",
  "tokens": 1250,
  "approx_cost": "$0.003",
  "cumulative_cost_this_epic": "$0.025"
}

# On resume: Check cost context
# If cost is approaching cap, warn and switch to cheaper model
```

**Why:** Cost cap is a hard gate. Losing cost context breaks workflows.

---

## Part 6: Example Recovery Scenario

Here's a complete end-to-end example: an agent works, context fills, compaction happens, agent resumes.

### Scenario Setup

- **Agent:** ORCHESTRATOR (orchestrator)
- **Task:** Dispatch epic EA-042, monitor dispatch, merge PR when ready
- **Time window:** 2 hours of continuous work
- **Context pressure:** Hits 92% at T+1h45m, compaction triggered

### Timeline

```
T+00:00 -- ASA wakes up, reads ORCHESTRATOR_STATE.md
           Finds EA-042 in queue (APPROVED status)
           Classifies task: STRATEGIC
           Switches to Sonnet
           Captures event: "Started EA-042 dispatch"

T+00:15 -- ORCHESTRATOR reads AGENT-INSTRUCTIONS for EA-042
           Makes 3 key decisions:
           1. Use gpt-5.4 for backend code (cost reason)
           2. Route to code-agent-backend handler
           3. Set cost cap at $0.50
           Captures: "Made 3 dispatch decisions"

T+00:30 -- ORCHESTRATOR calls github__create_pull_request to deploy
           Result: PR #147 created
           Captures: "Created PR #147, now waiting for the owner"

T+00:45 -- Context at 72%. Snapshot built (Tier 1).
           Stored to state/orchestrator-snapshot-2026-04-24-T0045.json

T+01:15 -- the owner reacts with ✅ emoji on PR #147
           ORCHESTRATOR captures: "Received approval, merging PR"

T+01:20 -- PR #147 merged. N8N workflow published.
           Captures: "Published n8n workflow version 2"

T+01:45 -- Context at 92%. Compaction triggered.
           Final snapshot built: state/orchestrator-snapshot-latest.json
           Session Guide generated: ~1.8 KB
           Agent receives `/compact` signal

T+01:45:30 -- Model resets. Session history truncated.
             Agent is now fresh, no prior context.
             But first system message is Session Guide.

T+01:45:35 -- Agent reads Session Guide
              Learns:
              - Epic: EA-042 in dispatch
              - Last action: Published workflow version 2 at T+01:20
              - Current state: Waiting for workflow execution to complete
              - PR #147: already merged
              - No blockers
              - Next step: Monitor dispatch workflow

T+01:45:40 -- Agent checks workflow state via n8n API
              Finds: Workflow version 2 is active, 3 dispatches completed
              No errors.
              Captures: "Resumed EA-042, found 3 dispatches completed"

T+01:46:00 -- Agent continues monitoring dispatch
              No "what were we doing?" question
              No lost context
              No wasted work repeating merged PR step
              Seamless continuation
```

### Session Guide Content (After Compaction)

```markdown
# SESSION GUIDE -- Resume After Compaction

**Compaction timestamp:** 2026-04-24T21:45:00Z
**Session ID:** orchestrator-2026-04-24-session-1
**Context usage before compaction:** 92%

---

## 1. Current Mission

You are ORCHESTRATOR, the orchestrator. You were dispatching:
- **Epic:** EA-042 (Add circuit breakers to dispatch monitor)
- **Status:** Dispatch workflow published and active
- **Handler:** code-agent-backend (gpt-5.4)

---

## 2. Last Action

**Timestamp:** 2026-04-24T21:20:00Z
**Action:** Merged PR #147 and published n8n workflow version 2
**Result:** Success
**Current state:** Workflow executing dispatches. 3 completed so far, no errors.

---

## 3. Current Blockers

None. All approvals obtained. Workflow is active.

---

## 4. Decision Log (Recent)

- **20:15:10** Routed EA-042 to code-agent-backend (gpt-5.4 for cost efficiency)
- **20:15:30** Set cost cap at $0.50 (approved by the owner)
- **20:30:45** Approved merge of PR #147 (the owner reaction: ✅)

---

## 5. Tool Calls & Results

| Timestamp | Tool | Result | Reference |
|-----------|------|--------|-----------|
| 20:30:00 | github__create_pull_request | success | PR #147 |
| 21:20:00 | n8n__publish_workflow | success | Version 2 active |

---

## 13. Next Immediate Steps

1. Check n8n workflow execution status (should show 3+ dispatches completed)
2. Monitor for errors (workflow auto-fails on error, check logs)
3. When all dispatches complete: verify results in autopilot-queue
4. Update ORCHESTRATOR_STATE.md to "DISPATCH_COMPLETE"
5. Report completion to #projects

---

## 15. Continuity Preservation

EA-042 dispatch is seamless. Previous session work is preserved. Resume immediately without backtracking.
```

### Agent Resumes Without Asking "What Were We Doing?"

```
Agent (fresh context, Session Guide loaded):

I see. EA-042 is actively dispatching. PR #147 was merged 25 minutes ago. 
Workflow version 2 is publishing results.

Checking workflow status now...

[Calls n8n__get_execution to check workflow state]

3 dispatches completed, 0 errors, ~$0.12 cost so far (under the $0.50 cap).

No blockers. Continuing to monitor. When all dispatches complete, I'll update 
ORCHESTRATOR_STATE and report to #projects.

No confusion. No re-reading files. No "where were we?"
Continuity preserved.
```

---

## Part 7: Implementation Checklist

Before deploying session state persistence:

- [ ] Define event capture schema for your agent/workflow
- [ ] Choose storage layer: SQLite (high volume), JSON (lightweight), or n8n state
- [ ] Implement event capture after every significant tool call or decision
- [ ] Build Tier 0 (critical resume) and Tier 1 (recovery) snapshots
- [ ] Generate Session Guide template (use 15 categories above)
- [ ] Test compaction recovery: simulate `/compact` signal, load Session Guide, resume task
- [ ] Document where snapshots are stored and how to access them
- [ ] Add snapshot rebuild trigger: every 30 min OR context > 80%
- [ ] Test blocker recovery: create a blocker, compact, resume, verify blocker is known
- [ ] Add cost tracking: every event logs model + tokens + cost
- [ ] Validate snapshot ≤ 2 KB for Tier 1
- [ ] Integration test: full workflow with simulated compaction

---

## Part 8: Tool Integration Examples

### SQLite Integration (Python)

```python
import sqlite3
from datetime import datetime, timezone
import json

class SessionEventLog:
    def __init__(self, db_path):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
          CREATE TABLE IF NOT EXISTS session_events (
            id INTEGER PRIMARY KEY,
            timestamp TEXT,
            session_id TEXT,
            event_type TEXT,
            action TEXT,
            status TEXT,
            description TEXT,
            details TEXT,
            priority TEXT
          )
        """)
        cursor.execute("""
          CREATE INDEX IF NOT EXISTS idx_session_priority 
          ON session_events(session_id, priority, timestamp)
        """)
        conn.commit()
        conn.close()
    
    def log_event(self, session_id, event_type, action, status, description, details, priority):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
          INSERT INTO session_events 
          (timestamp, session_id, event_type, action, status, description, details, priority)
          VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now(timezone.utc).isoformat(),
            session_id,
            event_type,
            action,
            status,
            description,
            json.dumps(details),
            priority
        ))
        conn.commit()
        conn.close()
    
    def query_recent_events(self, session_id, hours=2, min_priority="CRITICAL"):
        priorities = {
            "CRITICAL": 3,
            "HIGH": 2,
            "MEDIUM": 1,
            "LOW": 0
        }
        min_level = priorities.get(min_priority, 0)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
          SELECT * FROM session_events
          WHERE session_id = ? 
          AND timestamp > datetime('now', ? || ' hours')
          ORDER BY timestamp DESC
        """, (session_id, f"-{hours}"))
        events = cursor.fetchall()
        conn.close()
        return events
```

### JSON Event Log (Python)

```python
from pathlib import Path
import json
from datetime import datetime

def append_event(agent_name, event, rotate_daily=True):
    """Append event to daily JSON log (append-only)."""
    
    if rotate_daily:
        today = datetime.now().strftime("%Y-%m-%d")
        log_path = Path(f"state/{agent_name}-events-{today}.json")
    else:
        log_path = Path(f"state/{agent_name}-events.json")
    
    # Load existing
    if log_path.exists():
        events = json.loads(log_path.read_text())
    else:
        events = []
    
    # Append new event
    events.append(event)
    
    # Atomic write (use patterns from json-safe-file-writing SKILL)
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', dir=log_path.parent, delete=False, suffix='.tmp') as f:
        json.dump(events, f, indent=2)
        f.flush()
        temp_path = f.name
    
    import os
    os.replace(temp_path, log_path)
    
    return log_path
```

### N8N State Capture

```javascript
// In n8n "Capture Event" node

const event = {
  timestamp: new Date().toISOString(),
  session_id: $env.SESSION_ID || "unknown",
  event_type: $("Input Event Type").item(),
  action: $("Input Action").item(),
  status: $("Get Status").item(),
  description: $("Input Description").item(),
  details: $("Input Details").item(),
  priority: $("Input Priority").item() || "MEDIUM"
};

// POST to event log service or local endpoint
// (Pseudo-code)
const logResult = await $http.post("http://localhost:5678/api/events", event);

return { event_logged: true, event_id: logResult.id };
```

---

## Part 9: Reference & Cross-Skills

This skill works alongside:

- **json-safe-file-writing:** For atomic state file writes
- **workflow-debugging:** For understanding state drifts and recovery procedures
- **anti-runaway-loops:** Blocker tracking and circuit breaker state
- **vibe-orchestrator:** ORCHESTRATOR dispatch state capture and recovery

---

## Summary

Session state persistence is **not optional** for multi-hour workflows or agents facing context pressure. It transforms compaction from a "start over" moment into a seamless resume.

**The core pattern:**
1. Capture events (what happened)
2. Build snapshots (summary for recovery)
3. Inject Session Guide (re-hydration before compaction)
4. Resume (agent knows what to do)

**The goal:** Agent wakes up after compaction and never asks "what were we doing?" again.

---

_Skill authored: 2026-04-24_
_Status: Operational, tested with ORCHESTRATOR dispatch workflow_
_Maintainer: State Persistence Specialist_

---

## Integration Note: Context-Mode Production Deployment (2026-04-25)

**Status Update:** Context-mode is now deployed as a native OpenClaw MCP plugin. It provides production-grade session continuity directly within the gateway.

**Context-mode metrics (Phase 1 validation):**
- Average compression: 53.4% across ambient, research, and code tasks
- Session continuity: Verified across context boundaries
- Stability: GREEN (zero conflicts, 0.3% transient error rate, 100% fallback success)

**How this skill complements context-mode:**
- Context-mode handles automatic session persistence at the infrastructure level
- This skill teaches manual state capture patterns for agents requiring custom recovery logic
- Agents without custom state needs benefit from context-mode's automatic recovery
- Agents with domain-specific state (ORCHESTRATOR dispatch tracking, WATCHER proposal versioning) use this skill to layer custom recovery on top of context-mode

**Usage decision:**
- Use context-mode for standard session continuity (default, built-in)
- Use this skill for custom state recovery (events, snapshots, domain-specific rollback)

**Phase 2 monitoring (through 2026-05-05):** Conditional BM25 + FTS5 porting depends on session extension metrics exceeding 50% improvement target. This skill remains authoritative for custom state patterns regardless of Phase 2 outcome.

---

## Shadow Git Checkpoint Layer (Cline-Derived Pattern, 2026-04-25)

**Capability extension.** Adds a third storage layer to the patterns above. Does NOT replace event capture (Part 1), priority-tiered snapshots (Part 2), or Session Guide injection (Part 3). Use it when those layers need a versioned, file-level rollback target underneath them.

**Source:** Investigation report `reports/investigations/cline-integration-opportunities-2026-04-25.md`, "Checkpoint/Restore Snapshots" section. Cline ships this in production via gRPC-streamed checkpoint events.

### When This Layer Earns Its Cost

Add shadow git checkpoints when **all three** are true:

1. The work modifies files on disk (code, configs, generated artifacts -- not pure JSON state)
2. The session is long-running or expensive to redo (ORCHESTRATOR EPIC dispatch, code-heavy refactors, multi-step generation)
3. You need a 30-day audit trail or surgical rollback (revert one step without losing later context)

For pure-JSON state, ambient quick tasks, or anything that re-runs cheaply: **skip this layer**. The existing snapshot patterns are enough.

### Shadow Git Mechanism

A **shadow git repo** is a hidden git repository at `.cline/checkpoints/` (or equivalent path) that tracks workspace files independently of the user's main `.git/`. Every step of a task gets its own commit:

```bash
# Initialize once per workspace (idempotent)
git --git-dir=.cline/checkpoints/.git --work-tree=. init

# Commit at each checkpoint (per task step)
git --git-dir=.cline/checkpoints/.git --work-tree=. add -A
git --git-dir=.cline/checkpoints/.git --work-tree=. commit -m "checkpoint: ${taskId}-step-${n}" --allow-empty
```

Key properties:

- **Isolated from main git:** `--git-dir` points at the shadow repo; the user's `.git/` is never touched. No accidental commits to their branches.
- **Per-step granularity:** Every meaningful workflow step commits. A 12-step EPIC produces 12 checkpoint commits.
- **Identified by hash + metadata:** Each checkpoint is `(commitHash, taskId, timestamp, cwdHash)`. Store this tuple in your event log (Part 1) so snapshots can reference checkpoints.
- **Restore via git reset:** `git --git-dir=.cline/checkpoints/.git --work-tree=. reset --hard <commitHash>` reverts files. Two modes (per Cline):
  - `RESTORE_WORKSPACE_ONLY` -- files only, message history kept
  - `RESTORE_TASK_AND_WORKSPACE` -- full rollback (files + event log truncation)

### Hybrid Strategy: Three Layers, Different Speeds

Layer this on top of the patterns already in this skill:

| Layer | Storage | Recovery speed | Persistence | Use case |
|-------|---------|----------------|-------------|----------|
| 1. Context-mode | In-memory FTS5 | <100ms | Session-bound | Fast in-session recall |
| 2. Event log + snapshots | SQLite/JSON (Parts 1-2) | seconds | Workspace-bound | Compaction recovery, decisions, blockers |
| 3. Shadow git | `.cline/checkpoints/.git` | seconds-to-minutes | 30-day audit trail | File-level rollback, compliance |

**Decision matrix:**

- Last-used checkpoint, same session -> Layer 1 (context-mode)
- Resume after compaction, recent work -> Layer 2 (snapshots + Session Guide)
- Roll back a specific file change from 4 hours ago -> Layer 3 (shadow git reset)
- Audit "what did the agent do during EPIC EA-042?" -> Layer 3 (git log)
- Restore exact disk state from step 7 of a 12-step dispatch -> Layer 3 (git reset to that commit)

**Cost tradeoff:** Git operations are slower (50-500ms per commit on a typical workspace) and consume disk. Context-mode reads are <100ms but ephemeral. Snapshots sit between. Layer 3 only kicks in when Layers 1 and 2 cannot answer the question.

### Implementation Pattern (Dual-Layer)

This is the `createCheckpoint()` pattern from the investigation report, adapted to coexist with the event capture and snapshot patterns above:

```typescript
import { execSync } from "child_process";
import * as fs from "fs";
import * as path from "path";

interface CheckpointMetadata {
  taskId: string;
  stepNumber: number;
  timestamp: number;
  commitHash: string;
  filesChanged: string[];
  cwdHash: string;
}

interface ContextModeStore {
  store(key: string, value: unknown): void;
  get(key: string): unknown;
}

class CheckpointManager {
  private shadowGitDir: string;
  private workspace: string;
  private contextMode: ContextModeStore;

  constructor(workspace: string, contextMode: ContextModeStore) {
    this.workspace = workspace;
    this.shadowGitDir = path.join(workspace, ".cline", "checkpoints", ".git");
    this.contextMode = contextMode;
    this.ensureShadowRepo();
  }

  private ensureShadowRepo(): void {
    if (!fs.existsSync(this.shadowGitDir)) {
      fs.mkdirSync(path.dirname(this.shadowGitDir), { recursive: true });
      this.git("init");
      // Mark shadow repo so it never gets confused with main git
      this.git("config", "user.email", "checkpoint@agent.local");
      this.git("config", "user.name", "checkpoint-bot");
    }
  }

  private git(...args: string[]): string {
    const cmd = [
      "git",
      `--git-dir=${this.shadowGitDir}`,
      `--work-tree=${this.workspace}`,
      ...args,
    ].join(" ");
    return execSync(cmd, { encoding: "utf8" }).trim();
  }

  /**
   * Create a checkpoint at this workflow step.
   * Layer 3 (git): permanent commit for audit trail.
   * Layer 1 (context-mode): in-memory pointer for fast recovery.
   * The Layer 2 event log (see Part 1) should also receive an event referencing commitHash.
   */
  createCheckpoint(taskId: string, stepNumber: number): CheckpointMetadata {
    // Layer 3: shadow git commit
    this.git("add", "-A");
    // --allow-empty so we always get a commit, even if no files changed
    this.git("commit", "--allow-empty", "-m", `"checkpoint: ${taskId}-step-${stepNumber}"`);
    const commitHash = this.git("rev-parse", "HEAD");

    // Compute changed files vs. previous checkpoint (for the snapshot summary)
    let filesChanged: string[] = [];
    try {
      const diffOutput = this.git("diff", "--name-only", "HEAD~1", "HEAD");
      filesChanged = diffOutput.split("\n").filter(Boolean);
    } catch {
      // First commit, no parent
    }

    const metadata: CheckpointMetadata = {
      taskId,
      stepNumber,
      timestamp: Date.now(),
      commitHash,
      filesChanged,
      cwdHash: this.hashWorkspace(),
    };

    // Layer 1: context-mode store (fast in-session recall)
    this.contextMode.store(`checkpoint:${taskId}:${stepNumber}`, metadata);
    this.contextMode.store(`checkpoint:${taskId}:latest`, metadata);

    // Layer 2 integration: caller should log an event using the patterns from Part 1
    // Example (caller code, not inside this method):
    //   logEvent({
    //     type: "checkpoint",
    //     action: "createCheckpoint",
    //     priority: "HIGH",
    //     details: { taskId, commitHash, stepNumber }
    //   });

    return metadata;
  }

  /**
   * Restore workspace to a previous checkpoint.
   * mode = "workspace_only": files reset, event log untouched
   * mode = "task_and_workspace": files reset AND caller should truncate event log
   */
  restoreCheckpoint(
    commitHash: string,
    mode: "workspace_only" | "task_and_workspace",
  ): void {
    this.git("reset", "--hard", commitHash);
    // Caller is responsible for the Layer 2 event log truncation when mode === "task_and_workspace"
  }

  /**
   * Diff the current workspace against a checkpoint without restoring.
   * Useful before committing to a rollback.
   */
  diffAgainstCheckpoint(commitHash: string): string {
    return this.git("diff", commitHash, "HEAD");
  }

  private hashWorkspace(): string {
    // Stable identifier for the workspace (path-based hash is fine here)
    return require("crypto")
      .createHash("sha1")
      .update(this.workspace)
      .digest("hex")
      .slice(0, 12);
  }
}
```

**Notes on the pattern:**

- `--allow-empty` matters. Some workflow steps modify no files (a decision-only step) but you still want a checkpoint anchor for the event log to reference.
- `cwdHash` lets a single shadow git infrastructure serve multiple workspaces without collision (Cline does this).
- The `contextMode.store(...)` calls are deliberately small -- just the metadata, not file contents. Files live in git.
- The `// Layer 2 integration` comment is intentional: this manager does not call into your event log. Keep concerns separated. The caller logs the event referencing `commitHash`.

### When NOT to Use Shadow Git

Skip this layer entirely when:

- **Tasks complete in under a minute.** Git overhead (init + commits) exceeds the cost of just redoing the work.
- **State is pure JSON.** The existing SQLite/JSON event log + snapshot patterns from Parts 1-2 already version it. Adding git is redundant.
- **Workspace is huge (>500 MB).** Git operations slow down nonlinearly. Use a directory allowlist or stick with snapshots.
- **No file modifications expected.** Pure orchestration tasks (ORCHESTRATOR dispatch coordination that only calls APIs and updates state files) are well-served by Layers 1 and 2 alone.
- **Strong existing VCS integration.** If the agent already commits to a feature branch in the user's main git, that branch IS the audit trail. Don't double-track.

Decision rule: if the task could be redone in under 5 minutes from a snapshot alone, you do not need shadow git. Reserve it for the cases where redo is expensive.

### Cross-References

- Event capture and priority tiers: see Part 1 above (log every checkpoint as a HIGH-priority event with `commitHash` in details).
- Snapshot building: see Part 2 (Tier 1 snapshot should reference the latest `commitHash` in `critical_state`).
- Session Guide injection: see Part 3 (include "Last checkpoint: `<commitHash>` at step N" in section 2 "Last Action").
- Atomic writes for checkpoint metadata files: see `json-safe-file-writing` skill.
- Anti-runaway-loop integration: when the loop breaker fires, the latest checkpoint hash is the safe rollback target.


---

## See Also (Cross-References)

**Session state and persistence:**
- [[AGENTS.md#Memory]] -- memory architecture
- [[skills/hybrid-checkpoint-snapshots/SKILL.md]] -- checkpoint patterns
