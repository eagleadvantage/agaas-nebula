# Part 2: Building Priority-Tiered Snapshots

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

---
Part of: [[skills/session-state-persistence/SKILL.md]]
