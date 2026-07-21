# Maintenance

### Initialize System

```bash
cd ~/.openclaw/workspace

# Initialize git shadow repo
python3 tools/git_shadow.py init

# Verify
python3 tools/git_shadow.py status
```

### Monitor Status

```bash
# Check git shadow stats
python3 tools/git_shadow.py status

# Check hybrid persistence
python3 tools/hybrid_persistence.py status

# Get recovery status
python3 tools/recovery_controller.py status

# View recovery history
python3 tools/recovery_controller.py history EPIC-001
```

### Cleanup Old Checkpoints

```python
from tools.hybrid_persistence import HybridPersistence

hybrid = HybridPersistence(workspace_path)
hybrid.cleanup(keep_commits=100, keep_snapshots=100)
```

### Troubleshooting

**Snapshot missing for commit:**
```bash
# Verify consistency
python3 -c "
from tools.hybrid_persistence import HybridPersistence
h = HybridPersistence('~/.openclaw/workspace')
consistent, msg = h.verify_consistency('abc123')
print(msg)
"
```

**Circuit breaker tripped:**
```python
from tools.recovery_controller import RecoveryController

controller = RecoveryController(workspace_path)
# Manual reset
controller.circuit_breaker.reset(task_id="EPIC-001")
```

---

---
Part of: [[skills/hybrid-checkpoint-snapshots/SKILL.md]]
