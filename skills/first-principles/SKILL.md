---
name: first-principles
description: >-
  Constructive reasoning engine: decompose any contested claim or
  system-critical decision to axioms and rebuild it as a machine-checkable
  derivation ledger, with set-theoretic rigor (universe, partitions,
  quantifiers, replacement mappings). Use when a decision is expensive to
  reverse, when a bold claim smells like received wisdom, or when someone says
  "X will replace Y". Triggers: "first principles", "from first principles",
  "decompose this", "is this actually true", "rebuild the argument".
version: 1.0.0
author: ASA (owner directive 2026-07-15)
trigger-phrases:
  - "first principles"
  - "from first principles"
  - "decompose this decision"
  - "rebuild the argument"
  - "fp ledger"
---

## What This Skill Owns Exclusively

- axiomatic-deductive-construction (build arguments UP from tagged axioms)
- derivation-ledger-format-and-validation (tools/first-principles/fp_check.py)
- set-theoretic-reasoning-operators (universe, partition/MECE, quantifier,
  replacement-mapping discipline)

MECE boundaries: [[skills/socratic-reasoner/SKILL.md]] owns ATTACKING finished
arguments (fallacies, biases, elenchus). [[skills/first-principles-decisions/SKILL.md]]
owns WHEN the decision protocol applies. This skill owns CONSTRUCTING the
argument. The full pipeline: **BUILD (here) -> ATTACK (socratic) -> DECIDE
(decisions protocol).**

# First Principles -- reason from axioms, in a form a tool can check

First-principles thinking fails in the wild not from lack of boldness but from
smuggled assumptions wearing axiom costumes. The countermeasure is structure:
write the reasoning as a LEDGER that `fp_check.py` can validate. Rigor is not
the enemy of bold conclusions -- it is what separates them from contrarianism
cosplaying as insight.

Historical lineage (cite it correctly): the method is axiomatic-deduction --
Euclid's, revived by Galileo and Newton, and given its modern foundation by
set theory (Cantor, 1870s). "MECE" is simply a partition of a set.

## The six operators

1. **Universe first.** Declare the universe of discourse U before arguing.
   Most bad arguments die here: they quantify over an undefined set.
2. **Axiom register.** Every premise gets an evidence class:
   `physical-law | definition | measured-fact | assumption | convention`.
   A conclusion resting on an `assumption` is a HYPOTHESIS, and the ledger
   says so out loud.
3. **Partition check.** Any claimed decomposition of U must be a partition:
   disjoint + exhaustive, each with a stated argument. MECE is set theory,
   not a slide-deck vibe.
4. **Derivation DAG.** Each inference cites only axioms or earlier steps.
   No cycles, no orphans, every conclusion grounded. The tool checks this
   mechanically.
5. **Quantifier audit.** Tag claims `all | some | most | none | exactly-one`.
   The single most common reasoning failure is the silent slide from "some"
   to "all" -- the tool rejects an `all` derived only from `some` premises
   unless an explicit justification is attached.
6. **Replacement-as-mapping.** "X will replace Y" asserts a mapping covering
   ALL of Y's functions. Enumerate Y's function set; map every element or
   mark it uncovered. (Worked example: "AI agents will kill programming
   languages" -- writing code maps, but reading, verifying, diffing, and
   contracting-between-parties must each be addressed, not assumed away.)

## How to run it

```bash
# validate a ledger (JSON; schema documented in the tool's docstring)
python3 tools/first-principles/fp_check.py path/to/ledger.json
# exit 0 = structurally valid (warnings allowed); exit 1 = hard errors
```

Write the ledger FIRST, prose second. The prose is a rendering of the ledger,
never the other way round. Worked examples in `references/`:
`programming-languages-naive.json` (fails -- shows the trap) and
`programming-languages-rigorous.json` (passes with documented assumptions).

## When to invoke

- Decisions expensive to reverse (architecture, migrations, vendor cutover).
- Any "X replaces Y" or "X is obsolete" claim -- yours or anyone's.
- When the owner or an agent notices reasoning that leans on convention
  ("we've always...", "everyone uses...", "Netflix does...").
- Before filing a proposal that changes doctrine.

## Standing rules

- An unfalsifiable axiom is a `convention` or `assumption`, never a
  `measured-fact` -- classify honestly or the whole ledger is theater.
- After BUILD, hand the ledger to socratic-reasoner for the ATTACK pass;
  a ledger that has not been attacked is a draft.
- The tool checks structure, not truth: garbage axioms in, valid garbage out.
  Axiom quality is the human/agent's responsibility; the ledger makes that
  responsibility visible and assignable.
