---
name: self-healing-vendor-patches
description: >-
  Patch third-party/vendored packages so updates can't silently revert your fix:
  canonical copies, idempotent reapply at service start, version pins, loud
  alerts on unported versions. Use whenever modifying node_modules, npx caches,
  or any vendor-shipped file.
version: 1.0.0
author: ASA (principal-engineer handoff, 2026-07-06)
trigger-phrases:
  - "patch this vendored package"
  - "the npx update reverted our fix"
  - "make this patch survive updates"
---

## What This Skill Owns Exclusively

- vendor-patch-survival-pattern
- PATCHES.md-registry-discipline

# Self-Healing Vendor Patches

**Founding incident:** the Paperclip adapter ships from an npx cache wiped on
every update. Our cost-accounting shim silently reverted; spend read $0 for a
month. Worse: the canonical patch file itself had gone stale (still protocol v3)
so it COULDN'T be redeployed -- a registry entry saying "reapply manually" is
not a mechanism.

## The pattern (all five parts, or it will regress)

1. **Canonical copy in the repo** (`patches/<file>.js`) -- the full patched
   file, kept deployable against the pinned vendor version. Update it FIRST,
   deploy second; never let live drift ahead of canonical.
2. **Registry**: `PATCHES.md` -- file path(s), purpose, canonical location, and
   HOW reapplication happens (name the script, not "manually").
3. **Idempotent heal script**: finds every cached copy; deploys canonical where
   the version matches the pin (`cmp` first -- no-op when identical); applies
   surgical fixes; `node --check`/syntax-validates; auto-reverts from backup on
   failure.
4. **Reapply at the moment of risk**: the service's launchd wrapper runs the
   heal before exec'ing the server -- updates, crashes, and reboots all pass
   through start. No scheduled babysitter needed.
5. **Version pin + loud mismatch alert**: a NEW vendor version alerts once
   ("shim needs porting: update canonical + bump pin") and deploys NOTHING.
   Silently deploying a stale patch onto a new version is worse than no patch.

## Plus a sensor

The heal makes reversion self-correcting; the watchdog (see
loop-engineering-sensors) makes the *outcome* observable -- e.g. the spend
monitor detects "shim marker missing" and "tokens but $0" independently of the
heal path. Mechanism + sensor, always both.
