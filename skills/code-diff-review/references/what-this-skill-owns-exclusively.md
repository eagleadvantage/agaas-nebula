# What this skill owns exclusively

- **Diff computation**: parsing SEARCH/REPLACE and ApplyPatch input formats,
  running Myers diff to produce typed `DiffBlock[]` output.
- **Structured diff output**: the `ComputedDiff` schema (blocks, additions,
  deletions, context lines).
- **Visualization patterns**: rendering diffs as terminal output, GitHub-style
  unified diffs, and Slack block-kit payloads (block-kit *structure* only --
  posting belongs to the `slack` skill).
- **Pre-apply preview**: computing diffs *before* mutating files so a human
  reviewer sees exactly what will change.

### What this skill does NOT own

- **When to gate** a change for human review -- see `human-in-the-loop-gates`.
- **Approval routing** (which channel, which approver, escalation) -- see
  `vibe-orchestrator`.
- **Slack message posting / reactions / threads** -- see `slack` skill.
- **Git apply / merge mechanics** -- handled by callers (n8n workflows,
  ORCHESTRATOR pipeline).
