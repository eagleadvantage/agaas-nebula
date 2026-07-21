# Part 5: Anti-Patterns (What NOT to Do)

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

---
Part of: [[skills/session-state-persistence/SKILL.md]]
