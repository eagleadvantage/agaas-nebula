---
name: context-economy
description: >-
  Compute, don't dump. The workspace-native "think in code" discipline for keeping
  large tool/command/file output OUT of the context window, backed by a real tool
  (tools/ctx/digest.py) that measures the savings. Not prose -- enforced tooling.
version: 1.0.0
author: ASA
trigger-phrases:
  - "this output is huge"
  - "digest a large command output"
  - "keep raw data out of context"
  - "compute don't dump"
  - "summarize a big file or log"
---

# context-economy -- Compute, Don't Dump

## What This Skill Owns Exclusively

- workspace-context-efficiency (the "think in code" discipline + the tool that enforces it)

## The paradigm

Every raw tool output an agent reads costs context: a 56 KB browser snapshot, a
45 KB access log, a 500-row CSV, `git log -200`. Read enough of them and the
window fills, the session compacts, and the agent forgets what it was doing.

The fix is Karpathy's "think in code": **the LLM should program the analysis, not
be the analysis.** Instead of reading 50 files to count something, write a script
that counts and prints only the number. Instead of dumping a build log, compute
the error count. One computed result replaces ten raw dumps.

This is the workspace-native version of the idea (evaluated Context Mode, which is
built for interactive Claude Code hooks that do not fire in the OpenClaw runtime;
this has zero dependency on it -- see [[babysitting-elimination]] era notes).

## The tool that backs it (not just prose)

`tools/ctx/digest.py` -- run large output through it; it returns a compact digest
(head/tail preservation, line/byte counts, error/warn/fail tallies, grep hits) and
writes the FULL raw output to a temp file you can drill into on demand. It records
every run so savings are auditable.

```bash
# digest a large command instead of running it raw into context
python3 tools/ctx/digest.py -- git log --oneline -200
python3 tools/ctx/digest.py -- npm test
python3 tools/ctx/digest.py -- <workflow-export-or-log-producing-command>

# search a big output instead of dumping it
python3 tools/ctx/digest.py --grep "FAILED" -- pytest -q

# digest a large file
python3 tools/ctx/digest.py --file some-large-report.md

# see how much context the fleet has kept out of the window
python3 tools/ctx/digest.py --report
```

## When to use it

- Any command whose output you expect to exceed ~2 KB and whose *answer* is a
  count, a few lines, or a pass/fail -- logs, test output, build output, `git log`,
  large JSON/CSV, workflow exports, access logs.
- Before reading a large file whole when you only need part of it (use `--grep`
  or `--file` with head/tail).
- Prefer writing a one-off script that `print()`s only the result over reading many
  files -- that is the same idea without this tool.

## When NOT to use it

- Small outputs (< ~2 KB): just read them; the digest overhead is not worth it.
- When you genuinely need the exact full content (e.g. applying a patch) -- read
  the raw file the digest points to.

## Guardrails

- The raw output is always preserved (path printed as `full output:`) -- nothing is
  lost; you compute on the digest and fetch raw only if you must.
- Do not paste a full raw dump into a PR, issue, or Slack post -- digest first.
- `--report` reads a local ledger only; no data leaves the machine.
