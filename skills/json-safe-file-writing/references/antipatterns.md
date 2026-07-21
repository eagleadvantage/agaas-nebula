# Antipatterns: What Causes JSON Parse Errors

This document explains what goes wrong and why certain approaches fail.

---

## The Root Cause: JSON Serialization Layer

The editor tool (`filesystem__edit_file`, `edit`) and some file operations serialize their content through JSON before sending to the system. This means:

1. Your content gets converted to a JSON string
2. The system receives the JSON
3. JSON deserializes your content
4. The file gets written

**The problem:** Certain characters break this chain. When JSON serialization fails, you get:

```
jq: parse error: Invalid numeric literal at line 1, column 10
```

This error means the JSON layer cannot parse the serialized data. The file write never happens.

---

## What Breaks JSON Serialization

### 1. Backticks (`` ` ``)

**Why it breaks:** Backticks in the content get interpreted as special by the JSON parser.

```python
# BAD: Backticks break JSON
def run_test():
    result = `pytest -v`
    return result
```

When this goes through JSON serialization:
```json
{
  "content": "def run_test():\n    result = `pytest -v`"
}
```

The backtick inside the JSON string creates an invalid escape sequence.

**Solution:** Use heredoc or Python subprocess (see patterns.md).

---

### 2. Dollar Signs with Variable Expansion

**Why it breaks:** Dollar signs can be interpreted as variable markers. Depending on the serialization layer, `$variable` might expand before reaching JSON, or might confuse the parser.

```bash
# BAD: Dollar signs
STATUS=$(curl -s http://localhost:5678/api/health)
echo "Status: $STATUS"
```

**Solution:** Use heredoc (see patterns.md) or SSH append.

---

### 3. Backslashes (Escape Sequences)

**Why it breaks:** Backslashes are JSON escape characters. A backslash in your content must be escaped as `\\` in JSON.

```python
# BAD: Backslashes
pattern = r"foo\d+bar"
result = "C:\\Users\\admin\\file.txt"
```

When serialized to JSON, these might not escape correctly depending on the layer.

**Solution:** Use heredoc or Python subprocess.

---

### 4. Triple Quotes

**Why it breaks:** Triple quotes in the content can confuse the JSON parser about where strings begin/end.

```python
# BAD: Triple quotes
docstring = """
This is a docstring
with multiple lines
"""
```

JSON serialization might misinterpret the triple quotes.

**Solution:** Use heredoc or Python subprocess.

---

### 5. Nested Quotes

**Why it breaks:** If your content has nested quotes (single inside double, or vice versa), JSON might fail to escape properly.

```json
{
  "note": "She said \"hello\" and I replied with 'goodbye'"
}
```

Depending on the serialization, the nested quotes might not escape correctly.

**Solution:** Use heredoc.

---

### 6. Heredoc Syntax in Shell Scripts

**Why it breaks:** Heredoc markers (`<<EOF`, `<<HEREDOC`) can confuse JSON serialization.

```bash
# BAD: Heredoc in JSON
cat > /tmp/file.sh << 'EOF'
echo "test"
EOF
```

**Solution:** Use heredoc (the write method) to write this content, not the edit tool.

---

## Common Antipatterns

### Antipattern 1: Using the Edit Tool on Python Files

**WRONG:**
```python
# Don't do this:
edit("/path/to/file.py", edits=[
  {"oldText": "def old():", "newText": "def new():\n    # backtick: `pytest`"}
])
```

**Why it fails:** The edit tool serializes the new text through JSON. The backtick breaks the serialization.

**CORRECT:**
```bash
cat >> /path/to/file.py << 'ENDOFPY'
def new():
    # backtick: `pytest`
ENDOFPY
```

---

### Antipattern 2: Using Printf with Unquoted Variables

**WRONG:**
```bash
CONTENT="Line with $variable"
printf $CONTENT >> /path/to/file.txt
```

**Why it fails:** `$variable` expands before being written. If the variable contains special chars, the write fails.

**CORRECT:**
```bash
CONTENT="Line with \$variable"
printf '%s\n' "$CONTENT" >> /path/to/file.txt
```

Or better, use heredoc:
```bash
VARIABLE="value"
cat >> /path/to/file.txt << EOF
Line with $VARIABLE
EOF
```

---

### Antipattern 3: Trying to Edit JSON Files with the Edit Tool

**WRONG:**
```python
# Don't do this on JSON files:
edit("/path/to/config.json", edits=[
  {"oldText": '"key": "old"', "newText": '"key": "new\\value"'}
])
```

**Why it fails:** The double quotes and backslash in the new text break JSON serialization.

**CORRECT:**
```bash
cat > /tmp/config.json << 'ENDOFJSON'
{
  "key": "new\\value",
  "other": "data"
}
ENDOFJSON

mv /tmp/config.json /path/to/config.json
```

---

### Antipattern 4: Using the Edit Tool on Files with Code Examples

**WRONG:**
```python
# Don't edit markdown files like this:
edit("README.md", edits=[
  {"oldText": "## Old Section", "newText": "## New Section\n\n```python\ndef foo():\n    return `result`\n```"}
])
```

**Why it fails:** The backtick inside the code block breaks JSON serialization.

**CORRECT:**
```bash
cat >> README.md << 'ENDOFMD'

## New Section

```python
def foo():
    return `result`
```
ENDOFMD
```

---

### Antipattern 5: Forgetting Quotes in Heredoc

**WRONG:**
```bash
# Without quotes, variables expand (dangerous):
cat > /tmp/file.txt << ENDOFFILE
This will expand: $VARIABLE
This will expand: $(command)
ENDOFFILE
```

**CORRECT (if you want literal content):**
```bash
cat > /tmp/file.txt << 'ENDOFFILE'
This is literal: $VARIABLE
This is literal: $(command)
ENDOFFILE
```

---

### Antipattern 6: Not Using Triple Quotes in Python Subprocess

**WRONG:**
```bash
python3 -c "
content = 'Line with backtick: `test`'
open('/path/to/file.py', 'w').write(content)
"
```

**Why it fails:** Single quotes in the shell command might not escape the backtick properly.

**CORRECT:**
```bash
python3 << 'ENDOFPYTHON'
content = '''Line with backtick: `test`'''
open('/path/to/file.py', 'w').write(content)
ENDOFPYTHON
```

---

## Error Messages and What They Mean

### `jq: parse error: Invalid numeric literal at line 1, column 10`

**Meaning:** JSON parser encountered something that looks like a number but isn't valid. Usually caused by:
- Backticks or special chars breaking the JSON string
- Unescaped backslashes
- Mismatched quotes

**Fix:** Use heredoc, printf, or Python subprocess instead of the edit tool.

---

### `SyntaxError: Unexpected character` (during JSON deserialization)

**Meaning:** The JSON layer received malformed JSON. Your content included characters that broke the JSON encoding.

**Fix:** Use heredoc or printf, not the edit tool.

---

### `FileNotFoundError` or `PermissionError` (write fails silently)

**Meaning:** The edit tool attempted to serialize the content, failed, and did not create the file.

**Fix:** Use heredoc or printf.

---

## Testing Your Write Pattern

Before writing a file with special content, test the pattern locally:

```bash
# Test heredoc with backticks
cat > /tmp/test.py << 'ENDOFPY'
result = `pytest`
ENDOFPY

# Verify the file was created
cat /tmp/test.py

# Clean up
rm /tmp/test.py
```

If this works locally, it will work in your agent code.

---

## Why the Edit Tool Exists (And Why It's Dangerous)

The edit tool is designed for simple text replacements: changing a variable name, updating a comment, modifying a configuration value. It works great for plain text.

**But it breaks on code files because:**

1. Code files contain syntax that JSON serialization can't handle
2. The edit tool wasn't designed for files with special characters
3. The JSON layer is a bottleneck that can't be bypassed with the edit tool

**Solution:** Use the tools that bypass JSON serialization (heredoc, printf, Python subprocess, SSH append). These are the proven patterns.

---

## Decision: Use This Checklist

Every time you're about to write a file:

1. Is the content **plain text only** (no code, no special chars)?
   - **YES** → printf is fine, edit tool is fine (but printf is safer)
   - **NO** → Go to step 2

2. Does the content contain code or special characters (backticks, `$`, `\`, quotes)?
   - **YES** → Use heredoc or Python subprocess (see patterns.md)
   - **NO** → printf is fine

**Simple rule:** If you're writing a file that contains code, or even looks like it might have special characters, use heredoc or Python subprocess. Never risk the edit tool.

---
Part of: [[skills/json-safe-file-writing/SKILL.md]]
