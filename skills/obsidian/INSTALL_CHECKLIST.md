# Obsidian + Ollama Quick Install Checklist

Use this to set up in ~10 minutes.

## Pre-flight Check

- [ ] Obsidian open with vault at `~/.openclaw/workspace`
- [ ] Ollama running: `curl http://localhost:11434/api/tags` returns JSON
- [ ] At least one model downloaded: `gemma4:26b` preferred

## Step-by-Step

### 1. Install Plugin (2 min)
- [ ] Open Obsidian
- [ ] Settings → Community Plugins
- [ ] Click Browse
- [ ] Search "Copilot" (by Logan Yang)
- [ ] Install → Enable

### 2. Configure Ollama (3 min)
- [ ] Settings → Copilot → Custom Models
- [ ] Add Model:
  - Model Name: `gemma4:26b`
  - Provider: `Ollama`
  - API URL: `http://localhost:11434`
  - Model ID: `gemma4:26b`
- [ ] Test Connection (should say "successful")

### 3. Set as Default (2 min)
- [ ] Settings → Copilot → Chat Settings
- [ ] API Provider: Your Ollama model from step 2
- [ ] Embedding Model: `Ollama`
- [ ] Temperature: `0.7`
- [ ] Max Tokens: `2000`
- [ ] Context Length: `15`
- [ ] Click Save

### 4. Test It (2 min)
- [ ] Open any note
- [ ] Press ⌘+M (or look for Copilot button in sidebar)
- [ ] Type: "Summarize my recent notes"
- [ ] Should get response from Ollama in ~5-10 sec

### 5. ASA Integration (Bonus)
- [ ] ASA can now query vault via file system + Ollama
- [ ] Tell ASA: "@ASA search my notes for [topic]"
- [ ] ASA retrieves vault content + calls Ollama → returns answer in Slack

## Troubleshooting

| Problem | Check |
|---------|-------|
| "Failed to connect" | Ollama running? `ollama serve` in terminal |
| Empty responses | Model name matches exactly (case-sensitive) |
| Slow responses | Try `qwen3-coder-next` model instead |
| Plugin won't load | Update Obsidian to latest version |

## Done?

Once Step 4 works, you're live. the owner can:
- Chat with notes in Obsidian (⌘+M)
- Query vault from Slack (@ASA)
- Have both contexts available

Total setup time: ~15 min, one-time.

---
Part of: [[skills/obsidian/SKILL.md]]
