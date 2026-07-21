# Workflows in Practice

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
