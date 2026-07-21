# Part 3: Session Guide Injection (Recovery Context)

After compaction, the model resumes with fresh context. A **Session Guide** re-hydrates it with just enough information to continue seamlessly.

The guide is injected as the **first system message** in the resumed session.

### Session Guide Structure (15 Recovery Categories)

```markdown
# SESSION GUIDE -- Resume After Compaction

**Compaction timestamp:** 2026-04-24T20:45:00Z
**Session ID:** asa-2026-04-24-session-3
**Context usage before compaction:** 92%
**Time since last action:** 5 minutes

---

---
Part of: [[skills/session-state-persistence/SKILL.md]]
