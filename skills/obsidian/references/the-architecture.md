# The Architecture

### How It Works (Diagram)

```
┌──────────────────────────────────────────────────────────────┐
│                    Your Obsidian Vault                        │
│              (~/.openclaw/workspace)                 │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Obsidian App                                        │   │
│  │  ┌────────────────────────────────────────────────┐  │   │
│  │  │ Copilot Plugin (Chat Interface)                │  │   │
│  │  │ -- Auto-complete                              │  │   │
│  │  │ -- Vault QA (ask questions about your notes)  │  │   │
│  │  │ -- Text generation & analysis                 │  │   │
│  │  └────────────────────────────────────────────────┘  │   │
│  └──────────────────────────────────────────────────────┘   │
│                           ▲                                   │
│                           │ (local HTTP)                      │
│  ┌────────────────────────┴──────────────────────────────┐  │
│  │ Ollama (localhost:11434)                             │  │
│  │ -- gemma4:26b (default)                             │  │
│  │ -- deepseek-r1:32b (reasoning)                       │  │
│  │ -- qwen3-coder-next (code tasks)                     │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
         ▲                                    ▲
         │ Slack ↔ ASA queries                │
         │ "Search notes for X"               │ Direct use
         │                                    │ (the owner in app)
   ┌─────┴──────────────────────────────────┐│
   │  ASA (Agent in main session)            │
   │  -- Query: vault file system            └─ Obsidian UI
   │  -- Call: Ollama API directly           (direct chat)
   │  -- Return: results to Slack
   └─────────────────────────────────────────┘
```

### Two Query Paths

**Path 1: the owner Queries in Obsidian**
1. the owner opens Obsidian
2. Types in Copilot chat (⌘+M or sidebar)
3. Asks: "Summarize my notes on Eagle Advantage"
4. Copilot retrieves vault content via file system
5. Sends to Ollama (localhost:11434/api/chat)
6. Returns response in Obsidian (instant, local, private)

**Path 2: the owner Queries via ASA (Slack)**
1. Slack: "@ASA search my notes for SER leads strategy"
2. ASA reads vault markdown files from disk
3. ASA calls Ollama API (semantic embedding + chat)
4. Returns relevant notes + context + answer to Slack
5. the owner sees results without leaving chat

**Path 3: Hybrid -- One Query, Multiple Contexts**
- the owner asks Copilot in Obsidian
- Copilot saves result to a timestamped note
- ASA reads that note + provides follow-up via Slack
- Example: Copilot writes a summary; ASA extends it with recent context

---

---
Part of: [[skills/obsidian/SKILL.md]]
