---
name: wiki-builder
description: >-
  One-command LLM knowledge base scaffolding. Creates structured wikis with
  per-wiki config, prompt templates, and 7 flavors (research, paper, domain,
  product, person, organization, project). Use when any agent needs to create a
  persistent, structured knowledge base for a domain, project, or research area.
  Triggers on phrases like "create a wiki for", "build a knowledge base on",
  "scaffold a wiki", "start a research wiki", or "organize knowledge about".
  Primary users: SCRIBE (workspace documentation wikis), WATCHER (workspace
  documentation wikis), AUTOPILOT (research output wikis), OJU ASA (Eagle Advantage
  domain wiki).
version: 1.0.0
author: ASA
trigger-phrases:
  - "create a wiki for"
  - "build a knowledge base on"
  - "scaffold a wiki"
  - "start a research wiki"
  - "organize knowledge about"
  - "wiki builder"
  - "knowledge base scaffold"
---

# Wiki Builder

One-command LLM knowledge base scaffolding. Creates structured wikis with per-wiki config files, prompt templates, and 7 flavors. Removes setup friction — focus on content, not folder structure.

## Installation

```bash
# Claude Code plugin (if using Claude Code)
/plugin marketplace add dair-ai/dair-academy-plugins
/plugin install wiki-builder@dair-academy-plugins
```

**Manual setup (recommended for OpenClaw):**
Use the `scripts/init_wiki.sh` script in this skill's `scripts/` directory.

## Creating a Wiki

```bash
# Syntax
bash skills/wiki-builder/scripts/init_wiki.sh \
  <wiki-name> \
  --title "<Wiki Title>" \
  --flavor <flavor>

# Examples
bash skills/wiki-builder/scripts/init_wiki.sh \
  eagle-advantage-domain \
  --title "Eagle Advantage Domain Wiki" \
  --flavor domain

bash skills/wiki-builder/scripts/init_wiki.sh \
  agent-memory-research \
  --title "Agent Memory Research Wiki" \
  --flavor research
```

## Wiki Flavors

| Flavor | Best for | Structure |
|---|---|---|
| `research` | Academic research, literature reviews | concepts/, papers/, findings/, open-questions/ |
| `paper` | Single paper deep-dives | summary/, methodology/, results/, critique/ |
| `domain` | Business domain knowledge | overview/, entities/, processes/, glossary/ |
| `product` | Product documentation | features/, architecture/, roadmap/, decisions/ |
| `person` | Person profiles | background/, work/, relationships/, insights/ |
| `organization` | Company/org knowledge | overview/, people/, products/, strategy/ |
| `project` | Project documentation | goals/, decisions/, progress/, retrospectives/ |

## Wiki Structure (example: `research` flavor)

```
wiki/agent-memory-research/
├── wiki.config.md          # Wiki metadata and configuration
├── prompts/
│   ├── compile-page.md     # Prompt for compiling a new page
│   ├── file-answer.md      # Prompt for filing an answer/finding
│   └── lint-structure.md   # Prompt for checking wiki structure
├── concepts/               # Key concepts and definitions
├── papers/                 # Paper summaries and notes
├── findings/               # Research findings
└── open-questions/         # Unanswered questions to investigate
```

## Workspace Wiki Locations

All wikis live under `~/.openclaw/workspace/wiki/`:

| Wiki | Flavor | Owner | Purpose |
|---|---|---|---|
| `eagle-advantage/` | domain | OJU ASA | Eagle Advantage business domain |
| `a-company-interiors/` | domain | coordinator | a company domain knowledge |
| `siteOS/` | domain | MESSENGER | SiteOS / a-company Research domain |
| `capability-evolution/` | research | WATCHER | New tools and frameworks research |
| `agent-memory/` | research | WATCHER | Agent memory patterns research |
| `workspace-architecture/` | project | SCRIBE | Workspace structure documentation |

## Workflow: Creating and Populating a Wiki

1. **Scaffold:** `bash skills/wiki-builder/scripts/init_wiki.sh <name> --flavor <flavor>`
2. **Configure:** Edit `wiki/<name>/wiki.config.md` with domain-specific metadata
3. **Populate:** Use `local-deep-research` to generate content, then file it using the `file-answer.md` prompt
4. **Compile pages:** Use the `compile-page.md` prompt to synthesize content into structured pages
5. **Lint:** Run `lint-structure.md` prompt periodically to check for gaps and inconsistencies

## Agent-Specific Use Cases

### WATCHER (Capability Evolution)
Create a `research` wiki for each new tool being evaluated. Use `local-deep-research` to populate it, then compile findings into a capability proposal.

### SCRIBE (Documentation)
Create `project` wikis for major workspace initiatives. Maintain the `workspace-architecture` wiki as the canonical structural reference.

### AUTOPILOT (Research Output)
After completing a research EPIC, scaffold a wiki to store and organize the findings for future reference.

### OJU ASA (Eagle Advantage)
Maintain the `eagle-advantage` domain wiki with current market intelligence, competitor analysis, and lead scoring patterns.

## Blast Radius

**Upstream:** None — pure file scaffolding, no external dependencies.

**Downstream:** Creates directories and files under `wiki/`. No production impact. Safe to run freely.

**Cost:** Free — local file operations only.

## Meta-Tool Review

1. Check if a wiki already exists before creating a new one — `ls wiki/` first.
2. Use the appropriate flavor — don't use `research` for a product wiki.
3. Edit `wiki.config.md` immediately after scaffolding — don't leave it at defaults.
4. Wikis are for persistent knowledge, not ephemeral task notes. If it won't be referenced again, don't create a wiki.

## Known Gotchas

- Plugin install requires Claude Code — use manual `init_wiki.sh` script for OpenClaw.
- Folder structure is flexible but must include `wiki.config.md` and `prompts/`.
- Custom prompts can be edited in each wiki's `prompts/` folder — do this for domain-specific wikis.

## See Also

- [[skills/local-deep-research/SKILL.md]] — for generating content to populate wikis
- [[skills/watcher/SKILL.md]] — capability evolution (primary consumer)
- [[skills/scribe/SKILL.md]] — documentation agent
- [[wiki/]] — all workspace wikis

## Verified Install (2026-05-07)
- **Script**: `~/.openclaw/workspace/skills/wiki-builder/scripts/init_wiki.sh`
- **Wiki root**: `~/.openclaw/workspace/wiki/` (7 wikis active)
