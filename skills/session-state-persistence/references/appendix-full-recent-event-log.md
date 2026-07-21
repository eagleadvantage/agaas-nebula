# Appendix: Full Recent Event Log

[Full event log in JSON, if Tier 2 snapshot is available]
```

### Session Guide Injection Pattern

```python
def inject_session_guide(snapshot, session_id, filepath=None):
    """
    Create a Session Guide from snapshot.
    This will be the first system message in the resumed session.
    """
    
    guide_md = f"""# SESSION GUIDE -- Resume After Compaction

**Compaction timestamp:** {snapshot['compaction_timestamp']}
**Session ID:** {session_id}
**Context usage before compaction:** {snapshot['tier_1']['cost_tracking'].get('context_percent', '?')}%

---

---
Part of: [[skills/session-state-persistence/SKILL.md]]
