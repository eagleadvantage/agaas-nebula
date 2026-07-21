# Overview

A dual-layer persistence system combining git shadow repos with context-mode snapshots for ultra-fast workspace recovery and full task+state replay.

**Architecture:**
- **Layer 1 (Git Shadow):** Parallel git repo tracking workspace file state. Fast reset (<100ms).
- **Layer 2 (Context-Mode Snapshots):** JSON snapshots of full session + workspace state. Enables full replay (1-2s).
- **Recovery UI:** Slack modal for "Restore to Step X" with circuit breaker protection.

**Key Metrics:**
- Fast restore: <100ms (git reset)
- Full restore: 1-2s (replay)
- Max recovery attempts per hour: 5 (circuit breaker)
- Supported state sizes: 1MB-1GB+

---

---
Part of: [[skills/hybrid-checkpoint-snapshots/SKILL.md]]
