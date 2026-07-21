---
name: loop-engineering-sensors
description: >-
  Design autonomous loops that can actually heal: every failure mode needs a
  sensor, every sensor needs a response ladder, every alert needs dedupe. Use
  when building monitors, watchdogs, auto-heal paths, or diagnosing why an
  autonomous system silently rotted.
version: 1.0.0
author: ASA (principal-engineer handoff, 2026-07-06)
trigger-phrases:
  - "build a monitor/watchdog for this"
  - "why did this fail silently"
  - "auto-heal this failure"
  - "alert policy"
---

## What This Skill Owns Exclusively

- sensor-design-doctrine
- auto-heal-response-ladders
- alert-dedupe-policy

# Loop Engineering: Sensors First

**Loops can only fix what has a sensor.** The fleet's hardest incidents were all
sensorless: a month of $0 spend, a backup mirror rotting behind `2>/dev/null`,
an approval leg that never once fired. The loop was fine; it was blind.

## Sensor design rules

1. **No discarded stderr.** `2>/dev/null` in automation is a future outage with
   a timestamp you don't know yet. Route stderr to the run log; downgrade noise
   at the PARSER, not the pipe.
2. **Validate results, not exit codes.** cp exits nonzero on special files after
   a good copy, and "succeeds" while splatting contents through a trailing
   slash. Check the destination: exists, non-empty, parses.
3. **Every metric that matters gets a watchdog that knows what zero means.**
   "Billable tokens recorded AND month spend $0" is drift, not thrift. Pair
   every gauge with the contradiction that proves it broken.
4. **Watch the watcher.** A reviewer that 202s and persists no execution looks
   healthy from the webhook side. Sensors must read the durable artifact
   (ledger row, execution record, file), not the acknowledgment.
5. **End-to-end beats stage-local.** Eight port-fixed workflows and a restored
   cron all "worked"; only a real EPIC pushed through the pipe found the
   branch-blind ledger expression. Ship one real item through any loop you
   claim is fixed.

## The response ladder (never a retry storm, never silence)

- **First sighting -> auto-heal**: run the documented fix (pricing-sync, patch
  reapply, kickstart), record `fixed_at` in state, post ONE line saying what ran.
- **Drift survives a fix (next tick) -> escalate**: file a fingerprinted issue
  to the owning persona + one alert. The fix needs a fresh observation to prove
  itself -- same-tick escalation is noise.
- **Never-retry class**: kill switches, circuit breakers, caps. A brake that
  auto-releases is not a brake.

## Alert policy (the #dispatch quieting rules)

Streaks gate transients (post 2nd-3rd consecutive sighting, urgent = 1st);
signatures dedupe (same condition != new message; count changes don't reset);
repost window ~12h reminds once. A quiet channel where every message is
actionable beats a loud one nobody reads.
