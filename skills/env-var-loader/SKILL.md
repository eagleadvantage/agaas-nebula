---
name: env-var-loader
description: >-
  Load and manage environment variables from .env files and system configuration.
version: 1.0.0
author: Unknown
trigger-phrases:
  - "load environment variables"
  - "read .env file"
  - "inject secrets safely"
  - "manage config loader"
  - "prevent cred exposure"
---

# Environment Variable Loader
## What This Skill Owns Exclusively

- Core functionality as described above
- Related features in this domain



Canonical skill for robust credential and config loading. Handles .env files and environment variables that may have been hand-edited or exported from shell scripts.

**Problem:** Environment variables often come from shell scripts (.env files, exports, handwritten configs). These may contain:
- `export` prefix (`export SLACK_TOKEN=...`)
- Quoted values (`"value with spaces"` or `'value'`)
- Escaped characters
- Default values

Standard `os.environ.get()` or `.strip()` does not handle these cases.

**Solution:** Parse environment variables with shell-aware syntax support.

## Pattern: Basic Credential Loading

Use this for tokens, API keys, and secrets:

```python
import os

def get_env_string(key: str, default: str = "") -> str:
    """Get environment variable, handling export prefix and quotes."""
    value = os.environ.get(key, default).strip()
    
    # Remove 'export ' prefix if present (case-insensitive)
    if value.lower().startswith("export "):
        value = value[7:].strip()
    
    # Remove surrounding quotes (single or double)
    if (value.startswith('"') and value.endswith('"')) or \
       (value.startswith("'") and value.endswith("'")):
        value = value[1:-1]
    
    return value
```

**Usage:**

```python
slack_token = get_env_string("SLACK_BOT_TOKEN")
api_key = get_env_string("OPENAI_API_KEY", default="")
```

**Handles:**
- `SLACK_BOT_TOKEN=value` → `value`
- `export SLACK_BOT_TOKEN=value` → `value`
- `SLACK_BOT_TOKEN="value"` → `value`
- `export SLACK_BOT_TOKEN='value'` → `value`
- `SLACK_BOT_TOKEN="value with spaces"` → `value with spaces`

## Pattern: Loading from .env Files

When loading from a `.env` file (rather than environment):

```python
from pathlib import Path

def load_env_file(env_path: Path) -> dict:
    """Parse .env file with shell-compatible syntax."""
    env = {}
    
    if not env_path.exists():
        return env
    
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            
            # Skip comments and empty lines
            if not line or line.startswith("#"):
                continue
            
            # Parse KEY=VALUE
            if "=" not in line:
                continue
            
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()
            
            # Remove 'export ' prefix
            if value.lower().startswith("export "):
                value = value[7:].strip()
            
            # Remove quotes
            if (value.startswith('"') and value.endswith('"')) or \
               (value.startswith("'") and value.endswith("'")):
                value = value[1:-1]
            
            env[key] = value
    
    return env
```

**Usage:**

```python
env = load_env_file(Path(".env"))
slack_token = env.get("SLACK_BOT_TOKEN", "")
```

## Pattern: Optional Variables with Validation

When a credential is required:

```python
def get_env_required(key: str) -> str:
    """Get environment variable; raise ValueError if missing or empty."""
    value = get_env_string(key).strip()
    
    if not value:
        raise ValueError(f"Missing required credential: {key}")
    
    return value
```

**Usage:**

```python
try:
    slack_token = get_env_required("SLACK_BOT_TOKEN")
except ValueError as e:
    sys.stderr.write(f"FATAL: {e}\n")
    sys.exit(2)
```

## Gotchas

**Gotcha #1: Multiple `=` signs**

Environment variables may contain `=` in the value (e.g., base64-encoded keys):
```python
# WRONG: Splits on every = sign
key, value = line.split("=")

# RIGHT: Split on first = only
key, value = line.split("=", 1)
```

**Gotcha #2: Quotes inside quotes**

Nested quotes are not handled:
```
# This works:
API_KEY="abc123"

# This doesn't (embedded quote):
API_KEY="abc\"123"
```

Use shell-compatible escaping if needed, or document that complex values should be in separate files.

**Gotcha #3: Export without value**

Some shell exports have no value:
```sh
# This is valid shell but produces no value
export MY_VAR
```

Validate and default gracefully:
```python
value = get_env_string("MY_VAR", default="")  # Default to empty
```

**Gotcha #4: Case sensitivity**

Environment variable names are case-sensitive. Use consistent casing:
```python
# WRONG: Inconsistent casing
slack_token = get_env_string("slack_bot_token")

# RIGHT: Match actual env var name (usually UPPERCASE)
slack_token = get_env_string("SLACK_BOT_TOKEN")
```

**Gotcha #5: Whitespace in quoted values**

Leading/trailing spaces inside quotes are preserved:
```
PADDED=" value "  # Result: " value " (with spaces)
NORMAL=value      # Result: "value" (no spaces)
```

Decide: do you want to preserve internal whitespace? Document this for callers:
```python
# Preserve internal whitespace in quoted values
if (value.startswith('"') and value.endswith('"')) or \
   (value.startswith("'") and value.endswith("'")):
    internal_value = value[1:-1]  # Keep as-is
    env[key] = internal_value
else:
    env[key] = value.strip()  # Trim unquoted values
```

## Implementation Reference

Real implementations in use:
- `skills/watcher/bin/common.py` -- `slack_bot_token()`
- `agents/messenger/bin/common.py` -- configuration with `load_yaml()`

## Validation

Before using environment variable loading:
1. Verify the variable name matches the actual environment variable (case-sensitive)
2. Document expected format (with or without quotes, with or without export)
3. Provide defaults for optional variables
4. Use `get_env_required()` for mandatory credentials
5. Test with hand-crafted .env files that include quotes, spaces, and export prefixes
6. Log which variables were loaded (never log the values themselves)

---

## See Also (Cross-References)

**Environment variable management:**
- [[skills/json-safe-file-writing/SKILL.md]] -- file operation patterns
- [[AGENTS.md#Failures to Never Repeat]] -- always check .env first
