# Files & Commands Quick Reference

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

---
Part of: [[skills/obsidian/SKILL.md]]
