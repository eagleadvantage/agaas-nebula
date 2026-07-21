# Part 7: Implementation Checklist

Before deploying session state persistence:

- [ ] Define event capture schema for your agent/workflow
- [ ] Choose storage layer: SQLite (high volume), JSON (lightweight), or n8n state
- [ ] Implement event capture after every significant tool call or decision
- [ ] Build Tier 0 (critical resume) and Tier 1 (recovery) snapshots
- [ ] Generate Session Guide template (use 15 categories above)
- [ ] Test compaction recovery: simulate `/compact` signal, load Session Guide, resume task
- [ ] Document where snapshots are stored and how to access them
- [ ] Add snapshot rebuild trigger: every 30 min OR context > 80%
- [ ] Test blocker recovery: create a blocker, compact, resume, verify blocker is known
- [ ] Add cost tracking: every event logs model + tokens + cost
- [ ] Validate snapshot ≤ 2 KB for Tier 1
- [ ] Integration test: full workflow with simulated compaction

---

---
Part of: [[skills/session-state-persistence/SKILL.md]]
