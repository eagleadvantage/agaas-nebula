---
name: platform-survival-doctrine
description: >-
  Keep automated accounts alive on external platforms: warm-up ramps, link
  throttles, dual brakes, token health, and enforcement-cascade awareness. Use
  when launching any automated posting/outreach on a platform we don't control,
  or after any platform enforcement event.
version: 1.0.0
author: ASA (principal-engineer handoff, 2026-07-06)
trigger-phrases:
  - "launch posting on a new platform"
  - "account restricted/banned/checkpointed"
  - "warm up a new account"
  - "platform rate limits"
---

## What This Skill Owns Exclusively

- external-platform-survival-rules
- automated-account-lifecycle

# Platform Survival Doctrine

**Founding incident (2026-07-04):** Meta banned a day-old Threads profile ~24h
after go-live -- every post clean, on-brand, gate-approved. The signature was
behavioral: brand-new zero-follower account + max cadence + a business link in
every post. Final, data deleted, no appeal.

## Laws

1. **Young accounts are enforcement tinder regardless of content quality.**
   Warm up BY CONFIG, not calendar: start 1-2 posts/day, <=50% carrying links,
   ramp over 45-90 days via date arithmetic in the policy gate
   (`ramp_stage()` -- no cron, no human, inert past the final stage).
2. **Enforcement cascades across linked account families.** One platform's ban
   risks its Accounts-Center siblings (the Threads ban plausibly triggered the
   FB identity checkpoint that killed downstream tokens). Weigh new-platform
   entry against the family, not the account.
3. **Two independent brakes, different substrates:** a human kill switch in
   VERSIONED config (survives sync; deliberate) and an automated circuit
   breaker in a RUNTIME file (a sync can't un-pause it; tripped by anomaly
   monitors: volume runaway, API-failure spike, complaint spike). Neither
   auto-releases.
4. **Tokens are casualties of account events, not just calendars.** Monitor
   health actively: debug_token type+expiry probes WITH a garbage-token control
   (a probe that can't fail can't inform). Account-level checkpoints invalidate
   downstream tokens without notice.
5. **Retry tiers respect the block's nature:** regenerable content blocks ->
   fresh drafts (bounded); transient API errors -> one delayed retry;
   kill-switch/breaker/cap blocks -> NEVER retried; escalations -> a human
   channel, never auto-resolved.
6. **Every refusal/failure is visible in the digest** ("Failed (API): N" +
   reasons). Slots that die silently get diagnosed weeks late.
7. **Prefer aggressive cadence only where the business relationship is
   established** (a Page/profile with history). New surface = new warm-up, no
   exceptions, owner sign-off on re-entry after any ban.
