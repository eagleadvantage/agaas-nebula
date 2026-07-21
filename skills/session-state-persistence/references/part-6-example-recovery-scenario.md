# Part 6: Example Recovery Scenario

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

---
Part of: [[skills/session-state-persistence/SKILL.md]]
