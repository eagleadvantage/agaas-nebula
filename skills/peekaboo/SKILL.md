---
name: peekaboo
description: >-
  Drive visual macOS automation with Peekaboo when you need to see the UI before
  acting. Use for screenshot-based interaction, visible-state verification, native
  app control, and browser flows where DOM automation is insufficient.
version: 2.1.0
author: ASA
trigger-phrases:
  - "peekaboo"
---

# Peekaboo

Peekaboo is the visual automation path. It works on what is visible on screen, not the hidden DOM.

## ⚠️ The `/tmp/` Doctrine (Enforced by Tooling)

Peekaboo screenshots must **NEVER** be saved to the workspace. They must be saved to `/tmp/` (or `/var/folders/`).

This is enforced by three layers of tooling:
1. **The Python Tools** — All `tools/peekaboo-*.py` scripts automatically enforce `/tmp/` paths.
2. **Pre-Commit Validation** — Check 9 scans the workspace for stray image files and blocks PRs.
3. **n8n Hygiene Watchdog** — Scans the workspace every 6 hours and alerts `#debugger` on violations.

*Note on macOS `/tmp/`:* macOS clears `/tmp/` on reboot, not on a timer. Clean up your own files when done.

### Allowed Image Locations (Never Flagged)

The following directories are **permanently excluded** from all three enforcement layers. Images in these locations are legitimate workspace assets and must never be moved or deleted by any cleanup process:

| Directory | Contents |
|-----------|----------|
| `branding/` | Company brand assets — logos, color codes, brand guidelines (a-company contracting, Acme Co) |
| `tools/turboquant/` | Vendored ML tool with bundled test images |
| `orchestrator-handoffs/` | Handoff bundles with vendored node_modules |
| `skills/*/assets/` | Skill-specific assets (icons, diagrams) |
| `wiki/` | Wiki screenshots and diagrams |
| `docs/` | Documentation images |
| `skills/*/references/` | Reference images inside skills |

**If the watchdog fires on a file in any of these directories, it is a false positive caused by a missing exclusion — fix the watchdog, do not move or delete the file.**

## The Smart Tooling Suite (v2.1.0)

Do not call the `peekaboo` binary directly. Use the Python tool suite, which adds retry logic, state verification, LLM resolution, and focus management.

### 1. Focus Management (`tools/peekaboo-focus.py`)
Ensures the target app/window is frontmost before acting.
```bash
# Launch if missing, switch space if needed, and verify focus
python3 tools/peekaboo-focus.py --app Safari --launch-if-missing
python3 tools/peekaboo-focus.py --app Slack --window-title "Eagle's Nest"
```

### 2. Smart Capture (`tools/peekaboo-see.py`)
Captures the screen with auto-retry, annotation quality checks, and `/tmp/` enforcement.
```bash
# Capture and fail if fewer than 5 elements detected (auto-retries)
python3 tools/peekaboo-see.py --app Safari --min-elements 5 --json
```
*Returns JSON with `snapshot_id`, `screenshot_path`, and `annotated_path`.*

### 3. Natural Language Resolution (`tools/peekaboo-resolve.py`)
Resolves a natural language description to an element ID using an LLM and the annotated screenshot.
```bash
# Find an element when text is ambiguous or missing
python3 tools/peekaboo-resolve.py --query "the blue submit button top right" --app Safari
```
*Returns JSON with the best matching `id` (e.g., "B1") and `confidence` score.*

### 4. Click and Verify (`tools/peekaboo-click.py`)
Clicks an element and verifies the state changed by comparing before/after screenshots.
```bash
# Click by ID and verify state changed
python3 tools/peekaboo-click.py --on B1 --snapshot <id> --verify

# Click by fuzzy text
python3 tools/peekaboo-click.py --text "Submit" --verify

# Click by coordinates (fallback)
python3 tools/peekaboo-click.py --coords 450,320
```
*If an ID click fails, it automatically falls back to the element's coordinates from the snapshot.*

## Core Workflow

1. **Focus:** `python3 tools/peekaboo-focus.py --app <App>`
2. **See:** `python3 tools/peekaboo-see.py --app <App> --json`
3. **Resolve (if needed):** `python3 tools/peekaboo-resolve.py --query "<description>"`
4. **Click:** `python3 tools/peekaboo-click.py --on <ID> --snapshot <ID> --verify`
5. **Cleanup:** `rm /tmp/peekaboo-*.png`

## References
- `references/advanced-patterns.md`

---

## See Also (Cross-References)
- `browser-automation`
- `workspace-management`
