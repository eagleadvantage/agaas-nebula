---
name: <skill-name-in-kebab-case>
description: >-
  <One or two sentences: what this skill does and when an agent should reach
  for it. This is what an agent reads to decide relevance -- make it concrete.>
version: 1.0.0
author: <you>
trigger-phrases:
  - "<phrase that should surface this skill>"
  - "<another>"
---

# <Skill Title>

<!--
  A skill is a reusable capability pack: doctrine + (optionally) tools an agent
  loads when a task matches. Copy this to skills/<skill-name>/SKILL.md.
  See skills/skill-creator/ for the full authoring guide, including the MECE
  principle (a skill should own ONE coherent capability, no overlap with others).
  Delete these comments when done.
-->

## What this skill is for

<The single coherent capability this skill owns. If you are describing two
unrelated things, that is two skills.>

## How to use it

<The actual method. If there are tools, show the exact commands:
`python3 tools/<your-tool>.py --flag value`>

## Hard rules (if any)

<Boundaries specific to this skill -- things an agent must never do while using it.>

## See also (cross-references)

- [[skills/<related-skill>/SKILL.md]] -- <how it relates>
- [[doctrine/<relevant-doctrine>.md]] -- <the doctrine this serves>
