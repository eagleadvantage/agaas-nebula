# Using It Day-to-Day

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

---
Part of: [[skills/obsidian/SKILL.md]]
