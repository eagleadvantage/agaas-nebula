---
name: socratic-reasoner
description: >-
  Detect logical fallacies, cognitive biases, and structural weaknesses in decisions,
  requirements, architecture, and UX designs. Uses the Socratic elenchus method
  to interrogate claims and propose defensible revisions. Use when reviewing PRs,
  auditing architecture, or evaluating product requirements.
version: 1.0.0
author: ASA
trigger-phrases:
  - "review this decision for logical fallacies"
  - "run a socratic interrogation on this claim"
  - "check this design for cognitive biases"
  - "audit the reasoning in this PR"
  - "apply the socratic method to this requirement"
---

# Socratic Reasoner

This skill provides a systematic, tool-grounded framework for detecting logical fallacies, cognitive biases, and structural weaknesses in software engineering and product decisions. It is grounded in the Socratic elenchus method, formal/informal fallacy taxonomies, and behavioral economics.

## Pipeline position (2026-07-15)

This skill is the ATTACK stage: **BUILD** ([[skills/first-principles/SKILL.md]]
-- derivation ledger, fp_check-validated) -> **ATTACK** (here: fallacy scan +
elenchus against the ledger's axioms and steps) -> **DECIDE**
([[skills/first-principles-decisions/SKILL.md]]). A ledger that has not been
attacked is a draft; an attack without a ledger has nothing solid to grip.

## What This Skill Owns Exclusively
- **Logical Fallacy Detection:** Identifying structural errors in reasoning (e.g., False Dilemma, Sunk Cost).
- **Cognitive Bias Scanning:** Detecting psychological traps in decision-making (e.g., Anchoring, Halo Effect).
- **Socratic Interrogation (Elenchus):** The 5-step process of surfacing premises, testing them with counter-questions, finding contradictions, and revising claims.
- **Argumentation Scheme Analysis:** Evaluating presumptive reasoning against critical questions.

## When NOT to Use This Skill
- Do not use for code syntax or style reviews (use `code-diff-review`).
- Do not use for checking compliance with workspace rules (use `workspace-pr-reviewer`).
- Do not use for an agent checking its own output before sending (use `metacognition-self-audit`).

## The Three Interrogation Tools

This skill is enforced by three CLI tools. **Never rely on prose or LLM intuition alone to detect fallacies.** Always run the text through the appropriate tool.

### 1. Fallacy Scanner (`tools/fallacy-scan.py`)
Scans a document or text block for 60+ logical fallacies across formal, relevance, and unacceptable premise categories.

```bash
# Scan a specific claim
python3 tools/fallacy-scan.py --text "We must use microservices because Netflix does."

# Scan a full document with context
python3 tools/fallacy-scan.py --file architecture-decision.md --target-type architecture

# Filter for high-severity fallacies only
python3 tools/fallacy-scan.py --file pr-description.md --min-severity 3
```

### 2. Cognitive Bias Checker (`tools/cognitive-bias-check.py`)
Detects System 1/System 2 biases in decision-making, planning, and UX design.

```bash
# Check a UX decision
python3 tools/cognitive-bias-check.py --text "Users will love this because we love it." --domain ux

# Check a project plan for estimation biases
python3 tools/cognitive-bias-check.py --file project-plan.md --domain engineering
```

### 3. Socratic Elenchus (`tools/socratic-elenchus.py`)
Runs the 5-step Socratic method (Wonder → Hypothesis → Elenchus → Aporia → Revision) on a specific claim.

```bash
# Single-pass interrogation
python3 tools/socratic-elenchus.py --claim "We must rewrite the app in Rust to scale."

# Multi-turn interactive dialogue (for agents)
python3 tools/socratic-elenchus.py --interactive
```

## Core Doctrine: The Socratic Stance

When reviewing work or interrogating a decision, agents MUST adopt the Socratic stance:
1. **Never attack the person.** Attack only the logical structure of the claim.
2. **Never assert a conclusion.** Ask "what" questions that force the interlocutor to confront their own contradictions.
3. **Avoid "Why" questions.** "Why" triggers defensiveness. Use "What makes us believe..." or "What evidence supports..."
4. **Seek the Aporia.** The goal is not to win a debate, but to reach *aporia*—the state of recognizing a contradiction—so the claim can be revised into something defensible.

## References

Before conducting a deep review, consult the relevant taxonomy:
- `references/fallacy-taxonomy.md` — 60 formal and informal fallacies with software examples.
- `references/argumentation-schemes.md` — 20 presumptive reasoning patterns and their critical questions.
- `references/applied-example.md` — Worked examples of applying these tools to real product decisions.
