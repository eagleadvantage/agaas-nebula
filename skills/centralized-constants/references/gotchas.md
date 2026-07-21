# Gotchas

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
