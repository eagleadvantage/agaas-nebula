---
name: friction-pattern-monitor
description: >-
  Scan workspace memory logs for recurring friction patterns (timeouts, hangs,
  stuck states, errors, retries) and produce a triage report grouped by likely
  skill/context. Use weekly, before a WATCHER observe cycle, or whenever
  friction mentions accumulate across sessions.
version: 1.0.0
author: WATCHER (proposal KAN-1783425670330-4214, owner-approved)
trigger-phrases:
  - "scan for friction patterns"
  - "recurring timeouts in memory logs"
  - "friction triage report"
  - "what keeps hanging or getting stuck"
---

# friction-pattern-monitor

## Purpose

Scan workspace memory logs for friction patterns (timeouts, hangs, stuck states, errors, retries) and produce a triage report grouped by likely skill/context. Prevents recurring timeout/hang clusters from silently accumulating across sessions.

## Usage

```bash
python3 bin/scan_friction.py \
    --memory-dir ~/.openclaw/workspace/memory \
    --registry ~/.openclaw/workspace/config/skillkit-registry.json \
    --days 7 \
    --out ~/.openclaw/workspace/reports/friction-report-YYYY-MM-DD.md \
    --fail-threshold 0
```

## Exit Codes

- `0`: Report written successfully (threshold not exceeded)
- `1`: Total friction count exceeded --fail-threshold
- `2`: Memory directory not found

## References

- [[AGENTS.md]] -- workspace governance
- [[skills/watcher/SKILL.md]] -- WATCHER observation loop