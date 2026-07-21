# Wikilink Standard

The OpenClaw workspace is designed to be viewed as an Obsidian knowledge graph. To enable this, all internal file references must use Obsidian-compatible wikilinks.

## Syntax

**Correct:**
- `[[AGENTS.md]]`
- `[[skills/channel-routing/SKILL.md]]`
- `[[WORKSPACE_PHILOSOPHY.md#File Ownership]]`

**Incorrect (Do Not Use):**
- `[AGENTS.md](AGENTS.md)` (Standard Markdown link)
- `` `skills/channel-routing/SKILL.md` `` (Bare backticks)
- `See AGENTS.md` (Plain text)

## Incremental Upgrade Strategy

Many older files in the workspace do not use wikilinks. We do not perform massive, fleet-wide find-and-replace operations to fix this, as it creates noisy git history and risks breaking formatting.

Instead, we use the **Boy Scout Rule**: leave the file better than you found it.

Whenever you are tasked with editing a skill, updating a canonical document, or writing a new report:
1. Scan the file for bare file paths or standard Markdown links pointing to internal workspace files.
2. Convert them to `[[wikilinks]]`.
3. If the path is inside backticks (e.g., `` `path/to/file.md` ``), wrap the backticks in the wikilink: ``[[`path/to/file.md`]]``. This preserves the monospace formatting while enabling the graph connection.

---
Part of: [[skills/workspace-management/SKILL.md]]
