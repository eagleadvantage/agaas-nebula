# Advanced: Custom Snapshot Handlers

Extend recovery for domain-specific logic:

```python
class CustomRecoveryController(RecoveryController):
    def execute_recovery(self, task_id, snapshot_id, mode="fast", reason=""):
        # Pre-recovery hook: cleanup tmp files, close db connections
        self._cleanup_before_recovery()
        
        # Execute base recovery
        success, msg = super().execute_recovery(task_id, snapshot_id, mode, reason)
        
        # Post-recovery hook: restart services, validate state
        if success:
            self._validate_after_recovery()
        
        return success, msg
```

---

---
Part of: [[skills/hybrid-checkpoint-snapshots/SKILL.md]]
