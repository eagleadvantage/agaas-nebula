# Troubleshooting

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

---
Part of: [[skills/obsidian/SKILL.md]]
