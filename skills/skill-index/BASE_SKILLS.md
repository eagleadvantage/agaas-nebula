# Universal Base Skills (Lazy Loading Doctrine)

This file contains the universal task-to-skill mappings that apply to **all agents** across the fleet. 

Follow the **Agent Loop** ([[`skills/metacognition-agent-loop/SKILL.md`]]): Think and decompose the task first, then pull the relevant skill BEFORE executing. Do not guess. Do not rely on training memory.

## Skills to Pull On-Demand (Universal)

Before executing a task of this type, read the corresponding skill:

| Task Type | Read Before Executing |
|---|---|
| Writing code, JSON, YAML, shell scripts | [[`skills/json-safe-file-writing/SKILL.md`]] |
| n8n workflow changes | [[`skills/n8n/SKILL.md`]] |
| Debugging a failure or investigating a bug | [[`skills/workflow-debugging/SKILL.md`]] |
| Creating or updating a skill | [[`skills/skill-creator/SKILL.md`]] |
| Model selection or footer format | [[`skills/model-router/SKILL.md`]] |
| First message in channel (context hydration) | [[`skills/slack-history-boot/SKILL.md`]] |
| Creating new files, directories, or organizing the workspace | [[`WORKSPACE_PHILOSOPHY.md`]] |
| Committing changes, pushing to GitHub, or managing branches | [[`skills/github/SKILL.md`]] |
| Modifying the workspace structure, archiving files, or cleaning up | [[`skills/workspace-management/SKILL.md`]] |
| Switching agent identities or routing tasks to other agents | [[`skills/agent-router/SKILL.md`]] |
| Creating or modifying channel routing or bootstraps | [[`skills/channel-routing/SKILL.md`]] |
| Browser automation, scraping, form filling, or web interaction (real Chrome) | [[`skills/browser-harness/SKILL.md`]] |
| Headless browser automation, isolated sessions, or DOM-based scraping | [[`skills/playwright/SKILL.md`]] |
| Native macOS app automation, visual UI interaction, or non-browser screen control | [[`skills/peekaboo/SKILL.md`]] |

## Agent Intelligence Scaffolds

| Task type | Skill to use |
|-----------|-------------|
 `think_before_act` |
 `autoresearch_harness` |
 `autopilot_circuit_breaker check` |
 `autopilot_circuit_breaker record-failure` |
 `autopilot_circuit_breaker list-tripped` |

---
Part of: [[skills/skill-index/SKILL.md]]
