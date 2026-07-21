---
name: local-memory-tree
description: >-
  Design local-first memory trees inspired by OpenHuman patterns without copying
  the application. Use this skill when chunking markdown notes, building a
  SQLite or Obsidian-compatible memory vault, folding summaries into hierarchy,
  or planning local-only recall for OpenClaw and Paperclip.
version: 1.0.0
author: ASA
trigger-phrases:
  - "local memory tree"
  - "Obsidian memory vault"
  - "hierarchical memory summaries"
  - "OpenHuman memory pattern"
  - "chunk markdown memory"
metadata:
  domains:
    - knowledge-management
    - memory
  owns:
    - local-first memory tree pattern
    - markdown chunking prototype
    - Obsidian-compatible memory vault design
---

# Local Memory Tree

Use this skill when a task needs a **local-first hierarchy of memories** rather than a remote service or unstructured daily log. The pattern is to canonicalize source notes into chunks, redact sensitive strings, index metadata locally, and fold related chunks into progressively higher summaries that can be mirrored into Markdown or Obsidian.

## Operating Model

Start with a small corpus and run `scripts/build-memory-tree-prototype.py` with an input directory and output JSON path against non-secret Markdown. Review the generated chunk inventory before considering any summarization or embedding layer. Keep raw private data out of the prototype until the security skill approves the data class.

| Layer | Role | Default Store |
|---|---|---|
| Source notes | Human-readable records | Markdown files |
| Chunks | Bounded retrieval units | JSON or SQLite |
| Topic nodes | Grouped summaries | Markdown headings or SQLite rows |
| Vault mirror | Operator-facing memory | Obsidian-compatible folder |

## Boundaries

This skill owns the local memory-tree pattern and prototype script. It does not replace `agent-memory-patterns`, does not authorize external account ingestion, and does not decide what facts are canonical. Canonical facts still belong in the workspace memory locations defined by existing doctrine.

## References

- `references/local-memory-tree-architecture.md`
- `scripts/build-memory-tree-prototype.py`
- `skills/agent-memory-patterns/SKILL.md`
- `skills/security/SKILL.md`
- `skills/meta-tool-governance/META_TOOL_REVIEW_DOCTRINE.md` — review memory-tree tools before promoting prototypes into agent defaults.
