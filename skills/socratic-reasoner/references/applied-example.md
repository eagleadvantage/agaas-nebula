# Applied Example -- Socratic Interrogation of a Real Decision

A worked example of running a concrete claim through the toolkit end to end.
Swap in any decision your own agent faces; the shape is what matters.

## The claim under test

> "We should switch our default model to the cheapest frontier model on the
> board -- it benchmarks within 2% of what we run now at one-fifth the cost."

Sounds obviously right. That is exactly when to interrogate it.

## Step 1 -- Elenchus (surface the hidden premises)

`python3 tools/socratic-elenchus.py --claim "<the claim>" --domain process`

The elenchus forces the unstated premises into the open:

- P1: the benchmark used is representative of OUR actual workload. (evidence
  class: assumption -- the public benchmark is not our task mix.)
- P2: "within 2%" on aggregate holds on the tasks we care MOST about.
  (assumption -- aggregate hides tail behavior.)
- P3: cost is the binding constraint. (contested -- reliability/latency may
  bind first for a live loop.)
- P4: switching has no migration cost or regression risk. (false -- every
  model swap is a behavior change that must be re-verified.)

## Step 2 -- Fallacy scan (is the argument's FORM sound?)

`python3 tools/fallacy-scan.py --input decision-note.md`

Common hits on cost-driven swaps:
- **False dilemma** -- "cheap model or expensive model" ignores a tiered
  router that uses each where it is strongest.
- **Hasty generalization** -- one aggregate benchmark score generalized to
  all tasks.
- **Appeal to novelty** -- "newest on the board" treated as a merit.

## Step 3 -- Bias check (are WE reasoning cleanly?)

`python3 tools/cognitive-bias-check.py --decision "switch default model to cheapest frontier"`

- **Anchoring** on the headline cost-per-token number.
- **Confirmation bias** -- we wanted a cheaper bill, so a within-2% score
  reads as permission.

## Step 4 -- First-principles ledger (derive, do not assert)

`python3 tools/first-principles/fp_check.py` -- build the ledger:

- Universe: our live task distribution over the next 30 days.
- Partition (MECE): latency-critical / reasoning-heavy / bulk-cheap tasks.
- Derivation: the cheapest model wins ONLY the bulk-cheap partition on the
  evidence in hand; the other two partitions have no supporting evidence
  that it holds up. Conclusion for those: HYPOTHESIS, not fact.

## The verdict the toolkit produces

Not "yes" or "no" but a *shaped* answer with its weakest premise exposed:

> Route the bulk-cheap partition to the cheap model now (evidence: strong).
> Keep the reasoning-heavy and latency-critical partitions until an access
> test on OUR tasks clears them (evidence: none yet). The "within 2%" claim
> is an untested hypothesis outside the bulk partition -- labeled as such.

That is the whole point: the toolkit does not make you right, it makes your
reasoning **checkable** and shows exactly which premise would break the
conclusion. When you are wrong, you find out in seconds instead of auditing
a vibe. See [[skills/socratic-reasoner/SKILL.md]] for the full doctrine.
