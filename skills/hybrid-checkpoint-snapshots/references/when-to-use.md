# When to Use

✅ **Use when:**
- Task fails mid-execution and needs rollback
- PR generation hit an error and needs to revert
- Workspace state diverged from expected
- Need precise step-level recovery granularity
- Want to test recovery logic without destructive changes

❌ **Don't use for:**
- Undo individual code changes (use git blame)
- Recovering deleted files (use git reflog)
- Rolling back production data (use DB snapshots)
- Real-time sync across machines (use rsync)

---

---
Part of: [[skills/hybrid-checkpoint-snapshots/SKILL.md]]
