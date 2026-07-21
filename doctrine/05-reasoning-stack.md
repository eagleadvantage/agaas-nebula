# 05 -- The Reasoning Stack: Make Thinking Checkable

The crown jewel of this repo. A capable model can produce a confident,
beautifully-written, completely wrong recommendation. The reasoning stack
exists to make the model's thinking **checkable** -- so when it is wrong, you
find out in seconds by looking at the weakest premise, instead of auditing a
vibe after it has already cost you.

## The four tools

All live in `tools/`; the doctrine lives in `skills/first-principles/`,
`skills/first-principles-decisions/`, and `skills/socratic-reasoner/`.

### 1. First-principles ledger -- `tools/first-principles/fp_check.py`
Build a checkable derivation ledger for a contested or high-stakes claim:
- **Declare the universe** you are reasoning over.
- **Partition it MECE** (mutually exclusive, collectively exhaustive) -- this
  is just set theory: "MECE" is a partition of a set, "some vs all" is a
  quantifier.
- **Tag every premise by evidence class** (fact / cited / assumption /
  contested).
- **Derive stepwise.** A conclusion built on an assumption is a HYPOTHESIS and
  must be labeled one. "Some" is never silently promoted to "all."

### 2. Socratic elenchus -- `tools/socratic-elenchus.py`
`--claim "<claim>" --domain <code|process|argument>`. Interrogates a claim to
drag its hidden premises into the open before you commit to it. The premises
you did not know you were assuming are where decisions go wrong.

### 3. Fallacy scan -- `tools/fallacy-scan.py`
`--input <file>`. Checks the FORM of an argument against a taxonomy of logical
fallacies (false dilemma, hasty generalization, appeal to novelty, and dozens
more). A conclusion can be true and the argument for it still rotten; this
catches the rotten argument.

### 4. Cognitive-bias check -- `tools/cognitive-bias-check.py`
`--decision "<decision>"`. Turns the lens on YOU. Anchoring, confirmation bias,
sunk cost -- the ways the reasoner (human or model) fools itself.

## The Big-Decision Protocol

Before recommending anything hard to reverse or above trivial stakes --
architecture, money/legal-shaped choices, a model swap, a contested claim --
you MUST:
1. Build the `fp_check` ledger (universe, premises tagged, hypotheses labeled).
2. Run `fallacy-scan` on your own draft and `cognitive-bias-check` on the
   decision.
3. Present the conclusion WITH its ledger verdict and the evidence class of its
   **weakest premise**.

The output is not "yes" or "no." It is a SHAPED answer: what is supported by
strong evidence, what is an untested hypothesis, and exactly which premise
would break the whole thing if it were false.

## Wire it into the agent

The most valuable move is to put this in an agent's boot sequence so it loads
the reasoning skills every session, and make the Big-Decision Protocol a
binding rule for material recommendations. See the worked example in
`skills/socratic-reasoner/references/applied-example.md`.

## Why it is worth the tokens

It is not free -- running the ledger on every trivial choice would be waste
(see [[doctrine/07-context-economy.md]]). Reserve it for decisions where being
wrong is expensive. On those, it is the cheapest insurance you will ever buy:
the difference between "the agent confidently torched my books" and "the agent
flagged that premise 3 was an untested assumption before I approved."
