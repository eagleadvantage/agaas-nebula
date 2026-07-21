---
name: first-principles-decisions
description: >-
  Make system-critical decisions by solving the stated objective function with
  evidence -- constraints first, candidates priced, sentiment banned. Use when
  choosing models, tools, vendors, architectures, or any decision the owner will
  later ask "why did you pick this?"
version: 1.0.0
author: ASA (principal-engineer handoff, 2026-07-06)
trigger-phrases:
  - "which model/tool/vendor should we use"
  - "solve the objective function"
  - "justify this technical choice"
  - "capability maximization cost minimization"
---

## What This Skill Owns Exclusively

- decision-protocol-for-system-critical-choices
- objective-function-framing

# First-Principles Decisions

> **Engine upgrade (2026-07-15):** this protocol governs WHEN a decision gets
> first-principles treatment; the CONSTRUCTION itself now runs through
> [[skills/first-principles/SKILL.md]] -- write the derivation ledger, validate
> with `tools/first-principles/fp_check.py`, red-team it via
> [[skills/socratic-reasoner/SKILL.md]], then apply the protocol below.


The owner's standing frame: **"highest reasoning at optimally minimized cost"** --
generalized: every choice is an objective function plus constraints. A pick you
cannot defend with numbers is a guess wearing a suit.

## The protocol

1. **State the objective function in one sentence** before looking at candidates.
   ("Max root-cause accuracy per dollar, subject to availability >= X.")
2. **State the hard constraints** -- they disqualify before scores matter. Owner
   examples that are BINDING here: bring-your-own-model (nothing married to one
   vendor family), vendor-direct-when-keyed, never-local-for-latency-critical.
3. **Price every candidate in the unit that matters** -- not $/token but
   $/resolved-incident, $/qualified-lead, $/merged-PR: `unit cost x volume /
   success rate`. (The 2026-07-06 SYSFIX lesson: sonnet-5 at $0.48/run vs
   deepseek-v4-pro at $0.094 -- a 5x spread invisible until priced per run.)
4. **Name your bias, then correct** (metacognition-self-audit rule 4). An
   Anthropic runtime defaults to Anthropic models; an engineer defaults to tools
   they know. Sentiment is not allowed IN EITHER DIRECTION -- refusing a costly
   winner is also sentiment.
5. **Decide reversibly when evidence is thin**: pick the incumbent-or-cheapest,
   flag the decision "under evaluation" IN THE CONFIG's evidence field, and file
   the empirical eval to RESEARCHER with acceptance criteria. Never let a thin
   decision masquerade as a solved one.
6. **Record the why where the config lives** (`_evidence` fields, commit
   messages), not in chat. Future sessions read configs, not conversations.

## Anti-patterns (all observed in production)

- Choosing on operational convenience and presenting it as capability analysis.
- "Best model" claims from memory instead of the live pricing/benchmark tables.
- Deciding membership and model in one breath -- decouple WHO is system-critical
  (owner judgment) from WHICH tool serves them (evidence).
- Re-litigating a decided constraint because a candidate scores well ("it's
  vendor-locked but really good" -- disqualified is disqualified).
