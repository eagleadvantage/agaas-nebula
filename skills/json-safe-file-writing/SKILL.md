---
name: json-safe-file-writing
description: >-
  Write code, JSON, YAML, and markdown files safely without breaking the JSON
  serialization layer. Use when creating Python scripts, shell commands, workflow
  JSON, config files, or any text with special characters and escape sequences.
version: 1.0.0
author: ASA
trigger-phrases:
  - "json safe file writing"
---

# JSON-Safe File Writing

This skill prevents JSON parse errors when writing files containing code, JSON, YAML, or markdown with special characters.

## The Problem

Editors (filesystem__edit_file, edit tool) serialize their content through JSON. When a file contains:
- Python syntax (backticks in f-strings, `$` in variable names, triple-quotes, escape sequences)
- Shell scripts (heredocs, backticks, `$()` expansions)
- Markdown with backticks or code blocks
- YAML with special characters
- JSON with nested quotes or backslashes

...the JSON serialization layer fails with: `jq: parse error: Invalid numeric literal`

**Root cause:** The tools pass content through JSON. JSON doesn't handle certain characters without proper escaping. When the serialization breaks, agents hit a wall and cannot write the file at all.

**Solution:** Use SSH append or process-based writes that bypass JSON serialization entirely.

## Quick Decision Tree

**Before writing ANY file:**

1. Does the content contain Python, JSON, YAML, markdown, or shell code? **YES** → Read references/patterns.md
2. Is it a simple text append with no special characters? **YES** → Use `printf` (see patterns.md)
3. Is it a complete file rewrite? **YES** → Use heredoc + move (see patterns.md)
4. Does it contain backticks, `$`, quotes, or escape sequences? **YES** → Never use the edit tool. Use SSH append or printf redirect (see patterns.md)

## Proven Write Patterns

See **references/patterns.md** for:
- Simple appends (printf)
- Complex content with special characters (Python subprocess)
- Complete file rewrites (heredoc + move)
- Real examples that work

## What NOT to Do

See **references/antipatterns.md** for:
- Why the edit tool fails (JSON serialization layer)
- Common mistakes that trigger parse errors
- What looks safe but isn't

## Trigger Points

Use this skill whenever you are about to:
- Write a Python file (any .py content)
- Write a JSON file (any .json content)
- Write shell/bash scripts (any .sh content)
- Write YAML files (any .yaml/.yml content)
- Write markdown with backticks or special chars
- Write n8n workflow JSON files
- Write STATE.md or other structured files with code examples

**There is no "just this once" exception.** If the file contains code or special characters, use this skill.

---

## See Also (Cross-References)

**File operations governance and required context:**
- [[AGENTS.md#File Operations Doctrine (CANONICAL)]] -- workspace file management rules
- [[WORKSPACE_PHILOSOPHY.md]] -- directory organization rules
- [[skills/json-safe-file-writing/references/patterns.md]] -- proven write patterns
