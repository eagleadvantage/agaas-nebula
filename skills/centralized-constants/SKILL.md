---
name: centralized-constants
description: >-
  Organize constants, timeouts, channel IDs, and config in a single canonical
  module. Use when building agents or tools with multiple entry points that need
  shared configuration, preventing duplication and drift across files.
version: 1.0.0
author: ASA
trigger-phrases:
  - "centralized constants"
  - "shared configuration"
  - "prevent duplication"
  - "constant management"
  - "trigger phrase 5"
---

## What This Skill Owns Exclusively

[See metadata.owns for the authoritative list]


# Centralized Constants

Canonical skill for organizing constants and configuration. All agents sharing configuration MUST use this pattern to prevent duplication and silent drift.

**Problem:** Constants (timeouts, IDs, URLs, secrets) are often scattered across multiple files. When a timeout needs to change, you edit one file but miss another. The fleet operates on different values. Silent failures. Unreliable behavior.

**Solution:** Single `common.py` module as the canonical source for all constants. All entry points import from this module.

## Pattern: Basic Constants Module

Create `bin/common.py` or `scripts/common.py` in the agent/skill directory:

```python
"""
bin/common.py -- Shared constants for MyAgent.

Centralizes:
- API timeouts
- Slack channel IDs
- Reaction names
- Webhook URLs
- Path constants
"""

import os
from typing import Dict

# ============================================================================
# API Timeouts (seconds)
# ============================================================================

SLACK_API_TIMEOUT_SEC = 15
WEBHOOK_TIMEOUT_SEC = 30
APPROVAL_WATCHER_INTERVAL_SEC = 3

# ============================================================================
# Slack Channel & User IDs
# ============================================================================

MAIN_CHANNEL_ID = "C0ATS6FMK8D"
FEEDBACK_CHANNEL_ID = "C0ATTK76E5U"
TEST_CHANNEL_ID = "C0AUF4ZJED8"

MIDO_G_USER_ID = "U0APB9X9DRA"
ADMIN_USER_IDS = [
    "U0APB9X9DRA",  # the owner
    "U0ATS8SG99U",  # Annabel
]

# ============================================================================
# Slack Reactions (emoji names)
# ============================================================================

REACTION_APPROVE = "eagle"
REACTION_REJECT_X = "x"
REACTION_REJECT_SIGN = "no_entry_sign"

# ============================================================================
# Path Constants
# ============================================================================

import pathlib

WORKSPACE_ROOT = pathlib.Path(os.environ.get(
    "OPENCLAW_WORKSPACE",
    pathlib.Path.home() / ".openclaw" / "workspace"
))

AGENT_HOME = WORKSPACE_ROOT / "agents" / "myagent"
CONFIG_DIR = AGENT_HOME / "config"
LOG_DIR = AGENT_HOME / "log"
QUEUE_DIR = AGENT_HOME / "queue"

# ============================================================================
# URL & Service Endpoints
# ============================================================================

SLACK_API_BASE = "https://slack.com/api"
N8N_BASE_URL = os.environ.get("N8N_BASE_URL", "http://localhost:5678")

# ============================================================================
# Helpers: Load from environment with validation
# ============================================================================

def slack_bot_token() -> str:
    """Get Slack bot token from environment.
    
    Handles shell-compatible formats:
    - SLACK_BOT_TOKEN=value
    - export SLACK_BOT_TOKEN=value
    - SLACK_BOT_TOKEN="value with spaces"
    """
    from env_var_loader import get_env_string
    return get_env_string("SLACK_BOT_TOKEN")

def openai_api_key() -> str:
    """Get OpenAI API key from environment (required)."""
    from env_var_loader import get_env_required
    return get_env_required("OPENAI_API_KEY")
```

## Pattern: Organizing by Category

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

## Pattern: When Constant Becomes Dynamic

Sometimes a "constant" turns out to be load-time configurable:

```python
"""
bin/common.py -- Constants with runtime configuration.
"""

import os
from pathlib import Path

class Config:
    """Load from environment, with defaults."""
    
    @staticmethod
    def slack_api_timeout_sec() -> int:
        """Get from env, default 15 seconds."""
        return int(os.environ.get("SLACK_API_TIMEOUT_SEC", "15"))
    
    @staticmethod
    def workspace_root() -> Path:
        """Get workspace root from env or default."""
        return Path(os.environ.get(
            "OPENCLAW_WORKSPACE",
            Path.home() / ".openclaw" / "workspace"
        ))
    
    @staticmethod
    def agent_name() -> str:
        """Get agent name from env (required)."""
        name = os.environ.get("AGENT_NAME", "").strip()
        if not name:
            raise ValueError("AGENT_NAME environment variable is required")
        return name
```

**Usage:**

```python
from bin.common import Config

# Call as a method
timeout = Config.slack_api_timeout_sec()
root = Config.workspace_root()
```

## Gotchas

**Gotcha #1: Importing common.py creates circular dependency**

If `common.py` imports something that imports `common.py`:
```python
# common.py
from helpers import format_log  # Circular if helpers imports from common

# helpers.py
from common import LOG_DIR  # Oops, circular import
```

**Fix:** Keep `common.py` free of imports except for standard library:
```python
# WRONG: common.py should not import from your code
from my_helpers import format_log

# RIGHT: common.py imports only stdlib
import os
from pathlib import Path
```

**Gotcha #2: Constants changed during runtime**

If you change a constant after import:
```python
from common import SLACK_API_TIMEOUT_SEC

common.SLACK_API_TIMEOUT_SEC = 30  # Oops, changes only in one module
# Another module that imported earlier still uses 15
```

**Fix:** If values are truly dynamic, use config methods or load from files:
```python
# common.py
class Config:
    @staticmethod
    def slack_api_timeout() -> int:
        return int(os.environ.get("SLACK_API_TIMEOUT_SEC", "15"))

# Usage: Always call the method
timeout = Config.slack_api_timeout()  # Gets current value
```

**Gotcha #3: Env var loaded once at import**

If an environment variable changes after import:
```python
# common.py (BAD)
SLACK_TOKEN = os.environ.get("SLACK_BOT_TOKEN")

# Change env var later
os.environ["SLACK_BOT_TOKEN"] = "new-token"

# But SLACK_TOKEN still holds the old value
from common import SLACK_TOKEN  # Still "old-token"
```

**Fix:** Load at call time if values might change:
```python
# common.py (GOOD)
def slack_token() -> str:
    return os.environ.get("SLACK_BOT_TOKEN")

# Call at use time, always gets current value
token = slack_token()
```

**Gotcha #4: Too many constants in one file**

If `common.py` exceeds 200 lines, split by category:
```
bin/
├── common.py              # Paths, basic config
├── slack_config.py       # Slack channel IDs, reactions
├── api_config.py         # Timeouts, endpoints
└── env_config.py         # Environment variable loading
```

Keep each under 100 lines, then import them together:
```python
# bin/__init__.py
from .common import Paths, Config
from .slack_config import Slack
from .api_config import Services, Timeouts
```

## Implementation Reference

Real implementations in use:
- `skills/watcher/bin/common.py` -- Slack constants + credential loading
- `agents/messenger/bin/common.py` -- Path constants + config loading
- `skills/vibe-orchestrator/scripts/common.py` -- Lock timeouts + path resolution

## Validation Checklist

Before finalizing a constants module:
1. All hardcoded values that appear in multiple files are moved here
2. No imports from outside the standard library (except env_var_loader)
3. File is under 200 lines (split if larger)
4. Every constant has a clear comment explaining its purpose
5. Timeouts/intervals are in consistent units (seconds, milliseconds, etc.)
6. Path constants use `Path()` not strings
7. IDs and tokens are loaded from environment, not hardcoded
8. All entry points import from this module
9. No mutable default values (e.g., avoid `ADMIN_IDS = []`)
10. Environment variables are validated at load time

## Known Gotchas

See references and operational notes for known limitations.

---

## See Also (Cross-References)

**Centralized configuration:**
- [[WORKSPACE_PHILOSOPHY.md]] -- workspace organization rules
- [[config/router-config.json]] -- model configuration example
