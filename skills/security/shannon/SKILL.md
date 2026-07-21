---
name: shannon
description: Run autonomous AI pentesting on a dedicated pentest branch to find proof-of-concept exploits for Injection, XSS, SSRF, and Auth/AuthZ vulnerabilities. Use when code is ready for security testing on an isolated test environment with the owner approval ($50, 1-1.5 hours). Never on main, production, or staging without explicit approval. Requires pentest branch deployed and running.
metadata:
  version: 1.1.0
  author: ASA
---

# Shannon Pentesting

Shannon is an AI pentester that analyzes source code and executes real exploits to prove vulnerabilities exist. It reports only findings with working proof-of-concept (zero false positives).

## Gotchas

- **Source code must be in `shannon/repos/<app>/`** or configuration fails silently
- **Pentest branch must exist in the repo** (Shannon analyzes the branch; if it doesn't exist, clone fails)
- **Test environment cannot share production databases** -- Shannon executes real exploits (SQL payloads, XSS injections). Changes are permanent
- **API key needs spend capacity** -- Standard Claude Pro doesn't work; you need an API key with credits
- **Takes 1-1.5 hours** -- Not a background task; plan accordingly

## Validation Checklist (Before Running)

- [ ] Dedicated **pentest branch** exists (`git branch | grep pentest`)
- [ ] Source code in **`shannon/repos/`** with full structure
- [ ] **Test environment deployed and isolated** (no production database)
- [ ] **the owner approval received** (cost: $50, time: 1-1.5 hours)
- [ ] **ANTHROPIC_API_KEY set** with available credits

Stop if any box fails. Do not proceed.

## Workflow

### 1. Plan

Write down what you're testing:

```
Test objective: Validate SQL injection fix in user search
Expected vectors: Injection, Auth bypass
Expected finding: Access to user data if vulnerable
```

### 2. Validate

Verify isolation and approval:

```bash
# Confirm pentest branch (not main)
git branch

# Confirm environment is running
curl http://pentest.localhost:8000/api/health

# Confirm isolation (should show test data, not production)
# (Check DB connection string, API keys, etc.)
```

Get Slack confirmation from the owner that this run is approved.

### 3. Execute

```bash
cd ~/.openclaw/workspace/references/shannon

# Set API key (must have credits)
export ANTHROPIC_API_KEY=sk-...

# Configure Shannon (edit config.toml):
# repo_path = "repos/eagle-advantage"
# base_url = "http://pentest.localhost:8000"

# Run Shannon
python -m shannon.cli run --config config.toml
```

### 4. Review

Reports are in `audit-logs/pentest-YYYYMMDD/`:

- `report.html` -- Human summary (vulnerabilities, severity, impact)
- `findings.json` -- Machine-readable findings (location, payload, impact)

Each finding shows:
- The exact location (file, line, function)
- The proof-of-concept exploit (what worked)
- What an attacker could do

**Do not create fix EPICs until the owner reviews findings.**

## What Shannon Tests

- Injection (SQL, Command, etc.)
- XSS (Cross-Site Scripting)
- SSRF (Server-Side Request Forgery)
- Auth & AuthZ bypass

## What Shannon Does NOT Test

- Third-party library CVEs (use Snyk)
- Insecure configurations (use Trivy)
- Exhaustive static analysis
- Business logic flaws (manual testing needed)

## References

- **Fleet governance:** AGENTS.md "Security Testing Doctrine"
- **Passive security (complement):** skills/security/SKILL.md
- **Why both matter:** skills/security/shannon/references/COMPLEMENTARY_DOCTRINE.md
- **Shannon docs:** references/shannon/README.md, CLAUDE.md

## Setup

Shannon is cloned at `references/shannon/`. Verify:

```bash
ls references/shannon/README.md
```

## License

AGPL-3.0: Free for internal use. Commercial license needed if any the owner company becomes SaaS.
