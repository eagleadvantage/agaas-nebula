---
name: workspace-management
description: >-
  Maintain the structural integrity of the OpenClaw workspace. Use when auditing
  directories, archiving stale files, fixing naming violations, or performing
  routine cleanup.
version: 1.0.0
author: ASA
trigger-phrases:
  - "workspace management"
---

# Workspace Management

This skill provides the doctrine for auditing, cleaning, and maintaining the OpenClaw workspace. The workspace is the shared long-term memory of the fleet; its tidiness is a correctness requirement, not an aesthetic one.

## Core Doctrine

Before performing any file creation, directory restructuring, or cleanup, you MUST read [[`WORKSPACE_PHILOSOPHY.md`]]. It is the canonical source of truth for what belongs where.

### 1. The Archive-Not-Delete Principle

Never permanently delete historical files, reports, or old doctrine. Instead, move them to the `archive/` directory.

When archiving a stale document (especially from `docs/` or the root directory):
1. Move the file to `archive/stale-docs/` (or the appropriate archive subdirectory).
2. Prepend a deprecation header to the file.
3. Update any live references in active skills or `AGENTS.md` to point to the new superseding document.

See [[`references/archive-doctrine.md`]] for the exact deprecation header format and the move-manifest requirement.

### 2. Root Directory Hygiene

The workspace root (`~/.openclaw/workspace/`) is strictly controlled. It must ONLY contain:
- Canonical `UPPER_CASE.md` identity and protocol files (e.g., `AGENTS.md`, `SOUL.md`, `BOOTSTRAP.md`)
- The canonical directories listed in `WORKSPACE_PHILOSOPHY.md`

**Violations to fix on sight:**
- Scratch scripts (`.py`, `.sh`, `.js`) at root -> move to `archive/scratch-scripts/` or a tool directory
- `.bak` files at root -> move to `archive/bak-files/`
- `.json` configs at root -> move to `config/` or the owning skill's directory
- Dated reports at root -> move to `reports/`

### 3. Wikilink Conformance

The workspace uses Obsidian-compatible wikilinks for cross-referencing.
- **Format:** `[[path/to/file.md]]` or `[[path/to/file.md#Section Name]]`
- **Rule:** Whenever you edit a skill or canonical document, you MUST ensure all internal file references use the wikilink format.

See [[`references/wikilink-standard.md`]] for details on the incremental upgrade strategy.

**Enforced by tooling (2026-07-18):** `tools/vault-linker.py` runs daily (launchd, registered): walks every governed .md from a persistent cursor, converts bare path mentions to wikilinks (code fences/frontmatter/existing links protected), appends hub links (skill children -> SKILL.md, reports/tools -> INDEX.md MOCs), repairs unambiguous broken links, and ships each wave as a PR -- additive only, never deletes. Deliberate orphans (tmp/, state/, logs/, archive/) are excluded by design.

## Routine Audit Workflow

When asked to "clean up the workspace" or "audit for compliance":

1. **Check the root:** List all files at root. Identify any that are not in the canonical list in `WORKSPACE_PHILOSOPHY.md`.
2. **Check for stale docs:** Look for files that have been superseded by newer skills (e.g., old `PHASE_X` docs, old architecture proposals).
3. **Check active references:** Before moving ANY file, use `grep` to find all active references to it. You must update the referrers before moving the target.
4. **Execute moves:** Move the files, prepend deprecation headers, and write a `move-manifest-YYYY-MM-DD.txt` in `archive/manifests/`.
5. **Commit:** Commit the cleanup as a distinct, atomic git commit.

## See Also

- [[`WORKSPACE_PHILOSOPHY.md`]] - The canonical directory structure
- [[`docs/CLEANUP_STRATEGY.md`]] - The historical cleanup strategy document
- [[`skills/github/SKILL.md`]] - Git commit, push, and PR auto-merge doctrine (including the forbidden manual-merge rule)
