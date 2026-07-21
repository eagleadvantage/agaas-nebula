# The Core Workflow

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
