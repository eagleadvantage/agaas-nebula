---
name: security-testing-framework
description: >-
  Framework for autonomous security testing with Shannon pentester. Use when
  testing code for vulnerab
version: 1.0.0
author: ASA
trigger-phrases:
  - "run autonomous security tests for SQL injection, XSS, SSRF"
  - "pentest code for vulnerabilities on isolated branches"
  - "use Shannon AI pentester for proof-of-concept exploits"
  - "security testing with active exploitation (Shannon)"
  - "find and validate security vulnerabilities before deployment"
---

## What This Skill Owns Exclusively

- security-testing
- vulnerability-validation
# Security Testing Framework

This framework governs autonomous security testing using Shannon, an AI pentester that executes real exploits to prove vulnerabilities. It ensures security testing happens safely, with proper approval gates, isolation guarantees, and documented findings.

## Core Doctrine

**Pentest-Branch-Only Rule (Canonical):** Security testing with active exploitation (like Shannon) runs ONLY on isolated pentest branches, never on main, production, or staging without explicit the owner approval.

**Why:** Shannon executes real exploits (SQL payloads, XSS injections, SSRF requests). Changes are permanent. Testing on production means corrupting live data.

**Approval Gate:** Every Shannon run requires the owner Slack confirmation before execution. Cost: $50 USD. Time: 1-1.5 hours per run.

## What Shannon Tests vs. Doesn't Test

### Shannon COVERS (Proof-of-Concept Exploits)

- **Injection:** SQL, command injection, LDAP, XML
- **XSS:** Cross-Site Scripting (reflected, stored)
- **SSRF:** Server-Side Request Forgery
- **Auth/AuthZ:** Authentication bypass, privilege escalation

### Shannon DOES NOT COVER

- Third-party library CVEs (use Snyk)
- Insecure configurations (use Trivy)
- Exhaustive static analysis
- Business logic flaws (manual testing required)
- Performance/DoS attacks

**Why the split:** Shannon is live exploitation (mutative, expensive). Third-party scanning is passive (fast, cheap). Complement Shannon with `skills/security/SKILL.md` passive testing.

## Gotchas (Non-Obvious Failures)

1. **Source code must be in `shannon/repos/<app>/`** -- If code is not in the expected directory structure, configuration fails silently. No error, no report. Always verify directory layout before running.

2. **Pentest branch must already exist in the repo** -- Shannon analyzes the branch it's given. If the branch doesn't exist, the git clone fails. Create the branch and push code before invoking Shannon.

3. **Test environment cannot share production databases** -- Shannon executes real exploits with real data mutation. If the test environment uses the production database, data is corrupted permanently. Always deploy test environment with test data only.

4. **API key must have available spend capacity** -- Standard Claude Pro does not work for extended inference. Only API keys with actual credit capacity (not free tier) can run Shannon. Verify spend capacity before approval.

5. **Takes 1-1.5 hours; not a background task** -- Shannon runs deep inference loops. Planning 10 minutes of "quick testing" becomes a 1.5-hour commitment with context held. Validate the run is worth the time before starting.

6. **Findings without context are noise** -- Shannon reports proof-of-concept exploits, but without understanding what the code does, severity is unclear. Always have a brief written test objective before running (e.g., "Validate SQL injection fix in user search").

7. **Test environment drift breaks reproducibility** -- If the test environment is modified between runs, the same code may pass one run and fail the next. Freeze the test environment snapshot before running Shannon.

## Workflow

### Step 1: Write Test Objective

Before approval request, define what you're testing:

```
Test objective: Validate SQL injection fix in user search endpoint
Expected vectors: SQL injection, parameter tampering
Expected finding: If vulnerable, attacker can access user private data
Risk level: HIGH (user data exposure)
```

**Why:** Gives context for severity assessment. "Vulnerability found" means nothing without understanding impact.

### Step 2: Validate Preconditions

Checklist before Slack approval request:

```
[ ] Pentest branch created and pushed to repo
[ ] Source code in shannon/repos/<app>/ with full structure
[ ] Test environment deployed (isolated, not production)
[ ] Test environment uses test data (verified manually)
[ ] API key has spend capacity (confirmed)
[ ] Test objective documented (brief, written down)
```

Do not request approval if any item fails.

### Step 3: Request Approval

Post to Slack with:
- Test objective (what, why, risk level)
- Estimated time (1-1.5 hours)
- Cost estimate ($50)
- Any blockers or concerns

Example message:

```
Security Testing Request:

Objective: Validate SQL injection fix in user search
Risk: HIGH (user data exposure if vulnerable)
Vectors: SQL injection, parameter tampering
Time: ~1.5 hours
Cost: ~$50

Preconditions validated:
✓ Pentest branch created
✓ Test env deployed & isolated
✓ Test data verified
✓ API key has capacity

Ready to proceed? (React with ✅ to approve)
```

Wait for the owner emoji approval before continuing.

### Step 4: Execute

```bash
cd ~/.openclaw/workspace/references/shannon

# Verify API key
export ANTHROPIC_API_KEY=sk-...

# Edit config.toml
# repo_path = "repos/eagle-advantage"
# branch = "pentest/sql-injection-fix"
# base_url = "http://pentest.localhost:8000"

# Run Shannon
python -m shannon.cli run --config config.toml
```

### Step 5: Review Findings

Reports are in `audit-logs/pentest-YYYYMMDD/`:

- `report.html` -- Human summary (vulnerabilities, severity, impact, fix guidance)
- `findings.json` -- Machine-readable (location, payload, impact, reproduction steps)

Each finding includes:
- Exact location (file, line, function)
- Proof-of-concept exploit (what worked)
- What an attacker could do with this
- Severity (Critical/High/Medium/Low)

**Do NOT create EPIC or PR until the owner reviews findings.**

### Step 6: Escalate Findings

Post findings to Slack:

```
Security Testing Complete: <objective>

Findings:
• <vulnerability 1>: <severity>, <impact>
• <vulnerability 2>: <severity>, <impact>
• [etc.]

Full report: audit-logs/pentest-<date>/report.html

Next: Await the owner review. Do not create fix EPICs until approved.
```

**the owner decides:**
- Is this real? (Low false-positive rate, but always verify)
- Is it critical enough to fix now?
- Who fixes it? (EPIC assignment)
- When? (Priority in backlog)

## Governance

### Cost & Time Constraints

- **Cost per run:** ~$50 USD (Anthropic API inference)
- **Time per run:** 1-1.5 hours (not interruptible)
- **Cost cap check:** Before approval, verify total monthly spend is under workspace ceiling ($50 for ad-hoc security tests)
- **If over budget:** Flag to the owner. Do not proceed without approval.

### Approval Gates (Canonical)

1. **Pre-execution approval:** Slack emoji from the owner required
2. **Test environment isolation:** Manual verification before run
3. **Pre-execution preconditions:** All 6 checklist items must pass
4. **Post-execution review:** the owner reviews findings before EPIC creation

### Escalation Path

```
Shannon findings → Slack report → the owner review → EPIC creation (if approved)
                                        ↓
                                    Real? Critical?
                                    /          \
                                  YES         NO
                                   ↓           ↓
                              EPIC open    Backlog/Close
                                          (documented)
```

If the owner requests clarification on findings:
1. Re-run focused test (if budget allows)
2. Or manual code review to validate
3. Report findings verbally for interactive discussion

## Implementation

### Invoking Shannon (For Agents)

When an agent determines security testing is needed:

1. Read this skill (you're reading it now)
2. Read `skills/security/shannon/SKILL.md` for tool-specific details
3. Follow the 6-step workflow above
4. Post findings to Slack per Escalation Path

### Complementary Testing

Shannon is **active exploitation** (expensive, mutative). Complement it with passive security testing:

- **Passive scanning** -- Use `skills/security/SKILL.md` for SAST, dependency scanning, config audits
- **Manual testing** -- Security review, design audit, business logic testing
- **Continuous scanning** -- Snyk for libraries, Trivy for configs, SonarQube for code patterns

Use Shannon when:
- Code is isolated (pentest branch, test environment)
- You suspect specific exploitable flaws (Injection, XSS, SSRF, Auth bypass)
- Proof-of-concept would be valuable (e.g., to justify urgent fixes)

Use passive scanning when:
- Code is on main/production (safe to analyze without mutation)
- You're doing routine security hygiene
- You want fast feedback (minutes, not hours)

## References

- **Shannon documentation** (tool-specific): `skills/security/shannon/SKILL.md`, `references/shannon/README.md`
- **Passive security testing** (complement to Shannon): `skills/security/SKILL.md`
- **Fleet governance** (approval and budgeting): `AGENTS.md` "Security Testing Doctrine"
- **Why both matter** (active + passive): `skills/security/shannon/references/COMPLEMENTARY_DOCTRINE.md`

## Validation

Before invoking Shannon, an agent must verify:

1. ✅ Pentest branch exists and is isolated
2. ✅ Source code is in `shannon/repos/<app>/`
3. ✅ Test environment deployed with test data
4. ✅ API key has spend capacity
5. ✅ Test objective is documented
6. ✅ the owner approval received (Slack emoji)
7. ✅ Estimated time (1-1.5 hours) is acceptable
8. ✅ Cost estimate ($50) is within budget

Do not proceed without all 8 checkmarks.

## Known Gotchas

- Shannon costs ~$50 USD per execution run
- Shannon must run on pentest branch only (never main/prod)
- Requires explicit the owner approval before every run
- Exploits are proof-of-concept only; production mitigation needed

---

## See Also (Cross-References)

**Security testing and penetration:**
- [[skills/security/SKILL.md]] -- security framework
- [[AGENTS.md#Security Testing Doctrine (CANONICAL -- 2026-04-22)]] -- authorized testing rules
