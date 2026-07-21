# Integration Points

### With ORCHESTRATOR Dispatcher
Post checkpoint ID in dispatch metadata. On dispatch failure, recovery modal available via #mechanic.

### With n8n Workflows
Call `recovery_controller.py` as Execute Command node:
```json
{
  "command": "python3 tools/recovery_controller.py status",
  "shell": true
}
```

### With Slack
Modal available via `/recover EPIC-001` command (future).
Alerts posted to #mechanic on circuit breaker trip.

### With OpenClaw Subagents
Subagents can checkpoint their work:
```python
hybrid.dual_commit(
    task_id=f"SUB-{subagent_id}",
    step=step_num,
    message="Subagent milestone",
    session_snapshot=subagent_state,
)
```

---

---
Part of: [[skills/hybrid-checkpoint-snapshots/SKILL.md]]
