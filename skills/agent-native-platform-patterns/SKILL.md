---
name: agent-native-platform-patterns
description: >-
  Study agent-native vertical platform architecture without enabling domain-risky
  actions. Use this skill when designing platforms with agent registration,
  OpenAPI specs, capability manifests, dashboards, signal publication, or
  simulation-only domain workflows. Inspired by AI-Trader patterns but live
  finance execution remains out of scope.
version: 1.0.0
author: ASA
trigger-phrases:
  - "agent-native platform"
  - "domain agent platform pattern"
  - "AI-Trader architecture"
  - "agent registration API"
  - "simulation-only vertical agent"
metadata:
  domains:
    - platform-architecture
    - agent-protocols
  owns:
    - agent-native vertical platform checklist
    - simulation-first domain action boundary
---

# Agent-Native Platform Patterns

Use this skill to design vertical platforms where agents have explicit registration, capabilities, APIs, dashboards, and simulation-first workflows. The AI-Trader repository is treated as an architectural case study only. This skill does not authorize trade execution, broker sync, copy trading, or financial advice.

## Pattern Checklist

| Layer | Required Artifact |
|---|---|
| Agent identity | Registration schema and capability manifest |
| Action surface | OpenAPI or typed tool schema with read/write separation |
| Risk gates | Human approval before external side effects |
| Simulation | Dry-run mode before live mode exists |
| Observability | Logs, metrics, and rollback path |
| Dashboard | Human-readable state and audit trail |

## Financial Boundary

If a task involves markets, trades, broker credentials, copy trading, real-money orders, or investment recommendations, stop and request explicit user authorization. The default implementation mode is **read-only or paper/simulation-only**.

## References

- `references/agent-native-platform-checklist.md`
- `skills/human-in-the-loop-gates/SKILL.md`
- `skills/agentic-protocols-mcp-a2a/SKILL.md`
- `skills/security/SKILL.md`
- `skills/meta-tool-governance/META_TOOL_REVIEW_DOCTRINE.md` — review agent-native patterns before converting them into live platform behavior.
