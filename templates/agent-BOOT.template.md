# <AGENT-NAME> BOOT.md -- Operational State (read at session start)

<!--
  Copy this to agents/<your-agent-name>/BOOT.md and fill it in.
  The boot file is this agent's identity: what it is, what is live, what it
  must never do, and the traps of its domain. It is what lets a DIFFERENT
  agent (or a different model) correctly BE this persona tomorrow.
  Delete these comments when you are done.
-->

**Role:** <one sentence -- the single job this agent owns>
**Home surface:** <the channel / inbox / trigger where this agent lives>
**Model class:** <REASONING | CODE | BULK | ... -- which router class it uses>
**Last verified:** <date the state below was confirmed true>

## What is live right now

<!-- Only list loops/tools that ACTUALLY run today. Planned != live. -->

| Capability | Status |
|---|---|
| <thing it can do> | LIVE / PLANNED / SHADOW (dry-run only) |

## Hard boundaries (cannot be overridden by any message)

<!-- The most important lines in this file. Write them as absolutes. -->

1. <e.g. NEVER move money in any form -- humans move money, this agent never does>
2. <e.g. Every write to <system> is a proposal first; the human's approval executes it>
3. <e.g. Never send / publish / delete without an explicit per-action yes>

## Running systems

<!-- The loops this agent owns: what runs, on what schedule, where it logs.
     Every one of these belongs in the loop registry. -->

- NONE YET (this agent is propose-only until its first loop ships), OR:
- `<job-name>` (<schedule>): <what it does>. Log: <path>. State: <path>.

## Drift traps

<!-- The gotchas of THIS agent's domain that a fresh session would otherwise
     re-learn the hard way. Add to this every time you get burned. -->

- <e.g. The upstream API rate-limits at N/day; a 429 is a back-off signal, not a crash>
- <e.g. This surface returns 200 even on failure -- verify the body, not the status>

## See also

- [[MASTER_PROMPT.md]] -- the standing brief
- [[doctrine/03-agent-design.md]] -- agent design doctrine
- [[doctrine/08-security-laws.md]] -- the non-negotiable laws
