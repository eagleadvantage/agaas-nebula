# OBSIDIAN + OLLAMA SETUP -- DO THIS NOW

**For:** the owner
**Time:** ~10 minutes
**Goal:** Get Obsidian Copilot talking to your local Ollama, then verify ASA can query your vault from Slack.

---

## Pre-flight (30 seconds)

Verify these are true before you start:

1. Obsidian is open and pointed at `~/.openclaw/workspace`
2. Ollama is running on your Mac Mini (ASA already confirmed: yes, it is)
3. Models available: `gemma4:26b`, `deepseek-r1:32b`, `qwen3-coder-next:latest`

If Obsidian is not open yet, open it now. Make sure the sidebar shows your vault folders (AGENTS.md, SOUL.md, USER.md, etc.).

---

## STEP 1 -- Enable Community Plugins (1 min)

Obsidian blocks community plugins by default. Turn them on first.

1. Click the **Settings gear** (bottom-left of Obsidian, looks like ⚙️)
2. In the left sidebar of Settings, scroll to **Community plugins**
3. If you see a button that says **"Turn on community plugins"** -- click it
4. Read the warning, click **Turn on community plugins** to confirm

You should now see two sections: "Installed plugins" (empty) and "Community plugins" (with a Browse button).

---

## STEP 2 -- Install the Copilot Plugin (2 min)

1. Still in **Settings -> Community plugins**
2. Click the **Browse** button
3. In the search box at top, type: `Copilot`
4. Find **"Copilot"** by **Logan Yang** (has a robot-hand icon, ~thousands of downloads)
   - DO NOT install "Copilot Auto-Complete" or "GitHub Copilot" -- wrong plugin
5. Click **Install**
6. After install finishes (a few seconds), click **Enable**
7. Close the Browse window

You should now see "Copilot" listed under "Installed plugins" with a toggle switch ON.

---

## STEP 3 -- Configure Copilot to Use Ollama (3 min)

1. In Settings left sidebar, scroll down until you see **Copilot** (should be near the bottom, under "Community plugins")
2. Click **Copilot**

You will see a long settings page. Here is exactly what to change:

### 3a. Default Chat Model Provider

- Find **"Default Chat Model"** (near the top)
- Click the dropdown
- Scroll down and pick **`ollama`** (lowercase, built-in option)

### 3b. Add Your Ollama Model

- Scroll down to **"Model Settings"** or **"Custom Models"** section
- Click **"Add Custom Model"** or **"Add Model"**
- Fill in EXACTLY:
  - **Model Name (display):** `Gemma 4 26B (local)`
  - **Model Name (actual):** `gemma4:26b`
  - **Provider:** Select `Ollama` from dropdown
  - **Base URL:** `http://localhost:11434`
  - Leave API key BLANK (Ollama does not need one)
- Click **Save** or the checkmark icon
- Click **Verify** -- should say "Model verified successfully" or green checkmark

If Verify fails, check:
- URL is exactly `http://localhost:11434` (no trailing slash, no /v1)
- Model name is exactly `gemma4:26b` (no spaces, colon included)

### 3c. Set It as Default

- Scroll back to **"Default Chat Model"**
- Change dropdown to your newly added model: **`Gemma 4 26B (local)`**

### 3d. Embedding Model (for Vault QA)

- Find **"Embedding Model"**
- Click **"Add Custom Model"** again (for embeddings this time)
- Fill in:
  - **Model Name (display):** `Gemma Embeddings (local)`
  - **Model Name (actual):** `gemma4:26b`
  - **Provider:** `Ollama`
  - **Base URL:** `http://localhost:11434`
- Save and Verify
- Set this as your **Default Embedding Model**

### 3e. Other Settings

- **Temperature:** `0.7`
- **Max Tokens:** `2000`
- **Context Length / Chat Memory:** `15`
- **Default Mode:** `Chat` (not Vault QA yet, we test chat first)

Close Settings (press Escape or click X).

---

## STEP 4 -- Test Chat Mode (1 min)

1. Look at Obsidian's right sidebar. You should see a new icon that looks like a **chat bubble** or **robot head**. Click it.
   - If you do not see it, press **Cmd+P** (command palette), type `Copilot`, and pick **"Copilot: Open Copilot Chat"**
2. A chat panel opens on the right side
3. In the chat input at the bottom, type:

   ```
   Say hello and tell me what model you are.
   ```

4. Press Enter

**What should happen:** Within 5--15 seconds, you get a response from Gemma running locally. Something like "Hello! I am Gemma, a large language model..."

**If nothing happens after 30 seconds:**
- Check the bottom-right of Obsidian for an error banner
- Common fix: the model dropdown at the top of the Copilot chat panel -- make sure it shows `Gemma 4 26B (local)`, not GPT-4 or some default

---

## STEP 5 -- Test Vault QA Mode (2 min)

This is the magic one. You ask questions about YOUR notes.

1. At the top of the Copilot chat panel, there is a **Mode dropdown** (usually says "Chat")
2. Change it to **"Vault QA"**
3. First time you pick Vault QA, Copilot will index your vault. You will see a progress bar. Let it finish. This takes 1--5 minutes depending on vault size (your vault is small so probably under a minute).
4. Once indexed, type this query:

   ```
   What are the 8 companies the owner runs?
   ```

5. Press Enter

**What should happen:** Gemma reads USER.md, finds the company list, and returns all 8: Acme Co, a-company contracting, Acme Finance, Eagle Advantage, Summit Ventures, a-company Research, a company, personal-os.

If it gets them right -- you are done with Obsidian. Victory.

---

## STEP 6 -- Verify ASA Can Query Your Vault From Slack (1 min)

Now the other half of the magic. ASA should be able to query the same vault programmatically.

1. Open Slack
2. Go to any DM or channel with ASA
3. Send this message:

   ```
   @ASA what are my key memories from yesterday?
   ```

**What should happen:** ASA reads your `memory/` folder, finds recent files, runs them through Ollama locally, and responds in Slack with a summary. Same vault, different interface.

If ASA responds with actual content from your memory files -- the full loop works. Both paths (Obsidian GUI, Slack via ASA) hit the same brain.

---

## Troubleshooting Quick Reference

| Problem | Fix |
|---------|-----|
| "Failed to connect to Ollama" | Open Terminal, run `curl http://localhost:11434/api/tags`. If that fails, Ollama is not running. Start it: `ollama serve` |
| Plugin settings page has no Ollama option | Update Copilot plugin: Settings -> Community plugins -> check for updates |
| Chat responds but says "I'm GPT-4" | Wrong model selected. Go back to Step 3c and pick your local model |
| Vault QA returns nothing useful | Wait for indexing to finish. Also check that Embedding Model is set (Step 3d) |
| Everything is slow | Normal first time. Gemma 4 26B is a big model. Subsequent queries cache faster. If too slow, try `qwen3-coder-next:latest` instead |
| ASA does not know vault content | Ask ASA to run the script: `bash ~/.openclaw/workspace/skills/obsidian/query_vault.sh "your question"` |

---

## What You Just Built

You now have TWO ways to talk to your knowledge vault:

1. **Inside Obsidian (Cmd+click the chat icon):** Visual chat, rich formatting, stays in the app where your notes live
2. **From Slack (@ASA):** Conversational, portable, works from anywhere you have Slack, batches with other ASA work

Both hit the same Gemma model on the same Mac Mini. Both are fully local. Nothing leaves your machine. Private by design.

---

## Done?

When both tests pass, you are live. React with a checkmark emoji in Slack so ASA knows you finished. Then try a real question -- something only your vault knows the answer to.

Welcome to a private, local, personal knowledge brain that cost you $0 per month to run.

---
Part of: [[skills/obsidian/SKILL.md]]
