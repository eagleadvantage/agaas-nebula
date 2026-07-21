# How ASA Queries Your Vault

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

---
Part of: [[skills/obsidian/SKILL.md]]
