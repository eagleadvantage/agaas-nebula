# Pattern: Basic Constants Module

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
