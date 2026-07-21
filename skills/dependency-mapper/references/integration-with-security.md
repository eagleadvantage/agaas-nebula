# Integration with Security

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
