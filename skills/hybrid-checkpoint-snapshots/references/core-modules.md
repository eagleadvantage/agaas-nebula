# Core Modules

### 1. git_shadow.py
Parallel git repository for workspace state tracking.

```python
from tools.git_shadow import GitShadow

shadow = GitShadow(workspace_path="~/.openclaw/workspace")
shadow.init()  # Initialize .shadow/ repo

# After major task step
commit_hash = shadow.commit(
    task_id="EPIC-001",
    step=1,
    message="Applied PR template",
    metadata={"pr_id": "PR-123", "model": "sonnet-4.6"},
)

# View history
history = shadow.log(task_id="EPIC-001")

# Restore from checkpoint
success, msg = shadow.restore(commit_hash)
```

**Key Methods:**
- `init()` - Initialize shadow repo (idempotent)
- `commit(task_id, step, message, metadata)` - Save workspace state
- `restore(commit_hash)` - Restore files to commit state
- `log(limit, task_id)` - Get commit history
- `mark_recovery_point(name, commit_hash)` - Tag important commits
- `cleanup(keep_commits)` - Prune old commits
- `status()` - Get repo stats

**Output:** `~/.openclaw/workspace/.shadow/` (git repo) + `SHADOW_META.json` (commit tracking)

---

### 2. hybrid_persistence.py
Dual-layer checkpoint system (git + context-mode).

```python
from tools.hybrid_persistence import HybridPersistence

hybrid = HybridPersistence(workspace_path)
hybrid.git_shadow.init()

# Dual-commit: git + context snapshot
git_hash, snapshot_id = hybrid.dual_commit(
    task_id="EPIC-001",
    step=1,
    message="Generated PR",
    session_snapshot={
        "pr_body": "...",
        "files_changed": 3,
        "model_used": "sonnet-4.6",
    },
    metadata={"cost_usd": 0.045},
)

# Fast restore (workspace files only)
success, msg = hybrid.restore(mode="fast", commit_hash=git_hash)

# Full restore (replay session)
success, msg = hybrid.restore(mode="full", snapshot_id=snapshot_id)

# Verify both layers are in sync
consistent, msg = hybrid.verify_consistency(git_hash)

# List available checkpoints
snapshots = hybrid.list_snapshots(task_id="EPIC-001")
commits = hybrid.list_commits(task_id="EPIC-001")
```

**Key Methods:**
- `dual_commit(task_id, step, message, session_snapshot, metadata)` - Save both layers
- `restore(mode, commit_hash, snapshot_id)` - Restore workspace or full state
- `verify_consistency(commit_hash)` - Check git+snapshot alignment
- `list_snapshots(task_id, limit)` - Get available snapshots
- `list_commits(task_id, limit)` - Get git history
- `mark_recovery_point(name, commit_hash, snapshot_id)` - Tag checkpoints
- `cleanup(keep_commits, keep_snapshots)` - Prune old data
- `status()` - Get persistence status

**Output:** `~/.openclaw/workspace/.snapshots/` (JSON snapshots) + `INDEX.json` (tracking)

---

### 3. recovery_controller.py
Recovery UI, circuit breaker, and orchestration.

```python
from tools.recovery_controller import RecoveryController

controller = RecoveryController(workspace_path)

# Build Slack modal for recovery selection
modal = controller.build_recovery_modal(task_id="EPIC-001")
# Returns JSON for Slack interactive modal

# Execute recovery with circuit breaker
success, msg = controller.execute_recovery(
    task_id="EPIC-001",
    snapshot_id="EPIC-001-3-1703275200",
    mode="fast",  # or "full"
    reason="manual_user_request",
)

# Get recovery summary
summary = controller.build_recovery_summary(task_id="EPIC-001")

# View recovery history
history = controller.list_recovery_history(task_id="EPIC-001")

# Check status
status = controller.get_status()
```

**Circuit Breaker:**
- Max 5 recovery attempts per task per hour
- Trips if exceeded
- Posts alert to #mechanic when tripped
- Manual reset available

**Key Methods:**
- `build_recovery_modal(task_id)` - Generate Slack modal
- `execute_recovery(task_id, snapshot_id, mode, reason)` - Run recovery with protection
- `track_recovery_attempt(task_id, success, reason, details)` - Log attempt
- `list_recovery_history(task_id, limit)` - Get recovery log
- `build_recovery_summary(task_id)` - Get task recovery state
- `get_status()` - Get controller status

**Output:** `logs/recovery_history.log` (JSON lines), Slack #mechanic posts (future)

---

---
Part of: [[skills/hybrid-checkpoint-snapshots/SKILL.md]]
