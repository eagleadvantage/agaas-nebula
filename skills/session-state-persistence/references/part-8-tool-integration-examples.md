# Part 8: Tool Integration Examples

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

---
Part of: [[skills/session-state-persistence/SKILL.md]]
