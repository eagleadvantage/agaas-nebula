---
name: ci-quality-gates
description: >-
  Design CI gates that are honest: required vs informational jobs, placeholder
  env for build-time constructors, result validation, and never a gate that is
  always-red or always-green. Use when adding CI to a repo or debugging a gate.
version: 1.0.0
author: ASA (principal-engineer handoff, 2026-07-06)
trigger-phrases:
  - "add CI to this repo"
  - "the build fails only in CI"
  - "should this check be required"
---

## What This Skill Owns Exclusively

- ci-gate-design-rules

# CI Quality Gates

**A gate exists to produce a trustworthy signal.** Always-red gets ignored;
always-green protects nothing; both are worse than no gate because they LOOK
like safety.

## Design rules

1. **Required = deterministic.** Only jobs that need no secrets and no external
   state may be required checks. eagle-advantage-v1's pytest needs live pipeline
   creds -> it runs as `continue-on-error` INFORMATIONAL; the required `lint`
   job (ruff E9/F63/F7/F82 + compileall) is an honest floor that caught three
   real latent crashes on its first run.
2. **Placeholder env beats secrets-in-CI.** Next.js prerender constructs API
   clients at build time; give the build syntactically-valid dummies
   (`https://ci-placeholder.supabase.co`) -- placeholders are not credentials,
   and runtime values belong to the deploy platform (Vercel), not to CI.
3. **Match the repo's real commands**: read package.json scripts / pytest.ini;
   set `working-directory` for nested apps (`bolt-project/`); pin node/python
   versions the app actually needs.
4. **First run = discovery run.** Expect it red: it's auditing history, not
   your workflow. Fix the floor via PRs (never weaken the gate to green it) --
   unescaped-JSX and undefined-name findings were real defects, not CI noise.
5. **Concurrency-cancel superseded runs** (`group: ci-${{ github.ref }}`) --
   agents push fast; stale runs waste minutes and confuse status checks.
6. **Branch protection enforces at merge** what the reviewer might mis-read
   mid-flight (a "No CI configured" parse while checks were pending still
   couldn't merge a red PR -- defense in depth).
