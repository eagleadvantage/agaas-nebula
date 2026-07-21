# Usage Patterns

### Pattern 1: Manual File Change + Approval

```python
# From n8n Code node or external caller:
from tools.diff_engine import DiffEngine
from tools.slack_formatter import SlackFormatter

engine = DiffEngine()
formatter = SlackFormatter()

# 1. Read original file
with open("src/main.py") as f:
    before = f.read()

# 2. Compute proposed changes
after = before.replace("x = 1", "x = 2")
blocks = engine.compute_diff(before, after)

# 3. Post approval request to Slack
for block in blocks:
    request = ApprovalRequest(
        file_path="src/main.py",
        before_text=block.before,
        after_text=block.after,
        line_number=block.line_number,
        change_id=f"change-{uuid.uuid4()}"
    )
    msg = formatter.format_approval_request(request)
    # Post to Slack (n8n handles this)
```

### Pattern 2: Automated PR Review + Approval

```python
# Workflow receives GitHub PR diff
# 1. Parse diff blocks from GitHub
# 2. For each changed file:
blocks = engine.compute_diff(original_content, pr_content)
# 3. Post approval for review
# 4. On approval, merge PR
```

### Pattern 3: Template-Based Transformations

```python
# Pre-defined transformation templates
templates = {
    "upgrade_django": "from django import forms",
    "modernize_imports": "import os"
}

# 1. Load template and apply to file
# 2. Compute diff
# 3. Post for approval
# 4. Apply on approval
```

---
