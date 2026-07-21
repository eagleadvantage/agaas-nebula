---
name: agent-intelligence-scaffolds
description: >-
  **Version:** 1.0.0 **Maintainer:** WATCHER **Last updated:** 2026-05-06
version: 1.0.0
author: ASA
trigger-phrases:
  - "agent intelligence scaffolds"
---

# Agent Intelligence Scaffolds

**Version:** 1.0.0
**Maintainer:** WATCHER
**Last updated:** 2026-05-06

## What this skill is

Three mechanical tools that move reasoning constraints from agent prompts (which agents can ignore) into the Python runtime (which they cannot). Together they implement the core pattern that makes Manus-class agents reliable: **think before acting, verify before keeping, stop before spiralling**.

These tools are not optional guidelines. They are enforced at the tool-call level.

---

## Tool 1: `think_before_act` -- Mandatory Pre-computation Scratchpad

**Location:** `~/.openclaw/workspace/tools/think_before_act.py`

### What it does

Forces the agent to articulate a structured hypothesis BEFORE executing any shell command, file write, or external API call. If the reasoning is shallow, vague, or missing a rollback plan, the tool returns exit code 1 and the agent is blocked.

### When to use it

**MUST call before:**
- Any `shell_exec` that modifies files, processes, or external state
- Any `file_write` or `file_edit` on production code
- Any API call that has side effects (POST, PUT, DELETE)
- Any action with `risk: medium` or higher

**NOT required for:**
- Read-only actions (`cat`, `ls`, `grep`, `curl GET`)
- Actions already approved by a prior `think_before_act` call in the same reasoning chain

### Usage

```bash
python3 ~/.openclaw/workspace/tools/think_before_act.py \
  --goal "Fix the failing auth test" \
  --action "Edit src/auth.py line 42 to return empty dict instead of None" \
  --hypothesis "The test fails because get_user() returns None when user is not found, but the caller at line 87 does response.get('id') which throws AttributeError on None. Returning {} instead of None will fix the AttributeError." \
  --risk medium \
  --agent "ASA" \
  --task-id "EPIC-042"
```

### Risk levels and requirements

| Risk | Min hypothesis words | Rollback required | Evidence required | Example |
|------|---------------------|-------------------|-------------------|---------|
| `low` | 5 | No | No | Read-only, reversible |
| `medium` | 10 | No | No | Config change, test run |
| `high` | 15 | **Yes** | No | Code edit, DB migration |
| `critical` | 20 | **Yes** | **Yes** | Delete, drop, rm -rf |

### What gets blocked

- Hypotheses containing: "maybe", "probably", "i think", "might work", "let's try", "just try"
- Hypotheses that restate the goal (circular reasoning)
- High/critical actions without a rollback plan
- Critical actions without prior evidence of verification

### Scratchpad output

Every call (approved or blocked) is written to:
`~/.openclaw/workspace/state/scratchpad/YYYY-MM-DD.jsonl`

This creates a full audit trail of agent reasoning for post-session review.

---

## Tool 2: `autoresearch_harness` -- Mechanical Modify/Verify/Keep/Discard Loop

**Location:** `~/.openclaw/workspace/tools/autoresearch_harness.py`

### What it does

Implements the Karpathy autoresearch pattern as a real Python harness. The agent writes a proposed change; the harness runs the verify command, extracts a numeric metric, and keeps or reverts via git automatically. The agent cannot skip the verify step. The harness cannot be talked out of reverting a failing experiment.

### When to use it

Use when the goal is **iterative improvement of a measurable metric**:
- Reducing test runtime
- Improving accuracy/F1/precision
- Reducing error count to zero
- Optimising API response time
- Reducing token usage in a prompt

Do NOT use for one-shot fixes, creative tasks, or tasks without a measurable metric.

### Usage

```bash
python3 ~/.openclaw/workspace/tools/autoresearch_harness.py \
  --goal "Reduce test suite runtime below 30 seconds" \
  --verify "python3 -m pytest --tb=no -q 2>&1 | tail -1" \
  --metric-pattern "([0-9.]+) seconds" \
  --direction minimize \
  --iterations 20 \
  --target-file src/utils.py \
  --target-threshold 30.0 \
  --agent ASA \
  --task-id EPIC-055
```

### How the loop works

```
1. Record baseline metric
2. Wait for agent to modify --target-file (watches file mtime)
3. Run --verify command (max 5 min timeout)
4. Extract metric using --metric-pattern regex
5. Compare to best metric:
   - BETTER → KEEP (drop pre-change stash)
   - WORSE  → DISCARD (git revert to pre-change stash)
6. Log to results.tsv
7. Repeat until: target reached | max iterations | plateau | circuit breaker
```

### Stopping conditions

| Condition | What happens |
|-----------|-------------|
| `--target-threshold` reached | Stops early, posts success to Slack |
| `--plateau-patience` iterations without improvement | Posts plateau warning to Slack, stops |
| 3 consecutive metric extraction failures | Circuit breaker trips, escalates to #mechanic |
| `--iterations` exhausted | Posts summary to Slack, stops |

### Results output

Every run creates a directory at:
`~/.openclaw/workspace/state/autoresearch/{YYYYMMDD-HHMMSS}/`

Containing:
- `results.tsv` -- per-iteration metric, decision, verify output tail
- `state.json` -- run metadata, best metric, counts
- `harness.log` -- full timestamped log

---

## Tool 3: `autopilot_circuit_breaker` -- Mechanical Failure Counter with Auto-Escalation

**Location:** `~/.openclaw/workspace/tools/autopilot_circuit_breaker.py`

### What it does

Enforces the "3 failures = escalate" rule mechanically. If an agent fails the same task 3 times within a 2-hour window, the circuit trips, the task is blocked, and a structured escalation is posted to both `#mechanic` and `#autopilot`. The agent cannot unblock the task -- only a human with `--force` can reset it.

### When to use it

**AUTOPILOT and ORCHESTRATOR MUST call this tool** at the start of every task execution (check) and after every failure (record-failure) or success (record-success).

### Usage

```bash
# At the start of every task -- check if already tripped
python3 ~/.openclaw/workspace/tools/autopilot_circuit_breaker.py \
  --task-id EPIC-042 --action check
# Exit 0 = proceed, Exit 1 = blocked

# After a failure
python3 ~/.openclaw/workspace/tools/autopilot_circuit_breaker.py \
  --task-id EPIC-042 --agent ASA --action record-failure \
  --error "TypeError: NoneType has no attribute get" \
  --context "Parsing n8n webhook response in dispatch_handler.py line 87"

# After a success (resets failure counter)
python3 ~/.openclaw/workspace/tools/autopilot_circuit_breaker.py \
  --task-id EPIC-042 --agent ASA --action record-success

# Human reset after fixing root cause
python3 ~/.openclaw/workspace/tools/autopilot_circuit_breaker.py \
  --task-id EPIC-042 --action reset --force

# See all currently blocked tasks
python3 ~/.openclaw/workspace/tools/autopilot_circuit_breaker.py --action list-tripped
```

### State files

| File | Purpose |
|------|---------|
| `state/autopilot/circuit_breaker/{TASK_ID}.counter.json` | Failure timestamps and trip state |
| `state/autopilot/circuit_breaker/TRIPPED_{TASK_ID}.txt` | Human-readable escalation record |

### Escalation message format (posted to #mechanic and #autopilot)

```
🚨 AUTOPILOT CIRCUIT BREAKER TRIPPED 🚨
Task: EPIC-042 | Agent: ASA
3 failures in 2h window

Failure summary:
1. [14:22:01] TypeError: NoneType has no attribute get
2. [14:35:17] TypeError: NoneType has no attribute get
3. [14:48:44] TypeError: NoneType has no attribute get

Task is now BLOCKED. Human review required.
To unblock: autopilot_circuit_breaker --task-id EPIC-042 --action reset --force
```

---

## How the three tools work together

The intended integration pattern for AUTOPILOT/ORCHESTRATOR task execution:

```
TASK START
  └─► autopilot_circuit_breaker --action check
        ├─► TRIPPED → STOP, do not attempt task
        └─► OK → proceed

BEFORE EACH ACTION
  └─► think_before_act --goal ... --action ... --hypothesis ... --risk ...
        ├─► BLOCKED → fix reasoning, try again (do NOT proceed)
        └─► APPROVED → execute action

AFTER EACH FAILURE
  └─► autopilot_circuit_breaker --action record-failure --error "..." --context "..."
        ├─► TRIPPED (3rd failure) → STOP, escalate to #mechanic
        └─► OK (1st or 2nd failure) → revise hypothesis, try again

AFTER SUCCESS
  └─► autopilot_circuit_breaker --action record-success

FOR ITERATIVE IMPROVEMENT TASKS
  └─► autoresearch_harness --goal ... --verify ... --metric-pattern ... --direction ...
        (handles its own keep/discard/plateau/escalation internally)
```

---

## Integration with existing workspace tools

| Existing tool | Relationship |
|---------------|-------------|
| `recovery_controller.py` | Circuit breaker feeds into recovery controller for Slack modal UI |
| `git_shadow.py` | Autoresearch harness uses git stash (not shadow) for speed; shadow is for EPIC-level rollback |
| `context_pressure_monitor.py` | Runs independently; circuit breaker does not interact with it |
| `autopilot-state.json` | Circuit breaker writes to `state/autopilot/circuit_breaker/` (separate from autopilot-state.json) |
| AUTOPILOT SKILL.md | Circuit breaker is the mechanical enforcement of AUTOPILOT's "drift detection" rule |

---

## MECE boundaries

| Use this | When |
|----------|------|
| `think_before_act` | Pre-action reasoning gate for any single action |
| `autoresearch_harness` | Multi-iteration optimisation of a measurable metric |
| `autopilot_circuit_breaker` | Task-level failure counting and escalation |
| `recovery_controller.py` | Post-trip recovery workflow and Slack modal UI |
| AUTOPILOT SKILL.md | Overall autonomous loop protocol and caps |

---

## Known limitations

1. **`autoresearch_harness` requires git** -- the workspace must be a git repo for stash-based rollback to work. The harness checks this at startup.
2. **`think_before_act` can be bypassed** -- an agent that ignores the tool can still proceed. The enforcement depends on the agent's system prompt requiring it. Future work: wrap shell_exec in a proxy that calls think_before_act automatically.
3. **Slack token must be in `~/.zshrc` or `openclaw.json`** -- the circuit breaker reads it at runtime. If neither is present, escalations are logged locally but not posted to Slack.
4. **`autoresearch_harness` file-watch mode** -- watches a single file's mtime. For multi-file changes, use interactive mode (remove `--target-file`) and press Enter when ready.
