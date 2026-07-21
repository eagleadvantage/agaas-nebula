# Error Handling

### Merge Conflicts

When a change cannot be applied (original text not found in current file):
1. Diff engine detects conflict via `detect_conflicts()`
2. Slack formatter creates conflict notification
3. Workflow skips auto-apply
4. Posts conflict message with triple-view (original/desired/current)
5. Human reviews and decides merge strategy

### Timeout

If no approval within 1 hour:
1. Workflow terminates the approval request
2. Posts timeout notification
3. Change is NOT applied
4. Requires manual re-submission

### Invalid Input

- Missing file path → reject with error message
- Binary files → skip (not diffable)
- Large diffs (>10MB) → split into smaller blocks
- Permission denied → post error in thread

---
