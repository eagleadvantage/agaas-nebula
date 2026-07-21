# Part 4: Integration with N8N Workflows (ORCHESTRATOR Example)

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

---
Part of: [[skills/session-state-persistence/SKILL.md]]
