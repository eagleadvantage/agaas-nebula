# Advanced: Adding Embedding Models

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

---
Part of: [[skills/obsidian/SKILL.md]]
