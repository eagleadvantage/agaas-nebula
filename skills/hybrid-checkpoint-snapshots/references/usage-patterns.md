# Usage Patterns

### Pattern A: Auto-Commit After Task Steps

```python
from tools.hybrid_persistence import HybridPersistence

hybrid = HybridPersistence(workspace_path)

for step_num, task in enumerate(steps):
    result = execute_task(task)
    
    if result.success:
        # Auto-commit after each successful step
        git_hash, snapshot_id = hybrid.dual_commit(
            task_id=epic_id,
            step=step_num,
            message=f"Step {step_num}: {task.description}",
            session_snapshot={
                "step_output": result.output,
                "files_modified": result.files,
                "model_cost": result.cost,
            },
        )
        print(f"Checkpoint saved: {snapshot_id}")
    else:
        # On failure, can recover to last good state
        last_good = hybrid.list_snapshots(epic_id, limit=1)[-1]
        hybrid.restore(mode="fast", commit_hash=last_good["git_commit"])
        print(f"Rolled back to {last_good['id']}")
```

### Pattern B: Manual Recovery via Slack

```python
# In Slack integration code
@app.action("checkpoint_select")
def handle_recovery_modal(ack, body, client):
    ack()
    
    snapshot_id = body["actions"][0]["selected_option"]["value"]
    mode = body["state"]["values"]["restore_mode"]["mode_select"]["selected_option"]["value"]
    
    controller = RecoveryController(workspace_path)
    success, msg = controller.execute_recovery(
        task_id="EPIC-001",
        snapshot_id=snapshot_id,
        mode=mode,
        reason="manual_slack_recovery",
    )
    
    client.chat_postMessage(
        channel="C0AU106JJ4C",  # #mechanic
        text=f"{'✅' if success else '❌'} Recovery: {msg}",
    )
```

### Pattern C: Recovery Points in n8n Workflows

```
[PR Generation Node]
  → [Auto-Commit Step 1]
  → [Validate PR Node]
    → On Error: [Mark Recovery Point] → [Alert #mechanic]
  → [Auto-Commit Step 2]
  → [Merge PR Node]
    → On Error: [Execute Fast Recovery] → Retry
  → [Auto-Commit Step 3]
```

---

---
Part of: [[skills/hybrid-checkpoint-snapshots/SKILL.md]]
