# Components

### 1. Diff Engine (Phase 1 Complete)

**Module:** `tools/diff_engine.py`

**Core Classes:**
- `DiffBlock` -- Dataclass representing a single change with context lines
- `DiffEngine` -- Main diff computation engine

**Key Methods:**

```python
# Compute diffs using Myers algorithm
blocks = engine.compute_diff(before_text, after_text)

# Parse SEARCH/REPLACE format
blocks = engine.parse_search_replace(content)

# Apply diffs to text (with conflict detection)
result, success = engine.apply_diff_blocks(original, blocks, strict=True)

# Detect merge conflicts
conflicts = engine.detect_conflicts(before, after, current)
```

**Usage Example:**

```python
from tools.diff_engine import DiffEngine

engine = DiffEngine(context_lines=3)

# Compute diff
blocks = engine.compute_diff(
    before="def foo():\n    pass",
    after="def foo(x):\n    return x"
)

# Each block has:
# - before, after (the change)
# - context_before, context_after (surrounding lines)
# - line_number, search_replace_format
# - is_conflict flag

# Apply to new text
result, success = engine.apply_diff_blocks(new_text, blocks)
```

**Unit Tests:** 10/10 passing
- Simple edits, multi-line changes, deletions, insertions
- SEARCH/REPLACE format parsing
- Empty lines, whitespace, large blocks
- Edge cases and no-op diffs

---

### 2. Slack Formatter (Phase 2 Complete)

**Module:** `tools/slack_formatter.py`

**Core Classes:**
- `ApprovalRequest` -- Dataclass for structured approval requests
- `SlackFormatter` -- Converts diffs to Slack message blocks

**Key Methods:**

```python
# Format change as approval request
msg = formatter.format_approval_request(request)
# Returns: {'blocks': [...], 'text': '...'}

# Format merge conflict notification
msg = formatter.format_conflict_notification(file_path, original, desired, current)

# Format approval result (for thread reply)
msg = formatter.format_approval_result(change_id, approved=True, file_path, reason)

# Parse button action from Slack payload
action = formatter.parse_button_action(payload)
# Returns: {action_type, change_id, user_id, timestamp, response_url}
```

**Slack UI Features:**
- Header with change type indicator
- Side-by-side code preview (before/after)
- Three action buttons:
  - ✅ "Allow Once" -- Apply change, do not remember
  - ⭐ "Always Allow" -- Apply and whitelist file/pattern
  - ❌ "Reject" -- Skip change, revert if applied
- Threaded discussion support
- 1-hour timeout indicator
- Conflict notifications with triple-view (original/desired/current)

**Usage Example:**

```python
from tools.slack_formatter import SlackFormatter, ApprovalRequest

formatter = SlackFormatter(workspace_token="xoxb-...")

request = ApprovalRequest(
    file_path="src/main.py",
    before_text="x = 1",
    after_text="x = 2",
    context_before=["# setup"],
    context_after=["# usage"],
    line_number=42,
    change_id="change-uuid-001",
    description="Bump counter initialization"
)

msg = formatter.format_approval_request(request)

# Post to Slack
client.chat_postMessage(channel="#approvals", **msg)
```

**Unit Tests:** 5/5 passing
- Approval request formatting
- Conflict notification formatting
- Result messages
- Button action parsing
- Code truncation for large blocks

---

### 3. n8n Workflow (Phase 3 - Skeleton)

**File:** `n8n-workflows/cline-diff-approval-workflow.json`

**Workflow Flow:**
1. **Trigger:** Webhook or manual input (file path + changes)
2. **Compute Diffs:** Call `diff_engine.compute_diff()`
3. **Post to Slack:** Format with `slack_formatter` and post message
4. **Wait for Approval:** Listen for button reactions (1-hour timeout)
5. **Apply or Reject:** On approval, apply diffs; on reject, abort
6. **Notify Result:** Post result message to thread
7. **Error Handling:** Revert changes if approval fails

**Node Types Used:**
- Webhook Trigger
- Code (Python) -- diff computation
- HTTP Request -- Slack API calls
- Wait (Workflow) -- approval timeout
- If/Switch -- decision logic
- Error Workflow -- cleanup and revert

---
