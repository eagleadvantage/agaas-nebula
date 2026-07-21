# Performance Benchmarks

**Restore Times (empirical, workspace size in parentheses):**

| Operation | Time | Size |
|-----------|------|------|
| Fast restore (git reset) | <50ms | 1MB |
| Fast restore (git reset) | ~100ms | 100MB |
| Fast restore (git reset) | ~200ms | 1GB |
| Full restore (replay) | ~1s | 1MB + small session |
| Full restore (replay) | ~1.5s | 100MB + medium session |
| Full restore (replay) | ~3s | 1GB + large session |

**Storage:**
- ~1.2x workspace size per snapshot (git deduplication)
- Old snapshots cleanup after >100 kept

---

---
Part of: [[skills/hybrid-checkpoint-snapshots/SKILL.md]]
