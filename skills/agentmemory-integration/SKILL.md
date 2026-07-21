---
name: agentmemory-integration
description: >-
  Evaluate and govern the optional agentmemory external memory substrate for
  OpenClaw. Use this skill when comparing agentmemory against the native memory
  loop, testing synthetic memory recall, planning MCP or plugin integration, or
  deciding whether persistent external memory needs approval. Complements
  agent-memory-patterns, which remains the canonical memory architecture skill.
version: 1.0.0
author: ASA
trigger-phrases:
  - "evaluate agentmemory"
  - "agentmemory integration"
  - "external memory substrate"
  - "memory privacy review"
  - "persistent coding-agent memory"
metadata:
  domains:
    - memory
    - external-tool-evaluation
  owns:
    - agentmemory evaluation harness
    - external memory approval checklist
    - MCP or plugin memory integration boundary
---

# Agentmemory Integration

Use this skill only when the native OpenClaw memory pattern appears insufficient and the user has asked to investigate or adopt an external shared memory service. The default stance remains conservative: **do not introduce an external memory server without approval, synthetic testing, redaction policy, deletion policy, and rollback plan**.

## Decision Flow

First, read `skills/agent-memory-patterns/SKILL.md` and confirm the need is not already covered by curated `MEMORY.md`, daily logs, episodic bug catalogs, or RAG indexes. Second, run the synthetic harness in `scripts/evaluate-agentmemory-candidate.py` to verify the candidate integration plan without private data. Third, document storage paths, retention, deletion commands, and the exact fields that must be redacted before any real data enters memory.

| Gate | Pass Condition |
|---|---|
| Native-fit gate | A clear gap exists in the native memory loop. |
| Data gate | Synthetic data passes before private workspace data is considered. |
| Redaction gate | Secrets, credentials, tokens, and private identifiers are excluded. |
| Deletion gate | Operators can inspect and delete persisted records. |
| Rollback gate | OpenClaw can run with the external memory disabled. |

## Boundaries

This skill does not authorize live memory ingestion. It owns evaluation and governance of agentmemory as an optional substrate. If this skill is used to alter memory routing, trigger indexes, or automatic context injection, invoke `meta-tool-governance` first.

## References

- `references/agentmemory-evaluation-plan.md`
- `scripts/evaluate-agentmemory-candidate.py`
- `skills/agent-memory-patterns/SKILL.md`
- `skills/security/SKILL.md`
