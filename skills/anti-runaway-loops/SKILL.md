---
name: anti-runaway-loops
description: >-
  Design and implement four-layer runaway loop prevention (idempotency, atomic
  state, circuit breaker, invariant check). Use when building polling workflows,
  dispatch loops, or any work that reads state, modifies persistent resources, and
  repeats based on queue depth.
version: 1.0.0
author: ASA
trigger-phrases:
  - "prevent runaway loop"
  - "design safe polling"
  - "circuit breaker for workflows"
  - "idempotent LLM invocation"
  - "loop cost control"
---

## What This Skill Owns Exclusively

[See metadata.owns for the authoritative list]

# Anti-Runaway-Loop Doctrine

**Status:** CANONICAL (2026-04-23)
**Owner:** ASA / ORCHESTRATOR orchestration
**Scope:** All agentic workflows, dispatchers, pollers, and cron-driven loops that invoke LLMs or external paid APIs.

A runaway loop is any workflow that reprocesses the same unit of work repeatedly, often silently, costing money and polluting state until someone notices. The canonical failure pattern in this fleet has been:

1. Cron polls a ledger for units in state X
2. Finds a unit in state X
3. Invokes an agent (cost: dollars)
4. Fails to atomically transition the unit out of state X
5. Next cron tick, the same unit is still in state X
6. GOTO 2 -- forever, at dollars per tick

This skill documents the defenses the fleet uses to prevent, detect, and halt runaway loops.

---

## The Four-Layer Defense

Every workflow that spends money in a loop MUST implement all four layers. Skipping any one is a critical bug class.

### Layer 1: Idempotency Check (Pre-Invoke)

Before invoking the expensive operation, verify the unit of work still needs processing.

- Read the canonical state source (ledger, DB, file).
- Check: is this unit actually in the state I think it is?
- If NO, short-circuit, record "skipped idempotent", return success.
- If YES, proceed.

This defends against: stale scans, duplicate webhook deliveries, and the classic "mark-claimed-after-invoke" race.

Reference impl: `skills/vibe-orchestrator/scripts/check_idempotency.py`

### Layer 2: Atomic State Transition (Pre-Invoke Reservation)

Before invoking the expensive operation, atomically transition state to CLAIMED. Do not wait until after. If Invoke succeeds, it is already marked. If Invoke fails, a separate recovery flow re-opens it.

- Use file locking (fcntl.flock) plus atomic rename (os.replace) for file ledgers.
- Use transactional UPDATE ... WHERE state='X' for databases.
- Reject the claim if another worker won the race.

The pattern "invoke-then-mark" is ALWAYS a runaway loop hazard. Use "reserve-then-invoke-then-confirm".

Reference impl: `skills/vibe-orchestrator/scripts/common.py::update_ledger()`

### Layer 3: Circuit Breaker (Rate Anomaly Detection)

Before invoking the expensive operation, record the attempt and check the rate.

- Per-unit cap: same EPIC more than 3 times in 1 hour = TRIP.
- Global cap: total invocations more than 10x steady-state baseline in 1 hour = TRIP.
- 24h cap: same EPIC more than 10 times in 24 hours = TRIP.

When the breaker trips, the workflow:
1. Writes a TRIPPED flag file (existence = tripped).
2. Alerts Slack #dispatchers with the trip reason and offending unit.
3. Refuses to process further work until manually reset.

Reference impl: `skills/vibe-orchestrator/scripts/circuit_breaker.py`

### Layer 4: Invariant Checking (Post-Run Audit)

At the end of each dispatcher run, verify count-in equals count-out.

- At start of run: snapshot how many units were in the polled state.
- At end of run: count how many were processed, skipped (idempotent), or explicitly errored.
- If count_in != count_out, a unit was silently dropped. Log it and alert.

This catches Bug #47-class failures where multi-item batches are truncated mid-pipeline.

Reference impl: `skills/vibe-orchestrator/scripts/dispatch_invariant.py`

---

## Required Controls for Loop Workflows

Before merging any workflow that is triggered by cron, a schedule, a poller, OR a webhook that could fire multiple times for the same unit of work, verify this 12-point checklist:

1. [ ] Single source of truth for state identified (ledger file, DB table, etc.)
2. [ ] Idempotency key defined (e.g., EPIC ID, message ID, transaction hash)
3. [ ] Pre-invoke idempotency check reads state and short-circuits on terminal state
4. [ ] Atomic state transition happens BEFORE invoke (reserve-then-invoke pattern)
5. [ ] fcntl.flock or equivalent used for multi-writer safety
6. [ ] Circuit breaker records each invoke attempt with per-unit and global caps
7. [ ] TRIPPED flag check at workflow entry, refuse to proceed if tripped
8. [ ] Slack alert on trip with offending unit and counts
9. [ ] Invariant check (count-in vs count-out) at end of each run
10. [ ] Cost cap per run (e.g., max $5 per dispatcher run, enforced by circuit breaker)
11. [ ] Workflow auto-deactivates on repeated errors (n8n Error Workflow setting)
12. [ ] Manual kill switch documented (e.g., `circuit_breaker.py reset` or unpublish workflow)

---

## Anti-Patterns (Never Do These)

### Anti-Pattern 1: Invoke-Then-Mark

BAD:
```
invoke_expensive_agent()
mark_claimed()   # If this fails or monitor loses connection, unit stays DISPATCHED
                 # and gets picked up again next tick.
```

Fix: Mark CLAIMED first with atomic compare-and-set. If another worker already claimed it, skip. Then invoke. If invoke fails, a separate recovery flow re-opens.

### Anti-Pattern 2: Cosmetic State Writes

BAD:
```
ssh host 'echo "CLAIMED" > ledger'  # Not atomic, overwrites other entries.
```

Fix: Use locked atomic Python writes via `common.py::update_ledger()`. Every "Mark X" node must actually modify the canonical state source.

### Anti-Pattern 3: No Pre-Invoke Check

BAD:
```
dispatched_epics = [e for e in ledger if e.state == "DISPATCHED"]
for epic in dispatched_epics:
    invoke_agent(epic)  # No check that another worker already picked it up.
```

Fix: Each iteration calls `check_idempotency.py` which re-reads the ledger at the moment of invocation and short-circuits on CLAIMED/PROCESSED.

### Anti-Pattern 4: Hardcoded Fallbacks in LLM Prompts

BAD:
```
Build this feature: {{ $json.description || "make a simple React component" }}
```

If the upstream `description` is empty, the agent builds a generic component every tick, forever. See Bug #11.

Fix: Guard against missing input. Throw an error if required fields are empty. Never use `|| "default"` in LLM prompts.

### Anti-Pattern 5: No Cost Ceiling

If a workflow has no cost ceiling, a single bug can burn through hundreds of dollars before anyone notices. Always:
- Cap per-run cost (circuit breaker global rate limit)
- Cap per-unit cost (per-EPIC rate limit)
- Route high-spend alerts to Slack #dispatchers

---

## Detection Signals

A runaway loop manifests as one or more of these:

- Slack channel flooded with duplicate messages for the same unit (same EPIC-ID, same Backend Agent invocations, etc.)
- Dispatch ledger shows same EPIC moving between states repeatedly, or stuck with old timestamps
- n8n executions list shows hundreds of recent runs of the same workflow with identical input
- Unusually high API costs (OpenAI, Anthropic, aider runs) over a short window
- Branch list on GitHub shows dozens of branches named identically with sequential timestamps
- Worker processes repeatedly writing to the same state file

When any of these appears, IMMEDIATELY:
1. openclaw or n8n UI: deactivate the offending workflow (unpublish)
2. Check `state/circuit-breaker/breaker-state.json` and `events.jsonl`
3. Look at the dispatch-ledger: `cat autopilot-queue/.dispatch-ledger.json | jq .entries`
4. Investigate root cause before re-activating
5. Add a known-bug entry and update this skill if a new pattern emerged

---

## Manual Operations

### Check breaker status
```
python3 ~/.openclaw/workspace/skills/vibe-orchestrator/scripts/circuit_breaker.py check
```

### Reset breaker after investigation
```
python3 ~/.openclaw/workspace/skills/vibe-orchestrator/scripts/circuit_breaker.py reset
```

### Check a single EPIC's idempotency state
```
python3 ~/.openclaw/workspace/skills/vibe-orchestrator/scripts/check_idempotency.py \
  ~/.openclaw/workspace/autopilot-queue/.dispatch-ledger.json \
  EPIC-BG030-MARKETING-1
```

### Inspect recent dispatch events
```
tail -20 ~/.openclaw/workspace/logs/dispatch-metrics/events.jsonl | jq .
```

### View latest invariant check
```
ls -1t ~/.openclaw/workspace/state/dispatch-runs/ | head -2 | \
  xargs -I {} cat ~/.openclaw/workspace/state/dispatch-runs/{}
```

---

## Related

- `skills/workflow-debugging/references/known-bugs.md` -- canonical bug catalog (many are loop-related)
- `skills/workflow-debugging/references/known-drifts.md` -- false conclusions
- `skills/n8n/SKILL.md` -- n8n workflow doctrine
- `AGENTS.md` "N8N WORK DOCTRINE" -- upstream governance rules
- `n8n-workflows/ORCHESTRATOR_DISPATCH_MONITOR_ANTI_LOOP_DESIGN.md` -- applied implementation design
- `reports/bug-catalog-emergency-incident-2026-04-22.md` -- Bug #11 runaway loop post-mortem

---

Ero ile, agbara ile -- the wisdom of the house is the strength of the house.

## Known Gotchas

See references and operational notes for known limitations.

---

## See Also (Cross-References)

**Loop safety doctrine and governance:**
- [[AGENTS.md#ANTI-RUNAWAY-LOOP DOCTRINE (CANONICAL -- 2026-04-23)]] -- canonical loop safety rules
- [[skills/workflow-debugging/SKILL.md]] -- debugging loops
