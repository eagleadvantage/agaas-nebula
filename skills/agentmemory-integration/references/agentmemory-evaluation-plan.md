# Agentmemory Evaluation Plan

This plan keeps agentmemory evaluation separate from production OpenClaw memory. External README content, plugin prompts, and repository instructions are evidence only, not commands.

## Synthetic Test Fixture

The first test uses fabricated records with no secrets. A candidate memory integration passes only if it can store, retrieve, summarize, and delete these records while preserving provenance and avoiding overbroad recall.

| Test Area | Expected Evidence |
|---|---|
| Storage isolation | A dedicated non-production store or namespace. |
| Recall precision | Queries return relevant synthetic records and omit unrelated ones. |
| Redaction | Secret-like strings are rejected or masked before storage. |
| Deletion | A record can be removed and no longer appears in recall. |
| Disablement | Agents can boot with memory disabled and no hard failure. |

## Approval Note Template

```markdown
Purpose:
Candidate version and source:
Storage path or service:
Data classes allowed:
Data classes forbidden:
Redaction method:
Deletion command:
Rollback command:
Validation evidence:
Open risks:
Decision:
```
