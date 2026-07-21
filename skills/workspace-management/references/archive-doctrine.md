# Archive Doctrine

This reference defines the exact procedures for archiving files in the OpenClaw workspace.

## The Deprecation Header

When moving a stale document to `archive/stale-docs/`, you MUST prepend this exact header to the file:

```markdown
> **[ARCHIVED — YYYY-MM-DD]** Preserved for historical context only. No longer active doctrine.
> Superseded by [[path/to/new/skill.md]].
> Do not update. Do not reference from active skills or AGENTS.md.

---

```

Replace `YYYY-MM-DD` with the current date, and update the `Superseded by` line to point to the actual replacement document. If there is no direct replacement, state why it was archived (e.g., "Project complete").

## The Move Manifest

Never move or delete files without leaving a trail. When performing a cleanup, you must create a manifest file in `archive/manifests/`.

**Filename:** `move-manifest-YYYY-MM-DD.txt` (append `-v2`, `-v3` if multiple cleanups happen on the same day).

**Format:**
```text
MOVE MANIFEST — YYYY-MM-DD
Executed by: [Agent Name]
Reason: [Brief reason for cleanup]

--- [Category of moves] ---
source/file.md -> archive/destination/file.md  [Reason/Reference check result]
```

## Archive Subdirectories

Use the correct subdirectory within `archive/`:
- `archive/stale-docs/` - Old doctrine, architecture proposals, phase summaries
- `archive/scratch-scripts/` - One-off scripts, debug tools, test runners
- `archive/bak-files/` - `.bak` or `.old` files
- `archive/manifests/` - The move manifests themselves
- `archive/reports/` - Rotated subagent reports (handled by the reports infrastructure)
- `archive/memory/` - Rotated daily memory logs

---
Part of: [[skills/workspace-management/SKILL.md]]
