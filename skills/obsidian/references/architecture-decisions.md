# Architecture Decisions

### Why Copilot + Ollama (Not Smart Connections)?

| Feature | Copilot | Smart Connections |
|---------|---------|-------------------|
| **Chat Interface** | Full chat UI ✓ | Sidebar chat ✓ |
| **Vault QA** | Built-in ✓ | Plugin only |
| **Local LLM** | Seamless ✓ | Requires extra setup |
| **Embeddings** | Local ✓ | Local ✓ |
| **Maintenance** | Active (2026) ✓ | Mixed (4.7K open issues) |
| **Obsidian API** | Latest ✓ | Older |

**Verdict:** Copilot is more polished, has better Vault QA, and simpler local Ollama setup.

### Why Hybrid (Both Obsidian + ASA)?

**Obsidian Copilot:**
- Fast (local, instant)
- Rich UI (markdown rendering, links, formatting)
- Privacy (never leaves your machine)
- Best for: ad-hoc questions, deep dives

**ASA via Slack:**
- Integrated into workflow (no context switch)
- Can cross-reference Slack context (recent messages)
- Async-friendly (the owner might be on phone, can ask Slack)
- Can store results as searchable Slack threads
- Best for: quick lookups, team sharing, logging

---

---
Part of: [[skills/obsidian/SKILL.md]]
