---
name: dependency-mapper
description: >-
  Map dependencies between files, modules, services and generate dependency
  graphs.
version: 1.0.0
author: Unknown
trigger-phrases:
  - "map project dependencies"
  - "analyze module imports"
  - "generate dependency graph"
  - "find circular dependencies"
  - "visualize system architecture"
---

# Dependency Mapper
## What This Skill Owns Exclusively

- Core functionality as described above
- Related features in this domain



## Identity

**Agent:** MECHANIC (Investigate and Analyze)
**Bird:** Scarlet Ibis (keen observer, wades through complexity)
**Mission:** Before recommending any tool or library for fleet integration, MECHANIC must understand its dependency surface -- what it pulls in, what vulnerabilities lurk in the supply chain, and whether the dependencies align with our security posture.

This skill teaches MECHANIC to analyze dependencies like a security researcher: methodically, comprehensively, and with integration-readiness in mind.

## When to Use This Skill

**Trigger phrases:**
- "Should we integrate X into the fleet?"
- "What does this tool depend on?"
- "Are there any security red flags in the dependency tree?"
- "Can we safely pin versions across environments?"
- "What's the supply chain risk for this package?"
- Before writing an integration plan or EPIC for a new tool

**Time investment:** 5-15 minutes per tool, depending on tree depth and audit results.

## The Core Workflow

Every dependency analysis follows this four-step pattern:

### Step 1: Fetch and Parse the Manifest

Identify the project's dependency manifest and parse it to extract direct dependencies.

#### Python (requirements.txt, pyproject.toml, setup.py)

```bash
# requirements.txt (simplest format)
cat requirements.txt | grep -v "^#" | grep -v "^$"

# pyproject.toml (modern, pinned or ranges)
grep -A 50 '^\[project\]' pyproject.toml | grep -A 30 'dependencies'

# Extract just the package names and constraints
python3 << 'PYEOF'
import re
with open('requirements.txt') as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith('#'):
            match = re.match(r'([a-zA-Z0-9_\-\.]+)', line)
            if match:
                print(match.group(1), line)
PYEOF
```

**Output:** List of direct dependencies with version constraints.

#### Node.js (package.json, package-lock.json)

```bash
# Direct dependencies from package.json
jq '.dependencies, .devDependencies' package.json | grep -v "{" | grep -v "}"

# Or extract programmatically
node << 'JSEOF'
const pkg = require('./package.json');
const deps = { ...pkg.dependencies, ...pkg.devDependencies };
Object.entries(deps).forEach(([name, version]) => {
  console.log(`${name} ${version}`);
});
JSEOF
```

**Output:** Name and version constraint for each direct dependency.

#### Rust (Cargo.toml, Cargo.lock)

```bash
# Direct dependencies
grep -A 100 '^\[dependencies\]' Cargo.toml | grep '=' | head -30

# Pinned versions (production lock)
cat Cargo.lock | grep -E 'name = |version = ' | paste - - | head -20
```

**Output:** Direct dependency names with SemVer versions.

#### Go (go.mod, go.sum)

```bash
# Direct requirements (marked with explicit go.mod line)
grep '^require' go.mod | grep -v '('

# Block notation
sed -n '/^require (/,/^)/p' go.mod | grep -v '^require\|^)' | awk '{print $1, $2}'
```

**Output:** Module path and version for direct deps.

### Step 2: Build the Full Dependency Tree

Use built-in tools to resolve all transitive dependencies -- the full tree, not just direct ones.

#### Python Tree (pip or uv)

```bash
# Using pip (slower but always available)
pip install pipdeptree 2>/dev/null
pipdeptree -p <package_name>

# Or enumerate all installed versions
pip show -r requirements.txt 2>/dev/null | grep -E "^Name:|^Version:|^Requires:"
```

**Output:** Tree showing Package -> Dependencies -> Sub-dependencies, with versions.

#### Node Tree (npm or yarn)

```bash
# Full tree with versions
npm ls --json | jq -r '.. | select(.name?) | "\(.name)@\(.version)"' | sort -u

# Or simple tree view
npm ls --depth=999 2>/dev/null | head -100
```

**Output:** Nested tree of all packages and versions in node_modules.

#### Rust Tree (cargo)

```bash
# Full dependency tree with duplicates
cargo tree --depth 999 2>/dev/null | head -50

# Deduplicated versions
cargo tree --duplicates 2>/dev/null
```

**Output:** Directed graph of crate dependencies with versions.

#### Go Tree (go)

```bash
# Direct requires
go mod graph | awk '{print $1}' | sort -u | head -20

# Full dependency graph
go list -m all 2>/dev/null | tail -30
```

**Output:** Module paths and versions for all transitively required modules.

### Step 3: Audit for Known Vulnerabilities

Run each language's standard audit tool. These are local, no network calls (except initial vuln DB fetch), fast.

#### Python Audit (pip-audit)

```bash
# Install if not present
python3 -m pip install pip-audit --quiet 2>/dev/null

# Audit all installed packages
python3 -m pip-audit --format json 2>/dev/null > /tmp/py-audit.json

# Parse to CSV-like format
python3 << 'PYEOF'
import json, sys
with open('/tmp/py-audit.json') as f:
    data = json.load(f)
    for vuln in data.get('vulnerabilities', []):
        print(f"{vuln['name']} | {vuln['version']} | {vuln['vulnerability_id']} | {vuln.get('description', 'N/A')[:60]}")
PYEOF
```

**Output:** JSON report of all known CVEs/security issues per package.

#### Node Audit (npm audit)

```bash
# Run audit (no install needed)
npm audit --json 2>/dev/null > /tmp/npm-audit.json

# Extract vulnerabilities
jq '.vulnerabilities | to_entries[] | "\(.key): \(.value.severity) - \(.value.via[0].title)"' /tmp/npm-audit.json

# Or simpler
npm audit --audit-level=moderate 2>&1 | head -30
```

**Output:** JSON report with severity, package, and recommended fixes.

#### Rust Audit (cargo-audit)

```bash
# Install if not present
cargo install cargo-audit --quiet 2>/dev/null || true

# Run audit
cargo audit --json 2>/dev/null > /tmp/cargo-audit.json

# Parse results
jq '.vulnerabilities[] | "\(.package.name) \(.package.version): \(.advisory.title)"' /tmp/cargo-audit.json
```

**Output:** JSON with CVE details and affected versions.

#### Go Audit (govulncheck)

```bash
# Install if not present
go install golang.org/x/vuln/cmd/govulncheck@latest 2>/dev/null || true

# Run audit
govulncheck ./... 2>&1 | head -40

# JSON output (if available)
govulncheck -json ./... 2>/dev/null | jq '.[]' | head -30
```

**Output:** Vulnerabilities in direct and transitive dependencies.

### Step 4: Integration Assessment

Synthesize audit results with source inspection to produce an integration recommendation.

#### Decision Matrix

For each package, evaluate:

| Criterion | Green | Yellow | Red |
|-----------|-------|--------|-----|
| **Vuln Count** | 0 active | 1-2 low-severity | 3+ or critical |
| **Transitive Depth** | <5 levels | 5-10 levels | >10 levels |
| **Major Versions Behind** | Current | 1-2 behind | 3+ behind or EOL |
| **Maintenance Status** | Active (commit in last month) | Stable (6mo+) | Abandoned (1yr+) |
| **License Risk** | MIT/Apache/BSD | LGPL/BSL | GPL/SSPL/Custom |
| **Supply Chain** | Org/established author | Community/new | Unknown/suspicious |

**Recommendation logic:**
- **Green across the board:** Safe to integrate. Add to fleet tooling.
- **Yellow zones:** Acceptable with active monitoring. Document in RISK.md.
- **Red zones:** Escalate to the owner before integration. May need alternatives.

## Integration with opensrc

Before recommending a tool, inspect its actual source to understand implementation depth and code quality.

### Pattern: Source Inspection Before Integration

```bash
# Fetch the source code for the tool at the pinned version
toolpath=$(opensrc path npm:some-tool@1.2.3)

# Search for red flags in the implementation
rg "eval|exec|child_process|require\(" $toolpath/src --type js | head -20

# Check the main entry point
cat $toolpath/package.json | jq '.main, .bin'
ls -la $toolpath/lib/ | head -10
```

### Pattern: Multi-Package Comparison

When evaluating alternatives (e.g., "lodash vs underscore"), compare their dependency trees side-by-side:

```bash
# Fetch both versions
path1=$(opensrc path npm:lodash@4.17.21)
path2=$(opensrc path npm:underscore@1.13.6)

# Compare dependency trees
echo "=== Lodash ===" && npm ls --json --prefix $path1 2>/dev/null | jq '.dependencies | keys' | wc -l
echo "=== Underscore ===" && npm ls --json --prefix $path2 2>/dev/null | jq '.dependencies | keys' | wc -l

# Compare file sizes (proxy for complexity)
du -sh $path1 && du -sh $path2
```

**Output:** Quantified comparison for the EPIC decision.

## Integration with Security

Every vulnerability flagged by audits must be cross-referenced with the security risk posed to the fleet.

### Pattern: Threat Model the Vulnerability

For each CVE flagged:

```bash
# 1. Extract CVE details
CVE_ID="CVE-2025-1234"
PACKAGE="some-package"

# 2. Check if the vulnerability affects the version we're pinning
pip-audit --desc "$CVE_ID" 2>/dev/null | grep "$PACKAGE"

# 3. Check if the code path is reachable in our use case
# (Does the vulnerable function actually get called?)
opensrc path "pypi:$PACKAGE@VERSION"
cat $(opensrc path "pypi:$PACKAGE@VERSION")/path/to/vulnerable_function.py
```

### Pattern: Acceptable Risk Decision

If a tool has vulnerabilities but they are:
- **Not reachable:** Unsafe code path unused in our integration -> Document and accept
- **Low impact:** Requires attacker control of input we don't expose -> Document and accept
- **Already patched upstream:** Version bump available -> Pin to newer version
- **Unfixable (abandoned lib):** Evaluate replacement tools

Document acceptances in the EPIC's RISK.md section. the owner approves or rejects the assessment.

## Report Template

Every dependency analysis produces a report. Use this template:

```markdown
# Dependency Analysis: [TOOL_NAME] v[VERSION]

## Executive Summary
- **Recommendation:** [INTEGRATE | CONDITIONAL | ESCALATE]
- **Risk Level:** [GREEN | YELLOW | RED]
- **Key Concern:** [if any]

## Direct Dependencies (Count: N)
| Package | Version | Type | Status |
|---------|---------|------|--------|
| pkg-a   | 1.2.3   | prod | OK |
| pkg-b   | 2.0.0   | dev  | 2 vulns |

## Transitive Dependency Tree
- **Depth:** 7 levels
- **Total Count:** 45 packages
- **Unique:** 43 (2 duplicates at different versions)

## Vulnerability Assessment
### Python (pip-audit)
- **Critical:** 0
- **High:** 1 (pkg-b CVE-2025-1234)
- **Medium:** 2
- **Low:** 1

### Node (npm audit)
- **Critical:** 0
- **High:** 0
- **Moderate:** 1 (transitive)
- **Low:** 0

### [Other languages as applicable]

## Vulnerability Details
| CVE ID | Package | Severity | Impact | Mitigation |
|--------|---------|----------|--------|------------|
| CVE-2025-1234 | pkg-b | HIGH | [desc] | Upgrade to 2.0.1+ |

## Source Quality Assessment
- **Maintenance:** Active (commit 3 days ago)
- **Code Style:** [Observations from source inspection]
- **Implementation Depth:** [Brief summary]
- **Known Issues:** [If applicable]

## Dependency Concerns
1. [List any specific concerns]
2. [Deep nesting in transitive deps?]
3. [License compatibility issues?]

## Integration Checklist
- [ ] Direct dependencies pinned in lock file
- [ ] Vulnerabilities reviewed and accepted/mitigated
- [ ] Source code inspected for unsafe patterns
- [ ] License compatible with fleet terms (MIT/Apache/BSD)
- [ ] Maintenance status acceptable (active or stable)
- [ ] No abandoned dependencies in tree

## Recommendation
[Detailed justification for INTEGRATE, CONDITIONAL, or ESCALATE]

If CONDITIONAL or ESCALATE, specify:
- Required actions
- Risk acceptance statement
- Monitoring/audit schedule
- Escalation criteria

---

Generated: [TIMESTAMP]
Analyzed by: MECHANIC
```

## Workflows in Practice

### Scenario 1: Evaluate a New CLI Tool for Integration

```bash
# 1. Fetch the tool's source
tool_path=$(opensrc path npm:new-tool@latest)

# 2. Parse its package.json
cat $tool_path/package.json | jq '.dependencies, .devDependencies'

# 3. Audit it
cd $tool_path && npm audit --json > /tmp/audit.json

# 4. Build and inspect the tree
npm ls --json | jq '.dependencies' > /tmp/tree.json

# 5. Check the actual implementation
rg "require\(|import" $tool_path/index.js | head -10

# 6. Write report
# [Use template above]
```

### Scenario 2: Assess Risk of a High-Depth Transitive Dependency

```bash
# A tool pulled in 50+ packages. Which ones are risky?

# 1. Dump the full tree
npm ls --json | jq '.. | select(.name?) | "\(.name)@\(.version)"' | sort > /tmp/all_deps.txt

# 2. Audit all at once
npm audit --json > /tmp/audit.json

# 3. Summarize risk
jq '.vulnerabilities | group_by(.severity) | map({severity: .[0].severity, count: length})' /tmp/audit.json

# 4. Extract high-risk packages
jq '.vulnerabilities[] | select(.severity == "high" or .severity == "critical") | .via[0].source' /tmp/audit.json | sort -u

# 5. Recommend: Deep inspection of high-risk deps or alternative tool
```

### Scenario 3: Pin Versions Across Python Environments

```bash
# Current environment
pip freeze > requirements-prod.txt

# Audit current state
python3 -m pip-audit --requirements requirements-prod.txt

# If issues found, upgrade
pip install --upgrade some-package

# Re-audit and freeze again
pip freeze > requirements-prod-updated.txt
```

## Model Router Integration

This skill is **RESEARCH-class** when invoked as a standalone analysis task.

- **Router classification:** RESEARCH (long docs, source inspection, synthesis)
- **Expected model:** gemini-2.5-pro (fast multi-doc scanning) -> sonnet-4.6 (fallback)
- **Time:** 10-20 minutes per tool, auto-reverts to haiku after reporting

Use `/model <provider/model>` to escalate if needed, then revert with `/model anthropic/claude-haiku-4-5` when done.

## Known Limitations

1. **License checking:** This skill audits vulnerabilities, not license compliance. For GPL/SSPL risks, use `licensee` or `licensefinder` separately.
2. **Transitive depth:** Very deep trees (>15 levels) may have redundant sub-dependencies. Cargo and npm deduplicate automatically; pip does not.
3. **Zero-day vulnerabilities:** Audit tools only catch known CVEs in their database. Unknown vulnerabilities will not be flagged.
4. **Version ranges:** If a manifest uses loose ranges (e.g., `^1.0.0`), audit results vary depending on what's actually installed. Pin versions in lock files before auditing.

## Quick Reference

| Language | Manifest | Audit Tool | Tree Tool | Tree JSON |
|----------|----------|-----------|-----------|-----------|
| Python | requirements.txt, pyproject.toml | `pip-audit` | `pipdeptree` | `pipdeptree -j` |
| Node | package.json | `npm audit` | `npm ls` | `npm ls --json` |
| Rust | Cargo.toml, Cargo.lock | `cargo-audit` | `cargo tree` | `cargo metadata` |
| Go | go.mod, go.sum | `govulncheck` | `go mod graph` | `go list -m -json` |

## References

- `skills/security/SKILL.md` -- Prompt injection defense and secret hygiene
- `skills/opensrc/SKILL.md` -- Fetching and inspecting package sources
- `skills/model-router/SKILL.md` -- Task classification and model selection
- MECHANIC's primary skill location: `skills/mechanic/SKILL.md`


## Known Gotchas

- None documented yet


---

## See Also (Cross-References)

**Dependency analysis and mapping:**
- [[AGENTS.md#Parallel Execution Protocol]] -- dependency identification for parallelization
