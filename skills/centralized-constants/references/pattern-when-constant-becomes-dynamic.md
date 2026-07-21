# Pattern: When Constant Becomes Dynamic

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
