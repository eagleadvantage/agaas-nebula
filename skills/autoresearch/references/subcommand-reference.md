### /autoresearch:security — Autonomous Security Audit

Runs a comprehensive security audit using the autoresearch loop pattern. Generates a full STRIDE threat model, maps attack surfaces, then iteratively tests each vulnerability vector — logging findings with severity, OWASP category, and code evidence.

Load: `references/security-workflow.md` for full protocol.

**What it does:**

1. **Codebase Reconnaissance** — scans tech stack, dependencies, configs, API routes
2. **Asset Identification** — catalogs data stores, auth systems, external services, user inputs
3. **Trust Boundary Mapping** — browser↔server, public↔authenticated, user↔admin, CI/CD↔prod
4. **STRIDE Threat Model** — Spoofing, Tampering, Repudiation, Info Disclosure, DoS, Elevation of Privilege
5. **Attack Surface Map** — entry points, data flows, abuse paths
6. **Autonomous Loop** — iteratively tests each vector, validates with code evidence, logs findings
7. **Final Report** — severity-ranked findings with mitigations, coverage matrix, iteration log

**Key behaviors:**
- Follows red-team adversarial mindset (Security Adversary, Supply Chain, Insider Threat, Infra Attacker)
- Every finding requires **code evidence** (file:line + attack scenario) — no theoretical fluff
- Tracks OWASP Top 10 + STRIDE coverage, prints coverage summary every 5 iterations
- Composite metric: `(owasp_tested/10)*50 + (stride_tested/6)*30 + min(findings, 20)` — higher is better
- Creates `security/{YYMMDD}-{HHMM}-{audit-slug}/` folder with structured reports:
  `overview.md`, `threat-model.md`, `attack-surface-map.md`, `findings.md`, `owasp-coverage.md`, `dependency-audit.md`, `recommendations.md`, `security-audit-results.tsv`

**Flags:**

| Flag | Purpose |
|------|---------|
| `--diff` | Delta mode — only audit files changed since last audit |
| `--fix` | After audit, auto-fix confirmed Critical/High findings using autoresearch loop |
| `--fail-on {severity}` | Exit non-zero if findings meet threshold (for CI/CD gating) |

**Usage:**
```
# Unlimited — keep finding vulnerabilities until interrupted
/autoresearch:security

# Bounded — exactly 10 security sweep iterations
/autoresearch:security
Iterations: 10

# With focused scope
/autoresearch:security
Scope: src/api/**/*.ts, src/middleware/**/*.ts
Focus: authentication and authorization flows

# Delta mode — only audit changed files since last audit
/autoresearch:security --diff

# Auto-fix confirmed Critical/High findings after audit
/autoresearch:security --fix
Iterations: 15

# CI/CD gate — fail pipeline if any Critical findings
/autoresearch:security --fail-on critical
Iterations: 10

# Combined — delta audit + fix + gate
/autoresearch:security --diff --fix --fail-on critical
Iterations: 15
```

**Inspired by:**
- [Strix](https://github.com/usestrix/strix) — AI-powered security testing with proof-of-concept validation
- `/plan red-team` — adversarial review with hostile reviewer personas
- OWASP Top 10 (2021) — industry-standard vulnerability taxonomy
- STRIDE — Microsoft's threat modeling framework

### /autoresearch:ship — Universal Shipping Workflow

Ship anything — code, content, marketing, sales, research, or design — through a structured 8-phase workflow that applies autoresearch loop principles to the last mile.

Load: `references/ship-workflow.md` for full protocol.

**What it does:**

1. **Identify** — auto-detect what you're shipping (code PR, deployment, blog post, email campaign, sales deck, research paper, design assets)
2. **Inventory** — assess current state and readiness gaps
3. **Checklist** — generate domain-specific pre-ship gates (all mechanically verifiable)
4. **Prepare** — autoresearch loop to fix failing checklist items until 100% pass
5. **Dry-run** — simulate the ship action without side effects
6. **Ship** — execute the actual delivery (merge, deploy, publish, send)
7. **Verify** — post-ship health check confirms it landed
8. **Log** — record shipment to `ship-log.tsv` for traceability

**Supported shipment types:**

| Type | Example Ship Actions |
|------|---------------------|
| `code-pr` | `gh pr create` with full description |
| `code-release` | Git tag + GitHub release |
| `deployment` | CI/CD trigger, `kubectl apply`, push to deploy branch |
| `content` | Publish via CMS, commit to content branch |
| `marketing-email` | Send via ESP (SendGrid, Mailchimp) |
| `marketing-campaign` | Activate ads, launch landing page |
| `sales` | Send proposal, share deck |
| `research` | Upload to repository, submit paper |
| `design` | Export assets, share with stakeholders |

**Flags:**

| Flag | Purpose |
|------|---------|
| `--dry-run` | Validate everything but don't actually ship (stop at Phase 5) |
| `--auto` | Auto-approve dry-run gate if no errors |
| `--force` | Skip non-critical checklist items (blockers still enforced) |
| `--rollback` | Undo the last ship action (if reversible) |
| `--monitor N` | Post-ship monitoring for N minutes |
| `--type <type>` | Override auto-detection with explicit shipment type |
| `--checklist-only` | Only generate and evaluate checklist (stop at Phase 3) |

**Usage:**
```
# Auto-detect and ship (interactive)
/autoresearch:ship

# Ship code PR with auto-approve
/autoresearch:ship --auto

# Dry-run a deployment before going live
/autoresearch:ship --type deployment --dry-run

# Ship with post-deployment monitoring
/autoresearch:ship --monitor 10

# Prepare iteratively then ship
/autoresearch:ship
Iterations: 5

# Just check if something is ready to ship
/autoresearch:ship --checklist-only

# Ship a blog post
/autoresearch:ship
Target: content/blog/my-new-post.md
Type: content

# Ship a sales deck
/autoresearch:ship --type sales
Target: decks/q1-proposal.pdf

# Rollback a bad deployment
/autoresearch:ship --rollback
```

**Composite metric (for bounded loops):**
```
ship_score = (checklist_passing / checklist_total) * 80
           + (dry_run_passed ? 15 : 0)
           + (no_blockers ? 5 : 0)
```
Score of 100 = fully ready. Below 80 = not shippable.

**Output directory:** Creates `ship/{YYMMDD}-{HHMM}-{ship-slug}/` with `checklist.md`, `ship-log.tsv`, `summary.md`.

### /autoresearch:scenario — Scenario-Driven Use Case Generator

Autonomous scenario exploration engine that generates, expands, and stress-tests use cases from a seed scenario. Discovers edge cases, failure modes, and derivative scenarios that manual analysis misses.

Load: `references/scenario-workflow.md` for full protocol.

**What it does:**

1. **Seed Analysis** — parse scenario, identify actors, goals, preconditions, components
2. **Decomposition** — break into 12 exploration dimensions (happy path, error, edge case, abuse, scale, concurrent, temporal, data variation, permission, integration, recovery, state transition)
3. **Situation Generation** — create one concrete situation per iteration from unexplored dimensions
4. **Classification** — deduplicate (new/variant/duplicate/out-of-scope/low-value)
5. **Expansion** — derive edge cases, what-ifs, failure modes from each kept situation
6. **Logging** — record to scenario-results.tsv with dimension, severity, classification
7. **Repeat** — pick next unexplored dimension/combination, iterate

**Key behaviors:**
- Adaptive interactive setup: 4-8 questions based on how much context the user provides
- 12 exploration dimensions ensure comprehensive coverage
- Domain-specific templates (software, product, business, security, marketing)
- Every situation requires concrete trigger, flow, and expected outcome — no vague "something goes wrong"
- Composite metric: `scenarios_generated*10 + edge_cases_found*15 + (dimensions_covered/12)*30 + unique_actors*5`
- Creates `scenario/{YYMMDD}-{HHMM}-{slug}/` with: `scenarios.md`, `use-cases.md`, `edge-cases.md`, `scenario-results.tsv`, `summary.md`

**Flags:**

| Flag | Purpose |
|------|---------|
| `--domain <type>` | Set domain (software, product, business, security, marketing) |
| `--depth <level>` | Exploration depth: shallow (10), standard (25), deep (50+) |
| `--scope <glob>` | Limit to specific files/features |
| `--format <type>` | Output: use-cases, user-stories, test-scenarios, threat-scenarios, mixed |
| `--focus <area>` | Prioritize dimension: edge-cases, failures, security, scale |

**Usage:**
```
# Unlimited — keep exploring until interrupted
/autoresearch:scenario

# Bounded with context
/autoresearch:scenario
Scenario: User attempts checkout with multiple payment methods
Domain: software
Depth: standard
Iterations: 25

# Quick edge case scan
/autoresearch:scenario --depth shallow --focus edge-cases
Scenario: File upload feature for profile pictures

# Security-focused
/autoresearch:scenario --domain security
Scenario: OAuth2 login flow with third-party providers
Iterations: 30

# Generate test scenarios
/autoresearch:scenario --format test-scenarios --domain software
Scenario: REST API pagination with filtering and sorting
```

### /autoresearch:predict — Multi-Persona Swarm Prediction

Multi-perspective code analysis using swarm intelligence principles. Simulates 3-5 expert personas (Architect, Security Analyst, Performance Engineer, Reliability Engineer, Devil's Advocate) that independently analyze code, debate findings, and reach consensus — all within Claude's native context. Zero external dependencies.

Load: `references/predict-workflow.md` for full protocol.

**What it does:**

1. **Codebase Reconnaissance** — scan files, extract entities, map dependencies into knowledge .md files
2. **Persona Generation** — create 3-5 expert personas from codebase context
3. **Independent Analysis** — each persona analyzes code from their unique perspective
4. **Structured Debate** — 1-2 rounds of cross-examination with mandatory Devil's Advocate dissent
5. **Consensus** — synthesizer aggregates findings with confidence scores + anti-herd check
6. **Knowledge Output** — write predict/ folder with codebase-analysis.md, dependency-map.md, component-clusters.md
7. **Report** — generate findings.md, hypothesis-queue.md, overview.md
8. **Handoff** — write handoff.json for optional --chain to debug/security/fix/ship/scenario

**Key behaviors:**
- File-based knowledge representation: .md files ARE the knowledge graph, zero external deps
- Git-hash stamping: every output embeds commit SHA for staleness detection
- Incremental updates: only re-analyzes files changed since last run
- Anti-herd mechanism: Devil's Advocate mandatory, groupthink detection via flip rate + entropy
- Empirical evidence always trumps swarm prediction when chained with autoresearch loop
- Composite metric: `findings_confirmed*15 + findings_probable*8 + minority_preserved*3 + (personas/total)*20 + (rounds/planned)*10 + anti_herd_passed*5`
- Creates `predict/{YYMMDD}-{HHMM}-{slug}/` folder with: `overview.md`, `codebase-analysis.md`, `dependency-map.md`, `component-clusters.md`, `persona-debates.md`, `hypothesis-queue.md`, `findings.md`, `predict-results.tsv`, `handoff.json`

**Flags:**

| Flag | Purpose |
|------|---------|
| `--chain <targets>` | Chain to tools. Single: `--chain debug`. Multi: `--chain scenario,debug,fix` (sequential) |
| `--personas N` | Number of personas (default: 5, range: 3-8) |
| `--rounds N` | Debate rounds (default: 2, range: 1-3) |
| `--depth <level>` | Depth preset: shallow (3 personas, 1 round), standard (5, 2), deep (8, 3) |
| `--adversarial` | Use adversarial persona set (Red Team, Blue Team, Insider, Supply Chain, Judge) |
| `--budget <N>` | Max total findings across all personas (default: 40) |
| `--fail-on <severity>` | Exit non-zero if findings at or above severity (for CI/CD) |
| `--scope <glob>` | Limit analysis to specific files |

**Usage:**
```
# Standard analysis
/autoresearch:predict
Scope: src/**/*.ts
Goal: Find reliability issues

# Quick security scan
/autoresearch:predict --depth shallow --chain security
Scope: src/api/**

# Deep analysis with adversarial debate
/autoresearch:predict --depth deep --adversarial
Goal: Pre-deployment quality audit

# CI/CD gate
/autoresearch:predict --fail-on critical --budget 20
Scope: src/**
Iterations: 1

# Chain to debug for hypothesis-driven investigation
/autoresearch:predict --chain debug
Scope: src/auth/**
Goal: Investigate intermittent 500 errors

# Multi-chain: predict → scenario → debug → fix (sequential pipeline)
/autoresearch:predict --chain scenario,debug,fix
Scope: src/**
Goal: Full quality pipeline for new feature
```

### /autoresearch:learn — Autonomous Codebase Documentation Engine

Scouts codebase structure, learns patterns and architecture, generates/updates comprehensive documentation — then validates and iteratively improves until docs match codebase reality.

Load: `references/learn-workflow.md` for full protocol.

**What it does:**

1. **Scout** — parallel codebase reconnaissance with scale awareness and monorepo detection
2. **Analyze** — project type classification, tech stack detection, staleness measurement
3. **Map** — dynamic doc discovery (`docs/*.md`), gap analysis, conditional doc selection
4. **Generate** — spawn docs-manager with structured prompt template and full context
5. **Validate** — mechanical verification (code refs, links, completeness, size compliance)
6. **Fix** — validation-fix loop: re-generate failed docs with feedback (max 3 retries)
7. **Finalize** — inventory check, git diff summary, size compliance
8. **Log** — record results to learn-results.tsv

**4 Modes:**

| Mode | Purpose | Autoresearch Loop? |
|------|---------|-------------------|
| `init` | Learn codebase from scratch, generate all docs | Yes — validate-fix cycle |
| `update` | Learn what changed, refresh existing docs | Yes — validate-fix cycle |
| `check` | Read-only health/staleness assessment | No — diagnostic only |
| `summarize` | Quick codebase summary with file inventory | Minimal — size check only |

**Key behaviors:**
- Fully dynamic doc discovery — scans `docs/*.md`, no hardcoded file lists
- State-aware mode detection — auto-selects init/update based on docs/ state
- Project-type-adaptive — creates deployment-guide.md only if deployment config exists
- Validation-fix loop capped at 3 retries — escalates to user if unresolved
- Scale-aware scouting — adjusts parallelism for 5k+ file codebases
- Composite metric: `learn_score = validation%×0.5 + coverage%×0.3 + size_compliance%×0.2`
- Creates `learn/{YYMMDD}-{HHMM}-{slug}/` with: `learn-results.tsv`, `summary.md`, `validation-report.md`, `scout-context.md`

**Flags:**

| Flag | Purpose |
|------|---------|
| `--mode <mode>` | Operation: init, update, check, summarize (default: auto-detect) |
| `--scope <glob>` | Limit codebase learning to specific dirs |
| `--depth <level>` | Doc comprehensiveness: quick, standard, deep |
| `--scan` | Force fresh scout in summarize mode |
| `--topics <list>` | Focus summarize on specific topics |
| `--file <name>` | Selective update — target single doc |
| `--no-fix` | Skip validation-fix loop |
| `--format <fmt>` | Output format: markdown (default). Planned: confluence, rst, html |

**Usage:**
```
# Auto-detect mode and learn
/autoresearch:learn

# Initialize docs for new project
/autoresearch:learn --mode init --depth deep

# Update docs after changes
/autoresearch:learn --mode update
Iterations: 3

# Read-only health check
/autoresearch:learn --mode check

# Quick summary
/autoresearch:learn --mode summarize --scan

# Selective update of one doc
/autoresearch:learn --mode update --file system-architecture.md

# Scoped learning
/autoresearch:learn --scope src/api/**
Iterations: 5
```

### /autoresearch:reason — Adversarial Refinement for Subjective Domains

Isolated multi-agent adversarial refinement loop. Generates, critiques, synthesizes, and blind-judges outputs through repeated rounds until convergence. Extends autoresearch to subjective domains where no objective metric (val_bpb) exists — the blind judge panel IS the fitness function.

Load: `references/reason-workflow.md` for full protocol.

**What it does:**

1. **Generate-A** — Author-A produces first candidate from task only (cold-start, no history)
2. **Critic** — Fresh agent attacks A as strawman (minimum 3 weaknesses, sees only A)
3. **Generate-B** — Author-B sees task + A + critique, produces B (no prior round history)
4. **Synthesize-AB** — Synthesizer sees task + A + B only (no critique, no judge history), produces AB
5. **Judge Panel** — N blind judges with crypto-random label assignment pick winner of A/B/AB
6. **Convergence Check** — If incumbent wins N consecutive rounds → stop. Oscillation detection → stop + flag
7. **Handoff** — Write lineage files, optional `--chain` to downstream autoresearch tools

**Key behaviors:**
- Every agent is a cold-start fresh invocation — no shared session, prevents sycophancy
- Judges receive randomized labels (X/Y/Z, not A/B/AB) — forced comparative evaluation, not individual praise
- Convergence = N consecutive rounds where incumbent wins majority vote (default: 3)
- Oscillation detection: if incumbent changes 5+ times without consecutive wins → forced stop
- Supports `--chain` for piping converged output to any autoresearch subcommand
- Composite metric: `reason_score = quality_delta*30 + rounds_survived*5 + judge_consensus*20 + critic_fatals_addressed*15 + convergence*10 + no_oscillation*5`
- Creates `reason/{YYMMDD}-{HHMM}-{slug}/` with: `overview.md`, `lineage.md`, `candidates.md`, `judge-transcripts.md`, `reason-results.tsv`, `reason-lineage.jsonl`, `handoff.json`

**Flags:**

| Flag | Purpose |
|------|---------|
| `--iterations N` | Bounded mode — run exactly N rounds |
| `--judges N` | Judge count (3-7, odd preferred, default: 3) |
| `--convergence N` | Consecutive wins to converge (2-5, default: 3) |
| `--mode <mode>` | convergent (default), creative (no auto-stop), debate (no synthesis) |
| `--domain <type>` | Shape judge personas: software, product, business, security, research, content |
| `--chain <targets>` | Chain to tools. Single: `--chain debug`. Multi: `--chain scenario,debug,fix` (sequential) |
| `--judge-personas <list>` | Override default judge personas |
| `--no-synthesis` | Skip synthesis step (A vs B only, alias for `--mode debate`) |

**Usage:**
```
# Standard convergent refinement
/autoresearch:reason
Task: Should we use event sourcing for our order management system?
Domain: software

# Bounded with custom judges
/autoresearch:reason --judges 5 --iterations 10
Task: Write a compelling pitch for our Series A
Domain: business

# Creative mode — explore alternatives, no convergence stop
/autoresearch:reason --mode creative --iterations 8
Task: Design the authentication architecture for a multi-tenant SaaS platform
Domain: software

# Chain to downstream tools after convergence
/autoresearch:reason --chain scenario,debug,fix
Task: Propose a caching strategy for high-traffic API endpoints
Domain: software
Iterations: 6

# Debate mode — A vs B, no synthesis
/autoresearch:reason --mode debate --judges 5
Task: Is microservices the right architecture for our 5-person startup?
Domain: software

# Multi-chain pipeline: reason → plan → fix
/autoresearch:reason --chain plan,fix
Task: Design the database schema for our order management system
Domain: software
Iterations: 5
```

