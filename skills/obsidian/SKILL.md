---
name: obsidian
description: >-
  Work with the local Obsidian vault and Ollama-powered note workflows. Use when
  querying notes, analyzing vault content, wiring Obsidian AI flows, or connecting
  private knowledge retrieval to workspace operations.
version: 1.0.0
author: ASA
trigger-phrases:
  - "obsidian"
---

# Obsidian + Ollama Integration Skill

**Description:** Query and interact with your Obsidian vault through both local Obsidian chat and ASA via Slack. Leverage local Ollama models (gemma4:26b, deepseek-r1:32b, qwen3-coder-next) for semantic search, vault QA, and AI-powered note analysis -- all offline, all private.

**Architecture:** Hybrid. Obsidian runs Copilot plugin locally. ASA queries the vault programmatically via file system + Ollama API.

---

## The Architecture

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

## Installation & Setup

### Prerequisites

- Obsidian already open with vault at `~/.openclaw/workspace`
- Ollama running on localhost:11434 with gemma4:26b (or other model)
- Mac Mini with Ollama already configured

### Step 1: Install Obsidian Copilot Plugin

1. Open Obsidian
2. Go to **Settings** → **Community Plugins**
3. Click **Browse**
4. Search for **"Copilot"** (by Logan Yang)
5. Click **Install**
6. Click **Enable**

### Step 2: Configure Copilot for Local Ollama

1. Go to **Settings** → **Copilot**
2. Scroll to **API Provider** dropdown
3. Select **Custom Model**
4. In "Custom Models" section, click **Add Model**
5. Fill in:
   - **Model Name:** `gemma4:26b` (or your chosen model)
   - **Provider:** `Ollama`
   - **API URL:** `http://localhost:11434`
   - **Model ID:** `gemma4:26b` (must match Ollama model name exactly)
6. Click **Test Connection** -- should say "Connection successful"
7. Click **Save**

### Step 3: Set Copilot as Default

1. Still in **Settings** → **Copilot**
2. Scroll to **Chat Settings**
3. Set:
   - **API Provider:** Your custom Ollama model (from Step 2)
   - **Embedding Model:** `Ollama` (same endpoint)
   - **Temperature:** 0.7 (default, adjust to taste)
   - **Max Tokens:** 2000
   - **Context Length:** 15 turns (keeps context window tight)

### Step 4: Verify Ollama is Running

```bash
# Check Ollama status
curl http://localhost:11434/api/tags

# If not running, start it
ollama serve
```

Expected output: JSON list of available models (should include `gemma4:26b`)

### Step 5: Test in Obsidian

1. Open any note in Obsidian
2. Press **⌘+M** to open Copilot chat
3. Type: "What are my recent notes about?"
4. Hit Enter
5. Copilot should respond with a summary of your vault

If error: "Failed to connect", check:
- Ollama is running (`ollama serve` in terminal)
- API URL is exactly `http://localhost:11434`
- Model name matches exactly (case-sensitive)

---

## How ASA Queries Your Vault

ASA (via Slack) can query your vault three ways:

### Method 1: Direct File System Search + Ollama Embedding

```python
# Pseudocode (how ASA works internally)

import os
import requests

vault_path = "~/.openclaw/workspace"

def query_vault(question):
    # 1. Read all markdown files
    notes = []
    for root, dirs, files in os.walk(vault_path):
        for file in files:
            if file.endswith('.md'):
                notes.append(read_file(os.path.join(root, file)))
    
    # 2. Get embeddings from Ollama
    relevant = semantic_search(question, notes, model="gemma4:26b")
    
    # 3. Send to LLM with context
    response = ollama_chat(
        model="gemma4:26b",
        messages=[
            {"role": "system", "content": "You are helping search a knowledge vault"},
            {"role": "user", "content": f"{question}\n\nContext:\n{relevant}"}
        ]
    )
    
    return response
```

### Method 2: REST API (Optional Future Enhancement)

If you install Obsidian Local REST API plugin:
- API endpoint: `http://localhost:27124`
- Query: `/vault/search?query=SER+strategy`
- Returns: matching note content

### Method 3: Obsidian Copilot Backend (Most Reliable)

Copilot stores embeddings locally. ASA can:
1. Trigger Copilot via CLI (future)
2. Read Copilot's cached embeddings
3. Use those for fast semantic search

---

## Using It Day-to-Day

### Scenario 1: the owner in Obsidian, Asking Questions

```
Open Obsidian → Press ⌘+M

Q: "What was the last thing I said about Nick's priorities?"
Copilot: [reads notes, returns summary]

Q: "Create a weekly report based on my memory files"
Copilot: [generates from vault content]

Q: "Give me a timeline of SER's growth milestones"
Copilot: [searches memory/YYYY-MM-DD.md, extracts dates, creates timeline]
```

### Scenario 2: the owner in Slack, Asking ASA

```
@ASA: "What do I need to remember about Eagle Advantage?
ASA: [queries vault, returns key decisions + recent context]

@ASA: "Summarize my notes from the last 7 days"
ASA: [reads memory/2026-04-*.md, distills highlights, posts to Slack]

@ASA: "What's my latest thinking on contracting lead scoring?"
ASA: [searches vault for "lead" + "score", retrieves relevant notes, cites sources]
```

### Scenario 3: Hybrid -- Obsidian Generates, ASA Extends

1. the owner asks Copilot in Obsidian
2. Copilot saves answer to `memory/2026-04-19-copilot-summary.md`
3. ASA sees that file, adds context from today's Slack messages
4. Posts full summary to Slack (the owner gets both perspectives)

---

## Memory Files ASA Should Know About

When querying the vault, ASA prioritizes these:

```
~/.openclaw/workspace/memory/
├── YYYY-MM-DD.md                    # Daily raw notes (10+ files)
├── MEMORY.md                        # Long-term curated memory
├── autopilot-state.json                  # Autonomous task state
├── peekaboo-learnings.md            # UI automation insights
├── session-lifecycle-learnings.md   # OpenClaw patterns
└── .dreams/                         # Dream/brainstorm folder
```

**Primary index for ASA queries:**
1. `MEMORY.md` (curated, always up-to-date)
2. `memory/YYYY-MM-DD.md` (recent daily logs, last 7 days)
3. Company-specific notes (AGENTS.md, USER.md, SOUL.md)

**Skip in queries:**
- `.obsidian/` (config, not content)
- `.dreams/` (brainstorm, reference only)
- Binary/autosave files

---

## Troubleshooting

### Issue: "Failed to initialize database" in Copilot

**Cause:** Ollama API unreachable or model mismatch

**Fix:**
```bash
# 1. Check Ollama is running
ollama serve

# 2. Verify model exists
curl http://localhost:11434/api/tags

# 3. In Obsidian, go to Copilot settings
#    Model name must EXACTLY match output from step 2
#    (case-sensitive, no spaces)

# 4. Try "Test Connection" again
```

### Issue: Copilot Chat Returns Empty or Generic Responses

**Cause:** Model struggling with vault context

**Fix:**
- Switch to `qwen3-coder-next` (better at analysis)
- Reduce **Context Length** from 15 to 8 turns
- Add system prompt in Copilot settings:
  ```
  You are a smart vault assistant. Answer questions 
  about the user's notes with specific references.
  Quote relevant passages. Cite note names.
  ```

### Issue: ASA Can't Find Vault Files

**Cause:** Path mismatch or vault not indexed

**Fix:**
```bash
# Verify vault path
ls -la ~/.openclaw/workspace/memory/ | head -5

# Check readable
find ~/.openclaw/workspace -name "*.md" | wc -l

# Should return count > 10
```

### Issue: Slow Semantic Search

**Cause:** Embedding model is slow, or vault is large

**Fix:**
- Use `gemma4:26b` (faster than deepseek-r1)
- Limit search to last 30 days: `memory/2026-04-*.md` only
- Cache embeddings locally (Copilot does this automatically)

---

## Architecture Decisions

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

## Advanced: Adding Embedding Models

If you want faster semantic search, add a dedicated embedding model:

```bash
# In Ollama
ollama pull nomic-embed-text

# In Copilot settings → Embedding Model
# Select "Ollama" and enter: nomic-embed-text
```

Models to consider:
- `nomic-embed-text` (256-dim, fast, good quality)
- `sentence-transformers/all-MiniLM-L6-v2` (local, via ollama)
- `Ollama` default (gemma4 embeddings, slower but unified)

---

## Future Enhancements

1. **Auto-save Copilot summaries** -- Copilot results automatically saved to `memory/copilot-results/YYYY-MM-DD-HH-MM.md`

2. **ASA → Obsidian bidirectional** -- ASA can trigger note creation in vault

3. **Scheduled vault analysis** -- Cron job that runs Copilot weekly, generates report, posts to Slack

4. **Knowledge graph plugin** -- Visualize connections between notes using local embedding model

5. **Custom RAG (Retrieval-Augmented Generation)** -- Build n8n workflow that:
   - Reads vault daily
   - Updates Ollama embeddings
   - Powers super-fast queries from ASA

---

## Files & Commands Quick Reference

### Check Ollama Status
```bash
curl http://localhost:11434/api/tags
```

### Start Ollama (if not running)
```bash
ollama serve
```

### Pull a New Model
```bash
ollama pull deepseek-r1:32b
```

### Test Ollama Chat Endpoint
```bash
curl -X POST http://localhost:11434/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma4:26b",
    "messages": [{"role": "user", "content": "What is 2+2?"}],
    "stream": false
  }'
```

### Vault Path
```
~/.openclaw/workspace
```

### Memory Files (for ASA queries)
```
~/.openclaw/workspace/memory/YYYY-MM-DD.md
~/.openclaw/workspace/MEMORY.md
```

---

## Support & Feedback

This skill bridges Obsidian (local note app) + Ollama (local LLM) + OpenClaw (your agent system).

If ASA's vault queries feel slow or incomplete:
1. Check Ollama model choice (try `qwen3-coder-next`)
2. Verify vault path is readable
3. Test Copilot manually first (to isolate issues)
4. Add more memory files to `~/.openclaw/workspace/memory/`

---

**Skill created:** 2026-04-19
**Ollama models tested:** gemma4:26b, deepseek-r1:32b, qwen3-coder-next
**Obsidian plugins:** Copilot (required), Optional: Local REST API, Smart Connections

---

## See Also (Cross-References)

**Obsidian integration and workspace navigation:**
- [[WORKSPACE_PHILOSOPHY.md]] -- workspace organization
- [[AGENTS.md#Workspace Organization]] -- file placement rules
