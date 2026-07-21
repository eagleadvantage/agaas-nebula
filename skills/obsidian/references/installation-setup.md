# Installation & Setup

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

---
Part of: [[skills/obsidian/SKILL.md]]
