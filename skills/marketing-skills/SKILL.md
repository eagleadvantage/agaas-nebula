---
name: marketing-skills
description: >-
  coordinator's canonical marketing hub. Use for ANY marketing/growth task — content
  strategy, SEO (audit, programmatic, AI search), copywriting, landing-page CRO,
  ads/ad-creative, social, video, email/SMS, PR, lead magnets, offers, pricing,
  positioning, customer research, competitor analysis, launches, referrals, revops,
  analytics. Also use when the user says "market this", "grow", "get more leads",
  "write a post/ad/email", "rank in search", "build a campaign", or names a channel.
  Routes the task to the right domain playbook and enforces brand compliance.
trigger-phrases:
  - "marketing"
  - "market this"
  - "grow my business"
  - "get more leads"
  - "write a post"
  - "write an ad"
  - "marketing campaign"
  - "content strategy"
  - "rank in search"
---

# Marketing Skills (coordinator's hub)

**This skill is the canonical home for:** routing any marketing/growth task to the
right domain playbook, the vendored Corey Haines marketing knowledge base (45 domains),
and **brand-grounded, tooling-enforced** marketing execution.

**Primary users:** coordinator (cmo); OJU ASA for Acme Co content execution.

## MECE boundaries (read before doing anything)

- **This hub owns:** capability *selection/routing*, the 45-domain knowledge base, and
  brand-compliance enforcement. It does **not** re-implement a domain.
- **Routes to standalone deep skills** (their canonical homes — do not duplicate here):
  `copywriting`, `seo-audit`, `page-cro`, `cold-email`, `sales-enablement`.
- **Brand voice/positioning lives in** `.agents/company-operating-context.md` (the hub-spoke
  context). This skill does not restate it — it reads and enforces it.
- **Per-entity ownership:** Acme Co content is executed by **OJU ASA**
  (applying SER Section 1); coordinator is the cmo strategy layer. a company → coordinator.
  See the routing map in `.agents/company-operating-context.md`.

## How to run a marketing task (tooling-grounded, not vibes)

1. **Read the brand hub first:** `.agents/company-operating-context.md` (voice, positioning,
   anti-positioning, KPIs, constraints). All output is grounded in it.
2. **Route the task to a domain** — do not guess:
   ```
   python3 skills/marketing-skills/bin/route_marketing_task.py "<the task>" [--json]
   ```
   It scores the task against all 45 domains and returns the best match + the exact
   `SKILL.md` to load (a standalone skill, or a vendored reference playbook). Load that
   one playbook (progressive disclosure — never load all 45).
3. **Execute** the matched playbook, grounded in the brand hub.
4. **Gate the output before it ships** — every drafted post/ad/email/page copy MUST pass:
   ```
   echo "<draft>" | python3 skills/marketing-skills/bin/brand_compliance_check.py -
   ```
   Exit 1 = **blocked** (anti-positioning like "storm chaser/cash deal/free roof", or a
   non-compliant contracting claim like "never leaks"/"guaranteed insurance approval"). Revise
   and re-run until it passes. This same checker is the brand layer of the social-policy-gate.

## What's in the knowledge base

- **`references/INDEX.md`** — the MECE map of all 45 marketing domains and when to use each.
- **`references/coreyhaines-marketingskills-skills/<domain>/SKILL.md`** — the full playbook
  per domain (content-strategy, programmatic-seo, ai-seo, ads, video, public-relations,
  lead-magnets, offers, pricing, positioning, customer-research, competitors, analytics,
  revops, launch, referrals, community-marketing, marketing-psychology, social, sms, etc.).
- Vendored from **github.com/coreyhaines31/marketingskills** (MIT — see `references/coreyhaines-LICENSE`).

## Adding a domain as a standalone skill

If a reference domain is used heavily, promote it to a standalone skill via the
`skill-creator` skill (then add it to the router's `STANDALONE` set so the hub routes to
it instead of the reference). Keep MECE: one canonical home per domain.
