# 04 -- The Change Pipeline: Never Edit Live By Hand

The rule that separates a system that scales from one that rots: **every
durable change goes through a pipeline. You never edit the running system by
hand.**

## The pipeline

```
clone -> branch -> change -> gate -> review -> merge -> sync
```

1. **Clone / work in a repo**, never in the live workspace directly.
2. **Branch fresh** off the main line for each change. One change, one branch.
3. **Make the change** -- the smallest one that solves the problem.
4. **Gate it** -- run the pre-commit / validation check UNPIPED and read the
   real exit code. A gate you did not actually read is not a gate.
5. **Review** -- open a pull request. Even solo, the PR is the record of what
   changed and why.
6. **Merge** -- squash-merge to the main line.
7. **Sync** -- propagate the merged main to the live/running copy.

## Why this matters even when you are solo

- **A live hand-edit evaporates.** The next sync from the repo overwrites it,
  and your fix vanishes -- silently. The pipeline is the only way a change
  actually sticks.
- **The PR is the memory.** Six weeks later, "why is this like this?" is
  answered by the PR, not by anyone's recollection.
- **The gate catches the dumb mistake** before it reaches the running system,
  not after it breaks something at 3am.

## The gate is sacred

Run your validation check and READ THE EXIT CODE. Do not pipe it through
something that swallows the result. Do not eyeball the output and assume. The
single most common self-inflicted wound is "I ran the check" when the check
actually returned failure and nobody looked. If it exits non-zero, you are not
done.

## Branch hygiene

- One change per branch, branched fresh off main every time.
- Do not stack changes on a branch that is already in review.
- Do not push follow-up commits to a branch whose PR already merged -- they get
  orphaned. Branch fresh and open a new PR.
- Give branches unique names (a timestamp suffix prevents collisions with a
  stale same-name branch).

## The sync gotcha

The live copy is EXPECTED to have machine-local churn (state files, logs,
caches -- hundreds of them, by design). A tool that classifies "expected churn"
vs "real work drift" is worth building early, so a dirty working tree never
gets misread as "governance was bypassed." Real-work drift of zero is the
health signal, not a clean `git status`.

## When the pipeline is overkill

Phase A (vibe) does not need all this. A throwaway experiment in a scratch
directory is fine. The pipeline earns its weight the moment a change touches
something the system depends on to keep running. The test: *if this breaks,
does a loop stop or a wrong action fire?* If yes, it goes through the pipeline.
