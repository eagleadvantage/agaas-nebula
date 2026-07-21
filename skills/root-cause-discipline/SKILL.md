---
name: root-cause-discipline
description: >-
  Diagnose failures to their root -- assume stacked causes, verify at the source,
  and never ship a fix for the symptom you happened to see first. Use when
  debugging any production failure, silent metric, or "it broke again."
version: 1.0.0
author: ASA (principal-engineer handoff, 2026-07-06)
trigger-phrases:
  - "root cause this failure"
  - "why did this break again"
  - "the metric reads zero"
  - "it was fixed before and regressed"
---

## What This Skill Owns Exclusively

- failure-diagnosis-method
- stacked-cause-doctrine

# Root-Cause Discipline

## Core laws (each paid for in a real incident)

1. **Causes stack.** The Month-Spend-$0 incident had THREE independent breaks
   (undeployable canonical patch + stale live shim + emptied price table); fixing
   any one alone would have left $0 on the dashboard and "fixed" on the ticket.
   After finding a cause, ask: "if I repair only this, does the symptom fully
   resolve?" Prove it, don't assume it.
2. **"It regressed" usually means the fix never had a survival mechanism.** Ask
   what re-applies the fix after updates/restarts/reboots (see
   self-healing-vendor-patches). A fix without a reapply path is a time bomb
   with a changelog.
3. **Verify at the source, not the reporter.** Footers lie (Drift-19), exit
   codes lie (cp on special files), dashboards lie ($0 = "no data" wore the same
   face as "no spend"). Ground truth lives in session stores, usageJson, ledgers,
   destination directories -- go there.
4. **Distinguish the wound from the weapon.** launchd said "backup failing 40x";
   the weapon was a 30-second default TimeOut, not the backup logic. The visible
   error is where damage SURFACED, rarely where it happened.
5. **A "random" failure at a suspicious time is collateral.** Runs that died
   during tonight's gateway restart are not stalled work -- check what YOU (or
   automation) changed at that timestamp before diagnosing the victim.
6. **Reproduce the exact command before theorizing.** Run the failing SSH/cp/API
   call by hand with stderr visible. Five minutes of reproduction beats an hour
   of reading code that was never the problem.

## The write-up (or the diagnosis didn't happen)

Every root-cause lands in three places: the fix's commit message (the full causal
chain, in prose), the issue comment (what was found, what remains), and -- if it
changes how the system should behave -- the relevant doctrine file. "Fixed"
without the chain written down is how the same incident gets diagnosed twice.
