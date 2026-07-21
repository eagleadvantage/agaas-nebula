# Summary

Session state persistence is **not optional** for multi-hour workflows or agents facing context pressure. It transforms compaction from a "start over" moment into a seamless resume.

**The core pattern:**
1. Capture events (what happened)
2. Build snapshots (summary for recovery)
3. Inject Session Guide (re-hydration before compaction)
4. Resume (agent knows what to do)

**The goal:** Agent wakes up after compaction and never asks "what were we doing?" again.

---

_Skill authored: 2026-04-24_
_Status: Operational, tested with ORCHESTRATOR dispatch workflow_
_Maintainer: State Persistence Specialist_

---

---
Part of: [[skills/session-state-persistence/SKILL.md]]
