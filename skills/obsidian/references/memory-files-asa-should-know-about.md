# Memory Files ASA Should Know About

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

---
Part of: [[skills/obsidian/SKILL.md]]
