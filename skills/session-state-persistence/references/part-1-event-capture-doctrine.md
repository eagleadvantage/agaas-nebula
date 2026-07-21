# Part 1: Event Capture Doctrine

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

---
Part of: [[skills/session-state-persistence/SKILL.md]]
