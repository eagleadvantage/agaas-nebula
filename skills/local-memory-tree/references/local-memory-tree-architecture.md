# Local Memory Tree Architecture

The useful OpenHuman pattern for this workspace is not the full app. It is a local-first memory pipeline that can be inspected by operators.

## Pipeline

1. Collect approved Markdown sources.
2. Split sources into bounded chunks with path and heading provenance.
3. Redact secret-like strings before indexing.
4. Group chunks by explicit tags, headings, or inferred topic labels.
5. Fold groups into summaries using an approved model only after the deterministic inventory is reviewed.
6. Mirror summaries to Markdown so humans can inspect and correct them.

## Non-Goals

This pattern does not ingest email, calendars, meetings, browser history, OAuth accounts, or Slack by default. Those are separate connector decisions with privacy review.

---
Part of: [[skills/local-memory-tree/SKILL.md]]
