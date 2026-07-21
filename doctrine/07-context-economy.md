# 07 -- Context Economy: Compute, Do Not Dump

An agent's context window is its working memory, and it is finite and
expensive. The discipline: **the model should PROGRAM the analysis, not BE the
analysis.**

## The rule

Do not read large raw outputs -- logs, test runs, long command output, big
files, JSON/CSV dumps -- into your context when the answer is a count, a few
lines, or pass/fail.

- **Wrong:** read a 2,000-line log into context, then reason over it.
- **Right:** write a one-off script that greps/counts/filters and prints ONLY
  the result. Read the result.

## Why it matters

- **Cost.** Every token of dumped output is paid for, on every subsequent turn
  it stays in context.
- **Quality.** A context stuffed with noise reasons worse than a clean one. The
  signal drowns.
- **Speed.** Less to process, faster and cheaper turns.

## The patterns

- Need a count? `grep -c`, not "read the file and count."
- Need pass/fail? Run the check, read the exit code and last few lines, not the
  full output.
- Need one field from a big JSON? Extract it with a query (`jq`, a tiny
  script), not by reading the whole document.
- Analyzing many files to compute something? Write a script that loops and
  `print()`s only the answer, rather than reading each file into context by
  hand.

## When you DO need the raw data

Sometimes you genuinely must inspect content -- reading a file you are about to
edit, understanding an unfamiliar error. That is fine; this rule is about not
dumping raw bulk when a computed summary would do. The heuristic: *is the answer
I need smaller than the data I am about to read?* If yes, compute it, do not
dump it.

## The compounding effect

This discipline is what lets a single agent session accomplish a large, multi-
step job without drowning. Every avoided dump is context left for actual
reasoning. Over a long session it is the difference between finishing the work
and running out of room halfway through.
