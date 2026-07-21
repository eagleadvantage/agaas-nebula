# Proven Write Patterns

All patterns below work because they bypass JSON serialization. Use them based on your situation.

---

## Pattern 1: Simple Append (Printf)

**When to use:** Adding text to an existing file without special characters.

```bash
printf '%s\n' "content here" >> /path/to/file.txt
```

**Why it works:** `printf` is a shell builtin. The content goes directly to the file, never through JSON.

**Example: Append a line to HEARTBEAT.md**

```bash
printf '%s\n' "## New section" >> ~/.openclaw/workspace/HEARTBEAT.md
```

---

## Pattern 2: Complex Content with Python Subprocess

**When to use:** Writing files with Python syntax, backticks, escape sequences, or any special characters.

**Method A: Direct write with triple-quotes**

```python
import sys
content = '''
def hello():
    return "world"
    # backticks work fine: `echo test`
'''
open('/path/to/file.py', 'w').write(content)
```

Execute via:
```bash
python3 -c "content_here" 
```

**Example: Write a Python file with f-string and backticks**

```bash
python3 << 'ENDOFPYTHON'
content = '''def process(name):
    result = f"Hello {name}"
    # backticks: `pytest`
    return result
'''
open('~/.openclaw/workspace/tools/script.py', 'w').write(content)
ENDOFPYTHON
```

**Method B: Append mode for multi-line Python**

```bash
python3 << 'ENDOFPYTHON'
content = '''
def new_function():
    pass
'''
open('/path/to/file.py', 'a').write(content)
ENDOFPYTHON
```

**Why it works:** Python's triple-quote strings handle backticks, dollar signs, escape sequences, and most special characters natively. The shell passes the block directly to Python, no JSON layer.

---

## Pattern 3: Complete File Rewrite with Heredoc + Move

**When to use:** Rewriting an entire file, especially .sh scripts or complex content.

**Heredoc pattern:**

```bash
cat > /tmp/newfile.ext << 'ENDOFFILE'
[entire content here with all special chars]
ENDOFFILE

mv /tmp/newfile.ext /final/path/file.ext
```

**Why it works:** The heredoc syntax preserves all content literally. The shell writes directly to a temp file, then moves it atomically. No JSON, no escaping needed.

**Example: Write a complete shell script**

```bash
cat > /tmp/monitor.sh << 'ENDOFFILE'
#!/bin/bash
# Monitor workflow
docker exec asa_postgres psql -U acme_n8n -d n8n -c \
  'SELECT id, status FROM execution_entity WHERE startedAt > NOW() - INTERVAL 30 minutes;'

# Backticks and $() work fine:
RESULT=$(curl -s http://localhost:5678/api/workflows)
echo "Result: $RESULT"
ENDOFFILE

chmod +x /tmp/monitor.sh
mv /tmp/monitor.sh ~/.openclaw/workspace/tools/monitor.sh
```

**Example: Write a JSON file**

```bash
cat > /tmp/config.json << 'ENDOFJSON'
{
  "webhook": "https://example.com/hook",
  "secret": "abc$def_123",
  "pattern": "foo\\bar",
  "note": "backticks: `echo test`"
}
ENDOFJSON

mv /tmp/config.json ~/.openclaw/workspace/config/config.json
```

**Important:** Use `'ENDOFFILE'` (single quotes around the delimiter) to prevent shell expansion. If you need variable expansion, use `ENDOFFILE` without quotes (careful -- everything in the block will expand).

---

## Pattern 4: Append via Heredoc

**When to use:** Adding a multi-line block to an existing file with special characters.

```bash
cat >> /path/to/file.ext << 'ENDOFBLOCK'
[multi-line content]
ENDOFBLOCK
```

**Example: Append Python code to a file**

```bash
cat >> ~/.openclaw/workspace/tools/helpers.py << 'ENDOFPY'

def new_helper():
    # Backticks and special chars: `pytest -v`
    pattern = r"foo\d+bar"
    return pattern
ENDOFPY
```

---

## Pattern 5: Variable Substitution (Careful!)

**When to use:** You need to insert a variable value, but the rest is literal.

```bash
FILENAME="/path/to/file.py"
cat > "$FILENAME" << 'ENDOFFILE'
# This content is LITERAL (no expansion)
ENDOFFILE
```

If you need ONE variable expanded:

```bash
TIMESTAMP=$(date +%s)
cat > /tmp/log.txt << ENDOFLOG
Log created: $TIMESTAMP
(no other expansion happens)
ENDOFLOG
```

**Warning:** Without quotes around the delimiter, ALL `$` variables and backticks will expand. Be careful not to expand unwanted content.

---

## Pattern 6: Conditional Append (Append Only If File Exists)

```bash
if [ -f "/path/to/file.txt" ]; then
  printf '%s\n' "new line" >> /path/to/file.txt
fi
```

---

## Pattern 7: Create File If Not Exists

```bash
cat > /path/to/file.txt << 'EOF'
content
EOF
```

This creates the file if it doesn't exist; overwrites if it does.

---

## Pattern 8: Append to File, Create If Needed

```bash
cat >> /path/to/file.txt << 'EOF'
content
EOF
```

---

## Real-World Examples

### Example 1: Add Python Function to Existing File

**File:** `~/.openclaw/workspace/tools/helpers.py`

```bash
cat >> ~/.openclaw/workspace/tools/helpers.py << 'ENDOFPY'

def validate_json(data):
    """Validate JSON with backticks in strings: `{"key": "value"}`"""
    import json
    try:
        return json.loads(data)
    except json.JSONDecodeError as e:
        return {"error": str(e)}
ENDOFPY
```

### Example 2: Write a Complete State File

**File:** `~/.openclaw/workspace/state/proposal-state.json`

```bash
cat > /tmp/proposal-state.json << 'ENDOFJSON'
{
  "proposals": [
    {
      "id": "KAN-3",
      "status": "pending",
      "created_at": 1776862368,
      "path": "~/.openclaw/workspace/watcher/proposal-KAN-3.md"
    }
  ],
  "lastCheck": 1776862368
}
ENDOFJSON

mv /tmp/proposal-state.json ~/.openclaw/workspace/state/proposal-state.json
```

### Example 3: Write Markdown with Backticks

**File:** `~/.openclaw/workspace/memory/2026-04-22.md`

```bash
cat >> ~/.openclaw/workspace/memory/2026-04-22.md << 'ENDOFMD'

## JSON Parse Error Fix

The error `jq: parse error: Invalid numeric literal` was fixed by creating a json-safe-file-writing skill.

Key patterns:
- Use `printf` for simple appends
- Use heredoc + move for complex rewrites
- Never use the edit tool on code files

Example:
```bash
cat > /tmp/script.py << 'ENDOFPY'
import sys
print("Hello, world!")
ENDOFPY
```
ENDOFMD
```

### Example 4: Write Shell Script with Dollar Signs and Backticks

**File:** `~/.openclaw/workspace/tools/deploy.sh`

```bash
cat > /tmp/deploy.sh << 'ENDOFSH'
#!/bin/bash
set -e

# Get current timestamp
TIMESTAMP=$(date +%s)
echo "Deploy started: $TIMESTAMP"

# Check n8n status
STATUS=$(curl -s http://localhost:5678/api/health)
echo "Status: $STATUS"

# Run validation (backticks also work)
RESULT=`pwd`
echo "Working directory: $RESULT"
ENDOFSH

chmod +x /tmp/deploy.sh
mv /tmp/deploy.sh ~/.openclaw/workspace/tools/deploy.sh
```

---

## Checklist Before Writing

Before executing ANY write operation:

- [ ] Does the content contain `code`? (Python, JSON, YAML, shell, etc.)
- [ ] Does it contain backticks? `` ` ``
- [ ] Does it contain dollar signs? `$`
- [ ] Does it contain backslashes? `\`
- [ ] Does it contain triple quotes? `"""` or `'''`
- [ ] Does it contain heredoc syntax? `<<EOF`

**If ANY of these are true:** Use printf, heredoc, or Python subprocess. **Never use the edit tool.**

**If NONE of these are true (plain text only):** You can use printf or the edit tool, but printf is always safer.

---
Part of: [[skills/json-safe-file-writing/SKILL.md]]
