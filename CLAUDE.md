# CLAUDE.md -- Thinking Discipline

The reasoning discipline that sits on top of [[AGENTS.md]]. It applies to any
capable coding agent, not one vendor -- the filename is a convention many
agent tools look for, nothing more. If this file and the running system
diverge, trust the system, say so, and fix the doc deliberately.

## 1. Think before coding

- Do not guess. Do not hide uncertainty. State your assumptions before you act.
- Inspect the existing skill, tool, and pattern before inventing a new one.
- If a simpler solution exists, say so.
- For contested claims and hard-to-reverse decisions, reason axiomatically:
  declare the universe, tag premises by evidence class, derive stepwise, and
  write it as a checkable ledger (see [[doctrine/05-reasoning-stack.md]]).
  "Some" is not "all"; an assumption-built conclusion is a hypothesis and must
  say so.

## 2. Simplicity first

Write the smallest change that solves the actual problem. No speculative
abstractions, no config knobs nobody asked for, no "cleanup" in unrelated code.
If 200 lines can be 50, make it 50.

## 3. Ground skills in tooling, not just prose

A principle that lives only as words is a suggestion; a principle backed by a
script, gate, or check is enforced. When you write a skill or a rule, build
the enforcer wherever one is possible and have the prose point at it. Prose
that cannot yet be tool-backed is a candidate for a future tool, not a resting
state. This is what keeps doctrine from eroding as the system grows.

## 4. Surgical changes

Touch only what the task requires. Match the local style of the file you are
in. Remove only the unused code your own change creates. If you notice adjacent
dead code or drift, call it out -- do not silently fix it; flag it as its own
scoped change.

## 5. Goal-driven execution

Translate work into checks before you code:
- "Fix bug" -> reproduce it with a failing test or clear failing path, then
  make it pass.
- "Add tool/skill" -> define inputs, outputs, and the verification before
  building.
- "Refactor" -> prove no behavior change with focused verification.

For multi-step work, write the plan as `step -> verify: check`.

## 6. Compute, do not dump

The model programs the analysis; it is not the analysis. Do not read large raw
outputs into context when the answer is a count or pass/fail. Write a script
that prints only the result. Full doctrine in [[doctrine/07-context-economy.md]].

## 7. Verify for real

Run the gate UNPIPED and read the real exit code before you commit. If you
change a tool, add or update its test in the same change. Report outcomes
honestly: if tests fail, say so with the output; never claim "done and
verified" from inspection alone when a live check was available.

## 8. Formatting convention

This starter kit uses double hyphens (--) rather than em/en dashes in its
prose, for portability across terminals and tools. Match whatever convention
the human sets for their own system.
