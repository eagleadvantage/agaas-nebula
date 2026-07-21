# MECE Principle for Skill Writing

MECE is an acronym from management consulting: **Mutually Exclusive, Collectively Exhaustive**. Applied to skill writing, it is the single strongest defense against the two most common skill-system failure modes: **duplication** (the same doctrine in three places, drifting apart) and **gaps** (nobody owns a topic, so nobody remembers it).

## What MECE Means

- **Mutually Exclusive (ME):** Every idea, doctrine, or procedure has exactly one canonical home. No overlap between skills. No overlap between SKILL.md and AGENTS.md, SOUL.md, or other root docs.
- **Collectively Exhaustive (CE):** Between all skills and root docs, every task the fleet actually performs has a home. No common workflow lacks coverage.

Applied to the skills directory: every skill owns a distinct surface area, and every surface area the fleet operates on is owned by some skill.

## Why It Matters for Skill Writing

1. **Drift is silent and expensive.** If the same rule lives in two skills, they will diverge. An agent reads one, acts on it, and violates the other. The fleet does not notice until something breaks.
2. **Context is a public good.** Duplicated doctrine burns tokens twice every time both skills load. A MECE skill library is also a token-efficient skill library.
3. **The next agent's time is not free.** If a new agent cannot find the canonical home for a topic, it either invents a new one (adding duplication) or skips the rule entirely (adding a gap). Both are failures.
4. **Skill audits become possible.** MECE gives you a crisp question to answer: "Does this topic have one and only one owner?" Without MECE, audits devolve into opinion.

## How to Apply MECE When Writing a New SKILL.md

Before creating a new skill, work through this checklist:

1. **State the skill's surface area in one sentence.** If the sentence needs "and" to cover it, the skill is probably two skills.
2. **Grep the existing skill library for the core topic.** If a substantive chunk already exists elsewhere, your new skill either (a) does not need to exist, or (b) should link to the existing skill rather than restate it.
3. **Grep AGENTS.md, SOUL.md, USER.md, TOOLS.md, and WORKSPACE_PHILOSOPHY.md for the core topic.** Fleet-wide doctrine lives in the root docs; tool-specific procedural knowledge lives in skills. If the topic is fleet-wide, extend the root doc and link from SKILL.md. Do not restate it.
4. **Name the thing your skill owns exclusively.** Write a one-line "This skill is the canonical home for: X" statement at the top of SKILL.md. If X overlaps with another skill's X, resolve the overlap before writing more.
5. **Cross-link, do not copy.** When your skill needs doctrine from a sibling skill or from AGENTS.md, link to it. Do not paste the content.

## How to Apply MECE When Updating an Existing Skill

Most skill writing is editing, not greenfield. The MECE discipline is different:

1. **Before adding a new section, ask: should this live in a different skill?** If a sibling skill already owns the topic, add the new content there, then link from this skill if needed.
2. **Before expanding an existing section, ask: is this section drifting toward another skill's territory?** If you find yourself explaining how `n8n` workflows work inside the `github` skill, stop. Link out.
3. **When you notice two skills covering overlapping ground, pick a canonical owner and delete from the other.** Leave a one-line pointer: "For X, see `skills/<owner>/SKILL.md`."
4. **When you notice a gap, decide which existing skill is the nearest owner.** Most "gap" content fits into an existing skill. Only create a new skill when the surface area is genuinely distinct.
5. **Update the `description` frontmatter after a scope change.** The description is the triggering mechanism. If scope shifted, the trigger language must shift too, or the skill stops firing for relevant tasks.

## Example: Workflow Debugging Philosophy Belongs in ONE Place

The canonical example of MECE in action is a root-cause debugging doctrine ("Leave no stone unturned. When you find one bug, investigate adjacent systems. Never patch and move on."). This doctrine is tempting to paste in several places:

- `skills/n8n/SKILL.md` -- because most bugs surface in n8n workflows
- `skills/<your-orchestrator>/SKILL.md` -- because ORCHESTRATOR reviews PRs and might encounter bugs
- `skills/workflow-debugging/SKILL.md` -- because it is explicitly a debugging skill
- `AGENTS.md` -- because it is fleet-wide doctrine

**MECE says: pick one.** The canonical owner is `skills/workflow-debugging/SKILL.md`, because the doctrine is specifically about the debugging discipline (how to investigate, how far to go, what to document). Every other location that needs the doctrine links to it:

- `skills/n8n/SKILL.md` -- "When a workflow fails, follow `skills/workflow-debugging/SKILL.md`."
- `AGENTS.md` -- "All agents doing debugging MUST read `skills/workflow-debugging/SKILL.md`."

One source of truth. Many pointers. When the doctrine evolves, only one file is edited, and every pointer automatically stays accurate.

**The failure mode to avoid:** pasting the doctrine into all four files "for discoverability." Within a month, they drift. One file says "investigate adjacent systems." Another says "investigate the same codebase." A third says nothing about adjacency at all. Agents now follow whichever file they read first. The fleet is silently inconsistent.

## Quick Checklist (Before You Commit)

Before you commit a new or updated skill, answer these:

- [ ] Does every section of this SKILL.md have a distinct topic that no other skill owns?
- [ ] Have I grepped siblings and root docs for overlap? If overlap exists, have I resolved it?
- [ ] Is every cross-topic reference a link, not a paste?
- [ ] Does the `description` frontmatter still accurately describe the skill's exclusive surface area?
- [ ] If I removed this skill tomorrow, would anything the fleet does become uncovered? (If no, the skill may not justify existence.)

If any box is unchecked, fix it before committing. MECE violations are silent today and expensive tomorrow.

---
Part of: [[skills/skill-creator/SKILL.md]]
