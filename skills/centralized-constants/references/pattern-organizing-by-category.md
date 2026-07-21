# Pattern: Organizing by Category

When you have many constants, organize by category to make the module easier to navigate:

```python
"""
bin/common.py -- Agent constants organized by category.
"""

import os
from pathlib import Path
from typing import Dict

# ============================================================================
# SECTION 1: Timeouts & Intervals
# ============================================================================

class Timeouts:
    SLACK_API_SEC = 15
    WEBHOOK_SEC = 30
    APPROVAL_WATCHER_INTERVAL_SEC = 3
    PROPOSAL_EXECUTION_SEC = 60
    PROPOSAL_APPROVAL_TIMEOUT_HOURS = 24

# ============================================================================
# SECTION 2: Slack IDs & Reactions
# ============================================================================

class Slack:
    # Channels
    MAIN_CHANNEL = "C0ATS6FMK8D"
    FEEDBACK_CHANNEL = "C0ATTK76E5U"
    TEST_CHANNEL = "C0AUF4ZJED8"
    
    # Users
    MIDO_G = "U0APB9X9DRA"
    ADMIN_IDS = ["U0APB9X9DRA", "U0ATS8SG99U"]
    
    # Reactions
    APPROVE = "eagle"
    REJECT = "x"
    ESCALATE = "warning"

# ============================================================================
# SECTION 3: Paths
# ============================================================================

class Paths:
    WORKSPACE = Path(os.environ.get(
        "OPENCLAW_WORKSPACE",
        Path.home() / ".openclaw" / "workspace"
    ))
    
    AGENT_HOME = WORKSPACE / "agents" / "myagent"
    CONFIG = AGENT_HOME / "config"
    LOGS = AGENT_HOME / "log"
    QUEUE = AGENT_HOME / "queue"

# ============================================================================
# SECTION 4: URLs & Endpoints
# ============================================================================

class Services:
    SLACK_API = "https://slack.com/api"
    N8N = os.environ.get("N8N_BASE_URL", "http://localhost:5678")
    OPENAI = "https://api.openai.com/v1"
```

**Usage:**

```python
from bin.common import Timeouts, Slack, Paths, Services

# Use dot notation for clarity
slack_timeout = Timeouts.SLACK_API_SEC
main_channel = Slack.MAIN_CHANNEL
logs_dir = Paths.LOGS
```
