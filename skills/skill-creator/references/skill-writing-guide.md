# Skill Writing Guide

Complete how-to for writing SKILL.md files. Read this after understanding MECE principles (`mece-principle.md`).

> **Last updated: 2026-05-08** — Canonical frontmatter format updated to workspace standard. The old `metadata:` sub-block and `allowed-tools` fields are **deprecated and must not be used**. See the YAML Safety Rules section.


---

## Required Frontmatter Fields

Every SKILL.md must start with YAML frontmatter using this exact structure:

```yaml
---
name: skill-name
description: >-
  What the skill does and when to use it. Use the block scalar style (>-)
  to avoid all YAML escaping issues. Write as many lines as needed.
  Include trigger phrases here.
version: 1.0.0
author: ASA
trigger-phrases:
  - "phrase one"
  - "phrase two"
  - "phrase three"
---
```

**Field details:**

| Field | Required | Rules |
|---|---|---|
| `name` | Yes | Unique, 1-64 chars, lowercase letters/numbers/hyphens only. Must match directory name. |
| `description` | Yes | Use `>-` block scalar style (see YAML Safety Rules). Include what the skill does AND when to use it. |
| `version` | Yes | Semver string: `1.0.0`, `1.2.3`, etc. |
| `author` | Yes | Creator's name or team identifier (e.g., `ASA`, `DOCUMENTER`). |
| `trigger-phrases` | Yes | YAML list of quoted strings. At least 1 phrase required. Used by the router to discover the skill. |

**Fields that must NOT appear in frontmatter:**

- `allowed- deprecated, not used by this workspacetools` 
- `metadata:` sub- deprecated, caused the 93-skill duplicate frontmatter bug (Drift #28)block 
- Any nested YAML objects inside the frontmatter block

---

## YAML Safety Rules ( Read Before Writing)Critical 

These rules prevent the most common SKILL.md validation failures.

### Rule 1: Always use block scalar style for descriptions

** double-quoted string with internal quotes:**Wrong 
```yaml
description: "Validate CSV files. Use when \"importing\" or \"fixing\" data."
```
This produces `Invalid properties` in Obsidian and YAML parse errors in agents.

** double-quoted string with escaped backslash-quotes:**Wrong 
```yaml
description: "Validate CSV files. Use when \\"importing\\" data."
```
This is doubly  `\\"` is invalid YAML.broken 

** block scalar style:**Right 
```yaml
description: >-
  Validate CSV files. Use when "importing" or "fixing" data. No escaping needed.
```
Block scalar (`>-`) treats the value as plain text. Double quotes, single quotes, colons, and backslashes all work without escaping. **Always use this style.**

### Rule 2: One frontmatter block only

A SKILL.md file has exactly **one** frontmatter block: the first `---` opens it, the second `---` closes it. All `---` horizontal rules in the body are  they are not frontmatter.fine 

** duplicate frontmatter with metadata sub-block:**Wrong 
```yaml
---
name: my-skill
description: >-
  Does something useful.
version: 1.0.0
metadata:
  version: 2.0.0
  trigger-phrases:
    - "phrase"
trigger-phrases:
  - "phrase"
---
```

** single clean block:**Right 
```yaml
---
name: my-skill
description: >-
  Does something useful.
version: 1.0.0
author: ASA
trigger-phrases:
  - "phrase"
---
```

### Rule 3: Validate before committing

Run the YAML validator before every commit:
```bash
python3 tools/validate-all-skills-yaml.py
```
Expected output: `All N skills pass YAML validation`

If any skill fails, fix the frontmatter before committing. Do not commit broken YAML.

### Rule 4: Use the compliance audit tool

Run the full compliance audit to catch all structural issues:
```bash
python3 tools/audit-skill-compliance.py
```
This checks: SKILL.md presence, frontmatter validity, required fields, trigger phrases, and registry sync.

---

## Workspace vs agentskills.io Standard

The workspace extends the base agentskills.io standard (`name` + `description`) with three additional fields that power the routing and discovery system:

| Field | agentskills.io | Workspace |
|---|---|---|
| `name` | Required | Required |
| `description` | Required | Required (block scalar style) |
| `version` | Not specified | Required |
| `author` | Not specified | Required |
| `trigger-phrases` | Not specified | Required (powers the router) |

The `trigger-phrases` list is indexed by `tools/register_skill.py` into `.agents/skill-trigger-index.json`. This is the primary mechanism by which agents discover skills. A skill with no trigger phrases is invisible to the router.

---

## File Size Targets

Keep SKILL.md lean:

- **SKILL.md body:** Under 500 lines, under 5000 tokens
- **Frontmatter + body combined:** Should be loadable as a unit
- **Overflow:** Move to `references/` with clear trigger conditions

Pattern:
- `SKILL.md`: Core workflow + decision trees
- `references/advanced-usage.md`: Edge cases, variants, detailed examples
- `references/troubleshooting.md`: Failure modes, recovery steps
- `references/examples/`: Runnable code samples

---

## Naming Conventions

Keep names predictable:

| Item | Convention | Example |
|---|---|---|
| Skill directory | lowercase kebab-case | `skill-writer`, `csv-validator` |
| Main file | exactly `SKILL.md` | `SKILL.md` |
| Reference docs | lowercase kebab-case | `advanced-usage.md`, `api-reference.md` |
| Scripts | language-native | `validate.py`, `cleanup.sh` |
| Schemas | descriptive | `schema.json`, `types.ts` |

Avoid: UPPERCASE, spaces, vague names (`misc.md`, `stuff.md`), multiple entry files.

---

## Compliance Checklist

Before registering a skill, verify every item:

```
Frontmatter:
- [ ] File starts with ---
- [ ] name matches directory name exactly
- [ ] description uses >- block scalar style
- [ ] description is clear and triggering (not generic)
- [ ] version is semver (e.g., 1.0.0)
- [ ] author is set
- [ ] trigger-phrases has at least 1 phrase
- [ ] No metadata: sub-block
- [ ] No allowed-tools field
- [ ] python3 tools/validate-all-skills-yaml.py passes

Body:
- [ ] Instructions are imperative/infinitive form
- [ ] No hardcoded machine-specific paths (unless environment-specific)
- [ ] No secrets, credentials, or API keys
- [ ] Instructions are explicit enough for another agent to follow
- [ ] At least one working example is included (SKILL.md or references/)

Registration:
- [ ] python3 tools/register_skill.py <skill-name> succeeds
- [ ] [registry] line shows 'added' or 'updated'
- [ ] [trigger-index] line shows >= 1 trigger phrase(s)
- [ ] [skill-map] line confirms SKILL-MAP.md regenerated
```

---

## Common Mistakes

### 1. Using the old metadata: sub-block format

**Wrong (deprecated  caused Drift #28):**format 
```yaml
---
name: my-skill
description: "Does something."
version: 1.0.0
metadata:
  version: 2.0.0
  author: ASA
  trigger-phrases:
    - "phrase"
trigger-phrases:
  - "phrase"
---
```

**Right (current workspace format):**
```yaml
---
name: my-skill
description: >-
  Does something. Use when you need to do this thing.
version: 1.0.0
author: ASA
trigger-phrases:
  - "phrase"
---
```

### 2. Missing or Weak Description

**Wrong:**
```yaml
description: >-
  Helps with files.
```

**Right:**
```yaml
description: >-
  Validate and transform CSV files. Use when importing CSV data, fixing
  formatting issues, or converting between CSV schemas.
```

### 3. Vague Steps

**Wrong:**
```
1. Read the file
2. Do the thing
3. Fix any issues
```

**Right:**
```
1. Read the target file with pandas.read_csv(filename)
2. Validate column names against the schema (see references/schemas.md)
3. If validation fails, apply transformations from references/transforms.md
```

### 4. Oversized Body

**Wrong:** Everything in one giant SKILL.md

**Right:** Core workflow in SKILL.md, detailed examples/advanced patterns in `references/`. Link clearly with trigger conditions.

### 5. Weak Examples

**Wrong:** Pseudocode or description-only

**Right:** Runnable, concrete code the agent can copy and modify

---

## Template: Minimal Skill

Under 100 lines, complete and functional:

```
---
name: log-summarizer
description: >-
  Summarize application logs and identify failure patterns. Use when reviewing
  log files, debugging incidents, or extracting error trends from server output.
version: 1.0.0
author: ASA
trigger-phrases:
  - "summarize logs"
  - "analyze log file"
  - "find errors in logs"
  - "debug from logs"
---

## What This Skill Owns Exclusively
- log-analysis
- error-pattern-extraction

# Log Summarizer

1. Read the target log file.
2. Identify repeated errors, error codes, and timestamps.
3. Group errors by root cause or component.
4. Summarize the main issue first (what failed most frequently).
5. Quote the most relevant lines (4-5 total).
6. If the root cause is unclear, list the top 2 likely explanations.

## Example

Input: /var/log/app.log (1000 lines, 20 distinct errors)

Output:
  Primary issue: Database connection timeouts (487 occurrences)
  Timeline: 14:32:01 - 14:45:33 UTC
  Component: auth-service-3
  Most relevant lines:
  [14:32:01] ERROR: Connection pool exhausted (max=100, current=101)
  [14:32:02] ERROR: 10 pending queries dropped
  [14:45:30] INFO: Service recovered after restart

See references/error-mapping.md for common error codes and their fixes.
```

---

## Self-Check Workflow

When writing or auditing:

1. Validate frontmatter: `python3 tools/validate-all-skills-yaml.py`
2. Check `name` matches directory name
3. Count lines and estimate tokens
4. Move oversized content to `references/`
5. Re-read as if you have no context (does it make sense?)
6. Check for vague steps, hidden assumptions, weak examples
7. Run compliance audit: `python3 tools/audit-skill-compliance.py`
8. Register: `python3 tools/register_skill.py <skill-name>`
9. Verify MECE: no overlap with other skills, no gaps in coverage

---

## Integration with MECE

Before adding or changing any skill content, check:

1. **Does this overlap with another skill?** If yes, consolidate or clarify the boundary.
2. **Is there a gap where agents would not know what to do?** If yes, add coverage.
3. **Does this document the same doctrine in two places?** If yes, keep one version, link to it.

Example: The workflow-debugging doctrine belongs in exactly ONE place (`skills/workflow-debugging/SKILL.md`), not scattered across AGENTS.md, n8n/SKILL.md, and multiple debugging guides.

---

## Troubleshooting

### "Invalid properties" in Obsidian

The description field contains unescaped quotes or backslash-quote sequences inside a double-quoted YAML string. Fix: change `description: "..."` to `description: >-` block scalar style.

### Frontmatter fails validation

Check that:
- File starts with `---`
- `name` matches the folder name exactly
- `description` uses `>-` block scalar style
- No `metadata:` sub-block
- `trigger-phrases` is a YAML list (not a string)
- `version` is a semver string (not a number)

### Skill does not trigger

Improve the `trigger-phrases` list. Include:
- The most natural ways a user would ask for this skill
- Verb-noun phrases (e.g., "create a skill", "audit a skill")
- Domain-specific terms (e.g., "SKILL.md compliance", "register skill")

Then re-run: `python3 tools/register_skill.py <skill-name>`

### SKILL.md is too large

Move to `references/`:
- Edge cases and advanced patterns
- Long examples and code samples
- Internal design notes
- Troubleshooting guides (except quick-reference items)
- Schema definitions

Keep in `SKILL.md`:
- Core workflow (steps 1-5 of the main task)
- Quick-reference decision trees
- Mandatory compliance notes
- Integration points with other skills

---

## Tooling Reference

| Tool | Purpose | Command |
|---|---|---|
| `validate-all-skills-yaml.py` | Validate all SKILL.md YAML parses cleanly | `python3 tools/validate-all-skills-yaml.py` |
| `audit-skill-compliance.py` | Full compliance check (structure, fields, registry) | `python3 tools/audit-skill-compliance.py` |
| `register_skill.py` | Register skill in registry, trigger index, SKILL-MAP | `python3 tools/register_skill.py <name>` |
| `generate-skill-map.py` | Regenerate SKILL-MAP.md from registry | `python3 tools/generate-skill-map.py` |
| `fix-skill-frontmatter-v3.py` | Bulk repair of frontmatter (remove metadata sub-block) | `python3 tools/fix-skill-frontmatter-v3.py` |
| `fix-desc-final.py` | Bulk repair of description escaping issues | `python3 tools/fix-desc-final.py` |

---

## See Also

- `mece-principle.md` — Avoiding duplication and gaps in skill systemsmd` 
- `skill-creation-process.md` — Step-by-step creation workflowmd` 
- `../../../skills/workflow-debugging/references/known-drifts.md` — Drift #28 (duplicate frontmatter), Drift #29 (YAML escaping)md` 
- AgentSkills spec: https://agentskills.io/specification
- AgentSkills best practices: https://agentskills.io/skill-creation/best-practices

---
Part of: [[skills/skill-creator/SKILL.md]]
